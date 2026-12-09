"""W6 (0.51): het domein Data, kans en logica (Tabellen en grafieken, Kans, Sorteren en logica)."""
import random
import unittest
from decimal import Decimal
from fractions import Fraction

from leeravontuur.kern.instellingen import Instellingen
from leeravontuur.kern.modellen import Diagram, Tabel
from leeravontuur.kern.wiskunde import data as DT
from leeravontuur.terminal import modellen as TM
from leeravontuur.terminal.curriculum.wiskunde import WISKUNDE
from leeravontuur.terminal.nepscherm import NepScherm
from leeravontuur.terminal.scherm import Scherm

ONDERWERPEN = (DT.GRAFIEKEN, DT.KANS, DT.LOGICA)


class TestAlgemeen(unittest.TestCase):
    def test_elke_soort_in_elk_leerjaar(self):
        rng = random.Random(1)
        for o in ONDERWERPEN:
            for lj in ("3", "4", "5", "6", "m1"):
                for soort in o.parameters(lj)["soorten"]:
                    for _ in range(30):
                        v = o.maak(lj, rng=rng, data={"soort": soort})
                        self.assertLessEqual(len(v.tekst), 108)
                        self.assertTrue(o.uitleg(v))
                        self.assertTrue(o.tip(v))
                        juist = "abcd"[v.model.opties.index(v.antwoord)] if v.invoer == "meerkeuze" else v.verwacht
                        self.assertTrue(o.nakijken(v, o.lees_vraag(v, juist)), v.tekst)
                        if v.invoer == "meerkeuze":  # het beeld boven de opties past in het vak bij 80 × 24
                            self.assertLessEqual(len(v.model.boven), 8)
            self.assertTrue(all(len(t) <= 78 for t, _ in o.spiekbrief()))

    def test_het_domein_voor_vraagstukken(self):
        namen = [d.label for d in WISKUNDE.domeinen]
        self.assertEqual(namen[-2:], ["Data, kans en logica", "Vraagstukken"])
        self.assertLessEqual(len(namen), 10)


