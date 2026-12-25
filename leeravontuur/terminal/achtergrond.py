"""Welke achtergrond heeft deze terminal? Is ze al donker, dan tekent het programma er geen eigen over (thema.py).

We vragen het vóór curses begint: OSC 11 (de achtergrondkleur), en meteen erna DA1 (wie ben je?). Op DA1 antwoordt elke
terminal, dus zodra dat er is, weten we dat er op OSC 11 niets meer komt. Zegt de terminal niets (Windows, een oude
terminal), dan is het antwoord None: dan tekent het programma zijn eigen achtergrond, dat is altijd leesbaar.
"""

import os
import re
import sys
import time

WACHT = 0.5                      # zo lang mag een terminal (bv. via ssh) over het antwoord doen
_VRAAG = b"\x1b]11;?\x1b\\\x1b[c"
_KLAAR = re.compile(rb"\x1b\[\?[\d;]*c")
_KLEUR = re.compile(rb"\]11;rgba?:([0-9a-fA-F]{1,4})/([0-9a-fA-F]{1,4})/([0-9a-fA-F]{1,4})")
DONKER = 0.013                   # zo licht (WCAG, 0 tot 1) mag een donkere achtergrond hoogstens zijn: #1e1e1e


def lees(antwoord):
    """De kleur (r, g, b), elk 0 tot 1, uit het antwoord van de terminal, of None."""
    m = _KLEUR.search(antwoord)
    return tuple(int(deel, 16) / (16 ** len(deel) - 1) for deel in m.groups()) if m else None


def licht(kleur):
    """Hoe licht een kleur is volgens WCAG: 0 = zwart, 1 = wit."""
    k = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in kleur]
    return 0.2126 * k[0] + 0.7152 * k[1] + 0.0722 * k[2]


def is_donker(kleur):
    """Zijn al onze kleuren te lezen op deze achtergrond? Onbekend (None) = nee."""
    return kleur is not None and licht(kleur) <= DONKER


def vraag():
    """De achtergrondkleur van de terminal (r, g, b), of None als we het niet weten."""
    if sys.platform == "win32" or os.environ.get("TERM", "dumb") in ("dumb", "linux"):
        return None
    try:
        import select
        import termios
        import tty
        fd = sys.stdin.fileno()
        if not (os.isatty(fd) and sys.stdout.isatty()):
            return None
        oud = termios.tcgetattr(fd)
    except (ImportError, OSError, ValueError, AttributeError, termios.error):
        return None
    antwoord = b""
    try:
        tty.setcbreak(fd)
        os.write(sys.stdout.fileno(), _VRAAG)
        tot = time.monotonic() + WACHT
        while not _KLAAR.search(antwoord) and (rest := tot - time.monotonic()) > 0:
            if select.select([fd], [], [], rest)[0]:
                stuk = os.read(fd, 256)
                if not stuk:
                    break
                antwoord += stuk
    except (OSError, termios.error):
        return None
    finally:
        try:
            termios.tcsetattr(fd, termios.TCSAFLUSH, oud)   # en gooi weg wat te laat komt: het is geen toets
        except (OSError, termios.error):
            pass
    return lees(antwoord)
