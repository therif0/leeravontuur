"""Het slot, zodat het programma merkt dat het al openstaat (twee keer open = kans op verloren antwoorden).

Het besturingssysteem houdt het slot vast op het slotbestand zolang het programma draait, en laat het zelf los als het
programma stopt, ook na een crash of een stroompanne. In het bestand staat alleen sinds wanneer, en of er een toets loopt.
"""

import atexit
import os
import sys

from . import klok
from .paden import data_map

BESTAND = "leeravontuur.lock"
TOETS = " T"   # achteraan in het slotbestand: er loopt een toets
_PLAATS = 1_000_000   # Windows laat een vergrendelde byte niet lezen: dus eentje ver voorbij de tekst
_van_ons = {}         # map → het open slotbestand dat dit programma vasthoudt


def _pad(map_):
    return (map_ or data_map()) / BESTAND


def _vergrendel(bestand):
    """Het slot vastnemen. False = een ander programma heeft het."""
    if sys.platform == "win32":
        import msvcrt
        bestand.seek(_PLAATS)
        try:
            msvcrt.locking(bestand.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            return False
        return True
    import fcntl
    try:
        fcntl.flock(bestand, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        return False
    except OSError:   # een schijf die geen sloten kent (sommige netwerkmappen): dan zonder
        pass
    return True


def _schrijf(bestand, tekst):
    bestand.seek(0)
    bestand.truncate()
    bestand.write(tekst.encode("utf-8"))
    bestand.flush()


def neem(map_=None):
    """Neemt het slot (en laat het los bij het afsluiten). False = het programma staat al open. Mag nooit crashen."""
    pad = _pad(map_)
    if pad in _van_ons:
        return True
    try:
        pad.parent.mkdir(parents=True, exist_ok=True)
        bestand = open(pad, "r+b" if pad.exists() else "w+b")
    except OSError:
        return True   # hier kan niets bewaard worden, ook geen slot
    try:
        if not _vergrendel(bestand):
            bestand.close()
            return False
        _schrijf(bestand, f"{os.getpid()} {klok.iso()}")
    except OSError:
        bestand.close()
        return True
    _van_ons[pad] = bestand
    atexit.register(geef_vrij, map_)
    return True


def bezet(map_=None):
    """Tekst over het programma dat al openstaat (bv. 'sinds 14:02'), of None als het vrij is (of van ons)."""
    pad = _pad(map_)
    if pad in _van_ons:
        return None
    try:
        with open(pad, "r+b") as f:
            if _vergrendel(f):   # sluiten laat het weer los
                return None
    except OSError:
        return None
    sinds = _tekst(pad).partition(" ")[2].strip()
    return f"sinds {sinds[11:16]}" if len(sinds) >= 16 else "al een tijdje"


def _tekst(pad):
    try:
        return pad.read_bytes()[:200].decode("utf-8", "replace")
    except OSError:
        return ""


def zet_toets(aan, map_=None):
    """Er loopt een toets: dan mag het programma geen 2de keer open ("toch starten")."""
    pad = _pad(map_)
    if bestand := _van_ons.get(pad):
        tekst = _tekst(pad).removesuffix(TOETS)
        try:
            _schrijf(bestand, tekst + (TOETS if aan else ""))
        except OSError:
            pass


def met_toets(map_=None):
    """Loopt er een toets in het programma dat al openstaat?"""
    return _tekst(_pad(map_)).endswith(TOETS) and bool(bezet(map_))


def geef_vrij(map_=None):
    """Het bestand blijft staan (leeg): wie het zou wissen, kan net het slot van een ander wissen."""
    if bestand := _van_ons.pop(_pad(map_), None):
        try:
            _schrijf(bestand, "")
        except OSError:
            pass
        bestand.close()
