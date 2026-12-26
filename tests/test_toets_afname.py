"""Een kind maakt een toets (E2, werk/toetsen.md): kern/toetsen/afname.py en terminal/toetsoefenaar.py.

De aapjestest: willekeurige toetsen en klikken bij elke soort vraag, en telkens het venster dicht. Na het heropenen staat er
precies hetzelfde beeld, en nergens een teken van juist of fout. LEERAVONTUUR_AAP_RONDES=20 maakt haar 20 keer zo lang."""

import curses
import json
import os
import random
import unittest
from types import SimpleNamespace
from unittest import mock

from leeravontuur.kern import punten as P
from leeravontuur.kern import reeks
from leeravontuur.kern.modellen import meerkeuze
from leeravontuur.kern.onderwerp import ONDERWERPEN
from leeravontuur.kern.opslag import Opslag
from leeravontuur.kern.taal import woordsoorten as W
from leeravontuur.kern.taal import zinsontleding as Z
from leeravontuur.kern.toetsen import afname as AF
from leeravontuur.kern.toetsen import matrijs as M
from leeravontuur.kern.toetsen import publicatie as PB
from leeravontuur.kern.toetsen import recept
from leeravontuur.terminal import keuzes as K
from leeravontuur.terminal import zinsdelen as ZD
from leeravontuur.terminal.app import App
from leeravontuur.terminal.nepscherm import NepScherm, ToetsenOp
from leeravontuur.terminal.scherm import ESC, HULP, NIET_GELEERD, TAB
from leeravontuur.terminal.toetsoefenaar import ToetsOefenaar
from leeravontuur.terminal.toezicht import Toezicht

try:
    from . import hulp  # noqa: F401 (zet de licenties uit)
except ImportError:
    import hulp  # noqa: F401

KEER = int(os.environ.get("LEERAVONTUUR_AAP_RONDES", "1"))
VORIGE, VOLGENDE = curses.KEY_PPAGE, curses.KEY_NPAGE
VERKLAPT = ("✔", "✘", "Tip", "[F1]", "Leerstof", "in de pot", "Maatje", "[F5]", "[F3]", "F3 ", "nakijken")
OPTELLEN = "wiskunde.breuken.optellen"
TAFELS = "wiskunde.hoofdrekenen.tafels"


def toets_van(*regels, leerjaar="5", zaad=1):
    m = M.Matrijs("Proef", "toets", leerjaar, tuple(r if isinstance(r, M.Regel) else M.Regel(r, ((1, 4),)) for r in regels))
    return recept.maak(m, zaad)


def per_soort():
    """Eén vraag van elke soort invoer die in een toets kan komen, als (regel, niveau, zaad)."""
    uit = {}
    for oid, o in ONDERWERPEN.items():
        r = M.Regel(oid)
        for jaar in ("5", "6", "3") if o.in_toets else ():
            if not o.aangeboden(jaar):
                continue
            for zaad in range(12):
                v = M.maak(r, jaar, M.NORMAAL, zaad)
                sleutel = v.invoer, type(v.model).__name__, v.data.get("vorm"), getattr(v.model, "kolom", None)
                if sleutel not in uit:
                    uit[sleutel] = recept.Stuk(0, M.NORMAAL, zaad, (v,)), r, jaar
    v = M.maak(M.Regel(M.E.OMZETTEN.id), "5", M.NORMAAL, 1)
    uit["eenheid"] = recept.Stuk(0, M.NORMAAL, 1, (v,)), M.Regel(M.E.OMZETTEN.id), "5"
    for tid in ("taal.lezen.teksten", "frans.lezen.teksten", "taal.zinsontleding.taaldossier"):
        r = M.Regel(tid)
        tekst = M.teksten(r, "5", M.NORMAAL)[0]
        for i, v in enumerate(M.maak_tekst(r, "5", M.NORMAAL, 1, *tekst)):
            uit.setdefault((tid, v.invoer), (recept.Stuk(0, M.NORMAAL, i, (v,)), r, "5"))
    return uit


SOORTEN = per_soort()


