"""Breuken zien (1.20): de breukenmuur, balken snijden, snijden tot je kan rekenen, en waarom?"""

import curses
import random
import unittest
from collections import Counter
from fractions import Fraction as F
from unittest import mock

from leeravontuur.kern.wiskunde.breuken_zien import WAAROM, ZIEN
from leeravontuur.terminal.balk import NOEMER_MAX, SnijInvoer
from leeravontuur.terminal.modellen import balken_hoogte
from leeravontuur.terminal.scherm import ENTER_TOETS

try:
    from .test_schermen import ESC, OK, Basis
    from .test_schermen import naar as naar_onderwerp
except ImportError:
    from test_schermen import ESC, OK, Basis
    from test_schermen import naar as naar_onderwerp

OP, NEER, RECHTS = curses.KEY_UP, curses.KEY_DOWN, curses.KEY_RIGHT
P5, P6 = ZIEN.parameters("5"), ZIEN.parameters("6")


def snijden():
    return ZIEN.maak_met(P5, random.Random(1), {"soort": "snijden", "t": 1, "n": 3, "f": 4})


def som(t1=1, n1=3, t2=2, n2=9, op="+"):
    return ZIEN.maak_met(P6, random.Random(1), {"soort": "som", "t1": t1, "n1": n1, "t2": t2, "n2": n2, "op": op})


class TestVragen(unittest.TestCase):
    def vragen(self, jaar, soort, n=400):
        r = random.Random(7)
        return [ZIEN.maak(jaar, data={"soort": soort}, rng=r) for _ in range(n)]

    def test_genoeg_verschillende_vragen(self):
        """Een reeks van 10 is telkens anders: per leerjaar samen minstens 35, vanaf het 4de minstens 100."""
        for jaar, minstens in (("3", 35), ("4", 100), ("5", 100), ("6", 100)):
            r = random.Random(3)
            self.assertGreaterEqual(len({ZIEN.maak(jaar, rng=r).sleutel for _ in range(2000)}), minstens, jaar)

    def test_het_juiste_antwoord_wordt_gelezen(self):
        for jaar in "3456":
            for soort in ZIEN.parameters(jaar)["soorten"]:
                for v in self.vragen(jaar, soort, 80):
                    self.assertTrue(ZIEN.nakijken(v, ZIEN.lees_vraag(v, v.verwacht_tekst)), v.tekst)
                    self.assertIsNone(ZIEN.diagnose(v, ZIEN.lees_vraag(v, v.verwacht_tekst)))
                    self.assertTrue(ZIEN.uitleg(v) and ZIEN.tip(v))

    def test_muur_een_keuze_is_even_lang(self):
        for v in self.vragen("6", "muur"):
            waarden = [F(o) for o in v.model.opties]
            self.assertEqual(waarden.count(F(v.data["t"], v.data["n"])), 1, v.model.opties)
            self.assertFalse(any(b.gearceerd for b in v.model.balken.balken[1:]), "de muur verklapt niets")

    def test_waarom_klopt(self):
        """Wat er in de vraag staat (langer, meer dan de helft) klopt met de balken."""
        for v in self.vragen("6", "waarom", 900):
            a, b = (F(x.teller, x.noemer) for x in v.model.balken.balken[:2])
            vorm = v.data["vorm"]
            if vorm == "gelijk":
                self.assertEqual(a, b)
            elif vorm in ("noemer", "rest"):
                self.assertGreater(a, b, v.tekst)
            elif vorm == "helft":
                self.assertEqual("meer" in v.tekst, a > b, v.tekst)
            self.assertEqual(len(set(v.model.opties)), len(v.model.opties))

    def test_waarom_het_juiste_antwoord_is_niet_het_langste(self):
        langste, alle = Counter(), Counter()
        for v in self.vragen("5", "waarom", 900):
            alle[v.data["vorm"]] += 1
            langste[v.data["vorm"]] += len(v.antwoord) == max(map(len, v.model.opties))
        self.assertEqual(set(alle), set(WAAROM))
        for vorm in WAAROM:
            self.assertLess(langste[vorm], alle[vorm] / 2, vorm)

    def test_de_som_past_op_de_balken(self):
        for v in self.vragen("5", "som") + self.vragen("6", "som"):
            self.assertTrue(0 < v.antwoord <= 1, v.tekst)
            self.assertLessEqual(v.model.uitkomst.noemer, NOEMER_MAX)
        self.assertTrue(all(len(v.model.los) == 1 for v in self.vragen("5", "som")), "in het 5de snijd je één balk")

    def test_elke_gelijke_noemer_is_juist(self):
        v = som()
        for tekst, juist in (("3/9 en 2/9", True), ("6/18 en 4/18", True), ("2/6 en 2/9", False)):
            self.assertEqual(ZIEN.nakijken(v, ZIEN.lees_vraag(v, tekst)), juist, tekst)
        self.assertEqual(ZIEN.diagnose(v, ZIEN.lees_vraag(v, "2/6 en 2/9"))[0], "stukken_ongelijk")
        self.assertEqual(ZIEN.diagnose(snijden(), ZIEN.lees_vraag(snijden(), "2/6"))[0], "verkeerde_noemer")
        self.assertIsNone(ZIEN.lees_vraag(v, "iets"))


