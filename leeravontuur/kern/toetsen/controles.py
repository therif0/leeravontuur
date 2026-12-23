"""Klopt de toets? Elke controle zegt in gewone taal wat er scheelt (werk/toetsen.md, "De controles kijken mee").

De leraar beslist: alleen een dubbele titel van een nieuwe toets houdt tegen. Wat niet na te kijken is (geen
kinderen gekozen, of nog geen vragen gemaakt), heet niet goed maar "niet nagekeken"."""

import math
from collections import namedtuple
from datetime import timedelta

from .. import klok
from ..rapporten import SNEL
from ..wiskunde import eenheden as E
from . import afdruk
from . import matrijs as M
from . import raming as R

GOED, LET_OP, STOP, NIET = "goed", "let op", "stop", "niet nagekeken"
MEEST_MINUTEN = 40     # per deel
DEZE_WEEK = 7          # dagen
MEEST_NAMEN = 3        # meer kinderen: hun aantal

IN_ORDE = {    # wat er staat als een controle goed is
    "geleerd": "alles is al geleerd in de klas", "geoefend": "alles is al geoefend",
    "genoeg": "genoeg vragen om iets te weten", "verdeling": "ongeveer 1 op 4 vragen is makkelijk",
    "makkelijk": "elk onderwerp heeft makkelijke vragen", "getypt": "niet alles is meerkeuze", "duur": "de duur past",
    "voorraad": "nooit 2 keer dezelfde vraag", "variant_b": "genoeg andere vragen voor een variant B",
    "gezien": "geen vragen van deze week", "titel": "de titel is nieuw", "nagekeken": "alle vragen nagekeken"}

Controle = namedtuple("Controle", "id staat regels")          # regels = wat er scheelt, in gewone taal
Kind = namedtuple("Kind", "naam tijden geoefend niet_geleerd gezien")


# ---- wat een kind al deed --------------------------------------------------------------------------------------

def kind_van(opslag, kind, regels):
    """Wat de controles over dit kind moeten weten, voor de onderwerpen in regels:
    tijden {(vaardigheid, maat): minuten per vraag}, geoefend {(vaardigheid, maat)}, niet_geleerd {menu-ids} en
    gezien {sleutels van de vragen van deze week}."""
    sinds = (klok.nu() - timedelta(days=DEZE_WEEK - 1)).date().isoformat()
    alle, tijden, geoefend, gezien = opslag.antwoorden(kind.id), {}, set(), set()
    for r in regels:
        mijn = [a for a in alle if a["vaardigheid"] == r.vaardigheid and r.maat in ("", _maat(a["sleutel"]))]
        if mijn:
            geoefend.add((r.vaardigheid, r.maat))
        tijden[r.vaardigheid, r.maat] = R.eigen_tijd([a["tijd_ms"] or 0 for a in mijn if a["modus"] not in SNEL])
        gezien.update(a["sleutel"] for a in mijn if a["dag"] >= sinds)
    return Kind(kind.naam, tijden, geoefend, set(opslag.instellingen_van(kind.id).niet_geleerd), gezien)


def _maat(sleutel):
    """Bij welke maat hoort deze omzetting? (l en dl: inhoud, ook al staan ze ook bij volume)"""
    van = (E.onderwerp_van_sleutel(sleutel) or "").split(">")[0]
    return next((m for m, eenheden in E.EENHEDEN.items() if van in eenheden), None)


# ---- de controles ----------------------------------------------------------------------------------------------

def controleer(matrijs, kinderen=(), toets=None, titels=(), nieuw=True):
    """Alle controles, in de volgorde van het plan. toets = de gemaakte vragen (nog geen: die controles heten niet
    nagekeken), titels = de titels die hier al bestaan, nieuw = False voor een geïmporteerde toets."""
    regels = [r for r in matrijs.regels if r.totaal]
    return [_geleerd(regels, kinderen), _geoefend(regels, kinderen), _genoeg(matrijs, toets),
            _verdeling(matrijs, regels), _makkelijk(matrijs, regels), _getypt(matrijs, toets),
            _duur(matrijs, kinderen, toets),
            _verschillend("voorraad", matrijs, 1, "Van {naam} zijn er hier maar {n} verschillende {wat}."),
            _verschillend("variant_b", matrijs, 2,
                          "Voor een variant B van {naam} zonder herhaling zijn er te weinig verschillende {wat}: {n}."),
            _gezien(toets, kinderen), _titel(matrijs, titels, nieuw)]


def verslag(controles):
    """[(staat, tekst)] voor het overzicht: eerst wat er scheelt, dan wat in orde is."""
    fout = [(c.staat, r) for c in controles if c.staat in (STOP, LET_OP) for r in c.regels]
    niet = [(NIET, "Niet nagekeken of alles al geleerd en geoefend is: je koos geen kinderen.")
            ] if any(c.staat == NIET and c.id == "geleerd" for c in controles) else []
    return fout + niet + [(GOED, IN_ORDE[c.id]) for c in controles if c.staat == GOED]


def _staat(id_, fout):
    return Controle(id_, LET_OP if fout else GOED, tuple(fout))


def _wie(kinderen):
    """("Mila", False) of ("Mila en Tom", True): wie, en of het meervoud is."""
    namen = [k.naam for k in kinderen]
    return M.opsomming(namen) if len(namen) <= MEEST_NAMEN else f"{len(namen)} kinderen", len(namen) > 1


def _per_onderwerp(id_, regels, kinderen, mist, een, meer, einde):
    if not kinderen:
        return Controle(id_, NIET, ())
    fout = []
    for r in regels:
        if wie := [k for k in kinderen if mist(k, r)]:
            namen, meervoud = _wie(wie)
            fout.append(f"{namen} {meer if meervoud else een} {M.naam(r)} {einde}")
    return _staat(id_, fout)


