"""Waar het programma zijn gegevens bewaart, per besturingssysteem."""

import os
import sys
from pathlib import Path

from .. import NAAM, OUDE_NAAM


def data_map():
    """De map voor instellingen en (later) de databank. LEERAVONTUUR_DATA gaat voor (handig voor tests).
    Hier blijft de oude naam altijd staan: anders lijkt al het werk van een kind weg."""
    eigen = os.environ.get("LEERAVONTUUR_DATA")
    if eigen:
        return Path(eigen)
    if sys.platform == "win32":
        basis = os.environ.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
        return Path(basis) / "Leeravontuur"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "Leeravontuur"
    basis = os.environ.get("XDG_DATA_HOME") or str(Path.home() / ".local" / "share")
    return Path(basis) / "leeravontuur"


def _windows_documenten():
    """De echte map Documenten op Windows, ook als OneDrive of een school ze verplaatst heeft. None als Windows het niet zegt."""
    if sys.platform != "win32":
        return None
    import ctypes
    pad = ctypes.create_unicode_buffer(260)
    fout = ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, pad)       # 5 = CSIDL_PERSONAL: Documenten
    return Path(pad.value) if not fout and pad.value else None


def _documenten():
    """De map Documenten van de gebruiker, of zijn thuismap. Op Linux volgen we ~/.config/user-dirs.dirs, zodat een Nederlandstalig
    systeem 'Documenten' krijgt."""
    thuis = Path.home()
    kandidaten = [k for k in (_windows_documenten(),) if k]
    if sys.platform.startswith("linux"):
        try:
            for regel in (thuis / ".config" / "user-dirs.dirs").read_text(encoding="utf-8").splitlines():
                if regel.startswith("XDG_DOCUMENTS_DIR="):
                    waarde = regel.split("=", 1)[1].strip().strip('"').replace("$HOME", str(thuis))
                    kandidaten.append(Path(waarde))
        except OSError:
            pass
    kandidaten += [thuis / "Documents", thuis / "Documenten"]
    return next((k for k in kandidaten if k.is_dir()), thuis)


def documenten_map():
    """Waar elk nieuw bestand voor ouder/leraar komt: Documenten › Zevenmijl. LEERAVONTUUR_DOCUMENTEN gaat voor (handig voor tests)."""
    eigen = os.environ.get("LEERAVONTUUR_DOCUMENTEN")
    return Path(eigen) if eigen else _documenten() / NAAM


def documenten_mappen():
    """Waar we een bestand van ouder/leraar zoeken: eerst de map van nu, dan waar oudere versies bewaarden, als die map er nog is: met de
    oude naam van het programma, of naast de Documenten van OneDrive (tot 1.72). In een oude map verandert het programma nooit iets."""
    nu = documenten_map()
    if os.environ.get("LEERAVONTUUR_DOCUMENTEN"):
        return [nu]
    mappen = dict.fromkeys(d / naam for d in (_documenten(), Path.home() / "Documents", Path.home() / "Documenten") for naam in (NAAM, OUDE_NAAM))
    return [nu] + [m for m in mappen if m != nu and m.is_dir()]


def van_tekst(tekst):
    """Een pad dat iemand typte of in het venster sleepte: met aanhalingstekens of ~ erbij."""
    return Path(tekst.strip("\"' ")).expanduser().absolute()


def vindplaatsen():
    """Waar iemand een bestand zou zetten of downloaden: Documenten (en de mappen van het programma), Downloads en het bureaublad."""
    eigen, thuis = documenten_map(), Path.home()
    if os.environ.get("LEERAVONTUUR_DOCUMENTEN"):
        return [eigen]
    kandidaten = [*documenten_mappen(), eigen.parent, *(thuis / m for m in ("Downloads", "Desktop", "Bureaublad", "OneDrive/Desktop", "OneDrive/Bureaublad"))]
    return [m for m in kandidaten if m.is_dir()]
