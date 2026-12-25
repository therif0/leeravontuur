"""Frans › Werkwoorden (F3, 0.68; werk/afgewerkt/frans/werkwoorden.md): de tegenwoordige tijd. Zonder curses.

- De lijst: inhoud/frans/werkwoorden.json (gemaakt met een script, nagekeken): de werkwoorden op -er en être, avoir,
  aller, faire, met hun 6 vormen uitgeschreven; de onderwerpen (je … elles, namen, groepjes); zinnen met een vrij
  onderwerp (die bij elk onderwerp kloppen) en vaste zinnen (met een Nederlandse zin).
- Stap voor stap zoals bij Werkwoordspelling (terminal/werkwoord.py, met `machine` = deze module): wie doet het? →
  (bij -er) de stam en de uitgang → (je voor een klinker) je of j'? → de vorm typen. Tab = meteen typen.
- Een gat bij je voor een klinker of h neemt je mee: "___ le chocolat. (je + aimer)" → j'aime.
- Nakijken: kleine letters, ’ = ', een accent telt niet in de ASCII-modus; "Bijna!" bij een vergeten accent.
- België: diner = 's middags eten, le souper, septante, en cinquième primaire (een noot zegt wat Frankrijk doet).
"""

import functools
import json
import sys
from dataclasses import asdict, dataclass

from ..modellen import Invultabel, meerkeuze
from ..onderwerp import Onderwerp, Vraag
from ..taal.werkwoorden import GAT, Stap
from ..werkwijze import hoofdletter
from . import accenten as A
from . import consignes as C
from . import taalniveau as T
from .lidwoorden import DENKFOUTEN as DENKFOUTEN_LW
from .woordenschat import DENKFOUTEN as DENKFOUTEN_WOORDEN, JAAR_NAAM, PAD, TEKST as TEKST_WOORDEN, accenten_tellen

LIJST = "frans/werkwoorden.json"
FRANS = True     # de stappenhulp typt met de letterbalk en de snelcodes van F1
KOFSCHIP = ""    # (de stappenhulp van Werkwoordspelling vraagt het; Frans heeft geen 't kofschip)
PERSONEN = ("je", "tu", "il, elle, on", "nous", "vous", "ils, elles")
KORT = ("je", "tu", "il/elle/on", "nous", "vous", "ils/elles")
UITGANGEN = ("-e", "-es", "-ons", "-ez", "-ent")
UIT_NR = (0, 1, 0, 2, 3, 4)        # persoon → de uitgang in UITGANGEN
STIL = {0, 1, 2, 5}                # parle, parles, parlent klinken hetzelfde
ONREGELMATIG = ("être", "avoir", "aller", "faire")
ZIJN_HEBBEN = {"ben", "bent", "is", "zijn", "heb", "hebt", "heeft", "hebben"}   # "Wij zitten in …": niet
LEEFTIJD_NL = (" ben ", " is ", " zijn ", " bent ")   # "Ik ben elf jaar" = J'ai onze ans (de val van het Nederlands)

DENKFOUTEN = {
    "fr_ent_uitspraak": "-ont geschreven bij ils of elles (ils parlont)",
    "fr_ww_stil": "de stille uitgang verkeerd (tu parle, ils parle): het klinkt hetzelfde",
    "fr_ww_persoon": "de vorm van een andere persoon (nous parlez)",
    "fr_ww_nl_t": "een t zoals in het Nederlands (il parlet)",
    "fr_ww_infinitief": "het hele werkwoord laten staan (je parler)",
    "fr_je_elisie": "je voor een klinker of h (je aime in plaats van j'aime)",
    "fr_on": "bij on de vorm van nous (on parlons)",
    "fr_je_vergeten": "je niet getypt waar het gat met je begint",
    "fr_etre_avoir": "être en avoir verward (tu as contente, ils sont un chat)",
    "fr_ww_onregelmatig": "aller of faire vervoegd als een -er-werkwoord (ils allent, vous faisez)",
    "fr_ww_geons": "de e vergeten bij nous mangeons of nageons",
    "fr_ww_wie": "het onderwerp niet gevonden (Léa = elle, Léa et Emma = elles)",
    "fr_ww_stam": "de stam niet gevonden (parler → parl)",
    "fr_ww_uitgang": "de verkeerde uitgang gekozen",
}
DENKFOUTEN.update({c: DENKFOUTEN_WOORDEN[c] for c in ("fr_accent",)})
DENKFOUTEN.update({c: DENKFOUTEN_LW[c] for c in ("fr_avoir",)})

