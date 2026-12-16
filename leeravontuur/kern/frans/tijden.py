"""Frans › Werkwoorden (F4, 0.69; werk/afgewerkt/frans/werkwoorden.md): de nabije toekomst en de passé composé.
Zonder curses.

- De lijst is die van F3 (inhoud/frans/werkwoorden.json): per werkwoord ook het deelwoord en het hulpwerkwoord, per
  vrije zin de tijden waarin hij klopt (`tijden`: p = nu, f = Demain + de nabije toekomst, c = Hier + de passé
  composé).
- Een tijd is twee woorden: *allons jouer*, *ai mangé*, *est allée*. Het gat neemt ze allebei; het onderwerp staat
  ervoor (bij je: *j'* als het eerste woord met een klinker begint, dus het kind typt nooit je of j').
- Stap voor stap (terminal/werkwoord.py, `machine` = deze module): wie doet het? → (passé composé) avoir of être? →
  het eerste woord → het tweede woord → alles typen. Tab = meteen typen.
- Akkoord bij être (elle est allée): op het 6de juist ook zonder (de uitleg zegt het), op Moeilijk niet ("Bijna!").
  Bij je, tu, nous, vous en on is elke vorm juist: je weet niet of het een jongen of een meisje is.
"""

import random
import sys
from dataclasses import asdict, dataclass

from ..modellen import meerkeuze
from ..onderwerp import Vraag
from ..taal.werkwoorden import GAT, Stap
from . import accenten as A
from . import consignes as C
from . import taalniveau as T
from . import werkwoorden as F
from .werkwoorden import KORT, PERSONEN, hoofd, klinker, lijst, regelmatig, stam, ww

LIJST = F.LIJST
FRANS = True
KOFSCHIP = ""
TIJDWOORD = {"f": "Demain,", "c": "Hier,"}
TIJD_NAAM = {"p": "nu (présent)", "f": "de nabije toekomst (futur proche)",
             "c": "de verleden tijd (passé composé)"}
TIJD_KORT = {"p": "nu", "f": "de nabije toekomst", "c": "de passé composé"}
# Frans in het Frans (#180): de tijden in het Frans (Moeilijk: de keuzes bij Welke tijd?) en kort (in een opdracht)
TIJD_FR = {"p": "le présent", "f": "le futur proche", "c": "le passé composé"}
TIJD_FR_KORT = {"p": "présent", "f": "futur proche", "c": "passé composé"}

DENKFOUTEN = {
    "fr_futur_infinitief": "na aller een vervoegde vorm of een deelwoord in plaats van de infinitief (je vais mange)",
    "fr_futur_zonder_aller": "de nabije toekomst zonder aller, of zonder het tweede woord (je mange)",
    "fr_pc_hulpww": "de passé composé zonder avoir of être (j'mangé), of zonder het deelwoord",
    "fr_pc_avoir_etre": "avoir in plaats van être of omgekeerd (je suis mangé, j'ai allé)",
    "fr_pc_deelwoord": "na avoir of être de infinitief of een vervoegde vorm (j'ai manger, j'ai mange)",
    "fr_pc_onregelmatig": "een deelwoord op -é bij être, avoir of faire (j'ai faisé)",
    "fr_pc_akkoord": "het deelwoord past zich niet aan bij être (elle est allé), of wel bij avoir (elle a mangée)",
    "fr_tijd_aller_plaats": "aller + een plaats gezien als de nabije toekomst (je vais à l'école)",
    "fr_tijd_geen_deelwoord": "avoir of être + iets gezien als de passé composé (j'ai un chien)",
    "fr_tijd_kijk": "een andere tijd gekozen",
}
for _c in ("fr_accent", "fr_ww_persoon", "fr_ww_stil", "fr_on", "fr_ww_onregelmatig", "fr_ww_wie", "fr_ent_uitspraak",
           "fr_ww_nl_t", "fr_je_elisie", "fr_je_vergeten"):
    DENKFOUTEN[_c] = F.DENKFOUTEN[_c]

