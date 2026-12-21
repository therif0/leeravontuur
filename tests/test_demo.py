"""Demogegevens (kern/demo.py, `--demo`).

De regels die dit bewaakt: alleen met --demo komt de vraag; het demokind en de democlas krijgen echte, bruikbare
geschiedenis; ze zijn met één keuze weer weg (en alleen zij); de klok staat daarna weer gewoon; twee keer laden maakt
geen dubbele kinderen.
"""

import unittest

from leeravontuur.kern import demo as DM
from leeravontuur.kern import klok
from leeravontuur.kern.opslag import Opslag
from leeravontuur.terminal import curriculum as CU
from leeravontuur.terminal.app import App
from leeravontuur.terminal.nepscherm import NepScherm, ToetsenOp

from tests.test_ouder import OuderBasis
from tests.test_schermen import ESC, OK

THEMAS = [(d.id, d.label, list(ids)) for _, d, ids in CU.gemengd_themas()]


class TestKern(unittest.TestCase):
    def test_demokind_met_geschiedenis(self):
        o = Opslag()
        (kind,) = DM.laad(o, THEMAS)
        self.assertEqual(kind.naam, "Mila (demo)")
        n, j = o.telling(kind.id, "2000-01-01", "2100-01-01")
        self.assertGreater(n, 100)
        self.assertGreater(o.punten_saldo(kind.id), 0)
        self.assertEqual(len(o.instellingen_van(kind.id).moeilijk), 2)
        self.assertIsNone(klok._vast)  # de klok staat weer gewoon

    def test_klas_en_weg_laat_echte_kinderen_staan(self):
        o = Opslag()
        echt = o.nieuw_kind("Lien", "5")
        nieuw = DM.laad(o, THEMAS, klas=True)
        self.assertEqual(len(nieuw), len(DM.KLAS))
        self.assertEqual(DM.laad(o, THEMAS, klas=True), [])   # twee keer: geen dubbels
        self.assertEqual(len(DM.geladen(o)), len(DM.KLAS))
        self.assertEqual(DM.weg(o), len(DM.KLAS))
        self.assertEqual([k.id for k in o.kinderen()], [echt.id])
        self.assertEqual(DM.geladen(o), [])

    def test_vreemde_bewaarde_waarde(self):
        o = Opslag()
        o.zet_algemeen("demo_kinderen", "geen json")
        self.assertEqual(DM.geladen(o), [])
        self.assertEqual(DM.weg(o), 0)


class TestScherm(OuderBasis):
    def start(self, toetsen, o, demo_laden=True):
        scherm = NepScherm(toetsen)
        try:
            App(scherm, o, kleuren=False).start(demo_laden=demo_laden)
        except (ToetsenOp, SystemExit):
            pass
        return scherm

    def test_alleen_met_demo(self):
        o = self.opslag(("Lien", "5"))
        scherm = self.start([OK, ESC, ESC], o, demo_laden=False)
        self.assertFalse(self.ergens(scherm, "Demogegevens laden?"))

    def test_laden_en_weghalen(self):
        o = self.opslag(("Lien", "5"))
        scherm = self.start([OK, "1", OK, ESC, ESC], o)  # OK = het titelscherm
        self.assertTrue(self.ergens(scherm, "Demogegevens laden?"))
        self.assertTrue(self.ergens(scherm, "✔ Geladen: Mila (demo)."))
        self.assertEqual(len(o.kinderen()), 2)
        scherm = self.start([OK, "3", OK, ESC, ESC], o)        # 3 = Demo weghalen
        self.assertTrue(self.ergens(scherm, "✔ 1 demokind weggehaald."))
        self.assertEqual([k.naam for k in o.kinderen()], ["Lien"])

    def test_overslaan(self):
        o = self.opslag(("Lien", "5"))
        self.start([OK, "3", ESC, ESC], o)                     # zonder demo: 3 = Overslaan
        self.assertEqual(len(o.kinderen()), 1)


if __name__ == "__main__":
    unittest.main()
