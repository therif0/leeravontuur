"""1.3.0 · Een reeks die nog niet af is: bewaren, verdergaan, de pot en de 5 plaatsen (kern/lopend.py)."""

import curses
import json
import os
import random
import re
import unittest
from decimal import Decimal
from fractions import Fraction
from unittest import mock

try:
    from .test_schermen import ESC, OK, Basis, hm, naar
except ImportError:
    from test_schermen import ESC, OK, Basis, hm, naar

from leeravontuur import NAAM, OUDE_NAAM
from leeravontuur.kern import bewaarvorm as BV
from leeravontuur.kern import catalogus, lopend, reeks
from leeravontuur.kern import punten as P
from leeravontuur.kern.opslag import Opslag
from leeravontuur.kern.wiskunde import eenheden as E
from leeravontuur.kern.wiskunde import hoofdrekenen as H
from leeravontuur.kern.wiskunde.echt import MatenMetEcht
from leeravontuur.terminal import curriculum as CU
from leeravontuur.terminal.oefenaar import Oefenaar
from leeravontuur.terminal.scherm import HULP, TAB

LINKS = curses.KEY_LEFT
STOP = [ESC, LINKS, OK]   # Esc, "Ja, stoppen"
VERDER = [OK, OK, hm("▶ Verder")]


def tafel(a, b):
    from leeravontuur.kern.onderwerp import Vraag
    return Vraag(H.TAFELS.id, f"{H.TAFELS.id}:{a}x{b}", f"{a} × {b} =", Decimal(a * b),
                 data={"a": a, "b": b, "delen": False, "veelvoud": False})


def tafels(n=10, vanaf=2):
    return [(H.TAFELS, tafel(vanaf + i, 7)) for i in range(n)]


def antwoorden(n, vanaf=0):
    """De toetsen voor n juiste antwoorden (en Enter naar de volgende vraag)."""
    return [k for i in range(vanaf, vanaf + n) for k in [*str((2 + i) * 7), OK, OK]]


class TestBewaarvorm(unittest.TestCase):
    def test_heen_en_terug(self):
        for x in (None, True, 3, 2.5, "é", [1, [2]], {"a": (1, 2)}, {1: "x", (2, 3): None}, {"#": 1}, {1, 2},
                  frozenset("ab"), Decimal("1.50"), Fraction(-3, 4), tafel(3, 7)):
            terug = BV.pak_uit(json.loads(json.dumps(BV.pak(x))))
            self.assertEqual(terug, x)
            self.assertIs(type(terug), type(x))

    def test_wat_niet_kan(self):
        with self.assertRaises(BV.Onleesbaar):
            BV.pak(object())
        for x in ({"#": "c", "k": "opslag:Opslag", "v": {}}, {"#": "c", "k": "bestaat_niet:X", "v": {}},
                  {"#": "?", "v": 1}, {"#": "D", "v": "geen getal"}, {"#": "t"},
                  {"#": "c", "k": "onderwerp:Vraag", "v": {"tekst": "zonder de rest"}},
                  {"#": "c", "k": "onderwerp:Vraag", "v": {**BV.pak(tafel(2, 3))["v"], "vreemd": 1}}):
            with self.assertRaises(BV.Onleesbaar):
                BV.pak_uit(x)

    def test_elke_vraag_van_elk_onderwerp(self):
        """Elk onderwerp, elk leerjaar: een vraag komt exact terug, met haar modellen. Ook Maten en een leestekst."""
        def zelfde(v, waar):
            terug = BV.pak_uit(json.loads(json.dumps(BV.pak(v))))
            self.assertEqual(terug, v, waar)
            self.assertEqual(BV.pak(terug), BV.pak(v), waar)   # ook de soorten (een tuple blijft een tuple)
        for o in catalogus.ONDERWERPEN.values():
            for jaar in "3456":
                for zaad in range(3):
                    zelfde(o.maak(jaar, rng=random.Random(zaad)), (o.id, jaar, zaad))
                if getattr(o, "hele_tekst", False):
                    for v in o.reeks_vragen(jaar, rng=random.Random(1)):
                        zelfde(v, (o.id, jaar))
        for o in (E.Maten(["m", "km"]), E.Maten(["m", "km"], tabel=True), MatenMetEcht(E.eenheden_voor("5"))):
            for _ in range(15):
                zelfde(o.maak("5"), o)