TEKST = {
    "fr_futur_infinitief": "Na aller komt het hele werkwoord (de infinitief), net als in het Nederlands: ik ga eten.",
    "fr_futur_tweede": "Er ontbreekt nog een woord: na aller komt het hele werkwoord (ik ga eten).",
    "fr_futur_zonder_aller": "De nabije toekomst heeft twee woorden: een vorm van aller + het hele werkwoord.",
    "fr_pc_hulpww": "De passé composé heeft twee woorden: avoir (of être) + het deelwoord, zoals ik heb gespeeld.",
    "fr_pc_dw_mist": "Er ontbreekt nog een woord: na avoir of être komt het deelwoord (ik heb gespeeld).",
    "fr_pc_avoir_etre": "Aller en arriver krijgen être (je suis allé), net als een paar andere. De meeste werkwoorden krijgen "
                        "avoir.",
    "fr_pc_deelwoord": "Na avoir of être komt het deelwoord: bij -er wordt het -é (parler → parlé).",
    "fr_je_geen_elisie": "Alleen voor een klinker of h wordt je: j'. Hier blijft het je.",
    "fr_pc_deelwoord_onr": "Na avoir of être komt het deelwoord, niet het hele werkwoord of een vorm van nu.",
    "fr_pc_futur": "Dat is de nabije toekomst (aller + …). Na ‘Hier’ hoort de passé composé: avoir of être + het "
                   "deelwoord.",
    "fr_futur_pc": "Dat is de passé composé (avoir of être + …). Na ‘Demain’ hoort de nabije toekomst: aller + het "
                   "hele werkwoord.",
    "fr_pc_onregelmatig": "Dit werkwoord heeft een eigen deelwoord, niet op -é. Kijk in de tips.",
    "fr_pc_akkoord_etre": "Bijna! Met être past het deelwoord zich aan het onderwerp aan (elle → -e, ils → -s).",
    "fr_pc_akkoord_avoir": "Bijna! Met avoir verandert het deelwoord niet: geen -e of -s erbij.",
    "fr_tijd_aller_plaats": "Na aller staat hier een plaats, geen werkwoord: dat is gewoon nu (ik ga naar school).",
    "fr_tijd_kijk": "Kijk naar de werkwoorden: aller + infinitief = toekomst, avoir of être + deelwoord = "
                    "passé composé.",
}


# ---- de lijst --------------------------------------------------------------------------------------------------------
def deelwoord(inf):
    return ww(inf)["deelwoord"]


def hulp(inf):
    return ww(inf)["hulp"]


def akkoord(inf, persoon, vnw):
    """Alle juiste deelwoorden (bij être past het zich aan: elle est allée; bij je, tu, nous, vous, on weet je het
    geslacht niet)."""
    d = deelwoord(inf)
    if hulp(inf) != "être":
        return (d,)
    if vnw == "il":
        return (d,)
    if vnw == "elle":
        return (d + "e",)
    if vnw == "ils":
        return (d + "s",)
    if vnw == "elles":
        return (d + "es",)
    if persoon in (0, 1):
        return (d, d + "e")
    if persoon == 3:
        return (d + "s", d + "es")
    return (d, d + "e", d + "s", d + "es")   # vous (ook u), on


def tijden(z):
    return z.get("tijden", "pfc")


# ---- een zin met een gat van twee woorden -------------------------------------------------------------------------
@dataclass(frozen=True)
class TijdZin:
    o: str              # het onderwerp zoals in de zin ("Léa", "je", "Mes parents")
    persoon: int        # 0 je … 5 ils/elles
    vnw: str
    inf: str
    rest: str
    tijd: str           # "f" (de nabije toekomst) of "c" (de passé composé)
    van: str = ""       # Omzetten: de tijd van de bronzin ("p", "f" of "c"); leeg = geen bronzin
    streng: bool = False   # het akkoord bij être moet juist zijn (Moeilijk)
    noot: str = ""

    omzetten = False    # (de stappenhulp van Werkwoordspelling: dat is iets anders, de bronzin staat in `boven`)
    kies_ww = False

    @property
    def je_mee(self):
        """Neemt het gat je mee? Bij je in de passé composé (j'ai joué, je suis allé): anders verklapt j' of je in de
        zin al avoir of être. In de nabije toekomst staat je in de zin (je vais: nooit j')."""
        return self.persoon == 0 and self.tijd == "c"

    # -- de twee woorden
    @property
    def eerste(self):
        return ww("aller" if self.tijd == "f" else hulp(self.inf))["vormen"][self.persoon]

    @property
    def tweedes(self):
        """De juiste tweede woorden (het eerste is het mooiste)."""
        return (self.inf,) if self.tijd == "f" else akkoord(self.inf, self.persoon, self.vnw)

    @property
    def tweede(self):
        return self.tweedes[0]

    @property
    def vorm(self):
        return f"{self.eerste} {self.tweede}"

    @property
    def antwoord(self):
        return F.met_je(self.vorm) if self.je_mee else self.vorm

    def antwoorden(self):
        """Wat het kind mag typen: de juiste vormen, met je of j' ervoor als het gat je meeneemt."""
        return [F.met_je(j) for j in self.juiste()] if self.je_mee else self.juiste()

    def juiste(self):
        uit = [f"{self.eerste} {t}" for t in self.tweedes]
        if not self.streng and hulp(self.inf) == "être" and self.tijd == "c":
            d = deelwoord(self.inf)
            uit += [f"{self.eerste} {d}{x}" for x in ("", "e", "s", "es") if f"{self.eerste} {d}{x}" not in uit]
        return uit

    # -- de zin
    def _o_in_zin(self, tijdwoord):
        if self.persoon == 0:
            return "j'" if klinker(self.eerste) else "je"
        o = self.o
        if tijdwoord and o.lower() in ("je", "tu", "il", "elle", "on", "nous", "vous", "ils", "elles") or \
                o.split()[0] in ("Mon", "Ma", "Mes", "Le", "La", "Les"):
            o = o[:1].lower() + o[1:] if tijdwoord else o
        return o

    @property
    def voor(self):
        tw = TIJDWOORD[self.tijd]
        return tw if self.je_mee else f"{tw} {self._o_in_zin(tw)}"

    @property
    def na(self):
        return self.rest

    @property
    def haakjes(self):
        return f"je + {self.inf}" if self.je_mee else self.inf

    @property
    def boven(self):
        """Omzetten: de bronzin, boven de zin met het gat ("Zet om: Je mange une pomme.")."""
        if not self.van:
            return ""
        return f"Zet om: {zin_in_tijd(self, self.van)}"

    @property
    def boven_fr(self):
        """Omzetten in het Frans (#180): "Transforme: Je mange une pomme." """
        return f"Transforme: {zin_in_tijd(self, self.van)}" if self.van else ""

    @property
    def onder(self):
        return ""

    @property
    def zin(self):
        sep = "" if self.voor.endswith("'") else " "
        return f"{self.voor}{sep}{GAT} {self.rest}".replace(f"{GAT} .", f"{GAT}.")

    @property
    def tekst(self):
        return f"{self.zin} ({self.haakjes})"

    tekst_fr = tekst   # al Frans (#180)

    def vol(self, vorm=None):
        vorm = self.antwoord if vorm is None else vorm
        sep = "" if self.voor.endswith("'") else " "
        return f"{self.voor}{sep}{vorm} {self.rest}"