TEKST = {
    "fr_accent": TEKST_WOORDEN["fr_accent"],
    "fr_avoir": "In het Frans héb je een leeftijd, honger, dorst of koud: dan gebruik je avoir.",
    "fr_ent_uitspraak": "Bij ils en elles is de uitgang -ent. Alleen ils ont, sont, vont en font eindigen op -ont.",
    "fr_ww_stil": "Het klinkt juist, maar je schrijft een stille uitgang. Kijk naar het onderwerp.",
    "fr_ww_nl_t": "In het Frans komt er geen t zoals in het Nederlands (hij werkt). Kijk naar de uitgang.",
    "fr_ww_infinitief": "Dat is het hele werkwoord (de infinitief). Vervoeg het: de stam + de uitgang.",
    "fr_je_elisie": "Voor een klinker of een h wordt je: j'.",
    "fr_on": "On hoort bij il en elle: dezelfde vorm.",
    "fr_je_vergeten": "Bijna! Het gat begint met je: typ je en dan de vorm.",
    "fr_ww_onregelmatig": "Dit werkwoord is onregelmatig: het volgt de regel van -er niet. Ken je het rijtje?",
    "fr_ww_geons": "Bijna! Bij manger en nager blijft er een e voor -ons: anders klinkt de g hard.",
    "fr_ww_wie": "Zoek het onderwerp: wie doet het? Een naam is il of elle, twee namen ils of elles.",
    "fr_ww_stam": "De stam is het werkwoord zonder -er.",
    "fr_ww_uitgang": "Nog niet. Zeg het rijtje hardop: je parle, tu parles, il parle, nous parlons …",
}


# ---- de lijst --------------------------------------------------------------------------------------------------------
@functools.lru_cache(maxsize=None)
def lijst():
    return json.loads((PAD / LIJST).read_text(encoding="utf-8"))


@functools.lru_cache(maxsize=None)
def _op_inf():
    return {naam: w for w in lijst()["werkwoorden"] for naam in (w["inf"], w.get("bewaard", w["inf"]))}


def ww(inf):
    return _op_inf()[inf]


def bewaard_als(inf):
    """De naam van dit werkwoord in de bewaarde groepen: dîner heet sinds 1.36.0 diner, wat bewaard is blijft fw/dîner/… heten."""
    return ww(inf).get("bewaard", inf)


def van_groep(naam):
    """Het werkwoord bij een naam uit een bewaarde groep (dîner → diner), of None."""
    return _op_inf().get(naam, {}).get("inf")


def regelmatig(inf):
    return ww(inf)["groep"] == "er"


def stam(inf):
    return inf[:-2]


def klinker(woord):
    """Begint het woord met een klinker of een stomme h (j'aime, j'habite)?"""
    return A.zonder_accent(woord[:1].lower()) in "aeiouyh"


def zijn_of_hebben(zin):
    """Past de zin bij "zijn of hebben?": een Nederlandse zin met zijn of hebben erin (niet: Wij zitten in …)."""
    woorden = {w.strip(".,?!").lower() for w in zin.nl.split()}
    return zin.inf in ("être", "avoir") and bool(woorden & ZIJN_HEBBEN)


def met_je(vorm):
    return f"j'{vorm}" if klinker(vorm) else f"je {vorm}"


def plak(voor, midden, na):
    uit = f"{voor} {midden}".strip()
    return uit + na if na[:1] in ".,!" else f"{uit} {na}"


# ---- een zin met een gat -------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class FrZin:
    o: str              # het onderwerp zoals in de zin ("Léa", "je")
    persoon: int        # 0 je … 5 ils/elles
    vnw: str            # het voornaamwoord ("elle" bij Léa)
    inf: str
    rest: str           # wat na het werkwoord komt ("au foot.")
    nl: str = ""        # de zin in het Nederlands (bij "zijn of hebben?")
    noot: str = ""      # een opmerking (België en Frankrijk)
    kies_ww: bool = False   # zijn of hebben? (het werkwoord staat er niet bij: de Nederlandse zin wel)

    omzetten = False    # (de stappenhulp van Werkwoordspelling vraagt het)

    @property
    def vorm(self):
        return ww(self.inf)["vormen"][self.persoon]

    @property
    def je_mee(self):
        """Neemt het gat je mee? Bij je voor een klinker (j'aime), en bij "zijn of hebben?" met je (je suis / j'ai)."""
        return self.persoon == 0 and (klinker(self.vorm) or self.kies_ww)

    @property
    def antwoord(self):
        return met_je(self.vorm) if self.je_mee else self.vorm

    @property
    def voor(self):
        return "" if self.je_mee else hoofdletter(self.o)

    @property
    def na(self):
        return self.rest

    @property
    def haakjes(self):
        wat = "être of avoir?" if self.kies_ww else self.inf
        return f"je + {wat}" if self.je_mee else wat

    @property
    def haakjes_fr(self):
        """De haakjes in het Frans (#180): (je + être ou avoir?)."""
        return self.haakjes.replace("être of avoir?", "être ou avoir?")

    @property
    def onder(self):
        """Een regel onder de zin: de Nederlandse zin (bij "zijn of hebben?")."""
        return f"‘{self.nl}’" if self.kies_ww and self.nl else ""

    @property
    def zin(self):
        return plak(self.voor, GAT, self.na)

    @property
    def tekst(self):
        return f"{self.zin} ({self.haakjes})"

    @property
    def tekst_fr(self):
        """De zin met de haakjes in het Frans (#180)."""
        return f"{self.zin} ({self.haakjes_fr})"

    def vol(self, vorm=None):
        vorm = self.antwoord if vorm is None else vorm
        return plak(self.voor, vorm if self.voor else hoofdletter(vorm), self.na)

    @property
    def leeftijd_val(self):
        """avoir waar het Nederlands zijn zegt (ik ben elf jaar, ik heb het koud niet)."""
        return self.inf == "avoir" and any(w in f" {self.nl.lower()} " for w in LEEFTIJD_NL)


