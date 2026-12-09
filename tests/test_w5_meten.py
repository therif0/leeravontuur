"""W5 (0.50): Meten: oppervlakte-eenheden vanaf L4, Formules (ruit, regelmatige veelhoek, oppervlakte van balk en
kubus, cilinder, de formule in woorden) en Schaal vanaf L5."""
import random
import unittest
from decimal import Decimal as D

from leeravontuur.kern.wiskunde.eenheden import eenheden_voor
from leeravontuur.kern import reeks
from leeravontuur.kern.getal import fmt
from leeravontuur.kern.instellingen import Instellingen
from leeravontuur.kern.modellen import Meetschaal
from leeravontuur.kern.wiskunde.echt import ECHT, MatenMetEcht
from leeravontuur.kern.wiskunde.meetkunde import FORMULES, SCHAAL, WOORDEN
from leeravontuur.terminal import modellen as TM
from leeravontuur.terminal.nepscherm import NepScherm
from leeravontuur.terminal.scherm import Scherm
from leeravontuur.terminal.tekst import regels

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



class TestMetenEcht(unittest.TestCase):
    def test_elke_soort_in_elk_leerjaar(self):
        rng = random.Random(7)
        for lj in ("3", "4", "5", "6", "m1"):
            for soort in ECHT.parameters(lj)["soorten"]:
                for _ in range(30):
                    v = ECHT.maak(lj, rng=rng, data={"soort": soort})
                    self.assertLessEqual(len(v.tekst), 108, v.tekst)
                    self.assertTrue(ECHT.uitleg(v))
                    self.assertTrue(ECHT.tip(v))
                    juist = "abcd"[v.model.opties.index(v.antwoord)] if v.invoer == "meerkeuze" else \
                        str(v.antwoord).replace(".", ",")
                    self.assertTrue(ECHT.nakijken(v, ECHT.lees_vraag(v, juist)), v.tekst)

    def test_aflezen_op_een_streepje(self):
        rng = random.Random(8)
        for _ in range(100):
            v = ECHT.maak("6", rng=rng, data={"soort": "aflezen"})
            m = v.model
            self.assertIn(v.antwoord, m.streepjes())
            self.assertLessEqual(len(m.streepjes()), 9)  # past in het vak Vraag bij 80 × 24
        self.assertFalse(any(ECHT.maak("3", rng=rng, data={"soort": "aflezen"}).antwoord < 0 for _ in range(100)))

    def test_denkfouten(self):
        m = Meetschaal("thermometer", D(0), D(40), D(5), D(10), D(35), "°C")
        v = ECHT.maak("5", rng=random.Random(1), data={"soort": "aflezen"})
        v.model, v.antwoord = m, D(35)
        self.assertEqual(ECHT.diagnose(v, D(31))[0], "echt_streepje")
        v.model = Meetschaal("thermometer", D(-10), D(30), D(5), D(10), D(-5), "°C")
        v.antwoord = D(-5)
        self.assertEqual(ECHT.diagnose(v, D(5))[0], "echt_min")
        rng = random.Random(3)
        for _ in range(20):
            v = ECHT.maak("5", rng=rng, data={"soort": "bruto_netto"})
            if v.data["gevraagd"] == "netto":
                fout = D(v.data["bruto"]) + D(v.data["tarra"])
                self.assertEqual(ECHT.diagnose(v, fout)[0], "echt_bruto")
        for code in ("echt_streepje", "echt_min", "echt_bruto"):
            self.assertIn(code, ECHT.denkfouten)

    def test_bruto_netto_met_klad(self):
        v = ECHT.maak("4", rng=random.Random(4), data={"soort": "bruto_netto"})
        self.assertIsNotNone(ECHT.oplossing(v))
        self.assertIsNone(ECHT.klad_voor(ECHT.maak("4", rng=random.Random(4), data={"soort": "referentie"})))