def zin_in_tijd(z, tijd, met_tijdwoord=True):
    """De volledige zin in een tijd: p = nu (zonder tijdwoord), f of c (met Demain/Hier als met_tijdwoord)."""
    if tijd == "p":
        vorm = ww(z.inf)["vormen"][z.persoon]
        voor = ("J'" if klinker(vorm) else "Je") if z.persoon == 0 else hoofd(z.o)
        sep = "" if voor.endswith("'") else " "
        return f"{voor}{sep}{vorm} {z.rest}"
    t = TijdZin(z.o, z.persoon, z.vnw, z.inf, z.rest, tijd)
    if met_tijdwoord:
        return t.vol()
    voor = ("J'" if klinker(t.eerste) else "Je") if z.persoon == 0 else hoofd(z.o)
    sep = "" if voor.endswith("'") else " "
    return f"{voor}{sep}{t.vorm} {z.rest}"


def zin_van(v):
    return v.model if isinstance(v.model, TijdZin) else TijdZin(**v.data["zin"])


# ---- nakijken ----------------------------------------------------------------------------------------------------------
def _gelijk(a, b):
    return F._gelijk(a, b)


def _kaal(zin, g):
    """Het getypte zonder onderwerp ervoor (j'ai mangé → ai mangé, léa est allée → est allée)."""
    for voor in ("j'", "je ", f"{zin.vnw} ", f"{zin.o.lower()} "):
        if g.startswith(voor) and len(g) > len(voor):
            return g[len(voor):].strip()
    return g


def nakijken(zin, getypt):
    g = A.normaal(getypt)
    if zin.je_mee:   # je of j' hoort erbij
        return any(_gelijk(g, j) for j in zin.antwoorden())
    return any(_gelijk(_kaal(zin, g), j) for j in zin.juiste())


def nakijken_stap(stap, antwoord):
    return F.nakijken_stap(stap, antwoord)


def _eerste_fout(zin, a):
    """Een fout eerste woord (de vorm van aller, avoir of être): de melding van F3."""
    inf = "aller" if zin.tijd == "f" else hulp(zin.inf)
    d = F.diagnose_vorm(F.FrZin(zin.o, zin.persoon, zin.vnw, inf, zin.rest), a)
    return d


def diagnose_vorm(zin, getypt):
    """(code, wat het programma zegt) bij een fout antwoord, of None. Zegt het antwoord niet."""
    g = A.normaal(getypt)
    if not g or nakijken(zin, g):
        return None
    kaal = _kaal(zin, g)
    if zin.je_mee:
        if any(A.zonder_accent(g) == A.zonder_accent(A.normaal(j)) for j in zin.antwoorden()):
            return "fr_accent", F.TEKST["fr_accent"]
        if any(A.zonder_accent(kaal) == A.zonder_accent(j) for j in zin.juiste()):   # de vorm klopt, je niet
            if kaal == g:
                return "fr_je_vergeten", F.TEKST["fr_je_vergeten"]
            if klinker(zin.eerste):
                return "fr_je_elisie", F.TEKST["fr_je_elisie"]
            return "fr_je_elisie", TEKST["fr_je_geen_elisie"]
    elif any(A.zonder_accent(kaal) == A.zonder_accent(j) for j in zin.juiste()):
        return "fr_accent", F.TEKST["fr_accent"]
    woorden = kaal.split()
    if zin.tijd == "f":
        return _diagnose_futur(zin, woorden)
    return _diagnose_pc(zin, woorden)


