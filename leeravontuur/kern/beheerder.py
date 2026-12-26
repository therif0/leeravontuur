"""Het wachtwoord van ouder/leraar wissen als beheerder van de computer (werk/startvenster.md). Het startvenster roept dit op, en toont die
keuze alleen als de ouder het op Windows met "Als administrator uitvoeren" opende, of op Linux met sudo.

Hier kijkt het programma het zelf nog eens na: wie geen beheerder is, kan niets wissen, ook niet met het argument erbij. Een
gewoon programma op een beheerdersaccount telt niet mee: Windows moet er echt toestemming voor gevraagd hebben."""

import os
import sys
from pathlib import Path

from .. import NAAM
from . import herstel, slot
from .opslag import BESTAND, Opslag
from .paden import data_map

GEWIST, MISLUKT, GEEN_WACHTWOORD, STAAT_OPEN, GEEN_BEHEERDER = 0, 1, 3, 4, 5     # ook de code waarmee het programma stopt
TEKST = {
    GEWIST: f"Het wachtwoord is gewist. Al het werk van je kind is er nog. Start {NAAM} nu gewoon en open Ouder/leraar: je kiest "
            "meteen een nieuw wachtwoord.",
    MISLUKT: f"Dat lukt niet: de gegevens van {NAAM} zijn niet te lezen. Er is niets veranderd.",
    GEEN_WACHTWOORD: f"Er is nog geen wachtwoord. Start {NAAM} gewoon en open Ouder/leraar: daar kies je er een.",
    STAAT_OPEN: f"{NAAM} staat nog open. Sluit het eerst, en probeer dan opnieuw. Er is niets veranderd.",
    GEEN_BEHEERDER: "Dit kan alleen als beheerder van de computer. Er is niets veranderd.",
}
_GEVRAAGD = 2    # TokenElevationTypeFull: Windows vroeg toestemming


def is_beheerder():
    """Kreeg dit programma de rechten van een beheerder: op Windows na de vraag om toestemming, op Linux met sudo?"""
    if sys.platform != "win32":
        return os.geteuid() == 0 and _echte_root()
    import ctypes
    from ctypes import wintypes
    kernel, adv = ctypes.WinDLL("kernel32"), ctypes.WinDLL("advapi32")
    kernel.GetCurrentProcess.restype = wintypes.HANDLE
    adv.OpenProcessToken.argtypes = (wintypes.HANDLE, wintypes.DWORD, ctypes.POINTER(wintypes.HANDLE))
    adv.GetTokenInformation.argtypes = (wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD))
    kernel.CloseHandle.argtypes = (wintypes.HANDLE,)
    greep, soort, lengte = wintypes.HANDLE(), wintypes.DWORD(), wintypes.DWORD()
    if not adv.OpenProcessToken(kernel.GetCurrentProcess(), 8, ctypes.byref(greep)):      # 8 = TOKEN_QUERY
        return False
    try:
        return bool(adv.GetTokenInformation(greep, 18, ctypes.byref(soort), 4, ctypes.byref(lengte))) and soort.value == _GEVRAAGD   # 18 = het soort rechten
    finally:
        kernel.CloseHandle(greep)


def _echte_root():
    """Is nummer 0 ook buiten dit programma de beheerder?"""
    try:
        binnen, buiten, _ = Path("/proc/self/uid_map").read_text(encoding="utf-8").split()[:3]
    except (OSError, ValueError):      # een ander systeem dan Linux
        return True
    return binnen == buiten == "0"


def _word_eigenaar(bestand):
    """Linux: ga verder als de gebruiker van wie dit bestand met de gegevens is. Zo blijft elk bestand van het kind, en doet de beheerder nooit meer dan het kind zelf kan
    (ook niet als er in die map een verwijzing naar iets anders staat)."""
    if sys.platform == "win32" or os.geteuid() != 0:
        return
    van = bestand.lstat()      # het bestand zelf, niet waar een verwijzing naartoe gaat
    if van.st_uid:
        os.setgroups([])
        os.setgid(van.st_gid)
        os.setuid(van.st_uid)


def wis_wachtwoord():
    """Wist het wachtwoord van ouder/leraar, en niets anders. Geeft de code (zie TEKST)."""
    if not is_beheerder():
        return GEEN_BEHEERDER
    try:
        _word_eigenaar(data_map() / BESTAND)
    except OSError:
        return MISLUKT
    if not (data_map() / BESTAND).is_file():
        return MISLUKT
    if slot.bezet():
        return STAAT_OPEN
    opslag = Opslag.open()
    try:
        if not opslag.leest or not opslag.bewaart:
            return MISLUKT
        if not opslag.ouder_wachtwoord():
            return GEEN_WACHTWOORD
        herstel.wis(opslag)
        return MISLUKT if opslag.ouder_wachtwoord() else GEWIST
    finally:
        opslag.sluit()
