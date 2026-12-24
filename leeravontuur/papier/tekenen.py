"""De tekeningen op papier, als SVG in zwart-wit (werk/afdrukken.md, fase 2). Alleen de modellen uit kern/modellen.py; 1 eenheid = 1 mm."""

import math
from html import escape

from ..kern.bladfiguren import Lijnfiguur, Stippen, Turven, Venn
from ..kern.getal import fmt
from ..kern.modellen import (Breukbalk, Breukbalken, Diagram, Figuur, Getallenlijn, Grondplan, Hoek, Honderdveld, Kaart, Meetschaal, Rasterveld,
                              Snijbalken, Wijzerklok)

GRIJS = "#b4b4b4"
KLOK = 50
LIJN, RAND = 165, 11          # een getallenlijn over de hele breedte; de rand is plaats voor een half label
BALK = 72                     # past in een halve kolom
MUUR = 125
VAK, SMAL_VAK = 8, 6          # een vakje om te kleuren; met 12 kolommen past een rooster nog in een halve kolom
VELD = 5
CM = 10                       # een vakje van 1 cm² is echt 1 cm²
PLEK = 6.4                    # een vakje op een kaart of in een assenstelsel


def svg(model, schaal=1.0):
    """De tekening van dit model."""
    breed, hoog, delen = TEKENAAR[type(model)](model)
    return (f'<svg class="tek" viewBox="0 0 {breed:g} {hoog:g}" style="width:{breed * schaal:g}mm" role="img" '
            f'font-family="DejaVu Sans,Verdana,Arial,sans-serif">{"".join(delen)}</svg>')


def breedte(model):
    """Zo breed (mm) wordt de tekening."""
    return TEKENAAR[type(model)](model)[0]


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

def _kruis(x, y, half, dik=0.6):
    """Een kruis met (x, y) als midden."""
    return [_streep(x - half, y - half, x + half, y + half, dik), _streep(x - half, y + half, x + half, y - half, dik)]


def _raster(m):
    """Vaste vakjes zijn grijs, die van het antwoord hebben een kruis: zo blijven ze op een kopie uit elkaar."""
    vak = SMAL_VAK if 9 < m.kolommen <= 12 else VAK
    breed, hoog, uit = m.kolommen * vak, m.rijen * vak, []
    for r in range(m.rijen):
        for k in range(m.kolommen):
            x, y = 1 + k * vak, 1 + r * vak
            uit.append(_vak(x, y, vak, vak, GRIJS if (r, k) in m.vast else "#fff", 0.2))
            if (r, k) in m.gekleurd:
                uit += _kruis(x + vak / 2, y + vak / 2, vak / 2 - 1.5)
    streepjes = ' stroke-dasharray="2.5 1.5"'
    if m.as_kolom is not None:
        uit.append(_streep(1 + m.as_kolom * vak, 0, 1 + m.as_kolom * vak, hoog + 2, 0.8, streepjes))
    if m.as_rij is not None:
        uit.append(_streep(0, 1 + m.as_rij * vak, breed + 2, 1 + m.as_rij * vak, 0.8, streepjes))
    uit += [_tekst(1 + (k + 0.5) * vak, hoog + 6, t) for k, t in enumerate(m.onder) if t]
    return breed + 2, hoog + (8 if m.onder else 2), uit


def _veld(m):
    """10 × 10, met een dikkere lijn na 5: dan tel je sneller."""
    zijde = 10 * VELD
    uit = [_vak(0.5 + k * VELD, 0.5 + r * VELD, VELD, VELD, GRIJS if r * 10 + k in m.gekleurd else "#fff", 0.2) for r in range(10) for k in range(10)]
    uit += [_vak(0.5, 0.5, zijde, zijde, dik=0.5), _streep(0.5 + zijde / 2, 0.5, 0.5 + zijde / 2, 0.5 + zijde, 0.5),
            _streep(0.5, 0.5 + zijde / 2, 0.5 + zijde, 0.5 + zijde / 2, 0.5)]
    return zijde + 1, zijde + 1, uit


def _figuur(m):
    uit = [_vak(0.5 + k * CM, 0.5 + r * CM, CM, CM, GRIJS if (r, k) in m.vakjes else "#fff", 0.2) for r in range(m.rijen) for k in range(m.kolommen)]
    for r, k in m.halve:                                        # linksonder gekleurd
        x, y = 0.5 + k * CM, 0.5 + r * CM
        uit.append(f'<path d="M{x} {y}v{CM}h{CM}z" fill="{GRIJS}" stroke="#000" stroke-width=".2"/>')
    return m.kolommen * CM + 1, m.rijen * CM + 1, uit


# ---- een kaart en een assenstelsel ------------------------------------------------------------------------------------

def _punt(x, y, teken):
    if teken == "✘":
        return _kruis(x, y, 2, 0.8)
    if teken == "✦":
        ster = "L".join(f"{x + s * math.sin(math.radians(45 * i)):.2f} {y - s * math.cos(math.radians(45 * i)):.2f}" for i, s in enumerate((2.6, 0.9) * 4))
        return [f'<path d="M{ster}z"/>']
    return [f'<circle cx="{x:.2f}" cy="{y:.2f}" r="2.4" fill="#fff" stroke="#000" stroke-width=".3"/>', _tekst(x, y + 1.3, teken, 3.6)]


