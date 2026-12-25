"""Tekst afbreken voor een vak: één plaats, zodat elk scherm een melding, hint of uitleg op dezelfde manier breekt."""

import re
import textwrap

from ..kern.taal import spelling as SP
from ..kern.werkwijze import NOG_EENS, met_symbool

# de spatie in 9 971 683 (daar breekt een getal nooit), in € 6 (het bedrag blijft bij het euroteken) en in 50 g
# (een maat blijft bij haar eenheid, 0.50)
_EENHEDEN = "km|hm|dam|m|dm|cm|mm|kg|hg|dag|g|dg|cg|mg|hl|dal|l|dl|cl|ml|°C|ha|u|min|s"
# en na een rekenteken: "× 9" blijft samen (#123); de tijd na een antwoord, "  (4 s)", blijft bij het laatste woord
# en staat nooit alleen op een regel (#191)
_DUIZENDTAL = re.compile(rf"(?<=\d) (?=\d{{3}}(?!\d))|(?<=€) (?=\d)|(?<=\d) (?=(?:{_EENHEDEN})(?![\w]))"
                         r"|(?<=[×:+−-]) (?=\(?\d)| (?= ?\(\d+ s\))")
_VAST = "\u00a0"  # textwrap breekt niet op een harde spatie


def leesbaar(tekst):
    """In de ASCII-modus œ als oe (sœur → soeur, niet sour: #177). Dat gebeurt vóór het afbreken en meten, zodat niets
    verschuift; terminal/tekens.py vervangt daarna 1-op-1 wat er nog overblijft."""
    return tekst.replace("œ", "oe").replace("Œ", "Oe") if SP.ZONDER_TEKENS else tekst


def regels(tekst, breed, inspring=""):
    """De tekst gebroken op breed (minstens één regel, ook als de tekst leeg is); een groot getal blijft heel."""
    vast = _DUIZENDTAL.sub(_VAST, leesbaar(tekst))
    return [r.replace(_VAST, " ") for r in textwrap.wrap(vast, breed, subsequent_indent=inspring)] or [""]


def vraag_regels(tekst, breed):
    """Een vraag die niet op één regel past. Een opdracht met een zin erachter ("Wat betekent:   J'ai un chat noir.")
    breekt eerst na de dubbele punt, zodat de zin aan een nieuwe regel begint."""
    opdracht, dubbelpunt, zin = tekst.partition(":   ")
    return regels(opdracht + ":", breed) + regels(zin, breed) if dubbelpunt and zin.strip() else regels(tekst, breed)


def melding_regels(tekst, breed, hoogstens, rol=""):
    """Een melding in hoogstens zoveel regels. Past ze niet, dan valt eerst " Probeer nog eens." weg (het Maatje zegt
    het ook), zodat de uitleg zelf nooit halverwege stopt (F6: "Probeer nog" bleef staan)."""
    tekst = met_symbool(tekst, rol)
    uit = regels(tekst, breed)
    if len(uit) > hoogstens and tekst.endswith(NOG_EENS):
        uit = regels(tekst[:-len(NOG_EENS)], breed)
    return uit[:hoogstens]


def hint_regels(tekst, breed):
    """Een hint met " · " ertussen: een nieuwe regel tussen de stukken, niet midden in een stuk."""
    uit = [""]
    for stuk in tekst.split(" · "):
        if uit[-1] and len(uit[-1]) + 3 + len(stuk) > breed:
            uit.append("")
        uit[-1] += (" · " if uit[-1] else "") + stuk
    return [r for u in uit for r in regels(u, breed)]


def uitleg_regels(uitleg, breed):
    """De regels van het vak "Wat ging er mis?", gebroken op breed: (tekst, rol). De uitleg zelf is gewone tekst: alleen een
    kop is geel (1.58.2). Een stap (een regel met rol "") springt in."""
    uit = []
    for regel in uitleg:
        tekst, ro = regel if isinstance(regel, tuple) else (regel, "")
        uit += [(stuk, ro) for stuk in regels(tekst, breed, "  " if isinstance(regel, tuple) and ro == "" else "")]
    return uit


def klein(naam):
    """Een naam midden in een zin (naast ▶ Verder): de eerste letter klein, de rest zoals hij is ("waar spreekt men
    Frans?"). Een titel waarvan het tweede woord met een hoofdletter begint (Frère Jacques), blijft zoals hij is."""
    woorden = naam.split()
    if not naam or (len(woorden) > 1 and woorden[1][:1].isupper()):
        return naam
    return naam[0].lower() + naam[1:]
