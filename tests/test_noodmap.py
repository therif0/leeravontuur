"""De noodmap (werk/afdrukken.md, fase 5): 5 dagen bladen, de keuzes per leerjaar, de 3 bestanden en het scherm."""

import curses
import re
import unittest
from pathlib import Path
from unittest import mock

from leeravontuur.kern import blad as B
from leeravontuur.kern import leerjaren
from leeravontuur.kern import noodmap as NM
from leeravontuur.papier import pagina
from leeravontuur.terminal import curriculum as CU
from leeravontuur.terminal.schermen import noodmap as SN

try:
    from . import test_ouder
except ImportError:
    import test_ouder

OP, NEER = curses.KEY_UP, curses.KEY_DOWN
ESC, OK, WW = test_ouder.ESC, test_ouder.OK, test_ouder.WW
STOF = SN.stof()
BRONNEN = CU.bladbronnen()


def vragen(bladen):
    return [i.vraag.sleutel for n in bladen for g in n.blad.groepen for i in g.items]


class Doos:
    """Een opslag met enkel `algemeen`."""

    def __init__(self):
        self.d = {}

    def algemeen(self, sleutel):
        return self.d.get(sleutel)

    def zet_algemeen(self, sleutel, waarde):
        self.d[sleutel] = waarde


class TestDeDagen(unittest.TestCase):
    def test_vijf_dagen_in_elk_leerjaar(self):
        """2 bladen per dag, met Frans op dag 2 en 4; geen vraag 2 keer; elke code geeft hetzelfde blad terug."""
        for jaar in "3456":
            k = NM.keuzes(Doos(), jaar, STOF)
            bladen = NM.maak(STOF, jaar, k, zaad=3)
            with self.subTest(jaar):
                frans = jaar in "56"                       # in het 3de en 4de staat Frans uit
                self.assertEqual([(n.dag, n.vaknaam) for n in bladen], [
                    (d, v) for d in NM.DAGEN for v in ("Wiskunde", "Taal", "Frans") if v != "Frans" or frans and d in (2, 4)])
                self.assertEqual(len(vragen(bladen)), len(set(vragen(bladen))))
                self.assertEqual({n.blad.keuze.aantal for n in bladen}, {NM.AANTAL})
                for n in bladen:
                    self.assertEqual(B.van_code(n.blad.code, BRONNEN), n.blad)

    def test_frans_kan_aan_in_het_derde(self):
        self.assertIn("Frans", {n.vaknaam for n in NM.maak(STOF, "3", NM.Keuzes(), zaad=1)})

    def test_elk_domein_komt_aan_bod(self):
        for vak in ("wiskunde", "taal"):
            kan = {s.naam for s in NM.stof_van(STOF, "5") if s.vak == vak}
            bladen = NM.maak([s for s in STOF if s.vak == vak], "5", NM.Keuzes(), zaad=2)
            gezien = {x for n in bladen for x in n.wat.split(" · ")}
            self.assertEqual(gezien, kan)

    def test_dag_3_heeft_een_leestekst(self):
        n = next(n for n in NM.maak(STOF, "5", NM.Keuzes(), zaad=1) if (n.dag, n.vaknaam) == (NM.TEKST_DAG, "Taal"))
        self.assertTrue(all(B.M.is_tekst(r) for b in n.blad.keuze.bronnen for r in b.regels))

    def test_niets_van_wat_uit_staat(self):
        uit = tuple(s.id for s in STOF if s.vak == "frans" or s.id in ("wiskunde.breuken", "taal.lezen"))
        self.assertIn("taal.lezen", uit)
        self.assertIn("wiskunde.breuken", uit)
        for zaad in range(3):
            for n in NM.maak(STOF, "5", NM.Keuzes(uit), zaad):
                for b in n.blad.keuze.bronnen:
                    self.assertFalse([u for u in uit if b.id == u or b.id.startswith(u + ".")], b.id)

    def test_een_domein_of_niets(self):
        een = [s for s in STOF if s.id == "wiskunde.breuken"]
        self.assertEqual([n.dag for n in NM.maak(een, "5", NM.Keuzes(), zaad=1)], list(NM.DAGEN))
        with self.assertRaisesRegex(B.BladFout, "minstens één domein"):
            NM.maak(STOF, "5", NM.Keuzes(tuple(s.id for s in STOF)))

    def test_een_domein_zonder_leerstof_kan_niet(self):
        """Procenten begint in het 5de: het staat dus niet in de lijst van het 3de."""
        for jaar, kan in ("3", False), ("5", True):
            self.assertEqual(B.kan(BRONNEN["wiskunde.procenten"], jaar), kan)


class TestDeKeuzes(unittest.TestCase):
    def test_per_leerjaar(self):
        o = Doos()
        k = NM.Keuzes(("taal.lezen",), 2, True, "2026-12-24T10:00:00")
        NM.bewaar(o, "5", k)
        self.assertEqual(NM.keuzes(o, "5", STOF), k)
        self.assertEqual(NM.keuzes(o, "6", STOF), NM.Keuzes())
        self.assertEqual(set(NM.keuzes(o, "4", STOF).uit), {s.id for s in STOF if s.vak == "frans"})

    def test_wat_kapot_is_telt_niet(self):
        o = Doos()
        for tekst in ("{", "[]", "3", "{}", '{"uit": 3, "niveau": 1, "groot": false, "gemaakt": ""}', '{"uit": [], "niveau": "x"}'):
            o.zet_algemeen(NM.SLEUTEL + "5", tekst)
            self.assertEqual(NM.keuzes(o, "5", STOF), NM.Keuzes(), tekst)


