"""De CI in vier niveaus (tests/ci_niveau.py): welk bestand welk niveau krijgt, en wat de eindcontrole tegenhoudt."""

import contextlib
import io
import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests import ci_niveau as CN

REPO = Path(__file__).resolve().parent.parent
WORKFLOW = REPO / ".github" / "workflows" / "tests.yml"


class TestNiveau(unittest.TestCase):
    def test_elk_soort_bestand(self):
        for bestand, niveau in {
                "werk/toetsen.md": CN.GEEN, "leeravontuur structuur/index.json": CN.GEEN,
                "docs/handleiding/README.md": CN.DOCUMENTEN, "docs/handleiding/beelden/a.svg": CN.DOCUMENTEN,
                "CHANGELOG.md": CN.DOCUMENTEN, "README.md": CN.DOCUMENTEN,
                "docs/tools/handleiding.py": CN.NORMAAL, "leeravontuur/terminal/app.py": CN.NORMAAL,
                "leeravontuur/inhoud/leerlijnen/wiskunde.tafels.json": CN.NORMAAL, "tests/test_opslag.py": CN.NORMAAL,
                "werk/proef.py": CN.NORMAAL, ".gitignore": CN.NORMAAL, "iets/nieuws.xyz": CN.NORMAAL,
                "leeravontuur/kern/opslag.py": CN.MAXIMUM, "leeravontuur/kern/wachtwoord.py": CN.MAXIMUM,
                "leeravontuur.py": CN.MAXIMUM, ".github/workflows/tests.yml": CN.MAXIMUM, "tools/uitgave.py": CN.MAXIMUM,
                "tests/ci_niveau.py": CN.MAXIMUM}.items():
            with self.subTest(bestand):
                self.assertEqual(CN.niveau_van(bestand), niveau)

    def test_het_hoogste_telt(self):
        self.assertEqual(CN.kies(["werk/a.txt", "docs/b.txt"])[0], CN.DOCUMENTEN)
        self.assertEqual(CN.kies(["werk/a.txt", "leeravontuur/terminal/app.py", "README.md"])[0], CN.NORMAAL)
        niveau, reden = CN.kies(["leeravontuur/kern/opslag.py", "leeravontuur/terminal/app.py"])
        self.assertEqual(niveau, CN.MAXIMUM)
        self.assertIn("opslag.py", reden)

    def test_een_grote_verandering_is_maximum(self):
        veel = [f"leeravontuur/terminal/a{i}.py" for i in range(CN.VEEL)]
        self.assertEqual(CN.kies(veel)[0], CN.MAXIMUM)
        self.assertEqual(CN.kies(veel[1:])[0], CN.NORMAAL)
        self.assertEqual(CN.kies([f"leeravontuur structuur/leeravontuur/a{i}.py.json" for i in range(300)])[0], CN.GEEN)

    def test_niets_gevonden_is_maximum(self):
        self.assertEqual(CN.kies([])[0], CN.MAXIMUM)

    def test_de_lijst_wijst_naar_bestanden_die_bestaan(self):
        for pad in (*CN.ALTIJD_MAXIMUM, *CN.ZONDER_TEST, *CN.LOSSE_DOCUMENTEN):
            with self.subTest(pad):
                self.assertTrue((REPO / pad).exists(), f"{pad} bestaat niet (hernoemd?)")