def _diagnose_futur(zin, woorden):
    aller = ww("aller")["vormen"]
    if len(woorden) == 1:
        w = woorden[0]
        if w in aller:
            return "fr_futur_infinitief", TEKST["fr_futur_tweede"]
        return "fr_futur_zonder_aller", TEKST["fr_futur_zonder_aller"]
    a, b = woorden[0], " ".join(woorden[1:])
    if a not in aller and (a in ww("avoir")["vormen"] or a in ww("être")["vormen"]):
        return "fr_tijd_kijk", TEKST["fr_futur_pc"]
    if a not in aller:
        if a in ww(zin.inf)["vormen"] or a == zin.inf:
            return "fr_futur_zonder_aller", TEKST["fr_futur_zonder_aller"]
        return None
    if a != zin.eerste:
        return _eerste_fout(zin, a)
    if b != zin.inf:
        return "fr_futur_infinitief", TEKST["fr_futur_infinitief"]
    return None


def _diagnose_pc(zin, woorden):
    av, et = ww("avoir")["vormen"], ww("être")["vormen"]
    goed_hulp = av if hulp(zin.inf) == "avoir" else et
    ander_hulp = et if hulp(zin.inf) == "avoir" else av
    d = deelwoord(zin.inf)
    varianten = {d, d + "e", d + "s", d + "es"}
    if len(woorden) == 1:
        w = woorden[0]
        if w in goed_hulp or w in ander_hulp:
            return "fr_pc_hulpww", TEKST["fr_pc_dw_mist"]
        return "fr_pc_hulpww", TEKST["fr_pc_hulpww"]
    a, b = woorden[0], " ".join(woorden[1:])
    if a in ww("aller")["vormen"] and a not in goed_hulp and b == zin.inf:
        return "fr_tijd_kijk", TEKST["fr_pc_futur"]
    if a in ander_hulp and a not in goed_hulp:
        return "fr_pc_avoir_etre", TEKST["fr_pc_avoir_etre"]
    if a not in goed_hulp:
        return None
    if a != zin.eerste:
        return _eerste_fout(zin, a)
    if b in varianten:   # het juiste deelwoord, het akkoord niet
        return "fr_pc_akkoord", TEKST["fr_pc_akkoord_etre" if hulp(zin.inf) == "être" else "fr_pc_akkoord_avoir"]
    if b == zin.inf or b in ww(zin.inf)["vormen"]:
        return "fr_pc_deelwoord", TEKST["fr_pc_deelwoord" if regelmatig(zin.inf) else "fr_pc_deelwoord_onr"]
    if not regelmatig(zin.inf) and A.zonder_accent(b).endswith("e") and b not in varianten:
        return "fr_pc_onregelmatig", TEKST["fr_pc_onregelmatig"]
    return None


# ---- de stappen ----------------------------------------------------------------------------------------------------------
def _wie(zin):
    return F.stappen(F.FrZin(zin.o, zin.persoon, zin.vnw, "parler", zin.rest))[0]


def _vorm_stap(zin, direct):
    if zin.tijd == "f":
        tips = ("De nabije toekomst = een vorm van aller + het hele werkwoord (de infinitief).",
                "aller: je vais, tu vas, il va, nous allons, vous allez, ils vont.")
        kop = "DE NABIJE TOEKOMST"
    else:
        h = hulp(zin.inf)
        tips = (f"De passé composé = {h} + het deelwoord.",
                "-er → -é: parler → parlé." if regelmatig(zin.inf) else
                "Eigen deelwoorden: être → été, avoir → eu, faire → fait, aller → allé.")
        if h == "être":
            tips += ("Met être past het deelwoord zich aan: elle est allée, ils sont allés.",)
        kop = "DE PASSÉ COMPOSÉ"
    met = ", met je of j' ervoor" if zin.je_mee else ""
    if zin.je_mee:
        tips += ("Het gat begint met je. Voor een klinker of h wordt je: j' (j'ai joué).",)
    vraag = (f"Typ de twee woorden van ‘{zin.inf}’ in {TIJD_KORT[zin.tijd]}{met}." if direct
             else f"Typ nu de twee woorden in de zin{met}.")
    met_fr = ", avec je ou j' devant" if zin.je_mee else ""
    vraag_fr = (f"Écris les deux mots du verbe ‘{zin.inf}’ au {TIJD_FR_KORT[zin.tijd]}{met_fr}." if direct
                else f"Écris maintenant les deux mots dans la phrase{met_fr}.")
    return Stap("vorm", "typ", vraag, juist=tuple(zin.antwoorden()), uitleg=f"In de zin komt ‘{zin.antwoord}’.",
                tips=tips, kop=kop, vraag_fr=vraag_fr)


def _met_onderwerp(zin, w):
    """Het eerste woord, ook met het onderwerp ervoor (je vais, j'ai, nous allons, léa va): ook juist in een stap."""
    uit = [w, f"{zin.vnw} {w}", f"{zin.o.lower()} {w}"]
    if zin.persoon == 0:
        uit.append(F.met_je(w))
    return tuple(dict.fromkeys(uit))


