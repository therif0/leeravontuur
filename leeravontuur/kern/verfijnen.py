"""Verfijnen (werk/afdrukken.md, fase 3): per onderwerp hoogstens 3 keuzes, bv. welke tafels. Een zeef, geen tweede vragenmaker: de vragen
komen van hetzelfde onderwerp en dezelfde leerlijn als altijd, en een Optie zegt van een gemaakte vraag of ze past.

Wat gekozen is (`fijn`) = per Keus de nummers van de gekozen opties; () = alles. Een keuze hoort bij het onderwerp, niet bij het papier."""

from collections.abc import Callable
from dataclasses import dataclass, replace
from decimal import Decimal
from functools import lru_cache

from .onderwerp import ONDERWERPEN
from .toetsen import matrijs as M

STEEKPROEF, MINSTENS = 400, 3      # een optie bestaat in een leerjaar als ze minstens zo vaak voorkomt in zoveel vragen


@dataclass(frozen=True)
class Optie:
    naam: str
    past: Callable
    tekst: str = ""                # het id van een leestekst


@dataclass(frozen=True)
class Keus:
    naam: str
    alles: str                     # zo heet "geen voorkeur"
    opties: tuple
    meer: tuple = ()               # je mag er meer dan één kiezen, en zo heten ze dan: ("tafel van", "tafels van")


def _soort(*soorten):
    return lambda v: v.data.get("soort") in soorten


# ---- wiskunde ------------------------------------------------------------------------------------------------------

def _tafel(t):
    return lambda v: v.data.get("tafel") == t


def _getallen(v):
    return [Decimal(v.data["a"]), Decimal(v.data["b"]), v.antwoord]


def _tot(hoogste):
    return lambda v: max(map(abs, _getallen(v))) <= hoogste


def met_brug(v):
    """Moet je bij deze som ergens over een tien, een honderd …? None bij een negatief getal: daar zegt het niets."""
    if min(_getallen(v)) < 0:
        return None
    a, b, _ = (int(x * 1000) for x in _getallen(v))         # hoogstens 3 cijfers na de komma
    while a or b:
        if v.data["op"] == "+" and a % 10 + b % 10 > 9 or v.data["op"] != "+" and a % 10 < b % 10:
            return True
        a, b = a // 10, b // 10
    return False


def _uren(stap):
    """Elk uur in de vraag en in het antwoord valt op zo'n stap (in minuten)."""
    def past(v):
        tijden = [v.data[k] for k in ("t", "begin") if k in v.data] + ([v.antwoord] if "begin" in v.data else [])
        return bool(tijden) and all(t % stap == 0 for t in tijden)
    return past


GETALLEN = Keus("Welke getallen", "met en zonder komma", (Optie("zonder komma", _soort("natuurlijk")), Optie("met komma", _soort("komma"))))
KEUZES = {
    "wiskunde.hoofdrekenen.tafels": (
        Keus("Welke tafels", "alle", tuple(Optie(str(t), _tafel(t)) for t in range(1, 13)), ("tafel van", "tafels van")),
        Keus("Maal of delen", "allebei", (Optie("maal", lambda v: not v.data["delen"]), Optie("delen", lambda v: v.data["delen"])))),
    "wiskunde.hoofdrekenen.plusmin": (
        Keus("Plus of min", "allebei", (Optie("plus", lambda v: v.data["op"] == "+"), Optie("min", lambda v: v.data["op"] != "+"))),
        Keus("Tot welk getal", "zoals in dit leerjaar", (Optie("tot 100", _tot(100)), Optie("tot 1000", _tot(1000)))),
        Keus("Met brug", "met en zonder", (Optie("zonder brug", lambda v: met_brug(v) is False), Optie("met brug", met_brug)))),
    "wiskunde.eenheden.klok": (
        Keus("Welke uren", "elke minuut", (Optie("hele uren", _uren(60)), Optie("ook halve uren", _uren(30)), Optie("ook kwartieren", _uren(15)),
                                           Optie("per 5 minuten", _uren(5)))),
        Keus("Wat doen", "alles", (Optie("aflezen", _soort("lezen")), Optie("wijzers tekenen", _soort("zetten")),
                                   Optie("in woorden", _soort("naar_woorden", "woorden_naar"))))),
    **dict.fromkeys(("wiskunde.cijferen.optellen", "wiskunde.cijferen.aftrekken", "wiskunde.cijferen.vermenigvuldigen"), (GETALLEN,)),
    "wiskunde.cijferen.delen": (
        Keus("Welke delingen", "alles door elkaar", (Optie("zonder rest", _soort("opgaand")), Optie("met rest", _soort("rest")), Optie("met komma", _soort("komma")))),),
}
# enkel kale sommen, geen verhaaltjes: als er iets gekozen is, en op een drilblad
KAAL = {"wiskunde.hoofdrekenen.tafels": _soort("tafel"), "wiskunde.hoofdrekenen.plusmin": _soort(None)}

# ---- taal en frans ---------------------------------------------------------------------------------------------------
TEKSTEN = "taal.lezen.teksten"
VERTALEN = (Keus("Vertalen", "allebei", (Optie("naar het Nederlands", _soort("lees_kies", "lees_typ")),
                                         Optie("naar het Frans", _soort("schrijf_kies", "schrijf_typ")))),)


