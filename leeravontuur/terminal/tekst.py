"""Tekst afbreken voor een vak: één plaats, zodat elk scherm een melding, hint of uitleg op dezelfde manier breekt."""

import textwrap


def regels(tekst, breed, inspring=""):
    """De tekst gebroken op breed (minstens één regel, ook als de tekst leeg is)."""
    return textwrap.wrap(tekst, breed, subsequent_indent=inspring) or [""]


def hint_regels(tekst, breed):
    """Een hint met " · " ertussen: een nieuwe regel tussen de stukken, niet midden in een stuk."""
    uit = [""]
    for stuk in tekst.split(" · "):
        if uit[-1] and len(uit[-1]) + 3 + len(stuk) > breed:
            uit.append("")
        uit[-1] += (" · " if uit[-1] else "") + stuk
    return [r for u in uit for r in regels(u, breed)]


def uitleg_regels(uitleg, breed):
    """De regels van het vak "Wat ging er mis?", gebroken op breed: (tekst, rol); een regel zonder rol springt in."""
    uit = []
    for regel in uitleg:
        tekst, ro = regel if isinstance(regel, tuple) else (regel, "accent")
        uit += [(stuk, ro) for stuk in regels(tekst, breed, "  " if ro == "" else "")]
    return uit
