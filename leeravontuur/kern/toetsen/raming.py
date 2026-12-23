"""Hoe lang duurt een toets? Eerst een vaste waarde per soort vraag; heeft een kind genoeg eigen tijden, dan die.

De vaste waarden zijn schattingen (werk/toetsen.md, "Hoe lang duurt een vraag?"); de nakijkronde (E10) meet ze na."""

import math
from fractions import Fraction
from statistics import median

from ..onderwerp import ONDERWERPEN
from . import matrijs as M

KORT, GEWOON, MET_KLAD, LANG = Fraction(1, 2), Fraction(1), Fraction(2), Fraction(4)   # minuten per vraag
TEKST, PER_TEKSTVRAAG = Fraction(5), Fraction(1)
EXTRA = Fraction(5, 4)     # de tijdslimiet is een kwart langer dan de raming
AFRONDEN = 5               # op zoveel minuten, naar boven
GENOEG_TIJDEN = 10         # vanaf zoveel antwoorden telt de eigen mediaan van een kind
TRAAGSTE = Fraction(3, 4)  # een klas: de tijd waar 3 op de 4 kinderen genoeg aan hebben

PER_INVOER = {**dict.fromkeys(("meerkeuze", "keuze", "vergelijk", "janee"), KORT),
              **dict.fromkeys(("rooster", "invultabel", "tabel", "frans_tabel", "zinsdelen", "woordsoorten"), MET_KLAD),
              **dict.fromkeys(("staart", "vraagstuk", "speur"), LANG)}
PER_ONDERWERP = {"wiskunde.hoofdrekenen.tafels": KORT, "wiskunde.hoofdrekenen.plusmin": GEWOON,
                 "wiskunde.hoofdrekenen.dubbelhelft": GEWOON}   # uit het hoofd, ook al mag er klad bij


def per_vraag(v):
    """De vaste waarde voor één losse vraag, in minuten."""
    o = ONDERWERPEN.get(v.vaardigheid)
    if o is not None and o.lang:
        return LANG
    if v.vaardigheid in PER_ONDERWERP:
        return PER_ONDERWERP[v.vaardigheid]
    if v.invoer in PER_INVOER:
        return PER_INVOER[v.invoer]
    return MET_KLAD if o is not None and o.klad_voor(v) else GEWOON


def per_tekst(aantal):
    """Een tekst lezen en al zijn vragen maken."""
    return TEKST + PER_TEKSTVRAAG * aantal


def eigen_tijd(tijden_ms):
    """De mediaan van de eigen tijden van een kind in minuten, of None bij te weinig antwoorden."""
    tijden = [t for t in tijden_ms if t > 0]
    return Fraction(int(median(tijden)), 60_000) if len(tijden) >= GENOEG_TIJDEN else None


def voor_kinderen(vast, eigen):
    """De tijd per vraag voor deze kinderen: hun eigen tijd (None = de vaste waarde), bij een klas die van het traagste
    kwart. Zonder kinderen de vaste waarde."""
    rij = sorted(vast if t is None else t for t in eigen)
    return rij[math.ceil(TRAAGSTE * len(rij)) - 1] if rij else vast


def van_regel(regel, leerjaar, kinderen=()):
    """De raming van één regel van de matrijs, nog vóór er vragen zijn (uit een vaste proef van dat onderwerp)."""
    totaal = Fraction(0)
    for niveau, n in regel.aantal:
        if not n:
            continue
        if M.is_tekst(regel):
            totaal += n * per_tekst(M.vragen_per_tekst(regel, leerjaar, niveau)[2])
        else:
            proef = M.kenmerken(regel, leerjaar, niveau)
            vast = sum(per_vraag(k.vraag) for k in proef) / len(proef)
            totaal += n * voor_kinderen(vast, [k.tijden.get((regel.vaardigheid, regel.maat)) for k in kinderen])
    return totaal


def van_matrijs(matrijs, kinderen=()):
    return sum((van_regel(r, matrijs.leerjaar, kinderen) for r in matrijs.regels), Fraction(0))


def van_stuk(stuk):
    """De vaste raming van een losse vraag, of van een tekst met al zijn vragen."""
    return per_tekst(len(stuk.vragen)) if stuk.tekst else per_vraag(stuk.vragen[0])


def van_toets(toets, kinderen=()):
    """De raming van een toets met haar echte vragen."""
    totaal = Fraction(0)
    for stuk in toets.stukken:
        r = toets.matrijs.regels[stuk.regel]
        eigen = [] if stuk.tekst else [k.tijden.get((r.vaardigheid, r.maat)) for k in kinderen]
        totaal += voor_kinderen(van_stuk(stuk), eigen)
    return totaal


def tijdslimiet(raming):
    """De raming en een kwart erbij, naar boven afgerond op 5 minuten."""
    return AFRONDEN * math.ceil(raming * EXTRA / AFRONDEN)


def minuten(raming):
    """De raming zoals de leraar ze leest: hele minuten, naar boven."""
    return math.ceil(raming)
