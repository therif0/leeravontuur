"""De leerstof van één soort vraag als voorbeeld in regels (werk/leerstof.md): eerst kijken, dan zelf de gaten invullen.

Het voorbeeld is een gewone vraag van het onderwerp met haar oplossing(v): er staan geen eigen teksten of getallen in dit
bestand. Een onderwerp doet mee met `Onderwerp.les` ({soort: (naam, een voorbeeld)}; een les mag ook meer soorten hebben: dan is
de sleutel een tuple) en zegt met `les_uitleg` wat er in elke regel gebeurt. Het is geen oefening: geen punten, geen fouten, en
er wordt niets bewaard. De terminal tekent (terminal/schermen/les.py)."""

import random
import re
from dataclasses import dataclass, field
from fractions import Fraction

from .getal import lees_breuk, lees_getal
from .klad import lees_regel
from .werkwijze import LEEG, NOG_NIET

_GETAL = re.compile(r"\d{1,2}\.\d\d(?= u)|−?\d+(?:,\d+)?(?:/\d+)?")   # een uur (9.45 u), een getal of een breuk
TEKENS = "0123456789,.-/: "
KLAAR = "Dat is de uitkomst."
KIJK_ERBOVEN = NOG_NIET + " Kijk naar de regel erboven."
EENVOUDIGER = "Dat is evenveel, maar het kan eenvoudiger."
ALLES_JUIST = "Alles klopt!"
ZO_KLOPT_HET = "Zo klopt het. Probeer het nu eens met andere getallen."


@dataclass(frozen=True)
class Regel:
    tekst: str                # "= 70 : 7 + 21 : 7"
    uitleg: str = ""          # wat er in deze regel gebeurt
    gat: tuple | None = None  # (begin, einde) in tekst van het getal dat het kind bij Probeer zelf invult
    vooraf: bool = True       # mag de uitleg er bij Probeer al staan? Anders komt ze pas na het juiste getal

    @property
    def getal(self):
        return self.tekst[slice(*self.gat)] if self.gat else ""

    @property
    def is_uur(self):
        return "." in self.getal

    def kijk_na(self, tekst):
        """De melding bij een getypt getal, of niets als het juist is."""
        if self.is_uur:
            from .wiskunde.grootheden import lees_klok
            return "" if lees_klok(tekst) == lees_klok(self.getal) else KIJK_ERBOVEN
        waarde, eenvoudigst = _lees(tekst)
        if waarde is None or waarde != _lees(self.getal)[0]:
            return KIJK_ERBOVEN
        return "" if eenvoudigst or tekst.replace(" ", "") == self.getal else EENVOUDIGER


def _lees(tekst):
    """(de waarde, staat ze in haar eenvoudigste vorm?) van een getal of een breuk."""
    breuk, getal = lees_breuk(tekst), lees_getal(tekst)
    if breuk is not None:
        return breuk.waarde, breuk.eenvoudigst
    return (None if getal is None else Fraction(getal)), True


@dataclass
class Voorbeeld:
    vraag: object
    regels: list


@dataclass
class Invullen:
    """Probeer: het voorbeeld met gaten. `plaatsen` = de nummers van de regels met een gat."""
    voorbeeld: Voorbeeld
    getypt: dict = field(default_factory=dict)   # regel -> tekst
    juist: set = field(default_factory=set)
    getoond: set = field(default_factory=set)    # het kind vroeg het getal

    def __post_init__(self):
        self.plaatsen = [i for i, r in enumerate(self.voorbeeld.regels) if r.gat]

    @property
    def breedte(self):
        """Zoveel tekens passen er in elk gat: overal evenveel, zodat de plaats niets verklapt."""
        return max(6, *(len(self.voorbeeld.regels[i].getal) for i in self.plaatsen))

    @property
    def klaar(self):
        return len(self.juist) == len(self.plaatsen)

    def slot(self):
        """(de melding, haar rol) als alles ingevuld is, anders niets."""
        if not self.klaar:
            return "", ""
        return (ZO_KLOPT_HET, "info") if self.getoond else (ALLES_JUIST, "goed")

    def volgende(self, i):
        """Het eerstvolgende gat dat nog open is, na regel i en dan weer van voren (of i zelf als alles juist is)."""
        open_ = [p for p in self.plaatsen if p not in self.juist]
        return next((p for p in open_ if p > i), open_[0] if open_ else i)

    def typ(self, i, teken):
        """Eén teken erbij in gat i, als het past. De punt van het klavier rechts is een komma, behalve in een uur."""
        tekst = self.getypt.get(i, "")
        if i in self.juist or teken not in TEKENS or len(tekst) >= self.breedte or teken == " " and not tekst:
            return
        self.getypt[i] = tekst + ("−" if teken == "-" else "," if teken == "." and not self.voorbeeld.regels[i].is_uur else teken)

    def wis(self, i):
        if i not in self.juist:
            self.getypt[i] = self.getypt.get(i, "")[:-1]

    def kijk_na(self, i):
        """Geeft (de melding, haar rol) voor het gat in regel i."""
        if i in self.juist:
            return "", ""
        tekst = self.getypt.get(i, "").strip()
        if not tekst:
            return LEEG, "info"
        melding = self.voorbeeld.regels[i].kijk_na(tekst)
        if melding:
            return melding, "info" if melding == EENVOUDIGER else "fout"
        self.juist.add(i)
        return self.slot()

    def toon(self, i):
        """Het kind vraagt het getal: dat mag altijd. Geeft de melding zoals kijk_na."""
        if i not in self.juist:
            self.getypt[i] = self.voorbeeld.regels[i].getal
            self.juist.add(i)
            self.getoond.add(i)
        return self.slot()


