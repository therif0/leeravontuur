"""W6 (0.51): het rasterveld (B5), Meetkunde › Spiegelen en Meetkunde › Figuren."""
import random
import unittest

from leeravontuur.kern.instellingen import Instellingen
from leeravontuur.kern.modellen import Grondplan, Rasterveld, lees_raster, raster_tekst
from leeravontuur.kern.wiskunde import figuren as F
from leeravontuur.kern.wiskunde.spiegelen import SPIEGELEN, lees, spiegel
from leeravontuur.terminal import modellen as TM
from leeravontuur.terminal.nepscherm import NepScherm
from leeravontuur.terminal.rasterveld import RasterInvoer
from leeravontuur.terminal.scherm import ENTER_TOETS, Scherm
from leeravontuur.terminal.vraag_object import INVOER_VAK
from leeravontuur.terminal.werkwijze import INVOER


class TestRasterveld(unittest.TestCase):
    def test_tekst_heen_en_terug(self):
        self.assertEqual(raster_tekst({(1, 3), (0, 3)}), "0,3 1,3")
        self.assertEqual(lees_raster("1,3 0,3"), "0,3 1,3")
        self.assertIsNone(lees_raster(""))
        self.assertIsNone(lees_raster("6 vakjes gekleurd"))
        self.assertEqual(lees_raster("de groene vakjes (rij,kolom: 1,3 0,3)"), "0,3 1,3")

    def test_geregistreerd(self):
        self.assertIn("raster", INVOER)
        self.assertIn("raster", INVOER_VAK)

    def test_kleuren_met_toetsen_en_klik(self):
        v = SPIEGELEN.maak("4", rng=random.Random(1), data={"soort": "spiegel_v"})
        obj = RasterInvoer(v, SPIEGELEN)
        self.assertIsNone(obj.toets(ENTER_TOETS))  # nog niets gekleurd
        self.assertTrue(obj.melding)
        for vak in lees(v.antwoord):
            obj.toets(("vak", vak))
        vast = next(iter(lees(v.data["vast"])))
        obj.toets(("vak", vast))  # de gegeven figuur kleur je niet
        self.assertNotIn(vast, obj.gekleurd)
        tekst, gelezen = obj.toets(ENTER_TOETS)
        self.assertTrue(SPIEGELEN.nakijken(v, gelezen))
        self.assertIn("vakjes", tekst)
        obj.toets(ord(" "))  # spatie op de cursor: weer wit (of gekleurd)
        self.assertIsNotNone(obj.toets(ENTER_TOETS))

    def test_tekenen(self):
        m = Rasterveld(8, 12, {(0, 1)}, as_kolom=6, gekleurd={(0, 10)})
        s = Scherm(NepScherm(), Instellingen(), False)
        h, b = TM.teken_model(s, 1, m, x0=2)
        self.assertEqual((h, b), (8, 25))
        beeld = s.win.tekst()
        self.assertIn("┆", beeld)
        self.assertIn("■", beeld)
        m = Rasterveld(8, 12, as_rij=4)
        h, b = TM.teken_model(Scherm(NepScherm(), Instellingen(), False), 1, m, x0=2)
        self.assertEqual(h, 9)


class TestSpiegelen(unittest.TestCase):
    def test_elke_soort_in_elk_leerjaar(self):
        rng = random.Random(2)
        for lj in ("3", "4", "5", "6", "m1"):
            for soort in SPIEGELEN.parameters(lj)["soorten"]:
                for _ in range(25):
                    v = SPIEGELEN.maak(lj, rng=rng, data={"soort": soort})
                    self.assertLessEqual(len(v.tekst), 108)
                    self.assertTrue(SPIEGELEN.uitleg(v))
                    self.assertTrue(SPIEGELEN.tip(v))
                    juist = "abcd"[v.model.opties.index(v.antwoord)] if v.invoer == "meerkeuze" else v.antwoord
                    self.assertTrue(SPIEGELEN.nakijken(v, SPIEGELEN.lees_vraag(v, juist)), v.tekst)

    def test_spiegelbeeld_aan_de_andere_kant(self):
        rng = random.Random(3)
        for soort in ("spiegel_v", "spiegel_h"):
            for _ in range(50):
                v = SPIEGELEN.maak("6", rng=rng, data={"soort": soort})
                vast, juist = lees(v.data["vast"]), lees(v.antwoord)
                self.assertEqual(len(vast), len(juist))
                self.assertFalse(vast & juist)
                m = v.model
                self.assertTrue(all(0 <= r < m.rijen and 0 <= k < m.kolommen for r, k in juist))
                if soort == "spiegel_v":
                    self.assertTrue(all(k >= m.as_kolom for _, k in juist))
                else:
                    self.assertTrue(all(r >= m.as_rij for r, _ in juist))

    def test_symmetrisch_klopt(self):
        rng = random.Random(4)
        for _ in range(60):
            v = SPIEGELEN.maak("5", rng=rng, data={"soort": "symmetrisch"})
            vakjes = lees(v.data["vast"])
            self.assertEqual(v.antwoord == "ja", vakjes == spiegel(vakjes, v.model.as_kolom))

    def test_denkfouten(self):
        v = SPIEGELEN.maak("4", rng=random.Random(9), data={"soort": "spiegel_v"})
        vast, juist = lees(v.data["vast"]), lees(v.antwoord)
        geschoven = raster_tekst({(r, k + 6) for r, k in vast})
        self.assertEqual(SPIEGELEN.diagnose(v, geschoven)[0], "spiegel_geschoven")
        half = raster_tekst(set(sorted(juist)[:-1]))
        self.assertEqual(SPIEGELEN.diagnose(v, half)[0], "spiegel_half")
        v = SPIEGELEN.maak("5", rng=random.Random(1), data={"soort": "draaien"})
        while "stap" not in v.data or v.data["stap"] == 2:
            v = SPIEGELEN.maak("5", data={"soort": "draaien"})
        from leeravontuur.kern.wiskunde.spiegelen import RICHTINGEN
        fout = RICHTINGEN[(v.data["begin"] - v.data["stap"]) % 4]
        self.assertEqual(SPIEGELEN.diagnose(v, fout)[0], "draai_verkeerd")
        for code in ("spiegel_geschoven", "spiegel_half", "draai_verkeerd"):
            self.assertIn(code, SPIEGELEN.denkfouten)

    def test_leerlijn_en_spiekbrief(self):
        self.assertNotIn("draaien", SPIEGELEN.parameters("4")["soorten"])
        self.assertIn("draaien", SPIEGELEN.parameters("5")["soorten"])
        self.assertTrue(all(len(t) <= 78 for t, _ in SPIEGELEN.spiekbrief()))