def _geleerd(regels, kinderen):
    return _per_onderwerp("geleerd", regels, kinderen, lambda k, r: r.menu in k.niet_geleerd, "leerde", "leerden",
                          "nog niet in de klas.")


def _geoefend(regels, kinderen):
    """Wie het nog niet leerde, staat al bij de vorige controle."""
    return _per_onderwerp("geoefend", regels, kinderen,
                          lambda k, r: r.menu not in k.niet_geleerd and (r.vaardigheid, r.maat) not in k.geoefend,
                          "oefende", "oefenden", "nog niet.")


def groep_van(matrijs, regel):
    return regel.domein if matrijs.soort == "examen" and regel.domein else M.naam(regel)


def groepen(matrijs, toets=None):
    """[(naam, losse vragen, [vragen per tekst])] waarover de toets iets zegt: per onderwerp (examen: per domein)."""
    uit = {}
    for i, r in enumerate(matrijs.regels):
        los, per_tekst = uit.setdefault(groep_van(matrijs, r), ([], []))
        if toets:
            for s in toets.stukken:
                if s.regel == i:
                    (per_tekst if s.tekst else los).append(len(s.vragen))
        elif M.is_tekst(r):
            for niveau, n in r.aantal:
                per_tekst += [M.vragen_per_tekst(r, matrijs.leerjaar, niveau)[0]] * n
        else:
            los.append(r.totaal)
    return [(wie, sum(los), per_tekst) for wie, (los, per_tekst) in uit.items()]


def _genoeg(matrijs, toets):
    fout = [f"Met {_vragen(los + sum(teksten))} weet je nog niets over {wie}."
            for wie, los, teksten in groepen(matrijs, toets) if M.oordeel(los, teksten) == M.GEEN]
    return _staat("genoeg", fout if matrijs.regels else ["Er staat nog geen onderwerp in de toets."])


def _verdeling(matrijs, regels):
    met = [r for r in regels if not M.is_tekst(r) and M.MAKKELIJK in M.niveaus(r, matrijs.leerjaar)]
    totaal, nu = sum(r.totaal for r in met), sum(dict(r.aantal).get(M.MAKKELIJK, 0) for r in met)
    best = M.een_op_vier(totaal)
    speling = max(1, len(met))     # elk onderwerp rondt apart af
    if abs(nu - best) <= speling:
        return _staat("verdeling", [])
    return _staat("verdeling", [f"Van de {_vragen(totaal)} zijn er {nu} Makkelijk; ongeveer {best} is het best."])


def _makkelijk(matrijs, regels):
    zonder = [M.naam(r) for r in regels if not M.is_tekst(r) and M.MAKKELIJK not in M.niveaus(r, matrijs.leerjaar)]
    if not zonder:
        return _staat("makkelijk", [])
    heeft = "heeft" if len(zonder) == 1 else "hebben"
    return _staat("makkelijk", [f"{M.opsomming(zonder)} {heeft} geen Makkelijk in dit leerjaar: "
                                "die vragen zijn Normaal."])


def _getypt(matrijs, toets):
    if toets is None:
        return Controle("getypt", NIET, ())
    fout = []
    for i, r in enumerate(matrijs.regels):
        mijn = [s for s in toets.stukken if s.regel == i]
        if mijn and any(M.heeft_getypt(r, matrijs.leerjaar, s.niveau) for s in mijn) and all(
                M.is_meerkeuze(s.vragen[0]) for s in mijn):
            fout.append(f"Bij {M.naam(r)} is alles meerkeuze; er bestaan ook vragen om te typen.")
    return _staat("getypt", fout)


def _duur(matrijs, kinderen, toets):
    raming = R.van_toets(toets, kinderen) if toets else R.van_matrijs(matrijs, kinderen)
    mag = MEEST_MINUTEN * matrijs.delen
    if raming <= mag:
        return _staat("duur", [])
    vragen = sum(los + sum(teksten) for _, los, teksten in groepen(matrijs, toets))
    weg = math.ceil((raming - mag) * vragen / raming)
    return _staat("duur", [f"± {R.minuten(raming)} minuten: maak er {math.ceil(raming / MEEST_MINUTEN)} delen van, "
                           f"of haal {_vragen(weg)} weg."])


def _verschillend(id_, matrijs, keer, zin):
    fout = []
    for r in matrijs.regels:
        n = M.tekort(r, matrijs.leerjaar, keer)
        if n is not None:
            fout.append(zin.format(naam=M.naam(r), n=n, wat="teksten" if M.is_tekst(r) else "vragen"))
    return _staat(id_, fout)


def _gezien(toets, kinderen):
    if toets is None or not kinderen:
        return Controle("gezien", NIET, ())
    fout = []
    for k in kinderen:
        if n := sum(v.sleutel in k.gezien for s in toets.stukken for v in s.vragen):
            fout.append(f"{k.naam} kreeg {_vragen(n)} deze week al.")
    return _staat("gezien", fout)


def _titel(matrijs, titels, nieuw):
    titel = afdruk.nette_titel(matrijs.titel)
    if nieuw and not titel:
        return Controle("titel", STOP, ("Geef de toets een titel.",))
    if nieuw and titel.casefold() in {afdruk.nette_titel(t).casefold() for t in titels}:
        return Controle("titel", STOP, (f"Er is al een toets met de titel {titel}. Kies een andere titel.",))
    return _staat("titel", [])


def _vragen(n):
    return "1 vraag" if n == 1 else f"{n} vragen"
