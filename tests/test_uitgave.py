"""tools/uitgave.py: de ontbrekende tags, de releases en de oude branches, op een nagebouwde repo."""

import contextlib
import io
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tools import uitgave


class NepHub(uitgave.GitHub):
    """GitHub zonder netwerk: vaste antwoorden, en wat er gestart werd."""

    def __init__(self, sleutel="x", pulls=(), releases=(), runs=()):
        self.repo, self.sleutel, self.pulls, self.releases, self.runs = "ik/repo", sleutel, pulls, releases, runs
        self.gestart = []

    def vraag(self, pad, data=None):
        if data is not None:
            self.gestart.append(data["inputs"]["tag"])
        elif pad.startswith("pulls"):
            return [p for p in self.pulls if f"state={p['state']}" in pad]
        elif pad.startswith("releases"):
            return self.releases
        else:
            return {"workflow_runs": self.runs}


def pull(tak, commit, state="closed", merged=None, repo="ik/repo"):
    return {"state": state, "merged_at": merged, "head": {"ref": tak, "sha": commit, "repo": {"full_name": repo}}}


def release(tag, *namen):
    return {"tag_name": tag, "assets": [{"name": n} for n in namen]}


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

    def draai(self, *args, mag=True, hub=None):
        uit = io.StringIO()
        with contextlib.redirect_stdout(uit), contextlib.redirect_stderr(uit):
            code = uitgave.main(args, self.map, mag if callable(mag) else lambda _: mag, hub or NepHub())
        return code, uit.getvalue()

    def tags(self):
        return dict(reversed(r.split("\trefs/tags/")) for r in self.git("ls-remote", "--tags", "origin").splitlines())

    def test_alleen_tussenversies_op_de_juiste_commit(self):
        code, uit = self.draai()
        self.assertEqual(code, 0, uit)
        self.assertEqual(self.tags(), {"v1.3.0": self.commits["1.3.0"], "v1.4.0": self.commits["na"]})
        self.assertIn("niets te doen", self.draai()[1])   # nog eens: alles bestaat al

    def test_de_nieuwste_tag_gaat_eerst(self):
        """Zo ziet GitHub bij elke andere tag dat er al een nieuwere is: alleen de laatste van een reeks krijgt een release."""
        echt, volgorde = uitgave.git, []

        def git(*args, **extra):
            if args[0] == "push":
                volgorde.append(args[2].split("refs/tags/")[1])
            return echt(*args, **extra)
        with mock.patch.object(uitgave, "git", git):
            uit = self.draai()[1]
        self.assertEqual(volgorde, ["v1.4.0", "v1.3.0"])
        self.assertIn("Alleen een tag v1.3.0", uit)
        self.assertIn("Nieuwe uitgave v1.4.0", uit)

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

    def takken(self):
        return {r.split("refs/heads/")[1] for r in self.git("ls-remote", "--heads", "origin").splitlines()}

    def test_gesloten_takken_na_een_aparte_vraag(self):
        top = self.git("rev-parse", "HEAD")
        dicht = NepHub(pulls=[pull("bezig", top)])
        self.assertIn("bezig", self.draai("--takken", "--proef", hub=dicht)[1])
        self.draai("--takken", mag=lambda t: "Ook" not in t, hub=dicht)
        self.assertEqual(self.takken(), {"main", "bezig"})   # nee op de tweede vraag
        self.draai("--takken", hub=dicht)
        self.assertEqual(self.takken(), {"main"})

    def test_een_tak_waar_nog_iets_mee_is_blijft(self):
        top = self.git("rev-parse", "HEAD")
        for wat, pulls in (("er kwam nog werk bij", [pull("bezig", self.commits["1.4.0"])]),
                           ("ook een open pull request", [pull("bezig", top), pull("bezig", top, "open")]),
                           ("van iemand anders", [pull("bezig", top, repo="ander/repo")]),
                           ("samengevoegd in een andere branch", [pull("bezig", top, merged="2026-12-23")])):
            with self.subTest(wat):
                self.draai("--takken", hub=NepHub(pulls=pulls))
                self.assertIn("bezig", self.takken())

    def test_releases_start_alleen_wat_mislukte(self):
        self.draai()
        goed = release("v1.3.0", "Leeravontuur-1.3.0-Windows.zip")
        for wat, hub, verwacht in (
                ("alles in orde", NepHub(releases=[goed, release("v1.4.0", "Leeravontuur-1.4.0-Windows.zip")]), []),
                ("een oudere zonder release", NepHub(releases=[release("v1.4.0", "Leeravontuur-1.4.0-Windows.zip")]), []),
                ("geen release", NepHub(releases=[goed]), ["v1.4.0"]),
                ("geen zip", NepHub(releases=[goed, release("v1.4.0")]), ["v1.4.0"]),
                ("nog bezig", NepHub(releases=[goed], runs=[
                    {"status": "in_progress", "event": "push", "head_branch": "v1.4.0"}]), []),
                ("een herstart loopt", NepHub(releases=[goed], runs=[
                    {"status": "queued", "event": "workflow_dispatch", "head_branch": "main"}]), []),
                ("een oude mislukte run", NepHub(releases=[goed], runs=[
                    {"status": "completed", "event": "push", "head_branch": "v1.4.0"}]), ["v1.4.0"])):
            with self.subTest(wat):
                self.draai("--releases", "--proef", hub=hub)
                self.assertEqual(hub.gestart, [])
                self.draai("--releases", hub=hub)
                self.assertEqual(hub.gestart, verwacht)

    def test_github_antwoordt_niet_maar_git_wel(self):
        hub = NepHub()
        hub.vraag = mock.Mock(side_effect=uitgave.GeenGitHub("dicht"))
        code, uit = self.draai("--alles", hub=hub)
        self.assertEqual((code, set(self.tags())), (1, {"v1.3.0", "v1.4.0"}))   # de tags staan er toch
        self.assertEqual(self.draai("--releases", hub=hub)[0], 1)
        self.assertEqual(self.takken(), {"main", "bezig"})
        self.assertIn("lukte niet", uit)

    def test_zonder_sleutel_alleen_tonen(self):
        self.draai()
        hub = NepHub(sleutel=None)
        code, uit = self.draai("--alles", hub=hub)
        self.assertEqual((code, hub.gestart), (0, []))
        self.assertIn("https://github.com/ik/repo/actions", uit)

    def test_de_repo_uit_het_adres(self):
        for adres in ("https://github.com/ik/repo.git", "https://github.com/ik/repo", "git@github.com:ik/repo.git"):
            self.git("remote", "set-url", "origin", adres)
            with mock.patch.object(uitgave, "sleutel", return_value=None), \
                    mock.patch.object(uitgave.GitHub, "vraag", autospec=True,
                                      side_effect=lambda hub, pad: {"full_name": hub.repo + "-nieuw"}):
                self.assertEqual(uitgave.GitHub(self.map).repo, "ik/repo-nieuw")   # na een naamswijziging


if __name__ == "__main__":
    unittest.main()
