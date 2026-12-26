"""Het wachtwoord van ouder/leraar wissen als beheerder van de computer (werk/startvenster.md). Het startvenster op Windows roept dit
op, en toont die knop alleen als de ouder het met "Als administrator uitvoeren" opende.

Hier kijkt het programma het zelf nog eens na: wie geen beheerder is, kan niets wissen, ook niet met het argument erbij. Een
gewoon programma op een beheerdersaccount telt niet mee: Windows moet er echt toestemming voor gevraagd hebben."""

import sys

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
    """Kreeg dit programma van Windows de rechten van een beheerder, na de vraag om toestemming?"""
    if sys.platform != "win32":
        return False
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


def wis_wachtwoord():
    """Wist het wachtwoord van ouder/leraar, en niets anders. Geeft de code (zie TEKST)."""
    if not is_beheerder():
        return GEEN_BEHEERDER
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