def zin_van(v):
    """De zin van een vraag: het model (werkwoord-invoer) of uit de data (meerkeuze, na een herhaling)."""
    return v.model if isinstance(v.model, FrZin) else FrZin(**v.data["zin"])


# ---- nakijken ----------------------------------------------------------------------------------------------------------
def _gelijk(a, b):
    """Is het getypte (a) het juiste antwoord (b)? Een accent telt niet in de ASCII-modus."""
    return A.gelijk(a, b, accenten_tellen())


def nakijken(zin, getypt):
    """Juist? Ook juist: het onderwerp erbij getypt (Léa joue)."""
    g = A.normaal(getypt)
    if _gelijk(g, zin.antwoord):
        return True
    return not zin.je_mee and _gelijk(g, f"{zin.o.lower()} {zin.vorm}")


def nakijken_stap(stap, antwoord):
    if stap.soort in ("keuze", "woord"):
        return antwoord == stap.juist
    return any(_gelijk(antwoord or "", j) for j in stap.juist)


def _kaal(zin, g):
    """Het getypte zonder onderwerp ervoor (j'aime → aime, léa joue → joue)."""
    for voor in ("j'", "je ", f"{zin.vnw} ", f"{zin.o.lower()} "):
        if g.startswith(voor) and len(g) > len(voor):
            return g[len(voor):].strip()
    return g


def diagnose_vorm(zin, getypt):
    """(code, wat het programma zegt) bij een foute vorm, of None. Zegt het antwoord niet."""
    g = A.normaal(getypt)
    if not g or nakijken(zin, g):
        return None
    if A.zonder_accent(g) == A.zonder_accent(A.normaal(zin.antwoord)):
        return "fr_accent", TEKST["fr_accent"]
    kaal = _kaal(zin, g)
    vormen = ww(zin.inf)["vormen"]
    if zin.je_mee and _gelijk(kaal, zin.vorm):   # de vorm is juist, maar je ontbreekt of is niet j'
        if klinker(zin.vorm):
            return "fr_je_elisie", TEKST["fr_je_elisie"]
        return "fr_je_vergeten", TEKST["fr_je_vergeten"]
    if kaal == zin.inf:
        return "fr_ww_infinitief", TEKST["fr_ww_infinitief"]
    if zin.inf in ("être", "avoir"):
        ander = "avoir" if zin.inf == "être" else "être"
        if kaal in ww(ander)["vormen"]:
            if zin.leeftijd_val:
                return "fr_avoir", TEKST["fr_avoir"]
            return "fr_etre_avoir", (f"Dat is een vorm van {ander} ({'hebben' if ander == 'avoir' else 'zijn'}). "
                                     f"Hier hoort {zin.inf}.")
    if kaal in vormen:
        andere = [i for i, f in enumerate(vormen) if f == kaal]
        if zin.vnw == "on" and 3 in andere:
            return "fr_on", TEKST["fr_on"]
        if regelmatig(zin.inf) and zin.persoon in STIL and set(andere) <= STIL:
            return "fr_ww_stil", TEKST["fr_ww_stil"]
        bij = " en ".join(KORT[i] for i in andere)
        return "fr_ww_persoon", f"‘{kaal}’ is de vorm bij {bij}. Wie doet het hier?"
    if regelmatig(zin.inf):
        s = stam(zin.inf)
        if kaal in (s + "t", s + "et", s + "te"):
            return "fr_ww_nl_t", TEKST["fr_ww_nl_t"]
        if zin.persoon == 5 and kaal == s + "ont":
            return "fr_ent_uitspraak", TEKST["fr_ent_uitspraak"]
        if zin.persoon == 3 and s.endswith("g") and kaal == s + "ons":
            return "fr_ww_geons", TEKST["fr_ww_geons"]
    else:
        stammen = {stam(zin.inf), *({"fais", "fai"} if zin.inf == "faire" else ())}
        if any(kaal == st + u for st in stammen for u in ("e", "es", "ons", "ez", "ent")):
            return "fr_ww_onregelmatig", TEKST["fr_ww_onregelmatig"]
        if zin.persoon == 5 and kaal.endswith("ent"):
            return "fr_ww_onregelmatig", TEKST["fr_ww_onregelmatig"]
    return None


# ---- de stappen ----------------------------------------------------------------------------------------------------------
def rijtje(inf):
    v = ww(inf)["vormen"]
    return f"{met_je(v[0])}, tu {v[1]}, il {v[2]}, nous {v[3]}, vous {v[4]}, ils {v[5]}"


def _wie_uitleg(zin):
    if zin.o.lower() == zin.vnw:
        return f"Het onderwerp is ‘{zin.vnw}’."
    return f"Het onderwerp is ‘{zin.o}’: dat is {zin.vnw}."


def _begin_rijtje(zin):
    """Het begin van het rijtje, tot er 2 vormen staan. De vorm die het kind zoekt, staat er als … (je fais, tu fais: dan geen van beide)."""
    uit, getoond = [], 0
    for i, (wie, vorm) in enumerate(zip(("je", "tu", "il", "nous", "vous", "ils"), ww(zin.inf)["vormen"])):
        zoekt = vorm == zin.vorm
        uit.append(f"{wie} …" if zoekt else met_je(vorm) if i == 0 else f"{wie} {vorm}")
        getoond += not zoekt
        if getoond == 2:
            break
    return ", ".join(uit)