def stappen(zin, stap_voor_stap=True):
    if not stap_voor_stap:
        return [_vorm_stap(zin, True)]
    uit = [_wie(zin)]
    if zin.tijd == "f":
        uit.append(Stap("eerste", "typ", f"Typ de vorm van aller bij {zin.vnw}.", juist=_met_onderwerp(zin, zin.eerste),
                        uitleg=f"aller bij {zin.vnw}: {zin.eerste}.", voor="aller:",
                        tips=("Zeg het rijtje van aller hardop.",
                              "je vais, tu vas, il va, nous allons, vous allez, ils vont."),
                        kop="DE NABIJE TOEKOMST", vraag_fr=f"Écris la forme d'aller avec {zin.vnw}."))
        opties = list(dict.fromkeys([zin.inf, ww(zin.inf)["vormen"][zin.persoon], deelwoord(zin.inf)]))
        random.Random(f"{zin.inf}/{zin.persoon}/{zin.rest}").shuffle(opties)   # vast per zin, niet altijd de eerste
        uit.append(Stap("tweede", "keuze", "Wat komt er na aller?", tuple(opties), opties.index(zin.inf),
                        f"Na aller komt het hele werkwoord: {zin.inf}.",
                        ("Denk aan het Nederlands: ik ga eten, niet ik ga eet.",
                         "Het hele werkwoord eindigt op -er, -ir of -re."), kop="DE NABIJE TOEKOMST",
                        vraag_fr="Qu'est-ce qui vient après aller?"))
    else:
        h = hulp(zin.inf)
        uit.append(Stap("hulp", "keuze", f"Avoir of être bij ‘{zin.inf}’?", ("avoir", "être"),
                        0 if h == "avoir" else 1,
                        "Aller en arriver krijgen être." if h == "être" else "De meeste werkwoorden krijgen avoir.",
                        ("De meeste werkwoorden krijgen avoir: j'ai joué.",
                         "Aller en arriver krijgen être: je suis allé, je suis arrivé."), kop="DE PASSÉ COMPOSÉ",
                        vraag_fr=f"Avoir ou être avec ‘{zin.inf}’?"))
        uit.append(Stap("eerste", "typ", f"Typ de vorm van {h} bij {zin.vnw}.", juist=_met_onderwerp(zin, zin.eerste),
                        uitleg=f"{h} bij {zin.vnw}: {zin.eerste}.", voor=f"{h}:",
                        tips=(f"Zeg het rijtje van {h} hardop.", F.rijtje(h) + "."), kop=h.upper(),
                        vraag_fr=f"Écris la forme du verbe {h} avec {zin.vnw}."))
        uit.append(Stap("tweede", "typ", f"Typ het deelwoord van ‘{zin.inf}’.", juist=tuple(
            t.split(" ", 1)[1] for t in zin.juiste()), uitleg=f"Het deelwoord van ‘{zin.inf}’: {zin.tweede}.",
            voor="deelwoord:",
            tips=("-er → -é: parler → parlé." if regelmatig(zin.inf) else
                  "Eigen deelwoorden: été (être), eu (avoir), fait (faire), allé (aller).",)
            + (("Met être past het deelwoord zich aan: elle → -e, ils → -s, elles → -es.",) if h == "être" else ()),
            kop="DE PASSÉ COMPOSÉ", vraag_fr=f"Écris le participe passé du verbe ‘{zin.inf}’.", voor_fr="participe:"))
        if zin.je_mee and klinker(zin.eerste):
            uit.append(Stap("elisie", "keuze", f"‘{zin.eerste}’ begint met een klinker. Wat schrijf je?",
                            (f"je {zin.eerste}", f"j'{zin.eerste}"), 1, "Voor een klinker of h wordt je: j'.",
                            ("Begint het woord met a, e, i, o, u of h?", "Dan valt de e van je weg: j'."),
                            kop="JE OF J'?",
                            vraag_fr=f"‘{zin.eerste}’ commence par une voyelle. Qu'écris-tu?"))
    return uit + [_vorm_stap(zin, False)]


def diagnose_stap(zin, stap, antwoord):
    if nakijken_stap(stap, antwoord):
        return None
    if stap.naam == "vorm":
        return diagnose_vorm(zin, antwoord)
    if stap.naam == "wie":
        return "fr_ww_wie", F.TEKST["fr_ww_wie"]
    if stap.naam == "eerste":
        return _eerste_fout(zin, _kaal(zin, A.normaal(antwoord)))
    if stap.naam == "elisie":
        return "fr_je_elisie", F.TEKST["fr_je_elisie"]
    if stap.naam == "tweede" and zin.tijd == "f":
        return "fr_futur_infinitief", TEKST["fr_futur_infinitief"]
    if stap.naam == "tweede":   # via de hele vorm: eerst het accent (cherche = cherché zonder accent: "Bijna!")
        vorm = f"{zin.eerste} {A.normaal(antwoord)}"
        return diagnose_vorm(zin, F.met_je(vorm) if zin.je_mee else vorm)
    if stap.naam == "hulp":
        return "fr_pc_avoir_etre", TEKST["fr_pc_avoir_etre"]
    return None


def kort(zin, stap):
    if stap.naam == "wie":
        return f"wie: {KORT[zin.persoon]}"
    if stap.naam == "hulp":
        return hulp(zin.inf)
    if stap.naam == "eerste":
        return zin.eerste
    if stap.naam == "tweede":
        return zin.tweede
    if stap.naam == "elisie":
        return F.met_je(zin.eerste)
    return ""


