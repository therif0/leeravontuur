"""tools/uitgave.py: de ontbrekende tags en de samengevoegde branches, op een nagebouwde repo."""

import contextlib
import io
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools import uitgave


@unittest.skipUnless(shutil.which("git"), "git is nodig")
class TestUitgave(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.ver, self.map = Path(self.tmp.name) / "ver.git", Path(self.tmp.name) / "hier"
        subprocess.run(["git", "init", "-q", "--bare", str(self.ver)], check=True)
        subprocess.run(["git", "init", "-q", "-b", "main", str(self.map)], check=True)
        for k, v in (("user.name", "Test"), ("user.email", "test@example.invalid"), ("commit.gpgsign", "false")):
            self.git("config", k, v)
        self.git("remote", "add", "origin", str(self.ver))
        (self.map / "leeravontuur").mkdir()
        self.commits = {v: self.versie(v) for v in ("1.2.5", "1.3.0", "1.3.1", "1.4.0")}
        self.commits["na"] = self.versie("1.4.0", "docs")   # een commit zonder nieuwe versie
        self.versie("1.4.1")
        self.git("branch", "klaar")
        self.git("push", "-q", "origin", "main", "klaar")
        self.git("checkout", "-q", "-b", "bezig")
        self.versie("1.5.0")
        self.git("push", "-q", "origin", "bezig")

    def tearDown(self):
        self.tmp.cleanup()

    def git(self, *args):
        return uitgave.git(*args, map_=self.map)

    def versie(self, v, extra=""):
        (self.map / "leeravontuur" / "__init__.py").write_text(f'VERSIE = "{v}"\n# {extra}\n', encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-q", "-m", f"{v} {extra}")
        return self.git("rev-parse", "HEAD")

    def draai(self, *args, mag=True):
        uit = io.StringIO()
        with contextlib.redirect_stdout(uit), contextlib.redirect_stderr(uit):
            code = uitgave.main(args, self.map, lambda _: mag)
        return code, uit.getvalue()

    def tags(self):
        return dict(reversed(r.split("\trefs/tags/")) for r in self.git("ls-remote", "--tags", "origin").splitlines())

    def test_alleen_tussenversies_op_de_juiste_commit(self):
        code, uit = self.draai()
        self.assertEqual(code, 0, uit)
        self.assertEqual(self.tags(), {"v1.3.0": self.commits["1.3.0"], "v1.4.0": self.commits["na"]})
        self.assertIn("niets te doen", self.draai()[1])   # nog eens: alles bestaat al

    def test_proef_en_nee_veranderen_niets(self):
        for args, mag in ((("--proef", "--takken"), True), (("--takken",), False)):
            code, uit = self.draai(*args, mag=mag)
            self.assertEqual((code, self.tags()), (0, {}))
            self.assertIn("v1.4.0", uit)
            self.assertIn("klaar", self.git("ls-remote", "--heads", "origin"))

    def test_takken_alleen_wat_in_main_zit(self):
        self.draai("--takken")
        takken = self.git("ls-remote", "--heads", "origin")
        self.assertNotIn("refs/heads/klaar", takken)
        self.assertIn("refs/heads/bezig", takken)
        self.assertIn("refs/heads/main", takken)

    def test_geen_verbinding_geeft_een_gewone_melding(self):
        self.git("remote", "set-url", "origin", str(self.ver) + "-weg")
        code, uit = self.draai()
        self.assertEqual(code, 1)
        self.assertIn("Het lukte niet", uit)


if __name__ == "__main__":
    unittest.main()