class TestVergelijken(unittest.TestCase):
    """main() op een nagebouwde repo."""

    def setUp(self):
        self.map = tempfile.TemporaryDirectory()
        self.addCleanup(self.map.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.map.name)
        self.git("init", "-q")
        self.basis = self.commit("leeravontuur/kern/opslag.py", "werk/a.txt")

    def git(self, *args):
        r = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.autocrlf=false", *args],
                           check=True, capture_output=True, text=True)
        return r.stdout.strip()

    def commit(self, *bestanden):
        for b in bestanden:
            Path(b).parent.mkdir(parents=True, exist_ok=True)
            Path(b).write_text(f"{b}\n" * 9, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "x")
        return self.git("rev-parse", "HEAD")

    def niveau(self, *args):
        uit = Path(self.map.name, "uitvoer")
        uit.unlink(missing_ok=True)
        with mock.patch.dict(os.environ, {"GITHUB_OUTPUT": str(uit)}), contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            os.environ.pop("GITHUB_STEP_SUMMARY", None)
            self.assertEqual(CN.main(list(args)), 0)
        return re.fullmatch(r"niveau=(\w+)\n", uit.read_text(encoding="utf-8"))[1]

    def test_een_werkbestand_met_vreemde_tekens(self):
        kop = self.commit("werk/een idee é.txt")
        self.assertEqual(self.niveau("--basis", self.basis, "--kop", kop), CN.GEEN)

    def test_een_hernoemd_bestand_telt_op_zijn_oude_plaats(self):
        self.git("mv", "leeravontuur/kern/opslag.py", "werk/opslag.txt")
        self.git("commit", "-q", "-m", "x")
        self.assertEqual(self.niveau("--basis", self.basis), CN.MAXIMUM)

    def test_vergelijken_lukt_niet_is_maximum(self):
        for basis in ("", "0" * 40, "f" * 40):
            with self.subTest(basis):
                self.assertEqual(self.niveau("--basis", basis), CN.MAXIMUM)

    def test_een_vast_niveau(self):
        kop = self.commit("werk/b.txt")
        self.assertEqual(self.niveau("--vast", "maximum", "--basis", self.basis, "--kop", kop), CN.MAXIMUM)
        self.assertEqual(self.niveau("--vast", "", "--basis", self.basis, "--kop", kop), CN.GEEN)


class TestKlaar(unittest.TestCase):
    def klaar(self, gekozen, **uitslagen):
        alles = {"niveau": "success", "documenten": "skipped", "tests": "skipped", "windows": "skipped",
                 "aapjes": "skipped", **uitslagen}
        needs = {j: {"result": u, "outputs": {"niveau": gekozen} if j == "niveau" else {}} for j, u in alles.items()}
        with mock.patch.dict(os.environ, {"NEEDS": json.dumps(needs)}), contextlib.redirect_stdout(io.StringIO()):
            os.environ.pop("GITHUB_STEP_SUMMARY", None)
            return CN.main(["--klaar"]) == 0

    def test_groen_als_alles_van_het_niveau_slaagde(self):
        self.assertTrue(self.klaar(CN.GEEN))
        self.assertTrue(self.klaar(CN.DOCUMENTEN, documenten="success"))
        self.assertTrue(self.klaar(CN.NORMAAL, tests="success", windows="success"))
        self.assertTrue(self.klaar(CN.MAXIMUM, tests="success", windows="success", aapjes="success"))

    def test_rood_bij_een_fout_of_een_overgeslagen_test(self):
        for uitslag in ("failure", "cancelled", "skipped"):
            with self.subTest(uitslag):
                self.assertFalse(self.klaar(CN.NORMAAL, tests=uitslag, windows="success"))
                self.assertFalse(self.klaar(CN.MAXIMUM, tests="success", windows="success", aapjes=uitslag))
                self.assertFalse(self.klaar(CN.DOCUMENTEN, documenten=uitslag))
        self.assertFalse(self.klaar(CN.GEEN, tests="failure"))   # ook wat niet nodig was, mag niet mislukken

    def test_rood_zonder_niveau(self):
        self.assertFalse(self.klaar("", niveau="failure"))
        self.assertFalse(self.klaar("", tests="success", windows="success"))   # onbekend = zoals Maximum


class TestWorkflow(unittest.TestCase):
    def test_de_eindcontrole_wacht_op_elke_job(self):
        tekst = WORKFLOW.read_text(encoding="utf-8")
        jobs = re.findall(r"^  (\w+):$", tekst.split("\njobs:\n")[1], re.M)
        needs = re.search(r"needs: \[([^]]+)\]", tekst)[1].split(", ")
        self.assertEqual(set(jobs) - {"klaar"}, set(needs))
        self.assertEqual({j for lijst in CN.JOBS.values() for j in lijst} | {"niveau"}, set(needs))


if __name__ == "__main__":
    unittest.main()
