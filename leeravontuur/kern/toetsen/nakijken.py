"""Wat de leraar bij één vraag ziet vóór hij publiceert: de uitwerking en welke foute antwoorden het programma herkent.

De foute antwoorden komen niet uit een lijst: we proberen wat een kind met de getallen of de keuzes van de vraag kan
antwoorden, en houden wat het onderwerp als denkfout herkent (Onderwerp.diagnose)."""

from decimal import Decimal
from fractions import Fraction
from itertools import permutations
import re

from ..getal import fmt
from ..vaardigheden import DENKFOUTEN

INVOER = ("meerkeuze", "janee", "vergelijk", "breuk", "getal")   # waar één getal, teken of keuze het antwoord is
MEEST = 3              # zoveel denkfouten tonen we
MEEST_GETALLEN = 4     # van zoveel getallen in de vraag proberen we alle paren
_BREUK, _GETAL = re.compile(r"(\d+)/(\d+)"), re.compile(r"\d[\d ]*(?:,\d+)?")


def denkfouten(o, v):
    """[(fout antwoord, wat er dan misging)]: hoogstens MEEST, elk een andere denkfout."""
    uit = {}
    for tekst in _kandidaten(v):
        try:
            getal = o.lees_vraag(v, tekst)
            fout = None if getal is None or o.nakijken(v, getal) else o.diagnose(v, getal)
        except Exception:  # noqa: BLE001 (een geprobeerd antwoord dat het onderwerp niet verwacht, is geen denkfout)
            continue
        if fout and fout[0] in DENKFOUTEN and fout[0] not in uit:
            uit[fout[0]] = _getoond(v, tekst), DENKFOUTEN[fout[0]]
            if len(uit) == MEEST:
                break
    return list(uit.values())


def _getoond(v, tekst):
    return tekst if v.invoer != "getal" or not v.eenheid else f"{tekst} {v.eenheid}"


def _kandidaten(v):
    """Antwoorden die een kind zou kunnen geven, als getypte tekst."""
    if v.invoer not in INVOER:
        return []
    if v.invoer == "meerkeuze":
        return list(getattr(v.model, "opties", ()))
    if v.invoer == "janee":
        return ["ja", "nee"]
    if v.invoer == "vergelijk":
        return ["<", ">", "=", "≤", "≥"]
    breuken = [(int(a), int(b)) for a, b in _BREUK.findall(v.tekst)]
    if v.invoer == "breuk":
        return _breuken(breuken, v.antwoord)
    getallen = [Fraction(g.replace(" ", "").replace(",", ".")) for g in _GETAL.findall(_BREUK.sub("", v.tekst))]
    return _getallen(getallen, v.antwoord)


def _breuken(breuken, antwoord):
    rij = []
    for (a, b), (c, d) in permutations(breuken[:MEEST_GETALLEN], 2):
        rij += [(a + c, b + d), (abs(a - c), abs(b - d)), (a + c, b), (a + c, b * d), (abs(a - c), b * d), (a * c, b), (a * d, b * c),
                (a * c, b * d), (a + c, d), (abs(a - c), b)]
    for a, b in breuken:
        rij += [(b, a), (a, b), (a, 2 * b), (2 * a, b)]
    if isinstance(antwoord, Fraction):
        n, d = antwoord.numerator, antwoord.denominator
        rij += [(d, n), (2 * n, 2 * d), (3 * n, 3 * d), (d - n, d), (n, d - n), (n + 1, d), (n, d + 1), (n - 1, d)]
    return list(dict.fromkeys(f"{a}/{b}" for a, b in rij if a > 0 and b > 0))


def _getallen(getallen, antwoord):
    rij = []
    for a, b in permutations(getallen[:MEEST_GETALLEN], 2):
        rij += [a + b, a - b, a * b, *([a / b] if b else [])]
    rij += getallen
    try:
        juist = Fraction(antwoord)
        rij += [juist * f for f in (10, 100, 1000, Fraction(1, 10), Fraction(1, 100), Fraction(1, 1000), 2, Fraction(1, 2))]
        rij += [juist + d for d in (1, -1, 10, -10, 100, -100)]
    except (TypeError, ValueError):   # een antwoord in woorden
        pass
    return list(dict.fromkeys(t for g in rij if g >= 0 and (t := _tekst(g)) is not None))


def _tekst(getal):
    """Zoals een kind het typt, of None bij een getal met een lange staart."""
    groot = getal * 100_000
    return fmt(Decimal(groot.numerator) / 100_000) if groot.denominator == 1 else None
