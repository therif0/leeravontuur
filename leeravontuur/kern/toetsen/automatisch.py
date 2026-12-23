"""Een toets vanzelf samenstellen: de leraar geeft een vak en een duur, het programma kiest de onderwerpen en hun aantallen.

- Alleen wat geoefend is, en nooit wat bij Nog niet geleerd staat. Voor meer kinderen: wat minstens 3 op de 4 oefenden.
- Ongeveer de helft waar ze mee bezig zijn, een kwart om fris te houden en een kwart dat ze beheersen (reeks.stand).
- Elk onderwerp krijgt genoeg vragen om er iets over te weten, dus een overhoring heeft er weinig en een examen meer (`hoogstens`).
- De toets past in de tijd, met de tijdslimiet erbij, en volgens het tempo van deze kinderen.
Oefenden de kinderen nog niets, of zijn er geen gekozen, dan kiest het programma uit de leerstof van het leerjaar.

Hetzelfde ontwerp geeft altijd hetzelfde voorstel; de leraar kan alles veranderen. In de toets zelf staat niets over een kind."""

import random
from collections import Counter, namedtuple
from fractions import Fraction

from .. import reeks
from ..herhaling import BEHEERST, BEZIG
from . import controles as C
from . import matrijs as M
from . import raming as R
from .voorstel import zoveel

MEESTE = Fraction(3, 4)                                  # zoveel van de kinderen moeten een onderwerp geoefend hebben
PATROON = (BEZIG, reeks.FRIS, BEZIG, BEHEERST)           # in die volgorde kiezen we: de helft, een kwart, een kwart
DUUR = {"overhoring": 10, "toets": 30, "examen": 60}     # minuten: wat klaarstaat
MEEST_ONDERWERPEN = {"overhoring": 2, "toets": 5, "examen": 8}
KORTST, LANGST = 5, 120

Keuze = namedtuple("Keuze", "regels geoefend")           # geoefend = False: uit de leerstof van het leerjaar


def kies(opslag, kinderen, stof, soort, leerjaar, minuten, zaad=0):
    """stof = [Regel] van het gekozen vak in dit leerjaar. Een Keuze met de regels, in de volgorde van stof."""
    stof = [r for r in stof if r.maat or not M.is_maten(r)]     # alle maten door elkaar: die zitten er al apart in
    groepen = _per_stand(opslag, kinderen, stof)
    geoefend = any(groepen.values())
    rij = _door_elkaar(groepen) if geoefend else _domein_per_domein(stof, zaad)
    weet = [C.kind_van(opslag, k, rij) for k in kinderen]

    def duur(r):
        return R.van_regel(r, leerjaar, weet)

    mag = minuten / R.EXTRA if M.SOORTEN[soort].limiet else Fraction(minuten)
    kan = {r: k for r in rij if (k := zoveel(r, leerjaar, 1 if M.is_tekst(r) else M.AANWIJZING_VANAF)).totaal}
    if kan and not any(duur(k) <= mag for k in kan.values()):       # niets past: dan wat het minst lang duurt
        kan = dict([min(kan.items(), key=lambda x: duur(x[1]))])
        mag = duur(*kan.values())
    gekozen, over, (onderwerpen, plaats) = {}, mag, hoogstens(soort, minuten)
    for r, k in kan.items():
        if len(gekozen) < onderwerpen and duur(k) <= over and _vragen(k, leerjaar) <= plaats:
            gekozen[r], over, plaats = k, over - duur(k), plaats - _vragen(k, leerjaar)
    _vul_aan(gekozen, leerjaar, over, plaats, duur)
    return Keuze(tuple(gekozen[r] for r in stof if r in gekozen), geoefend)


def hoogstens(soort, minuten):
    """(onderwerpen, vragen) in dit soort toets; duurt ze langer dan gewoon, dan naar verhouding meer."""
    keer = max(1, Fraction(minuten, DUUR[soort]))
    return int(MEEST_ONDERWERPEN[soort] * keer), int(M.SOORTEN[soort].meest * keer)


def _vragen(regel, leerjaar):
    return round(M.vragen_per_tekst(regel, leerjaar, M.NORMAAL)[2]) if M.is_tekst(regel) else regel.totaal


def _per_stand(opslag, kinderen, stof):
    """{stand: [Regel]}, het langst geleden eerst; bij *bezig* net wat ze laatst oefenden."""
    niet = {menu for k in kinderen for menu in opslag.instellingen_van(k.id).niet_geleerd}
    uit = {BEZIG: [], reeks.FRIS: [], BEHEERST: []}
    for r in stof:
        standen = [st for k in kinderen if r.menu not in niet and (st := stand_van(opslag, k, r))]
        if standen and len(standen) >= MEESTE * len(kinderen):
            aantal = Counter(st for st, _ in standen)
            uit[max(uit, key=lambda st: aantal[st])].append((min(dagen for _, dagen in standen), r))
    return {st: [r for _, r in sorted(rij, key=lambda x: x[0], reverse=st != BEZIG)] for st, rij in uit.items()}


def stand_van(opslag, kind, regel):
    """reeks.stand van dit onderwerp; bij Eenheden omzetten van deze ene maat."""
    return reeks.stand(opslag, kind.id, regel.vaardigheid,
                       telt=(lambda a: M.maat_van(a["sleutel"]) == regel.maat) if regel.maat else None)


def _door_elkaar(groepen):
    """Alle onderwerpen, volgens PATROON; is een groep op, dan schuiven de andere op."""
    groepen, uit = {st: list(rij) for st, rij in groepen.items()}, []
    while any(groepen.values()):
        for st in PATROON:
            if groepen[st]:
                uit.append(groepen[st].pop(0))
    return uit


def _domein_per_domein(stof, zaad):
    """Door elkaar geschud, en telkens een ander domein."""
    rng, per = random.Random(f"{zaad}:automatisch"), {}
    for r in stof:
        per.setdefault(r.domein, []).append(r)
    rijen = [rng.sample(rij, len(rij)) for rij in per.values()]
    rng.shuffle(rijen)
    return [rij[i] for i in range(max(map(len, rijen), default=0)) for rij in rijen if i < len(rij)]


def _vul_aan(gekozen, leerjaar, over, plaats, duur):
    """Wat er nog aan tijd en plaats over is: om beurten een vraag erbij, tot een onderwerp genoeg vragen heeft voor een oordeel."""
    open_ = [r for r in gekozen if not M.is_tekst(r)]
    while open_:
        for r in list(open_):
            nu = gekozen[r]
            meer = zoveel(r, leerjaar, nu.totaal + 1)
            erbij = duur(meer) - duur(nu)
            if meer.totaal > nu.totaal and meer.totaal <= M.OORDEEL_VANAF and erbij <= over and plaats:
                gekozen[r], over, plaats = meer, over - erbij, plaats - 1
            else:
                open_.remove(r)
