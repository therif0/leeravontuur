"""Maak de titel en tekst voor een GitHub-release uit de sectie in CHANGELOG.md."""

import argparse
import re
from pathlib import Path


def release_notities(changelog, versie):
    """(titel, tekst) van een versie. Een tussenversie (1.4.0) neemt de herstelversies sinds de vorige tussenversie mee
    (1.3.1, 1.3.2 …): die krijgen zelf geen release."""
    regels = changelog.splitlines()
    kop = re.compile(rf"^## {re.escape(versie)}(?:\s+.*)?$")
    begin = next((i for i, regel in enumerate(regels) if kop.fullmatch(regel)), None)
    if begin is None:
        raise ValueError(f"Geen changelog-sectie voor versie {versie}.")

    koppen = [i for i in range(begin + 1, len(regels)) if regels[i].startswith("## ")] + [len(regels)]
    tekst = "\n".join(regels[begin + 1:koppen[0]]).strip()
    if not tekst:
        raise ValueError(f"De changelog-sectie voor versie {versie} is leeg.")
    if versie.endswith(".0"):
        herstel = re.compile(r"^## \d+\.\d+\.(?!0\b)\d+")
        einde = next(i for i in koppen if i == len(regels) or not herstel.match(regels[i]))
        tekst = "\n".join(regels[begin + 1:einde]).strip()
    return regels[begin][3:].strip(), tekst


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("versie")
    parser.add_argument("--uitvoermap", type=Path, required=True)
    args = parser.parse_args(argv)

    changelog = Path(__file__).resolve().parents[1] / "CHANGELOG.md"
    titel, tekst = release_notities(changelog.read_text(encoding="utf-8"), args.versie)
    args.uitvoermap.mkdir(parents=True, exist_ok=True)
    (args.uitvoermap / "titel.txt").write_text(titel + "\n", encoding="utf-8")
    (args.uitvoermap / "notities.md").write_text(tekst + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
