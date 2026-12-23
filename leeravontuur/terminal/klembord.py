"""Het klembord van de computer: tekst erop zetten en eraf lezen, met wat het systeem zelf heeft. Lukt het niet, dan zegt het scherm
hoe het anders kan: nooit een fout."""

import os
import shutil
import subprocess
import sys

SECONDEN = 5


def _opdrachten():
    """[(kopiëren, plakken)] die op dit systeem kunnen bestaan."""
    if sys.platform == "win32":
        return [(["clip"], ["powershell", "-NoProfile", "-Command", "Get-Clipboard -Raw"])]
    wayland = [(["wl-copy"], ["wl-paste", "--no-newline"])] if os.environ.get("WAYLAND_DISPLAY") else []
    return [*wayland, (["xclip", "-selection", "clipboard"], ["xclip", "-selection", "clipboard", "-o"]),
            (["xsel", "--clipboard", "--input"], ["xsel", "--clipboard", "--output"])]


def kopieer(tekst):
    """Zet tekst (ASCII) op het klembord. True als het lukte."""
    for opdracht, _ in _opdrachten():
        if shutil.which(opdracht[0]):
            try:
                # geen uitvoer opvangen: xclip blijft op de achtergrond draaien en zou ze open houden
                subprocess.run(opdracht, input=tekst.encode("ascii"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               timeout=SECONDEN, check=True)
                return True
            except (OSError, subprocess.SubprocessError):
                continue
    return False


def lees():
    """De tekst op het klembord, of ""."""
    for _, opdracht in _opdrachten():
        if shutil.which(opdracht[0]):
            try:
                uit = subprocess.run(opdracht, stdin=subprocess.DEVNULL, capture_output=True, timeout=SECONDEN, check=True).stdout
                return uit.decode("utf-8", "replace")
            except (OSError, subprocess.SubprocessError):
                continue
    return ""
