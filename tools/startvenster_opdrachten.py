"""Kijkt na of Zevenmijl elke opdracht van het startvenster begrijpt (startvenster/proef.ps1): het bestand uit `Zevenmijl.exe --proef`."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from leeravontuur.__main__ import lees_argumenten  # noqa: E402

PROGRAMMA = "zevenmijl-terminal.exe"


def lees(regels):
    """[(instelling, keuze, het bestand, de opdracht)]"""
    return [regel.rstrip("\n").split("\t") for regel in regels if regel.count("\t") == 3]


def argumenten(opdracht):
    """Wat Zevenmijl zelf krijgt: alles achter het programma."""
    return opdracht.partition(PROGRAMMA)[2].lstrip('"').split()


def main(argv):
    opdrachten = [rij for rij in lees(Path(argv[0]).read_text(encoding="utf-8-sig").splitlines()) if PROGRAMMA in rij[3]]
    if len(opdrachten) < 20:
        raise SystemExit(f"Er staan maar {len(opdrachten)} opdrachten in {argv[0]}.")
    for _, _, _, opdracht in opdrachten:
        lees_argumenten(argumenten(opdracht))     # stopt met een fout bij een onbekend argument
    print(f"{len(opdrachten)} opdrachten nagekeken.")


if __name__ == "__main__":
    main(sys.argv[1:])
