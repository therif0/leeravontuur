"""1.37.2: de startbestanden halen eerst de nieuwste versie op (tools/bijwerken.py). Starten gaat altijd door."""

import json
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

NIEUW = "zevenmijl-win.bat" if sys.platform == "win32" else "zevenmijl-linux.sh"
OUD = NIEUW.replace("zevenmijl", "leeravontuur")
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

    def met_startbestanden(self, inhoud):
        """De bron krijgt deze startbestanden en alles wat ze nodig hebben."""
        (self.bron / "tools").mkdir(exist_ok=True)
        shutil.copy(WORTEL / "tools" / "bijwerken.py", self.bron / "tools")
        shutil.copytree(WORTEL / "leeravontuur" / "kern", self.bron / "leeravontuur" / "kern", ignore=shutil.ignore_patterns("__pycache__"), dirs_exist_ok=True)
        for naam, data in inhoud.items():
            (self.bron / naam).write_bytes(data)
            (self.bron / naam).chmod(0o755)

    def start(self, naam):
        pad = str(self.kopie / naam)
        uit = subprocess.run(["cmd", "/c", pad] if sys.platform == "win32" else ["sh", pad], cwd=self.bron.parent, text=True,
                             capture_output=True, stdin=subprocess.DEVNULL, timeout=120)
        return uit.stdout.split("\n")[:-1], uit.stderr

    def test_het_startbestand_van_dit_systeem(self):
        """Van een andere map gestart: eerst bijwerken, dan de nieuwe versie starten, ook als het startbestand zelf verandert. Met de
        nieuwe naam en met de oude, die de nieuwe start."""
        inhoud = {naam: (WORTEL / naam).read_bytes() for naam in (NIEUW, OUD)}
        einde = "\r\n" if NIEUW.endswith("bat") else "\n"
        anders = {n: ((einde + "echo VERKEERDE REGEL" + einde) * 40).encode() + data for n, data in inhoud.items()}
        for naam, van, naar in ((NIEUW, "1.1.0", "1.2.0"), (OUD, "1.3.0", "1.4.0")):
            with self.subTest(naam):
                self.met_startbestanden(inhoud)
                self.uitbrengen(van)
                self.assertTrue(BW.werk_bij(self.kopie))
                self.met_startbestanden(anders)
                self.uitbrengen(naar)
                uit, fout = self.start(naam)
                self.assertEqual(uit, [f"Bijgewerkt: van versie {van} naar {naar}.", f"start {naar}"], fout)

    def test_van_1_51_0_naar_de_nieuwe_naam(self):
        """Wie met een snelkoppeling van 1.51.0 start, krijgt de nieuwe versie, en de keer daarna start diezelfde snelkoppeling ze weer."""
        vroeger = json.loads((WORTEL / "tests" / "oude_namen.json").read_text(encoding="utf-8"))["startbestanden"][OUD]
        self.met_startbestanden({OUD: (vroeger.replace("\n", "\r\n") if OUD.endswith("bat") else vroeger).encode()})
        self.uitbrengen("1.51.0")
        self.assertTrue(BW.werk_bij(self.kopie))
        self.met_startbestanden({naam: (WORTEL / naam).read_bytes() for naam in (NIEUW, OUD)})
        self.uitbrengen("1.52.0")
        self.assertEqual(self.start(OUD)[0], ["Bijgewerkt: van versie 1.51.0 naar 1.52.0.", "start 1.52.0"])
        self.assertTrue((self.kopie / NIEUW).exists())
        self.assertEqual(self.start(OUD)[0], ["start 1.52.0"])


if __name__ == "__main__":
    unittest.main()
