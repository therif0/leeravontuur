"""Breuken zoals op papier (werk/afgewerkt/wiskunde/breuken.md, gekozen 12/11): de teller boven een streep, de noemer eronder.

- `stapel(tekst)`: een regel met breuken wordt 3 rijen (tellers, strepen met de rest van de tekst, noemers); een regel
  zonder breuk blijft 1 rij. Gestapeld is een regel nooit breder dan zoals hij getypt staat.
- `teken_breukvak(...)`: het antwoord in twee vakjes boven elkaar (teller, noemer), met een vakje links voor het
  gehele getal van een gemengd getal. Het kind typt zoals altijd (3/4, 1 3/4): de tekst wordt alleen anders getoond,
  zodat nakijken en bewaren niet veranderen (één codepad).
- `breuk_toets(buf, k)`: ↓ = naar de noemer (een /), ↑ = terug naar de teller (de / weg als de noemer leeg is).
Het klad blijft op één regel (vrij typen).
"""

import curses
import re

BREUK = re.compile(r"(?<![\w/,?])([\d?]+)/(\d+|\?)(?![\w/,])")
VAK_B = 4        # breedte van het vakje voor de teller en de noemer (3 cijfers en de cursor)
GEHEEL_B = 3     # breedte van het vakje voor het gehele getal


def heeft_breuk(tekst):
    return bool(BREUK.search(tekst or ""))


def stapel(tekst):
    """Een regel → [tekst] (geen breuk) of [boven, midden, onder] (even lang)."""
    if not heeft_breuk(tekst):
        return [tekst]
    boven, midden, onder = [], [], []
    pos = 0
    for m in BREUK.finditer(tekst):
        stuk = tekst[pos:m.start()]
        boven.append(" " * len(stuk))
        midden.append(stuk)
        onder.append(" " * len(stuk))
        t, n = m.group(1), m.group(2)
        w = max(len(t), len(n)) + 2
        boven.append(t.center(w))
        midden.append("─" * w)
        onder.append(n.center(w))
        pos = m.end()
    rest = tekst[pos:]
    boven.append(" " * len(rest))
    midden.append(rest)
    onder.append(" " * len(rest))
    return ["".join(boven).rstrip(), "".join(midden), "".join(onder).rstrip()]


def stapel_regels(stukken):
    """Een lijst regels → een lijst rijen (elke regel met een breuk wordt 3 rijen)."""
    return [rij for stuk in stukken for rij in stapel(stuk)]


def ontleed(buf):
    """Wat het kind typte → (geheel, teller, noemer of None). '1 3/4' → ('1', '3', '4'); '3/' → ('', '3', '');
    '2 ' → ('2', '', None)."""
    links, _, noemer = buf.partition("/")
    delen = links.split()
    if len(delen) >= 2:
        return delen[0], "".join(delen[1:]), noemer if "/" in buf else None
    if len(delen) == 1 and links.endswith(" "):
        return delen[0], "", noemer if "/" in buf else None
    return "", delen[0] if delen else "", noemer if "/" in buf else None


def breukvak_breedte(met_geheel):
    return (GEHEEL_B + 3 if met_geheel else 0) + VAK_B + 2


def met_geheel(buf, tekst):
    """Het vakje voor het gehele getal: als het kind een geheel typte, of als de vraag om een gemengd getal vraagt."""
    return bool(ontleed(buf)[0]) or "gemengd" in (tekst or "")


def teken_breukvak(s, y, x, buf, rol, actie=None, geheel=False):
    """Teller (rij y), streep (y + 1), noemer (y + 2); links het gehele getal op de middelste rij. Geeft de plaats
    van de cursor (y, x)."""
    g, t, n = ontleed(buf)
    tx = x
    if geheel:
        s.tekstvak(y + 1, x, g, GEHEEL_B, rol, actie)
        tx = x + GEHEEL_B + 3
    s.tekstvak(y, tx, t, VAK_B, rol, actie)
    s.put(y + 1, tx, "─" * (VAK_B + 2), "bold")
    s.tekstvak(y + 2, tx, n or "", VAK_B, rol, actie)
    if n is not None:
        return y + 2, tx + 1 + len(n)
    return y, tx + 1 + len(t)  # een geheel staat er pas na de spatie: dan is de teller aan de beurt


def breuk_toets(buf, k):
    """↓ en ↑ in een gestapeld antwoord: geeft de nieuwe tekst, of None als de toets niets met de breuk te maken heeft."""
    if k == curses.KEY_DOWN:
        return buf + "/" if "/" not in buf and buf.strip() else buf
    if k == curses.KEY_UP:
        return buf[:-1] if buf.endswith("/") else buf
    return None