def uitleg(zin):
    uit = []
    if zin.van:
        uit.append(f"{zin_in_tijd(zin, zin.van)} → {zin.vol()}")
    if zin.o.lower() not in (zin.vnw, "je") and zin.persoon:
        uit.append(f"‘{zin.o}’ is {zin.vnw}.")
    if zin.tijd == "f":
        uit.append(f"De nabije toekomst: aller ({zin.eerste}) + het hele werkwoord ({zin.inf}).")
    else:
        h = hulp(zin.inf)
        uit.append(f"De passé composé: {h} ({zin.eerste}) + het deelwoord ({zin.tweede}).")
        if h == "être" and zin.vnw in ("elle", "ils", "elles"):
            uit.append(f"Met être past het deelwoord zich aan: {zin.vnw} {zin.eerste} {zin.tweede}.")
        if zin.je_mee and klinker(zin.eerste):
            uit.append(f"Voor een klinker of h wordt je: {F.met_je(zin.eerste)}.")
    if zin.noot:
        uit.append(zin.noot)
    return uit


# ---- de spiekbrief ---------------------------------------------------------------------------------------------------
def _brief():
    return [("Frans: de nabije toekomst en de passé composé", "accent"), ("", ""),
            ("DE NABIJE TOEKOMST", "accent"),
            ("  aller + het hele werkwoord (ik ga spelen)", ""),
            ("  je vais jouer      nous allons jouer", ""),
            ("  tu vas jouer       vous allez jouer", ""),
            ("  il va jouer        ils vont jouer", ""),
            ("", ""), ("DE PASSÉ COMPOSÉ", "accent"),
            ("  avoir + het deelwoord (ik heb gespeeld)", ""),
            ("  -er → -é: j'ai joué, nous avons mangé", ""),
            ("  été (être) · eu (avoir) · fait (faire)", ""),
            ("  être bij aller en arriver: je suis allé", ""),
            ("  elle est allée · ils sont allés · elles sont allées", "dim"),
            ("", ""), ("WELKE TIJD?", "accent"),
            ("  Je vais jouer = de nabije toekomst", ""),
            ("  Je vais à l'école = nu (aller + een plaats)", ""),
            ("  J'ai joué = de passé composé", ""),
            ("  J'ai un chien = nu (avoir + iets)", "")]


