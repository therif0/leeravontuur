"""Bewaakt de afspraken uit CLAUDE.md: kleuren alleen via het thema, tkinter alleen in venster/. De kern: test_pr_lus.py."""

import ast
import re
import unittest
from pathlib import Path

from leeravontuur.terminal import tekens, thema

PAKKET = Path(__file__).resolve().parent.parent / "leeravontuur"


class TestArchitectuur(unittest.TestCase):
    def test_tkinter_alleen_in_een_eigen_venster(self):
        """tkinter draait in een eigen proces (venster/); de terminal start het alleen."""
        for pad in PAKKET.rglob("*.py"):
            tekst = pad.read_text(encoding="utf-8")
            with self.subTest(pad.name):
                if pad.parent.name != "venster":
                    self.assertNotRegex(tekst, r"^\s*(import|from)\s+tkinter", "tkinter alleen in venster/")
                else:
                    self.assertNotRegex(tekst, r"^\s*(import|from)\s+(curses|\.\.terminal)", "venster/ zonder curses")

    def test_papier_kent_alleen_de_kern(self):
        for pad in (PAKKET / "papier").glob("*.py"):
            with self.subTest(pad.name):
                self.assertNotRegex(pad.read_text(encoding="utf-8"), r"(?m)^\s*(import|from)\s+(curses|tkinter|\.\.(terminal|venster))")

    def test_kleuren_alleen_in_thema(self):
        for pad in (PAKKET / "terminal").rglob("*.py"):
            if pad.name == "thema.py":
                continue
            with self.subTest(pad.name):
                tekst = pad.read_text(encoding="utf-8")
                self.assertIsNone(re.search(r"color_pair|COLOR_|init_pair", tekst),
                                  "gebruik een rol uit thema.py in plaats van een kleur")


class TestVangnetten(unittest.TestCase):
    def test_een_scherm_slikt_nooit_een_fout_in(self):
        """Een scherm mag altijd openen, maar een onverwachte fout komt in het logboek: anders vindt niemand ze. Alleen de melding "Oeps" zelf
        (App.oeps) staat na het logboek."""
        stil = []
        for pad in sorted((PAKKET / "terminal").rglob("*.py")):
            for n in ast.walk(ast.parse(pad.read_text(encoding="utf-8"))):
                if isinstance(n, ast.ExceptHandler) and (n.type is None or ast.unparse(n.type) in ("Exception", "BaseException")):
                    if not re.search(r"\braise\b|foutlog\.schrijf|\.oeps\(", ast.unparse(n)):
                        stil.append(pad.name)
        self.assertEqual(stil, ["app.py"])


class TestThemas(unittest.TestCase):
    def test_elk_palet_heeft_alle_kleurrollen(self):
        kleurrollen = {"", *thema.ROLLEN}
        for naam, palet in thema.PALETTEN.items():
            with self.subTest(naam):
                self.assertEqual(set(palet), kleurrollen)

    def test_zonder_kleur_alle_rollen(self):
        attrs = thema.maak("standaard", kleuren=False)
        for rol in thema.ROLLEN:
            self.assertIn(rol, attrs)

    def test_ascii_een_op_een(self):
        for teken, vervanging in tekens._ASCII.items():
            self.assertEqual(len(vervanging), 1, teken)
            self.assertLess(ord(vervanging), 128)

    def test_elk_speciaal_teken_heeft_een_ascii_vervanging(self):
        """Alle niet-ASCII-tekens in de code en de inhoud worden in ASCII-modus 1 gewoon teken (geen '?')."""
        wortel = Path(__file__).resolve().parent.parent / "leeravontuur"
        gevonden = set()
        for pad in [*wortel.rglob("*.py"), *wortel.rglob("*.json")]:
            gevonden |= {c for c in pad.read_text(encoding="utf-8") if ord(c) >= 128}
        for c in sorted(gevonden):
            vervanging = tekens.naar_ascii(c)
            self.assertEqual(len(vervanging), 1, c)
            self.assertNotEqual(vervanging, "?", f"geen ASCII-vervanging voor {c!r} (voeg toe in terminal/tekens.py)")


if __name__ == "__main__":
    unittest.main()
