"""Figuurpatronen op het rasterveld (W9, 0.54; werk/afgewerkt/wiskunde/patronen.md): figuur 1, 2 en 3 staan naast elkaar,
het kind kleurt figuur 4 rechts van de stippellijn (onderaan, tegen de lijn: zo is er maar één juist antwoord). Een
soort ("figuur") van de getallenlijn, naast de getallenpatronen."""

from ..modellen import Rasterveld, raster_tekst
from ..onderwerp import Vraag

HOOG = 4  # figuur 4 is hoogstens 4 vakjes hoog
# vorm: (breedte van figuur n, de vakjes (x, y) van figuur n met y = 0 onderaan, de regel)
VORMEN = {
    "toren": (lambda n: 2, lambda n: {(x, y) for x in range(2) for y in range(n)},
              "Er komt telkens een rij van 2 vakjes bovenop."),
    "hoek": (lambda n: n, lambda n: {(0, y) for y in range(n)} | {(x, 0) for x in range(n)},
             "Beide armen worden telkens 1 vakje langer."),
    "trap": (lambda n: n, lambda n: {(x, y) for x in range(n) for y in range(x + 1)},
             "Er komt telkens een kolom bij, 1 vakje hoger dan de vorige."),
    "vierkant": (lambda n: n, lambda n: {(x, y) for x in range(n) for y in range(n)},
                 "Elke figuur is een vierkant: figuur 4 is 4 bij 4."),
}
TEKST = "Hoe groeit de figuur? Kleur figuur 4 rechts van de stippellijn (onderaan, tegen de lijn)."
DENKFOUTEN = {"figuur_herhaald": "bij een figuurpatroon de laatste figuur opnieuw getekend",
              "figuur_vaste_groei": "een groeiende figuur verdergezet alsof er telkens evenveel bij komt"}


def _plaats(vorm, n, x0):
    """De vakjes (rij, kolom) van figuur n, links op kolom x0, onderaan het rooster."""
    return {(HOOG - 1 - y, x0 + x) for x, y in VORMEN[vorm][1](n)}


def maak(oid, p, rng, d):
    vorm = rng.choice(p.get("figuren") or ["toren", "hoek"])
    breedte = VORMEN[vorm][0]
    begin, x = [], 0
    for n in range(1, 5):
        begin.append(x)
        x += breedte(n) + 1
    vast = set().union(*(_plaats(vorm, n, begin[n - 1]) for n in range(1, 4)))
    juist = _plaats(vorm, 4, begin[3])
    onder = [""] * (begin[3] + breedte(4))
    for n in range(1, 5):
        onder[begin[n - 1]] = str(n)
    d.update(vorm=vorm, begin=begin, aantallen=[len(VORMEN[vorm][1](n)) for n in range(1, 5)], klad="nee",
             start=[HOOG - 1, begin[3]])
    return Vraag(oid, f"{oid}:figuur:{vorm}", TEKST, raster_tekst(juist), data=d, invoer="raster",
                 model=Rasterveld(HOOG, len(onder), vast, begin[3], None, onder=onder),
                 verwacht_tekst=f"de groene vakjes (rij,kolom: {raster_tekst(juist)})")


def uitleg(v):
    a = v.data["aantallen"]
    erbij = [a[i + 1] - a[i] for i in range(3)]
    groei = f"telkens {erbij[0]} erbij" if len(set(erbij)) == 1 else f"er komen {', '.join(map(str, erbij))} bij"
    return [VORMEN[v.data["vorm"]][2], f"Figuur 4 heeft {a[3]} vakjes: {', '.join(map(str, a))} ({groei})."]


def tip(v):
    return "Vergelijk figuur 1, 2 en 3: wat komt er telkens bij? Teken figuur 4 onderaan, tegen de stippellijn."


def diagnose(v, getal):
    if not isinstance(getal, str) or getal == v.antwoord:
        return None
    vorm, begin, a = v.data["vorm"], v.data["begin"], v.data["aantallen"]
    if getal == raster_tekst(_plaats(vorm, 3, begin[3])):
        return "figuur_herhaald", "Dat is figuur 3 nog eens. Figuur 4 is weer een stap groter."
    if a[2] - a[1] != a[1] - a[0] and len(getal.split()) == a[2] + (a[2] - a[1]):
        return "figuur_vaste_groei", (f"Er komt niet telkens evenveel bij: {a[1] - a[0]}, dan {a[2] - a[1]}, … "
                                      "Hoeveel komt er nu bij?")
    return None
