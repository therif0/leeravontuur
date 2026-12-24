"""De matrijs: per onderwerp hoeveel vragen, op welk niveau en voor hoeveel punten. En wat elk onderwerp kan geven.

De kern kent het leerplan niet: wie dit aanroept, geeft bij elk onderwerp zijn menu-id en zijn domein mee (Regel)."""

from collections import namedtuple
from dataclasses import dataclass, replace
from fractions import Fraction
from functools import lru_cache
from itertools import chain, combinations, count
import random

from .. import catalogus, leerjaren
from ..frans import taalniveau
from ..onderwerp import ONDERWERPEN
from ..wiskunde import eenheden as E
from . import afdruk

MAKKELIJK, NORMAAL = 0, 1          # plaats in leerjaren.NIVEAUS
AANWIJZING_VANAF, OORDEEL_VANAF = 5, 10
TEKST_TELT = 5                     # één tekst telt voor hoogstens zoveel vragen mee in het oordeel
GEEN, AANWIJZING, OORDEEL = "geen oordeel", "aanwijzing", "oordeel"
PROEF = 60                         # zoveel vragen bekijken we om een onderwerp te kennen (Kenmerk)
MEERKEUZE = ("meerkeuze", "keuze", "leestekst")   # kiezen in plaats van typen

Soort = namedtuple("Soort", "id naam vragen meest delen limiet")
SOORTEN = {s.id: s for s in (
    #     id            naam          vragen meest delen limiet
    Soort("overhoring", "Overhoring", 10, 10, 1, False),
    Soort("toets", "Toets", 20, 30, 1, True),
    Soort("examen", "Examen", 40, 40, 2, True))}

Kenmerk = namedtuple("Kenmerk", "sleutel afdruk vraag")


GEMENGD, PER_ONDERWERP = "gemengd", "onderwerp"
VOLGORDES = ("", GEMENGD, PER_ONDERWERP)


class MatrijsFout(ValueError):
    """Deze regel kan niet: het onderwerp doet niet mee, of dit niveau bestaat er niet."""


@dataclass(frozen=True)
class Regel:
    """Eén onderwerp in de matrijs. aantal = ((niveau, hoeveel), ...); bij een leestekst telt hoeveel de teksten."""
    vaardigheid: str
    aantal: tuple = ()
    punten: int = 1       # per vraag
    maat: str = ""        # alleen bij Eenheden omzetten: "lengte", "massa" ... ("" = door elkaar)
    menu: str = ""        # het vaste id in het leerplan (nodig voor Nog niet geleerd)
    domein: str = ""      # een examen oordeelt per domein

    @property
    def totaal(self):
        return sum(n for _, n in self.aantal)


@dataclass(frozen=True)
class Matrijs:
    titel: str
    soort: str
    leerjaar: str
    regels: tuple = ()
    limiet: int | None = None   # minuten, None = zonder
    delen: int = 1
    volgorde: str = ""          # GEMENGD, PER_ONDERWERP, of "" bij een toets van vóór 1.48.0

    def __post_init__(self):
        if self.soort not in SOORTEN or self.leerjaar not in leerjaren.LEERJAREN:
            raise MatrijsFout(f"{self.soort} voor leerjaar {self.leerjaar} bestaat niet")
        if self.volgorde not in VOLGORDES:
            raise MatrijsFout(f"de volgorde {self.volgorde} bestaat niet")


def kijk_na(matrijs):
    """MatrijsFout als een regel vraagt wat er niet is. Alleen bij een nieuwe toets: bij een recept tellen de vragen."""
    if len({(r.vaardigheid, r.maat) for r in matrijs.regels}) < len(matrijs.regels):
        raise MatrijsFout("Een onderwerp staat maar één keer in de matrijs")
    for r in matrijs.regels:
        kan = niveaus(r, matrijs.leerjaar)
        for niveau, n in r.aantal:
            if n < 0 or n and niveau not in kan:
                raise MatrijsFout(f"{naam(r)} heeft geen niveau {niveau} in leerjaar {matrijs.leerjaar}")


# ---- het onderwerp van een regel -----------------------------------------------------------------------

def opsomming(stukken):
    """["a", "b", "c"] -> "a, b en c"."""
    rij = [str(s) for s in stukken]
    return " en ".join([", ".join(rij[:-1]), rij[-1]] if rij[1:] else rij)


def naam(regel):
    return regel.maat.capitalize() if regel.maat else catalogus.naam(regel.vaardigheid)


def is_maten(regel):
    return regel.vaardigheid == E.OMZETTEN.id


