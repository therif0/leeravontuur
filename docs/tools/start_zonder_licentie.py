"""Start het programma zoals leeravontuur.py, met de licenties uit: alleen voor de afbeeldingen van de handleiding.

Een echte sleutel kan hier niet gemaakt worden: daarvoor is de geheime sleutel nodig."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from leeravontuur.__main__ import main  # noqa: E402
from leeravontuur.kern import licentie  # noqa: E402

if __name__ == "__main__":
    licentie.ACTIEF = False
    sys.exit(main())