class TestFiguren(unittest.TestCase):
    def test_elke_soort_in_elk_leerjaar(self):
        rng = random.Random(5)
        for lj in ("3", "4", "5", "6", "m1"):
            for soort in F.FIGUREN.parameters(lj)["soorten"]:
                for _ in range(25):
                    v = F.FIGUREN.maak(lj, rng=rng, data={"soort": soort})
                    self.assertLessEqual(len(v.tekst), 108)
                    self.assertTrue(F.FIGUREN.uitleg(v))
                    self.assertTrue(F.FIGUREN.tip(v))
                    juist = "abcd"[v.model.opties.index(v.antwoord)] if v.invoer == "meerkeuze" else v.verwacht
                    self.assertTrue(F.FIGUREN.nakijken(v, F.FIGUREN.lees_vraag(v, juist)), v.tekst)

    def test_geen_tweede_juiste_naam(self):
        """Een vierkant is ook een rechthoek: die naam staat dan niet als foute keuze tussen de opties."""
        rng = random.Random(6)
        for soort in ("benoemen", "wie"):
            for _ in range(200):
                v = F.FIGUREN.maak("6", rng=rng, data={"soort": soort})
                self.assertFalse(set(v.model.opties) & F.OOK.get(v.antwoord, set()), v.model.opties)
                self.assertEqual(len(set(v.model.opties)), len(v.model.opties))

    def test_kubusnetten(self):
        """Van de 35 vormen van 6 vakjes zijn er precies 11 een ontvouwing van een kubus."""
        self.assertEqual((len(F.ZESHOKJES), len(F.NETTEN)), (35, 11))
        self.assertTrue(F.is_kubusnet({(0, 1), (1, 0), (1, 1), (1, 2), (1, 3), (2, 1)}))  # het kruis
        self.assertFalse(F.is_kubusnet({(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2)}))  # 2 × 3
        rng = random.Random(7)
        for _ in range(60):
            v = F.FIGUREN.maak("5", rng=rng, data={"soort": "ontvouwing"})
            self.assertEqual(v.antwoord == "ja", F.is_kubusnet(v.model.vast))

    def test_ruimte_en_grondplan(self):
        rng = random.Random(8)
        for _ in range(40):
            v = F.FIGUREN.maak("6", rng=rng, data={"soort": "grondplan"})
            self.assertIsInstance(v.model, Grondplan)
            self.assertEqual(v.antwoord, sum(sum(r) for r in v.data["getallen"]))
        v = F.FIGUREN.maak("5", rng=rng, data={"soort": "ruimte"})
        self.assertIn(v.data["figuur"], F.RUIMTE)

    def test_denkfouten(self):
        from decimal import Decimal
        rng = random.Random(9)
        v = F.FIGUREN.maak("6", rng=rng, data={"soort": "ruimte"})
        while v.data["figuur"] != "kubus" or v.data["wat"] != "ribben":
            v = F.FIGUREN.maak("6", rng=rng, data={"soort": "ruimte"})
        self.assertEqual(F.FIGUREN.diagnose(v, Decimal(6))[0], "fig_tellen_verwisseld")
        v = F.FIGUREN.maak("6", rng=rng, data={"soort": "grondplan"})
        vakjes = sum(1 for r in v.data["getallen"] for g in r if g)
        if Decimal(vakjes) != v.antwoord:
            self.assertEqual(F.FIGUREN.diagnose(v, Decimal(vakjes))[0], "grondplan_vakjes")
        for code in ("fig_tellen_verwisseld", "grondplan_vakjes"):
            self.assertIn(code, F.FIGUREN.denkfouten)

    def test_grondplan_tekenen(self):
        s = Scherm(NepScherm(), Instellingen(), False)
        h, b = TM.teken_model(s, 1, Grondplan([[1, 0, 3], [2, 2, 0]]), x0=2)
        self.assertEqual((h, b), (5, 15))
        self.assertIn("│ 3 │", s.win.tekst())

    def test_leerlijn_en_spiekbrief(self):
        self.assertNotIn("ontvouwing", F.FIGUREN.parameters("4")["soorten"])
        self.assertIn("ontvouwing", F.FIGUREN.parameters("5")["soorten"])
        self.assertTrue(all(len(t) <= 78 for t, _ in F.FIGUREN.spiekbrief()))
        from leeravontuur.kern.wiskunde.meetkunde import COORDINATEN
        self.assertIn("assen_aflezen", COORDINATEN.parameters("5")["soorten"])


if __name__ == "__main__":
    unittest.main()
