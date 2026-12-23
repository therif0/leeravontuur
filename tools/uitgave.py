"""Een uitgave maken: de ontbrekende tags zetten, de releases nakijken en oude branches opruimen. Voor de ontwikkelaar.

Starten met `bash tools/uitgave.sh` (Linux) of `powershell -ExecutionPolicy Bypass -File tools\\uitgave.ps1` (Windows).
  --proef    toont alleen wat er zou gebeuren
  --takken   verwijdert ook op GitHub de branches die al helemaal in main zitten, en na een aparte vraag die van een
             pull request die gesloten is zonder samenvoegen
  --releases kijkt of de nieuwste tag haar release met de Windows-zip heeft, en start ze opnieuw als dat mislukte
  --alles    --takken en --releases samen

Voor de tags en de samengevoegde branches is alleen git nodig. De rest leest van GitHub; is die repo privé, of moet er
iets opnieuw starten, dan is ook GitHub CLI nodig (één keer `gh auth login`), of een GH_TOKEN. Een tag van
een tussenversie (1.4.0) is genoeg: GitHub test en bouwt daarna zelf de Windows-zip en maakt de release met de tekst uit
CHANGELOG.md (.github/workflows/windows-release.yml). Van een reeks versies krijgt elke versie haar tag, maar alleen de
laatste een release: de andere tags kosten geen test. Wat al bestaat, blijft zoals het is, en het script vraagt eerst of
het mag."""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request

VANAF = (1, 3, 0)   # oudere versies hebben hun tag al, of blijven zonder
VERSIE = re.compile(r'^VERSIE = "(\d+)\.(\d+)\.(\d+)"', re.M)


def git(*args, map_=None, mag_falen=False):
    r = subprocess.run(["git", *args], cwd=map_, capture_output=True, text=True, encoding="utf-8")
    if r.returncode and not mag_falen:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout.strip()


def ontbrekend(map_=None):
    """[(tag, commit)] van de tussenversies op main zonder tag, van oud naar nieuw. De commit = de laatste op main met
    die versie (de herstelversies erna horen bij de volgende uitgave)."""
    tags = {r.split("refs/tags/")[1].removesuffix("^{}") for r in
            git("ls-remote", "--tags", "origin", map_=map_).splitlines()}
    gevonden = {}
    for commit in git("log", "--first-parent", "--format=%H", "origin/main", map_=map_).splitlines():
        m = VERSIE.search(git("show", f"{commit}:leeravontuur/__init__.py", map_=map_, mag_falen=True))
        versie = tuple(map(int, m.groups())) if m else (0, 0, 0)
        if versie < VANAF:
            break
        if versie[2] == 0:
            gevonden.setdefault(versie, commit)
    alle = [("v" + ".".join(map(str, v)), c) for v, c in sorted(gevonden.items())]
    return [(tag, commit) for tag, commit in alle if tag not in tags]


def klare_takken(map_=None):
    """De branches op GitHub die helemaal in main zitten."""
    uit = git("branch", "-r", "--merged", "origin/main", "--format=%(refname:lstrip=3)", map_=map_).splitlines()
    return sorted(t for t in uit if t not in ("main", "HEAD"))


def sleutel():
    """De sleutel voor GitHub: GH_TOKEN, anders die van GitHub CLI, anders None (alleen lezen, en alleen publiek)."""
    if os.environ.get("GH_TOKEN"):
        return os.environ["GH_TOKEN"]
    if not shutil.which("gh"):
        return None
    return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip() or None


class GeenGitHub(RuntimeError):
    """GitHub antwoordt niet. Wat met git alleen kan, gaat door."""


