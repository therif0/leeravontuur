"""Het titelscherm van Zevenmijl (getekend met Claude Design): een landschap met de laars en 7 mijlstenen.

beeld(b, h, ...) maakt het hele beeld zonder curses: rijen van vakjes (teken, voor, achter, vet). voor en achter zijn '#rrggbb'
(kleuren uit het 256-palet) of, zonder kleurenbeeld, een rol van het thema. teken() zet het op een Scherm.

De lucht volgt de klok: ochtend, dag, avond, nacht. Elk moment heeft 7 van iets (ganzen, schapen, ramen, sterren). Dat
staat nergens uitgelegd: wie telt, vindt het zelf.
"""

import math

from .. import NAAM
from ..kern.laars import BRUIN, GEEL, HOOG, LAARS, LAARS_EEN

CREME, WIT = "#ffffd7", "#ffffff"

# Elke letter 7 rijen hoog (j steekt er 2 onder uit). Eén teken = één vakje van het scherm, dus het kan ook met gewone tekens.
LETTERS = {
    "Z": "####### .....## ....##. ...##.. ..##... .##.... #######",
    "e": "...... ...... .####. ##..## ###### ##.... .#####",
    "v": "...... ...... ##..## ##..## ##..## .####. ..##..",
    "n": "...... ...... #####. ##..## ##..## ##..## ##..##",
    "m": "........ ........ #######. ##.##.## ##.##.## ##.##.## ##.##.##",
    "i": "## .. ## ## ## ## ##",
    "j": "..## .... ..## ..## ..## ..## ..## ..## ###.",
    "l": "## ## ## ## ## ## ##",
}

# lucht (het grote vlak achter de tekst, dan 3 banden naar de horizon), verre heuvels, heuvels, gras, pad
KLEUREN = {
    "ochtend": (("#5f5f87", "#af8787", "#d7af87", "#ffd7af"), "#875f5f", "#5f5f00", "#303030", "#87875f"),
    "dag": (("#005f87", "#0087af", "#5fafd7", "#87d7ff"), "#5f875f", "#5f8700", "#005f00", "#afaf5f"),
    "avond": (("#5f005f", "#87005f", "#d75f00", "#ffaf00"), "#5f0000", "#303030", "#1c1c1c", "#875f00"),
    "nacht": (("#00005f", "#00005f", "#000087", "#0000af"), "#303030", "#1c1c1c", "#121212", "#585858"),
}

VERTREK = 8   # beelden als het kind vertrekt: 0 = het staat er nog, 7 = de laars is uit beeld en alle stenen zijn geel
STENEN = tuple(44 + 11 * i for i in range(7))


def moment(uur):
    """Het moment van de dag voor een uur (0-23)."""
    return "nacht" if uur < 6 or uur >= 21 else "ochtend" if uur < 9 else "dag" if uur < 17 else "avond"


class Beeld:
    def __init__(self, b, h):
        self.b, self.h = b, h
        self.px = [[None] * b for _ in range(2 * h)]
        self.cel = {}

    def punt(self, x, y, k):
        if 0 <= x < self.b and 0 <= y < 2 * self.h:
            self.px[y][x] = k

    def tekst(self, y, x, t, voor, vet=False, achter=None):
        for i, c in enumerate(t):
            if 0 <= y < self.h and 0 <= x + i < self.b:
                self.cel[y, x + i] = (c, voor, achter, vet)

    def rijen(self):
        uit = []
        for y in range(self.h):
            rij = []
            for x in range(self.b):
                boven, onder = self.px[2 * y][x], self.px[2 * y + 1][x]
                if (y, x) in self.cel:
                    c, v, a, vet = self.cel[y, x]
                    rij.append((c, v, a or boven, vet))
                elif boven == onder:
                    rij.append((" ", None, boven, False))
                else:
                    rij.append(("▀", boven, onder, False))
            uit.append(rij)
        return uit


