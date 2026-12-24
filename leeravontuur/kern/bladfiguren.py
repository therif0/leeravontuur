"""Beelden die op het scherm uit tekens bestaan (een figuur, een Venndiagram, turven, stippen), als model voor een tekening op papier
(werk/afdrukken.md, fase 2c). voor(v) leidt ze af uit de vraag; papier/tekenen.py tekent ze."""

from dataclasses import dataclass

from .modellen import Diagram
from .wiskunde.data import TREKKEN
from .wiskunde.figuren import EVENWIJDIG, GEEN, LOODRECHT


@dataclass(frozen=True)
class Lijnfiguur:
    """Rechte lijnen: ((x1, y1), (x2, y2)) in mm, y naar onder."""
    lijnen: tuple


@dataclass(frozen=True)
class Venn:
    a: str
    b: str


@dataclass(frozen=True)
class Turven:
    rijen: tuple           # (naam, aantal)


@dataclass(frozen=True)
class Stippen:
    plaatsen: tuple        # (rij, kolom)


def _veelhoek(*punten):
    return Lijnfiguur(tuple(zip(punten, punten[1:] + punten[:1])))


# net zoveel tekeningen per figuur als TEKENINGEN en LIJNEN in wiskunde/figuren.py, maar met echte verhoudingen: het kind mag meten
FIGUREN = {
    "vierkant": [_veelhoek((0, 0), (30, 0), (30, 30), (0, 30)), _veelhoek((0, 0), (24, 0), (24, 24), (0, 24))],
    "rechthoek": [_veelhoek((0, 0), (44, 0), (44, 22), (0, 22)), _veelhoek((0, 0), (20, 0), (20, 34), (0, 34)), _veelhoek((0, 0), (48, 0), (48, 14), (0, 14))],
    "rechthoekige driehoek": [_veelhoek((0, 0), (0, 30), (40, 30)), _veelhoek((24, 0), (24, 32), (0, 32))],
    "gelijkbenige driehoek": [_veelhoek((12, 0), (24, 34), (0, 34)), _veelhoek((23, 0), (46, 16), (0, 16))],
    "parallellogram": [_veelhoek((12, 0), (48, 0), (36, 24), (0, 24)), _veelhoek((0, 0), (36, 0), (46, 22), (10, 22))],
    "trapezium": [_veelhoek((10, 0), (36, 0), (46, 24), (0, 24)), _veelhoek((0, 0), (22, 0), (44, 24), (0, 24))],
    "ruit": [_veelhoek((13, 0), (26, 19), (13, 38), (0, 19)), _veelhoek((24, 0), (48, 15), (24, 30), (0, 15))],
    "vijfhoek": [_veelhoek((20, 0), (40, 14), (40, 36), (0, 36), (0, 14))],
    "zeshoek": [_veelhoek((11, 0), (33, 0), (44, 19), (33, 38), (11, 38), (0, 19))],
}
LIJNEN = {
    EVENWIJDIG: [Lijnfiguur((((0, 0), (44, 0)), ((0, 16), (44, 16)))), Lijnfiguur((((0, 0), (0, 30)), ((18, 0), (18, 30)))),
                 Lijnfiguur((((0, 28), (22, 0)), ((18, 28), (40, 0))))],
    LOODRECHT: [Lijnfiguur((((0, 18), (44, 18)), ((22, 0), (22, 32)))), Lijnfiguur((((0, 0), (0, 28)), ((0, 28), (36, 28)))),
                Lijnfiguur((((0, 0), (40, 0)), ((32, 0), (32, 26))))],
    GEEN: [Lijnfiguur((((0, 28), (20, 0)), ((0, 28), (44, 28)))), Lijnfiguur((((0, 0), (22, 28)), ((0, 28), (44, 28)))),
           Lijnfiguur((((0, 0), (0, 30)), ((0, 24), (24, 0))))],
}
VAKJE = 9          # een vakje van een ontvouwing


def _ontvouwing(vakjes):
    """Alleen de vakjes van de ontvouwing, met de vouwlijnen; de rand die 2 vakjes delen, staat er 1 keer."""
    hoeken = ((0, 0), (0, 1), (1, 1), (1, 0))
    randen = {frozenset(((k + a) * VAKJE, (r + b) * VAKJE) for b, a in paar) for r, k in vakjes for paar in zip(hoeken, hoeken[1:] + hoeken[:1])}
    return Lijnfiguur(tuple(sorted(tuple(sorted(rand)) for rand in randen)))


def voor(v):
    """Het beeld bij deze vraag, of None als ze er zo geen heeft."""
    d, soort = v.data, v.data.get("soort")
    if getattr(v.model, "stippen", None):
        return Stippen(tuple(v.model.stippen))
    if soort == "ontvouwing":
        return _ontvouwing(v.model.vast)
    if soort in ("benoemen", "lijnen") and v.vaardigheid == "wiskunde.meetkunde.figuren":
        return (FIGUREN if soort == "benoemen" else LIJNEN)[v.antwoord][int(v.sleutel.rsplit("_", 1)[1])]
    if soort in ("staaf", "lijn") and v.vaardigheid == "wiskunde.data.grafieken":
        return Diagram(soort, d["labels"], d["waarden"], d["stap"])
    if soort == "venn":
        return Venn(d["a"], d["b"])
    if soort == "experiment":
        return Turven((("rode", d["rood"]), ("blauwe", TREKKEN - d["rood"])))
    return None
