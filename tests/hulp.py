"""Hulpjes voor de schermtests, op één plaats (E3, 0.43.3): een tekst zoeken in een beeld zoals je hem leest, de plek
van een tekst, het beeld van een vraag. Geen tests: unittest neemt dit bestand niet mee (het begint niet met test_)."""

import contextlib
from unittest import mock

from leeravontuur.kern import licentie

# de tests oefenen zonder sleutel: niemand kan er hier een maken met de echte geheime sleutel. test_licentie*.py zetten de licenties weer aan
licentie.ACTIEF = False

RAND = "│╭╮╰╯"


def leestekst(beeld):
    """De tekst van een beeld zoals je hem leest: per vak (de stukken tussen de randen, rij na rij aan elkaar) en ook
    het hele beeld, telkens met de witruimte samengevoegd. Zo vindt een test een zin ook als een vak hem over twee
    rijen breekt of de sommen ruimer zet ("47  +  99  =")."""
    kolommen = {}
    for regel in beeld.splitlines():
        stukken = [regel]
        for teken in RAND:
            stukken = [d for st in stukken for d in st.split(teken)]
        for i, stuk in enumerate(stukken):
            kolommen.setdefault(i, []).append(stuk.strip("─┤├ "))
    return [" ".join(" ".join(k).split()) for k in kolommen.values()] + [" ".join(beeld.split())]


def staat_in(beeld, tekst):
    """tekst staat letterlijk in het beeld, of zoals je hem leest (leestekst)."""
    if tekst in beeld:
        return True
    zoek = " ".join(tekst.split())
    return any(zoek in t for t in leestekst(beeld))


def plek(scherm, tekst):
    """(rij, kolom) van tekst in het laatste beeld waarin hij staat (ook als het scherm daarna nog veranderde)."""
    for beeld in reversed(scherm.beelden):
        for y, regel in enumerate(beeld.splitlines()):
            if tekst in regel:
                return y, regel.index(tekst)
    raise AssertionError(f"{tekst!r} niet op het scherm")


def vraagbeeld(scherm, tekst="┤ Vraag 1 van 10 ├"):
    """Het eerste beeld waarin tekst staat (standaard: de eerste vraag van een reeks)."""
    return next(b for b in scherm.beelden if tekst in b)


def laatste(scherm, tekst):
    """Het laatste beeld waarin tekst staat."""
    return next(b for b in reversed(scherm.beelden) if tekst in b)


@contextlib.contextmanager
def altijd(onderwerp, maak):
    """Elke vraag van dit onderwerp (of zijn klasse) komt van maak(p, rng, data=None). Is dat telkens dezelfde, dan zoekt het programma anders bij elke
    vraag 400 keer naar een andere: hier neemt het meteen de eerste."""
    soort = onderwerp if isinstance(onderwerp, type) else type(onderwerp)
    with mock.patch.object(soort, "maak_met", side_effect=maak) as m, mock.patch.object(soort, "pogingen", 1):
        yield m


def klik_in_volgorde(items, juist):
    """De klikken die de stukken in deze volgorde in de rij zetten (terminal/keuzes.py, OrdenInvoer)."""
    items, klik = list(items), []
    for doel, stuk in enumerate(juist):
        van = items.index(stuk, doel)
        klik.append(("klik_op", ("item", van)))
        items.insert(doel, items.pop(van))
    return klik


def toets_in_volgorde(items, juist, verder):
    """Hetzelfde met de toetsen: na elk stuk staat de cursor op het eerste losse stuk. verder = pijl omlaag (een kolom) of rechts."""
    return [t for doel, (_, (_, van)) in enumerate(klik_in_volgorde(items, juist)) for t in [*[verder] * (van - doel), " "]]
