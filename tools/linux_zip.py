"""Maakt de zip voor Linux: python3 tools/linux_zip.py [map]   ->   <map>/Zevenmijl-<versie>-Linux.zip (de map is standaard dist)

Alleen wat in git zit, van de laatste commit. GitHub maakt ze samen met de zip voor Windows (.github/workflows/windows-bouwen.yml)."""

import subprocess
import sys
from pathlib import Path

WORTEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WORTEL))

from leeravontuur import NAAM, VERSIE  # noqa: E402

INHOUD = ("leeravontuur", "leeravontuur.py", "zevenmijl-linux.sh", "zevenmijl-toetsen-linux.sh", "LEESMIJ.txt", "LICENSE")


def maak(map_):
    pad = Path(map_).resolve() / f"{NAAM}-{VERSIE}-Linux.zip"
    pad.parent.mkdir(parents=True, exist_ok=True)
    # autocrlf uit: ook gemaakt op Windows houden de bestanden hun regeleinden van Linux
    subprocess.run(["git", "-c", "core.autocrlf=false", "archive", "--format=zip", f"--prefix={NAAM}/", f"--output={pad}", "HEAD", *INHOUD],
                   cwd=WORTEL, check=True)
    return pad


if __name__ == "__main__":
    print(maak(sys.argv[1] if len(sys.argv) > 1 else "dist"))