class GitHub:
    """De paar vragen aan GitHub die git niet kan stellen."""

    def __init__(self, map_=None):
        m = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?/?$", git("remote", "get-url", "origin", map_=map_))
        if not m:
            raise GeenGitHub("deze map hoort niet bij een repo op GitHub.")
        self.repo, self.sleutel = m.group(1), sleutel()
        self.repo = self.vraag("")["full_name"]   # de naam van nu: een kopie van vóór een naamswijziging heeft nog de oude

    def vraag(self, pad, data=None):
        kop = {"Accept": "application/vnd.github+json", "User-Agent": "leeravontuur-uitgave"}
        if self.sleutel:
            kop["Authorization"] = f"Bearer {self.sleutel}"
        try:
            with urllib.request.urlopen(urllib.request.Request(
                    f"https://api.github.com/repos/{self.repo}/{pad}".rstrip("/"), headers=kop,
                    data=None if data is None else json.dumps(data).encode()), timeout=30) as antwoord:
                return json.loads(antwoord.read() or "null")
        except (OSError, ValueError) as e:   # ook HTTPError en URLError
            raise GeenGitHub(f"GitHub antwoordt niet zoals verwacht ({e}).") from e

    def gesloten(self):
        """{branch: commit} van de pull requests die gesloten zijn zonder samenvoegen, zonder die met een open pull request."""
        open_ = {p["head"]["ref"] for p in self.vraag("pulls?state=open&per_page=100")}
        return {p["head"]["ref"]: p["head"]["sha"] for p in reversed(self.vraag("pulls?state=closed&per_page=100"))
                if not p["merged_at"] and p["head"]["ref"] not in open_
                and (p["head"]["repo"] or {}).get("full_name") == self.repo}

    def met_zip(self):
        """De tags met een release waar de Windows-zip bij zit."""
        return {r["tag_name"] for r in self.vraag("releases?per_page=100")
                if any(a["name"].endswith("-Windows.zip") for a in r["assets"])}

    def bezig(self):
        """De tags waarvan de release nu gebouwd wordt. None = er loopt een herstart, en die zegt niet van welke tag."""
        runs = [r for r in self.vraag("actions/workflows/windows-release.yml/runs?per_page=100")["workflow_runs"]
                if r["status"] != "completed"]
        return None if any(r["event"] == "workflow_dispatch" for r in runs) else {r["head_branch"] for r in runs}

    def herstart(self, tag):
        self.vraag("actions/workflows/windows-release.yml/dispatches", {"ref": "main", "inputs": {"tag": tag}})


def gesloten_takken(hub, map_=None):
    """De branches van gesloten pull requests waar daarna niets meer bij kwam. Hun werk zit niet in main."""
    nu = dict(reversed(r.split("\trefs/heads/")) for r in git("ls-remote", "--heads", "origin", map_=map_).splitlines())
    klaar = klare_takken(map_)
    return sorted(t for t, commit in hub.gesloten().items() if t != "main" and t not in klaar and nu.get(t) == commit)


def zonder_release(hub, map_=None):
    """(tag, bezig): de nieuwste tag als ze geen release met zip heeft (anders None), en of GitHub ze nu bouwt (None =
    niet te zien). Een oudere tag zonder release is geen fout: van een reeks krijgt alleen de laatste er een."""
    tags = {r.split("refs/tags/")[1].removesuffix("^{}") for r in
            git("ls-remote", "--tags", "origin", map_=map_).splitlines()}
    nummer = {t: tuple(map(int, t[1:].split("."))) for t in tags if re.fullmatch(r"v\d+\.\d+\.\d+", t)}
    nieuwste = max(nummer, key=nummer.get, default=None)
    if nieuwste is None or nieuwste in hub.met_zip():
        return None, False
    bezig = hub.bezig()
    return nieuwste, None if bezig is None else nieuwste in bezig