class TestMatenGemengd(unittest.TestCase):
    def test_af_en_toe_een_vraag_in_het_echt(self):
        m = MatenMetEcht(rng=random.Random(1))
        vragen = [m.maak("5") for _ in range(200)]
        echt = [v for v in vragen if m.is_echt(v)]
        self.assertTrue(20 < len(echt) < 90)
        for v in vragen:
            self.assertEqual(reeks.vaardigheid_van(m, v), v.vaardigheid)
            self.assertTrue(m.nakijken(v, m.lees_vraag(v, "abcd"[v.model.opties.index(v.antwoord)]
                                                    if v.invoer == "meerkeuze" else
                                                    fmt(v.antwoord))))
            self.assertTrue(m.uitleg(v))
            m.kop_op_spiekbrief(v)
            m.herhaal_data(v)
        for v in echt:
            self.assertTrue(m.tips(v))
            m.oplossing_of_niets(v)
            h = m.maak_herhaling(m.herhaal_data(v), "5")
            self.assertEqual(h.vaardigheid, ECHT.id)
            self.assertEqual(h.data["soort"], v.data["soort"])

    def test_gewone_maten_blijven_onder_omzetten(self):
        from leeravontuur.kern.wiskunde.eenheden import OMZETTEN
        m = MatenMetEcht(rng=random.Random(2))
        v = next(v for v in (m.maak("5") for _ in range(50)) if not m.is_echt(v))
        self.assertEqual(reeks.vaardigheid_van(m, v), OMZETTEN.id)
        self.assertEqual(reeks.vaardigheid_van(reeks.MATEN, v), OMZETTEN.id)

    def test_niet_in_het_3de_zonder_leerlijn(self):
        self.assertTrue(ECHT.aangeboden("3"))

    def test_resultaat_met_een_vraag_in_het_echt(self):
        """Het resultaat van Maten gemengd (en Fouten opnieuw) toont een vraag in het echt zonder te crashen."""
        from leeravontuur.terminal.schermen.eenheden import MatenOefenaar
        m = MatenMetEcht(rng=random.Random(5))
        for soort in ECHT.parameters("5")["soorten"]:
            v = ECHT.maak("5", rng=random.Random(5), data={"soort": soort})
            regels = MatenOefenaar.fout_regels(0, {"o": m, "v": v, "antw": "a" if v.invoer == "meerkeuze" else "1",
                                                   "goed": False})
            self.assertIn("Vraag 1", regels[0][0])

    def test_spiekbrief_maten_en_echt(self):
        teksten = [r[0] for r in MatenMetEcht().spiekbrief()]
        self.assertIn("METEN IN HET ECHT", teksten)
        self.assertTrue(all(len(t) <= 78 for t in teksten))


class TestTekenen(unittest.TestCase):
    def test_meetschaal_tekenen(self):
        for m in (Meetschaal("thermometer", D(-10), D(30), D(5), D(10), D(-5), "°C"),
                  Meetschaal("maatbeker", D(0), D(2), D("0.25"), D(1), D("1.25"), "l"),
                  Meetschaal("weegschaal", D(0), D(2000), D(250), D(500), D(750), "g")):
            s = Scherm(NepScherm(), Instellingen(), False)
            h, b = TM.teken_model(s, 2, m, x0=4)
            self.assertEqual(h, len(m.streepjes()) + 2)
            beeld = s.win.tekst()
            self.assertIn(m.eenheid, beeld)
            self.assertIn(("◀" if m.toestel == "weegschaal" else "█" if m.toestel == "thermometer" else "≈"), beeld)

    def test_maat_blijft_bij_eenheid(self):
        for r in regels("Bruto weegt een doos koekjes 350 g. De verpakking weegt 50 g. Hoeveel weegt de inhoud?", 30):
            self.assertFalse(r.endswith(("50", "350")), r)
        self.assertEqual(regels("2 maal 3 gaan", 7), ["2 maal", "3 gaan"])


if __name__ == "__main__":
    unittest.main()
