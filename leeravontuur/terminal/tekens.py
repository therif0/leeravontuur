"""Terugval naar gewone ASCII-tekens voor terminals zonder UTF-8.

Elk speciaal teken wordt vervangen door precies één gewoon teken, zodat alles op zijn plaats blijft.
"""

import locale
import re
import sys
import unicodedata

_ASCII = {
    "─": "-", "│": "|", "┌": "+", "┐": "+", "└": "+", "┘": "+", "├": "+", "┤": "+",
    "┬": "+", "┴": "+", "┼": "+", "═": "=", "║": "|", "╭": "+", "╮": "+", "╰": "+", "╯": "+",
    "✔": "v", "✓": "v", "✘": "x", "●": "*", "○": "o", "◉": "@", "◷": "@", "•": "*", "·": "-", "½": "~", "›": ">",
    "▼": "v", "▲": "^", "▶": ">", "◀": "<", "→": ">", "←": "<", "↑": "^", "↓": "v", "×": "x",
    "█": "#", "━": "=", "╋": "#", "░": ".", "▀": '"', "▄": "_", "“": '"', "”": '"', "‘": "'", "’": "'",
    # … na een spatie, vooraan of na een teken is een gat ("0,2 is … van 1", "wij …"): in ASCII een _ (een punt leek
    # een leesteken, #155). Direct na een letter of cijfer is het afgekapte tekst ("uitdrukkingen…"): een punt
    # (naar_ascii, _AFGEKAPT).
    "…": "_", "©": "c", "‹": "<", "≈": "~", "²": "2", "³": "3", "★": "*", "☆": "*", "−": "-", "÷": ":",
    "⋮": ":", "⌫": "<", "◂": "<", "▸": ">", "°": "o", "↔": "-", "■": "#", "□": ".", "▢": "_", "€": "E", "«": '"', "»": '"', "–": "-", "—": "-",
    "▒": "%", "▪": "o", "π": "p", "╱": "/", "╲": "\\", "✦": "*", "┃": "|", "┆": ":",
    "≤": "<", "≥": ">", "±": "~", "┄": "-", "┈": ".", "∥": "=", "⊥": "+",  # ASCII heeft ze niet: één teken blijft één teken
    "œ": "o", "Œ": "O", "æ": "a", "Æ": "A", "ß": "s",  # 1-op-1 (geen 'oe'): de tekst moet op zijn plaats blijven
}
TABEL = str.maketrans(_ASCII)


_NADRUK = 0xF0000  # een teken dat opvalt: verschoven naar een privé-bereik van Unicode (even lang, nooit getoond)


def markeer(tekst, plaatsen=()):
    """De tekens op die plaatsen (indexen) vallen op: Scherm.put tekent ze omgekeerd (bv. welke 2 bedoeld is). De tekst
    blijft even lang, dus afbreken, lucht en afknippen werken gewoon."""
    if not plaatsen:
        return tekst
    t = list(tekst)
    for i in plaatsen:
        if 0 <= i < len(t) and ord(t[i]) < 0x10000:
            t[i] = chr(_NADRUK + ord(t[i]))
    return "".join(t)


def stukken(tekst):
    """De tekst in stukken [(begin, tekst, valt op)], met de gemarkeerde tekens weer gewoon."""
    if not tekst or max(tekst) < chr(_NADRUK):
        return [(0, tekst, False)]
    uit = []
    for i, ch in enumerate(tekst):
        op = ord(ch) >= _NADRUK
        ch = chr(ord(ch) - _NADRUK) if op else ch
        if uit and uit[-1][2] == op:
            uit[-1][1] += ch
        else:
            uit.append([i, ch, op])
    return [tuple(s) for s in uit]


def _gewoon(ch):
    """Een letter met een accent wordt de letter zelf (é → e); iets anders onbekends wordt '?'."""
    if ord(ch) < 128:
        return ch
    basis = unicodedata.normalize("NFKD", ch).encode("ascii", "ignore").decode()
    return basis[:1] if len(basis) >= 1 and unicodedata.category(ch).startswith("L") else "?"


_AFGEKAPT = re.compile(r"(?<=[^\W_])…")   # … direct na een letter of cijfer: de tekst is afgekapt, geen gat


_OE = {"œ": "oe", "Œ": "Oe"}
_OE.update({markeer(k, [0]): markeer(v, [0, 1]) for k, v in list(_OE.items())})   # ook een gemarkeerde œ


def oe_uitschrijven(s):
    """ASCII: œ wordt oe (sœur → soeur, niet sour: #177), op elk tekenpad, ook gemarkeerd. Wat zo een teken langer
    wordt, eet de spaties achteraan op (een tekst die tot de rand van een vak is aangevuld, blijft even lang). Tekst
    die afgebroken of gemeten wordt, gaat best vooraf al door `terminal/tekst.leesbaar`."""
    t = s
    for oud, nieuw in _OE.items():
        t = t.replace(oud, nieuw)
    return t[:max(len(t.rstrip(" ")), len(s))]


def naar_ascii(s):
    s = _AFGEKAPT.sub(".", s).translate(TABEL)
    if s.isascii():
        return s
    return "".join(_gewoon(c) for c in s)


# Windows Terminal toont ✔ als een emoji: paars in plaats van groen, en zo breed dat de spatie erna wegvalt (#273). ✓ is er geen.
_WINDOWS = str.maketrans({"✔": "✓"})


def voor_windows(s):
    """Dezelfde tekst, zonder tekens die Windows als emoji toont. Even lang."""
    return s.translate(_WINDOWS)


def ascii_nodig():
    """True als de terminal waarschijnlijk geen UTF-8 kan tonen."""
    codering = (getattr(sys.stdout, "encoding", None) or locale.getpreferredencoding(False) or "").lower()
    return "utf" not in codering
