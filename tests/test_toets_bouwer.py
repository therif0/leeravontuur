"""De leraar maakt een toets (E4, werk/toetsen.md): kern/toetsen/ontwerp.py en nakijken.py, en de schermen van --toets.

De aapjestests: willekeurige veranderingen aan een ontwerp, en willekeurige toetsen in de schermen van de leraar.
LEERAVONTUUR_AAP_RONDES=20 maakt ze 20 keer zo lang."""

import ast
import curses
import os
import random
import tempfile
import unittest
from dataclasses import replace
from datetime import date
from pathlib import Path
from unittest import mock

from leeravontuur.__main__ import lees_argumenten
from leeravontuur.kern import klok, onboarding, wachtwoord
from leeravontuur.kern.opslag import Opslag
from leeravontuur.kern.toetsen import afname as AF
from leeravontuur.kern.toetsen import controles as C
from leeravontuur.kern.toetsen import matrijs as M
from leeravontuur.kern.toetsen import nakijken as NK
from leeravontuur.kern.toetsen import ontwerp as OW
from leeravontuur.kern.toetsen import publicatie as PB
from leeravontuur.kern.toetsen import recept
from leeravontuur.terminal import curriculum as CU
from leeravontuur.terminal import nakijkoefenaar as NO
from leeravontuur.terminal.app import App
from leeravontuur.terminal.nepscherm import NepScherm, ToetsenOp
from leeravontuur.terminal.scherm import ESC
from leeravontuur.terminal.schermen import toetsdruk
from tests.test_toets_afname import SOORTEN
from tests.test_toets_kern import alle_regels, heen_en_terug

PAKKET = Path(__file__).resolve().parent.parent / "leeravontuur"
KEER = int(os.environ.get("LEERAVONTUUR_AAP_RONDES", "1"))
VORIGE, VOLGENDE, OMLAAG, LINKS, RECHTS = (curses.KEY_PPAGE, curses.KEY_NPAGE, curses.KEY_DOWN, curses.KEY_LEFT, curses.KEY_RIGHT)
ENTER = 10
OPTELLEN, HERKENNEN, LEZEN = "wiskunde.breuken.optellen", "wiskunde.breuken.herkennen", "taal.lezen.teksten"


def typ(tekst):
    return [ord(c) for c in tekst]


def sleutels(toets):
    return [v.sleutel for _, (_, v) in toets.vragen]


def ontwerp(*ids, soort="toets", titel="Breuken"):
    o = OW.nieuw(soort, "5", titel=titel)
    o.kies_stof([M.Regel(i) for i in ids])
    o.stel_samen()
    return o