def _vorm_stap(zin, direct):
    if regelmatig(zin.inf):
        tips = ("Wie doet het? Neem de stam (het werkwoord zonder -er) en zet de uitgang erachter.",
                "je -e, tu -es, il/elle/on -e, nous -ons, vous -ez, ils/elles -ent.")
        kop = "-ER: DE STAM + DE UITGANG"
    else:
        tips = (f"‘{zin.inf}’ is onregelmatig: zeg het rijtje hardop tot je bij {zin.vnw} komt.",
                f"Het rijtje begint zo: {_begin_rijtje(zin)} …")
        kop = zin.inf.upper()
    if zin.je_mee:
        tips = tips + ("Voor een klinker of h wordt je: j'.",) if not zin.kies_ww else tips
    if zin.kies_ww:
        tips = ("Lees de Nederlandse zin. Maar let op: een leeftijd, honger, dorst en koud hébben in het Frans.",) + tips
        kop = "ÊTRE OF AVOIR?"
    wat = "de vorm, met je of j' ervoor," if zin.je_mee else "de vorm"
    met = ", avec je ou j' devant" if zin.je_mee else ""
    vraag = f"Typ {wat} van ‘{zin.inf}’." if direct and not zin.kies_ww else f"Typ nu {wat} in de zin."
    vraag_fr = (f"Écris la forme du verbe ‘{zin.inf}’{met}." if direct and not zin.kies_ww
                else f"Écris maintenant la forme dans la phrase{met}.")
    if zin.kies_ww and direct:
        vraag = f"Typ {wat} van être of avoir."
        vraag_fr = f"Écris la forme d'être ou d'avoir{met}."
    return Stap("vorm", "typ", vraag, juist=(zin.antwoord,), uitleg=f"In de zin komt ‘{zin.antwoord}’.",
                tips=tips, kop=kop, vraag_fr=vraag_fr)


def stappen(zin, stap_voor_stap=True):
    """De stappen voor deze zin; de laatste is altijd de vorm typen. Zonder stap_voor_stap alleen die laatste."""
    if not stap_voor_stap:
        return [_vorm_stap(zin, True)]
    uit = []
    if not zin.je_mee:
        uit.append(Stap("wie", "keuze", "Wie doet het?", PERSONEN, PERSONEN.index(next(
            p for p in PERSONEN if zin.vnw in p.split(", "))), _wie_uitleg(zin),
            ("Zoek het onderwerp vlak voor het gat.",
             "Een naam: il of elle. Twee namen of meer: ils of elles. ‘Ma sœur et moi’ = nous."),
            kop="WIE DOET HET?", vraag_fr="Qui fait l'action?"))
    if zin.kies_ww:
        avoir = zin.inf == "avoir"
        waarom = ("In het Frans héb je een leeftijd, honger, dorst of koud: avoir." if zin.leeftijd_val else
                  f"‘{zin.nl}’: {'hebben = avoir' if avoir else 'zijn = être'}.")
        uit.append(Stap("ww", "keuze", "Être (zijn) of avoir (hebben)? Lees de Nederlandse zin.",
                        ("être (zijn)", "avoir (hebben)"), 1 if avoir else 0, waarom,
                        ("Wat staat er in de Nederlandse zin: zijn of hebben?",
                         "Let op: een leeftijd, honger, dorst en koud hébben in het Frans (j'ai dix ans)."),
                        kop="ÊTRE OF AVOIR?", vraag_fr="Être ou avoir? Lis la phrase en néerlandais."))
    if regelmatig(zin.inf):
        s = stam(zin.inf)
        uit.append(Stap("stam", "typ", f"Typ de stam van ‘{zin.inf}’.", juist=(s,),
                        uitleg=f"De stam van ‘{zin.inf}’ is ‘{s}’: zonder -er.", voor="stam:",
                        tips=("De stam is het werkwoord zonder -er.", f"{zin.inf} → {s}…"),
                        kop="-ER: DE STAM + DE UITGANG", vraag_fr=f"Écris le radical du verbe ‘{zin.inf}’.",
                        voor_fr="radical:"))
        nr = UIT_NR[zin.persoon]
        extra = " (en een e voor -ons: de g blijft zacht)" if zin.persoon == 3 and s.endswith("g") else ""
        uit.append(Stap("uitgang", "keuze", f"Welke uitgang hoort bij {zin.vnw}?", UITGANGEN, nr,
                        f"Bij {zin.vnw}: {UITGANGEN[nr]}{extra}.",
                        ("Zeg het rijtje hardop: je parle, tu parles, il parle …",
                         "je -e, tu -es, il/elle/on -e, nous -ons, vous -ez, ils/elles -ent."),
                        kop="-ER: DE STAM + DE UITGANG", vraag_fr=f"Quelle terminaison va avec {zin.vnw}?"))
    if zin.je_mee and not zin.kies_ww:
        uit.append(Stap("elisie", "keuze", f"‘{zin.vorm}’ begint met een klinker of h. Wat schrijf je?",
                        (f"je {zin.vorm}", f"j'{zin.vorm}"), 1, "Voor een klinker of h wordt je: j'.",
                        ("Begint het werkwoord met a, e, i, o, u of h?", "Dan valt de e van je weg: j'."),
                        kop="JE OF J'?",
                        vraag_fr=f"‘{zin.vorm}’ commence par une voyelle ou un h. Qu'écris-tu?"))
    return uit + [_vorm_stap(zin, False)]