def _kaart(m):
    """Een schatkaart: de schat ligt in een vakje. Een assenstelsel: een punt ligt op een kruising."""
    xs, ys = m.xs(), m.ys()
    n, h, links = len(xs) - bool(m.assen), len(ys) - bool(m.assen), 1 if m.assen else 7
    breed, hoog, half = n * PLEK, h * PLEK, 0 if m.assen else PLEK / 2

    def plaats(x, y):
        return links + 2 + half + xs.index(x) * PLEK, 3 + hoog - half - ys.index(y) * PLEK
    x0, y0 = links + 2, 3
    uit = [_streep(x0 + i * PLEK, y0, x0 + i * PLEK, y0 + hoog, 0.2) for i in range(n + 1)]
    uit += [_streep(x0, y0 + i * PLEK, x0 + breed, y0 + i * PLEK, 0.2) for i in range(h + 1)]
    if m.assen:
        uit += _assen(m, plaats)
    else:
        uit += [_tekst(plaats(x, 1)[0], y0 + hoog + 5, m.naam(x, 1)[0]) for x in xs]
        uit += [_tekst(x0 - 1.5, plaats(1, y)[1] + 1.5, y, anker="end") for y in ys]
    for (x, y), punt in m.punten.items():
        uit += _punt(*plaats(x, y), punt[0] if isinstance(punt, tuple) else punt)
    return x0 + breed + (5 if m.assen else 1), y0 + hoog + (2 if m.assen else 7), uit


def _assen(m, plaats):
    """De x-as en de y-as, met een pijl, hun naam en de getallen erlangs (met een witte rand, want er loopt een lijn achter)."""
    n = m.assen
    (x1, y), (x2, _), (x, y1), (_, y2) = plaats(-n, 0), plaats(n, 0), plaats(0, -n), plaats(0, n)
    uit = [_streep(x1, y, x2 + 2, y, 0.5), _streep(x, y1, x, y2 - 1, 0.5), f'<path d="M{x2 + 1.5} {y - 1}l2 1l-2 1z"/>', f'<path d="M{x - 1} {y2 - 0.8}l1 -2l1 2z"/>',
           _tekst(x2 + 3, y - 2, "x", 3.6), _tekst(x + 2.5, y2 - 0.2, "y", 3.6)]
    rand = '<g stroke="#fff" stroke-width="1" paint-order="stroke">'
    getallen = [_tekst(plaats(i, 0)[0], y + 3.9, m.naam(i, 0)[1:].split(",")[0], 3) for i in m.xs() if i]
    getallen += [_tekst(x - 1, plaats(0, i)[1] + 1, m.naam(i, 0)[1:].split(",")[0], 3, "end") for i in m.ys() if i]
    return [*uit, rand, *getallen, _tekst(x - 1, y + 3.9, 0, 3, "end"), "</g>"]


# ---- hoeken en figuren -------------------------------------------------------------------------------------------------

def _hoek(m):
    """Het ene been naar rechts, het andere tegen de klok in, met een boogje. Het vak is even groot voor elke hoek: dat verraadt niets."""
    been, x, y = 30, 32, 32
    a = math.radians(m.graden)
    uit = [_streep(x, y, x + been, y, 0.6), _streep(x, y, x + been * math.cos(a), y - been * math.sin(a), 0.6),
           f'<circle cx="{x}" cy="{y}" r=".9"/>']
    if m.graden:
        uit.append(f'<path d="M{x + 6} {y}A6 6 0 0 0 {x + 6 * math.cos(a):.2f} {y - 6 * math.sin(a):.2f}" stroke="#000" stroke-width=".25" fill="none"/>')
    return 2 * x, y + 2, uit


def _lijnfiguur(m):
    xs, ys = zip(*(p for lijn in m.lijnen for p in lijn))
    rond = ' stroke-linecap="round"'
    return max(xs) + 2, max(ys) + 2, [_streep(x1 + 1, y1 + 1, x2 + 1, y2 + 1, 0.6, rond) for (x1, y1), (x2, y2) in m.lijnen]


def _grondplan(m):
    """In elk vakje het aantal blokjes; een leeg vakje blijft leeg."""
    vak, uit = 11, []
    for r, rij in enumerate(m.getallen):
        for k, g in enumerate(rij):
            uit.append(_vak(0.5 + k * vak, 0.5 + r * vak, vak, vak))
            if g:
                uit.append(_tekst(0.5 + (k + 0.5) * vak, 0.5 + (r + 0.5) * vak + 1.7, g, 4.6))
    return len(m.getallen[0]) * vak + 1, len(m.getallen) * vak + 1, uit


# ---- data ---------------------------------------------------------------------------------------------------------------

