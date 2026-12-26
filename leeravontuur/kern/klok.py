"""De tijd van het programma. Tests kunnen ze vastzetten met zet()."""

from datetime import datetime

_vast = None


def nu():
    """Nu, in de lokale tijdzone."""
    return _vast if _vast is not None else datetime.now().astimezone()


def zet(tijdstip):
    """Zet de klok vast (voor tests); None maakt ze weer gewoon."""
    global _vast
    _vast = tijdstip


def iso(tijdstip=None):
    return (tijdstip or nu()).isoformat(timespec="seconds")


def niet_later(tekst):
    """Een bewaard tijdstip, maar nooit later dan nu: de klok van de computer liep toen voor. Wat al voorbij is, blijft letterlijk zo."""
    return iso() if datetime.fromisoformat(tekst).astimezone() > nu() else tekst


def datum(d):
    """Een datum (date, datetime of ISO-tekst) zoals iemand ze leest: 22/12/2026."""
    return (datetime.fromisoformat(d) if isinstance(d, str) else d).strftime("%d/%m/%Y")


def van_bestand(pad):
    """Wanneer dit bestand het laatst veranderde."""
    return datetime.fromtimestamp(pad.stat().st_mtime).astimezone()


def dag(tijdstip=None):
    """De lokale datum als 'JJJJ-MM-DD'."""
    return (tijdstip or nu()).date().isoformat()
