"""Windows toont ✔ als een paarse emoji die aan het volgende woord plakt (#273): op het scherm staat daar ✓."""

import unittest
from unittest import mock

from leeravontuur.kern.instellingen import Instellingen
from leeravontuur.terminal import tekens
from leeravontuur.terminal.nepscherm import NepScherm
from leeravontuur.terminal.scherm import Scherm


class TestWindowsTekens(unittest.TestCase):
    def beeld(self, systeem, **opties):
        venster = NepScherm()
        with mock.patch("sys.platform", systeem), mock.patch.object(NepScherm, "nep", False), \
                mock.patch("curses.mousemask", create=True), mock.patch("curses.mouseinterval", create=True):
            s = Scherm(venster, Instellingen(**{"ascii": False, **opties}), kleuren=False)
        s.put(2, 4, "✔ juist, ✘ fout")
        s.put(3, 4, tekens.markeer("✔ juist", [0]))
        return [r.strip() for r in venster.tekst().splitlines()[2:4]]

    def test_op_windows_geen_emoji_en_alles_op_zijn_plaats(self):
        self.assertEqual(self.beeld("win32"), ["✓ juist, ✘ fout", "✓ juist"])
        self.assertEqual(self.beeld("linux"), ["✔ juist, ✘ fout", "✔ juist"])

    def test_ascii_gaat_voor(self):
        self.assertEqual(self.beeld("win32", ascii=True), ["v juist, x fout", "v juist"])


if __name__ == "__main__":
    unittest.main()
