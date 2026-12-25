"""De bouwstenen van 0.46 (werk/wiskunde/README.md): B1 de gewone meerkeuzevraag, B2 de ordenlijst, B3 vergelijken
met ≤ en ≥, en waar ze nu staan: soorten vragen bij Getallen › Getallenlijn (de ontwikkelaar: wat bij een bestaand onderwerp
past, komt erbij als soort vraag)."""

import curses
import random
import unittest
from decimal import Decimal
from unittest import mock

from leeravontuur.kern import leerjaren
from leeravontuur.kern.modellen import Ordenlijst, meerkeuze, orden_tekst
from leeravontuur.kern.onderwerp import Vraag, teken_klopt
from leeravontuur.kern.werkwijze import HINTS, soort_hint
from leeravontuur.kern.wiskunde import getallen as G

try:
    from .test_schermen import ESC, OK, Basis, vaste_vraag
    from .test_schermen import naar as naar_onderwerp
except ImportError:
    from test_schermen import ESC, OK, Basis, vaste_vraag
    from test_schermen import naar as naar_onderwerp

D = Decimal
O = G.GETALLENLIJN
LINKS, RECHTS, NEER = curses.KEY_LEFT, curses.KEY_RIGHT, curses.KEY_DOWN
STOP = [ESC] * 7


def keuze_vraag():
    return Vraag(O.id, f"{O.id}:grootste:0,5/0,45/0,405/0,05", "Welk getal is het grootst?", invoer="meerkeuze",
                 data={"soort": "grootste", "getallen": ["0.5", "0.45", "0.405", "0.05"], "groot": True},
                 **meerkeuze(["0,5", "0,45", "0,405", "0,05"], "0,5"))


def orden_vraag():
    items = ["1 250", "1 025", "1 520", "1 205"]
    return Vraag(O.id, f"{O.id}:orden:{'/'.join(items)}", "Zet van klein naar groot.",
                 orden_tekst(["1 025", "1 205", "1 250", "1 520"]), invoer="orden", model=Ordenlijst(items),
                 data={"soort": "orden", "getallen": ["1250", "1025", "1520", "1205"], "teken": "<"})


def vergelijk_vraag(a, b, met_gelijk=True):
    return Vraag(O.id, f"{O.id}:vergelijk:{a}:{b}", f"{a}  …  {b}", G._teken(D(a), D(b)), invoer="vergelijk",
                 data={"soort": "vergelijk", "a": a, "b": b, "met_gelijk": met_gelijk})


class TestKern(unittest.TestCase):
    def test_meerkeuze(self):
        velden = meerkeuze(["a", "b", "c"], "b")
        self.assertEqual((velden["model"].juist, velden["antwoord"], velden["verwacht_tekst"]), (1, "b", "b) b"))
        door_elkaar = meerkeuze(["1", "2", "3", "4"], "3", random.Random(1))
        self.assertEqual(door_elkaar["model"].opties[door_elkaar["model"].juist], "3")

    def test_vergelijken_met_gelijk(self):
        v = vergelijk_vraag("3", "5")
        self.assertEqual([O.lees_vraag(v, t) for t in ("<", "<=", "=<", "≤", " > = ", "!")], ["<", "≤", "≤", "≤", "≥", None])
        self.assertTrue(O.nakijken(v, "<") and O.nakijken(v, "≤"))
        self.assertFalse(O.nakijken(v, "≥") or O.nakijken(v, "="))
        zonder = vergelijk_vraag("3", "5", met_gelijk=False)
        self.assertIsNone(O.lees_vraag(zonder, "<="))
        self.assertEqual((soort_hint(v), soort_hint(zonder)), ("vergelijk_gelijk", "vergelijk"))
        self.assertIn("≤", HINTS[soort_hint(v)])
        self.assertTrue(teken_klopt(4, 4, "≤") and teken_klopt(4, 4, "≥") and not teken_klopt(5, 4, "≤"))

    def test_alle_leerjaren(self):
        rng = random.Random(3)
        for jaar in leerjaren.LEERJAREN:
            for _ in range(400):
                v = O.maak(jaar, rng=rng)
                if v.data["soort"] not in G.VERGELIJK_SOORTEN:
                    continue
                self.assertTrue(v.sleutel.startswith(O.id + ":"))
                self.assertIsNotNone(O.onderwerp_van_sleutel(v.sleutel))
                self.assertTrue(O.uitleg(v) and O.tip(v))
                gegeven = O.lees_vraag(v, v.verwacht)  # ook "b) 1 250" en "1 025 < 1 205" zijn te lezen
                self.assertTrue(O.nakijken(v, gegeven), (v.tekst, v.verwacht))
                self.assertIsNone(O.diagnose(v, gegeven))
                if v.invoer == "orden":
                    self.assertEqual(len(set(v.model.items)), len(v.model.items))
                    self.assertLessEqual(len(v.antwoord), 60)  # past op één rij
                if v.invoer == "meerkeuze":
                    self.assertEqual(len(set(v.model.opties)), 4)
        self.assertNotIn("klopt", O.parameters("3")["soorten"])  # ≤ en ≥ vanaf het 4de leerjaar
        self.assertIn("klopt", O.parameters("4")["soorten"])

    def test_meerkeuze_lezen(self):
        v = keuze_vraag()
        self.assertEqual([O.lees_vraag(v, t) for t in ("a", "B", "a) 0,5", "0,45", "e", "0,7")],
                         ["0,5", "0,45", "0,5", "0,45", None, None])

    def test_denkfouten(self):
        self.assertEqual(O.diagnose(vergelijk_vraag("0.5", "0.45"), "<")[0], "langer_is_groter")
        self.assertEqual(O.diagnose(vergelijk_vraag("-5", "-2"), ">")[0], "negatief_omgekeerd")
        self.assertEqual(O.diagnose(keuze_vraag(), "0,405")[0], "langer_is_groter")
        v = orden_vraag()
        self.assertEqual(O.diagnose(v, orden_tekst(["1 520", "1 250", "1 205", "1 025"]))[0], "omgekeerd_geordend")
        self.assertIsNone(O.diagnose(v, orden_tekst(["1 205", "1 025", "1 250", "1 520"])))


