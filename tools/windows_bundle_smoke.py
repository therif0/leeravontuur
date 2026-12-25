"""Controleer dat de gebouwde Windows-executable het juiste icoon heeft, geen uitleg uit de code meedraagt en ook het klokproces kan starten."""

import json
import subprocess
import sys
from pathlib import Path


ICOON = Path(__file__).resolve().parent.parent / "leeravontuur" / "inhoud" / "icoon" / "zevenmijl.ico"


def heeft_icoon(executable):
    """PyInstaller zet de beelden van het .ico letterlijk in de .exe. Het grootste beeld (een png) staat achteraan."""
    ico = ICOON.read_bytes()
    return ico[ico.index(b"\x89PNG"):] in executable.read_bytes()


def met_uitleg(executable):
    """De eigen modules waar nog een docstring in zit. Commentaar bewaart Python nooit, docstrings wel (tenzij --optimize 2)."""
    from PyInstaller.archive.readers import CArchiveReader
    archief = CArchiveReader(str(executable))
    pyz = archief.open_embedded_archive(next(naam for naam in archief.toc if naam.startswith("PYZ")))
    namen = [naam for naam in pyz.toc if naam.startswith("leeravontuur.")]
    if not namen:
        raise RuntimeError("De code van het programma zit niet in de executable.")
    return [naam for naam in namen if "__doc__" in pyz.extract(naam).co_names]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        raise SystemExit("Gebruik: windows_bundle_smoke.py PAD_NAAR_ZEVENMIJL.EXE")

    executable = Path(argv[0])
    if not executable.is_file():
        raise FileNotFoundError(f"Executable niet gevonden: {executable}")
    if not heeft_icoon(executable):
        raise RuntimeError("Het icoon van de laars zit niet in de executable.")

    if uitleg := met_uitleg(executable):
        raise RuntimeError(f"Er zit nog uitleg uit de code in de executable: {uitleg[:5]}")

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