class MetKind(unittest.TestCase):
    def setUp(self):
        self.o = Opslag()
        self.addCleanup(self.o.sluit)
        self.kind = self.o.nieuw_kind("Test", "5").id

    def nieuw(self, vragen=None, modus="reeks", **meer):
        return lopend.Lopend.nieuw(self.o, self.kind, "tafels", modus, vragen or tafels(), {"kr": []}, **meer)

    def antwoord(self, r, goed=True, punten=10):
        if goed:
            r.boek(punten, "juist antwoord", None)
        return r.antwoord(dict(antw="1", goed=goed, tijd=5, d=None), 1)


class TestDePot(MetKind):
    def test_pas_uitbetaald_als_de_reeks_af_is(self):
        r = self.nieuw()
        for i in range(9):
            self.antwoord(r)
            self.assertEqual((r.pot, self.o.punten_saldo(self.kind)), (10 * (i + 1), 0))
        self.assertEqual(self.antwoord(r), P.BONUS_IN_EEN_KEER)
        self.assertEqual(self.o.punten_saldo(self.kind), 100 + P.BONUS_PERFECT + P.BONUS_IN_EEN_KEER)
        self.assertEqual(lopend.open_reeksen(self.o, self.kind), [])
        self.assertEqual(self.o.algemeen_met("reeks:") + self.o.algemeen_met("stand:"), [])

    def test_een_2de_venster_haalt_een_betaalde_reeks_niet_terug(self):
        een = self.nieuw()
        self.antwoord(een)
        twee = lopend.Lopend.laad(lopend.open_reeksen(self.o, self.kind)[0])
        for _ in range(9):
            self.antwoord(een)
        saldo = self.o.punten_saldo(self.kind)
        for _ in range(9):
            self.antwoord(twee)
            self.assertEqual(self.o.algemeen_met("reeks:") + self.o.algemeen_met("stand:"), [])
        twee.bewaar_vragen()
        self.assertEqual(self.o.algemeen_met("reeks:"), [])
        self.assertEqual(self.o.punten_saldo(self.kind), saldo)

    def test_in_een_keer(self):
        """Zelf stoppen kost enkel de bonus van 5; de bonus voor een reeks zonder fout blijft mogelijk."""
        r = self.nieuw()
        self.antwoord(r)
        self.assertTrue(r.bonus_op_spel)
        r.onderbreek()
        self.assertFalse(r.bonus_op_spel)
        r = lopend.Lopend.laad(lopend.open_reeksen(self.o, self.kind)[0])
        for _ in range(9):
            uit = self.antwoord(r)
        self.assertEqual(uit, 0)
        self.assertEqual(self.o.punten_saldo(self.kind), 100 + P.BONUS_PERFECT)

    def test_geen_bonus_voor_een_reeks_zonder_iets_juist_of_een_korte(self):
        r = self.nieuw()
        for _ in range(10):
            self.antwoord(r, goed=False)
        self.assertEqual(self.o.punten_saldo(self.kind), 0)
        r = self.nieuw(tafels(1), "fouten_opnieuw")
        self.antwoord(r)
        self.assertEqual(self.o.punten_saldo(self.kind), 10)

    def test_laten_vallen_geeft_de_vragen_terug(self):
        from leeravontuur.kern.sessie import Sessie
        v = tafel(3, 7)

        def doe(pot):
            with Sessie(self.o, self.kind, "reeks", H.TAFELS.id, "5", pot=pot) as ses:
                if pot:
                    pot.sessies.append(ses.id)
                ses.antwoord(v.sleutel, v.tekst, "21", True)
            return ses.laatste_punten
        r = self.nieuw()
        self.assertEqual(doe(r), 10)
        self.assertTrue(self.o.al_juist(self.kind, v.sleutel))   # al in een pot: niet twee keer te verdienen
        r.laat_vallen()
        self.assertEqual(self.o.punten_saldo(self.kind), 0)
        self.assertFalse(self.o.al_juist(self.kind, v.sleutel))
        self.assertEqual(doe(None), 10)
        self.assertTrue(self.o.al_juist(self.kind, v.sleutel))

    def test_kapotte_vragen_de_pot_blijft_leesbaar(self):
        r = self.nieuw()
        self.antwoord(r)
        self.o.zet_algemeen(r.sleutel(lopend.VRAGEN), "{kapot")
        st, = lopend.open_reeksen(self.o, self.kind)
        with self.assertRaises(lopend.Onleesbaar):
            lopend.Lopend.laad(st)
        st.betaal_uit()
        self.assertEqual(self.o.punten_saldo(self.kind), 10)
        self.assertEqual(lopend.open_reeksen(self.o, self.kind), [])

    def test_vreemde_stand_telt_niet_mee(self):
        for w in ("{", "[]", "null", "{}", '{"naam": "x"}', '{"naam": "x", "modus": "reeks", "totaal": "veel"}'):
            self.o.zet_algemeen(f"stand:{self.kind}:x", w)
            self.assertEqual(lopend.open_reeksen(self.o, self.kind), [], w)

    def test_een_onderwerp_dat_niet_meer_bestaat(self):
        r = self.nieuw()
        with mock.patch.dict(lopend.ONDERWERPEN):
            del lopend.ONDERWERPEN[H.TAFELS.id]
            with self.assertRaises(lopend.Onleesbaar):
                lopend.Lopend.laad(r)

    def test_loopt_vast(self):
        """Een vraag waarin het programma altijd vastloopt, houdt geen plaats bezet en kost geen punten."""
        r = self.nieuw()
        self.antwoord(r)
        for _ in range(lopend.MAX_FOUTEN):
            self.assertTrue(lopend.open_reeksen(self.o, self.kind))
            r = lopend.Lopend.laad(lopend.open_reeksen(self.o, self.kind)[0])
            r.liep_vast()
        self.assertEqual(lopend.open_reeksen(self.o, self.kind), [])
        self.assertEqual(self.o.punten_saldo(self.kind), 10)

    def test_kind_wissen(self):
        ander = self.o.nieuw_kind("Ander", "4").id
        lopend.Lopend.nieuw(self.o, ander, "x", "reeks", tafels(), {})
        r = self.nieuw()
        r.sessies.append("s1")
        r.laat_vallen()
        self.nieuw()
        self.o.verwijder_kind(self.kind)
        over = [s for stuk in ("reeks", "stand", "vervallen") for s, _ in self.o.algemeen_met(stuk + ":")]
        self.assertEqual(len(over), 2)
        self.assertTrue(all(f":{ander}:" in s for s in over), over)


