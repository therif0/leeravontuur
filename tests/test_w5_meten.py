"""W5 (0.50): Meten: oppervlakte-eenheden vanaf L4, Formules (ruit, regelmatige veelhoek, oppervlakte van balk en
kubus, cilinder, de formule in woorden) en Schaal vanaf L5."""
import random
import unittest
from decimal import Decimal as D

from leeravontuur.kern.wiskunde.eenheden import eenheden_voor
from leeravontuur.kern.wiskunde.meetkunde import FORMULES, SCHAAL, WOORDEN

NIEUW = ["ruit_opp", "veelhoek_omtrek", "balk_opp", "kubus_opp", "cilinder_volume"]


class TestFormulesNieuw(unittest.TestCase):
    def test_berekeningen(self):
        self.assertEqual(FORMULES.bereken("ruit_opp", {"D": "6", "d": "4"}), 12)
        self.assertEqual(FORMULES.bereken("veelhoek_omtrek", {"n": 6, "z": "5"}), 30)
        self.assertEqual(FORMULES.bereken("balk_opp", {"l": "2", "b": "3", "h": "4"}), 52)
        self.assertEqual(FORMULES.bereken("kubus_opp", {"z": "3"}), 54)
        self.assertEqual(FORMULES.bereken("cilinder_volume", {"r": "2", "h": "3"}), D("37.68"))

    def test_elke_soort_geeft_een_volledige_vraag(self):
        rng = random.Random(5)
        for soort in NIEUW:
            for _ in range(20):
                v = FORMULES.maak("6", rng=rng, data={"soort": soort})
                self.assertLessEqual(len(v.tekst), 108, v.tekst)
                self.assertTrue(FORMULES.uitleg(v))
                self.assertTrue(FORMULES.tip(v))
                self.assertIsNotNone(FORMULES.oplossing(v))
                self.assertTrue(FORMULES.nakijken(v, FORMULES.lees_vraag(v, str(v.antwoord).replace(".", ","))))

    def test_lidwoord(self):
        v = FORMULES.maak("6", rng=random.Random(1), data={"soort": "balk_volume"})
        self.assertIn("Wat is het volume?", v.tekst)

    def test_denkfouten(self):
        v = FORMULES.maak("6", rng=random.Random(2), data={"soort": "balk_opp"})
        self.assertEqual(FORMULES.diagnose(v, FORMULES.bereken("balk_volume", v.data))[0], "volume_ipv_opp")
        v = FORMULES.maak("6", rng=random.Random(2), data={"soort": "kubus_opp"})
        self.assertEqual(FORMULES.diagnose(v, v.antwoord / 6)[0], "een_zijvlak")
        v = FORMULES.maak("6", rng=random.Random(2), data={"soort": "ruit_opp"})
        self.assertEqual(FORMULES.diagnose(v, 2 * v.antwoord)[0], "deel_door_2_vergeten")
        for code in ("volume_ipv_opp", "een_zijvlak"):
            self.assertIn(code, FORMULES.denkfouten)

    def test_formule_in_woorden(self):
        rng = random.Random(3)
        for _ in range(30):
            v = FORMULES.maak("6", rng=rng, data={"soort": "formule_woorden"})
            self.assertEqual(v.invoer, "meerkeuze")
            self.assertEqual(len(v.model.opties), 4)
            self.assertEqual(len(set(v.model.opties)), 4)
            self.assertEqual(v.antwoord, WOORDEN[v.data["figuur"]])
            letter = "abcd"[v.model.opties.index(v.antwoord)]
            self.assertTrue(FORMULES.nakijken(v, FORMULES.lees_vraag(v, letter)))
            self.assertIsNone(FORMULES.oplossing(v))
            self.assertTrue(FORMULES.uitleg(v))

    def test_leerlijn(self):
        self.assertNotIn("balk_opp", FORMULES.parameters("5")["soorten"])
        self.assertIn("ruit_opp", FORMULES.parameters("5")["soorten"])
        for soort in NIEUW + ["formule_woorden"]:
            self.assertIn(soort, FORMULES.parameters("6")["soorten"])

    def test_spiekbrief(self):
        tekst = "\n".join(r[0] for r in FORMULES.spiekbrief())
        for woord in ("ruit", "veelhoek", "cilinder"):
            self.assertIn(woord, tekst)
        self.assertTrue(all(len(r[0]) <= 78 for r in FORMULES.spiekbrief()))


class TestSchaalEnEenheden(unittest.TestCase):
    def test_schaal_vanaf_l5(self):
        self.assertIsNone(SCHAAL.parameters("4"))
        self.assertNotIn("schaal_zoeken", SCHAAL.parameters("5")["soorten"])
        self.assertIn("schaal_zoeken", SCHAAL.parameters("6")["soorten"])
        rng = random.Random(4)
        for _ in range(20):
            self.assertIsNotNone(SCHAAL.maak("5", rng=rng))
        v = SCHAAL.maak("6", rng=rng, data={"soort": "schaal_zoeken"})
        self.assertIsNotNone(v)

    def test_oppervlakte_in_l4(self):
        l4 = eenheden_voor("4")
        for e in ("m²", "dm²", "cm²"):
            self.assertIn(e, l4)
        for e in ("km²", "mm²", "ha"):
            self.assertNotIn(e, l4)
        self.assertIn("km²", eenheden_voor("6"))


if __name__ == "__main__":
    unittest.main()
