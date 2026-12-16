"""Frans in het Frans (#180): hoeveel Nederlands een kind ziet, volgens het niveau dat het koos. Zonder curses.

De keuzes van de vader (16/12, werk/frans/in-het-frans.md):
- Makkelijk: de vraag in het Nederlands (zoals ze gemaakt wordt);
- Normaal: de opdracht in het Frans, een vertaling tussen haakjes alleen waar ze nodig is;
- Moeilijk (en hoger): alles in het Frans, ook de hulp (fase 2);
- op Normaal en Moeilijk toont één toets (F4, of de knop "NL") de vraag in het Nederlands, en terug.

Een onderwerp maakt zijn vraag zoals altijd in het Nederlands en zet er met zet_talen() de Franse vormen bij: per taal
alleen de velden die anders zijn (tekst, opties, antwoord, verwacht_tekst). pas_toe() kiest bij het tonen de taal van
het niveau, wissel() is de schakelaar. Wat bewaard wordt (de sleutel, data, de herhaling) verandert niet.
"""

from ..modellen import LETTERS

NL, NORMAAL, MOEILIJK = "nl", "normaal", "moeilijk"
VELDEN = ("tekst", "antwoord", "verwacht_tekst", "nadruk")


def taal_van(niveau):
    """De taal van een niveau (leerjaren.NIVEAUS): 0 = Makkelijk, 1 = Normaal, 2 en 3 = Moeilijk, Heel moeilijk."""
    if niveau is None or niveau <= 0:
        return NL
    return NORMAAL if niveau == 1 else MOEILIJK


def _vorm(x):
    return {"tekst": x} if isinstance(x, str) else dict(x or {})


def zet_talen(v, normaal=None, moeilijk=None):
    """Zet de Franse vormen van vraag v. normaal/moeilijk = een tekst of een dict met de velden die anders zijn
    (ook {}: de vraag zelf is al Frans, maar de stappen of de hulp hebben een Franse vorm); moeilijk None = zoals
    normaal."""
    n = _vorm(normaal)
    v.talen = {NORMAAL: n, MOEILIJK: n if moeilijk is None else _vorm(moeilijk)}
    return v


def opties_in(v, vertaling):
    """De velden voor dezelfde meerkeuzevraag met vertaalde opties (dezelfde volgorde): vertaling = {optie: andere}."""
    opties = [vertaling.get(o, o) for o in v.model.opties]
    juist = vertaling.get(v.antwoord, v.antwoord)
    return {"opties": opties, "antwoord": juist, "verwacht_tekst": f"{LETTERS[v.model.opties.index(v.antwoord)]}) {juist}"}


def _foto(v):
    f = {x: getattr(v, x) for x in VELDEN}
    if hasattr(v.model, "opties"):
        f["opties"] = list(v.model.opties)
    return f


def _zet(v, taal):
    vorm = dict(v.talen[NL])
    if taal != NL:
        vorm.update(v.talen.get(taal) or {})
    for x, w in vorm.items():
        if x == "opties":
            if hasattr(v.model, "opties"):
                v.model.opties = list(w)
        else:
            setattr(v, x, w)
    v.taal = taal


def pas_toe(v, niveau):
    """Bij het tonen van een vraag: de taal van het niveau (ook opnieuw, bv. bij Fouten opnieuw: eerst weer Frans)."""
    if not getattr(v, "talen", None):
        return v
    if NL not in v.talen:
        v.talen[NL] = _foto(v)
    taal = taal_van(niveau)
    v.taal_fr = "" if taal == NL or taal not in v.talen else taal
    _zet(v, v.taal_fr or NL)
    return v


def kan_wisselen(v):
    """Heeft deze vraag een Nederlandse en een Franse vorm om tussen te wisselen (de schakelaar F4)?"""
    return bool(getattr(v, "taal_fr", ""))


def wissel(v):
    """De schakelaar: van het Frans naar het Nederlands en terug. Geeft True als er iets veranderde."""
    if not kan_wisselen(v):
        return False
    _zet(v, NL if v.taal != NL else v.taal_fr)
    return True


def in_het_frans(v):
    """Staat de vraag nu in het Frans (en dus de knop: naar het Nederlands)?"""
    return kan_wisselen(v) and v.taal != NL


def hulp_in_het_frans(v):
    """Komt de hulp (tips, de melding na een fout, de uitleg) in het Frans? Op Moeilijk, tot het kind F4 drukt."""
    return getattr(v, "taal", "") == MOEILIJK


def in_taal(v, nl, fr):
    """Een opdracht binnen de vraag (bv. een stap: "Wie doet het?"): Frans als de vraag nu in het Frans staat."""
    return fr if fr and in_het_frans(v) else nl


def leerstof(o, regels):
    """De Leerstof van onderwerp o: bij Frans onderaan het kaartje "Les consignes"."""
    if not str(getattr(o, "id", "")).startswith("frans."):
        return regels
    from .consignes import spiekbrief
    return list(regels) + [("", "")] + spiekbrief()


def vaste_tekst(v):
    """De tekst van de vraag op het niveau, wat de schakelaar ook toont (zo wordt ze bewaard en in het rapport)."""
    if kan_wisselen(v):
        return (v.talen.get(v.taal_fr) or {}).get("tekst", v.talen[NL]["tekst"])
    return v.tekst
