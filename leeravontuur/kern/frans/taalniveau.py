"""Frans in het Frans (#180): hoeveel Nederlands een kind ziet, volgens het niveau dat het koos. Zonder curses.

De keuzes van de ontwikkelaar (16/12, werk/afgewerkt/frans/in-het-frans.md):
- Makkelijk: de vraag in het Nederlands (zoals ze gemaakt wordt);
- Normaal: de opdracht in het Frans, een vertaling tussen haakjes alleen waar ze nodig is;
- Moeilijk (en hoger): alles in het Frans, ook de hulp (fase 2);
- op Normaal en Moeilijk toont één toets (F4, of de knop "NL") de vraag in het Nederlands, en terug.

Een onderwerp maakt zijn vraag zoals altijd in het Nederlands en zet er met zet_talen() de Franse vormen bij: per taal
alleen de velden die anders zijn (tekst, opties, antwoord, verwacht_tekst). pas_toe() kiest bij het tonen de taal van
het niveau, wissel() is de schakelaar. Wat bewaard wordt (de sleutel, data, de herhaling) verandert niet.
"""

import re

from ..modellen import LETTERS
from . import consignes as C
from .hulp_fr import HULP_FR, volgens_patroon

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


MODEL_VELDEN = ("opties", "boven")   # velden van het model (meerkeuze: de keuzes, de regels erboven: een gesprekje)


def _foto(v):
    f = {x: getattr(v, x) for x in VELDEN}
    for x in MODEL_VELDEN:
        if isinstance(getattr(v.model, x, None), list):   # niet: de eigenschap boven van een werkwoordzin
            f[x] = list(getattr(v.model, x))
    return f


def _zet(v, taal):
    vorm = dict(v.talen[NL])
    if taal != NL:
        vorm.update(v.talen.get(taal) or {})
    for x, w in vorm.items():
        if x in MODEL_VELDEN:
            if isinstance(getattr(v.model, x, None), list):
                setattr(v.model, x, list(w))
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


# ---- de hulp in het Frans (fase 2, 0.99.10) -----------------------------------------------------------------------
# Een hulptekst is gewoon Nederlands (zoals altijd: wie de Franse vorm niet kent, toont het Nederlands). Het Frans zit
# erbij: in een Tweetalig (.fr) of, voor een vaste tekst, in VERTALING (Nederlands -> Frans). Een scherm kiest bij het
# tekenen met toon(tekst, v), zodat F4 ook na het nakijken meteen wisselt.

class Tweetalig(str):
    """Een tekst voor het kind: de waarde is het Nederlands, .fr het Frans. Plakken (+) houdt beide talen bij."""

    def __new__(cls, nl, fr):
        t = super().__new__(cls, nl)
        t.fr = fr
        VERTALING.setdefault(str(nl), fr)   # zo vindt toon() het Frans ook terug als de tekst onderweg gewoon str werd
        return t

    def __add__(self, ander):
        return Tweetalig(str(self) + str(ander), self.fr + _fr_of_nl(ander))

    def __radd__(self, ander):
        return Tweetalig(str(ander) + str(self), _fr_of_nl(ander) + self.fr)


VERTALING = {**C.HULP, **HULP_FR}   # hulpteksten: Nederlands -> Frans (de vaste kaders, de denkfouten, de tips)


def met_vertaling(v):
    """Een Nederlandse zin onder een Franse zin (B, de vertaling): niet op Moeilijk zolang de vraag in het Frans
    staat (de ontwikkelaar, 14/12: "Moeilijk: 100 % in het Frans"); F4 toont ze."""
    return getattr(v, "taal", "") != MOEILIJK


def tweetalig(nl, fr):
    """nl met een Franse vorm (zonder fr: gewoon nl)."""
    return Tweetalig(nl, fr) if fr else nl


def registreer(nl, fr):
    """Vaste teksten in het Frans: nl en fr zijn dicts met dezelfde sleutels (bv. de denkfoutcodes van TEKST)."""
    for code, tekst in fr.items():
        if code in nl:
            VERTALING[nl[code]] = tekst


SYMBOOL = ("✔ ", "✘ ", "! ")
TIP_NR = re.compile(r"^Tip(?: (\d+)(?: van (\d+))?)?: ")
TIP_TITEL = re.compile(r"^Tip(?: (\d+) van (\d+))?(  [●○]+)?$")   # de titel in de rand van het vak Tip