def _diagram(m):
    """Een streepje per stap, een getal en een stippellijn bij elk label_elke-de streepje."""
    links, boven, rij, kolom = 13, 8 if m.titel else 3, 6, 12
    n = m.top() // m.stap
    onder, breed = boven + n * rij, kolom * len(m.labels)

    def hoogte(waarde):
        return onder - waarde / m.stap * rij
    uit = [_tekst(links, 4, m.titel, 3.8, "start")] if m.titel else []
    for i in range(n + 1):
        y, getal = onder - i * rij, i % m.label_elke == 0
        uit.append(_streep(links - (1.8 if getal else 1), y, links, y))
        if getal:
            uit.append(_tekst(links - 2.6, y + 1.3, i * m.stap, 3.6, "end"))
            uit.append(_streep(links, y, links + breed, y, 0.15, ' stroke-dasharray="1 1"'))
    punten = [(links + (i + 0.5) * kolom, hoogte(w)) for i, w in enumerate(m.waarden)]
    if m.soort == "staaf":
        uit += [_vak(x - 3.5, y, 7, onder - y, GRIJS) for x, y in punten]
    else:
        uit += [_streep(*p, *q, 0.4) for p, q in zip(punten, punten[1:])] + [f'<circle cx="{x}" cy="{y}" r="1.2"/>' for x, y in punten]
    uit += [_streep(links, boven - 2, links, onder, 0.5), _streep(links, onder, links + breed, onder, 0.5)]
    uit += [_tekst(x, onder + 5, lab, 3.8 if max(map(len, m.labels)) < 5 else 3) for (x, _), lab in zip(punten, m.labels)]
    return links + breed + 1, onder + 7, uit


def _venn(m):
    ring = '<ellipse cx="{}" cy="16" rx="21" ry="15" fill="none" stroke="#000" stroke-width=".5"/>'
    return 73, 43, [ring.format(23), ring.format(46), _tekst(11, 17.5, "A", 5), _tekst(58, 17.5, "B", 5), _tekst(1, 36, f"A = {m.a}", anker="start"),
                    _tekst(1, 42, f"B = {m.b}", anker="start")]


def _turven(m):
    """Groepjes van 5: 4 streepjes en een schuine erdoor."""
    uit = []
    for r, (naam, aantal) in enumerate(m.rijen):
        y = 1 + r * 9
        uit.append(_tekst(0.5, y + 5, naam, anker="start"))
        for i in range(aantal):
            x = 20 + i // 5 * 11
            uit.append(_streep(x - 1.2, y + 5.5, x + 7.2, y + 1.5, 0.4) if i % 5 == 4 else _streep(x + i % 5 * 2, y, x + i % 5 * 2, y + 7, 0.4))
    return 65, len(m.rijen) * 9, uit


def _stippen(m):
    return 134, 38, [f'<circle cx="{2.5 + 3 * k}" cy="{3 + 6.4 * r:.1f}" r="1"/>' for r, k in m.plaatsen]


# ---- een schaal om af te lezen --------------------------------------------------------------------------------------------

def _meetschaal(m):
    """Rechtop. De thermometer en de maatbeker zijn gevuld tot de waarde; bij de weegschaal wijst een pijl ze aan."""
    streepjes, x, top, hoog = m.streepjes(), 17, 7, 52
    stap, breed = hoog / (len(streepjes) - 1), {"thermometer": 5, "maatbeker": 20}.get(m.toestel, 8)
    onder = top + hoog
    y = onder - float((m.waarde - m.van) / m.stap) * stap
    uit = [_tekst(x - 3.5, 3.6, m.eenheid, 3.6, "end")]
    if m.toestel == "weegschaal":
        uit += [_vak(x, top - 2, breed, hoog + 4), f'<path d="M{x + breed + 1} {y:.2f}l5 -2v4z"/>']
    else:
        uit += [_vak(x, y, breed, onder + 3 - y, GRIJS, 0.15), f'<path d="M{x} {top - 2}V{onder + 3}h{breed}V{top - 2}" fill="none" stroke="#000" stroke-width=".5"/>']
    if m.toestel == "thermometer":
        uit += [f'<circle cx="{x + breed / 2}" cy="{onder + 6}" r="4.5" fill="{GRIJS}" stroke="#000" stroke-width=".5"/>']
    for i, w in enumerate(streepjes):
        label = m.heeft_label(w)
        uit.append(_streep(x - (2.5 if label else 1.5), onder - i * stap, x, onder - i * stap, 0.4 if label else 0.25))
        if label:
            uit.append(_tekst(x - 3.5, onder - i * stap + 1.3, fmt(w), 3.6, "end"))
    return x + breed + 8, onder + (11 if m.toestel == "thermometer" else 4), uit


TEKENAAR = {Wijzerklok: _klok, Getallenlijn: _lijn, Breukbalk: _balk, Breukbalken: _balken, Snijbalken: _snijbalken, Rasterveld: _raster, Honderdveld: _veld,
            Figuur: _figuur, Kaart: _kaart, Hoek: _hoek, Lijnfiguur: _lijnfiguur, Grondplan: _grondplan, Diagram: _diagram, Venn: _venn, Turven: _turven,
            Stippen: _stippen, Meetschaal: _meetschaal}
