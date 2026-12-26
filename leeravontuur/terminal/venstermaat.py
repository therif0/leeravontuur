"""Het venster zelf de goede maat laten nemen, vóór curses start (werk/afgewerkt/venstergrootte.md).

De terminal krijgt de gewone vraag "word zo groot" (CSI 8 ; rijen ; kolommen t). Niet elke terminal luistert: dan
verandert er niets en legt het scherm Venster uit wat te doen (kern/schermmaat.py). Er komt nooit een fout van."""

import os
import sys
import time

from ..kern import schermmaat

WACHT = 0.5    # hoogstens zo lang wachten tot het venster groter is (seconden)
STAP = 0.05


def maat(uit):
    """De maat van de terminal nu: (breedte, hoogte), of None als het geen terminal is."""
    try:
        return tuple(os.get_terminal_size(uit.fileno())) if uit.isatty() else None
    except (OSError, ValueError, AttributeError):
        return None


def codes_aan():
    """Windows: het gewone consolevenster begrijpt de code pas als dat aangezet is. Geeft False als het niet lukt."""
    if sys.platform != "win32":
        return True
    import ctypes
    kernel = ctypes.windll.kernel32
    kernel.GetStdHandle.restype = ctypes.c_void_p
    greep, modus = ctypes.c_void_p(kernel.GetStdHandle(-11)), ctypes.c_uint32()
    if not kernel.GetConsoleMode(greep, ctypes.byref(modus)):
        return False
    return bool(kernel.SetConsoleMode(greep, modus.value | 4))   # 4 = ENABLE_VIRTUAL_TERMINAL_PROCESSING


def vraag(uit=None, meet=maat, wacht=time.sleep, doel=None):
    """Is het venster te klein: vraag de kleinste goede maat (nooit kleiner dan nu). doel = (breedte, hoogte) uit het
    startvenster: precies zo groot, als het scherm het toelaat. Geeft True als het nu past."""
    uit = uit or sys.stdout
    nu = meet(uit)
    if nu is None:
        return False
    gevraagd = schermmaat.te_vragen(*nu) if doel in (None, nu) else doel
    if gevraagd is None:
        return True
    try:
        if not codes_aan():
            return False
        b, h = gevraagd
        uit.write(f"\x1b[8;{h};{b}t")
        uit.flush()
    except (OSError, ValueError, AttributeError):
        return False
    for _ in range(round(WACHT / STAP)):
        wacht(STAP)
        nu = meet(uit)
        if nu and schermmaat.is_genoeg(*nu):
            return True
    return False
