"""Kijk en Probeer bij leerstof zonder regel (werk/leerstof.md, vorm E): kijken, bedekken, zelf zeggen, nakijken.

Een les toont een rijtje van 4 dingen om te onthouden: eerst helemaal, dan met een gat. Een onderwerp geeft per ding één regel. Deze leerstof
vervaagt niet: er is geen geheugensteuntje, de herhaalvragen houden bij wat het kind nog niet kent."""

import random

from .les import Keuzeregel, Regel, Woordregel

AANTAL = 4      # met 4 keuzes eronder past er niet meer op het scherm
KOP = "Kijk goed naar deze 4 en zeg ze hardop. Bedek ze dan, en doe het zelf."


def rijtje(eerste, andere, past=lambda a, b: True, liefst=lambda x: False):
    """Het eerste ding en 3 andere, elke keer dezelfde bij hetzelfde eerste ding. past(a, b): mogen die twee samen in een rijtje? liefst =
    wat voorgaat. Een lege lijst: er zijn er te weinig, neem een ander."""
    uit, rng, andere = [eerste], random.Random(repr(eerste)), [x for x in andere if x != eerste]
    rng.shuffle(andere)
    for x in sorted(andere, key=lambda x: not liefst(x)):
        if len(uit) < AANTAL and all(past(x, y) for y in uit):
            uit.append(x)
    rng.shuffle(uit)
    return uit if len(uit) == AANTAL else []


def _met(klas, voor, gat, na, uitleg, hint, *rest):
    return klas(voor + gat + na, uitleg, (len(voor), len(voor) + len(gat)), hint, *rest)


def typen(voor, gat, na, uitleg, hint, ook=()):
    return _met(Woordregel, voor, gat, na, uitleg, hint, tuple(ook))


def kiezen(delen):
    """[(wat er vooraan staat, wat erbij hoort, uitleg)]: het kind kiest bij elk ding uit alles wat in het rijtje staat."""
    keuzes = tuple(sorted((d[1] for d in delen), key=str.lower))
    return [_met(Keuzeregel, voor, gat, "", uitleg, uitleg, keuzes) for voor, gat, uitleg in delen]


def les(regels):
    return [Regel(KOP), *regels] if regels else []
