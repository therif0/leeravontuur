"""De kaart van een gebied uit het dagboek (kern/dagboek.py): als pixels (kleurnummers uit het 256-palet) of in gewone tekens. Zonder curses.

Elke pixel land hoort bij de dichtste plaats. Zo klopt de kaart bij elke volgorde: wat bezocht is, krijgt kleur, de rest blijft donker.
"""

import math
import random
from dataclasses import replace
from functools import lru_cache

BREED, HOOG = 116, 48        # in pixels: 116 x 24 tekens
NACHT, ZEE, GLINS, INKT, STIP, WEG = 233, 17, 18, 187, 101, 222
LAMP_UIT, LAMP_AAN, STRAAL = 236, 228, 227
SPIKKEL = {22: 28, 240: 242, 242: 240, 65: 64, 64: 65, 29: 23, 244: 242, 95: 59}
KOMPAS = ("   i   ", "  iii  ", "   i   ", " z i z ", "iiiiiii", " z i z ", "   i   ", "   i   ")
MAAN = 7, 7, 5
MIDDEN = 8, 5                # het midden van het lijf in het figuurtje (avatar.teken_klein)


def _water(land, x, y):
    """Loopt het land door over de rand van de kaart, dan is daar geen kust."""
    return (x, y) not in land and 0 <= x < BREED and 0 <= y < HOOG