def soorten(o, leerjaar):
    """[(soort, naam, voorbeeld)] van de lessen van dit onderwerp in dit leerjaar, in de volgorde van Onderwerp.les."""
    return [(s, naam, bv) for s, (naam, bv) in o.les.items() if _leden(o, s, leerjaar)]


def _leden(o, soort, leerjaar):
    """De soorten vragen van een les die dit leerjaar aan de beurt komen."""
    kan = o.les_soorten(o.parameters(o.jaar_voor(leerjaar)) or {})
    return [s for s in (soort if isinstance(soort, tuple) else (soort,)) if s in kan]


def voorbeeld(o, soort, leerjaar, vorige=None, rng=random):
    """Een nieuw voorbeeld van deze soort, met andere getallen dan het vorige. Een les met meer soorten toont ze om beurten."""
    vermijd, leden = (vorige.vraag.sleutel,) if vorige else (), _leden(o, soort, leerjaar)
    nu = vorige.vraag.data.get("soort") if vorige else None
    lid = leden[(leden.index(nu) + 1) % len(leden)] if nu in leden else leden[0]
    v = o.maak(leerjaar, vermijd=vermijd, rng=rng, data=o.les_data(lid))
    return Voorbeeld(v, _regels(o, v))


def _regels(o, v):
    """De oplossing regel per regel, onder de vraag."""
    vraag, stappen = v.tekst.rstrip(" ="), o.oplossing(v).stappen
    teksten = _teksten(vraag, [st.reken for st in stappen])
    waarom = " ".join(st.waarom for st in stappen if st.waarom)
    eigen = o.les_uitleg(v, teksten)     # ze verklapt niets; het waarom van een oplossing wel
    uitleg = eigen or [o.tip(v), waarom if len(teksten) > 2 else ""]
    uitleg = [*uitleg, *[""] * (len(teksten) - len(uitleg))]
    uitleg[-1] = uitleg[-1] or KLAAR
    uit, bekend = [Regel(vraag)], set(_GETAL.findall(vraag))
    for i, tekst in enumerate(teksten):
        uit.append(Regel(tekst, uitleg[i], _gat(tekst, bekend, i == len(teksten) - 1), bool(eigen) or not i))
        bekend = set(_GETAL.findall(tekst)) | (set() if tekst.startswith("=") else bekend)
    return uit


def _teksten(vraag, stappen):
    """De regels van een oplossing. Een stap met één =-teken is één regel (82 × 10 = 820). Een ketting (2 × 15 = 20 + 10 = 30), en
    een oplossing met maar één stap, krijgt een regel per =-teken. Is de vraag zelf de som, dan staat ze er geen tweede keer."""
    uit = []
    for reken in stappen:
        delen = reken.split(" = ")
        if len(delen) < 3 and len(stappen) > 1:
            uit.append(reken)
            continue
        if not uit and delen[0] == vraag:
            delen = delen[1:]
        elif uit or not _is_som(vraag, delen[0]):
            uit.append(delen.pop(0))
        uit += ["= " + deel for deel in delen]
    return uit


def _is_som(vraag, links):
    """Is de vraag een som die evenveel is als dit begin van de oplossing? (3 1/3 − 1 1/3 en 10/3 − 4/3)"""
    som = re.sub(r"(\d+) (\d+/\d+)", r"(\1 + \2)", vraag)     # 3 1/3 leest het klad als 3 + 1/3
    return not re.search("[=?…]", vraag) and lees_regel(f"{som} = {links}").juist is True


def _gat(tekst, bekend, laatste):
    """In de laatste regel de uitkomst. Anders het laatste getal dat niet in de regels erboven staat (liever de minuten dan het uur);
    staan ze er allemaal, dan het laatste."""
    plaatsen = list(_GETAL.finditer(tekst))
    nieuw = [] if laatste else [m for m in plaatsen if m[0] not in bekend]
    nieuw = [m for m in nieuw if "." not in m[0]] or nieuw
    return (nieuw or plaatsen)[-1].span()