def diagnose_stap(zin, stap, antwoord):
    if nakijken_stap(stap, antwoord):
        return None
    if stap.naam == "vorm":
        return diagnose_vorm(zin, antwoord)
    if stap.naam == "wie":
        return "fr_ww_wie", TEKST["fr_ww_wie"]
    if stap.naam == "ww":
        return ("fr_avoir", TEKST["fr_avoir"]) if zin.leeftijd_val else \
            ("fr_etre_avoir", "Lees de Nederlandse zin nog eens: staat er zijn of hebben?")
    if stap.naam == "stam":
        g = A.normaal(antwoord)
        if g == zin.inf:
            return "fr_ww_stam", "Dat is het hele werkwoord. Haal -er eraf."
        return "fr_ww_stam", TEKST["fr_ww_stam"]
    if stap.naam == "uitgang":
        if zin.persoon == 5 and antwoord == 2:   # -ons? nee: dat is nous
            return "fr_ww_uitgang", "-ons hoort bij nous. Kijk wie het doet."
        return "fr_ww_uitgang", TEKST["fr_ww_uitgang"]
    if stap.naam == "elisie":
        return "fr_je_elisie", TEKST["fr_je_elisie"]
    return None


def kort(zin, stap):
    if stap.naam == "wie":
        return f"wie: {KORT[zin.persoon]}"
    if stap.naam == "ww":
        return zin.inf
    if stap.naam == "stam":
        return f"stam: {stap.juist[0]}"
    if stap.naam == "uitgang":
        return f"uitgang: {UITGANGEN[stap.juist]}"
    if stap.naam == "elisie":
        return "j'"
    return ""


def uitleg(zin):
    uit = []
    if zin.kies_ww and zin.nl:
        uit.append(T.tweetalig(f"‘{zin.nl}’ = ‘{zin.vol()}’", f"‘{zin.vol()}’"))
        if zin.leeftijd_val:
            uit.append("In het Frans héb je een leeftijd, honger, dorst of koud: avoir.")
    elif zin.o.lower() != zin.vnw:
        uit.append(f"‘{zin.o}’ is {zin.vnw}.")
    if regelmatig(zin.inf):
        s, nr = stam(zin.inf), UIT_NR[zin.persoon]
        uit.append(f"{zin.inf} → de stam {s} + {UITGANGEN[nr]} = {zin.vorm}")
    else:
        uit.append(f"{zin.inf}: {rijtje(zin.inf)}")
    if zin.je_mee and klinker(zin.vorm):
        uit.append(f"Voor een klinker of h wordt je: {met_je(zin.vorm)}.")
    if zin.noot:
        uit.append(zin.noot)
    elif ww(zin.inf).get("noot"):
        uit.append(ww(zin.inf)["noot"])
    return uit


# ---- de spiekbrief (voor alle onderwerpen van Werkwoorden) -------------------------------------------------------------
def _brief():
    uit = [("Frans: de werkwoorden (de tegenwoordige tijd)", "accent"), ("", ""),
           ("WIE DOET HET?", "accent"),
           ("  je · tu · il, elle, on · nous · vous · ils, elles", ""),
           ("  Léa = elle · Lucas = il · Léa et Emma = elles", "dim"),
           ("  on (we, men) = zoals il · vous = jullie of u", "dim"),
           ("", ""), ("-ER: DE STAM + DE UITGANG", "accent"),
           ("  de stam = het werkwoord zonder -er: parler → parl", ""),
           ("  je parle      nous parlons", ""),
           ("  tu parles     vous parlez", ""),
           ("  il parle      ils parlent", ""),
           ("  -e, -es, -e en -ent hoor je niet (stille uitgang)", "dim"),
           ("  manger, nager: nous mangeons, nous nageons", "dim"),
           ("", ""), ("JE OF J'?", "accent"),
           ("  voor een klinker of h: j'aime, j'habite, j'ai", "")]
    for inf in ONREGELMATIG:
        v = ww(inf)["vormen"]
        uit += [("", ""), (inf.upper(), "accent"),
                (f"  {met_je(v[0]):<14}nous {v[3]}", ""),
                (f"  tu {v[1]:<11}vous {v[4]}", ""),
                (f"  il {v[2]:<11}ils {v[5]}", "")]
    uit += [("", ""), ("ÊTRE OF AVOIR?", "accent"),
            ("  Ik ben elf jaar = J'ai onze ans (avoir!)", ""),
            ("  ook: j'ai faim, j'ai soif, j'ai froid", ""),
            ("  Het is mooi weer = Il fait beau (faire!)", "")]
    return uit


