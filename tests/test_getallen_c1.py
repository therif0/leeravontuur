"""C1 Getallen (0.47, werk/wiskunde/README.md): getallen in woorden en Romeinse cijfers, de nieuwe soorten bij
Plaatswaarde (schrijven, lezen, herstructureren, miljoen, romeins) en de Getallenlijn (rij, net voor/na, afstand),
en de bijgestelde leerlijnen van C2."""

import random
import unittest
from decimal import Decimal

from leeravontuur.kern import catalogus, leerjaren  # noqa: F401 (registreert alle onderwerpen)
from leeravontuur.kern.getalwoorden import in_woorden, romeins
from leeravontuur.kern.wiskunde import getallen as G
from leeravontuur.kern.wiskunde import hoofdrekenen as H

D = Decimal


class TestWoorden(unittest.TestCase):
    def test_in_woorden(self):
        verwacht = {0: "nul", 21: "eenentwintig", 22: "tweeëntwintig", 83: "drieëntachtig", 100: "honderd",
                    101: "honderdeen", 1000: "duizend", 1100: "duizend honderd", 2400: "tweeduizend vierhonderd",
                    4070: "vierduizend zeventig", 1_000_000: "een miljoen",
                    3_500_000: "drie miljoen vijfhonderdduizend", 2_000_000_001: "twee miljard een"}
        for n, w in verwacht.items():
            self.assertEqual(in_woorden(n), w)

    def test_romeins(self):
        self.assertEqual([romeins(n) for n in (4, 9, 14, 40, 90, 1999, 2026)],
                         ["IV", "IX", "XIV", "XL", "XC", "MCMXCIX", "MMXXVI"])


class TestNieuweSoorten(unittest.TestCase):
    def alle(self, o, soorten):
        gezien = set()
        for jaar in leerjaren.LEERJAREN:
            rng = random.Random(jaar)
            for _ in range(600):
                v = o.maak(jaar, rng=rng)
                if v.data["soort"] not in soorten:
                    continue
                gezien.add(v.data["soort"])
                gegeven = o.lees_vraag(v, v.verwacht)
                self.assertTrue(o.nakijken(v, gegeven), (v.tekst, v.verwacht))
                self.assertIsNone(o.diagnose(v, gegeven))
                self.assertLessEqual(len(v.tekst), 108)
                self.assertTrue(o.uitleg(v) and o.tip(v))
                self.assertIsNotNone(o.onderwerp_van_sleutel(v.sleutel))
                if v.model is not None and hasattr(v.model, "streepjes"):  # de afstand: een lijn die past
                    self.assertLessEqual(len(v.model.streepjes()), 31)
        return gezien

    def test_plaatswaarde(self):
        self.assertEqual(self.alle(G.PLAATSWAARDE, G.LEES_SOORTEN), set(G.LEES_SOORTEN))
        self.assertNotIn("romeins", G.PLAATSWAARDE.parameters("5")["soorten"])  # Moeilijk en Heel moeilijk
        self.assertNotIn("miljoen", G.PLAATSWAARDE.parameters("4")["soorten"])

    def test_getallenlijn(self):
        self.assertEqual(self.alle(G.GETALLENLIJN, G.TEL_SOORTEN), set(G.TEL_SOORTEN))
        self.assertNotIn("afstand", G.GETALLENLIJN.parameters("4")["soorten"])  # negatieve getallen vanaf 5

    def test_denkfouten(self):
        v = G.PLAATSWAARDE.maak("4", rng=random.Random(1), data={"soort": "schrijven"})
        n = str(v.data["getal"])
        if "0" in n[1:]:
            fout = D(n.replace("0", "", 1))
            self.assertEqual(G.PLAATSWAARDE.diagnose(v, fout)[0], "nul_vergeten")
        h = G.PLAATSWAARDE.maak("4", rng=random.Random(2), data={"soort": "herstructureren"})
        self.assertEqual(G.PLAATSWAARDE.diagnose(h, G._aaneen(h.data["delen"]))[0], "herstructureren_overdracht")
        a = next(v for v in (G.GETALLENLIJN.maak("5", rng=random.Random(i), data={"soort": "afstand"})
                             for i in range(50)) if v.data["a"] < 0 < v.data["b"])
        self.assertEqual(G.GETALLENLIJN.diagnose(a, D(a.data["a"] + a.data["b"]))[0], "afstand_over_nul")
        p = next(v for v in (G.GETALLENLIJN.maak("5", rng=random.Random(i), data={"soort": "patroon"})
                             for i in range(200)) if v.data["vorm"] == "maal" and v.data["gat"] == 4)
        rij = [D(x) for x in p.data["rij"]]
        self.assertEqual(G.GETALLENLIJN.diagnose(p, 2 * rij[3] - rij[2])[0], "patroon_vaste_sprong")

    def test_patronen(self):
        vormen = {G.GETALLENLIJN.maak(j, rng=random.Random(i), data={"soort": "patroon"}).data["vorm"]
                  for j in ("4", "6") for i in range(60)}
        self.assertEqual(vormen, set(G.PATRONEN))
        self.assertNotIn("patroon", G.GETALLENLIJN.parameters("3")["soorten"])


class TestLeerlijnenC2(unittest.TestCase):
    def test_bijgesteld(self):
        self.assertEqual(H.PLUSMIN.parameters("3")["max"], 1000)
        self.assertEqual(H.TAFELS.parameters("3")["tafels"], list(range(1, 11)))
        self.assertTrue(H.MAALDEEL10.aangeboden("3"))
        self.assertTrue(H.SPLITSEN.parameters("4")["te_te"])

    def test_maal_0_1_echt(self):
        """De machten uit JSON (0.1 is daar een float) moeten echt voorkomen, precies."""
        rng = random.Random(3)
        ms = {H.MAALDEEL10.maak("5", rng=rng).data["m"] for _ in range(300)}
        self.assertTrue({"0.1", "0.01", "0.001"} <= ms, ms)


if __name__ == "__main__":
    unittest.main()


class TestDoorElkaar(unittest.TestCase):
    """0.49: breuk, procent en kommagetal door elkaar vergelijken en ordenen (Getallenlijn, vanaf het 5de)."""

    def test_door_elkaar(self):
        from leeravontuur.kern.wiskunde import getallen as G
        o = G.GETALLENLIJN
        p = {**o.parameters("5"), "door_elkaar": 1}
        for soort in ("vergelijk", "grootste", "orden"):
            for i in range(80):
                v = o.maak_met(p, random.Random(i), {"soort": soort})
                self.assertIn("vormen", v.data)
                self.assertTrue(o.nakijken(v, o.lees_vraag(v, v.verwacht.split(") ", 1)[-1])), v.tekst)
                self.assertTrue(o.uitleg(v))
                if soort == "vergelijk" and v.data["a"] != v.data["b"]:
                    self.assertEqual(o.diagnose(v, "=")[0], "vormen_gelijk")
        self.assertFalse(o.parameters("4")["door_elkaar"])
