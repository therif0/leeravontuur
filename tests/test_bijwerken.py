"""1.37.2: de startbestanden halen eerst de nieuwste versie op (tools/bijwerken.py). Starten gaat altijd door."""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

WORTEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WORTEL / "tools"))
import bijwerken as BW  # noqa: E402

GIT = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.autocrlf=false", "-c", "init.defaultBranch=main"]


@unittest.skipUnless(shutil.which("git"), "git ontbreekt")
class TestBijwerken(unittest.TestCase):
    """Een nagebouwde GitHub (bron) en een kopie bij het kind (kopie)."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        p = mock.patch.dict(os.environ, {"LEERAVONTUUR_DATA": str(Path(tmp.name) / "data")})
        p.start()
        self.addCleanup(p.stop)
        os.environ.pop("LEERAVONTUUR_BIJWERKEN", None)
        self.bron, self.kopie = Path(tmp.name) / "bron", Path(tmp.name) / "kopie"
        self.bron.mkdir()
        self.git(self.bron, "init", "-q")
        self.uitbrengen("1.0.0")
        self.git(self.bron.parent, "clone", "-q", str(self.bron), str(self.kopie))

    def git(self, map_, *opdracht):
        subprocess.run([*GIT, *opdracht], cwd=map_, check=True, capture_output=True)

    def uitbrengen(self, versie):
        """Een nieuwe versie in de bron."""
        (self.bron / "leeravontuur").mkdir(exist_ok=True)
        (self.bron / "leeravontuur" / "__init__.py").write_text(
            re.sub('VERSIE = ".*"', f'VERSIE = "{versie}"', (WORTEL / "leeravontuur" / "__init__.py").read_text(encoding="utf-8")), encoding="utf-8")
        (self.bron / "leeravontuur.py").write_text(f'print("start {versie}")\n', encoding="utf-8")
        self.git(self.bron, "add", "-A")
        self.git(self.bron, "commit", "-qm", versie)

    def test_een_nieuwe_versie(self):
        self.uitbrengen("1.1.0")
        self.assertEqual(BW.werk_bij(self.kopie), "Bijgewerkt: van versie 1.0.0 naar 1.1.0.")
        self.assertEqual(BW.versie(self.kopie), "1.1.0")

    def test_niets_nieuws(self):
        self.assertEqual(BW.werk_bij(self.kopie), "")

    def test_geen_internet(self):
        self.uitbrengen("1.1.0")
        self.git(self.kopie, "remote", "set-url", "origin", str(self.bron) + "-weg")
        self.assertEqual(BW.werk_bij(self.kopie), "Bijwerken lukte niet. Je start met versie 1.0.0.")

    def test_een_traag_netwerk_houdt_het_kind_niet_tegen(self):
        with mock.patch.object(BW, "_git", side_effect=subprocess.TimeoutExpired("git", 1)):
            self.assertIn("Je start met versie 1.0.0", BW.werk_bij(self.kopie))

    def test_het_ophalen_stopt_na_de_wachttijd(self):
        """Een server die wel opneemt maar nooit antwoordt."""
        import socket
        with socket.create_server(("127.0.0.1", 0)) as s:
            self.git(self.kopie, "remote", "set-url", "origin", f"http://127.0.0.1:{s.getsockname()[1]}/x.git")
            with mock.patch.dict(os.environ, {"NO_PROXY": "127.0.0.1", "no_proxy": "127.0.0.1"}):
                begin = time.monotonic()
                self.assertIn("lukte niet", BW.werk_bij(self.kopie, wacht=2))
                self.assertLess(time.monotonic() - begin, 20)

    def test_zonder_git(self):
        with mock.patch.object(BW.subprocess, "run", side_effect=FileNotFoundError("git")):
            self.assertIn("Je start met versie 1.0.0", BW.werk_bij(self.kopie))

    def test_eigen_wijzigingen_blijven_staan(self):
        self.uitbrengen("1.1.0")
        (self.kopie / "leeravontuur.py").write_text("eigen werk\n", encoding="utf-8")
        self.assertIn("lukte niet", BW.werk_bij(self.kopie))
        self.assertEqual((self.kopie / "leeravontuur.py").read_text(encoding="utf-8"), "eigen werk\n")

    def test_wanneer_niet(self):
        """Een zip, een toets, uitgezet, of het programma is al open: niets doen en niets zeggen."""
        self.uitbrengen("1.1.0")
        self.assertEqual(BW.werk_bij(self.bron.parent), "")
        for argument in ("--toets", "--toetsid"):
            self.assertEqual(BW.werk_bij(self.kopie, [argument]), "")
        with mock.patch.dict(os.environ, {"LEERAVONTUUR_BIJWERKEN": "nee"}):
            self.assertEqual(BW.werk_bij(self.kopie), "")
        with mock.patch("leeravontuur.kern.slot.bezet", return_value="sinds 14:02"):
            self.assertEqual(BW.werk_bij(self.kopie), "")
        self.assertEqual(BW.versie(self.kopie), "1.0.0")

    def test_het_startbestand_van_dit_systeem(self):
        """Van een andere map gestart: eerst bijwerken, dan de nieuwe versie starten, ook als het startbestand zelf verandert."""
        naam = "leeravontuur-win.bat" if sys.platform == "win32" else "leeravontuur-linux.sh"
        (self.bron / "tools").mkdir()
        shutil.copy(WORTEL / naam, self.bron / naam)
        shutil.copy(WORTEL / "tools" / "bijwerken.py", self.bron / "tools")
        shutil.copytree(WORTEL / "leeravontuur" / "kern", self.bron / "leeravontuur" / "kern", ignore=shutil.ignore_patterns("__pycache__"))
        self.uitbrengen("1.1.0")
        self.assertTrue(BW.werk_bij(self.kopie))
        einde = "\r\n" if naam.endswith("bat") else "\n"
        (self.bron / naam).write_bytes(((einde + "echo VERKEERDE REGEL" + einde) * 40).encode() + (WORTEL / naam).read_bytes())
        self.uitbrengen("1.2.0")
        pad = str(self.kopie / naam)
        uit = subprocess.run(["cmd", "/c", pad] if sys.platform == "win32" else ["sh", pad], cwd=self.bron.parent, text=True,
                             capture_output=True, stdin=subprocess.DEVNULL, timeout=120)
        self.assertEqual(uit.stdout.split("\n")[:-1], ["Bijgewerkt: van versie 1.1.0 naar 1.2.0.", "start 1.2.0"], uit.stderr)


if __name__ == "__main__":
    unittest.main()
