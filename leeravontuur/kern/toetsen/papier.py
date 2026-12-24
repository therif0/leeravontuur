"""Een gepubliceerde toets op papier (werk/afdrukken.md, fase 4): precies dezelfde vragen, nummers en punten als op het scherm, dus een klas
kan half op papier werken en 1 verbetersleutel volstaat. Zonder HTML: dat maakt papier/."""

from dataclasses import dataclass
from itertools import groupby

from .. import blad as B
from .. import bladvorm as BV
from . import matrijs as M
from . import publicatie as PB
from . import recept

ZONDER_HANDTEKENING = ("overhoring",)


@dataclass(frozen=True)
class Deel:
    groepen: tuple           # blad.Groep's

    @property
    def items(self):
        return [i for g in self.groepen for i in g.items]

    @property
    def punten(self):
        return sum(i.punten for i in self.items)


@dataclass(frozen=True)
class Papier:
    id: str
    titel: str
    leerjaar: str
    minuten: int | None
    delen: tuple
    handtekening: bool       # een lijn voor een ouder

    @property
    def punten(self):
        return sum(d.punten for d in self.delen)


def maak(publicatie):
    """De toets als Papier. BladFout als er een vraag bij is die niet op papier kan: nooit stil weglaten, dan klopt het totaal niet."""
    toets, nr, delen = publicatie.toets, 1, []
    niet = [n for n, (_, v) in toets.vragen if not BV.vorm(v)]
    if niet:
        raise B.BladFout(f"{'Vraag' if len(niet) == 1 else 'De vragen'} {M.opsomming(niet)} {'kan' if len(niet) == 1 else 'kunnen'} niet op papier. "
                         "Maak een kopie van de toets en neem daar andere vragen.")
    for stukken in recept.delen(toets):
        groepen = []
        gemengd = toets.matrijs.volgorde == M.GEMENGD   # dan staat dezelfde opdracht van 2 onderwerpen na elkaar ook maar 1 keer
        for _, rij in groupby(stukken, lambda s: gemengd or s.regel):
            vragen = [(toets.matrijs.regels[s.regel], v) for s in rij for v in s.vragen]
            waar = {id(v): (nr + i, regel) for i, (regel, v) in enumerate(vragen)}
            nr += len(vragen)
            items = [(opdracht, B.Item(waar[id(v)][0], v, vorm, B.stappen(waar[id(v)][1], v), waar[id(v)][1].punten))
                     for opdracht, groep in B.groepeer([v for _, v in vragen]) for v, vorm in groep]
            items.sort(key=lambda x: x[1].nr)           # de nummers lopen altijd op
            groepen += [B.Groep("", opdracht, tuple(i for _, i in groep))
                        for (opdracht, _), groep in groupby(items, lambda x: (x[0], x[1].vorm.soort))]
        delen.append(Deel(tuple(groepen)))
    m = toets.matrijs
    return Papier(publicatie.id, PB.naam(publicatie), m.leerjaar, m.limiet, tuple(delen), m.soort not in ZONDER_HANDTEKENING)