class TestSamen(MetKind):
    def test_alles_of_niets(self):
        with self.assertRaises(ValueError):
            with self.o.samen():
                self.o.punten_bij(self.kind, 5, "x")
                with self.o.samen():
                    self.o.zet_algemeen("a", "1")
                raise ValueError
        self.assertEqual((self.o.punten_saldo(self.kind), self.o.algemeen("a")), (0, None))
        with self.o.samen():
            self.o.punten_bij(self.kind, 5, "x")
            with self.o.samen():
                self.o.zet_algemeen("a", "1")
        self.assertEqual((self.o.punten_saldo(self.kind), self.o.algemeen("a")), (5, "1"))
        self.assertFalse(self.o.con.in_transaction)

    def test_een_mislukte_opdracht_neemt_alles_mee(self):
        """Ook wat erna komt; en daarna werkt bewaren gewoon weer."""
        with self.o.samen():
            self.o.punten_bij(self.kind, 5, "x")
            self.o._schrijf("INSERT INTO bestaat_niet VALUES (1)")
            self.o.punten_bij(self.kind, 7, "y")
        self.assertEqual(self.o.punten_saldo(self.kind), 0)
        self.assertTrue(self.o.probleem)
        self.o.punten_bij(self.kind, 3, "z")
        self.assertEqual(self.o.punten_saldo(self.kind), 3)