class TestGrafieken(unittest.TestCase):
    def test_diagram_als_tekst(self):
        m = Diagram("staaf", ["ma", "di", "wo"], [2, 6, 4], 2, 1, "Boeken")
        regels = m.regels()
        self.assertEqual(regels[0], "Boeken")
        self.assertEqual(len(regels), 1 + 3 + 2)
        self.assertEqual(regels[1].count("██"), 1)  # alleen di haalt 6
        self.assertIn("ma", regels[-1])
        m = Diagram("lijn", ["8u", "10u"], [15, 5], 5, 2)
        self.assertEqual(m.top(), 20)
        self.assertEqual(sum(r.count("●") for r in m.regels()), 2)

    def test_tekenen(self):
        s = Scherm(NepScherm(), Instellingen(), False)
        h, b = TM.teken_model(s, 1, Diagram("staaf", ["ma", "di"], [2, 4], 2, 1, "T"), x0=2)
        self.assertEqual(h, 5)
        h, b = TM.teken_model(s, 8, Tabel(["klas", "lopen"], [["5A", 12], ["5B", 8]]), x0=2)
        self.assertEqual(h, 6)
        self.assertIn("│ 5A   │ 12    │", s.win.tekst())

    def test_antwoorden_kloppen(self):
        rng = random.Random(2)
        for _ in range(200):
            v = DT.GRAFIEKEN.maak("6", rng=rng)
            d = v.data
            if d["soort"] in ("staaf", "lijn"):
                w = d["waarden"]
                verwacht = {"waarde": w[d["i"]], "verschil": w[d["i"]] - w[d["j"]], "samen": sum(w)}
                if d["vraag"] == "meeste":
                    self.assertEqual(v.antwoord, d["labels"][w.index(max(w))])
                else:
                    self.assertEqual(v.antwoord, verwacht[d["vraag"]])
                    self.assertGreater(v.antwoord, 0)
            if d["soort"] == "mediaan":
                g = sorted(d["getallen"])
                self.assertEqual(v.antwoord, Decimal(g[len(g) // 2]))
        lijn = [DT.GRAFIEKEN.maak("5", rng=rng, data={"soort": "lijn"}) for _ in range(100)]
        self.assertFalse([v for v in lijn if v.data["vraag"] == "samen"])  # temperaturen tel je niet op

    def test_mediaan_even_aantal(self):
        rng = random.Random(3)
        for _ in range(50):
            v = DT.GRAFIEKEN.maak("m1", rng=rng, data={"soort": "mediaan"})
            g = sorted(v.data["getallen"])
            n = len(g)
            verwacht = Decimal(g[n // 2]) if n % 2 else (Decimal(g[n // 2 - 1]) + g[n // 2]) / 2
            self.assertEqual(v.antwoord, verwacht)

    def test_denkfouten(self):
        rng = random.Random(4)
        v = DT.GRAFIEKEN.maak("6", rng=rng, data={"soort": "mediaan"})
        while len(v.data["getallen"]) % 2 == 0 or Decimal(v.data["getallen"][len(v.data["getallen"]) // 2]) == v.antwoord:
            v = DT.GRAFIEKEN.maak("6", rng=rng, data={"soort": "mediaan"})
        g = v.data["getallen"]
        self.assertEqual(DT.GRAFIEKEN.diagnose(v, Decimal(g[len(g) // 2]))[0], "mediaan_niet_geordend")
        for code in ("data_buur", "data_streepje", "mediaan_niet_geordend"):
            self.assertIn(code, DT.GRAFIEKEN.denkfouten)


class TestKans(unittest.TestCase):
    def test_zeker_mogelijk_onmogelijk(self):
        rng = random.Random(5)
        for _ in range(100):
            v = DT.KANS.maak("4", rng=rng, data={"soort": "zeker"})
            zak, kleur = v.data["zak"], v.data["kleur"]
            juist = DT.ONMOGELIJK if kleur not in zak else DT.ZEKER if len(zak) == 1 else DT.MOGELIJK
            self.assertEqual(v.antwoord, juist)

    def test_breuk_en_denkfouten(self):
        rng = random.Random(6)
        for _ in range(60):
            v = DT.KANS.maak("6", rng=rng, data={"soort": "breuk"})
            g, a = v.data["gunstig"], v.data["alle"]
            self.assertEqual(v.antwoord, Fraction(g, a))
            if g < a and Fraction(g, a - g) != v.antwoord:
                self.assertEqual(DT.KANS.diagnose(v, Fraction(g, a - g))[0], "kans_deel_deel")
            if g < a and 1 - v.antwoord != v.antwoord and Fraction(g, a - g) != 1 - v.antwoord:
                self.assertEqual(DT.KANS.diagnose(v, 1 - v.antwoord)[0], "kans_omgekeerd")
        self.assertTrue(DT.KANS.nakijken(v, DT.KANS.lees_vraag(v, "2/4")) or v.antwoord != Fraction(1, 2))


class TestLogica(unittest.TestCase):
    def test_venn(self):
        rng = random.Random(7)
        for _ in range(100):
            v = DT.LOGICA.maak("5", rng=rng, data={"soort": "venn"})
            d = v.data
            self.assertNotIn(frozenset({d["a"], d["b"]}), DT.NIET_SAMEN)
            self.assertEqual(v.antwoord, DT._venn_vak(d["n"], d["a"], d["b"]))
        v = DT.LOGICA.maak("5", rng=rng, data={"soort": "venn"})
        while v.antwoord != DT.VAKKEN[2]:
            v = DT.LOGICA.maak("5", rng=rng, data={"soort": "venn"})
        self.assertEqual(DT.LOGICA.diagnose(v, DT.VAKKEN[0])[0], "venn_een_kenmerk")

    def test_buitenbeentje_heeft_een_juist_antwoord(self):
        """Geen ander kenmerk zet een ander getal apart (anders zijn er twee juiste antwoorden)."""
        rng = random.Random(8)
        for _ in range(300):
            v = DT.LOGICA.maak("6", rng=rng, data={"soort": "buitenbeentje"})
            getallen, ander = [int(x) for x in v.model.opties], int(v.antwoord)
            self.assertFalse(DT.KENMERKEN[v.data["groep"]](ander))
            for k in DT.GROEPEN:
                ja = [n for n in getallen if DT.KENMERKEN[k](n)]
                nee = [n for n in getallen if not DT.KENMERKEN[k](n)]
                for alleen in (ja, nee):
                    if len(alleen) == 1:
                        self.assertEqual(alleen[0], ander, (getallen, k))

    def test_redeneren(self):
        rng = random.Random(9)
        for lj in ("3", "m1"):
            for _ in range(50):
                v = DT.LOGICA.maak(lj, rng=rng, data={"soort": "redeneren"})
                self.assertIn(v.antwoord, (v.data["namen"][0], v.data["namen"][-1]))
                self.assertIn(v.antwoord, v.model.opties)
                self.assertEqual(len(v.model.boven), len(v.data["namen"]))  # n − 1 zinnen + een lege regel


if __name__ == "__main__":
    unittest.main()