class TestSnijden(unittest.TestCase):
    def test_het_gearceerde_deel_verandert_nooit(self):
        for v in (snijden(), som(1, 2, 1, 3)):
            obj, r = SnijInvoer(v, ZIEN), random.Random(2)
            for _ in range(200):
                obj.toets(r.choice([OP, NEER, RECHTS, ("snij", r.choice(v.model.los))]))
                for b, oud in zip(obj.breuken(), v.model.balken):
                    self.assertEqual(b.waarde, F(oud.teller, oud.noemer))
                    self.assertLessEqual(b.noemer, NOEMER_MAX)

    def test_klik_doet_hetzelfde_als_de_pijl(self):
        a, b = SnijInvoer(som(1, 2, 1, 3), ZIEN), SnijInvoer(som(1, 2, 1, 3), ZIEN)
        for k in (OP, OP, RECHTS, OP):
            a.toets(k)
        for k in (("snij", 0), ("snij", 0), ("snij", 1)):
            b.toets(k)
        self.assertEqual(a.breuken(), b.breuken())
        self.assertEqual(a.toets(ENTER_TOETS)[0], "3/6 en 2/6")

    def test_eerst_snijden(self):
        obj = SnijInvoer(snijden(), ZIEN)
        self.assertIsNone(obj.toets(ENTER_TOETS))
        self.assertIn("Snijd eerst", obj.melding)


class TestScherm(Basis):
    def speel_een(self, v, *toetsen):
        o = self.opslag(("Test", "5"))
        with mock.patch.object(ZIEN, "maak", return_value=v):
            scherm, app = self.speel([*naar_onderwerp(ZIEN), *toetsen, *[ESC] * 7], opslag=o)
        return scherm, o.antwoorden(app.kind.id)[0]

    def test_snijden_met_een_tweede_kans(self):
        scherm, rij = self.speel_een(snijden(), OP, OK, OP, ("klik_op", ("snij", 0)), OK)
        self.assertTrue(self.ergens(scherm, "Je hebt 6 stukken. Twaalfden: dat zijn er 12."))
        self.assertTrue(self.ergens(scherm, "elk stuk in 4"))
        self.assertEqual((rij["gegeven"], rij["verwacht"]), ("4/12", "4/12"))

    def test_optellen_toont_de_uitkomst(self):
        scherm, rij = self.speel_een(som(), OP, OP, OK)
        self.assertEqual((rij["gegeven"], rij["juist"]), ("3/9 en 2/9", 1))
        self.assertTrue(self.ergens(scherm, "3/9 + 2/9 = 5/9"))

    def test_aftrekken_met_twee_balken(self):
        scherm, rij = self.speel_een(som(1, 2, 1, 3, "−"), OP, OP, RECHTS, OP, OK)
        self.assertEqual((rij["gegeven"], rij["juist"]), ("3/6 en 2/6", 1))
        self.assertTrue(self.ergens(scherm, "▲ deze balk") and self.ergens(scherm, "3/6 − 2/6 = 1/6"))

    def test_de_grootste_muur_past(self):
        """Het 6de heeft de hoogste muur: de vier keuzes en de tip staan op 120×30 in beeld."""
        v = ZIEN.maak_met(P6, random.Random(1), {"soort": "muur", "t": 1, "n": 2, "m": 12})
        self.assertEqual(balken_hoogte(v.model.balken), len(P6["muur"]))
        scherm, rij = self.speel_een(v, curses.KEY_F1, "abcd"[v.model.juist])
        beeld = next(b for b in scherm.beelden if "Leg je vinger" in b)
        self.assertTrue(all(f"{x}) " in beeld for x in "abcd"))
        self.assertEqual(rij["juist"], 1)

    def test_het_niveau_zegt_dat_het_onderwerp_stopt(self):
        """Voor een kind van het 6de bestaat Moeilijk hier niet: het niveau zegt "tot en met", niet "pas vanaf"."""
        scherm, _ = self.speel(naar_onderwerp(ZIEN, "Enter", niveau=None), opslag=self.opslag(("Test", "6")))
        self.assertTrue(self.ergens(scherm, "tot en met het 6de leerjaar"))
        self.assertFalse(self.ergens(scherm, "pas vanaf"))


if __name__ == "__main__":
    unittest.main()