# ---- de onderwerpen ----------------------------------------------------------------------------------------------------
class _Werkwoorden(Onderwerp):
    """De basis: een zin met een gat, stap voor stap (invoer "werkwoord"), of kiezen (invoer "meerkeuze").
    Leerlijn: max_leerjaar, werkwoorden (infinitieven of "er"), vormen ("kies", "typ", "zijn_of_hebben"),
    stap_voor_stap."""
    denkfouten = DENKFOUTEN
    leerstof_tijdens_vraag = False   # het rijtje op de spiekbrief verklapt het antwoord: pas na de tips (F1)
    prefix = "fw"
    machine = None                   # deze module (de stappenhulp in terminal/werkwoord.py): onderaan gezet

    jaar_namen = JAAR_NAAM

    # ---- kiezen ----------------------------------------------------------------------------------------------------
    @staticmethod
    def werkwoorden(p):
        return [w["inf"] for w in lijst()["werkwoorden"] if w["leerjaar"] <= p["max_leerjaar"]
                and (w["inf"] in p["werkwoorden"] or w["groep"] in p["werkwoorden"])]

    @staticmethod
    def zinnen(inf, p, vast_alleen=False):
        """Alle zinnen voor dit werkwoord op dit niveau: FrZin (zonder kies_ww)."""
        d, mj = lijst(), p["max_leerjaar"]
        uit = []
        for z in d["vast"]:
            if z["ww"] == inf and z["leerjaar"] <= mj:
                uit.append(FrZin(z["o"], z["persoon"], z["vnw"], inf, z["rest"], z.get("nl", ""), z.get("noot", "")))
        if vast_alleen:
            return uit
        for z in d["vrij"]:
            if z["ww"] != inf or z["leerjaar"] > mj:
                continue
            woorden = {w.strip(".,!?").lower() for w in z["rest"].split()}
            for o in d["onderwerpen"]:
                if o["leerjaar"] > mj or o["o"] in z.get("niet", ()):
                    continue
                eigen = {w.lower() for w in o["o"].split() if w.lower() not in ("et", "le", "la", "les", "mon", "ma",
                                                                                  "mes", "moi")}
                if eigen & woorden:   # niet "Léa et Emma dansent avec Léa"
                    continue
                uit.append(FrZin(o["o"], o["persoon"], o["vnw"], inf, z["rest"], noot=z.get("noot", "")))
        return uit

    def groep(self, zin):
        return f"{self.prefix}/{bewaard_als(zin.inf)}/{zin.persoon}"

    def kies_onderwerp(self, gewichten, p, rng):
        groepen = [f"{self.prefix}/{bewaard_als(inf)}/{i}" for inf in self.werkwoorden(p) for i in range(6)]
        return {"onderwerp": rng.choices(groepen, weights=[gewichten.get(g, 1.0) for g in groepen], k=1)[0]}

    def onderwerp_van_sleutel(self, sleutel):
        delen = sleutel.split(":", 2)
        return delen[1] if len(delen) == 3 and delen[0] == self.id and delen[1].startswith(self.prefix + "/") else None

    def kies_zin(self, p, rng, data, past=lambda z: True, vast_alleen=False):
        """Een zin: eerst het werkwoord, dan de persoon (elke persoon even vaak), dan de zin. Een herhaling ("fw/jouer/3")
        houdt het werkwoord en de persoon als dat kan."""
        groep = (data or {}).get("onderwerp") or ""
        inf, persoon = None, None
        delen = groep.split("/")
        if len(delen) == 3 and delen[0] == self.prefix and van_groep(delen[1]) in self.werkwoorden(p) and delen[2].isdigit():
            inf, persoon = van_groep(delen[1]), int(delen[2])
        infs = [inf] if inf else self.werkwoorden(p)
        for _ in range(50):
            kandidaten = [z for z in self.zinnen(rng.choice(infs), p, vast_alleen) if past(z)]
            if not kandidaten:
                continue
            personen = sorted({z.persoon for z in kandidaten})
            pp = persoon if persoon in personen else rng.choice(personen)
            return rng.choice([z for z in kandidaten if z.persoon == pp])
        if inf:   # de herhaling past niet meer (een ander niveau): een gewone vraag
            return self.kies_zin(p, rng, None, past, vast_alleen)
        raise RuntimeError(f"geen zin voor {self.id}")

    def stel(self, zin, p, rng, vorm):
        d = {"onderwerp": self.groep(zin), "inf": zin.inf, "stap_voor_stap": p.get("stap_voor_stap", True),
             "soort": vorm, "zin": asdict(zin)}
        s = f"{self.id}:{self.groep(zin)}:{zin.tekst}"
        if vorm == "kies":
            andere = [f for f in dict.fromkeys(ww(zin.inf)["vormen"]) if f != zin.vorm]
            rng.shuffle(andere)
            return T.zet_talen(Vraag(self.id, s, f"Welke vorm past?   {zin.tekst}", zin.vorm, "", d,
                                     invoer="meerkeuze",
                                     **{x: y for x, y in meerkeuze([zin.vorm] + andere[:3], zin.vorm, rng).items()
                                        if x != "antwoord"}), f"{C.fr('vorm')}   {zin.tekst_fr}")
        # de zin is al Frans: de stappen (en de haakjes bij être of avoir) hebben een Franse vorm (#180)
        return T.zet_talen(Vraag(self.id, s, zin.tekst, zin.antwoord, "", d, invoer="werkwoord", model=zin),
                           {"tekst": zin.tekst_fr})

    def maak_met(self, p, rng, data=None):
        vorm = rng.choice(p["vormen"])
        if vorm == "kies":   # kiezen: geen gat met je (j'ai): de keuzes zijn alleen vormen
            zin = self.kies_zin(p, rng, data, lambda z: not z.je_mee)
        elif vorm == "zijn_of_hebben":
            zin = self.kies_zin(p, rng, data, zijn_of_hebben, vast_alleen=True)
            zin = FrZin(**{**asdict(zin), "kies_ww": True})
        else:
            zin = self.kies_zin(p, rng, data)
        return self.stel(zin, p, rng, vorm)

    # ---- nakijken ----------------------------------------------------------------------------------------------------
    def lees_vraag(self, v, tekst):
        if v.invoer == "meerkeuze":
            return super().lees_vraag(v, tekst)
        return A.normaal(tekst) or None

    def nakijken(self, v, getal):
        if v.invoer == "meerkeuze":
            return getal == v.antwoord
        return self.machine.nakijken(self.machine.zin_van(v), getal)

    def diagnose(self, v, getal):
        return self.machine.diagnose_vorm(self.machine.zin_van(v), getal)

    # ---- uitleg en hulp ----------------------------------------------------------------------------------------------
    def uitleg(self, v):
        return self.machine.uitleg(self.machine.zin_van(v))

    def tips(self, v):
        return list(self.machine.stappen(self.machine.zin_van(v), False)[0].tips)

    def tip(self, v):
        return self.tips(v)[0]

    def spiekbrief(self):
        return self.machine._brief()

    def kop_op_spiekbrief(self, v):
        kop = v.data.get("spiek_kop") or self.machine.stappen(self.machine.zin_van(v), False)[0].kop
        return kop if kop in {t for t, rol in self.machine._brief() if rol == "accent"} else None


