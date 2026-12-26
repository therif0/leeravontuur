#!/usr/bin/env python3
"""Zevenmijl starten: python3 leeravontuur.py   (hulp: python3 leeravontuur.py --help)

Jij en de leerstof, zonder afleiding. Elke oefening een stap verder in je leeravontuur.
Een leerprogramma van Solve It Now.
"""

import sys

if sys.version_info < (3, 10):
    from leeravontuur import NAAM  # enkel namen: dat bestand leest ook een oude Python

    print(f"{NAAM} heeft Python 3.10 of nieuwer nodig.")
    print(f"Je hebt nu Python {sys.version.split()[0]}. Installeer een nieuwere versie via https://www.python.org")
    sys.exit(1)

if getattr(sys, "frozen", False) and sys.argv[1:] == ["--_klokvenster"]:
    from leeravontuur.venster.klokvenster import main

    sys.exit(main())

try:
    import curses  # noqa: F401
except ImportError:
    print("Er ontbreekt nog één onderdeel om het scherm te tekenen (curses).")
    if sys.platform == "win32":
        print("Doe eerst (één keer):   py -m pip install -r requirements.txt")
    else:
        print("Installeer (één keer) het pakket python3-curses met het programma voor software van je computer.")
    sys.exit(1)

from leeravontuur.__main__ import main  # noqa: E402

sys.exit(main())
