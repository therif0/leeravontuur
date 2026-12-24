#!/usr/bin/env python3
"""Dagboek: alle schermen als voorbeeld, 120 x 30, zonder extra pakketten.

    python3 dagboek_demo.py            blader door alle schermen (Enter = volgende, v = vorige, q = stop)
    python3 dagboek_demo.py lijst      de namen van de schermen
    python3 dagboek_demo.py kaart-dag-6   één scherm
    python3 dagboek_demo.py loop       het figuurtje stapt naar een nieuwe plaats (3 stille beelden)
    python3 dagboek_demo.py controle   kijkt de afspraken na: teksten, wegen, uitsneden, kleurparen, de tabellen in het .md
    python3 dagboek_demo.py beschrijf  schrijft de tabellen in dagboek-schermen.md opnieuw

Kleuren zijn altijd nummers uit het xterm-256-palet. Een pixel is een half teken: ▀ met een kleur boven en een kleur onder.
Dit is een voorbeeld van het ontwerp, geen module voor in het programma.
"""
import json, math, os, random, re, sys, textwrap, time, unicodedata
from pathlib import Path

MAP = Path(__file__).resolve().parent
DATA = json.loads((MAP / "dagboek_beelden.json").read_text(encoding="utf-8"))
K, R = 120, 30
# ---- kleuren (xterm) ------------------------------------------------------------------------------------------
NACHT, ZEE, GLINS, TEKST, WIT, ZWART = 233, 17, 18, 252, 255, 16
BALK, GEEL, ORANJE, INKT, VAAL, STIP, ROUTE, CHIP = 38, 220, 208, 187, 144, 101, 222, 237
VRAAG = "Wie steekt elke avond de lamp aan?"
KRUIM = "Leeravontuur › Dagboek"
ASCII = {"╭": "+", "╮": "+", "╰": "+", "╯": "+", "│": "|", "─": "-", "┤": "|", "├": "|", "▸": ">", "◂": "<", "›": ">", "·": ".", "…": ".",
         "←": "<", "→": ">", "↑": "^", "↓": "v"}


