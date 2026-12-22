"""Gegevens van het programma als JSON, en exact terug: een Vraag met al haar modellen, breuken en decimale getallen.

Zo kan een lopende reeks (kern/lopend.py) haar vragen bewaren zoals het kind ze zag, ook als de leerlijn of een
woordenlijst intussen veranderde. Gewone waarden blijven gewone JSON; al de rest krijgt een merk (MERK):
- "t" tuple, "s" set, "f" frozenset, "d" een dict met andere sleutels dan tekst;
- "D" Decimal, "F" Fraction;
- "c" een dataclass uit de kern ("k" = module:klasse, "v" = de velden).
Wat niet (meer) past, geeft Onleesbaar: nooit een halve vraag."""

import dataclasses
import importlib
from decimal import Decimal
from fractions import Fraction

MERK = "#"
KERN = __name__.rsplit(".", 1)[0] + "."   # alleen klassen uit de kern
_KLASSEN = {}


class Onleesbaar(Exception):
    """Deze gegevens kunnen niet bewaard worden, of niet meer gelezen."""


def pak(x):
    """x als gegevens voor json.dumps."""
    if x is None or type(x) in (bool, int, float, str):
        return x
    if type(x) is list:
        return [pak(y) for y in x]
    if type(x) is dict:
        if all(type(k) is str for k in x) and MERK not in x:
            return {k: pak(w) for k, w in x.items()}
        return {MERK: "d", "v": [[pak(k), pak(w)] for k, w in x.items()]}
    if type(x) is tuple:
        return {MERK: "t", "v": [pak(y) for y in x]}
    if type(x) in (set, frozenset):
        return {MERK: "s" if type(x) is set else "f", "v": [pak(y) for y in sorted(x, key=repr)]}
    if type(x) is Decimal:
        return {MERK: "D", "v": str(x)}
    if type(x) is Fraction:
        return {MERK: "F", "v": f"{x.numerator}/{x.denominator}"}
    t = type(x)
    if dataclasses.is_dataclass(t) and t.__module__.startswith(KERN):
        return {MERK: "c", "k": f"{t.__module__[len(KERN):]}:{t.__qualname__}",
                "v": {f.name: pak(getattr(x, f.name)) for f in dataclasses.fields(t)}}
    raise Onleesbaar(f"kan {t.__module__}.{t.__qualname__} niet bewaren")


def _klasse(naam):
    if naam not in _KLASSEN:
        module, _, klasse = naam.partition(":")
        t = getattr(importlib.import_module(KERN + module), klasse)
        if not (isinstance(t, type) and dataclasses.is_dataclass(t)):
            raise Onleesbaar(f"{naam} is geen dataclass")
        _KLASSEN[naam] = t
    return _KLASSEN[naam]


def _object(naam, velden):
    """Een dataclass met deze velden, zonder ze opnieuw te laten rekenen (__post_init__): exact wat bewaard werd."""
    t = _klasse(naam)
    x = object.__new__(t)
    over = dict(velden)
    for f in dataclasses.fields(t):
        if f.name in over:
            waarde = pak_uit(over.pop(f.name))
        elif f.default is not dataclasses.MISSING:   # een veld dat er later bij kwam
            waarde = f.default
        elif f.default_factory is not dataclasses.MISSING:
            waarde = f.default_factory()
        else:
            raise Onleesbaar(f"{naam} mist {f.name}")
        object.__setattr__(x, f.name, waarde)
    if over:
        raise Onleesbaar(f"{naam} kent {', '.join(over)} niet meer")
    return x


def pak_uit(x):
    """Terug van pak(). Past het niet (meer): Onleesbaar."""
    try:
        if isinstance(x, list):
            return [pak_uit(y) for y in x]
        if not isinstance(x, dict):
            return x
        merk = x.get(MERK)
        if merk is None:
            return {k: pak_uit(w) for k, w in x.items()}
        v = x["v"]
        if merk == "c":
            return _object(x["k"], v)
        if merk == "d":
            return {pak_uit(k): pak_uit(w) for k, w in v}
        if merk in "tsf":
            return {"t": tuple, "s": set, "f": frozenset}[merk](pak_uit(y) for y in v)
        return {"D": Decimal, "F": Fraction}[merk](v)
    except Onleesbaar:
        raise
    except Exception as e:  # noqa: BLE001 (vreemde of oude gegevens: altijd dezelfde fout)
        raise Onleesbaar(str(e)) from e
