"""W3 (0.48): rekenen met inzicht, ingepast in bestaande onderwerpen (werk/wiskunde/README.md, "Inpassen").

Hoofdrekenen (handig rekenen, bewerkingen begrijpen, delen met rest), de rest met een kenmerk (Deelbaarheid),
schatten zonder verhaal (Schatten en controleren) en de Foutenjager (Cijferen)."""

import random
import unittest
from decimal import Decimal as D

from leeravontuur.kern import leerjaren
from leeravontuur.kern.modellen import Meerkeuze
from leeravontuur.kern.wiskunde import cijferen as C
from leeravontuur.kern.wiskunde import getallen as G
from leeravontuur.kern.wiskunde import hoofdrekenen as H
from leeravontuur.kern.wiskunde import inzicht as I
from leeravontuur.kern.wiskunde import vraagstukken as VS


def soort_van(v):
    return v.data.get("strategie") if v.data.get("strategie") in I.PLUSMIN_SOORTEN else v.data.get("soort")


class TestAlleSoorten(unittest.TestCase):
    """Elke nieuwe soort, in elk leerjaar: het juiste antwoord wordt gelezen en goedgekeurd, zonder denkfout; er is
    uitleg en een tip; de vraag past (108 tekens) en de sleutel geeft een onderwerp."""

    def overloop(self, o, soorten, n=300):
        gezien = set()
        for jaar in leerjaren.LEERJAREN:
            if not o.aangeboden(jaar):
                continue
            rng = random.Random(jaar)
            for _ in range(n):
                v = o.maak(jaar, rng=rng)
                s = soort_van(v)
                if s not in soorten:
                    continue
                gezien.add(s)
                with self.subTest(o=o.id, jaar=jaar, vraag=v.tekst):
                    g = o.lees_vraag(v, v.verwacht)
                    self.assertTrue(o.nakijken(v, g), (v.verwacht, g))
                    self.assertIsNone(o.diagnose(v, g))
                    self.assertLessEqual(len(v.tekst), 108)
                    self.assertTrue(o.uitleg(v) and o.tip(v))
                    self.assertIsNotNone(o.onderwerp_van_sleutel(v.sleutel))
                    self.assertIn(v.data.get("onderwerp"), (o.onderwerp(v),))
                    if o.klad_voor(v):
                        self.assertIsNotNone(o.oplossing_of_niets(v))
        return gezien

    def test_tafels(self):
        self.assertEqual(self.overloop(H.TAFELS, I.TAFEL_SOORTEN), set(I.TAFEL_SOORTEN))
        self.assertNotIn("volgorde", H.TAFELS.parameters("3")["soorten"])

    def test_plusmin(self):
        self.assertEqual(self.overloop(H.PLUSMIN, I.PLUSMIN_SOORTEN, 500), set(I.PLUSMIN_SOORTEN))

    def test_splitsen(self):
        self.assertEqual(self.overloop(H.SPLITSEN, I.SPLITS_SOORTEN), set(I.SPLITS_SOORTEN))
        self.assertEqual(H.SPLITSEN.parameters("3")["handig_factoren"], [])

    def test_rest_kenmerk(self):
        self.assertEqual(self.overloop(G.DEELBAARHEID, ("rest",)), {"rest"})
        self.assertNotIn("rest", G.DEELBAARHEID.parameters("3")["soorten"])

    def test_schatten(self):
        self.assertEqual(self.overloop(VS.SCHATTEN, VS.KAAL, 120), set(VS.KAAL))

    def test_foutenjager(self):
        for o in (C.OPTELLEN, C.AFTREKKEN):
            self.assertEqual(self.overloop(o, ("foutenjager",), 120), {"foutenjager"})


class TestDelenMetRest(unittest.TestCase):
    def test_lezen(self):
        for tekst, uit in (("7 r 1", "7 rest 1"), ("7rest1", "7 rest 1"), (" 7 R 1 ", "7 rest 1"), ("7", "7 rest 0"),
                           ("zeven", None), ("7,5", None)):
            self.assertEqual(I.lees_rest(tekst), uit, tekst)

    def test_diagnose(self):
        v = I.maak_rest(H.TAFELS.id, [4], 10, random.Random(1))
        d = v.data
        self.assertEqual(d["n"], d["q"] * 4 + d["r"])
        self.assertEqual(H.TAFELS.diagnose(v, f"{d['q'] - 1} rest {d['r'] + 4}")[0], "rest_te_groot")
        self.assertEqual(H.TAFELS.diagnose(v, I.lees_rest(str(d["q"])))[0], "rest_vergeten")
        self.assertEqual(H.TAFELS.lees_vraag(v, f"{d['q']} r {d['r']}"), v.antwoord)