class Kern(unittest.TestCase):
    def setUp(self):
        self.opslag = Opslag()
        self.addCleanup(self.opslag.sluit)

    def test_wat_nagekeken_is_blijft(self):
        """Een vraag meer of minder: alleen wat er niet meer in past, gaat weg."""
        o = ontwerp(OPTELLEN, HERKENNEN)
        voor = set(sleutels(o.toets))
        self.assertEqual(o.zet(0, OW.VRAGEN, 1), "")
        o.stel_samen()
        na = set(sleutels(o.toets))
        self.assertEqual((voor <= na, len(na - voor)), (True, 1))
        o.zet(0, OW.VRAGEN, -1)
        o.zet(0, OW.VRAGEN, -1)
        o.stel_samen()
        self.assertLess(set(sleutels(o.toets)), na)
        self.assertEqual(o.toets.matrijs.regels, o.matrijs.regels)

    def test_een_onderwerp_erbij_houdt_de_rest(self):
        o = ontwerp(OPTELLEN)
        voor = set(sleutels(o.toets))
        o.kies_stof([M.Regel(HERKENNEN), M.Regel(OPTELLEN), M.Regel(LEZEN)])
        self.assertEqual([r.totaal for r in o.regels], [5, 20, 1])
        o.stel_samen()
        self.assertLess(voor, set(sleutels(o.toets)))

    def test_een_andere_vraag(self):
        """Hetzelfde onderwerp en niveau op dezelfde plaats; de rest blijft; en je krijgt niet meteen terug wat je wegdeed."""
        o = ontwerp(OPTELLEN)
        for _ in range(6):
            voor, weg = o.toets.stukken, o.toets.stukken[3].vragen[0].sleutel
            o.zag(3)
            self.assertTrue(o.andere(3))
            na = o.toets.stukken
            self.assertEqual([i for i in range(len(na)) if na[i] != voor[i]], [3])
            self.assertEqual((na[3].regel, na[3].niveau), (voor[3].regel, voor[3].niveau))
            self.assertNotIn(na[3].vragen[0].sleutel, o.weg)
            self.assertIn(weg, o.weg)
            self.assertFalse(o.standen()[3])
        self.assertEqual(len(set(sleutels(o.toets))), 20)

    def test_een_andere_tekst(self):
        """Bij een leestekst wisselt de hele tekst, met al zijn vragen."""
        o = ontwerp(LEZEN)
        tekst = o.toets.stukken[0].tekst
        self.assertTrue(o.andere(4))
        self.assertNotEqual(o.toets.stukken[0].tekst, tekst)
        self.assertEqual(o.nr, 0)

    def test_een_vraag_weg(self):
        o = ontwerp(OPTELLEN, HERKENNEN)
        n = len(o.plaatsen)
        weg = sleutels(o.toets)[2]
        self.assertTrue(o.haal_weg(2))
        self.assertEqual((len(o.plaatsen), weg in sleutels(o.toets), o.toets.matrijs.regels == o.matrijs.regels), (n - 1, False, True))
        while len(o.plaatsen) > 1:
            self.assertTrue(o.haal_weg(0))
        self.assertEqual(len(o.regels), 1)      # het andere onderwerp is mee weg
        self.assertFalse(o.haal_weg(0))         # nooit een lege toets

    def test_te_weinig_verschillende_vragen(self):
        """+ stopt met een melding, voor de vragen op zijn."""
        weinig = min((r for r in alle_regels("5") if M.is_tekst(r)), key=lambda r: len({t for t, _ in M.teksten(r, "5", M.NORMAAL)}))
        o = ontwerp(weinig.vaardigheid)
        meldingen = [o.zet(0, OW.VRAGEN, 1) for _ in range(OW.MEEST_VRAGEN + 1)]
        self.assertTrue(meldingen[-1])
        o.stel_samen()

    def test_een_niveau_dat_er_niet_is(self):
        r = next(r for r in alle_regels("5") if M.MAKKELIJK not in M.niveaus(r, "5"))
        self.assertIn("niveau", ontwerp(r.vaardigheid).zet(0, M.MAKKELIJK, 1))

    def test_de_tijdslimiet_volgt_de_raming_tot_de_leraar_kiest(self):
        o = ontwerp(OPTELLEN)
        o.reken_limiet()
        eerst = o.limiet
        o.zet(0, OW.VRAGEN, -10)
        o.zet(0, OW.VRAGEN, 0)
        o.reken_limiet()
        self.assertLess(o.limiet, eerst)
        o.limiet, o.eigen_limiet = 17, True
        o.zet(0, OW.VRAGEN, 5)
        o.reken_limiet()
        self.assertEqual(o.limiet, 17)
        o = ontwerp(OPTELLEN, soort="overhoring")
        o.reken_limiet()
        self.assertIsNone(o.limiet)

    def test_een_andere_soort_of_een_ander_leerjaar(self):
        """Een nieuw voorstel; wat in dat leerjaar niet bestaat, valt weg."""
        o = ontwerp(OPTELLEN, HERKENNEN)
        o.kies_soort("overhoring", "3", ())
        self.assertTrue(all(M.NORMAAL in M.niveaus(r, "3") for r in o.regels))
        self.assertIsNone(o.toets)
        for jaar in ("3", "4", "5", "6", "m1", "m2"):
            o.kies_soort("examen", jaar, ())

    def test_het_ontwerp_blijft_bewaard(self):
        o = ontwerp(OPTELLEN, LEZEN)
        o.zag(2)
        o.van, o.tot = OW.moment(date(2027, 1, 12), (9, 0)), OW.moment(date(2027, 1, 12), (9, 15))
        o.bewaar(self.opslag)
        self.assertEqual(OW.alle(self.opslag), [o])
        self.assertTrue(o.toets.id)
        self.assertEqual(OW.alle(self.opslag)[0].toets.id, o.toets.id)
        self.opslag.zet_algemeen("toetsontwerp:x", "{kapot")
        self.opslag.zet_algemeen("toetsontwerp:y", "[1]")
        self.assertEqual(len(OW.alle(self.opslag)), 1)

    def test_publiceren(self):
        o = ontwerp(OPTELLEN)
        o.bewaar(self.opslag)
        p = o.publiceer(self.opslag)
        self.assertEqual((OW.alle(self.opslag), PB.alle(self.opslag), PB.laad(self.opslag, p.id)), ([], [p], p))
        self.assertEqual(p.toets.matrijs.titel, "Breuken")

    def test_de_volgorde_kiezen(self):
        """Dezelfde vragen met andere nummers, en wat nagekeken is, blijft dat. Vooraf staan ze door elkaar."""
        o = ontwerp(OPTELLEN, HERKENNEN)
        self.assertEqual((o.volgorde, o.toets.matrijs.volgorde), (M.GEMENGD, M.GEMENGD))
        voor = sleutels(o.toets)
        o.zag(3)
        o.kies_volgorde(M.PER_ONDERWERP)
        self.assertEqual((sorted(sleutels(o.toets)), sleutels(o.toets) == voor, o.standen().count(True)), (sorted(voor), False, 1))
        self.assertEqual([s.regel for s in o.toets.stukken], sorted(s.regel for s in o.toets.stukken))
        o.kies_volgorde(M.GEMENGD)
        self.assertEqual(sleutels(o.toets), voor)

    def test_een_toets_van_voor_de_volgorde(self):
        """Een variant B volgt de eerste toets; een kopie krijgt de gewone volgorde. Een ontwerp dat al bezig was ook, met dezelfde vragen."""
        o = ontwerp(OPTELLEN, HERKENNEN)
        o.volgorde = ""
        p = o.publiceer(self.opslag)
        self.assertEqual((p.toets.matrijs.volgorde, OW.variant_b(p).volgorde), ("", ""))
        k = OW.kopie(p, "Later").af()
        self.assertEqual((k.matrijs.volgorde, sorted(sleutels(k))), (M.GEMENGD, sorted(sleutels(p.toets))))

    def test_variant_b(self):
        """Zelfde matrijs, andere vragen, een ander ID, dezelfde titel met een B."""
        p = ontwerp(OPTELLEN, HERKENNEN, LEZEN).publiceer(self.opslag)
        b = OW.variant_b(p)
        b.stel_samen()
        self.assertEqual(b.matrijs, p.toets.matrijs)
        self.assertFalse(set(sleutels(b.toets)) & set(sleutels(p.toets)))
        self.assertFalse(b.haal_weg(0))
        self.assertNotIn(C.STOP, [c.staat for c in b.controleer(self.opslag)])
        q = b.publiceer(self.opslag)
        self.assertNotEqual(q.id, p.id)
        self.assertEqual((PB.naam(q), PB.laad(self.opslag, q.id).variant_van), ("Breuken · B", p.id))

    def test_een_kopie_heeft_een_eigen_titel_en_id(self):
        p = ontwerp(OPTELLEN).publiceer(self.opslag)
        zelfde = OW.kopie(p, "Breuken")
        self.assertIn(C.STOP, [c.staat for c in zelfde.controleer(self.opslag)])
        o = OW.kopie(p, "Breuken 2")
        self.assertNotIn(C.STOP, [c.staat for c in o.controleer(self.opslag)])
        self.assertEqual(sleutels(o.toets), sleutels(p.toets))
        q = o.publiceer(self.opslag)
        self.assertNotEqual(q.id, p.id)
        self.assertEqual(PB.laad(self.opslag, p.id), p)

    def test_een_ander_uur_houdt_het_id(self):
        p = ontwerp(OPTELLEN).publiceer(self.opslag)
        q = PB.verander(self.opslag, p, van=OW.moment(date(2027, 1, 12), (9, 0)), tot=OW.moment(date(2027, 1, 12), (9, 15)))
        self.assertEqual((q.id, len(PB.alle(self.opslag)), PB.laad(self.opslag, p.id).van), (p.id, 1, q.van))

    def test_het_overzicht_zegt_wat_scheelt(self):
        o = ontwerp(OPTELLEN)
        verslag = C.verslag(o.controleer(self.opslag))
        self.assertIn((C.LET_OP, "Je keek 20 van de 20 vragen nog niet na."), verslag)
        self.assertEqual(sum(s == C.NIET for s, _ in verslag), 1)
        for i in range(20):
            o.zag(i)
        self.assertIn((C.GOED, "alle vragen nagekeken"), C.verslag(o.controleer(self.opslag)))
        self.assertEqual({c.id for c in o.controleer(self.opslag)}, set(C.IN_ORDE))

    def test_uren(self):
        goed = {"9": (9, 0), "9.00": (9, 0), "09:05": (9, 5), "9u30": (9, 30), "0930": (9, 30), "13.30 u": (13, 30), "9 u": (9, 0)}
        self.assertEqual({t: OW.uur(t) for t in goed}, goed)
        for t in ("", "24.00", "9.60", "negen", "9.5", "-3"):
            self.assertIsNone(OW.uur(t), t)
        d = PB.moment(OW.moment(date(2027, 1, 12), (9, 5)))
        self.assertEqual((d.day, d.hour, d.minute, d.tzinfo is None), (12, 9, 5, False))

    def test_hoe_ver_de_kinderen_staan(self):
        mila, tom = self.opslag.nieuw_kind("Mila", "5"), self.opslag.nieuw_kind("Tom", "5")
        r = M.Regel(OPTELLEN, menu=OPTELLEN)
        self.assertEqual(OW.stand(self.opslag, [], r), "")
        self.assertEqual(OW.stand(self.opslag, [mila], r), OW.NIET_GEZIEN)
        ses = self.opslag.start_sessie(mila.id, "reeks", OPTELLEN, "5")
        self.opslag.bewaar_antwoord(ses, mila.id, OPTELLEN, "5", "reeks", "x:1", "1/2 + 1/4", "3/4", True, 1000)
        self.assertEqual(OW.stand(self.opslag, [mila], r), OW.GEOEFEND)
        inst = self.opslag.instellingen_van(tom.id)
        inst.niet_geleerd = {OPTELLEN: ""}
        self.opslag.bewaar_instellingen(tom.id, inst)
        self.assertEqual(OW.stand(self.opslag, [mila, tom], r), "geoefend 1 · nog niet geleerd 1")

    def test_aap(self):
        """Willekeurig sleutelen aan een ontwerp: de toets past altijd bij de matrijs, met alleen verschillende vragen, en het
        recept maakt ze opnieuw."""
        for zaad in range(12 * KEER):
            rng = random.Random(zaad)
            jaar = rng.choice(("3", "4", "5", "6"))
            kan = alle_regels(jaar)
            o = OW.nieuw(rng.choice(list(M.SOORTEN)), jaar, titel="Aap")
            o.zaad = zaad
            o.kies_stof(rng.sample(kan, rng.randint(1, 4)))
            with self.subTest(zaad=zaad, regels=[r.vaardigheid for r in o.regels]):
                for _ in range(25):
                    wat = rng.randrange(6)
                    if wat <= 1:
                        i = rng.randrange(len(o.regels))
                        o.zet(i, rng.choice([OW.VRAGEN, OW.PUNTEN, *M.niveaus(o.regels[i], jaar)]), rng.choice((1, 1, -1)))
                    elif wat == 2:
                        o.kies_stof([*rng.sample(o.regels, rng.randint(1, len(o.regels))),
                                     *(r for r in rng.sample(kan, 1) if (r.vaardigheid, r.maat) not in {
                                         (x.vaardigheid, x.maat) for x in o.regels})])
                    elif o.matrijs.regels:
                        o.stel_samen()
                        nr = rng.randrange(len(o.plaatsen))
                        (o.zag, o.andere, o.haal_weg)[wat - 3](nr)
                        self.kijk_na(o)
                self.assertEqual(OW.lees(self.gepakt(o)), o)

    def gepakt(self, o):
        o.bewaar(self.opslag)
        return self.opslag.algemeen(f"{OW.ONTWERP}:{o.id}")

    def kijk_na(self, o):
        t = o.toets
        self.assertEqual(t.matrijs.regels, o.matrijs.regels)
        for i, r in enumerate(t.matrijs.regels):
            for niveau, n in r.aantal:
                self.assertEqual(sum((s.regel, s.niveau) == (i, niveau) for s in t.stukken), n)
        los = [s.vragen[0].sleutel for s in t.stukken if not s.tekst]
        teksten = [(s.regel, s.tekst) for s in t.stukken if s.tekst]
        self.assertEqual((len(set(los)), len(set(teksten))), (len(los), len(teksten)))
        self.assertEqual(heen_en_terug(o.af()).id, o.af().id)