@lru_cache(maxsize=4)
def _land(g):
    """({pixel: [(afstand, nummer van de plaats)], de dichtste eerst}, de pixels aan de kust)."""
    land = {(x, y): sorted((round(math.hypot((p.x - x) * 76 / BREED, (p.y - y) * 52 / HOOG * 1.2), 3), i) for i, p in enumerate(g.plaatsen))
            for y in range(HOOG) for x in range(BREED) if g.land[y][x] == "#"}
    return land, {(x, y) for x, y in land if any(_water(land, x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}


def _stempel(p, x, y, rijen):
    for j, rij in enumerate(rijen):
        for i, kleur in enumerate(rij):
            if kleur is not None and 0 <= x + i < BREED and 0 <= y + j < HOOG:
                p[y + j][x + i] = kleur


def _stippel(p, a, b, om=4):
    """Een stippellijn van a naar b, zonder de uiteinden."""
    n = max(4, int(math.hypot(b[0] - a[0], b[1] - a[1]) // om))
    for t in range(1, n):
        p[round(a[1] + (b[1] - a[1]) * t / n)][round(a[0] + (b[0] - a[0]) * t / n)] = WEG


def _midden_op(p, x, y, rijen):
    _stempel(p, x - len(rijen[0]) // 2, y - len(rijen) // 2, rijen)


def _hemel(p, land, dag):
    """Golfjes, of sterren en de maan."""
    rnd = random.Random(21)
    for _ in range(90):
        x, y = rnd.randrange(1, BREED - 3), rnd.randrange(1, HOOG)
        if any((x + a, y + b) in land for a in (-3, 0, 3) for b in (-2, 0, 2)):
            continue
        if dag:
            for i in range(rnd.choice((2, 3))):
                p[y][x + i] = GLINS
        elif (x - MAAN[0]) ** 2 + (y - MAAN[1]) ** 2 > 81:
            p[y][x] = rnd.choice((153, 245, 240, 240))
    if not dag:
        for y in range(HOOG):
            for x in range(BREED):
                if (x - MAAN[0]) ** 2 + (y - MAAN[1]) ** 2 <= MAAN[2] ** 2:
                    p[y][x] = 144 if (x - 5) ** 2 + (y - 5) ** 2 <= 1 or (x in (9, 10) and y in (9, 10)) else INKT


def pixels(g, bezocht, dag=True, weg=None, figuur=None, waar=None):
    """HOOG rijen van BREED kleurnummers. bezocht = plaatsen, weg = (van, naar), figuur = rijen van kleurnummers, met zijn midden op waar."""
    land, kust = _land(g)
    p = [[ZEE if dag else NACHT] * BREED for _ in range(HOOG)]
    _hemel(p, land, dag)
    er = {i for i, q in enumerate(g.plaatsen) if q in bezocht}
    rnd = random.Random(5)
    for (x, y), buren in land.items():
        spikkel = rnd.random() < .06
        afstand, i = buren[0]
        if i in er:
            grond = g.plaatsen[i].grond
            onbekend = min([a for a, m in buren if m not in er] or [99]) - afstand
            if (x, y) in kust:
                p[y][x] = INKT
            elif onbekend > 2.2 or ((x + y) % 2 == 0 and onbekend > .8):      # de rand naar het onbekende is rafelig
                p[y][x] = SPIKKEL.get(grond, grond) if spikkel else grond
            else:
                p[y][x] = NACHT
        else:
            p[y][x] = STIP if (x, y) in kust and (x + y * 2) % 5 == 0 else NACHT
    if weg:
        _stippel(p, (weg[0].x, weg[0].y), (weg[1].x, weg[1].y))
    for q in g.plaatsen:
        if q not in bezocht:
            continue
        rijen = q.tekening
        if g.lamp and q is g.eerst and not dag:        # in het donker brandt de lamp altijd: anders klopt de oplossing niet
            rijen = [[LAMP_AAN if k == LAMP_UIT else k for k in rij] for rij in rijen]
            for dx in (-10, -9, -7, -6, -5, 4, 5, 6, 8, 9):
                p[q.y - 2][q.x + dx] = STRAAL
        _midden_op(p, q.x, q.y, rijen)
    _stempel(p, 106, 2, [[{"i": INKT, "z": STIP}.get(c) for c in rij] for rij in KOMPAS])
    if figuur and waar:
        _stempel(p, waar[0] - MIDDEN[0], waar[1] - MIDDEN[1], figuur)
    return p


def zee(z, bekend, klaar, weg=None, figuur=None, waar=None):
    """De grote kaart: de gebieden waar het kind al was, en de lijnen vanaf de gebieden die uit zijn. weg, figuur en waar: zoals in `pixels`."""
    p = [list(rij) for rij in z.beeld]
    for g in klaar:
        if g.id in z.lijnen:
            _stippel(p, *z.lijnen[g.id], om=2)
    if weg:
        _stippel(p, (weg[0].x, weg[0].y), (weg[1].x, weg[1].y))
    for k in z.plekken:
        if k.gebied in bekend:
            _midden_op(p, k.x, k.y, k.tekening)
    if figuur and waar:
        _stempel(p, waar[0] - MIDDEN[0], waar[1] - MIDDEN[1], figuur)
    return p


def zee_in_tekens(z, bekend, klaar, waar, weg=None):
    """De grote kaart in gewone tekens: # = een gebied, . = een lijn, @ = jij, ~ = de zee."""
    leeg = replace(z, beeld=((None,) * BREED,) * HOOG)
    land, lijn = zee(leeg, bekend, ()), zee(leeg, (), klaar, weg)

    def teken(x, y):
        if (x, y) == (waar[0], waar[1] // 2):
            return "@"
        for p, t in ((land, "#"), (lijn, ".")):
            if p[2 * y][x] is not None or p[2 * y + 1][x] is not None:
                return t
        return "~" if (x + y * 3) % 7 == 0 else " "
    return ["".join(teken(x, y) for x in range(BREED)) for y in range(HOOG // 2)]


def staat(plaats):
    """Waar het figuurtje staat bij deze plaats."""
    return plaats.x + plaats.figuur[0], plaats.y + plaats.figuur[1]


def naast(plek):
    """Waar het figuurtje staat op de grote kaart: rechts van de tekening van het gebied."""
    return plek.x + len(plek.tekening[0]) // 2 + MIDDEN[0], plek.y


def lamp(g):
    """(rij, kolom, hoogte, breedte) van de lamp op de kaart, in tekens."""
    return (g.eerst.y - 4) // 2, g.eerst.x - 3, 2, 6


def naam_plek(plaats, extra=""):
    """(rij, kolom) van de naam op de kaart, in tekens; ze blijft binnen de kaart."""
    t = len(plaats.naam + extra)
    return plaats.y // 2 + plaats.naam_onder, max(2, min(BREED - 4 - t, plaats.x - t // 2))


def in_tekens(g, breed, hoog, bezocht, hier):
    """De kaart in gewone tekens: # = kust, letters = een bezochte plaats, leeg = nog onbekend, @ = jij, * = bezocht, ? = nog niet."""
    land, _ = _land(g)
    r = [[" "] * breed for _ in range(hoog)]

    def pixel(x, y):
        return int(x * BREED / breed), int(y * HOOG / hoog)
    for y in range(hoog):
        for x in range(breed):
            q = pixel(x, y)
            if q not in land:
                r[y][x] = "~" if (x + y * 3) % 7 == 0 else " "
                continue
            kust = any(_water(land, *pixel(x + i, y + j)) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            plaats = g.plaatsen[land[q][0][1]]
            if plaats in bezocht:
                r[y][x] = "#" if kust else plaats.letter if (x + y) % 2 == 0 else " "
            elif kust:
                r[y][x] = "."
    for p in g.plaatsen:
        x, y = min(breed - 1, round(p.x * breed / BREED)), min(hoog - 1, round(p.y * hoog / HOOG))
        r[y][x] = "@" if p is hier else "*" if p in bezocht else "?"
    return ["".join(rij) for rij in r]
