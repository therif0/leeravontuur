"""Tests voor CI: zoals `python -m unittest discover -s tests`, maar fouten verschijnen ook als annotaties.

Zo zijn fouten te lezen via de GitHub-API, ook zonder toegang tot de volledige logbestanden.
De aapjestest krijgt in elke run nieuwe zaadjes, uit het nummer van de run (opnieuw draaien = dezelfde). Bovenaan staat hoe je ze
naspeelt.
Met namen erbij (`python tests/ci.py test_handleiding`) draaien alleen die modules.
"""

import os
import sys
import unittest
from pathlib import Path

MAP = Path(__file__).resolve().parent
sys.path.insert(0, str(MAP.parent))


def annotatie(titel, tekst):
    tekst = tekst.replace("%", "%25").replace("\r", "").replace("\n", "%0A")
    print(f"::error title={titel}::{tekst}")


def nieuwe_aap():
    """Elke run van de CI een andere aap: anders zoekt hij altijd op dezelfde plekken."""
    if os.environ.get("GITHUB_RUN_NUMBER"):
        os.environ.setdefault("LEERAVONTUUR_AAP_BEGIN", str(int(os.environ["GITHUB_RUN_NUMBER"]) * 1000))
    return f"LEERAVONTUUR_AAP_BEGIN={os.environ.get('LEERAVONTUUR_AAP_BEGIN', '0')}"


def main():
    aap = nieuwe_aap()  # vóór het laden: de tests lezen de zaadjes bij hun import
    print(f"De aapjestest naspelen: {aap}")
    namen = sys.argv[1:]
    lader = unittest.defaultTestLoader
    suite = (lader.loadTestsFromNames([f"tests.{n}" for n in namen]) if namen
             else lader.discover(str(MAP), top_level_dir=str(MAP.parent)))
    res = unittest.TextTestRunner(verbosity=2).run(suite)
    if os.environ.get("GITHUB_ACTIONS"):
        for test, uitleg in res.errors + res.failures:
            annotatie(str(test)[:200], f"{aap}\n{uitleg[-3000:]}")
    if not res.testsRun:
        annotatie("Geen tests", "Er draaide geen enkele test.")
    return 0 if res.wasSuccessful() and res.testsRun else 1


if __name__ == "__main__":
    sys.exit(main())