class Denkfouten(unittest.TestCase):
    def test_het_voorbeeld_van_het_plan(self):
        o = M.onderwerp(M.Regel(OPTELLEN), "5")
        for zaad in range(400):
            v = M.maak(M.Regel(OPTELLEN), "5", M.NORMAAL, zaad)
            if "+" in v.tekst and v.invoer == "breuk" and (fouten := NK.denkfouten(o, v)):
                self.assertTrue(any("noemer" in wat for _, wat in fouten), fouten)
                return
        self.fail("geen enkele optelling met een denkfout")

    def test_nooit_het_juiste_antwoord(self):
        """Bij elk onderwerp: wat er staat, keurt het programma echt af, met die denkfout."""
        met = 0
        for r in alle_regels("5"):
            if M.is_tekst(r):
                continue
            o = M.onderwerp(r, "5")
            for zaad in range(4):
                v = M.maak(r, "5", M.NORMAAL, zaad)
                fouten = NK.denkfouten(o, v)
                met += bool(fouten)
                self.assertLessEqual(len(fouten), NK.MEEST)
                for tekst, _ in fouten:
                    kaal = tekst.removesuffix(f" {v.eenheid}") if v.eenheid else tekst
                    self.assertFalse(o.nakijken(v, o.lees_vraag(v, kaal)), (r.vaardigheid, v.tekst, tekst))
        self.assertGreater(met, 150)


