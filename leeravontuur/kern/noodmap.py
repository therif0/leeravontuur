"""De noodmap (werk/afdrukken.md, fase 5): bladen voor 5 dagen, op voorhand gemaakt voor als de computers uitvallen.

Elk blad is een gewoon blad (blad.py) met zijn eigen code. De kern kent het leerplan niet: wie dit aanroept, geeft de Stof mee."""

import json
import random
from dataclasses import dataclass

from . import blad as B
from . import leerjaren
from .toetsen import matrijs as M

DAGEN = (1, 2, 3, 4, 5)
FRANS, FRANS_DAGEN = "frans", (2, 4)
FRANS_VANAF = "5"          # daarvoor staat Frans uit, tot de leraar het aanvinkt
TEKST_DAG = 3              # een vak van 5 dagen: hier een leestekst, want op een gemengd blad staat er nooit een
PER_BLAD = B.MEEST_BRONNEN
AANTAL = B.GEWOON
PROBEER = 15               # zoveel keer een ander startgetal, om geen vraag van een vorige dag te krijgen
SLEUTEL = "noodmap:"       # de keuzes per leerjaar in `algemeen`


@dataclass(frozen=True)
class Stof:
    """Een domein van het leerplan."""
    vak: str
    vaknaam: str
    id: str
    naam: str
    bron: B.Bron
    teksten: tuple = ()      # de onderwerpen (Bron) die enkel uit leesteksten bestaan


@dataclass(frozen=True)
class NoodBlad:
    dag: int
    vaknaam: str
    wat: str                 # de domeinen, in woorden
    blad: B.Blad


@dataclass(frozen=True)
class Keuzes:
    """Wat de leraar koos voor dit leerjaar. uit = de domeinen die de klas nog niet leerde: een nieuw domein staat dus aan."""
    uit: tuple = ()
    niveau: int = M.NORMAAL
    groot: bool = False
    gemaakt: str = ""


def stof_van(stof, leerjaar):
    """De domeinen die in dit leerjaar op papier kunnen."""
    return [s for s in stof if B.kan(s.bron, leerjaar)]


def leerjaren_van(stof):
    return [j for j in leerjaren.LEERJAREN if any(B.kan(s.bron, j) for s in stof)]


# ---- de keuzes ------------------------------------------------------------------------------------------------------

def keuzes(opslag, leerjaar, stof):
    """De bewaarde Keuzes, of de gewone. Wat niet te lezen is, telt niet."""
    try:
        d = json.loads(opslag.algemeen(SLEUTEL + leerjaar) or "null")
        niveau = int(d["niveau"])
        return Keuzes(tuple(str(x) for x in d["uit"]), niveau if 0 <= niveau < len(leerjaren.NIVEAUS) else M.NORMAAL, bool(d["groot"]), str(d["gemaakt"]))
    except (ValueError, KeyError, TypeError):
        voor_frans = leerjaren.LEERJAREN.index(leerjaar) < leerjaren.LEERJAREN.index(FRANS_VANAF)
        return Keuzes(tuple(s.id for s in stof if s.vak == FRANS) if voor_frans else ())


def bewaar(opslag, leerjaar, k):
    opslag.zet_algemeen(SLEUTEL + leerjaar, json.dumps(vars(k)))


# ---- maken -------------------------------------------------------------------------------------------------------------

def maak(stof, leerjaar, k, zaad=None):
    """De NoodBladen, dag per dag. Geen vraag staat er 2 keer in, tenzij er te weinig verschillende zijn. BladFout als er niets kan."""
    rng, gehad = random.Random(zaad), set()
    aan = [s for s in stof_van(stof, leerjaar) if s.id not in k.uit]
    vakken = list(dict.fromkeys(s.vak for s in aan))
    per_vak = {v: _dagen([s for s in aan if s.vak == v], FRANS_DAGEN if v == FRANS else DAGEN, leerjaar, k.niveau, rng) for v in vakken}
    uit = []
    for dag in DAGEN:
        for v in vakken:
            if dag in per_vak[v]:
                deel, bronnen = per_vak[v][dag]
                blad = _nieuw(B.Keuze(bronnen, leerjaar, k.niveau, AANTAL), rng, gehad)
                gehad |= _vragen(blad)
                uit.append(NoodBlad(dag, deel[0].vaknaam, " · ".join(s.naam for s in deel), blad))
    if not uit:
        raise B.BladFout("Kies minstens één domein.")
    return tuple(uit)


def _dagen(stof, dagen, leerjaar, niveau, rng):
    """{dag: ([Stof], bronnen)}: om beurten andere domeinen, zodat alles aan bod komt voor er iets terugkomt."""
    beurt, uit = list(stof), {}
    rng.shuffle(beurt)
    for dag in dagen:
        teksten = [(s, t) for s in stof for t in s.teksten if B.kan(t, leerjaar, niveau)] if len(dagen) == len(DAGEN) and dag == TEKST_DAG else []
        if teksten:
            s, t = rng.choice(teksten)
            uit[dag] = [s], (t,)
            continue
        deel, beurt = beurt[:PER_BLAD], beurt[PER_BLAD:] + beurt[:PER_BLAD]
        uit[dag] = deel, tuple(s.bron for s in deel)
    return uit


def _vragen(blad):
    return {i.vraag.sleutel for g in blad.groepen for i in g.items}


def _nieuw(keuze, rng, gehad):
    """Het blad met de minste vragen van een vorige dag; meestal is dat er meteen een zonder."""
    beste = None
    for _ in range(PROBEER):
        blad = B.maak(B.replace(keuze, zaad=B.nieuw_zaad(rng)))
        dubbel = len(_vragen(blad) & gehad)
        if beste is None or dubbel < beste[0]:
            beste = dubbel, blad
        if not dubbel:
            break
    return beste[1]