class Kind(unittest.TestCase):
    def setUp(self):
        self.opslag = Opslag()
        self.kind = self.opslag.nieuw_kind("Mila", "5")
        snel = mock.patch.object(AF, "BEWAAR_NA", 0.0)   # elke letter meteen bewaard
        snel.start()
        self.addCleanup(snel.stop)

    def app(self, toetsen, **maat):
        self.scherm = NepScherm(toetsen, **maat)
        app = App(self.scherm, self.opslag)
        app.activeer(self.kind)
        return app

    def maak(self, toets, toetsen, **maat):
        """Het kind speelt deze toetsen, dan gaat het venster dicht. Geeft (de afname zoals ze bewaard is, het einde)."""
        app = self.app(toetsen, **maat)
        af = AF.Afname.laad(self.opslag, self.kind.id, toets) or AF.Afname.nieuw(
            self.opslag, self.kind.id, toets, ToetsOefenaar.keuzes(app.inst))
        try:
            einde = ToetsOefenaar(app, af, Toezicht(app, ["Toets"])).maak()
        except ToetsenOp:
            einde = "dicht"
        return AF.Afname.laad(self.opslag, self.kind.id, toets), einde

    @property
    def beeld(self):
        return self.scherm.beelden[-1]


class TestAfname(Kind):
    def test_de_toets_blijft_bewaard_zoals_ze_is(self):
        t = toets_van(OPTELLEN, M.Regel(M.E.OMZETTEN.id, ((1, 2),), maat="lengte"))
        PB.bewaar(self.opslag, PB.Publicatie(t))
        terug = PB.laad(self.opslag, t.id)
        self.assertEqual((terug.toets, terug.id), (t, t.id))
        self.assertIsNone(PB.laad(self.opslag, "K7M4P"))
        self.opslag.zet_algemeen("toets:K7M4P", "{kapot")
        self.assertIsNone(PB.laad(self.opslag, "K7M4P"))

    def test_elk_antwoord_juist(self):
        t = toets_van(TAFELS)
        af, _ = self.maak(t, [])
        toetsen = []
        for i in range(af.aantal):
            toetsen += [*af.vraag(i)[1].verwacht, "\n"]
        af, einde = self.maak(t, [*toetsen, "2"])
        self.assertTrue(einde)
        self.assertEqual(af.staat, AF.INGELEVERD)
        self.assertTrue(all(s.antwoord["goed"] for s in af.staten.values()))
        self.assertTrue(af.einde)

    def test_niets_bij_de_gewone_antwoorden(self):
        """Tot het vrijgeven weet de rest van het programma niets van de toets: geen antwoord en geen herhaalvraag. Alleen het inleveren geeft punten."""
        af, _ = self.maak(toets_van(TAFELS), ["1", "\n", "2", "\n", "3", "\n", "4", "\n", "2"])
        self.assertEqual(af.staat, AF.INGELEVERD)
        self.assertEqual(self.opslag.sessies(self.kind.id), [])
        self.assertEqual(self.opslag.recente_antwoorden(self.kind.id, TAFELS, 10), [])
        self.assertEqual(self.opslag.punten_saldo(self.kind.id), P.BONUS_TOETS)
        self.assertEqual(self.opslag.herhaalbak(self.kind.id), [])

    def test_bladeren_overslaan_en_verbeteren(self):
        t = toets_van(TAFELS)
        af, _ = self.maak(t, ["7", "\n", VOLGENDE, "1", "2", VOLGENDE, VORIGE, VORIGE, VORIGE,
                              curses.KEY_BACKSPACE, "8", "\n"])
        n = af.nummers
        self.assertEqual(af.standen(), [AF.INGEVULD, AF.OVERGESLAGEN, AF.INGEVULD, AF.OVERGESLAGEN])
        self.assertEqual(af.staten[n[0]].antwoord["gegeven"], "8")
        self.assertEqual([a["gegeven"] for a in af.staten[n[0]].vorige], ["7"])
        self.assertEqual(af.staten[n[2]].antwoord["gegeven"], "12")   # weg zonder Enter: wat er staat, telt
        self.assertEqual(af.leeg(), [1, 3])
        self.assertEqual(af.nu, 1)

    def test_alles_gewist_is_geen_antwoord(self):
        af, _ = self.maak(toets_van(TAFELS), ["7", "\n", VORIGE, curses.KEY_BACKSPACE, VOLGENDE])
        self.assertIsNone(af.staten[af.nummers[0]].antwoord)
        self.assertEqual([a["gegeven"] for a in af.staten[af.nummers[0]].vorige], ["7"])

    def test_klik_op_de_balk(self):
        af, _ = self.maak(toets_van(TAFELS), [("klik_op", ("vraag", 2)), "5"])
        self.assertEqual(af.nu, 2)
        self.assertIn("○ · ▶ ·", self.beeld)

    def test_inleveren_kan_alleen_in_het_overzicht(self):
        t = toets_van(TAFELS)
        af, _ = self.maak(t, ["7", "\n", *[VOLGENDE] * 3])
        self.assertTrue(af.in_overzicht)
        self.assertIn("1 vraag ingevuld, 3 nog leeg: vraag 2, 3 en 4", self.beeld)
        af, _ = self.maak(t, ["1"])
        self.assertEqual(af.nu, 1)
        af, _ = self.maak(t, [*[VOLGENDE] * 3, VORIGE])
        self.assertEqual((af.nu, af.staat), (3, AF.BEZIG))
        af, einde = self.maak(t, [VOLGENDE, ("klik_op", ord("2"))])
        self.assertEqual((af.staat, einde), (AF.INGELEVERD, True))

    def test_stoppen_vraagt_eerst(self):
        t = toets_van(TAFELS)
        af, einde = self.maak(t, ["7", ESC, "\n"])                       # Nee, verder staat klaar
        self.assertEqual(einde, "dicht")
        af, einde = self.maak(t, [ESC, curses.KEY_LEFT, "\n"])
        self.assertFalse(einde)
        self.assertEqual((af.staat, af.staten[af.nummers[0]].antwoord["gegeven"]), (AF.BEZIG, "7"))

    def test_de_tijd_telt_per_vraag(self):
        with mock.patch.object(AF.time, "monotonic") as klok:
            klok.return_value = 100.0
            af = AF.Afname.nieuw(self.opslag, self.kind.id, toets_van(TAFELS))
            for plaats, duur in ((0, 5), (1, 3), (0, 7)):
                af.ga(plaats)
                af.vraag_getoond()
                klok.return_value += duur
                af.pauze(1)
                af.sluit_vraag()
        af = AF.Afname.laad(self.opslag, self.kind.id, af.toets)
        self.assertEqual([af.staten[n].tijd for n in af.nummers], [10, 2, 0, 0])

    def test_eigen_instellingen_blijven(self):
        self.app([])
        inst = self.opslag.instellingen_van(self.kind.id)
        t = toets_van("wiskunde.cijferen.optellen")
        self.maak(t, ["p", "r", curses.KEY_F3, "1", VOLGENDE])
        self.assertEqual(self.opslag.instellingen_van(self.kind.id), inst)

    def test_een_andere_volgorde_per_kind(self):
        t = toets_van(TAFELS, OPTELLEN, leerjaar="5")
        kinderen = [self.kind, *(self.opslag.nieuw_kind(f"Kind {i}", "5") for i in range(6))]
        nummers = [AF.Afname.nieuw(self.opslag, k.id, t).nummers for k in kinderen]
        self.assertEqual(len({tuple(sorted(n)) for n in nummers}), 1)
        self.assertGreater(len(set(nummers)), 1)      # 2 kinderen kunnen toevallig gelijk zijn (de ids zijn willekeurig), 7 niet

    def test_een_kind_wissen_wist_zijn_toetsen(self):
        t = toets_van(TAFELS)
        PB.bewaar(self.opslag, PB.Publicatie(t))
        self.maak(t, ["7", "\n"])
        self.opslag.verwijder_kind(self.kind.id)
        self.assertEqual([k for k, _ in self.opslag.algemeen_met("") if self.kind.id in k], [])
        self.assertEqual(PB.laad(self.opslag, t.id).toets, t)

    def test_onleesbaar(self):
        t = toets_van(TAFELS)
        self.maak(t, ["7", "\n"])
        sleutel = f"afname:{self.kind.id}:{t.id}:1"
        goed = json.loads(self.opslag.algemeen(sleutel))
        for fout in ("{", "[]", json.dumps({**goed, "delen": [[1, 2]]}), json.dumps({**goed, "nu": 99})):
            self.opslag.zet_algemeen(sleutel, fout)
            with self.subTest(fout=fout[:20]), self.assertRaises(AF.Onleesbaar):
                AF.Afname.laad(self.opslag, self.kind.id, t)

    def test_toetsen_die_niet_meer_passen(self):
        """Een andere versie van het programma: de vraag staat er leeg, het antwoord blijft."""
        t = toets_van(TAFELS)
        af, _ = self.maak(t, ["7", "\n"])
        af.ga(0)
        af.staat_nu.toetsen.insert(0, {"#": "bestaat niet", "v": 1})
        af.bewaar_vraag()
        af, _ = self.maak(t, [VOLGENDE])
        self.assertEqual(af.staten[af.nummers[0]].antwoord["gegeven"], "7")