# ---- de onderwerpen ----------------------------------------------------------------------------------------------------
class _Tijden(F._Werkwoorden):
    """De basis van F4: een zin met een gat van twee woorden (invoer "werkwoord" met deze module als machine), of
    kiezen (meerkeuze). Leerlijn: max_leerjaar, werkwoorden, vormen ("kies", "typ"), stap_voor_stap; per onderwerp
    meer (akkoord_streng, naar, van, tijden)."""
    denkfouten = DENKFOUTEN
    machine = None   # onderaan: deze module
    tijd = "f"

    def tijd_van(self, p, rng):
        """(de tijd van het gat, de tijd van de bronzin of "")."""
        return self.tijd, ""

    def vrije_zinnen(self, inf, p, tijd, van=""):
        """De vrije zinnen van dit werkwoord die in deze tijd (en in de brontijd) kloppen, met elk onderwerp."""
        d, mj = lijst(), p["max_leerjaar"]
        uit = []
        for z in d["vrij"]:
            if z["ww"] != inf or z["leerjaar"] > mj or tijd not in tijden(z) or (van and van not in tijden(z)):
                continue
            woorden = {w.strip(".,!?").lower() for w in z["rest"].split()}
            for o in d["onderwerpen"]:
                if o["leerjaar"] > mj or o["o"] in z.get("niet", ()):
                    continue
                eigen = {w.lower() for w in o["o"].split() if w.lower() not in ("et", "le", "la", "les", "mon", "ma",
                                                                                  "mes", "moi")}
                if eigen & woorden:
                    continue
                uit.append(TijdZin(o["o"], o["persoon"], o["vnw"], inf, z["rest"], tijd, van,
                                   bool(p.get("akkoord_streng")), z.get("noot", "")))
        return uit

    def kies_zin(self, p, rng, data, past=lambda z: True, vast_alleen=False):
        """Een zin: eerst het werkwoord, dan de persoon, dan de zin. Een herhaling houdt werkwoord en persoon."""
        groep = (data or {}).get("onderwerp") or ""
        inf, persoon = None, None
        delen = groep.split("/")
        if len(delen) == 3 and delen[0] == self.prefix and delen[1] in self.werkwoorden(p) and delen[2].isdigit():
            inf, persoon = delen[1], int(delen[2])
        infs = [inf] if inf else self.werkwoorden(p)
        for _ in range(50):
            tijd, van = self.tijd_van(p, rng)
            kandidaten = [z for z in self.vrije_zinnen(rng.choice(infs), p, tijd, van) if past(z)]
            if not kandidaten:
                continue
            personen = sorted({z.persoon for z in kandidaten})
            pp = persoon if persoon in personen else rng.choice(personen)
            return rng.choice([z for z in kandidaten if z.persoon == pp])
        if inf:
            return self.kies_zin(p, rng, None, past)
        raise RuntimeError(f"geen zin voor {self.id}")

    def foute_keuzes(self, zin):
        """Foute vormen voor kiezen: elk met een eigen denkfout (de diagnose zegt waarom)."""
        vormen = ww(zin.inf)["vormen"]
        if zin.tijd == "f":
            aller = ww("aller")["vormen"]
            ander = next(a for a in (aller[3], aller[2], aller[5]) if a != zin.eerste)
            uit = [f"{zin.eerste} {vormen[zin.persoon]}", f"{zin.eerste} {deelwoord(zin.inf)}", f"{ander} {zin.inf}",
                   vormen[zin.persoon]]
        else:
            h = hulp(zin.inf)
            ander_h = ww("être" if h == "avoir" else "avoir")["vormen"][zin.persoon]
            uit = [f"{ander_h} {zin.tweede}", f"{zin.eerste} {zin.inf}", f"{zin.eerste} {vormen[zin.persoon]}",
                   zin.tweede]
        juist = set(zin.juiste())
        return [u for u in dict.fromkeys(uit) if u not in juist and u != zin.vorm]

    def stel(self, zin, p, rng, vorm):
        d = {"onderwerp": self.groep(zin), "inf": zin.inf, "stap_voor_stap": p.get("stap_voor_stap", True),
             "soort": vorm, "zin": asdict(zin)}
        s = f"{self.id}:{self.groep(zin)}:{zin.tekst}"
        if vorm == "kies":
            andere = self.foute_keuzes(zin)
            if zin.je_mee:   # elke keuze met je of j' ervoor (j'ai mangé, je suis mangé): zo verklapt j' niets
                juist = set(zin.antwoorden())
                andere = [a for a in dict.fromkeys(F.met_je(a) for a in andere) if a not in juist]
            rng.shuffle(andere)
            return T.zet_talen(Vraag(self.id, s, f"Welke vorm past?   {zin.tekst}", zin.antwoord, "", d,
                                     invoer="meerkeuze",
                                     **{x: y for x, y in meerkeuze([zin.antwoord] + andere[:3], zin.antwoord,
                                                                   rng).items() if x != "antwoord"}),
                               f"{C.fr('vorm')}   {zin.tekst}")
        # de zin is al Frans: de stappen hebben een Franse vorm (#180)
        return T.zet_talen(Vraag(self.id, s, zin.tekst, zin.antwoord, "", d, invoer="werkwoord", model=zin), {})

    def maak_met(self, p, rng, data=None):
        vorm = rng.choice(p["vormen"])
        return self.stel(self.kies_zin(p, rng, data), p, rng, vorm)

    def nakijken(self, v, getal):
        if v.invoer == "meerkeuze":
            return getal == v.antwoord
        return nakijken(zin_van(v), getal)

    def diagnose(self, v, getal):
        return diagnose_vorm(zin_van(v), getal)

    def uitleg(self, v):
        return uitleg(zin_van(v))

    def tips(self, v):
        return list(stappen(zin_van(v), False)[0].tips)

    def spiekbrief(self):
        return _brief()

    def kop_op_spiekbrief(self, v):
        kop = v.data.get("spiek_kop") or stappen(zin_van(v), False)[0].kop
        return kop if kop in {t for t, rol in _brief() if rol == "accent"} else None


class FuturProche(_Tijden):
    id = "frans.werkwoorden.futur_proche"
    naam = "De nabije toekomst"
    omschrijving = "aller + het hele werkwoord: demain, je vais jouer"
    prefix = "fwf"

    def tijd_van(self, p, rng):
        return "f", ""


class PasseCompose(_Tijden):
    id = "frans.werkwoorden.passe_compose"
    naam = "De passé composé"
    omschrijving = "avoir (of être) + het deelwoord: hier, j'ai joué"
    prefix = "fwc"

    def tijd_van(self, p, rng):
        return "c", ""


class Omzetten(_Tijden):
    """Zet een zin in een andere tijd: Je mange une pomme. → Demain, je ___ une pomme. (vais manger)
    Leerlijn: naar ("f", "fc"), van ("p", "pfc")."""
    id = "frans.werkwoorden.omzetten"
    naam = "Omzetten"
    omschrijving = "een zin in de nabije toekomst of de passé composé zetten"
    prefix = "fwz"

    def tijd_van(self, p, rng):
        naar = rng.choice(p["naar"])
        van = rng.choice([t for t in p["van"] if t != naar])
        return naar, van