class TestSchermen(Basis):
    def speel_vraag(self, v, toetsen):
        o = self.opslag(("Test", "5"))
        with mock.patch.object(O, "maak", vaste_vraag(O, [v, v])):
            scherm, app = self.speel([*naar_onderwerp(O), *toetsen, *STOP], opslag=o)
        return scherm, o.antwoorden(app.kind.id)

    def test_meerkeuze_klik(self):
        scherm, rijen = self.speel_vraag(keuze_vraag(), [("klik_op", ("optie", 0))])
        self.assertEqual((rijen[0]["gegeven"], rijen[0]["juist"]), ("a) 0,5", True))
        self.assertTrue(self.ergens(scherm, "b) 0,45"))
        self.assertTrue(self.ergens(scherm, "✔ a) 0,5"))

    def test_meerkeuze_toetsen_en_geen_tweede_kans(self):
        scherm, rijen = self.speel_vraag(keuze_vraag(), [NEER, NEER, OK])
        self.assertEqual(len(rijen), 1)  # geen tweede kans: raden is te makkelijk
        self.assertEqual((rijen[0]["gegeven"], rijen[0]["juist"], rijen[0]["diagnose"]),
                         ("c) 0,405", False, "langer_is_groter"))
        self.assertTrue(self.ergens(scherm, "Het juiste antwoord is a) 0,5"))

    def test_meerkeuze_letter(self):
        _, rijen = self.speel_vraag(keuze_vraag(), ["A"])  # een hoofdletter mag ook
        self.assertTrue(rijen[0]["juist"])

    def test_ordenen_met_toetsen(self):
        # 1 250 · 1 025 · 1 520 · 1 205 → de 1 025 vooraan, de 1 205 op de tweede plaats
        toetsen = [RECHTS, " ", LINKS, " ", RECHTS, RECHTS, RECHTS, " ", LINKS, LINKS, " ", OK]
        scherm, rijen = self.speel_vraag(orden_vraag(), toetsen)
        self.assertEqual((rijen[0]["gegeven"], rijen[0]["juist"]), ("1 025 < 1 205 < 1 250 < 1 520", True))
        self.assertTrue(self.ergens(scherm, "[ 1 250 ] < [ 1 025 ]"))

    def test_ordenen_met_de_muis_en_tweede_kans(self):
        klik = [("klik_op", ("item", 1)), ("klik_op", ("item", 0)), ("klik_op", ("item", 3)), ("klik_op", ("item", 1))]
        scherm, rijen = self.speel_vraag(orden_vraag(), [OK, *klik, OK])  # eerst fout: een tweede kans
        self.assertEqual(len(rijen), 1)
        self.assertEqual((rijen[0]["gegeven"], rijen[0]["juist"]), ("1 025 < 1 205 < 1 250 < 1 520", True))
        self.assertTrue(self.ergens(scherm, "Probeer nog eens"))

    def test_vergelijken_met_gelijk_in_het_scherm(self):
        scherm, rijen = self.speel_vraag(vergelijk_vraag("7", "7"), [*"<=", OK])
        self.assertEqual((rijen[0]["gegeven"], rijen[0]["juist"]), ("<=", True))
        self.assertTrue(self.ergens(scherm, "≤ (typ <=)"))


if __name__ == "__main__":
    unittest.main()