class Scherm:
    """120 x 30 cellen: (teken, kleur, achtergrond, vet, omgekeerd). modus: kleur, contrast of ascii."""

    def __init__(self, modus="kleur"):
        self.modus, self.bg = modus, NACHT
        self.c = [[(" ", TEKST, NACHT, False, False)] * K for _ in range(R)]
        self.delen = []          # (wat, rij, kolom, hoogte, breedte, kleuren): voor de beschrijving

    @property
    def beelden(self):
        return self.modus == "kleur"

    def put(self, y, x, t, fg=TEKST, bg=None, vet=False, om=False, wat=None):
        for i, ch in enumerate(t):
            assert 0 <= y < R and 0 <= x + i < K, (y, x + i, t)
            self.c[y][x + i] = (ch, fg, self.c[y][x + i][2] if bg is None else bg, vet, om)
        if wat:
            self.delen.append((wat, y, x, 1, len(t), f"{fg}" + (f" op {bg}" if bg is not None else "") + (", vet" if vet else "")))

    def doos(self, y, x, h, b, titel="", wat="kader"):
        self.put(y, x, "╭" + "─" * (b - 2) + "╮", VAAL)
        self.put(y + h - 1, x, "╰" + "─" * (b - 2) + "╯", VAAL)
        for r in range(y + 1, y + h - 1):
            self.put(r, x, "│", VAAL)
            self.put(r, x + b - 1, "│", VAAL)
        if titel:
            self.put(y, x + 2, "┤ ", VAAL)
            self.put(y, x + 4, titel, TEKST, vet=True)
            self.put(y, x + 4 + len(titel), " ├", VAAL)
        self.delen.append((wat + (f" (titel: {titel})" if titel else ""), y, x, h, b, f"{VAAL}"))

    def alinea(self, y, x, b, t, fg=TEKST, vet=False, wat="tekst"):
        regels = [regel for stuk in t.split("\n") for regel in textwrap.wrap(stuk, b) or [""]]
        for i, regel in enumerate(regels):
            self.put(y + i, x, regel, fg, vet=vet)
        self.delen.append((wat, y, x, len(regels), b, f"{fg}" + (", vet" if vet else "")))
        return y + len(regels)

    def beeld(self, y, x, p, wat="beeld"):
        for r in range(0, len(p), 2):
            for k in range(len(p[0])):
                self.c[y + r // 2][x + k] = ("▀", p[r][k], p[r + 1][k], False, False)
        self.delen.append((wat, y, x, len(p) // 2, len(p[0]), "zie de kleurensleutel"))

    def titelbalk(self, t):
        self.put(0, 0, f" {t} ", ZWART, BALK, om=True, wat="titelbalk")

    def balk(self, knoppen):
        self.put(29, 0, " " * K, ZWART, BALK, om=True)
        x = 1
        for toets, doet in knoppen:
            self.put(29, x, f"[{toets}]", BALK, ZWART, True)
            x += len(toets) + 2
            self.put(29, x, f" {doet}  ", ZWART, BALK, om=True)
            x += len(doet) + 3
        self.delen.append(("toetsenbalk (elke knop is klikbaar)", 29, 0, 1, K, f"{ZWART} op {BALK}, toets {BALK} op {ZWART} vet"))

    def cellen(self):
        """De cellen zoals ze op het scherm komen, ook voor hoog contrast en ASCII."""
        if self.modus == "kleur":
            return [[c[:4] for c in rij] for rij in self.c]
        uit = []
        for rij in self.c:
            nieuw = []
            for ch, _fg, _bg, vet, om in rij:
                if self.modus == "ascii":
                    ch = ASCII.get(ch) or unicodedata.normalize("NFKD", ch).encode("ascii", "ignore").decode()[:1] or "?"
                fg, bg = (ZWART, 231) if om else (231, ZWART)
                nieuw.append((ch, fg, bg, vet))
            uit.append(nieuw)
        return uit

    def ansi(self):
        r = []
        for rij in self.cellen():
            vorig, s = None, ""
            for ch, fg, bg, vet in rij:
                if (fg, bg, vet) != vorig:
                    s += f"\x1b[0;{'1;' if vet else ''}38;5;{fg};48;5;{bg}m"
                    vorig = (fg, bg, vet)
                s += ch
            r.append(s + "\x1b[0m")
        return "\n".join(r)


# ---- de kaart --------------------------------------------------------------------------------------------------
KB, KH = 116, 48                 # de kaart in pixels = 116 x 24 tekens
# plaats: midden op de kaart in pixels, kleur van de grond, letter in ASCII, verschuiving van naam (rijen, kolommen) en figuurtje (pixels)
PLAATS = {
    "vuurtoren": (95, 8, 242, "^", (3, 0), (11, 0)), "strand": (18, 30, 180, ".", (1, 0), (7, 9)),
    "bos": (44, 14, 22, "T", (2, 0), (0, -8)), "grot": (70, 16, 240, "^", (2, 0), (-10, 0)),
    "bron": (56, 26, 65, "o", (2, 0), (1, -8)), "huisje": (88, 21, 64, ":", (2, 0), (0, 10)),
    "wrak": (12, 17, 180, ".", (2, 0), (0, -8)), "vogelrots": (106, 27, 244, "^", (2, 0), (4, -8)),
    "moeras": (37, 27, 29, '"', (2, 0), (-3, -7)), "uitkijkpost": (75, 7, 95, "n", (3, 0), (-9, 0)),
    "kreek": (65, 37, 23, "=", (2, 0), (-11, 0)), "boot": (97, 38, 137, ".", (2, 0), (-4, -7)),
}
ICOON = {
    "vuurtoren": (("  rr  ", " rrrr ", " gggg ", " wwww ", "  ww  ", "  rr  ", "  ww  ", " wrrw ", " wwww "), dict(r=131, g=236, w=253)),
    "strand": (("  s  s", " s  s ", "s  s  "), dict(s=94)),
    "bos": (("  d   d  ", " ddd ddd ", "ddddddddd", " ddd ddd ", "ddddddddd", "  b g b  ", " g  b  g "), dict(d=28, b=94, g=120)),
    "grot": (("  hhhh  ", " hhhhhh ", "hhzzzzhh", "hzzzzzzh", "hzwwwwzh"), dict(h=244, z=233, w=24)),
    "wrak": (("   m    ", " m m  m ", " m mmmm ", "bbbbbbb ", " bbbbbb ", "  bbbb  "), dict(m=187, b=94)),
    "moeras": ((" p  p   ", " w  w p ", "ooooo w ", " ooooooo", "  ooo   "), dict(p=174, w=71, o=23)),
    "bron": (("  ww  ", " wvww ", "  wwv ", " vww  ", "  ww  ", "hhhhhh"), dict(w=253, v=250, h=22)),
    "huisje": (("   rr   ", "  rrrr  ", " rrrrrr ", " mmmmmm ", " mgmdmm ", " mmmdmm "), dict(r=131, m=180, g=17, d=58)),
    "vogelrots": (("  w   w ", "   hh   ", " whhhh w", " hhhhhh ", "hhwhhwhh", "hhhhhhhh"), dict(w=255, h=239)),
    "uitkijkpost": (("mmmmmmm", "m  m  m", "mmmmmmm", " b   b ", "  b b  ", "  bbb  ", " b   b "), dict(m=180, b=94)),
    "kreek": (("r      r", "r r  r r", "wwggkwww", "wwwwwwww", " wwwwww "), dict(r=101, w=67, g=72, k=180)),
    "boot": (("    w   ", "   ww   ", "   ww   ", "rrrrrrrr", " rrrrrr "), dict(w=253, r=131)),
}
# voorbeeld: uitkomst van avatar.teken_klein (14 x 10), het midden van het lijf is punt (8, 5)
FIGUUR = (('              ', '      aaaa    ', '     abbbbaa  ', '     abbbbbca ', '    acdededca ', ' a aacdadadca ', 'afafacdddddgga', 'afffacahhhabga', 'afifaaahahaaa ', ' aaa   a a    '), {'a': 233, 'b': 167, 'c': 88, 'd': 41, 'e': 231, 'f': 209, 'g': 214, 'h': 29, 'i': 235})
MAAN = 7, 7, 5


def _in_land(x, y):
    dx, dy = (x * 76 / KB - 38) / 34, (y * 52 / KH - 25) / 22
    a = math.atan2(dy, dx)
    return math.hypot(dx, dy) < 0.93 + 0.07 * math.sin(3 * a + 1) + 0.05 * math.sin(7 * a) + 0.03 * math.sin(11 * a + 2)


def _afstand(n, x, y):
    return math.hypot((PLAATS[n][0] - x) * 76 / KB, (PLAATS[n][1] - y) * 52 / KH * 1.2)


# elke pixel land hoort bij de dichtste plaats: zo klopt de kaart met elke combinatie van bezochte plaatsen
LAND = {(x, y): sorted((round(_afstand(n, x, y), 3), n) for n in PLAATS) for y in range(KH) for x in range(KB) if _in_land(x, y)}
RAND = {(x, y) for x, y in LAND if any((x + a, y + b) not in LAND for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}


def _stempel(p, x, y, rijen, sleutel):
    for j, rij in enumerate(rijen):
        for i, ch in enumerate(rij):
            if ch in sleutel and 0 <= x + i < KB and 0 <= y + j < KH:
                p[y + j][x + i] = sleutel[ch]


def kaart_pixels(bezocht, zee=True, route=None, figuur=None):
    """bezocht = de plaatsen in volgorde. route = (van, naar) of None. figuur = een plaats of (x, y)."""
    p = [[ZEE if zee else NACHT] * KB for _ in range(KH)]
    rnd = random.Random(21)
    for _ in range(90):
        x, y = rnd.randrange(1, KB - 3), rnd.randrange(1, KH)
        if any((x + a, y + b) in LAND for a in (-3, 0, 3) for b in (-2, 0, 2)):
            continue
        if zee:
            for i in range(rnd.choice((2, 3))):
                p[y][x + i] = GLINS
        elif (x - MAAN[0]) ** 2 + (y - MAAN[1]) ** 2 > 81:
            p[y][x] = rnd.choice((153, 245, 240, 240))
    if not zee:
        for y in range(KH):
            for x in range(KB):
                if (x - MAAN[0]) ** 2 + (y - MAAN[1]) ** 2 <= MAAN[2] ** 2:
                    p[y][x] = VAAL if (x - 5) ** 2 + (y - 5) ** 2 <= 1 or (x in (9, 10) and y in (9, 10)) else INKT
    rnd = random.Random(5)
    for (x, y), buren in LAND.items():
        spikkel = rnd.random() < .06
        d, n = buren[0]
        if n in bezocht:
            open_ = min([a for a, m in buren if m not in bezocht] or [99]) - d
            if (x, y) in RAND:
                p[y][x] = INKT
            elif open_ > 2.2 or ((x + y) % 2 == 0 and open_ > .8):      # de rand naar het onbekende is rafelig
                p[y][x] = {22: 28, 240: 242, 242: 240, 65: 64, 64: 65, 29: 23, 244: 242, 95: 59}.get(PLAATS[n][2], PLAATS[n][2]) if spikkel else PLAATS[n][2]
            elif zee:
                p[y][x] = NACHT
        elif (x, y) in RAND and (x + y * 2) % 5 == 0:
            p[y][x] = STIP
        elif zee:
            p[y][x] = NACHT
    if route:
        (x0, y0), (x1, y1) = PLAATS[route[0]][:2], PLAATS[route[1]][:2]
        n = max(4, int(math.hypot(x1 - x0, y1 - y0) // 4))
        for t in range(1, n):
            p[round(y0 + (y1 - y0) * t / n)][round(x0 + (x1 - x0) * t / n)] = ROUTE
    for n in bezocht:
        rijen, sleutel = ICOON[n]
        if n == "vuurtoren" and not zee:        # in het donker brandt de lamp altijd: anders klopt de oplossing niet
            sleutel = {**sleutel, "g": 228}
            for x in (85, 86, 88, 89, 90, 99, 100, 101, 103, 104):
                p[6][x] = 227
        _stempel(p, PLAATS[n][0] - len(rijen[0]) // 2, PLAATS[n][1] - len(rijen) // 2, rijen, sleutel)
    _stempel(p, 106, 2, ("   i   ", "  iii  ", "   i   ", " z i z ", "iiiiiii", " z i z ", "   i   ", "   i   "), {"i": INKT, "z": STIP})
    if figuur:
        x, y = (PLAATS[figuur][0] + PLAATS[figuur][5][0], PLAATS[figuur][1] + PLAATS[figuur][5][1]) if isinstance(figuur, str) else figuur
        _stempel(p, x - 8, y - 5, *FIGUUR)
    return p


def kaart_tekens(b, h, bezocht, figuur):
    """De kaart in gewone tekens, b x h: # = kust, letters = een bezochte plaats, leeg = nog onbekend."""
    r = [[" "] * b for _ in range(h)]
    naar = lambda x, y: (min(b - 1, round(x * b / KB)), min(h - 1, round(y * h / KH)))
    for y in range(h):
        for x in range(b):
            q = int(x * KB / b), int(y * KH / h)
            if q not in LAND:
                r[y][x] = "~" if (x + y * 3) % 7 == 0 else " "
                continue
            rand = any((int((x + i) * KB / b), int((y + j) * KH / h)) not in LAND for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            n = LAND[q][0][1]
            if n in bezocht:
                r[y][x] = "#" if rand else PLAATS[n][3] if (x + y) % 2 == 0 else " "
            elif rand:
                r[y][x] = "."
    for n in PLAATS:
        x, y = naar(*PLAATS[n][:2])
        r[y][x] = "@" if n == figuur else "*" if n in bezocht else "?"
    return ["".join(rij) for rij in r]


# ---- de schermen -----------------------------------------------------------------------------------------------
KNOP_BLAD = [("K", "kaart"), ("Esc", "sluiten")]
KNOP_NIEUW = [("Enter", "waar ga je naartoe?"), *KNOP_BLAD]      # alleen op een nieuwe bladzijde, als er nog iets te kiezen is
KNOP_KAART = [("← ↑ ↓ →", "andere plaats"), ("Enter", "lees opnieuw"), ("Esc", "sluiten")]


def beeld_van(n):
    d = DATA[n]
    return [[d["kleuren"][ch] for ch in rij] for rij in d["beeld"]]


def _linkerblad(s, n, bezocht):
    s.doos(1, 1, 28, 58, wat="linkerblad")
    if s.beelden:
        s.beeld(2, 2, beeld_van(n), f"beeld {n}")
        return
    for i, rij in enumerate(kaart_tekens(54, 20, bezocht, n)):        # zonder beelden: waar ben je op het eiland?
        s.put(3 + i, 3, rij, vet=True)
    s.delen.append(("kaart in tekens", 3, 3, 20, 54, ""))
    s.put(24, 4, "@ = jij bent hier      * = hier was je al", wat="uitleg")
    s.put(25, 4, "? = nog niet gevonden", wat="uitleg")


def bladzijde(n, dag, bezocht=(), modus="kleur", knoppen=KNOP_BLAD):
    d, s = DATA[n], Scherm(modus)
    s.titelbalk(f"{KRUIM} › {d['naam']}")
    _linkerblad(s, n, bezocht or (n,))
    s.doos(1, 59, 28, 60, wat="rechterblad")
    s.put(3, 63, d["naam"], INKT, vet=True, wat="plaats")
    s.put(3, 116 - len(f"dag {dag}"), f"dag {dag}", VAAL, wat="dag")
    s.put(4, 63, "─" * 53, STIP, wat="lijn")
    y = s.alinea(6, 63, 53, d["verhaal"], wat="verhaal")
    if d["vraag"]:
        y = s.alinea(y + 1, 63, 53, d["vraag"], ORANJE, True, "vraag")
    y = max(20, y + 1)
    s.put(y, 63, ("· " * 27)[:53], STIP, wat="stippellijn")
    s.put(y + 2, 63, "Echt waar:", GEEL, vet=True, wat="kopje")
    onder = s.alinea(y + 3, 63, 53, d["echt_waar"][len("Echt waar: "):], wat="echt waar")
    assert onder <= 28, (n, onder)
    s.balk(knoppen)
    return s


LAMP = 4, 94, 2, 6       # rij, kolom, hoogte, breedte: het dak en de lamp van de vuurtoren


def kaart(bezocht, kies, zee=True, route=True, figuur=None, modus="kleur", knoppen=KNOP_KAART):
    s = Scherm(modus)
    s.titelbalk(f"{KRUIM} › Kaart")
    s.doos(1, 1, 28, 118, "Het eiland")
    figuur = figuur or bezocht[-1]
    if s.beelden:
        stuk = route if isinstance(route, tuple) else (bezocht[-2], bezocht[-1]) if route and len(bezocht) > 1 else None
        s.beeld(2, 2, kaart_pixels(bezocht, zee, stuk, figuur), "kaart")
    else:
        for i, rij in enumerate(kaart_tekens(KB, 24, bezocht, figuur)):
            s.put(2 + i, 2, rij)
        s.delen.append(("kaart in tekens", 2, 2, 24, KB, ""))
    for n, (x, y, _g, _a, (dr, dk), _f) in PLAATS.items():
        r = 2 + y // 2
        if n in bezocht:
            t = DATA[n]["naam"]
            if not s.beelden and n == figuur:
                t += " (jij bent hier)"
            k = max(4, min(114 - len(t), 2 + x + dk - len(t) // 2))
            if n == kies:
                s.put(r + dr, k - 1, f"▸{t}◂", ZWART, GEEL, True, om=True, wat=f"gekozen plaats {n}")
            else:
                s.put(r + dr, k - 1, f" {t} ", WIT, NACHT, True, wat=f"naam {n}")
        elif s.beelden:
            s.put(r, 1 + x, " ? ", INKT, CHIP, True, wat=f"onbekend {n}")
    if "boot" not in bezocht:        # na de laatste bladzijde is de vraag beantwoord
        s.put(27, 4, VRAAG, ORANJE, vet=True, wat="de vraag van het eiland")
    elif s.beelden:                  # en werkt het grapje: een klik op de lamp (of L) maakt het nacht of weer dag
        s.delen.append(("klikzone van de lamp (L doet hetzelfde; er staat niets van op het scherm)", *LAMP, "geen"))
    s.balk(knoppen)
    return s


UITSLAG = [("Je score: 8 / 10", TEKST, True), ("Heel goed gedaan!", TEKST, True), ("Optellen en aftrekken · Normaal (5de leerjaar)", 245, False),
           ("★ Je verdiende 25 punten. Je hebt er nu 340.", GEEL, True), ("Er staat een nieuwe bladzijde in je dagboek.", INKT, True), ("", TEKST, False),
           ("Vandaag in totaal: 8 van 10 juist.", TEKST, False), ("", TEKST, False), ("Wat ging er mis? Lees de uitleg goed:", GEEL, True),
           ("Met F probeer je dezelfde vragen opnieuw, met G gelijkaardige vragen.", 245, False), ("", TEKST, False),
           ("Vraag 4:  51,53 + 0,39 = ?", TEKST, False), ("   ✘ Jij schreef: 51,82    Juist is: 51,92", TEKST, False), ("   Compenseren: 0,39 is bijna 0,4.", TEKST, False),
           ("   51,53 + 0,4 = 51,93, en dan 0,01 eraf: 51,92.", TEKST, False)]


def na_reeks():
    """Het scherm Resultaat zoals het nu is, met één regel en één knop erbij. De uitleg bij de fouten houdt al haar plaats."""
    s = Scherm()
    s.titelbalk("Leeravontuur › Wiskunde › Hoofdrekenen › Optellen en aftrekken › Resultaat")
    s.doos(1, 1, 28, 118, "Resultaat", "bestaand scherm")
    for i, (t, kleur, vet) in enumerate(UITSLAG):
        s.put(2 + i, 5, t, kleur, vet=vet, wat="de ene nieuwe regel" if "dagboek" in t else None)
    s.balk([("F", "fouten opnieuw"), ("G", "gelijkaardig"), ("D", "dagboek"), ("Enter", "nieuw"), ("Esc", "menu")])
    return s


# Het stuk van het beeld bij het kiezen. Het verklapt nooit de verrassing van de bladzijde (de paddenstoelen, de fles, de zon).
UITSNEDE = {"strand": (4, 20), "bos": (4, 0), "grot": (4, 0), "bron": (4, 4), "huisje": (0, 0), "wrak": (4, 2), "vogelrots": (8, 8),
            "moeras": (4, 22), "uitkijkpost": (8, 22), "kreek": (4, 0)}
UIT = {"uitkijkpost": {228: 60, 227: 236}, "vogelrots": {227: 173}}       # hier brandt de lamp nog niet
VERKLAPT = {"bos": (120, 157), "grot": (224,), "vogelrots": (227,), "uitkijkpost": (227, 228), "kreek": (230,), "moeras": (250,)}     # deze kleuren mogen er niet in staan


def uitsnede(n):
    kx, ky = UITSNEDE[n]
    return [[UIT.get(n, {}).get(c, c) for c in rij[kx:kx + 48]] for rij in beeld_van(n)[ky:ky + 30]]


# ---- de volgorde ---------------------------------------------------------------------------------------------------
LAAT = ("huisje", "vogelrots", "uitkijkpost")       # die verklappen bijna de oplossing


def keuze(bezocht, rnd=random):
    """De 2 plaatsen om uit te kiezen. LAAT komt pas als er geen 2 andere meer zijn. Minder dan 2 over = er is niets te kiezen."""
    over = [n for n in PLAATS if n not in bezocht and n != "boot"]
    rnd.shuffle(over)
    return sorted(over, key=lambda n: n in LAAT)[:2] if len(over) > 1 else []


def kiezen(a, b):
    s = Scherm()
    s.titelbalk(f"{KRUIM} › Waar ga je naartoe?")
    s.put(3, 4, "Waar wil je de volgende keer naartoe?", ORANJE, vet=True, wat="vraag")
    for i, (n, x) in enumerate(((a, 8), (b, 62)), 1):
        s.doos(5, x, 20, 50, DATA[n]["naam"])
        s.beeld(6, x + 1, uitsnede(n), "uitsnede van {} vanaf pixel ({}, {}), 48 x 30".format(n, *UITSNEDE[n]))
        s.put(22, x + 3, f"[{i}]", BALK, ZWART, True, wat=f"knop {i}")
        s.put(22, x + 8, DATA[n]["naam"], WIT, vet=True, wat=f"naam {i}")
    s.put(26, 4, "De andere plaats blijft op de kaart staan voor later.", TEKST, wat="uitleg")
    s.balk([("1", DATA[a]["naam"].lower()), ("2", DATA[b]["naam"].lower()), ("Esc", "later kiezen")])
    return s


def laatste_vraag():
    s = Scherm()
    s.titelbalk(f"{KRUIM} › De laatste bladzijde")
    _linkerblad(s, "vuurtoren", tuple(PLAATS))
    s.doos(1, 59, 28, 60, wat="rechterblad")
    s.put(9, 63, VRAAG, ORANJE, vet=True, wat="vraag")
    s.put(12, 63, "Denk even na. Wat zag je op het eiland?", wat="tekst")
    s.put(14, 63, "Je mag je bladzijden eerst nog eens lezen.", wat="tekst")
    s.balk([("Enter", "lees de laatste bladzijde"), ("K", "kaart"), ("Esc", "later")])
    return s


# ---- alle schermen, met een voorbeeld van een route ------------------------------------------------------------
ROUTE_1 = ["vuurtoren", "strand", "bos", "wrak", "grot", "moeras", "kreek", "bron", "huisje", "uitkijkpost", "vogelrots", "boot"]
ROUTE_2 = ["vuurtoren", "kreek", "bron", "grot", "moeras", "strand"]


KEUZES = {1: ("strand", "bos"), 3: ("wrak", "moeras"), 4: ("grot", "kreek"), 7: ("bron", "huisje"), 8: ("huisje", "vogelrots"), 9: ("uitkijkpost", "vogelrots")}


def _halfweg(a, b):
    return tuple((PLAATS[a][i] + PLAATS[b][i]) // 2 for i in (0, 1))


SCHERMEN = {
    "na-de-reeks": na_reeks,
    **{f"bladzijde-{d:02}-{n}": (lambda n=n, d=d: bladzijde(n, d, knoppen=KNOP_NIEUW if keuze(ROUTE_1[:d]) else KNOP_BLAD))
       for d, n in enumerate(ROUTE_1, 1)},
    **{f"kiezen-dag-{d}": (lambda p=p: kiezen(*p)) for d, p in KEUZES.items()},
    "kaart-dag-1": lambda: kaart(ROUTE_1[:1], "vuurtoren"),
    "kaart-dag-6": lambda: kaart(ROUTE_1[:6], "moeras"),
    "kaart-dag-6-andere-gekozen": lambda: kaart(ROUTE_1[:6], "bos"),
    "kaart-dag-6-andere-weg": lambda: kaart(ROUTE_2, "strand"),
    "kaart-volledig": lambda: kaart(ROUTE_1, "boot"),
    "kaart-volledig-lamp-aan": lambda: kaart(ROUTE_1, "boot", zee=False),
    "loop-1": lambda: kaart(ROUTE_1[:6], None, route=("moeras", "kreek"), figuur="moeras", knoppen=[("Enter", "verder")]),
    "loop-2": lambda: kaart(ROUTE_1[:6], None, route=("moeras", "kreek"), figuur=_halfweg("moeras", "kreek"), knoppen=[("Enter", "verder")]),
    "loop-3": lambda: kaart(ROUTE_1[:7], "kreek", knoppen=[("Enter", "lees de nieuwe bladzijde")]),
    "nacht-dag-1": lambda: kaart(ROUTE_1[:1], "vuurtoren", zee=False),
    "nacht-dag-6": lambda: kaart(ROUTE_1[:6], "moeras", zee=False),
    "laatste-vraag": laatste_vraag,
    "laatste-antwoord": lambda: bladzijde("boot", 12),
    "contrast-bladzijde": lambda: bladzijde("bos", 3, ROUTE_1[:3], "contrast"),
    "contrast-kaart": lambda: kaart(ROUTE_1[:6], "bos", modus="contrast"),
    "ascii-bladzijde": lambda: bladzijde("bos", 3, ROUTE_1[:3], "ascii"),
    "ascii-kaart": lambda: kaart(ROUTE_1[:6], "bos", modus="ascii"),
}


# ---- nakijken en beschrijven ---------------------------------------------------------------------------------------
BESCHRIJF = ("na-de-reeks", "bladzijde-01-vuurtoren", "kiezen-dag-1", "kaart-dag-1", "kaart-dag-6", "kaart-volledig", "laatste-vraag", "laatste-antwoord",
             "contrast-bladzijde", "contrast-kaart")


def tabellen():
    uit = []
    for naam in BESCHRIJF:
        uit += [f"### {naam}", "| Onderdeel | Rij | Kolom | Hoogte | Breedte | Kleur |", "|---|---|---|---|---|---|"]
        uit += ["| " + " | ".join(map(str, deel)) + " |" for deel in SCHERMEN[naam]().delen] + [""]
    return "\n".join(uit)


def _md_delen():
    md = (MAP / "dagboek-schermen.md").read_text(encoding="utf-8")
    a, b = md.index("### " + BESCHRIJF[0]), md.index("De ASCII-schermen hebben")
    return md[:a], md[a:b], md[b:]


def _vakken(bezocht):
    """De cellen van elke naam en van het figuurtje op de kaart."""
    vak = {}
    for n in bezocht:
        x, y, _g, _a, (dr, dk), _f = PLAATS[n]
        t = DATA[n]["naam"]
        k = max(4, min(114 - len(t), 2 + x + dk - len(t) // 2))
        vak[n] = {(2 + y // 2 + dr, i) for i in range(k - 1, k + len(t) + 1)}
    x, y, *_r, (fx, fy) = PLAATS[bezocht[-1]]
    vak["figuurtje"] = {(2 + j // 2, 2 + i) for j in range(y + fy - 5, y + fy + 5) for i in range(x + fx - 8, x + fx + 6)}
    return vak


def controle():
    """Een lijst met wat niet klopt (leeg = alles klopt)."""
    fout = []
    # 1. de teksten zijn die van avontuur-eiland.md (aanhalingstekens, sterretjes en nieuwe regels tellen niet mee)
    kaal = lambda t: re.sub(r"\s+", " ", re.sub(r'[*"]', "", t))
    bron = kaal((MAP.parent / "avontuur-eiland.md").read_text(encoding="utf-8"))
    fout += [f"tekst van {n} ({v}) staat niet zo in avontuur-eiland.md" for n, d in DATA.items() for v in ("verhaal", "vraag", "echt_waar") if kaal(d[v]) not in bron]
    # 2. 400 wegen volgens keuze(): elke plaats één keer, LAAT niet te vroeg, en nergens iets over elkaar
    rnd = random.Random(1)
    for _ in range(400):
        weg = ["vuurtoren"]
        while len(weg) < 11:
            weg.append(rnd.choice(keuze(weg, rnd) or [n for n in PLAATS if n not in weg and n != "boot"]))
        weg.append("boot")
        if sorted(weg) != sorted(PLAATS) or any(n in LAAT for n in weg[:7]):
            fout.append(f"weg klopt niet: {weg}")
        for dag in range(1, 13):
            vak = list(_vakken(weg[:dag]).items())
            fout += [f"dag {dag}: {a} over {b}" for i, (a, p) in enumerate(vak) for b, q in vak[i + 1:] if p & q]
    # 3. de uitsnede bij het kiezen verklapt niets
    fout += [f"de uitsnede van {n} toont kleur {c}" for n, kleuren in VERKLAPT.items() for c in kleuren if any(c in rij for rij in uitsnede(n))]
    # 4. de lamp: uit overdag, aan in het donker, en de klikzone ligt erop
    rij, kolom, hoog, breed = LAMP
    for zee, kleur in ((True, 236), (False, 228)):
        p = kaart_pixels(list(PLAATS), zee)
        op_lamp = [p[y][x] for y in range((rij - 2) * 2, (rij - 2 + hoog) * 2) for x in range(kolom - 2, kolom - 2 + breed)]
        if op_lamp.count(kleur) != 4:
            fout.append(f"de lamp klopt niet {'overdag' if zee else 'in het donker'}, of de klikzone ligt ernaast")
    # 5. de tabellen in het .md zijn die van nu
    if _md_delen()[1].strip() != tabellen().strip():
        fout.append("de tabellen in dagboek-schermen.md zijn oud: python3 dagboek_demo.py beschrijf")
    return sorted(set(fout))


def kleurparen(naam):
    """(zoals getekend, zuinig): hoeveel kleurparen een scherm vraagt. Zuinig = ook ▄ gebruiken, en een spatie als boven en onder gelijk zijn."""
    cellen = [c for rij in SCHERMEN[naam]().cellen() for c in rij]
    pixels = {(c[1], c[2]) for c in cellen if c[0] == "▀"}
    tekst = {(c[1], c[2]) for c in cellen if c[0] != "▀"}
    return len(pixels | tekst), len({frozenset(p) for p in pixels | tekst if len(set(p)) > 1})


def toon(naam):
    print("\x1b[2J\x1b[H" + SCHERMEN[naam]().ansi(), flush=True)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if os.name == "nt":
        os.system("")   # het oude Windows-venster (conhost) zet zo de kleurcodes aan
    wat = sys.argv[1] if len(sys.argv) > 1 else ""
    if wat == "lijst":
        print("\n".join(SCHERMEN))
    elif wat == "loop":
        for i in (1, 2, 3):
            toon(f"loop-{i}")
            time.sleep(1)
    elif wat == "beschrijf":
        voor, _oud, na = _md_delen()
        (MAP / "dagboek-schermen.md").write_text(voor + tabellen() + "\n" + na, encoding="utf-8")
    elif wat == "controle":
        fout = controle()
        meest = max(SCHERMEN, key=kleurparen)
        print("\n".join(fout) or "Alles klopt.")
        print("Meeste kleurparen: {}, {} (zuinig getekend {})".format(meest, *kleurparen(meest)))
        sys.exit(bool(fout))
    elif wat in SCHERMEN:
        toon(wat)
    elif wat:
        sys.exit(f"Onbekend scherm: {wat}. Kijk met: python3 dagboek_demo.py lijst")
    else:
        namen, i = list(SCHERMEN), 0
        while 0 <= i < len(namen):
            toon(namen[i])
            a = input(f" {i + 1} van {len(namen)}: {namen[i]}   (Enter = volgende, v = vorige, q = stop) ").strip().lower()
            if a == "q":
                break
            i = max(0, i - 1) if a == "v" else i + 1


if __name__ == "__main__":
    main()