class WelkeTijd(_Tijden):
    """Welke tijd? Een zin zonder tijdwoord (Demain verklapt het): nu, de nabije toekomst of de passé composé.
    Met valkuilen: Je vais à l'école (aller + een plaats = nu), J'ai un chien (avoir + iets = nu).
    Leerlijn: max_leerjaar, werkwoorden, tijden ("pf" of "pfc")."""
    id = "frans.werkwoorden.welke_tijd"
    naam = "Welke tijd?"
    omschrijving = "nu, de nabije toekomst of de passé composé?"
    prefix = "fwk"
    NIET_IN = ("chercher",)   # je vais chercher = ook 'ik ga halen' (de tweede lezer)

    def kies_onderwerp(self, gewichten, p, rng):
        groepen = [f"{self.prefix}/{t}" for t in p["tijden"]]
        return {"onderwerp": rng.choices(groepen, weights=[gewichten.get(g, 1.0) for g in groepen], k=1)[0]}

    def maak_met(self, p, rng, data=None):
        groep = ((data or {}).get("onderwerp") or "").partition("/")[2]
        tijd = groep if groep and groep in p["tijden"] else rng.choice(p["tijden"])
        infs = [i for i in self.werkwoorden(p) if i not in self.NIET_IN]
        if tijd == "p" and rng.random() < 0.35:   # de valkuilen: aller + een plaats, avoir/être + iets
            val = [i for i in infs if i in ("aller", "avoir", "être")]
            infs = (val if "c" in p["tijden"] else [i for i in val if i == "aller"]) or infs
        kandidaten = []
        for _ in range(50):
            inf = rng.choice(infs)
            kandidaten = self.vrije_zinnen(inf, p, tijd)
            if kandidaten:
                break
        else:   # geen zin gevonden: elk werkwoord van dit niveau
            inf, kandidaten = next(((i, k) for i in self.werkwoorden(p) if (k := self.vrije_zinnen(i, p, tijd))),
                                   (None, []))
            if not kandidaten:
                raise RuntimeError(f"geen zin voor {self.id} in de tijd {tijd}")
        zin = rng.choice(kandidaten)
        zin = TijdZin(zin.o, zin.persoon, zin.vnw, inf, zin.rest, "f" if tijd == "p" else tijd)
        tekst = zin_in_tijd(zin, tijd, met_tijdwoord=False)
        juist = TIJD_NAAM[tijd]
        d = {"onderwerp": f"{self.prefix}/{tijd}", "inf": inf, "soort": "welke_tijd", "tijd": tijd,
             "zin": asdict(zin), "tekst": tekst}
        v = Vraag(self.id, f"{self.id}:{self.prefix}/{tijd}:{tekst}", f"Welke tijd?   {tekst}", juist, "", d,
                  invoer="meerkeuze",
                  **{x: y for x, y in meerkeuze([TIJD_NAAM[t] for t in p["tijden"]], juist).items()
                     if x != "antwoord"})   # vaste volgorde: nu, toekomst, verleden
        # Normaal: de keuzes blijven met de Nederlandse naam erbij; Moeilijk: de Franse namen (#180)
        vraag = f"{C.fr('tijd')}   {tekst}"
        return T.zet_talen(v, vraag, {"tekst": vraag, **T.opties_in(v, {TIJD_NAAM[t]: TIJD_FR[t] for t in TIJD_FR})})

    def diagnose(self, v, getal):
        tijd, inf = v.data["tijd"], v.data["inf"]
        gekozen = next((t for t in TIJD_NAAM if getal in (TIJD_NAAM[t], TIJD_FR[t])), None)
        if gekozen is None or gekozen == tijd:
            return None
        if tijd == "p" and gekozen == "f" and inf == "aller":
            return "fr_tijd_aller_plaats", TEKST["fr_tijd_aller_plaats"]
        if tijd == "p" and gekozen == "c" and inf in ("avoir", "être"):
            return "fr_tijd_geen_deelwoord", (f"Na {inf} staat hier geen deelwoord: dat is gewoon de tegenwoordige "
                                              f"tijd van {inf}.")
        return "fr_tijd_kijk", TEKST["fr_tijd_kijk"]

    def uitleg(self, v):
        tijd, zin = v.data["tijd"], zin_van(v)
        uit = [f"‘{v.data['tekst']}’ = {TIJD_NAAM[tijd]}."]
        if tijd == "f":
            uit.append(f"aller ({zin.eerste}) + het hele werkwoord ({zin.inf}).")
        elif tijd == "c":
            uit.append(f"{hulp(zin.inf)} ({zin.eerste}) + het deelwoord ({zin.tweede}).")
        elif zin.inf == "aller":
            uit.append("aller + een plaats: de tegenwoordige tijd van aller (je vais = ik ga).")
        elif zin.inf in ("avoir", "être"):
            uit.append(f"{zin.inf} zonder deelwoord: de tegenwoordige tijd ({'hebben' if zin.inf == 'avoir' else 'zijn'}).")
        else:
            uit.append("Eén werkwoord, vervoegd: de tegenwoordige tijd.")
        return uit

    def tips(self, v):
        return ["Tel de werkwoorden: één vervoegd werkwoord is meestal nu.",
                "aller + infinitief = de nabije toekomst · avoir/être + deelwoord (-é) = de passé composé."]

    def kop_op_spiekbrief(self, v):
        return "WELKE TIJD?"


_Tijden.machine = sys.modules[__name__]

FUTUR, PASSE_COMPOSE, OMZETTEN, WELKE_TIJD = FuturProche(), PasseCompose(), Omzetten(), WelkeTijd()
ONDERWERPEN = (FUTUR, PASSE_COMPOSE, WELKE_TIJD, OMZETTEN)