class TestStil(Kind):
    """Waar het object bij het oefenen stap voor stap nakijkt, vraagt een toets meteen het hele antwoord."""

    def juist(self, regel, toetsen_voor, zaad=1):
        t = toets_van(M.Regel(regel, ((1, 1),)), zaad=zaad)
        toetsen = toetsen_voor(t.vragen[0][1][1])
        af, _ = self.maak(t, [*toetsen, "\n"])
        st = af.staten[1]
        self.assertTrue(st.antwoord and st.antwoord["goed"], (toetsen, st.antwoord, self.scherm.beelden[-2]))
        return st.antwoord

    def test_zinsdelen(self):
        def toetsen(v):
            z = v.model
            kleur = {p: lab for lab in v.data.get("delen", ("pv", "o")) for p in Z.verwacht(z, lab) or ()}
            letter = {lab: k for k, lab in ZD.LETTERS.items()}
            return [x for p, w in enumerate(z.woorden) if not w.leesteken
                    for x in ([letter[kleur[p]]] if p in kleur else []) + [curses.KEY_RIGHT]]
        a = self.juist("taal.zinsontleding", toetsen)
        self.assertIn("pv", a["extra"]["keuze"].values())

    def test_woordsoorten(self):
        def toetsen(v):
            soorten = [s for s in W.SOORTEN if s in v.data.get("soorten", W.SOORTEN)]
            return [W.CIJFER[v.model.woorden[p].soort] for p in W.gevraagd(v.model, soorten)]
        self.assertTrue(self.juist("taal.woordsoorten.aanduiden", toetsen)["extra"]["keuze"])

    def test_meteen_typen(self):
        self.juist("taal.werkwoordspelling.vt_zwak", lambda v: v.model.antwoord)
        self.juist("taal.spelling.eindletters", lambda v: v.verwacht)

    def test_staartdeling_op_papier(self):
        t = toets_van(M.Regel("wiskunde.cijferen.delen", ((1, 1),)))
        self.maak(t, [])
        self.assertIn("Pijltjes = verplaatsen", self.beeld)

    def test_leeg_ontleden_is_geen_antwoord(self):
        for regel in ("taal.zinsontleding", "taal.woordsoorten.aanduiden"):
            t = toets_van(M.Regel(regel, ((1, 1),)))
            af, _ = self.maak(t, ["\n"])
            self.assertIsNone(af.staten[1].antwoord)
            self.assertIn("Duid eerst iets aan.", self.beeld)

    def test_vraagstuk_zegt_niets_over_de_gegevens(self):
        """Bij het oefenen zegt het vraagstuk of een gegeven nodig is, en of Gevraagd klopt."""
        t = toets_van(M.Regel("wiskunde.vraagstukken.oplossen", ((1, 1),)))
        self.maak(t, [" ", curses.KEY_RIGHT, " ", curses.KEY_DOWN, " "])
        for woord in ("niet nodig", "heb je", "wordt er gevraagd", "✔", " van 2", " van 3"):
            self.assertNotIn(woord, self.beeld.split("Gegeven:")[1])

    def test_enter_heet_bewaren_waar_het_bewaart(self):
        t = toets_van(M.Regel("wiskunde.vraagstukken.oplossen", ((1, 1),)))
        self.maak(t, [])
        self.assertIn("[Enter] ok", self.beeld)
        for sleutel, woord in ((TAFELS, "[Enter] bewaren"), ("taal.woordsoorten.aanduiden", "[Enter] bewaren")):
            self.maak(toets_van(M.Regel(sleutel, ((1, 1),))), [])
            self.assertIn(woord, self.beeld)

    def test_de_stippen_komen_niet_terug(self):
        """Aantal schatten: de stippen verdwijnen na enkele seconden. Terugkomen toont ze niet opnieuw."""
        v = SimpleNamespace(**meerkeuze(("20", "40"), "20", stippen=((0, 0), (1, 1)), verdwijn_na=5))
        obj = K.MeerkeuzeInvoer(v, None)
        obj.al_bezig(0)
        self.assertFalse(obj.verborgen())
        obj.al_bezig(5)
        self.assertTrue(obj.verborgen())

    def test_het_oefenen_blijft_zoals_het_was(self):
        self.assertFalse(reeks.Hulp.EXAMEN.stil or reeks.Hulp.ALLES.stil)