def is_tekst(regel):
    """Een onderwerp waar een tekst altijd met al zijn vragen komt (Teksten lezen, Korte teksten, Taaldossier)."""
    return bool(getattr(ONDERWERPEN.get(regel.vaardigheid), "hele_tekst", False))


def doet_mee(regel):
    o = ONDERWERPEN.get(regel.vaardigheid)
    return is_maten(regel) or bool(o and o.in_toets)


def _maten(regel, jaar):
    """De eenheden van deze maat in dit leerjaar."""
    alle = E.eenheden_voor(jaar)
    return [u for u in E.EENHEDEN[regel.maat] if u in alle] if regel.maat else alle


def onderwerp(regel, jaar):
    """Het onderwerp dat deze vragen nakijkt."""
    return E.Maten(_maten(regel, jaar)) if is_maten(regel) else ONDERWERPEN[regel.vaardigheid]


def maat_van(sleutel):
    """Bij welke maat hoort deze omzetting? (l en dl: inhoud, ook al staan ze ook bij volume)"""
    van = (E.onderwerp_van_sleutel(sleutel) or "").split(">")[0]
    return next((m for m, eenheden in E.EENHEDEN.items() if van in eenheden), None)


def leerstof(regel, jaar):
    """Wat het kind in dit leerjaar bij dit onderwerp leert (om te vergelijken), of None als het er niet bestaat."""
    if not is_maten(regel):
        return ONDERWERPEN[regel.vaardigheid].parameters(jaar)
    if regel.maat and regel.maat not in E.leerlijnen.parameters(regel.vaardigheid, jaar)["soorten"]:
        return None
    return E.leerlijnen.parameters(regel.vaardigheid, jaar), _maten(regel, jaar)


def niveaus(regel, leerjaar):
    """De niveaus die voor dit onderwerp echt bestaan in dit leerjaar. Een niveau met precies dezelfde leerstof als het
    niveau ernaast is geen ander niveau, behalve bij Frans: daar verandert de taal van de vraag mee."""
    kaal = replace(regel, aantal=(), punten=1, menu="", domein="")
    return _niveaus(kaal, leerjaar)


@lru_cache(maxsize=None)
def _niveaus(regel, leerjaar):
    if not doet_mee(regel):
        return ()
    jaren = [leerjaren.leerjaar_voor_niveau(leerjaar, i) for i in range(len(leerjaren.NIVEAUS))]
    stof = [leerstof(regel, j) for j in jaren]
    uit = []
    for i, (j, s) in enumerate(zip(jaren, stof)):
        if s is None or i != NORMAAL and j == leerjaar:
            continue
        ernaast = stof[i + 1] if i < NORMAAL else stof[i - 1] if i > NORMAAL else None
        if s == ernaast and not _andere_taal(regel, leerjaar, i):
            continue
        uit.append(i)
    return tuple(uit)


def _andere_taal(regel, leerjaar, niveau):
    """Staat de vraag op dit niveau in een andere taal dan op het niveau ernaast (Frans)?"""
    ernaast = niveau + 1 if niveau < NORMAAL else niveau - 1
    return (not is_maten(regel) and taalniveau.taal_van(niveau) != taalniveau.taal_van(ernaast)
            and any(k.vraag.talen for k in kenmerken(regel, leerjaar, niveau)))


# ---- vragen maken uit een startgetal --------------------------------------------------------------------

def maak(regel, leerjaar, niveau, zaad):
    """Eén losse vraag. Hetzelfde startgetal geeft altijd dezelfde vraag."""
    jaar, rng = leerjaren.leerjaar_voor_niveau(leerjaar, niveau), random.Random(zaad)
    if is_maten(regel):
        return E.als_vraag(E.maak_vraag(_maten(regel, jaar), jaar, cat=regel.maat or None, rng=rng), jaar)
    return taalniveau.pas_toe(ONDERWERPEN[regel.vaardigheid].maak(jaar, rng=rng), niveau)


def teksten(regel, leerjaar, niveau):
    """[(tekst-id, reeks)] waaruit een toets kan kiezen; reeks = "vragen" of "vragen_b"."""
    o = ONDERWERPEN[regel.vaardigheid]
    alle = o.teksten_voor(o.parameters(leerjaren.leerjaar_voor_niveau(leerjaar, niveau)))
    return [(t["id"], r) for t in alle for r in ("vragen", "vragen_b") if t.get(r)]


