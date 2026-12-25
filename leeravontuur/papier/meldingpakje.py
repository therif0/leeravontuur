"""Het pakje met meldingen (Ouder/leraar › Opmerkingen › V): één zip om te mailen.

Per melding een tekst en een schermafdruk (SVG: elke browser opent ze), en gegevens.json met de rest (versie, systeem, vraag, stappen).
De namen van de kinderen gaan niet mee: overal staat "het kind" (zonder_namen). Er wordt niets verstuurd: de ouder of leraar kijkt het na
en mailt het zelf.
"""

import json
import re
import zipfile

from ..kern import feedback, klok
from . import schermbeeld

HET_KIND = "het kind"
GEGEVENS = "gegevens.json"
TEKSTVELDEN = ("tijdstip", "bron", "tekst", "notitie", "versie")


def _patroon(namen):
    """Vindt elke naam als heel woord, ook met een s erachter (Liens boek) en in hoofdletters. None zonder namen."""
    namen = {(n or "").strip() for n in namen} - {""}
    namen = sorted(namen | {n.upper() for n in namen}, key=len, reverse=True)
    return re.compile(r"(?<!\w)(?:" + "|".join(map(re.escape, namen)) + r")(?=s?(?!\w))") if namen else None


def zonder_namen(waarde, namen):
    """Dezelfde waarde (tekst, lijst of dict) met "het kind" in plaats van elke naam."""
    p = namen if namen is None or isinstance(namen, re.Pattern) else _patroon(namen)
    if p is None:
        return waarde
    if isinstance(waarde, str):
        return p.sub(HET_KIND, waarde)
    if isinstance(waarde, list):
        return [zonder_namen(w, p) for w in waarde]
    if isinstance(waarde, dict):
        return {k: zonder_namen(w, p) for k, w in waarde.items()}
    return waarde


def _rij_zonder_namen(rij, p):
    """Een rij cellen zonder namen, even breed: de spaties erna vangen het verschil op, zodat wat rechts staat blijft staan."""
    tekst = "".join(c[0] for c in rij)
    for m in reversed(list(p.finditer(tekst))):
        rij = rij[:m.start()] + [(t, *rij[m.start()][1:]) for t in HET_KIND] + rij[m.end():]
        te_veel, x = len(HET_KIND) - (m.end() - m.start()), m.start() + len(HET_KIND)
        while te_veel > 0 and x + 1 < len(rij):   # van elke groep spaties blijft er één
            if rij[x][0] == rij[x + 1][0] == " ":
                del rij[x]
                te_veel -= 1
            else:
                x += 1
        if te_veel < 0:
            gat = next((i for i in range(x, len(rij) - 1) if rij[i][0] == rij[i + 1][0] == " "), None)
            if gat is None:
                rij = rij + [schermbeeld.LEEG] * -te_veel
            else:
                rij[gat:gat] = [rij[gat]] * -te_veel
    return rij[:len(tekst)]


def afdruk(beeld, namen=()):
    """De schermafdruk (SVG) van een bewaard beeld, zonder namen."""
    raster, p = schermbeeld.raster_van(beeld), _patroon(namen)
    return schermbeeld.naar_svg([_rij_zonder_namen(r, p) for r in raster] if p else raster, "Schermafdruk")


def namen_van(opslag, meldingen):
    """Elke naam die niet mee mag: alle kinderen op deze computer, en de naam bij een melding van een kind dat er niet meer is."""
    return {k.naam for k in opslag.kinderen()} | {m["naam"] for m in meldingen if m.get("bron") == "kind"}


def inhoud(meldingen, namen=()):
    """{bestandsnaam: tekst} van het pakje."""
    p, uit, gegevens = _patroon(namen), {}, []
    for i, m in enumerate(meldingen, 1):
        c = m.get("context") or {}
        schoon = zonder_namen({**m, "context": {k: v for k, v in c.items() if k != "beeld"}}, p)
        uit[f"melding-{i}.txt"] = feedback.mail([schoon])[1]
        if c.get("beeld"):
            uit[f"melding-{i}.svg"] = afdruk(c["beeld"], namen)
        gegevens.append({"nummer": i, **{k: schoon[k] for k in TEKSTVELDEN if schoon.get(k)}, **schoon["context"]})
    uit[GEGEVENS] = json.dumps(gegevens, ensure_ascii=False, indent=1, sort_keys=True)
    return uit


def bewaar(map_, meldingen, namen=()):
    """Maakt zevenmijl-melding-<datum>.zip (bestaat ze al: -2, -3 …) en geeft het pad. OSError als het niet kan."""
    map_.mkdir(parents=True, exist_ok=True)
    stam, n = f"zevenmijl-melding-{klok.dag()}", 1
    while True:
        pad = map_ / (f"{stam}.zip" if n == 1 else f"{stam}-{n}.zip")
        try:
            bestand = pad.open("xb")
        except FileExistsError:
            n += 1
            continue
        with bestand, zipfile.ZipFile(bestand, "w", zipfile.ZIP_DEFLATED) as z:
            for naam, tekst in inhoud(meldingen, namen).items():
                z.writestr(naam, tekst)
        return pad
