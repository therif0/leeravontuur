"""De tekeningen op papier, als SVG in zwart-wit (werk/afdrukken.md, fase 2). Alleen de modellen uit kern/modellen.py; 1 eenheid = 1 mm."""

import math
from html import escape

from ..kern.getal import fmt
from ..kern.modellen import Breukbalk, Breukbalken, Getallenlijn, Rasterveld, Snijbalken, Wijzerklok

GRIJS = "#b4b4b4"
KLOK = 50
LIJN, RAND = 165, 11          # een getallenlijn over de hele breedte; de rand is plaats voor een half label
BALK = 72                     # past in een halve kolom
MUUR = 125
VAK = 8


def svg(model, schaal=1.0):
    """De tekening van dit model."""
    breed, hoog, delen = TEKENAAR[type(model)](model)
    return (f'<svg class="tek" viewBox="0 0 {breed:g} {hoog:g}" style="width:{breed * schaal:g}mm" role="img" '
            f'font-family="DejaVu Sans,Verdana,Arial,sans-serif">{"".join(delen)}</svg>')


def _streep(x1, y1, x2, y2, dik=0.3, extra=""):
    return f'<path d="M{x1:.2f} {y1:.2f}L{x2:.2f} {y2:.2f}" stroke="#000" stroke-width="{dik}" fill="none"{extra}/>'


def _tekst(x, y, tekst, maat=4.0, anker="middle"):
    return f'<text x="{x:.2f}" y="{y:.2f}" font-size="{maat}" text-anchor="{anker}">{escape(str(tekst))}</text>'


def _vak(x, y, breed, hoog, vul="none", dik=0.3):
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{breed:.2f}" height="{hoog:.2f}" fill="{vul}" stroke="#000" stroke-width="{dik}"/>'


# ---- de klok ---------------------------------------------------------------------------------------------------

def _klok(k):
    c, r = KLOK / 2, KLOK / 2 - 1

    def punt(straal, hoek):
        a = math.radians(hoek)
        return c + straal * math.sin(a), c - straal * math.cos(a)
    uit = [f'<circle cx="{c}" cy="{c}" r="{r}" fill="#fff" stroke="#000" stroke-width=".6"/>']
    for m in range(60):
        groot = m % 5 == 0
        uit.append(_streep(*punt(r * (0.88 if groot else 0.93), m * 6), *punt(r * 0.98, m * 6), 0.5 if groot else 0.25))
    for uur in range(1, 13):
        x, y = punt(r * 0.75, uur * 30)
        uit.append(_tekst(x, y + 1.6, uur, 4.6))
    if k.wijzers:
        for hoek, lengte, dik in zip(k.hoeken(), (0.48, 0.84), (1.7, 0.8)):       # de uurwijzer is korter en dikker
            uit.append(_streep(*punt(-r * 0.08, hoek), *punt(r * lengte, hoek), dik, ' stroke-linecap="round"'))
    uit.append(f'<circle cx="{c}" cy="{c}" r="1" />')
    return KLOK, KLOK, uit


# ---- de getallenlijn ----------------------------------------------------------------------------------------------

def _lijn(lijn):
    streepjes, y = lijn.streepjes(), 9
    n = len(streepjes) - 1
    stap = (LIJN - 2 * RAND) / n
    uit = [_streep(RAND - 4, y, LIJN - 3, y, 0.4), f'<path d="M{LIJN - 3} {y - 1.2}l3 1.2l-3 1.2z"/>']
    vorig = -99.0
    for i, w in enumerate(streepjes):
        x, label = RAND + i * stap, i % lijn.label_elke == 0 or i == n
        half = 2.8 if label else 2 if n <= 40 or i % 10 == 0 else 1.5 if i % 5 == 0 else 1
        uit.append(_streep(x, y - half, x, y + half, 0.45 if label else 0.25))
        breed = len(fmt(w)) * 2.6 / 2 + 0.8
        if label and x - breed > vorig:
            uit.append(_tekst(x, y + 7.5, fmt(w)))
            vorig = x + breed
    if lijn.pijl is not None:
        x = RAND + float((lijn.pijl - lijn.van) / lijn.stap) * stap
        uit.append(f'<path d="M{x:.2f} {y - 3.2}l-2 -4.6h4z"/>')
    return LIJN, 18, uit


# ---- breukbalken --------------------------------------------------------------------------------------------------

def _een_balk(balk, x, y, breed, hoog):
    stuk = breed / balk.noemer
    uit = [_vak(x + i * stuk, y, stuk, hoog, GRIJS if i in balk.gearceerd else "#fff") for i in range(balk.noemer)]
    return uit + ([_tekst(x + breed + 2.5, y + hoog / 2 + 1.5, balk.label, anker="start")] if balk.label else [])


def _balk(balk):
    return BALK + 1, 13, _een_balk(balk, 0.5, 0.5, BALK, 12)


def _balken(m):
    """Onder elkaar en even breed; een muur zonder witte rij ertussen."""
    hoog, stap = 8, 8 if m.dicht else 11
    uit = [d for i, b in enumerate(m.balken) for d in _een_balk(b, 0.5, 0.5 + i * stap, MUUR, hoog)]
    return MUUR + 26, (len(m.balken) - 1) * stap + hoog + 1, uit


def _snijbalken(m):
    """Met links + of − tussen twee balken; hoog genoeg om in te snijden."""
    x, stap = 8 if m.op else 0.5, 16
    uit = [d for i, b in enumerate(m.balken) for d in _een_balk(b, x, 0.5 + i * stap, MUUR, 12)]
    if m.op:
        uit.append(_tekst(3, stap + 8.5, m.op, 6))
    return MUUR + x + 0.5, (len(m.balken) - 1) * stap + 13, uit


# ---- een rooster ---------------------------------------------------------------------------------------------------

def _raster(m):
    """Vaste vakjes zijn grijs, die van het antwoord hebben een kruis: zo blijven ze op een kopie uit elkaar."""
    breed, hoog, uit = m.kolommen * VAK, m.rijen * VAK, []
    for r in range(m.rijen):
        for k in range(m.kolommen):
            x, y = 1 + k * VAK, 1 + r * VAK
            uit.append(_vak(x, y, VAK, VAK, GRIJS if (r, k) in m.vast else "#fff", 0.2))
            if (r, k) in m.gekleurd:
                uit += [_streep(x + 1.5, y + 1.5, x + VAK - 1.5, y + VAK - 1.5, 0.6), _streep(x + 1.5, y + VAK - 1.5, x + VAK - 1.5, y + 1.5, 0.6)]
    streepjes = ' stroke-dasharray="2.5 1.5"'
    if m.as_kolom is not None:
        uit.append(_streep(1 + m.as_kolom * VAK, 0, 1 + m.as_kolom * VAK, hoog + 2, 0.8, streepjes))
    if m.as_rij is not None:
        uit.append(_streep(0, 1 + m.as_rij * VAK, breed + 2, 1 + m.as_rij * VAK, 0.8, streepjes))
    uit += [_tekst(1 + (k + 0.5) * VAK, hoog + 6, t) for k, t in enumerate(m.onder) if t]
    return breed + 2, hoog + (8 if m.onder else 2), uit


TEKENAAR = {Wijzerklok: _klok, Getallenlijn: _lijn, Breukbalk: _balk, Breukbalken: _balken, Snijbalken: _snijbalken, Rasterveld: _raster}
