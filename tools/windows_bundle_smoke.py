"""Controleer dat de gebouwde Windows-executable ook het klokproces kan starten."""

import json
import subprocess
import sys
from pathlib import Path


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        raise SystemExit("Gebruik: windows_bundle_smoke.py PAD_NAAR_LEERAVONTUUR.EXE")

    executable = Path(argv[0])
    if not executable.is_file():
        raise FileNotFoundError(f"Executable niet gevonden: {executable}")

    proces = subprocess.Popen(
        [str(executable), "--_klokvenster"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    try:
        uitvoer, _ = proces.communicate('{"doe":"stop"}\n', timeout=15)
    except subprocess.TimeoutExpired as e:
        proces.kill()
        proces.communicate()
        raise RuntimeError("Het ingebouwde klokproces antwoordde niet binnen 15 seconden.") from e

    berichten = [json.loads(regel) for regel in uitvoer.splitlines() if regel.strip()]
    if not any("klaar" in bericht or "fout" in bericht for bericht in berichten):
        raise RuntimeError(f"Het klokproces gaf geen startantwoord: {uitvoer!r}")
    if proces.returncode not in (0, 1):
        raise RuntimeError(f"Het klokproces stopte met code {proces.returncode}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
