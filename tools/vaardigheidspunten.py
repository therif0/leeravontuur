#!/usr/bin/env python3
"""Testrapport van de vaardigheidspunten: alleen voor de ontwikkelaar (werk/vaardigheidspunten.md, fase 1).

    python3 tools/vaardigheidspunten.py                    de gegevens van dit programma (of van LEERAVONTUUR_DATA)
    python3 tools/vaardigheidspunten.py pad/leeravontuur.db
    python3 tools/vaardigheidspunten.py --kind Mila

Leest een kopie: aan de echte gegevens verandert niets. Zit bewust niet in het programma zelf: de punten zijn nog een
proef, en zo ziet niemand ze zonder het wachtwoord van ouder/leraar.
"""

import argparse
import sqlite3
import sys
import tempfile
from contextlib import closing
from pathlib import Path

WORTEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WORTEL))

from leeravontuur.kern import catalogus, rapporten, vaardigheidspunten as VP  # noqa: E402,F401
from leeravontuur.kern.opslag import BESTAND, Opslag  # noqa: E402
from leeravontuur.kern.paden import data_map  # noqa: E402
from leeravontuur.kern.vaardigheden import VAKKEN  # noqa: E402


def regels(kind, antwoorden):
    """Het rapport van één kind, als regels tekst."""
    alle = VP.standen(antwoorden)
    uit = [f"VAARDIGHEIDSPUNTEN VAN {kind.naam.upper()}  ({sum(s.aantal for s in alle.values())} vragen)",
           "100 punten = 1 leerjaar. 500 = ongeveer 3 op 4 vragen van het 5de meteen juist.", ""]
    for vak, naam in VAKKEN.items():
        rijen = sorted((s for s in alle.values() if s.vaardigheid.split(".")[0] == vak), key=lambda s: s.punten)
        if not rijen:
            continue
        uit.append(f"{naam.upper()}  (de zwakste eerst)")
        for s in [r for r in rijen if r.genoeg]:
            verschil = s.punten - round(s.start)
            uit.append(f"  {s.punten:>4}  {rapporten.naam(s.vaardigheid)[:44]:<44} {s.aantal:>4} vragen   "
                       f"begon op {round(s.start)} ({verschil:+d})")
        weinig = [rapporten.naam(s.vaardigheid) for s in rijen if not s.genoeg]
        if weinig:
            uit.append(f"  nog te weinig vragen (minder dan {VP.GENOEG}): " + ", ".join(weinig))
        uit.append("")
    proef = VP.klopt_het(alle)
    if proef:
        uit.append("KLOPPEN DE PUNTEN?  (tot 10 procentpunten verschil is toeval, bij minder dan 50 vragen ook meer)")
        uit += [f"  verwacht {round(100 * v):>3} %   echt {round(100 * e):>3} %   ({n} vragen)" for _, _, n, v, e in proef]
    return uit


def lees(pad, naam=None):
    """De rapporten van alle kinderen (of van één), uit een kopie van de databank."""
    uit = []
    with tempfile.TemporaryDirectory() as map_:
        kopie = Path(map_) / BESTAND
        with closing(sqlite3.connect(f"{Path(pad).resolve().as_uri()}?mode=ro", uri=True)) as bron, \
                closing(sqlite3.connect(kopie)) as doel:
            bron.backup(doel)
        opslag = Opslag(kopie)
        try:
            for kind in opslag.kinderen():
                if naam is None or kind.naam.lower() == naam.lower():
                    uit += regels(kind, opslag.antwoorden(kind.id)) + [""]
        finally:
            opslag.sluit()
    return uit


def main(argv=None):
    p = argparse.ArgumentParser(description="Testrapport van de vaardigheidspunten (alleen voor de ontwikkelaar).")
    p.add_argument("bestand", nargs="?", help="de databank (standaard: die van het programma)")
    p.add_argument("--kind", help="alleen dit kind")
    args = p.parse_args(argv)
    pad = Path(args.bestand) if args.bestand else data_map() / BESTAND
    if not pad.is_file():
        print(f"Geen gegevens gevonden: {pad}")
        return 1
    print("\n".join(lees(pad, args.kind)) or "Geen kind gevonden.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
