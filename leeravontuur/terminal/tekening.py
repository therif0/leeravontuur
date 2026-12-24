"""Een tekening uit kern/tekeningen.py op het scherm. Zonder kleuren blijft ze leesbaar: elke soort heeft een eigen teken."""

from . import thema

KLEUREN = {"geel": "#ffd700", "oranje": "#ff8700", "wit": "#eeeeee", "grijs": "#949494", "donker": "#585858", "blauw": "#87d7ff",
           "groen": "#87d787", "melk": "#d7af87", "puur": "#af5f00", "zwart": "#000000"}


def tekst(s, stuk):
    """In gewone tekens zijn □ (vrij) en ░ (leeg) allebei een punt. In een tekening moet je ze kunnen onderscheiden."""
    return stuk.replace("□", "o") if s.ascii else stuk


def teken(s, y, x, raster):
    kleur = s.kleuren and s.inst.thema not in ("geen-kleur", "contrast") and thema.pixels_mogelijk()
    for r, rij in enumerate(raster.vakjes):
        k = 0
        while k < len(rij):      # stukken met dezelfde kleur in één keer
            eind = k + 1
            while eind < len(rij) and rij[eind][1:] == rij[k][1:]:
                eind += 1
            stuk, (_, voor, achter) = "".join(v[0] for v in rij[k:eind]), rij[k]
            if stuk.strip():
                s.put(y + r, x + k, tekst(s, stuk), thema.pixel(KLEUREN[voor], KLEUREN.get(achter)) if kleur else
                      "dim" if voor in ("grijs", "donker") else "")
            k = eind