def _teksten(regel, leerjaar, niveau):
    o, ids = ONDERWERPEN[regel.vaardigheid], dict.fromkeys(t for t, _ in M.teksten(regel, leerjaar, niveau))
    return (Keus("Welke tekst", "het programma kiest", tuple(Optie(o.zoek_tekst(i)["titel"], lambda v, i=i: v.data["tekst"] == i, i) for i in ids)),)


# ---- wat kan er? ----------------------------------------------------------------------------------------------------------

def keuzes(regel, leerjaar, niveau):
    """De Keuzes bij dit onderwerp (altijd dezelfde, ook als een optie hier niet bestaat: de code van het blad telt daarop)."""
    if regel.vaardigheid == TEKSTEN:
        return _teksten(regel, leerjaar, niveau)
    if regel.vaardigheid.startswith("frans.woordenschat.") and regel.vaardigheid != "frans.woordenschat.woordveld":
        return VERTALEN
    return KEUZES.get(regel.vaardigheid, ())


def kan_drillen(regel):
    return regel.vaardigheid in KAAL


def bestaan(regel, leerjaar, niveau):
    """Per Keus de nummers van de opties die er in dit leerjaar en op dit niveau zijn (leeg = er valt niets te kiezen)."""
    return _bestaan(replace(regel, aantal=(), punten=1, menu="", domein=""), leerjaar, niveau)


@lru_cache(maxsize=None)
def _bestaan(regel, leerjaar, niveau):
    alle = keuzes(regel, leerjaar, niveau)
    if any(o.tekst for k in alle for o in k.opties):
        return tuple(tuple(range(len(k.opties))) for k in alle)
    kaal = KAAL.get(regel.vaardigheid, lambda v: True)
    telt = {(k, i): 0 for k, keus in enumerate(alle) for i in range(len(keus.opties))}
    for zaad in range(STEEKPROEF):
        zoek = [ki for ki, n in telt.items() if n < MINSTENS]
        if not zoek:
            break
        v = M.maak(regel, leerjaar, niveau, zaad)
        for k, i in zoek if kaal(v) else ():
            telt[k, i] += bool(alle[k].opties[i].past(v))
    kan = [tuple(i for i in range(len(keus.opties)) if telt[k, i] >= MINSTENS) for k, keus in enumerate(alle)]
    return tuple(nrs if len(nrs) > 1 else () for nrs in kan)      # 1 mogelijkheid is geen keuze


def verhuis(fijn, van, naar):
    """Dezelfde keuzes in een ander leerjaar of niveau. van en naar = (regel, leerjaar, niveau). Wat daar niet bestaat, valt weg; een
    leestekst staat er misschien op een andere plaats, dus de naam telt en niet het nummer."""
    uit = []
    for oud, nieuw, kan, nrs in zip(keuzes(*van), keuzes(*naar), bestaan(*naar), fijn):
        namen = {oud.opties[i].naam for i in nrs}
        uit.append(tuple(i for i in kan if nieuw.opties[i].naam in namen))
    return tuple(uit)


# ---- toepassen ----------------------------------------------------------------------------------------------------------------

def zeef(regel, leerjaar, niveau, fijn, drillen=False):
    """past(v): hoort deze vraag op het blad? None als er niets te zeven valt."""
    if not any(fijn) and not drillen:
        return None
    kaal = KAAL.get(regel.vaardigheid, lambda v: True)
    groepen = [[k.opties[i].past for i in nrs] for k, nrs in zip(keuzes(regel, leerjaar, niveau), fijn) if nrs]
    return lambda v: kaal(v) and all(any(past(v) for past in g) for g in groepen)


def tekst(regel, leerjaar, niveau, fijn):
    """Het id van de gekozen leestekst, of ""."""
    return next((k.opties[i].tekst for k, nrs in zip(keuzes(regel, leerjaar, niveau), fijn) for i in nrs), "")


def in_woorden(regel, leerjaar, niveau, fijn):
    """"tafels van 6 en 7 · delen", of "" als alles mag."""
    return " · ".join(keus_in_woorden(k, nrs) for k, nrs in zip(keuzes(regel, leerjaar, niveau), fijn) if nrs)


def keus_in_woorden(k, nrs):
    if not nrs:
        return k.alles
    return (k.meer[len(nrs) > 1] + " " if k.meer else "") + M.opsomming(k.opties[i].naam for i in nrs)


# ---- als getal, voor de code van het blad ------------------------------------------------------------------------------------------

def _maat(k):
    return 2 ** len(k.opties) if k.meer else len(k.opties) + 1


def naar_getal(alle, fijn):
    uit = 0
    for k, nrs in zip(alle, fijn or ((),) * len(alle)):
        uit = uit * _maat(k) + (sum(2 ** i for i in nrs) if k.meer else nrs[0] + 1 if nrs else 0)
    return uit


def van_getal(alle, getal):
    """Het omgekeerde (() = alles), of None als dit getal niet kan."""
    uit = []
    for k in reversed(alle):
        getal, i = divmod(getal, _maat(k))
        uit.append(tuple(n for n in range(len(k.opties)) if i >> n & 1) if k.meer else (i - 1,) if i else ())
    return None if getal else tuple(reversed(uit)) if any(uit) else ()
