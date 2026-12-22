"""Een uitgave maken: de ontbrekende tags zetten en de samengevoegde branches opruimen. Voor de ontwikkelaar.

Starten met `bash tools/uitgave.sh` (Linux) of `powershell -ExecutionPolicy Bypass -File tools\\uitgave.ps1` (Windows).
  --proef    toont alleen wat er zou gebeuren
  --takken   verwijdert ook op GitHub de branches die al helemaal in main zitten

Alleen git is nodig. Een tag van een tussenversie (1.4.0) is genoeg: GitHub bouwt daarna zelf de Windows-zip en maakt de
release met de tekst uit CHANGELOG.md (.github/workflows/windows-release.yml). Wat al bestaat, blijft zoals het is, en
het script vraagt eerst of het mag."""

import argparse
import re
import subprocess
import sys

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


def vraag(tekst):
    return input(f"{tekst} [j/n] ").strip().lower() in ("j", "ja", "y", "yes")


def main(argv=None, map_=None, mag=vraag):
    p = argparse.ArgumentParser(description="De ontbrekende tags zetten en samengevoegde branches opruimen.")
    p.add_argument("--proef", action="store_true", help="alleen tonen wat er zou gebeuren")
    p.add_argument("--takken", action="store_true", help="ook de samengevoegde branches op GitHub verwijderen")
    args = p.parse_args(argv)
    try:
        git("fetch", "--prune", "origin", map_=map_)
        tags = ontbrekend(map_)
        takken = klare_takken(map_) if args.takken else []
        for tag, commit in tags:
            print(f"Nieuwe uitgave {tag}: {git('log', '-1', '--format=%h %s', commit, map_=map_)}")
        for tak in takken:
            print(f"Weg op GitHub: {tak}")
        if not tags and not takken:
            print("Er is niets te doen: elke tussenversie heeft haar tag.")
            return 0
        if args.proef or not mag("Dit nu doen?"):
            print("Er is niets veranderd.")
            return 0
        for tag, commit in tags:   # rechtstreeks op GitHub: er blijft geen halve tag op deze computer staan
            git("push", "origin", f"{commit}:refs/tags/{tag}", map_=map_)
            print(f"✔ {tag}" if (sys.stdout.encoding or "").lower().startswith("utf") else f"ok {tag}")
        for tak in takken:
            git("push", "origin", "--delete", tak, map_=map_)
            print(f"weg: {tak}")
    except RuntimeError as e:
        print(f"Het lukte niet. {e}", file=sys.stderr)
        return 1
    if tags:
        print("Klaar. GitHub bouwt nu de Windows-zip en maakt daarna zelf de release: dat duurt ongeveer 45 minuten.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