class TestDenkfouten(unittest.TestCase):
    def maak(self, o, jaar, soort, sleutel="soort", vorm=None, n=300):
        for i in range(n):
            v = o.maak(jaar, rng=random.Random(i), data={sleutel: soort, **({"op": vorm} if vorm else {})})
            if soort_van(v) == soort:
                return v
        raise AssertionError(soort)

    def test_rekenvolgorde(self):
        v = self.maak(H.TAFELS, "4", "volgorde")
        self.assertEqual(H.TAFELS.diagnose(v, D(v.data["naief"]))[0], "rekenvolgorde")
        h = next(v for v in (I.maak_volgorde(H.TAFELS.id, True, random.Random(i)) for i in range(100))
                 if "(" in v.data["tekst"])
        from fractions import Fraction
        naief = Fraction(h.data["naief"])
        self.assertEqual(H.TAFELS.diagnose(h, D(naief.numerator) / D(naief.denominator))[0], "haakjes_vergeten")

    def test_namen(self):
        v = I.maak_namen(H.TAFELS.id, ["product"], random.Random(3))
        self.assertEqual(H.TAFELS.diagnose(v, D(v.data["a"] + v.data["b"]))[0], "naam_verward")

    def test_gelijk_verschil(self):
        v = self.maak(H.PLUSMIN, "4", "gelijk_verschil", "strategie", "−")
        self.assertEqual(H.PLUSMIN.diagnose(v, D(v.data["b"] - v.data["c"]))[0], "gelijk_verschil_kant")

    def test_maal_handig(self):
        v = I.maak_maal_handig(H.SPLITSEN.id, ["25"], random.Random(2))
        self.assertEqual(H.SPLITSEN.diagnose(v, D(v.data["a"] * 100))[0], "handig_deling_vergeten")
        h = I.maak_maal_handig(H.SPLITSEN.id, ["0.5"], random.Random(2))
        self.assertEqual(H.SPLITSEN.diagnose(h, D(h.data["a"] * 2))[0], "maal_klein_omgekeerd")

    def test_welke_manier_heeft_een_juiste(self):
        for i in range(200):
            for v, waarde in ((I.maak_welke_plusmin("x", random.Random(i)), None),
                              (I.maak_welke_maal("x", random.Random(i)), None)):
                d = v.data
                verwacht = I.reken(d["a"], d["op"], d["n"]) if d["op"] != "×" else d["n"] * d["a"]
                juist = [o for o in v.model.opties if I.waarde(o) == verwacht]
                self.assertEqual(juist, [v.antwoord], v.model.opties)


class TestFoutenjager(unittest.TestCase):
    def test_de_eerste_fout(self):
        """De juiste optie is de eerste kolom (van rechts) waar de som van het kind afwijkt."""
        for o in (C.OPTELLEN, C.AFTREKKEN):
            for jaar in ("3", "4", "6"):
                for i in range(200):
                    v = o.maak(jaar, rng=random.Random(i), data={"soort": "foutenjager"})
                    d = v.data
                    cj, cf = C._cijfers(D(d["juist"])), C._cijfers(D(d["gegeven"]))
                    eerste = min(k for k in range(12) if cj.get(k, 0) != cf.get(k, 0))
                    self.assertEqual(eerste, d["k"], v.tekst)
                    self.assertIn(f"({G.AFK[eerste]})", v.antwoord)
                    self.assertIsInstance(v.model, Meerkeuze)
                    self.assertTrue(all(len(r) <= 40 for r in v.model.boven))
                    self.assertNotEqual(o.klad_voor(v), "verplicht")



class TestSnelrekenen(unittest.TestCase):
    def test_alleen_kale_sommen(self):
        """Snelrekenen krijgt geen rest, meerkeuze of verhaal (het scherm kan alleen een getal lezen)."""
        from leeravontuur.kern import snelrekenen as SR
        for soort in SR.SOORTEN:
            for jaar in ("3", "4", "5", "6"):
                for i in range(150):
                    o, v = SR.vraag(soort, jaar, rng=random.Random(i))
                    if soort == "paraat":  # breuken typ je met /
                        self.assertIn(v.invoer, ("getal", "breuk"), v.tekst)
                        self.assertTrue(o.nakijken(v, o.lees_vraag(v, v.verwacht.replace(" %", ""))), v.tekst)
                        continue
                    self.assertEqual(v.invoer, "getal", v.tekst)
                    self.assertIsInstance(v.antwoord, D, v.tekst)
                    self.assertLessEqual(len(v.tekst), 30, v.tekst)


if __name__ == "__main__":
    unittest.main()
