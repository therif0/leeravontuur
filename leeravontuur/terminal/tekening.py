"""Een tekening uit kern/tekeningen/ op het scherm. Zonder kleuren blijft ze leesbaar: elke soort heeft een eigen teken."""

import curses

from . import thema

KLEUREN = {"geel": "#ffd700", "oranje": "#ff8700", "wit": "#eeeeee", "grijs": "#949494", "donker": "#585858", "blauw": "#87d7ff",
           "groen": "#87d787", "melk": "#d7af87", "puur": "#af5f00", "zwart": "#000000"}
VLAK = "█▒░▀▄■□"     # deze lichten wit op: omgekeerd zou een vol blokje verdwijnen


def tekst(s, stuk):
    """In gewone tekens zijn □ (vrij) en ░ (leeg) allebei een punt. In een tekening moet je ze kunnen onderscheiden."""
    return stuk.replace("□", "o") if s.ascii else stuk


def teken(s, y, x, raster, licht=()):
    """licht = {(rij, kolom)} die nu oplichten: letters en lijnen omgekeerd, een vlak wit (zonder kleuren blijft het zoals het is)."""
    kleur = s.kleuren and s.inst.thema not in ("geen-kleur", "contrast") and thema.pixels_mogelijk()
    om = curses.A_REVERSE | curses.A_BOLD
    for r, rij in enumerate(raster.vakjes):
        op = [bool((r, k) in licht) and (2 if v[0] in VLAK else 1) for k, v in enumerate(rij)]
        for k in range(1, len(rij) - 1):       # de spatie tussen twee woorden die oplichten, hoort erbij
            if rij[k][0] == " " and op[k - 1] == op[k + 1] == 1:
                op[k] = 1
        k = 0
        while k < len(rij):      # stukken met dezelfde kleur in één keer
            eind = k + 1
            while eind < len(rij) and rij[eind][1:] == rij[k][1:] and op[eind] == op[k]:
                eind += 1
            stuk, (_, voor, achter) = "".join(v[0] for v in rij[k:eind]), rij[k]
            if stuk.strip():
                if op[k] == 2:
                    voor = "wit"
                rol = thema.pixel(KLEUREN[voor], KLEUREN.get(achter)) if kleur else "dim" if voor in ("grijs", "donker") else ""
                s.put(y + r, x + k, tekst(s, stuk), (rol if kleur else 0) | om if op[k] == 1 else rol)
            k = eind