def _landschap(d, m, ox, grond, onder):
    lucht, ver, heuvel, gras, pad = KLEUREN[m]
    g = 2 * grond
    band = (g - onder) / 3.4   # onder = tot waar de tekst staat: daar blijft de lucht één kleur
    grenzen = (0, onder, onder + round(band), onder + round(2 * band), g)
    for y in range(g):
        k = next(lucht[i] for i in range(4) if y < grenzen[i + 1])
        for x in range(d.b):
            d.px[y][x] = k

    def schijf(cx, cy, r, k):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + 1:
                    d.punt(x, y, k)
    if m == "ochtend":
        schijf(ox + 96, g - 11, 6, "#ffffaf")
    if m == "avond":
        schijf(ox + 62, g - 10, 6, "#ffd75f")
    if m == "dag":
        schijf(ox + 113, 6, 4, "#ffff87")
        for wx, wy, lang in ((6, 6, 16), (24, 12 if g > 50 else 10, 12)):
            for i in range(lang):
                d.punt(ox + wx + i, wy + 2, "#d7ffff")
                if 2 <= i < lang - 2:
                    d.punt(ox + wx + i, wy + 1, "#d7ffff")
                if 4 <= i < lang - 5:
                    d.punt(ox + wx + i, wy, "#d7ffff")
    if m == "nacht":
        schijf(ox + 113, 6, 4, "#ffffaf")
        schijf(ox + 111, 5, 4, lucht[0])
        for sx, sy in ((2, 12), (12, 20), (27, 25), (40, 3), (41, 23), (54, 1), (72, 2), (89, 1), (101, 3), (117, 17), (112, 26)):
            d.punt(ox + sx, sy, "#5f5faf")

    def verre(x):
        return g - 10 - round(2.5 * math.sin((x - ox) / 13) + 1.5 * math.sin((x - ox) / 5.5 + 1))

    def nabij(x):
        return g - 5 - round(1.8 * math.sin((x - ox) / 17 + 2) + math.sin((x - ox) / 7))
    if m == "avond":   # een dorp: 7 ramen met licht
        huis = "#1c1c1c"
        for hx, breed, hoog, ramen in ((76, 5, 5, (2,)), (82, 8, 4, (1, 5)), (91, 5, 7, (2,)), (97, 9, 4, (1, 4, 7))):
            voet = min(verre(ox + hx + i) for i in range(breed))
            for i in range(breed):
                for y in range(voet - hoog - min(i, breed - 1 - i), verre(ox + hx + i)):
                    d.punt(ox + hx + i, y, huis)
            for r in ramen:
                for i in (0, 1):
                    d.punt(ox + hx + r, voet - hoog + 1 + i, "#ffff5f")
    for x in range(d.b):
        for y in range(verre(x), g):
            d.px[y][x] = ver
        for y in range(nabij(x), g):
            d.px[y][x] = heuvel
    if m == "ochtend":   # 7 ganzen in een V
        hoog = g >= 56     # in een laag venster vliegen ze dichter bij elkaar en verder naar rechts, anders zit er een achter de laars
        for plek, gy in ((0, 9), (1, 6), (1, 12), (2, 3), (2, 15), (3, 0), (3, 18)):
            gx = 34 - 6 * plek if hoog else 39 - 5 * plek
            for dx, dy in ((0, 0), (1, 1), (2, 1), (3, 0)):
                d.punt(ox + gx + dx, 2 + gy * (3 if hoog else 2) // 3 + dy, "#1c1c1c")
    if m == "dag":   # 7 schapen op de verre heuvel
        for sx in (47, 53, 62, 71, 78, 90, 99):
            sy = verre(ox + sx + 1)
            for dx, dy, k in ((0, -1, WIT), (1, -1, WIT), (2, -1, WIT), (0, -2, WIT), (1, -2, WIT), (2, -2, WIT), (3, -2, "#1c1c1c")):
                d.punt(ox + sx + dx, sy + dy, k)
    if m == "nacht":   # de Steelpan: 7 sterren
        for sx, sy in ((4, 3), (13, 1), (19, 4), (25, 7), (27, 13), (37, 12), (37, 5)):
            d.punt(ox + sx, sy, WIT)
    for y in range(g, 2 * d.h):
        for x in range(d.b):
            d.px[y][x] = pad if g <= y < g + 2 else gras


def _laars(d, x, onder, kleur):
    """De laars 2 keer zo groot (30 x 32 pixels), met de zool op pixelrij onder - 1."""
    for r, rij in enumerate(LAARS if kleur else LAARS_EEN):
        for c, t in enumerate(rij):
            if t == ".":
                continue
            for i in (0, 1):
                if kleur:
                    for j in (0, 1):
                        d.punt(x + 2 * c + i, onder - 2 * HOOG + 2 * r + j, GEEL if t == "#" else BRUIN)
                else:
                    d.tekst(onder // 2 - HOOG + r, x + 2 * c + i, "█", "accent")


def _laarsvlak(x, onder):
    """De vakjes van het scherm waar de laars staat."""
    return {(onder // 2 - HOOG + r, x + 2 * c + i) for r, rij in enumerate(LAARS) for c, t in enumerate(rij) if t != "." for i in (0, 1)}


def beeld(b=120, h=39, m="dag", teksten=("", "", ""), klein="", vraag="", demo="", stenen=7, stap=0, kleur=True):
    """Het beeld van b breed en h hoog (zonder de voetbalk). stenen = hoeveel stenen er al staan (0-7), stap = 0 tot VERTREK - 1."""
    d, ox, grond = Beeld(b, h), max(0, (b - 120) // 2), h - (8 if h >= 36 else 6)
    x0 = ox + 44
    ruim = h >= 36
    wy = (grond - 19) // 2 if ruim else 1
    ry = [wy + i for i in ((10, 11, 13, 14) if ruim else (9, 10, 11, 12))]   # motto, ondertitel, vakken, demo
    if kleur:
        _landschap(d, m, ox, grond, 2 * ry[3] + 2)
    else:
        d.tekst(grond, 0, "─" * b, "")
    deel = stap / (VERTREK - 1)
    lx, hoog = ox + 6 + round(114 * deel), round((22 if ruim else 14) * 4 * deel * (1 - deel)) // 2 * 2
    # de mijlstenen; waar de laars voorbij is, worden ze geel
    for i in range(stenen):
        x, aan = ox + STENEN[i], stap and lx + 26 >= ox + STENEN[i]
        if kleur:
            k = GEEL if aan else "#c6c6c6"
            for y in range(6):
                for j in range(5):
                    if not (y == 0 and j in (0, 4)):
                        d.punt(x + j, 2 * grond - 6 + y, k)
            d.tekst(grond - 2, x + 2, str(i + 1), "#000000", True)
        else:
            d.tekst(grond - 2, x, "┌───┐", "accent" if aan else "")
            d.tekst(grond - 1, x, f"│ {i + 1} │", "accent" if aan else "")
    x = x0
    for t in NAAM:
        rijen = LETTERS[t].split()
        for r, rij in enumerate(rijen):
            for c, p in enumerate(rij):
                if p == "#":
                    d.tekst(wy + r, x + c, "█", CREME if kleur else "bold")
        x += len(rijen[0]) + 2
    if not stap:
        w, zacht = (WIT, "#d0d0d0") if kleur else ("", "dim")
        d.tekst(ry[0], x0, teksten[0], CREME if kleur else "accent", True)
        d.tekst(ry[1], x0, teksten[1], w)
        d.tekst(ry[2], x0, teksten[2], w if kleur else "info")
        d.tekst(ry[3], x0, demo, CREME if kleur else "accent", True)
        d.tekst(grond + 2, x0, vraag, GEEL if kleur else "goed", True)
        d.tekst(h - 2, x0, klein, zacht)
    _laars(d, lx, 2 * grond - hoog, kleur)
    if kleur and stap:   # de laars gaat voor de letters en de stenen langs
        voor = _laarsvlak(lx, 2 * grond - hoog)
        for plek in [p for p in d.cel if p in voor]:
            del d.cel[plek]
    return d.rijen()


def stukken(rij):
    """Een rij in stukken [(x, tekst, voor, achter, vet)]: zo is er één keer tekenen per stuk met dezelfde kleuren."""
    uit = []
    for x, (c, *k) in enumerate(rij):
        if uit and uit[-1][2] == k:
            uit[-1][1] += c
        else:
            uit.append([x, c, k])
    return [(x, t, *k) for x, t, k in uit]


def teken(scherm, rijen, kleur=True):
    """Zet het beeld op het scherm (rij 0 = bovenaan, over de titelbalk)."""
    import curses

    from . import thema
    for y, rij in enumerate(rijen):
        for x, t, voor, achter, vet in stukken(rij):
            if kleur:
                attr = thema.pixel(voor or achter, achter) | (curses.A_BOLD if vet else 0)
                scherm.put(y, x, t, attr)
            elif t.strip():
                scherm.put(y, x, t, voor or "")
