"""Een scherm van het programma als tekening (SVG): alleen tekst en rechthoeken, klein, en elke browser opent het.

Voor de schermafdruk bij een melding (papier/meldingpakje.py) en de beelden van de handleiding (docs/tools/schermafdrukken.py).
Een raster is een lijst van rijen, een rij een lijst van cellen: (teken, tekstkleur, achtergrond, vet, dim, onderlijnd); een kleur
is "#rrggbb", of None voor die van het programma.
"""

import html

BASIS = ["#000000", "#cd3131", "#0dbc79", "#e5e510", "#2472c8", "#bc3fbc", "#11a8cd", "#e5e5e5",
         "#666666", "#f14c4c", "#23d18b", "#f5f543", "#3b8eea", "#d670d6", "#29b8db", "#ffffff"]
VOOR, ACHTER = "#d0d0d0", "#121212"  # tekst en achtergrond van het programma (terminal/thema.py)
CW, CH, LETTER = 9, 18, 15           # breedte en hoogte van een teken, lettergrootte
RAND = 8
LEEG = (" ", None, None, False, False, False)
BLOKKEN = {"█": (0, 1), "▀": (0, 0.5), "▄": (0.5, 1)}  # teken: (van, tot) als deel van de hoogte
VET, DIM, ONDERLIJND, OMGEKEERD = 1, 2, 4, 8           # de vlaggen van een bewaard beeld (kern/feedback.py, "beeld")


def kleur256(n):
    """De kleur van een nummer uit het 256-palet."""
    if n < 16:
        return BASIS[n]
    if n < 232:
        n -= 16
        r, g, b = n // 36, (n // 6) % 6, n % 6
        f = lambda v: 0 if v == 0 else 55 + v * 40  # noqa: E731
        return f"#{f(r):02x}{f(g):02x}{f(b):02x}"
    v = 8 + (n - 232) * 10
    return f"#{v:02x}{v:02x}{v:02x}"


def raster_van(beeld):
    """Het raster van een bewaard beeld: per rij de stukken [tekst, tekstkleur, achtergrond, vlaggen] met een kleur als nummer
    (-1 = van het programma). Alle rijen even breed."""
    kleur = lambda n: None if n < 0 else kleur256(n)  # noqa: E731
    raster = []
    for rij in beeld:
        cellen = []
        for tekst, voor, achter, vlag in rij:
            fg, bg = kleur(voor), kleur(achter)
            if vlag & OMGEKEERD:
                fg, bg = bg or ACHTER, fg or VOOR
            cellen += [(t, fg, bg, bool(vlag & VET), bool(vlag & DIM), bool(vlag & ONDERLIJND)) for t in tekst]
        raster.append(cellen)
    breed = max(map(len, raster), default=0)
    return [r + [LEEG] * (breed - len(r)) for r in raster]


def naar_svg(raster, titel=""):
    """Het raster als SVG-tekst."""
    w, h = len(raster[0]) * CW + 2 * RAND, len(raster) * CH + 2 * RAND
    uit = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
           f'role="img" aria-label="{html.escape(titel)}">',
           f'<rect width="{w}" height="{h}" rx="6" fill="{ACHTER}"/>',
           f'<g font-family="DejaVu Sans Mono, Menlo, Consolas, monospace" font-size="{LETTER}">']
    for y, rij in enumerate(raster):
        top = RAND + y * CH
        x = 0
        while x < len(rij):  # achtergronden, samengevoegd per stuk met dezelfde kleur
            bg = rij[x][2]
            eind = x
            while eind < len(rij) and rij[eind][2] == bg:
                eind += 1
            if bg and bg != ACHTER:
                uit.append(f'<rect x="{RAND + x * CW}" y="{top}" width="{(eind - x) * CW}" height="{CH}" fill="{bg}"/>')
            x = eind
        for x, (ch, fg, *_rest) in enumerate(rij):  # blokjes (de pixel-avatar) als rechthoeken
            if ch in BLOKKEN:
                van, tot = BLOKKEN[ch]
                uit.append(f'<rect x="{RAND + x * CW}" y="{top + van * CH:g}" width="{CW}" '
                           f'height="{(tot - van) * CH:g}" fill="{fg or VOOR}"/>')
        x = 0
        while x < len(rij):  # tekst, per stuk met dezelfde stijl
            stijl = rij[x][1:2] + rij[x][3:]
            eind = x
            while eind < len(rij) and rij[eind][1:2] + rij[eind][3:] == stijl and rij[eind][0] not in BLOKKEN:
                eind += 1
            if eind == x:
                x += 1
                continue
            stuk = "".join(c[0] for c in rij[x:eind])
            if stuk.strip():
                fg, vet, dim, ul = stijl
                attr = f' fill="{fg or VOOR}"'
                attr += ' font-weight="bold"' if vet else ""
                attr += ' opacity="0.6"' if dim else ""
                attr += ' text-decoration="underline"' if ul else ""
                uit.append(f'<text x="{RAND + x * CW}" y="{top + CH - 5}" textLength="{(eind - x) * CW}" '
                           f'lengthAdjust="spacingAndGlyphs" xml:space="preserve"{attr}>{html.escape(stuk)}</text>')
            x = eind
    uit.append("</g></svg>")
    return "\n".join(uit) + "\n"