class EtreAvoir(_Werkwoorden):
    id = "frans.werkwoorden.etre_avoir"
    naam = "Être en avoir"
    omschrijving = "être (zijn) en avoir (hebben) in een zin; zijn of hebben?"


class Er(_Werkwoorden):
    id = "frans.werkwoorden.er"
    naam = "Werkwoorden op -er"
    omschrijving = "parler, jouer, aimer …: de stam + de uitgang, stap voor stap"


class AllerFaire(_Werkwoorden):
    id = "frans.werkwoorden.aller_faire"
    naam = "Aller en faire"
    omschrijving = "aller (gaan) en faire (doen, maken) in een zin"


class WieDoetHet(_Werkwoorden):
    """Kies het onderwerp bij een vorm: ___ jouons au foot. → Nous (onderwerp en persoonsvorm laten overeenkomen)."""
    id = "frans.werkwoorden.wie"
    naam = "Wie doet het?"
    omschrijving = "het onderwerp dat bij de vorm past (___ jouons → nous)"
    prefix = "fwo"

    def maak_met(self, p, rng, data=None):
        zin = self.kies_zin(p, rng, data)
        vorm = zin.vorm
        d = lijst()
        juist = "J'" if zin.persoon == 0 and klinker(vorm) else hoofdletter(zin.o)
        andere, personen = [], {zin.persoon}
        kandidaten = [o for o in d["onderwerpen"] if o["leerjaar"] <= p["max_leerjaar"]]
        rng.shuffle(kandidaten)
        kandidaten.sort(key=lambda o: o["o"] != o["vnw"])   # eerst de voornaamwoorden, dan namen
        for o in kandidaten:
            vo = ww(zin.inf)["vormen"][o["persoon"]]
            if o["persoon"] in personen or vo == vorm:
                continue
            andere.append("J'" if o["persoon"] == 0 and klinker(vo) else hoofdletter(o["o"]))
            personen.add(o["persoon"])
            if len(andere) == 3:
                break
        tekst = f"Welk onderwerp past?   {GAT} {vorm} {zin.rest}"
        d_ = {"onderwerp": self.groep(zin), "inf": zin.inf, "soort": "wie", "zin": asdict(zin)}
        v = Vraag(self.id, f"{self.id}:{self.groep(zin)}:{zin.tekst}", tekst, juist, "", d_, invoer="meerkeuze",
                  **{x: y for x, y in meerkeuze([juist] + andere, juist, rng).items() if x != "antwoord"})
        return T.zet_talen(v, f"{C.fr('onderwerp')}   {GAT} {vorm} {zin.rest}")

    def diagnose(self, v, getal):
        zin = zin_van(v)
        o = next((x for x in lijst()["onderwerpen"] if hoofdletter(x["o"]) == getal), None)
        if not o or getal == "J'":
            return None
        vorm = ww(zin.inf)["vormen"][o["persoon"]]
        return "fr_ww_persoon", f"Met {getal} wordt het ‘{hoofdletter(met_je(vorm)) if o['persoon'] == 0 else getal + ' ' + vorm}’, niet ‘{zin.vorm}’."

    def uitleg(self, v):
        zin = zin_van(v)
        return [f"{zin.vol()}", f"‘{zin.vorm}’ hoort bij {KORT[zin.persoon]}."] + \
            ([f"‘{zin.o}’ is {zin.vnw}."] if zin.o.lower() != zin.vnw else [])

    def tips(self, v):
        return ["Kijk naar de uitgang van het werkwoord: bij wie hoort ze?",
                "-ons hoort bij nous, -ez bij vous, -ent bij ils of elles."]