class TestLeestekst(Kind):
    def test_tab_wisselt_tussen_tekst_en_vragen(self):
        r = M.Regel("taal.lezen.teksten", ((1, 1),))
        t = recept.maak(M.Matrijs("Lezen", "toets", "5", (r,)), 1)
        af, _ = self.maak(t, [VOLGENDE])
        self.assertEqual(af.nu, 1)
        self.assertIn("[PgUp PgDn] door de vragen", self.beeld)
        af, _ = self.maak(t, [TAB, VOLGENDE])
        self.assertEqual(af.nu, 1)
        self.assertIn("[PgUp PgDn] door de tekst", self.beeld)
        self.assertIn("pagina 2 van", self.beeld)
        af, _ = self.maak(t, [TAB, VOLGENDE, TAB, VOLGENDE])
        self.assertEqual(af.nu, 2)

    def test_cursor_is_nog_geen_keuze(self):
        r = M.Regel("taal.lezen.teksten", ((1, 1),))
        t = recept.maak(M.Matrijs("Lezen", "toets", "5", (r,)), 1)
        af, _ = self.maak(t, [curses.KEY_DOWN, VOLGENDE, VOLGENDE, curses.KEY_DOWN, "\n"])
        self.assertEqual(af.standen()[:3], [AF.OVERGESLAGEN, AF.OVERGESLAGEN, AF.INGEVULD])
        self.assertTrue(af.staten[af.nummers[2]].antwoord["gegeven"].startswith("b)"))