def releases_nakijken(hub, mag, proef, map_=None):
    tag, bezig = zonder_release(hub, map_)
    if tag is None:
        print("Releases: de nieuwste tag heeft er een, met de Windows-zip.")
        return
    if bezig is None:
        print("Releases: GitHub bouwt er een opnieuw. Kijk later nog eens.")
        return
    if bezig:
        print(f"Release die GitHub nu bouwt: {tag}")
        return
    print(f"De nieuwste tag heeft geen release, of geen Windows-zip: {tag}")
    if not hub.sleutel:
        print(f"Opnieuw starten: https://github.com/{hub.repo}/actions/workflows/windows-release.yml, knop Run workflow,"
              " of installeer GitHub CLI en doe één keer: gh auth login")
    elif not proef and mag("Deze opnieuw bouwen?"):
        hub.herstart(tag)
        print(f"opnieuw gestart: {tag}")


def vraag(tekst):
    return input(f"{tekst} [j/n] ").strip().lower() in ("j", "ja", "y", "yes")


def takken_weg(takken, map_=None):
    for tak in takken:
        git("push", "origin", "--delete", tak, map_=map_)
        print(f"weg: {tak}")


def main(argv=None, map_=None, mag=vraag, hub=None):
    p = argparse.ArgumentParser(description="De ontbrekende tags zetten, de releases nakijken en oude branches opruimen.")
    p.add_argument("--proef", action="store_true", help="alleen tonen wat er zou gebeuren")
    p.add_argument("--takken", action="store_true", help="ook de oude branches op GitHub verwijderen")
    p.add_argument("--releases", action="store_true", help="ook nakijken of elke tag haar release heeft")
    p.add_argument("--alles", action="store_true", help="--takken en --releases samen")
    args = p.parse_args(argv)
    met_takken, met_releases = args.takken or args.alles, args.releases or args.alles
    code = 0
    try:
        git("fetch", "--prune", "origin", map_=map_)
        tags = ontbrekend(map_)
        if met_releases and not tags:   # komt er een nieuwe tag bij, dan krijgt die straks de release
            try:
                releases_nakijken(hub or GitHub(map_), mag, args.proef, map_)
            except GeenGitHub as e:
                print(f"De releases nakijken lukte niet. {e}", file=sys.stderr)
                code = 1
        takken = klare_takken(map_) if met_takken else []
        for tag, commit in tags:
            print(f"{'Nieuwe uitgave' if tag == tags[-1][0] else 'Alleen een tag'} {tag}: {git('log', '-1', '--format=%h %s', commit, map_=map_)}")
        for tak in takken:
            print(f"Weg op GitHub: {tak}")
        if not tags and not takken:
            print("Er is niets te doen: elke tussenversie heeft haar tag" + (
                ", en geen enkele branch zit al in main." if met_takken else "."))
        elif args.proef or not mag("Dit nu doen?"):
            print("Er is niets veranderd.")
            tags = []
        else:
            # Rechtstreeks op GitHub: er blijft geen halve tag op deze computer staan. De nieuwste eerst: zo ziet GitHub bij
            # elke andere tag dat er al een nieuwere is, en slaat het die over.
            for tag, commit in reversed(tags):
                git("push", "origin", f"{commit}:refs/tags/{tag}", map_=map_)
                print(f"✔ {tag}" if (sys.stdout.encoding or "").lower().startswith("utf") else f"ok {tag}")
            takken_weg(takken, map_)
        if met_takken:
            dicht = gesloten_takken(hub or GitHub(map_), map_)
            for tak in dicht:
                print(f"Gesloten zonder samenvoegen, niet in main: {tak}")
            if dicht and not args.proef and mag("Ook deze verwijderen?"):
                takken_weg(dicht, map_)
    except RuntimeError as e:
        print(f"Het lukte niet. {e}", file=sys.stderr)
        return 1
    if tags:
        print(f"Klaar. GitHub test en bouwt nu {tags[-1][0]} en maakt daarna zelf de release. Dat duurt ongeveer een uur."
              " Kijk daarna met --releases of alles gelukt is.")
    return code


if __name__ == "__main__":
    sys.exit(main())
