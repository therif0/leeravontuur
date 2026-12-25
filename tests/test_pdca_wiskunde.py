"""PDCA module 1 (Wiskunde 1, 0.99.2): wat het nakijken van getallen, hoofdrekenen, cijferen, breuken, procenten en
meten vond en oploste."""

import random
import unittest
from decimal import Decimal
from unittest import mock

from leeravontuur.kern import avatar as A
from leeravontuur.kern.modellen import Rooster
from leeravontuur.kern.onderwerp import Vraag
from leeravontuur.kern.wiskunde import breuken as B
from leeravontuur.kern.wiskunde import cijferen as C
from leeravontuur.terminal import indeling as I
from leeravontuur.terminal.oefenscherm import OefenScherm

try:
    from .test_cijferen import STOP, naar
    from .test_schermen import F1, Basis, vaste_vraag
except ImportError:
    from test_cijferen import STOP, naar
    from test_schermen import F1, Basis, vaste_vraag


def drie_termen():
    """272185 + 82713 + 27332: drie getallen, zodat het rooster op 80×24 hoog is en de Tip-rij krap."""
    termen = ["272185", "82713", "27332"]
    return Vraag(C.OPTELLEN.id, f"{C.OPTELLEN.id}:3termen", "272185 + 82713 + 27332 =", Decimal(382230),
                 invoer="rooster", model=Rooster("+", termen, 7, 0, verwacht=["382230"]),
                 data={"op": "+", "termen": termen, "soort": "natuurlijk", "onderwerp": "natuurlijke getallen"})


class TestTipGaatVoor(Basis):
    """Een open tip die niet in het vak past: de Leerstof wijkt (zoals na het nakijken bij de uitleg). Vroeger toonde
    cijferen op 80×24 maar de eerste rij: "Kolom T: 8 + 1 + 3 + 1 (onthouden) = 13: schrijf 3 en" (en dan niets)."""

    def test_de_hele_tip_bij_cijferen(self):
        o = self.opslag(("Test", "5"))
        with mock.patch.object(C.OPTELLEN, "maak", vaste_vraag(C.OPTELLEN, [drie_termen(), drie_termen()])):
            scherm, _ = self.speel([*naar(1), "0", F1, *STOP], opslag=o)
        laatste_tip = next(b for b in reversed(scherm.beelden) if "Kolom T:" in b)
        self.assertIn("onthoud", laatste_tip)
        self.assertIn("kolom links)", laatste_tip)

    def test_verdeel_tip(self):
        links = I.Rechthoek(2, 0, 21, 58)
        kort = OefenScherm.verdeel_tip(links, 12, True, "F1 = tip 1 van 3")
        self.assertIsNotNone(kort[2])  # past de tip, dan blijft de Leerstof open
        lang = OefenScherm.verdeel_tip(links, 12, True, "woord " * 60)
        self.assertIsNone(lang[2])
        self.assertGreater(lang[1].h, kort[1].h)


class TestBreuken(unittest.TestCase):
    """De breukbalken tonen de breuken zoals in de vraag (2/8 bleef vroeger 1/4: een Fraction vereenvoudigt vanzelf),
    en de uitleg zegt geen "Vereenvoudig: 97/100 = 97/100"."""

    def test_balken_zoals_gevraagd(self):
        balken = B.balken_gelijknamig([(1, 4), (2, 8)]).balken
        self.assertEqual([(b.teller, b.noemer, b.label) for b in balken], [(2, 8, "1/4 = 2/8"), (2, 8, "2/8")])

    def test_vergelijken_op_het_scherm(self):
        v = Vraag(B.VERGELIJKEN.id, "x", "1/4  ?  2/8", "=", data={"soort": "andere", "a": 1, "b": 4, "c": 2, "d": 8})
        self.assertIn("Vergelijk de tellers: 2 = 2, dus 1/4 = 2/8.", B.VERGELIJKEN.uitleg(v))

    def test_kommagetal_niets_te_vereenvoudigen(self):
        v = Vraag(B.KOMMAGETAL.id, "x", "0,97 = ?", None, data={"soort": "naar_breuk", "t": 97, "n": 100})
        self.assertEqual(B.KOMMAGETAL.uitleg(v), ["0,97 = 97 honderdsten = 97/100."])
        v = Vraag(B.KOMMAGETAL.id, "x", "0,5 = ?", None, data={"soort": "naar_breuk", "t": 1, "n": 2})
        self.assertEqual(B.KOMMAGETAL.uitleg(v)[-1], "Vereenvoudig: 5/10 = 1/2.")

    def test_gelijknamig_optellen_niet_vereenvoudigd(self):
        rng, gezien = random.Random(3), 0
        for jaar in ("4", "5", "6"):
            p = B.OPTELLEN.parameters(jaar)
            for _ in range(400):
                v = B.OPTELLEN.maak_met(p, rng)
                if v.data["soort"] == "gelijknamig" and v.model_na:
                    gezien += 1
                    tx = v.tekst.split()[0]  # zoals getoond: 2/6, ook als dat 1/3 is
                    self.assertEqual(v.model_na.balken[0].label, tx, v.tekst)
        self.assertGreater(gezien, 20)


class TestMaatje(unittest.TestCase):
    """Na een gewoon fout antwoord zegt het maatje geen "Bijna!": 1 voor 2 000 030 is niet bijna, en in Frans betekent
    "Bijna!" iets precies (een vergeten accent of lidwoord)."""

    def test_geen_bijna(self):
        random.seed(1)
        teksten = {A.reactie(False)[1] for _ in range(200)}
        self.assertNotIn("Bijna!", teksten)
        self.assertEqual(teksten, set(A.AANMOEDIGING))


if __name__ == "__main__":
    unittest.main()