class Scherm(Basis):
    """Een kind met een databank die open blijft tussen twee keer spelen; de toetsen op = het programma valt weg, zonder
    nog iets te kunnen bewaren (zoals een computer die uitvalt)."""

    def setUp(self):
        super().setUp()
        for p in (mock.patch.dict(os.environ, {"LEERAVONTUUR_DEBUG": "1"}),   # geen vangnet: meteen weg
                  mock.patch.object(lopend.Lopend, "liep_vast", lambda self: None),
                  mock.patch.object(lopend, "BEWAAR_NA", 0)):
            p.start()
            self.addCleanup(p.stop)
        self.o = self.opslag(("Test", "5"))
        self.kind = self.o.kinderen()[0].id

    def doe(self, toetsen, vragen=None, **maat):
        vragen = tafels() if vragen is None else vragen
        with mock.patch.object(Oefenaar, "nieuwe_vragen", lambda self, o, jaar: list(vragen)):
            return self.speel(toetsen, opslag=self.o, **maat)

    def standen(self):
        return lopend.open_reeksen(self.o, self.kind)

    def saldo(self):
        return self.o.punten_saldo(self.kind)


TAFELS = naar(H.TAFELS.id, "Enter")


class TestVerder(Scherm):
    def test_na_een_onverwacht_einde(self):
        """Het programma valt weg in vraag 4: Verder brengt het kind naar vraag 4, en de reeks telt nog als in één keer."""
        self.doe([*TAFELS, *antwoorden(3), "3"])
        self.assertEqual(self.saldo(), 0)
        scherm, _ = self.doe([*VERDER, "5", OK, OK, *antwoorden(6, 4)])   # de 3 van 35 staat er nog
        self.assertTrue(self.ergens(scherm, "deeltafels · vraag 4 van 10"))
        self.assertTrue(self.ergens(scherm, "Vraag 4 van 10"))
        self.assertTrue(self.ergens(scherm, "· in de pot: 40"))
        self.assertTrue(self.ergens(scherm, "Je score: 10 / 10"))
        self.assertTrue(self.ergens(scherm, "In één keer afgemaakt: 5 punten extra"))
        self.assertEqual(self.saldo(), 100 + 2 * P.BONUS_OP_RIJ + P.BONUS_PERFECT + P.BONUS_IN_EEN_KEER)
        self.assertEqual(self.standen(), [])
        self.assertEqual(len(self.o.antwoorden(self.kind)), 10)

    def test_de_tekst_ligt_open_op_dezelfde_pagina(self):
        """Weg terwijl het kind op pagina 3 van een leestekst zit (gebladerd met een toets en een klik): ook na Verder
        pagina 3 (1.4.2)."""
        from leeravontuur.kern.taal import lezen as LZ
        t = LZ.tekst("l5_bever")
        vragen = [(LZ.TEKSTEN_LEZEN, LZ.TEKSTEN_LEZEN.vraag(t, q, random.Random(0))) for q in t["vragen"]]
        self.doe([*naar(H.TAFELS.id, "Enter"), curses.KEY_NPAGE, ("klik_op", ("blad", "tekst", 1))], vragen)
        scherm, _ = self.doe(VERDER, vragen)
        self.assertIn("pagina 3 van 4", [b for b in scherm.beelden if "De bever is terug" in b][-1])

    def test_zelf_stoppen_de_tekst_blijft_op_haar_pagina(self):
        """Zelf stoppen bij de volgende vraag, zonder te bladeren: na Verder ligt de tekst op de pagina waar ze lag, niet
        weer op pagina 1 (1.10.0)."""
        from leeravontuur.kern.modellen import LETTERS
        from leeravontuur.kern.taal import lezen as LZ
        t = LZ.tekst("l5_toetanchamon")   # het antwoord van vraag 1 staat op pagina 5; daar ligt de tekst dan open
        vragen = [(LZ.TEKSTEN_LEZEN, LZ.TEKSTEN_LEZEN.vraag(t, q, random.Random(0))) for q in t["vragen"][:4]]
        juist = LETTERS[vragen[0][1].model.juist]
        self.doe([*naar(H.TAFELS.id, "Enter"), juist, OK, OK, *STOP, ESC], vragen)
        self.assertEqual(self.standen()[0].blad[0], t["titel"])
        scherm, _ = self.doe(VERDER, vragen)
        self.assertIn("pagina 5 van 6", [b for b in scherm.beelden if t["titel"] in b][-1])

    def test_weg_na_het_nakijken_vraagt_dezelfde_vraag_niet_opnieuw(self):
        self.doe([*TAFELS, *antwoorden(2), *"28", OK])   # vraag 3 nagekeken, nog niet op Enter
        scherm, _ = self.doe(VERDER)
        self.assertTrue(self.ergens(scherm, "Vraag 4 van 10"))
        self.assertEqual(self.standen()[0].pot, 30)

    def test_zelf_stoppen(self):
        scherm, _ = self.doe([*TAFELS, *antwoorden(2), *STOP, ESC])
        self.assertTrue(self.ergens(scherm, "Je reeks wacht op je, met 20 punten in de pot."))
        self.assertTrue(self.ergens(scherm, "Enkel de bonus van 5 punten voor 'in één keer' vervalt."))
        scherm, _ = self.doe([*VERDER, *antwoorden(8, 2)])
        self.assertFalse(self.ergens(scherm, "In één keer afgemaakt"))
        self.assertEqual(self.saldo(), 100 + 2 * P.BONUS_OP_RIJ + P.BONUS_PERFECT)

    def test_stoppen_na_het_nakijken_waarschuwt_voor_de_bonus(self):
        scherm, _ = self.doe([*TAFELS, *"14", OK, ESC])
        self.assertTrue(self.ergens(scherm, "Enkel de bonus van 5 punten"))
        self.assertTrue(self.standen()[0].in_een_keer)

    def test_enter_in_het_resultaat_gaat_meteen_verder(self):
        scherm, _ = self.doe([*TAFELS, *antwoorden(2), *STOP, OK, *antwoorden(8, 2)])
        self.assertTrue(self.ergens(scherm, "Je score: 10 / 10"))
        self.assertEqual(self.standen(), [])

    def test_niets_beantwoord_geen_reeks(self):
        self.doe([*TAFELS, "1", *STOP])
        self.assertEqual(self.standen(), [])
        self.doe([*TAFELS, "1", ("klik_op", ("kruimel", 1)), LINKS, OK])
        self.assertEqual(self.standen(), [])

    def test_broodkruimel(self):
        self.doe([*TAFELS, *antwoorden(1), ("klik_op", ("kruimel", 1)), LINKS, OK])
        st, = self.standen()
        self.assertEqual((st.gedaan, st.in_een_keer), (1, False))

    def test_een_eerste_fout_geeft_geen_extra_kans(self):
        self.doe([*TAFELS, "1", OK])
        scherm, _ = self.doe([*VERDER, "1", OK])
        self.assertEqual([a["juist"] for a in self.o.antwoorden(self.kind)], [0])
        self.assertTrue(self.ergens(scherm, "Wat ging er mis?"))

    def test_de_tijd_dat_het_programma_dicht_was_telt_niet(self):
        self.doe([*TAFELS, "1", OK])
        st, = self.standen()
        st.tijd = 30.0
        st.bewaar()
        self.doe([*VERDER, *"14", OK])
        self.assertIn(self.o.antwoorden(self.kind)[0]["tijd_ms"] // 1000, (30, 31))

    def test_meer_reeksen_een_lijst(self):
        self.doe([*TAFELS, *antwoorden(1)])
        self.doe([*naar(H.TAFELS.id, "Enter", niveau="1"), *antwoorden(8)], tafels(10, 2))
        plaats = [st.gedaan for st in self.standen()].index(1)
        scherm, _ = self.doe([*VERDER, str(plaats + 1)])
        self.assertTrue(self.ergens(scherm, "2 reeksen wachten op je"))
        self.assertTrue(self.ergens(scherm, "Met welke reeks ga je verder?"))
        self.assertTrue(self.ergens(scherm, "8 van 10"))
        self.assertTrue(self.ergens(scherm, "bijna klaar!"))
        self.assertTrue(self.ergens(scherm, "Vraag 2 van 10"))

    def test_kan_niet_meer_open(self):
        self.doe([*TAFELS, *antwoorden(2)])
        self.o.zet_algemeen(self.standen()[0].sleutel(lopend.VRAGEN), "null")
        scherm, _ = self.doe([*VERDER, OK, hm("▶ Verder")])
        self.assertTrue(self.ergens(scherm, "Deze reeks kan niet meer open, sorry."))
        self.assertTrue(self.ergens(scherm, "De 20 punten uit de pot zijn wel van jou."))
        self.assertEqual(self.saldo(), 20)
        self.assertTrue(self.ergens(scherm, "Vraag 1 van 10"))   # daarna gewoon een nieuwe reeks

    def test_toetsen_die_niet_meer_passen(self):
        """De bewaarde toetsen zouden de vraag nakijken (een nieuwe versie): dan begint de vraag opnieuw, zonder antwoord."""
        self.doe([*TAFELS, "1"])
        st, = self.standen()
        st.toetsen = [ord("1"), 10, ord("1"), 10]
        st.bewaar()
        scherm, _ = self.doe(VERDER)
        self.assertTrue(self.ergens(scherm, "Vraag 1 van 10"))
        self.assertEqual(self.o.antwoorden(self.kind), [])
        self.assertEqual(self.standen()[0].toetsen, [])

    def test_vrij_oefenen_betaalt_meteen(self):
        self.speel([*naar(H.TAFELS.id, "v"), "1"], opslag=self.o)
        self.assertEqual(self.standen(), [])


class TestVijfPlaatsen(Scherm):
    def vul(self, n=lopend.MAX_OPEN):
        for i in range(n):
            r = lopend.Lopend.nieuw(self.o, self.kind, f"reeks {i}", "reeks", tafels(), dict(
                kr=[OUDE_NAAM, "Tafels"], soort="Tafels · Normaal", jaar="5", vaardigheid=None, soorten=None,
                themas=None, niveau=1, scherm="oefenaar"))
            r.boek(10 * (i + 1), "juist antwoord")
            r.antwoord(dict(antw="14", goed=True, tijd=1, d=None), 1)

    def test_vol_dan_stoppen(self):
        self.vul()
        naam = self.standen()[1].naam
        pot = self.standen()[1].pot
        scherm, _ = self.doe([*TAFELS, "2", "2"])
        self.assertTrue(self.ergens(scherm, "Je hebt al 5 reeksen die nog niet af zijn."))
        self.assertTrue(self.ergens(scherm, "Maak er eerst een af, of kies welke je stopt."))
        self.assertTrue(self.ergens(scherm, f"{pot} punten wachten"))
        self.assertTrue(self.ergens(scherm, f"Verder met {naam}"))
        self.assertTrue(self.ergens(scherm, f"Stoppen en {pot} punten verliezen"))
        self.assertTrue(self.ergens(scherm, "Vraag 1 van 10"))
        self.assertNotIn(naam, [s.naam for s in self.standen()])
        self.assertEqual((len(self.standen()), self.saldo()), (5, 0))

    def test_vol_dan_verder_met_die_reeks(self):
        self.vul()
        naam = self.standen()[0].naam
        scherm, _ = self.doe([*TAFELS, "1", OK])   # Verder met … staat klaar
        self.assertTrue(self.ergens(scherm, "Vraag 2 van 10"))
        self.assertTrue(self.ergens(scherm, f"{NAAM} › Tafels"))     # de reeks zelf bewaarde nog de oude naam
        self.assertFalse(self.ergens(scherm, OUDE_NAAM))
        self.assertEqual((self.standen()[0].naam, len(self.standen())), (naam, 5))

    def test_vol_dan_terug(self):
        self.vul()
        scherm, _ = self.doe([*TAFELS, "1", "3", ESC])
        self.assertEqual(len(self.standen()), 5)
        self.assertFalse(self.ergens(scherm, "Vraag 1 van 10"))

    def test_vier_is_niet_vol(self):
        self.vul(4)
        self.doe(TAFELS)
        self.assertEqual(len(self.standen()), 5)


def zonder_maatje(beeld):
    """Het beeld zonder wat niet hoeft te kloppen: de ballon en het gezicht (rechts), en de tijd."""
    return "\n".join(re.sub(r"\(\d+ s\)", "", r) for r in beeld.splitlines())


class TestAlles(Scherm):
    """Elk onderwerp: val weg midden in een vraag, en ze staat er weer precies zo."""

    POOL = ["1", "2", "7", "j", "n", ",", " ", TAB, TAB, OK, HULP, curses.KEY_RIGHT, curses.KEY_DOWN, curses.KEY_LEFT]

    def onderwerpen(self):
        return [o for o in CU.onderwerpen() if {"vrij", "reeks"} <= set(o.modi)]

    def test_elk_scherm_komt_exact_terug(self):
        rng = random.Random(3)
        gezien = 0
        for o in self.onderwerpen():
            random.seed(o.id)
            toetsen = [rng.choice(self.POOL) for _ in range(14)]
            eerst, _ = self.speel([*naar(o.id, "Enter"), *toetsen], opslag=self.o)
            st = self.standen()
            if not st:   # eerst nog iets kiezen (Maten zelf kiezen): dan kwamen de toetsen niet in een reeks
                continue
            gedaan = st[0].gedaan
            weer, _ = self.speel(VERDER, opslag=self.o)
            oud, nieuw = eerst.beelden[-1], weer.beelden[-1]
            if "Vraag " in oud and gedaan < st[0].totaal and self.zelfde_vraag(oud, gedaan):
                gezien += 1
                self.assertEqual(zonder_maatje(nieuw), zonder_maatje(oud), o.id)
            self.standen()[0].wis()
        self.assertGreater(gezien, 0.6 * len(self.onderwerpen()))

    @staticmethod
    def zelfde_vraag(beeld, gedaan):
        """Was de vraag nog niet nagekeken en stond er geen ander scherm (de leerstof) over?"""
        return f"raag {gedaan + 1} van " in beeld and "volgende vraag" not in beeld and "je resultaat" not in beeld

    def test_maten_maakt_de_volgende_vragen(self):
        self.speel([*naar("wiskunde.meten.lengte", "Enter"), "0", OK, OK], opslag=self.o)   # geen tweede kans
        st, = self.standen()
        self.assertTrue(st.naam.startswith("maten: lengte"), st.naam)
        scherm, _ = self.speel([*VERDER, *["0", OK, OK] * 9], opslag=self.o)
        self.assertTrue(self.ergens(scherm, "Vraag 10 van 10"))
        self.assertEqual(len(self.o.antwoorden(self.kind)), 10)
        self.assertEqual(self.standen(), [])

    def test_gemengd_met_het_resultaat_per_thema(self):
        for v in (H.TAFELS, H.PLUSMIN):
            ses = self.o.start_sessie(self.kind, "reeks", v.id, "5")
            self.o.bewaar_antwoord(ses, self.kind, v.id, "5", "reeks", v.id + ":x", "x", "1", True)
        fout = ["0", OK, "0", OK, OK]

        def zonder_keuze(ond):  # nooit een meerkeuzevraag (één kans): dan kloppen de toetsen altijd
            echt = ond.maak
            return mock.patch.object(ond, "maak", lambda *a, **k: next(
                v for v in (echt(*a, **k) for _ in range(500)) if v.model is None))
        with zonder_keuze(H.TAFELS), zonder_keuze(H.PLUSMIN):
            self.speel([*naar("wiskunde.hoofdrekenen.door_elkaar", "Enter"), *fout * 2], opslag=self.o)
        st, = self.standen()
        self.assertEqual((st.gedaan, st.totaal), (2, reeks.DOMEIN_AANTAL))
        scherm, app = self.speel([*VERDER, *fout * 8, "f"], opslag=self.o)
        self.assertTrue(self.ergens(scherm, "Per thema: Hoofdrekenen 0/10"))
        self.assertTrue(app.laatste_oefening()["af"])
        self.assertTrue(self.ergens(scherm, "Fouten opnieuw"))
        st, = self.standen()
        self.assertEqual((st.modus, st.totaal), ("fouten_opnieuw", 10))
        scherm, _ = self.speel([*VERDER], opslag=self.o)
        self.assertTrue(self.ergens(scherm, " · vraag 1 van 10"))   # ook met een lange naam

    def test_herhaalvragen(self):
        for t in (6, 7, 8):
            self.o.herhaal_zet(self.kind, H.TAFELS.id, f"tafel {t}", {"onderwerp": f"tafel {t}", "tafel": t}, 3,
                               "2000-01-01")
        start = [OK, OK, hm("Herhalen"), "1"]
        self.speel([*start, "0", OK, "0", OK, OK], opslag=self.o)
        st, = self.standen()
        self.assertEqual(st.naam, "herhaalvragen")
        # nog eens Herhalen: dezelfde reeks, niet nog een met dezelfde vragen
        scherm, _ = self.speel([*start, *["0", OK, "0", OK, OK] * 2], opslag=self.o)
        self.assertTrue(self.ergens(scherm, "Vraag 2 van 3"))
        self.assertTrue(self.ergens(scherm, "Je herhaalde 3 vragen: 0 juist."))
        self.assertTrue(self.ergens(scherm, "3 vragen komen morgen terug."))
        self.assertEqual((self.standen(), len(self.o.antwoorden(self.kind))), ([], 3))

    def test_nog_een_reeks_na_het_hervatten(self):
        self.doe([*TAFELS, *antwoorden(9)])
        scherm, _ = self.doe([*VERDER, *antwoorden(1, 9), OK])
        self.assertTrue(self.ergens(scherm, "Vraag 1 van 10"))
        self.assertEqual(self.standen()[0].gedaan, 0)


class TestAfgebroken(Scherm):
    """De aap: het programma valt op willekeurige momenten weg. Nooit een crash, nooit een antwoord dubbel of kwijt,
    en elke pot wordt precies één keer uitbetaald."""

    def test_aap(self):
        rng = random.Random(int(os.environ.get("LEERAVONTUUR_AAP_BEGIN", "1")))
        onderwerpen = [o for o in CU.onderwerpen() if {"vrij", "reeks"} <= set(o.modi)]
        rondes = int(os.environ.get("LEERAVONTUUR_AAP_RONDES", "1")) * 60
        geboekt = 0
        echt = lopend.Lopend.boek

        def boek(st, punten, reden, sleutel=None):
            nonlocal geboekt
            geboekt += punten
            echt(st, punten, reden, sleutel)
        weg = 0
        with mock.patch.dict(os.environ, {"LEERAVONTUUR_DEBUG": "1"}), mock.patch.object(lopend.Lopend, "boek", boek):
            for _ in range(rondes):
                o = rng.choice(onderwerpen)
                alle = self.standen()
                if len(alle) >= lopend.MAX_OPEN:
                    st = rng.choice(alle)
                    weg += st.pot
                    st.laat_vallen()
                begin = VERDER if alle and rng.random() < 0.6 else naar(o.id, "Enter")
                toetsen = [rng.choice(TestAlles.POOL + [OK] * 6 + ["a", "b", "c", "3", "5"])
                           for _ in range(rng.randint(1, 120))]
                random.seed(rng.random())
                self.speel([*begin, *toetsen], opslag=self.o)
                self.assertEqual(self.saldo() + sum(s.pot for s in self.standen()) + weg, geboekt)
                for st in self.standen():
                    lopend.Lopend.laad(st)
                self.assertIsNone(self.o.probleem)


if __name__ == "__main__":
    unittest.main()
