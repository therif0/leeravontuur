"""Hoeveel test de CI? Vier niveaus, volgens de bestanden die veranderden (werk/afgewerkt/ci-niveaus.md).

    python tests/ci_niveau.py --basis SHA --kop SHA   het niveau van wat veranderde
    python tests/ci_niveau.py --vast maximum          een vast niveau (een uitgave, het label ci-maximum)
    python tests/ci_niveau.py --klaar                 de eindcontrole: slaagde alles wat bij het niveau hoort?

Het hoogste niveau telt. Bij twijfel hoger: een onbekend bestand is Normaal, en lukt het vergelijken niet, dan Maximum.
"""

import argparse
import json
import os
import subprocess
import sys

GEEN, DOCUMENTEN, NORMAAL, MAXIMUM = NIVEAUS = ("geen", "documenten", "normaal", "maximum")
VEEL = 20   # zoveel programmabestanden of meer = Maximum

# wat bij een fout het meeste kwaad doet: de gegevens, wachtwoord en licentie, het starten, de CI en de uitgave zelf
# (een map eindigt op /)
ALTIJD_MAXIMUM = (
    "leeravontuur/kern/opslag.py", "leeravontuur/kern/bewaarvorm.py", "leeravontuur/kern/paden.py",
    "leeravontuur/kern/slot.py", "leeravontuur/kern/wachtwoord.py", "leeravontuur/kern/herstel.py",
    "leeravontuur/kern/licentie.py", "leeravontuur/kern/ed25519.py", "leeravontuur/__main__.py", "leeravontuur.py",
    "zevenmijl-win.bat", "zevenmijl-linux.sh", "zevenmijl-toetsen-win.bat", "zevenmijl-toetsen-linux.sh",
    "leeravontuur-win.bat", "leeravontuur-linux.sh", "leeravontuur-toetsen-win.bat", "leeravontuur-toetsen-linux.sh",
    "requirements.txt", "tests/ci.py", "tests/ci_niveau.py",
    ".github/", "tools/")
ZONDER_TEST = ("werk/",)   # geen enkele test leest deze map
LOSSE_DOCUMENTEN = ("README.md", "CHANGELOG.md", "CLAUDE.md", "LICENSE")

# de jobs van tests.yml die bij een niveau moeten slagen
JOBS = {GEEN: (), DOCUMENTEN: ("documenten",), NORMAAL: ("tests", "windows"), MAXIMUM: ("tests", "windows", "aapjes")}


def niveau_van(bestand):
    """Het niveau van één bestand (pad vanaf de map van de repo, met /)."""
    if any(bestand.startswith(p) if p.endswith("/") else bestand == p for p in ALTIJD_MAXIMUM):
        return MAXIMUM
    if bestand.endswith(".py"):
        return NORMAAL
    if bestand.startswith(ZONDER_TEST):
        return GEEN
    if bestand.startswith("docs/") or bestand in LOSSE_DOCUMENTEN:
        return DOCUMENTEN
    return NORMAAL


def kies(bestanden):
    """(niveau, reden) voor alles wat veranderde."""
    if not bestanden:
        return MAXIMUM, "geen veranderde bestanden gevonden: voor de zekerheid alles"
    niveau, bestand = max(((niveau_van(b), b) for b in bestanden), key=lambda x: NIVEAUS.index(x[0]))
    programma = sum(b.startswith("leeravontuur/") and b.endswith(".py") for b in bestanden)
    if programma >= VEEL and niveau != MAXIMUM:
        return MAXIMUM, f"een grote verandering: {programma} programmabestanden"
    return niveau, f"door {bestand} ({len(bestanden)} bestanden veranderd)"


def veranderd(basis, kop):
    """De bestanden die veranderden sinds de splitsing van basis; een hernoemd bestand telt op beide plaatsen. None = het
    vergelijken lukte niet."""
    r = subprocess.run(["git", "diff", "--name-only", "--no-renames", "-z", f"{basis}...{kop}", "--"],
                       capture_output=True)
    if r.returncode:
        print(r.stderr.decode("utf-8", "replace"), file=sys.stderr)
        return None
    return [b for b in r.stdout.decode("utf-8", "replace").split("\0") if b]


def ontbreekt(niveau, uitslagen):
    """Wat de eindcontrole tegenhoudt: {job: uitslag}. uitslagen = {job: "success", "failure", "skipped", …}. Een job die
    bij het niveau hoort, moet geslaagd zijn (niet overgeslagen); een andere mag overgeslagen zijn, niet mislukt."""
    nodig = {"niveau", *JOBS.get(niveau, JOBS[MAXIMUM])}
    uit = {j: uitslagen.get(j, "ontbreekt") for j in nodig if uitslagen.get(j) != "success"}
    uit.update({j: u for j, u in uitslagen.items() if j not in nodig and u not in ("success", "skipped")})
    return uit


def meld(regel, uitvoer=()):
    print(regel)
    for naam, tekst in (("GITHUB_STEP_SUMMARY", regel), *(("GITHUB_OUTPUT", u) for u in uitvoer)):
        if os.environ.get(naam):
            with open(os.environ[naam], "a", encoding="utf-8") as f:
                f.write(tekst + "\n")


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--basis", default="")
    p.add_argument("--kop", default="HEAD")
    p.add_argument("--vast", default="", choices=("", *NIVEAUS))
    p.add_argument("--klaar", action="store_true")
    args = p.parse_args(argv)
    if args.klaar:   # NEEDS = de context needs van GitHub
        needs = json.loads(os.environ["NEEDS"])
        niveau = needs["niveau"].get("outputs", {}).get("niveau", "")
        fout = ontbreekt(niveau, {j: n["result"] for j, n in needs.items()})
        meld(f"CI klaar ({niveau or 'onbekend niveau'}): " +
             (", ".join(f"{j} = {u}" for j, u in sorted(fout.items())) if fout else "alles wat nodig is, slaagde"))
        return 1 if fout else 0
    if args.vast:
        niveau, reden = args.vast, "met de hand of voor een uitgave"
    else:
        bestanden = veranderd(args.basis, args.kop) if args.basis.strip("0") else None
        niveau, reden = kies(bestanden) if bestanden is not None else (MAXIMUM, "vergelijken lukte niet")
    meld(f"Niveau: {niveau}, {reden}", [f"niveau={niveau}"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
