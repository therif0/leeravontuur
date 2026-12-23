"""Vóór het starten de nieuwste versie ophalen. De startbestanden doen dit zelf: leeravontuur-win.bat en leeravontuur-linux.sh.

Alleen in een kopie van git; een zip heeft geen .git, daar gebeurt niets. Het starten gaat altijd door: geen internet, geen git, of
zelf veranderde bestanden = gewoon de versie die er staat. Er gebeurt ook niets als het programma al open is, of bij een toets (elke
computer houdt dan zijn versie). Uitzetten: LEERAVONTUUR_BIJWERKEN=nee."""

import os
import re
import subprocess
import sys
from pathlib import Path

WORTEL = Path(__file__).resolve().parent.parent
WACHT = 15   # zoveel seconden mag het ophalen duren
# nooit een vraag om een wachtwoord: ook niet in een venster van Windows
STIL = {"GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never"}


def _git(map_, *opdracht, wacht=None):
    """Lukte het? Zonder uitvoer op te vangen: anders wacht Windows na de tijd nog op de hulpjes van git."""
    return subprocess.run(["git", *opdracht], cwd=map_, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL, env={**os.environ, **STIL}, timeout=wacht).returncode == 0


def versie(map_):
    try:
        return re.search(r'VERSIE = "([^"]+)"', (map_ / "leeravontuur" / "__init__.py").read_text(encoding="utf-8"))[1]
    except (OSError, TypeError):
        return "?"


def _open():
    sys.path.insert(0, str(WORTEL))
    from leeravontuur.kern import slot
    return slot.bezet()


def werk_bij(map_=WORTEL, argumenten=(), wacht=WACHT):
    """Haalt de nieuwste versie op. Geeft wat er op het scherm komt ("" = niets te melden)."""
    if os.environ.get("LEERAVONTUUR_BIJWERKEN") == "nee" or not (map_ / ".git").exists() or \
            any(a.startswith("--toets") for a in argumenten) or _open():
        return ""
    oud = versie(map_)
    try:
        # in 2 stappen: het ophalen mag afgebroken worden, het vervangen van de bestanden niet
        if not _git(map_, "fetch", "--quiet", wacht=wacht) or not _git(map_, "merge", "--ff-only", "--quiet", "@{upstream}"):
            return f"Bijwerken lukte niet. Je start met versie {oud}."
    except (OSError, subprocess.TimeoutExpired):
        return f"Bijwerken lukte niet. Je start met versie {oud}."
    nieuw = versie(map_)
    return f"Bijgewerkt: van versie {oud} naar {nieuw}." if nieuw != oud else ""


if __name__ == "__main__":
    try:
        melding = werk_bij(argumenten=sys.argv[1:])
        if melding:
            print(melding)
    except Exception as e:   # wat er ook misgaat: het programma start
        print(f"Bijwerken lukte niet ({type(e).__name__}).")
