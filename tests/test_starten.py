"""Starten: leeravontuur.py, de oude naam oefeningen.py en een dubbelklik-bestand per systeem."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from leeravontuur import NAAM, NAAM_TOETSEN, VERSIE
from leeravontuur import __main__ as hoofd

WORTEL = Path(__file__).resolve().parent.parent
STARTBESTANDEN = {"win32": "zevenmijl-win.bat", "linux": "zevenmijl-linux.sh"}  # macOS niet meer (4/12/2026)
TOETSEN = {s: naam.replace("zevenmijl-", "zevenmijl-toetsen-") for s, naam in STARTBESTANDEN.items()}  # met --toets
OUDE = [naam.replace("zevenmijl-", "leeravontuur-") for naam in (*STARTBESTANDEN.values(), *TOETSEN.values())]     # tot 1.51.0
ALLE = [*STARTBESTANDEN.values(), *TOETSEN.values(), *OUDE]


def versie(opdracht):
    """De uitvoer van `<opdracht> --versie`, gestart vanuit een andere map (zoals een dubbelklik of snelkoppeling)."""
    uit = subprocess.run([*opdracht, "--versie"], cwd=Path.home(), capture_output=True, timeout=60,
                         stdin=subprocess.DEVNULL,  # een 'pause' in het .bat-bestand wacht dan niet
                         env={**os.environ, "PYTHONIOENCODING": "utf-8", "LEERAVONTUUR_BIJWERKEN": "nee"}, encoding="utf-8", errors="replace")
    return uit.stdout


class TestStarten(unittest.TestCase):
    def test_leeravontuur_py(self):
        self.assertIn(f"{NAAM} {VERSIE}", versie([sys.executable, str(WORTEL / "leeravontuur.py")]))

    def test_oude_naam_werkt_nog(self):
        self.assertIn(f"{NAAM} {VERSIE}", versie([sys.executable, str(WORTEL / "oefeningen.py")]))

    def test_elk_startbestand_bestaat_en_start_leeravontuur_py(self):
        for naam in STARTBESTANDEN.values():
            with self.subTest(naam):
                self.assertIn("leeravontuur.py", (WORTEL / naam).read_text(encoding="ascii"))

    def test_regeleinden(self):
        """Windows wil CRLF in een .bat, Linux LF (anders start het script niet)."""
        for naam in (n for n in ALLE if n.endswith(".bat")):
            bat = (WORTEL / naam).read_bytes()
            self.assertEqual(bat.count(b"\n"), bat.count(b"\r\n"))
        for naam in (n for n in ALLE if n.endswith(".sh")):
            with self.subTest(naam):
                tekst = (WORTEL / naam).read_bytes()
                self.assertNotIn(b"\r", tekst)
                self.assertTrue(tekst.startswith(b"#!/bin/sh\n"))

    @unittest.skipIf(sys.platform == "win32", "uitvoerbaar-bit bestaat niet op Windows")
    def test_uitvoerbaar(self):
        for naam in (n for n in ALLE if n.endswith(".sh")):
            with self.subTest(naam):
                self.assertTrue(os.access(WORTEL / naam, os.X_OK))

    def test_de_oude_startbestanden(self):
        """Een snelkoppeling op het bureaublad wijst nog naar de oude naam. Die start de nieuwe, zonder zelf iets te doen."""
        for naam in OUDE:
            with self.subTest(naam):
                tekst = (WORTEL / naam).read_text(encoding="ascii")
                self.assertIn(naam.replace("leeravontuur-", "zevenmijl-"), tekst.splitlines()[-1])
                self.assertNotIn("python", tekst)

    def test_snelkoppeling(self):
        """Linux: 2 snelkoppelingen met de laars, in dezelfde bestanden als vroeger (anders staan er 4 in het menu)."""
        with tempfile.TemporaryDirectory() as thuis, mock.patch.object(hoofd.Path, "home", return_value=Path(thuis)), \
                mock.patch("sys.platform", "linux"), mock.patch("builtins.print"):
            hoofd.snelkoppeling()
            gemaakt = {p.name: p.read_text(encoding="utf-8") for p in Path(thuis).rglob("*.desktop")}
        self.assertEqual(set(gemaakt), {"leeravontuur.desktop", "leeravontuur-toetsen.desktop"})
        for naam, tekst in zip((NAAM, NAAM_TOETSEN), (gemaakt["leeravontuur.desktop"], gemaakt["leeravontuur-toetsen.desktop"])):
            regels = dict(r.split("=", 1) for r in tekst.splitlines() if "=" in r)
            self.assertEqual(regels["Name"], naam)
            self.assertTrue(Path(regels["Icon"]).is_absolute() and Path(regels["Icon"]).is_file(), regels["Icon"])

    def test_leeravontuur_toetsen(self):
        """De 2de snelkoppeling start hetzelfde bestand, met --toets."""
        for systeem, naam in TOETSEN.items():
            tekst = (WORTEL / naam).read_text(encoding="ascii")
            self.assertIn(STARTBESTANDEN[systeem], tekst)
            self.assertIn("--toets", tekst)

    def test_startbestand_van_dit_systeem(self):
        naam = STARTBESTANDEN.get("linux" if sys.platform.startswith("linux") else sys.platform)
        if naam is None:
            self.skipTest(f"geen startbestand voor {sys.platform}")
        # op Windows kiest `py` misschien een andere Python dan die van de tests (zonder windows-curses): dan meldt
        # leeravontuur.py dat curses ontbreekt. Ook dat bewijst dat het .bat-bestand Python vond en het juiste
        # bestand startte.
        for bestand in (n for n in ALLE if n.endswith(naam[-4:])):
            with self.subTest(bestand):
                pad = str(WORTEL / bestand)
                uit = versie(["cmd", "/c", pad] if sys.platform == "win32" else [pad])
                self.assertTrue(f"{NAAM} {VERSIE}" in uit or (sys.platform == "win32" and "(curses)" in uit), uit)


if __name__ == "__main__":
    unittest.main()