class Tabel(_Werkwoorden):
    """Vervoeg in een tabel: de 6 vormen van één werkwoord (de invultabel B4 met letters, invoer "frans_tabel")."""
    id = "frans.werkwoorden.tabel"
    naam = "Vervoegen in een tabel"
    omschrijving = "de zes vormen van één werkwoord in een tabel"
    prefix = "fwt"

    @staticmethod
    def koppen(inf):
        v = ww(inf)["vormen"]
        return ["j'" if klinker(v[0]) else "je", "tu", "il, elle, on", "nous", "vous", "ils, elles"]

    def kies_onderwerp(self, gewichten, p, rng):
        groepen = [f"{self.prefix}/{bewaard_als(inf)}" for inf in self.werkwoorden(p)]
        return {"onderwerp": rng.choices(groepen, weights=[gewichten.get(g, 1.0) for g in groepen], k=1)[0]}

    def maak_met(self, p, rng, data=None):
        groep = (data or {}).get("onderwerp") or ""
        infs = self.werkwoorden(p)
        inf = van_groep(groep.partition("/")[2])
        inf = inf if inf in infs else rng.choice(infs)
        vormen = ww(inf)["vormen"]
        gegeven = set(rng.sample(range(6), p.get("gegeven", 0)))
        tabel = Invultabel(self.koppen(inf), [[vormen[i] if i in gegeven else None] for i in range(6)])
        juist = "; ".join(vormen[i] for i in range(6) if i not in gegeven)
        d = {"onderwerp": f"{self.prefix}/{bewaard_als(inf)}", "inf": inf, "soort": "tabel", "gegeven": sorted(gegeven)}
        v = Vraag(self.id, f"{self.id}:{d['onderwerp']}:{sorted(gegeven)}",
                  f"Vervoeg ‘{inf}’ = {ww(inf)['nl']}.", juist, "", d, invoer="frans_tabel", model=tabel)
        # Normaal: de betekenis blijft erbij; Moeilijk: alleen Frans (#180)
        return T.zet_talen(v, f"{C.fr('vervoeg', inf)[:-1]} ({ww(inf)['nl']}).", C.fr("vervoeg", inf))

    def leeg(self, v):
        return [i for i in range(6) if i not in v.data["gegeven"]]

    def lees_vraag(self, v, tekst):
        delen = [A.normaal(t) for t in (tekst or "").split(";")]
        return "; ".join(delen) if len(delen) == len(self.leeg(v)) and all(delen) else None

    def cel_juist(self, v, nr, tekst):
        """Is het nr-de lege vakje juist (ook met j' of het onderwerp ervoor)?"""
        i = self.leeg(v)[nr]
        vorm = ww(v.data["inf"])["vormen"][i]
        juist = [vorm] + ([met_je(vorm)] if i == 0 else [f"{w} {vorm}" for w in PERSONEN[i].split(", ")])
        return any(_gelijk(A.normaal(tekst), j) for j in juist)

    def _zin(self, v, i):
        vnw = ("je", "tu", "il", "nous", "vous", "ils")[i]
        return FrZin(vnw, i, vnw, v.data["inf"], "")

    def nakijken(self, v, getal):
        delen = (getal or "").split(";")
        return len(delen) == len(self.leeg(v)) and all(self.cel_juist(v, n, t) for n, t in enumerate(delen))

    def diagnose(self, v, getal):
        for n, t in enumerate((getal or "").split(";")):
            if n < len(self.leeg(v)) and not self.cel_juist(v, n, t):
                i = self.leeg(v)[n]
                g = A.normaal(t)
                for w in PERSONEN[i].split(", ") if i else ():   # elle parlet → parlet
                    g = g[len(w) + 1:] if g.startswith(w + " ") else g
                d = diagnose_vorm(self._zin(v, i), g)
                if d:
                    tekst = d[1].replace(" Wie doet het hier?", "")
                    if tekst.startswith("Bij "):
                        return d[0], tekst
                    bijna, _, rest = tekst.rpartition("Bijna! ")   # "Bijna! Bij je: let op …"
                    return d[0], f"{bijna}{_}Bij {KORT[i]}: {rest[:1].lower()}{rest[1:]}"
                return None
        return None

    def uitleg(self, v):
        inf = v.data["inf"]
        uit = [f"{inf}: {rijtje(inf)}"]
        if regelmatig(inf):
            uit.append(f"De stam {stam(inf)} + -e, -es, -e, -ons, -ez, -ent.")
        if ww(inf).get("noot"):
            uit.append(ww(inf)["noot"])
        return uit

    def tips(self, v):
        inf = v.data["inf"]
        if regelmatig(inf):
            return [f"Zoek de stam: {inf} zonder -er.", "je -e, tu -es, il/elle/on -e, nous -ons, vous -ez, ils/elles -ent."]
        return [f"‘{inf}’ is onregelmatig: zeg het rijtje hardop.", f"Het begint zo: {rijtje(inf).split(', tu')[0]} …"]

    def kop_op_spiekbrief(self, v):
        inf = v.data["inf"]
        return "-ER: DE STAM + DE UITGANG" if regelmatig(inf) else inf.upper()


_Werkwoorden.machine = sys.modules[__name__]

ETRE_AVOIR, ER, ALLER_FAIRE, WIE, TABEL = EtreAvoir(), Er(), AllerFaire(), WieDoetHet(), Tabel()
ONDERWERPEN = (ETRE_AVOIR, ER, ALLER_FAIRE, WIE, TABEL)
