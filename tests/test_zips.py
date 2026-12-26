"""De zips voor de ouder: LEESMIJ.txt klopt met wat erin zit, en de zip voor Linux start."""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from leeravontuur import NAAM, VERSIE
from tools import linux_zip

WORTEL = Path(__file__).resolve().parent.parent
LEESMIJ = WORTEL / "LEESMIJ.txt"


class TestLeesmij(unittest.TestCase):
    tekst = LEESMIJ.read_text(encoding="utf-8")

    def test_voor_een_ouder_niet_voor_een_maker(self):
        """Geen GitHub, geen opdrachten voor makers en geen Markdown: Kladblok toont het zoals het er staat."""
        self.assertIsNone(re.search(r"github|git clone|\.md\b|\.py\b|\]\(|\*\*|`|^#", self.tekst, re.I | re.M))

    def test_wijst_alleen_naar_wat_in_de_zip_zit(self):
        """Een bestand dat erin genoemd wordt, zit in de zip."""
        for naam in set(re.findall(r"\b[\w-]+\.(?:sh|bat|txt|exe|html?)\b", re.sub(r"https?://\S+", "", self.tekst))):
            with self.subTest(naam):
                self.assertIn(naam, linux_zip.INHOUD)

    def test_het_past_in_een_venster(self):
        self.assertLessEqual(max(map(len, self.tekst.splitlines())), 120)

    def test_beide_zips_krijgen_hem(self):
        bouwen = (WORTEL / ".github" / "workflows" / "windows-bouwen.yml").read_text(encoding="utf-8")
        self.assertIn("LEESMIJ.txt", linux_zip.INHOUD)
        self.assertIn('Copy-Item $lees, LICENSE', bouwen)
        self.assertIn("tools/linux_zip.py dist", bouwen)
        self.assertIn("-Linux.zip", (WORTEL / ".github" / "workflows" / "windows-release.yml").read_text(encoding="utf-8"))


@unittest.skipUnless(shutil.which("git") and (WORTEL / ".git").exists(), "alleen in een kopie van git")
class TestLinuxZip(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.map = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.map.cleanup)
        cls.pad = linux_zip.maak(cls.map.name)
        with zipfile.ZipFile(cls.pad) as z:
            cls.inhoud = {i.filename: i for i in z.infolist()}
            cls.starter = z.read(f"{NAAM}/zevenmijl-linux.sh")
            z.extractall(cls.map.name)

    def test_de_naam_en_de_inhoud(self):
        self.assertEqual(self.pad.name, f"{NAAM}-{VERSIE}-Linux.zip")
        boven = {n.split("/")[1] for n in self.inhoud} - {""}
        self.assertEqual(boven, set(linux_zip.INHOUD))

    def test_de_starters_blijven_van_linux(self):
        self.assertNotIn(b"\r", self.starter)
        for naam in ("zevenmijl-linux.sh", "zevenmijl-toetsen-linux.sh"):
            self.assertTrue(self.inhoud[f"{NAAM}/{naam}"].external_attr >> 16 & 0o100, f"{naam} is niet uitvoerbaar")

    def test_het_programma_start(self):
        """Uit de uitgepakte map, zonder iets van de repo."""
        omgeving = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"} | {"PYTHONIOENCODING": "utf-8"}
        r = subprocess.run([sys.executable, "leeravontuur.py", "--versie"], cwd=Path(self.map.name) / NAAM, env=omgeving,
                           capture_output=True, text=True, encoding="utf-8")
        self.assertIn(f"{NAAM} {VERSIE}", r.stdout, r.stderr)


if __name__ == "__main__":
    unittest.main()