class TestDeBestanden(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bladen = NM.maak(STOF, "5", NM.Keuzes(), zaad=4)
        cls.voor, cls.achter = pagina.noodmap(cls.bladen), pagina.noodmap_antwoorden(cls.bladen, "24/12/2026")

    def test_geen_antwoord_bij_de_bladen(self):
        self.assertNotIn("Antwoord", self.voor)
        self.assertNotIn('class="antwoorden"', self.voor)
        self.assertNotIn("Alleen voor de leraar", self.voor)
        for n in self.bladen:
            self.assertIn(f"Dag {n.dag} · {n.vaknaam}", self.voor)
            self.assertIn(n.blad.code, self.voor)

    def test_het_overzicht_en_alle_antwoorden(self):
        tabel = re.search(r'<table class="overzicht">.*?</table>', self.achter, re.S).group()
        for n in self.bladen:
            self.assertIn(n.blad.code, tabel)
            self.assertIn(f"Antwoorden: Dag {n.dag} · {n.vaknaam}", self.achter)
        self.assertIn("gemaakt op 24/12/2026", self.achter)
        self.assertLess(self.achter.index("overzicht</h1>"), self.achter.index("Antwoorden: Dag 1"))


class TestHetScherm(test_ouder.OuderBasis):
    NAAR = [OK, "3", *WW, OK, "9", "9"]          # Ouder/leraar › Afdrukken › De noodmap
    UIT = [ESC] * 6

    def setUp(self):
        super().setUp()
        toon = mock.patch.object(SN.openen, "toon", return_value=True)
        self.toon = toon.start()
        self.addCleanup(toon.stop)
        self.o = self.met_wachtwoord(("Test", "5"))

    def map(self, jaar="5"):
        return Path(SN.map_van(jaar))

    def inhoud(self):
        return {p.name: p.read_text(encoding="utf-8") for p in self.map().iterdir()}

    def test_maken_openen_en_opnieuw(self):
        scherm, _ = self.speel([*self.NAAR, OK, "a", "b", OK, *self.UIT], opslag=self.o)
        self.assertIn(Path(self.docs.name), self.map().parents)
        eerste = self.inhoud()
        self.assertEqual(set(eerste), {"1 bladen.html", "2 antwoorden.html", "lees mij.txt"})
        self.assertEqual([a.args[0].name for a in self.toon.call_args_list], ["1 bladen.html", "2 antwoorden.html", "1 bladen.html"])
        self.assertTrue(self.ergens(scherm, "✔ De noodmap is klaar: 12 bladen voor 5 dagen."))
        self.assertTrue(self.ergens(scherm, "Gemaakt op "))
        self.speel([*self.NAAR, OK, ESC, *self.UIT], opslag=self.o)                       # houden
        self.assertEqual(self.inhoud(), eerste)
        with mock.patch.object(SN.openen, "toon", return_value=True), mock.patch("leeravontuur.terminal.scherm.Scherm.bevestig", return_value=True) as vraag:
            self.speel([*self.NAAR, OK, OK, *self.UIT], opslag=self.o)
        self.assertEqual(vraag.call_args_list[0].args[0], "De noodmap opnieuw maken?")
        self.assertNotEqual(self.inhoud()["1 bladen.html"], eerste["1 bladen.html"])

    def test_de_keuzes_blijven_bewaard(self):
        scherm, _ = self.speel([*self.NAAR, *[OP] * 3, OK, " ", OK, NEER, OK, NEER, OK, *self.UIT], opslag=self.o)
        k = NM.keuzes(self.o, "5", STOF)
        self.assertEqual((k.uit, k.niveau, k.groot), ((NM.stof_van(STOF, "5")[0].id,), 2, True))
        n = len(NM.stof_van(STOF, "5"))
        self.assertTrue(self.ergens(scherm, f"{n - 1} van de {n} domeinen"))
        self.speel([*self.NAAR, *[OP] * 4, OK, NEER, NEER, NEER, NEER, OK, *self.UIT], opslag=self.o)                           # het 6de heeft zijn eigen keuzes
        self.assertEqual((NM.keuzes(self.o, "6", STOF).uit, NM.keuzes(self.o, "5", STOF)), ((), k))
        self.assertTrue(self.map("6").exists())

    def test_kan_niet_bewaard_worden(self):
        with mock.patch.object(SN.openen, "schrijf", side_effect=PermissionError(13, "Geen toegang")):
            scherm, _ = self.speel([*self.NAAR, OK, *self.UIT], opslag=self.o)
        self.assertTrue(self.ergens(scherm, "De noodmap kan niet bewaard worden: Geen toegang."))
        self.assertEqual(NM.keuzes(self.o, "5", STOF).gemaakt, "")

    def test_niets_aangevinkt(self):
        NM.bewaar(self.o, "5", NM.Keuzes(tuple(s.id for s in STOF)))
        scherm, _ = self.speel([*self.NAAR, OK, *self.UIT], opslag=self.o)
        self.assertTrue(self.ergens(scherm, "Kies minstens één domein."))
        self.assertFalse(self.map().exists())

    def test_in_de_demo_wordt_niets_bewaard(self):
        with mock.patch("leeravontuur.terminal.schermen.ouder.Ouderdeel.mag_bewaren", return_value=False):
            self.speel([*self.NAAR, OK, *self.UIT], opslag=self.o)
        self.assertFalse(self.map().exists())

    def test_elk_leerjaar_heeft_zijn_map(self):
        self.assertEqual(len({self.map(j) for j in leerjaren.LEERJAREN}), len(leerjaren.LEERJAREN))


if __name__ == "__main__":
    unittest.main()
