"""Voor jou (kern/voor_jou.py): wat het kind zegt naast wat het programma meet.

De regels die dit bewaakt: te weinig antwoorden = nog niet bekend (geen oordeel); de voorstellen voor het kind
noemen nooit "zwak"; wat het programma als *oefenen* meet, komt eerst; ouder/leraar ziet zeggen en meten met een
duiding; het menu en het rapport breken nooit.
"""

import curses
import unittest

from leeravontuur.kern import klok
from leeravontuur.kern import voor_jou as VJ
from leeravontuur.kern.opslag import Opslag
from leeravontuur.kern.instellingen import Instellingen

from tests.test_ouder import WW, OuderBasis
from tests.test_schermen import ESC, OK

THEMAS = [("a", "Getallen", ["a1", "a2"]), ("b", "Breuken", ["b1"]), ("c", "Spelling", ["c1"])]


class TestKern(unittest.TestCase):
    def test_te_weinig_is_nog_niet_bekend(self):
        d = VJ.domeinen(THEMAS, {"a1": (3, 0)}, [])[0]
        self.assertEqual(d.staat, VJ.ONBEKEND)
        self.assertEqual(VJ.voorstellen([d]), [])

    def test_telling_over_de_onderwerpen_van_een_domein(self):
        d = VJ.domeinen(THEMAS, {"a1": (6, 6), "a2": (4, 3)}, [])[0]
        self.assertEqual((d.aantal, d.juist, d.staat), (10, 9, VJ.STAAT_BEHEERST))

    def test_volgorde_van_de_voorstellen(self):
        telling = {"a1": (10, 9), "b1": (10, 4), "c1": (10, 7)}
        lijst = VJ.domeinen(THEMAS, telling, ["a"])
        self.assertEqual([d.label for d in VJ.voorstellen(lijst)], ["Breuken", "Spelling"])  # beheerst: niet
        self.assertEqual(VJ.regel_voor_kind(lijst), "Voor jou: Breuken, Spelling")
        self.assertNotIn("zwak", VJ.regel_voor_kind(lijst).lower())

    def test_wat_het_kind_zegt_telt_mee(self):
        lijst = VJ.domeinen(THEMAS, {}, ["c"])
        self.assertEqual([d.label for d in VJ.voorstellen(lijst)], ["Spelling"])

    def test_duiding(self):
        tel = {"a1": (10, 10), "b1": (10, 2), "c1": (10, 2)}
        a, b, c = VJ.domeinen(THEMAS, tel, ["a", "b"])
        self.assertIn("vertrouwen", a.duiding)
        self.assertIn("helpt oefenen", b.duiding)
        self.assertIn("blinde vlek", c.duiding)

    def test_rapport_regels(self):
        lijst = VJ.domeinen(THEMAS, {"b1": (10, 2)}, ["a"])
        tekst = "\n".join(t for t, _ in VJ.rapport_regels(lijst, "Lien"))
        self.assertIn("WAT LIEN ZEGT", tekst)
        self.assertIn("Getallen", tekst)
        self.assertIn("oefenen (20 % van 10)", tekst)
        self.assertTrue(all(len(t) <= 78 for t, _ in VJ.rapport_regels(lijst, "Lien")))
        leeg = VJ.rapport_regels(VJ.domeinen(THEMAS, {}, []), "Lien")
        self.assertIn("Nog niets", leeg[1][0])

    def test_opslag_telt_per_vaardigheid(self):
        o = Opslag()
        kind = o.nieuw_kind("Lien", "5")
        self.assertEqual(o.telling_per_vaardigheid(kind.id, klok.dag()), {})


class TestScherm(OuderBasis):
    def test_hoofdmenu_en_verder_met_wat_het_kind_zegt(self):
        o = self.opslag(("Lien", "5", {"moeilijk": ["wiskunde.breuken"]}))
        scherm, _ = self.speel([OK, OK, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Voor jou: Breuken"))
        self.assertTrue(self.ergens(scherm, "voor jou: Breuken"))   # ▶ Verder (geen vorige oefening)
        scherm, _ = self.speel([OK, OK, OK, ESC, ESC], opslag=o)  # ▶ Verder opent Breuken
        self.assertTrue(self.ergens(scherm, "Breuken: wat wil je oefenen?"))

    def test_zonder_iets_geen_regel(self):
        o = self.opslag(("Lien", "5"))
        scherm, _ = self.speel([OK, OK, ESC], opslag=o)
        self.assertFalse(self.ergens(scherm, "Voor jou:"))
        self.assertTrue(self.ergens(scherm, "kies iets om te leren"))

    def test_rapport_toont_zeggen_en_meten(self):
        o = self.met_wachtwoord(("Lien", "5", {"moeilijk": ["wiskunde.breuken"]}))
        scherm, _ = self.speel([OK, "3", *WW, OK, "1", "1", "1", ESC, ESC, ESC, ESC], opslag=o)  # bovenaan
        self.assertTrue(self.ergens(scherm, "WAT LIEN ZEGT EN WAT HET PROGRAMMA MEET"))
        self.assertTrue(self.ergens(scherm, "nog te weinig geoefend om te meten"))


if __name__ == "__main__":
    unittest.main()
