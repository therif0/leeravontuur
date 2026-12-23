"""Het programma vraagt bij het opstarten zelf een groter venster (terminal/venstermaat.py, werk/afgewerkt/venstergrootte.md)."""

import io
import unittest
from unittest import mock

from leeravontuur.kern import schermmaat
from leeravontuur.terminal import venstermaat as V


class TestVragen(unittest.TestCase):
    def vraag(self, *maten):
        """De terminal heeft na elke meting de volgende maat uit de rij (de laatste blijft)."""
        rij, uit = list(maten), io.StringIO()
        with mock.patch.object(V, "codes_aan", return_value=True):
            goed = V.vraag(uit, meet=lambda _: rij.pop(0) if len(rij) > 1 else rij[0], wacht=lambda _: None)
        return goed, uit.getvalue()

    def test_te_klein_dan_de_kleinste_goede_maat(self):
        self.assertEqual(self.vraag((80, 24), (80, 24), (120, 30)), (True, "\x1b[8;30;120t"))

    def test_nooit_kleiner_dan_nu(self):
        self.assertEqual(self.vraag((100, 50), (120, 50))[1], "\x1b[8;50;120t")
        self.assertEqual(self.vraag((200, 24), (200, 30))[1], "\x1b[8;30;200t")

    def test_groot_genoeg_dan_geen_vraag(self):
        for maat in ((120, 30), (120, 40), (240, 67)):
            self.assertEqual(self.vraag(maat), (True, ""))

    def test_de_terminal_luistert_niet(self):
        self.assertFalse(self.vraag((80, 24))[0])

    def test_geen_terminal_geen_vraag_en_nooit_een_fout(self):
        uit = io.StringIO()
        self.assertFalse(V.vraag(uit))
        self.assertEqual(uit.getvalue(), "")
        with mock.patch.object(V, "codes_aan", side_effect=OSError):
            self.assertFalse(V.vraag(uit, meet=lambda _: (80, 24), wacht=lambda _: None))

    def test_het_minimum(self):
        self.assertTrue(schermmaat.is_genoeg(120, 30))
        self.assertFalse(schermmaat.is_genoeg(119, 40))
        self.assertFalse(schermmaat.is_genoeg(200, 29))


if __name__ == "__main__":
    unittest.main()