class TestAapjes(Kind):
    """Elke soort vraag, met het venster dicht na elk stukje."""

    LOS = [*"0123456789", *"abcdejnpqorstvhlmg", ",", " ", "/", ":", "-", "+", "<", "=", "\n", "\n", "\n", "\t",
           curses.KEY_UP, curses.KEY_DOWN, curses.KEY_LEFT, curses.KEY_RIGHT, curses.KEY_BACKSPACE, curses.KEY_DC,
           HULP, NIET_GELEERD, curses.KEY_F3]

    def proef(self, sleutel, rng):
        stuk, regel, jaar = SOORTEN[sleutel]
        ander = recept.Stuk(1, M.NORMAAL, 1, (M.maak(M.Regel(TAFELS), jaar, M.NORMAAL, 1),))
        t = recept.Toets(M.Matrijs("Aapjes", "toets", jaar, (regel, M.Regel(TAFELS))), (stuk, ander))
        with mock.patch.object(recept, "volgorde", lambda *_: ((1, 2),)):
            af, _ = self.maak(t, [])
        for _ in range(2):
            toetsen = [rng.choice(self.LOS) for _ in range(rng.randrange(1, 14))]
            for _ in range(3):   # een klik kan alleen op wat er nu staat
                if not self.zones():
                    break
                self.maak(t, [("klik_op", rng.choice(self.zones()))])
                self.kijk(sleutel)
                if AF.Afname.laad(self.opslag, self.kind.id, t).nu != 0:
                    self.maak(t, [VORIGE] * 2)
                    break
            af, _ = self.maak(t, toetsen)
            self.kijk(sleutel, toetsen)
            if af.staat != AF.BEZIG:   # "2" in het overzicht
                break
            voor, nu = self.beeld, af.nu
            af, _ = self.maak(t, [])   # het venster ging dicht: alles staat er weer
            self.assertEqual(*(b.replace("de vragen", "").replace("de tekst", "") for b in (self.beeld, voor)), toetsen)
            self.assertEqual(af.nu, nu)
            af, _ = self.maak(t, [VOLGENDE] if nu == 0 else [VORIGE] * nu)
            self.kijk(sleutel, toetsen)
            if af.nu != 0:
                af, _ = self.maak(t, [VORIGE] * af.nu)
        self.assertEqual(af.toets, t, "een scherm veranderde de vraag zelf")

    def zones(self):
        return [z[-1] for z in self.scherm.zones.zones if isinstance(z[-1], tuple) and z[-1][0] not in ("vraag", "kruimel")]

    def kijk(self, sleutel, toetsen=()):
        for b in self.scherm.beelden:
            for woord in VERKLAPT:
                self.assertNotIn(woord, b, (sleutel, toetsen))

    def test_elke_soort_vraag(self):
        for i, sleutel in enumerate(SOORTEN):
            for keer in range(KEER):
                with self.subTest(sleutel=sleutel, keer=keer):
                    self.setUp()
                    self.proef(sleutel, random.Random(f"{sleutel}{keer}"))


if __name__ == "__main__":
    unittest.main()