def maak_tekst(regel, leerjaar, niveau, zaad, tekst, reeks):
    """Een tekst met al zijn vragen, of [] als die tekst niet (meer) bestaat."""
    o = ONDERWERPEN[regel.vaardigheid]
    t = o.zoek_tekst(tekst)
    if not t or not t.get(reeks):
        return []
    vragen = o.vragen_van(t, t[reeks], random.Random(zaad), leerjaren.leerjaar_voor_niveau(leerjaar, niveau))
    return [taalniveau.pas_toe(v, niveau) for v in vragen]


@lru_cache(maxsize=None)
def _kenmerken(vaardigheid, maat, leerjaar, niveau):
    return tuple(_kenmerk(Regel(vaardigheid, maat=maat), leerjaar, niveau, z) for z in range(PROEF))


def _kenmerk(regel, leerjaar, niveau, zaad):
    v = maak(regel, leerjaar, niveau, zaad)
    return Kenmerk(v.sleutel, afdruk.van_vraag(v), v)


def kenmerken(regel, leerjaar, niveau):
    """Een vaste proef van PROEF vragen: genoeg om de duur en de soorten invoer van een onderwerp te kennen."""
    return _kenmerken(regel.vaardigheid, regel.maat, leerjaar, niveau)


def is_meerkeuze(v):
    return v.invoer in MEERKEUZE


def heeft_getypt(regel, leerjaar, niveau):
    return not is_tekst(regel) and any(not is_meerkeuze(k.vraag) for k in kenmerken(regel, leerjaar, niveau))


def tekort(regel, leerjaar, keer=1):
    """Hoeveel verschillende vragen (of teksten) er zijn, als dat te weinig is voor `keer` toetsen met deze regel zonder
    herhaling. Genoeg = None. Niveaus delen soms vragen: elke groep niveaus moet er samen genoeg hebben."""
    nodig = [(n, keer * hoeveel) for n, hoeveel in regel.aantal if hoeveel]
    som = sum(h for _, h in nodig)
    pot = {n: set(verschillend(regel, leerjaar, n, som)) for n, _ in nodig}
    for k in range(1, len(nodig) + 1):
        for groep in combinations(nodig, k):
            samen = len(set().union(*(pot[n] for n, _ in groep)))
            if samen < sum(h for _, h in groep):
                return samen
    return None


def verschillend(regel, leerjaar, niveau, genoeg):
    """{sleutel: zaad} van minstens `genoeg` verschillende vragen, of van alle als er minder zijn (bij een tekst: zonder
    zaad)."""
    return _verschillend(regel.vaardigheid, regel.maat, leerjaar, niveau, genoeg)


@lru_cache(maxsize=None)
def _verschillend(vaardigheid, maat, leerjaar, niveau, genoeg):
    """Lang niets nieuws = dat zijn ze allemaal."""
    r = Regel(vaardigheid, maat=maat)
    if is_tekst(r):
        return dict.fromkeys(t for t, _ in teksten(r, leerjaar, niveau))
    uit, gezien, droog = {}, set(), 0
    proef = chain(kenmerken(r, leerjaar, niveau), (_kenmerk(r, leerjaar, niveau, z) for z in count(PROEF)))
    for zaad, k in enumerate(proef):
        if len(uit) >= genoeg or droog >= PROEF + 8 * len(uit):
            return uit
        if k.sleutel in uit or k.afdruk in gezien:
            droog += 1
        else:
            uit[k.sleutel] = zaad
            gezien.add(k.afdruk)
            droog = 0


def vragen_per_tekst(regel, leerjaar, niveau):
    """(minst, meest, gemiddeld) vragen die bij één tekst horen, voor naast de keuze van de leraar."""
    n = [len(maak_tekst(regel, leerjaar, niveau, 0, *t)) for t in teksten(regel, leerjaar, niveau)]
    return min(n), max(n), Fraction(sum(n), len(n))


def een_op_vier(n):
    """Zoveel van de n vragen zijn best Makkelijk."""
    return (n + 2) // 4


# ---- hoeveel zegt het resultaat? ----------------------------------------------------------------------------

def oordeel(los, per_tekst=()):
    """Wat zoveel vragen over een onderwerp (of een domein) zeggen. los = het aantal losse vragen, per_tekst = van elke
    tekst het aantal vragen. Eén tekst telt voor hoogstens TEKST_TELT: wie die niet begrijpt, mist alles samen."""
    n = los + sum(min(TEKST_TELT, t) for t in per_tekst)
    return OORDEEL if n >= OORDEEL_VANAF else AANWIJZING if n >= AANWIJZING_VANAF else GEEN
