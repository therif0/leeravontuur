"""Vaardigheidspunten, fase 1 (werk/vaardigheidspunten.md): onzichtbaar meten hoe ver een kind staat, per vaardigheid.

Zoals de rating bij schaken: elk antwoord verschuift de punten, meer als het niet verwacht was. 100 punten = 1 leerjaar:
wie 500 punten heeft, maakt ongeveer 3 op 4 vragen van het 5de juist, en de helft van die van het 6de.

- Altijd berekend uit de bewaarde antwoorden, nooit bewaard: dezelfde antwoorden geven dezelfde punten.
- Een vaardigheid begint op het leerjaar van haar eerste vraag; de eerste SNEL vragen bewegen de punten sneller.
- Meteen juist = 1, juist na een tip of een tweede kans = een half, fout = 0. De tijd telt niet mee, snelrekenen ook niet.
- Het programma doet er nog niets mee en toont ze nergens; alleen `tools/vaardigheidspunten.py` toont ze, om na te kijken
  of ze kloppen.
"""

import json
import math
from dataclasses import dataclass, field

from . import leerjaren
from .snelrekenen import MODI as SNELREKENEN

PER_JAAR = 100
DOEL = 0.75            # zoveel juist op het eigen niveau
SCHAAL = PER_JAAR / math.log10(DOEL / (1 - DOEL))   # DOEL op het eigen niveau, de helft bij een leerjaar hoger
SNEL, STAP_SNEL, STAP = 20, 40, 14
LAAGST, HOOGST = 200, 900
GENOEG = 10            # minder vragen: nog geen betrouwbaar getal
GRENZEN = (0.0, 0.6, 0.7, 0.8, 0.9, 1.01)   # groepen in klopt_het()


def van_leerjaar(leerjaar):
    """Het punt waarop iemand 3 op 4 vragen van dit leerjaar juist maakt: 3de = 300 … 2de middelbaar = 800."""
    return (leerjaren.LEERJAREN.index(leerjaar) + 3) * PER_JAAR


def verwacht(punten, leerjaar):
    """De kans (0 tot 1) dat een vraag van dit leerjaar meteen juist is."""
    return 1 / (1 + 10 ** (-(punten - van_leerjaar(leerjaar) + PER_JAAR) / SCHAAL))


def score(antwoord):
    """1 = meteen juist, 0.5 = juist met hulp (een tip of een tweede kans), 0 = fout."""
    if not antwoord["juist"]:
        return 0.0
    try:
        extra = json.loads(antwoord.get("extra") or "{}")
    except ValueError:
        extra = {}
    met_hulp = antwoord.get("hulp") or (isinstance(extra, dict) and (extra.get("tips") or
                                                                    extra.get("eerste_fout") is not None))
    return 0.5 if met_hulp else 1.0


@dataclass
class Stand:
    """De punten van één vaardigheid, met het verloop (na elke vraag)."""
    vaardigheid: str
    start: float
    verloop: list = field(default_factory=list)
    voorspeld: list = field(default_factory=list)   # [(verwacht, score)] na de eerste GENOEG vragen

    @property
    def punten(self):
        return round(self.verloop[-1] if self.verloop else self.start)

    @property
    def aantal(self):
        return len(self.verloop)

    @property
    def genoeg(self):
        return self.aantal >= GENOEG

    def erbij(self, leerjaar, behaald):
        nu = self.verloop[-1] if self.verloop else self.start
        kans = verwacht(nu, leerjaar)
        if self.genoeg:
            self.voorspeld.append((kans, behaald))
        stap = STAP_SNEL if self.aantal < SNEL else STAP
        self.verloop.append(max(LAAGST, min(HOOGST, nu + stap * (behaald - kans))))


def standen(antwoorden):
    """{vaardigheid: Stand} uit de bewaarde antwoorden van één kind, oudste eerst (opslag.antwoorden)."""
    uit = {}
    for a in antwoorden:
        if a["modus"] in SNELREKENEN or a["leerjaar"] not in leerjaren.LEERJAREN:
            continue
        s = uit.get(a["vaardigheid"])
        if s is None:
            s = uit[a["vaardigheid"]] = Stand(a["vaardigheid"], van_leerjaar(a["leerjaar"]))
        s.erbij(a["leerjaar"], score(a))
    return uit


def klopt_het(alle):
    """[(van, tot, aantal, verwacht, echt)]: hoeveel de punten voorspelden en hoeveel het echt was, per groep."""
    paren = [p for s in alle.values() for p in s.voorspeld]
    uit = []
    for van, tot in zip(GRENZEN, GRENZEN[1:]):
        groep = [p for p in paren if van <= p[0] < tot]
        if groep:
            uit.append((van, min(tot, 1.0), len(groep), sum(k for k, _ in groep) / len(groep),
                        sum(b for _, b in groep) / len(groep)))
    return uit