class Schermen(unittest.TestCase):
    def setUp(self):
        self.opslag = Opslag()
        self.addCleanup(self.opslag.sluit)
        self.kind = self.opslag.nieuw_kind("Mila", "5")
        onboarding.klaar(self.opslag)
        self.opslag.zet_ouder_wachtwoord(wachtwoord.maak("geheim"))

    def speel(self, toetsen, id_="", **maat):
        """--toets met deze toetsen. Geeft alle beelden."""
        self.scherm = NepScherm(toetsen, **maat)
        app = App(self.scherm, self.opslag)
        app.oeps = self.fout
        try:
            app.start(toets=id_)
        except ToetsenOp:
            pass
        return self.scherm.beelden

    def fout(self, e):
        raise e

    NAAR_LERAAR = [ord("2"), *typ("geheim"), ENTER]

    def bouw(self, *erna, onderwerpen=2, titel="Breuken 4"):
        """Nieuwe toets · toets · Mila · 5de · titel · Wiskunde: de eerste onderwerpen · verder; dan staat de matrijs er."""
        kies = [ord(" "), OMLAAG] * onderwerpen
        return self.speel([*self.NAAR_LERAAR, ord("1"), ENTER, ENTER, ENTER, *typ(titel), ENTER, ord("1"), *kies, ENTER, ENTER, *erna])

    def test_van_begin_tot_id(self):
        """Een leraar neemt het voorstel, kijkt alles na en publiceert; het kind opent de toets met het ID."""
        beelden = self.bouw(ENTER, *[VOLGENDE] * 20, ENTER, ENTER, LINKS, ENTER, ENTER)
        p, = PB.alle(self.opslag)
        self.assertIn(f"Haar ID is  {p.id}", beelden[-1] + beelden[-2])
        self.assertEqual((p.toets.matrijs.titel, len(p.toets.vragen), p.toets.matrijs.limiet % 5), ("Breuken 4", 20, 0))
        self.assertTrue(any("alle vragen nagekeken" in b for b in beelden))
        self.assertEqual(OW.alle(self.opslag), [])
        beelden = self.speel([*typ(p.id.lower()), ENTER, ord("1"), ENTER, *typ("geheim"), ENTER], id_="ZZZZZ")
        self.assertTrue(any("ZZZZZ staat niet op deze computer" in b for b in beelden))
        self.assertEqual(AF.van_toets(self.opslag, p.id), {self.kind.id})

    def test_het_venster_dicht_bij_elke_stap(self):
        """Verder werken begint waar de leraar was."""
        self.bouw(ENTER, VOLGENDE, VOLGENDE, VOLGENDE)
        o, = OW.alle(self.opslag)
        self.assertEqual((o.stap, o.nr, len(o.nagekeken)), (OW.NAKIJKEN, 3, 4))
        beelden = self.speel([*self.NAAR_LERAAR, ENTER, ENTER, ENTER])
        self.assertIn("vraag 4 van 20", beelden[-1])

    def test_andere_vraag_en_weg(self):
        beelden = self.bouw(ENTER, ord("w"), ord("X"))
        o, = OW.alle(self.opslag)
        self.assertEqual(len(o.plaatsen), 19)
        self.assertTrue(any("Dit is een andere." in b for b in beelden))
        self.assertIn("vraag 1 van 19", beelden[-1])

    def test_meer_en_minder(self):
        self.bouw(ord("+"), RECHTS, ord("-"), OMLAAG, RECHTS, RECHTS, ("klik_op", ("cel", 1, 0)), ord("-"), ENTER)
        o, = OW.alle(self.opslag)
        self.assertEqual([r.totaal for r in o.regels], [10, 9])

    def test_een_dubbele_titel(self):
        self.bouw(ENTER, *[VOLGENDE] * 20, ENTER, ENTER, LINKS, ENTER)
        beelden = self.bouw()
        self.assertTrue(any("Er is al een toets met de titel Breuken 4" in b for b in beelden))

    def test_een_vast_uur(self):
        self.bouw(ENTER, *[VOLGENDE] * 20, ord("1"), ord("2"), ENTER, ENTER, ENTER)
        o, = OW.alle(self.opslag)
        van, tot = PB.moment(o.van), PB.moment(o.tot)
        self.assertEqual(((van.hour, van.minute), (tot.hour, tot.minute), van.date()), ((9, 0), (9, 15), klok.nu().date()))

    def test_een_eigen_tijdslimiet(self):
        beelden = self.bouw(ENTER, *[VOLGENDE] * 20, ord("2"), 127, 127, 127, *typ("45"), ENTER)
        o, = OW.alle(self.opslag)
        self.assertEqual((o.limiet, o.eigen_limiet), (45, True))
        self.assertIn("45 minuten", beelden[-1])

    def test_de_proefrit_bewaart_niets(self):
        """Het kind en de databank merken er niets van; ook niet als de leraar halfweg stopt."""
        p = ontwerp(OPTELLEN).publiceer(self.opslag)
        voor = self.opslag.algemeen_met("")
        for toetsen in ([*[VOLGENDE] * 20, ord("2")], [*typ("1/2"), VOLGENDE, ESC, LINKS, ENTER]):
            beelden = self.speel([*self.NAAR_LERAAR, ord("2"), ord("1"), ord("5"), *toetsen])
            self.assertIn("Er is niets bewaard.", beelden[-1])
            self.assertIn("De raming voor een kind is", beelden[-1])
        self.assertEqual(self.opslag.algemeen_met(""), voor)
        self.assertEqual((self.opslag.antwoorden(self.kind.id), AF.van_toets(self.opslag, p.id)), ([], set()))

    def test_de_volgorde_op_het_scherm(self):
        beelden = self.bouw(ENTER, *[VOLGENDE] * 20, ord("3"), ord("2"), ENTER, ENTER, LINKS, ENTER, ENTER)
        self.assertTrue(any("3. Volgorde" in b and "door elkaar" in b for b in beelden))
        self.assertTrue(any("Volgorde    per onderwerp" in b for b in beelden))
        self.assertEqual([p.toets.matrijs.volgorde for p in PB.alle(self.opslag)], [M.PER_ONDERWERP])

    def test_een_heel_domein_aanvinken(self):
        """D, of een klik op de titel van het domein. Nog eens = weer uit."""
        naar = [*self.NAAR_LERAAR, ord("1"), ENTER, ENTER, ENTER, *typ("Domein"), ENTER, ord("1")]
        getallen = len(next(d for d in CU.domeinen() if d.id == "wiskunde.getallen").onderwerpen)
        eerste = self.speel([*naar, ord("d")])[-1]
        self.assertEqual((eerste.count("[x]"), "[D] heel domein" in eerste), (eerste.split("HOOFDREKENEN")[0].count("[ ]") + eerste.count("[x]"), True))
        self.assertGreaterEqual(eerste.count("[x]"), min(getallen, 4))
        self.assertEqual(self.speel([*naar, ("klik_op", ("groep", 0))])[-1].count("[x]"), eerste.count("[x]"))
        self.assertEqual(self.speel([*naar, ord("d"), ord("d")])[-1].count("[x]"), 0)
        self.assertEqual(self.speel([*naar, ord("d"), ord(" "), ord("d")])[-1].count("[x]"), eerste.count("[x]"))

    def test_variant_b_en_kopie(self):
        ontwerp(OPTELLEN).publiceer(self.opslag)
        self.speel([*self.NAAR_LERAAR, ord("2"), ord("1"), ord("7"), ord("1"), *[VOLGENDE] * 20, ENTER, ENTER, LINKS, ENTER, ENTER])
        self.assertEqual([PB.naam(p) for p in PB.alle(self.opslag)].count("Breuken · B"), 1)
        eerste = next(i for i, p in enumerate(PB.alle(self.opslag)) if not p.variant_van)
        beelden = self.speel([*self.NAAR_LERAAR, ord("2"), ord("1") + eerste, ord("7"), ord("2"), *typ(" 2"), ENTER])
        self.assertIn("Breuken 2", beelden[-1])
        self.assertEqual([o.titel for o in OW.alle(self.opslag)], ["Breuken 2"])

    def test_afdrukken(self):
        """De toets, de sleutel en allebei: 3 bestanden met het ID in de naam. De letters blijven gekozen."""
        p = ontwerp(OPTELLEN).publiceer(self.opslag)
        naar = [*self.NAAR_LERAAR, ord("2"), ord("1"), ord("6")]
        with tempfile.TemporaryDirectory() as map_, mock.patch.dict(os.environ, LEERAVONTUUR_DOCUMENTEN=map_), \
                mock.patch.object(toetsdruk.openen, "toon", return_value=True):
            beelden = self.speel([*naar, ord("4"), ord("1"), ENTER, ord("2"), ENTER, ord("3"), ENTER])
            paden = sorted(Path(map_).rglob("*.html"))
            self.assertEqual(sorted(x.name for x in paden), sorted(f"{w}-{p.id}.html" for w in toetsdruk.WAT))
            self.assertTrue(all("class=groot" in x.read_text("utf-8") for x in paden))
            with mock.patch.object(toetsdruk.openen, "bewaar", side_effect=PermissionError(13, "Geen toegang")):
                fout = self.speel([*naar, ord("1"), ENTER, ESC])
        self.assertTrue(any("Dezelfde vragen, nummers en punten als op het scherm" in b for b in beelden))
        self.assertTrue(any("toont alle antwoorden" in b for b in beelden))
        self.assertTrue(any("Bewaren lukte niet: Geen toegang" in b for b in fout))

    def test_wissen_kan_niet_als_een_kind_begon(self):
        p = ontwerp(OPTELLEN).publiceer(self.opslag)
        AF.Afname.nieuw(self.opslag, self.kind.id, p.toets)
        beelden = self.speel([*self.NAAR_LERAAR, ord("2"), ord("1"), ord("0")])
        self.assertIn("Er begonnen al kinderen aan", beelden[-1])
        self.assertTrue(PB.alle(self.opslag))

    def test_wissen(self):
        ontwerp(OPTELLEN).publiceer(self.opslag)
        ontwerp(OPTELLEN, titel="Half").bewaar(self.opslag)
        self.speel([*self.NAAR_LERAAR, ord("2"), ord("1"), ord("2"), LINKS, ENTER, ord("1"), ord("9"), LINKS, ENTER])
        self.assertEqual((OW.alle(self.opslag), PB.alle(self.opslag)), ([], []))

    def test_veel_toetsen(self):
        """Hoogstens 10 keuzes op een scherm; de oudere staan op de volgende."""
        toets = ontwerp(OPTELLEN).af()
        for i in range(20):
            m = replace(toets.matrijs, titel=f"Toets {i:02}")
            PB.bewaar(self.opslag, PB.Publicatie(recept.Toets(m, toets.stukken), gemaakt=f"2026-12-{i + 1:02}T09:00:00+01:00"))
        beelden = self.speel([*self.NAAR_LERAAR, ord("2"), ord("9"), ord("9"), ord("5")])
        self.assertTrue(any("Toets 19" in b for b in beelden))
        self.assertIn("Toets 00", beelden[-2])
        self.assertIn("Toets 04", beelden[-1])

    def test_zonder_wachtwoord_geen_toetsen(self):
        beelden = self.speel([ord("2"), *typ("fout"), ENTER, ESC])
        self.assertFalse(any("Nieuwe toets" in b for b in beelden))

    def test_de_startargumenten(self):
        a = lees_argumenten(["--toetsid", "K7M4P"])
        self.assertEqual((a.toetsid, a.toets, lees_argumenten(["--toets"]).toets), ("K7M4P", False, True))

    def test_elk_onderwerp_kan_in_de_stof(self):
        """Wat in een toets kan, staat precies één keer in de lijst van een vak."""
        for jaar in ("3", "4", "5", "6"):
            lijst = [(r.vaardigheid, r.maat) for v in CU.VAKKEN for _, rij in CU.toets_stof(v, jaar) for _, r in rij]
            moet = {(r.vaardigheid, r.maat) for r in alle_regels(jaar)}
            self.assertEqual((len(set(lijst)), moet - set(lijst)), (len(lijst), set()))

    def test_nakijken_toont_elke_soort_vraag(self):
        """De vraag zoals het kind ze ziet, met het juiste antwoord en de uitwerking ernaast; nergens een ✘."""
        for hoogte in (30, 40):
            for sleutel, (stuk, regel, jaar) in SOORTEN.items():
                with self.subTest(sleutel=str(sleutel), hoogte=hoogte):
                    toets = recept.Toets(M.Matrijs("Proef", "toets", jaar, (regel,)), (stuk,))
                    scherm = NepScherm([curses.KEY_RESIZE, VOLGENDE], hoogte=hoogte)
                    zag = []
                    uit = NO.NakijkOefenaar(App(scherm, self.opslag), ["Toetsen", "Proef"], toets, lambda: [True], zag.append).toon(0)
                    self.assertEqual((uit, zag), ((NO.KLAAR, 0), [0]))
                    self.assertIn("Juist:", scherm.beelden[-1])
                    self.assertNotIn("✘", scherm.beelden[-1])
                    self.assertIn("andere vraag", scherm.beelden[-1])

    def test_aap(self):
        """Willekeurige toetsen in de schermen van de leraar: nooit een fout, en elk ontwerp blijft leesbaar."""
        kan = [ENTER, ENTER, ENTER, ESC, ord(" "), ord("+"), ord("-"), ord("1"), ord("2"), ord("3"), ord("4"), ord("w"), ord("x"), ord("p"),
               ord("t"), 9, OMLAAG, OMLAAG, curses.KEY_UP, LINKS, RECHTS, VOLGENDE, VOLGENDE, VORIGE, ("scroll", 1), curses.KEY_RESIZE]
        for zaad in range(6 * KEER):
            rng = random.Random(zaad)
            with self.subTest(zaad=zaad):
                self.bouw(*rng.choices(kan, k=60), onderwerpen=rng.randint(1, 4), titel=f"Aap {zaad}")
                self.speel([*self.NAAR_LERAAR, *rng.choices(kan, k=120)])
                for sleutel, tekst in self.opslag.algemeen_met(OW.ONTWERP):
                    self.assertIsNotNone(OW.lees(tekst), sleutel)


class Woorden(unittest.TestCase):
    def test_ouder_of_leraar(self):
        """Een toets is ook voor thuis: nergens alleen "leraar", behalve waar het echt over een klas gaat."""
        klas = ("toetsmap van je leraar", "Die kiest een toetswachtwoord op zijn computer")
        for pad in [p for m in ("terminal", "kern/toetsen") for p in (PAKKET / m).rglob("toe[tz]*.py")]:
            boom = ast.parse(pad.read_text(encoding="utf-8"))
            uitleg = {id(n.body[0].value) for n in ast.walk(boom) if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and isinstance(n.body[0], ast.Expr)}
            for n in ast.walk(boom):
                if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in uitleg and not any(k in n.value for k in klas):
                    self.assertNotRegex(n.value, r"(?<!ouder/)(?<!ouder of )\bleraar\b", pad.name)


if __name__ == "__main__":
    unittest.main()
