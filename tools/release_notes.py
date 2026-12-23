"""Maak de titel en tekst voor een GitHub-release uit de sectie in CHANGELOG.md."""

import argparse
import re
from pathlib import Path


def nummer(versie):
    return tuple(map(int, versie.removeprefix("v").split(".")))


def release_notities(changelog, versie, releases=()):
    """(titel, tekst) van een versie. Een tussenversie (1.4.0) neemt de herstelversies sinds de vorige tussenversie mee
    (1.3.1, 1.3.2 …): die krijgen zelf geen release. releases = de tags met een release: van een reeks versies krijgt
    alleen de laatste er een, dus de titels van de tussenversies sinds de vorige release staan eronder."""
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
        ouder = [r for r in releases if re.fullmatch(r"v\d+\.\d+\.\d+", r) and nummer(r) < nummer(versie)]
        if ouder:
            vorige = max(ouder, key=nummer)
            koppen = [re.match(r"## ((\d+\.\d+\.0)\b.*)", regel) for regel in regels[begin + 1:]]
            ook = [m[1].strip() for m in koppen if m and nummer(vorige) < nummer(m[2]) < nummer(versie)]
            if ook:
                tekst += f"\n\n## Ook nieuw sinds {vorige[1:]}\n" + "\n".join(f"- {titel}" for titel in ook)
    return regels[begin][3:].strip(), tekst


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("versie")
    parser.add_argument("--uitvoermap", type=Path, required=True)
    parser.add_argument("--releases", nargs="*", default=[], help="de tags die al een release hebben")
    args = parser.parse_args(argv)

    changelog = Path(__file__).resolve().parents[1] / "CHANGELOG.md"
    titel, tekst = release_notities(changelog.read_text(encoding="utf-8"), args.versie, args.releases)
    args.uitvoermap.mkdir(parents=True, exist_ok=True)
    (args.uitvoermap / "titel.txt").write_text(titel + "\n", encoding="utf-8")
    (args.uitvoermap / "notities.md").write_text(tekst + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