def frans_van(tekst):
    """De Franse vorm van een hulptekst, of None. Ook met "Tip 1 van 2: " vooraan en een vast stuk achteraan
    (" Probeer nog eens.", " Nog eens F1: de leerstof.")."""
    if isinstance(tekst, Tweetalig):
        return tekst.fr
    if not isinstance(tekst, str) or not tekst:
        return None
    if tekst in VERTALING:
        return VERTALING[tekst]
    for staart in C.STAARTEN:
        if tekst.endswith(staart) and len(tekst) > len(staart):
            kop = frans_van(tekst[:-len(staart)])
            return kop + C.HULP[staart] if kop else None
    if tekst[:2] in SYMBOOL and len(tekst) > 2:      # "✔ …", "✘ …", "! …": het symbool blijft
        rest = frans_van(tekst[2:])
        return tekst[:2] + rest if rest else None
    m = TIP_NR.match(tekst)
    if m:
        rest = frans_van(tekst[m.end():])
        return f"{C.tip_titel(int(m[1] or 0), m[2])}: {rest}" if rest else None
    m = TIP_TITEL.match(tekst)
    if m:
        return C.tip_titel(int(m[1] or 0), m[2]) + (m[3] or "")
    return volgens_patroon(tekst)


def _fr_of_nl(tekst):
    return frans_van(tekst) or str(tekst)


def samen(*delen):
    """Stukken tekst aan elkaar, met het Frans erbij als één stuk een Franse vorm heeft."""
    nl = "".join(str(d) for d in delen)
    return Tweetalig(nl, "".join(_fr_of_nl(d) for d in delen)) if any(frans_van(d) for d in delen) else nl


def met_frans(tekst):
    """Een vaste tekst als Tweetalig (zodat hij na plakken zijn Frans houdt)."""
    fr = frans_van(tekst)
    return Tweetalig(str(tekst), fr) if fr and not isinstance(tekst, Tweetalig) else tekst


def diagnose_met_frans(d):
    """(code, tekst) van o.diagnose met de Franse vorm erbij (of None)."""
    return (d[0], met_frans(d[1]), *d[2:]) if d else d


WEG = "\x00"   # de Franse vorm van een regel die in het Frans wegvalt (een Nederlandse vertaling alleen)
GELIJK = re.compile(r"^(.*?\S)\s+=\s+(\S.*)$")
HAAKJES = re.compile(r"^(.*\S)\s{2,}\((.+)\)$")


def zonder_vertaling(regel, nl=()):
    """Een regel van "Zo kan het" met de Nederlandse betekenis erbij: in het Frans alleen het Franse deel.
    "Le chien. = De hond." en "De hond.  =  Le chien." (als "De hond." een Nederlandse vorm van het kaartje is,
    nl), "C'est lui.  (hij)" (twee spaties voor de haakjes) en "(De hond.)" alleen (die valt weg)."""
    if not isinstance(regel, str) or isinstance(regel, Tweetalig) or frans_van(regel):
        return regel
    m = GELIJK.match(regel)
    if m and m[2].strip() in nl:
        return Tweetalig(regel, m[1])
    if m and m[1].strip() in nl:
        return Tweetalig(regel, m[2])
    m = HAAKJES.match(regel)
    if m:
        return Tweetalig(regel, m[1])
    if regel.startswith("(") and regel.endswith(")"):
        return Tweetalig(regel, WEG)
    return regel


def toon(tekst, v):
    """Wat een scherm toont: het Frans als de hulp nu in het Frans is (Moeilijk, F4 niet gedrukt), anders het
    Nederlands. Werkt ook op (tekst, rol) en op een lijst."""
    if isinstance(tekst, list):
        uit = [toon(t, v) for t in tekst]
        return [t for t in uit if (t[0] if isinstance(t, tuple) and t else t) != WEG]
    if isinstance(tekst, tuple):
        return (toon(tekst[0], v), *tekst[1:]) if tekst else tekst
    if not isinstance(tekst, str):
        return tekst
    return (frans_van(tekst) or str(tekst)) if hulp_in_het_frans(v) else str(tekst)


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
