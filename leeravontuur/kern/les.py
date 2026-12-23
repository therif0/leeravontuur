"""De leerstof van één soort vraag als voorbeeld in regels (werk/leerstof.md): eerst kijken, dan zelf de gaten invullen.

Het voorbeeld is een gewone vraag van het onderwerp met haar oplossing(v): er staan geen eigen teksten of getallen in dit
bestand. Een onderwerp doet mee met `Onderwerp.les` ({soort: (naam, een voorbeeld)}). Het is geen oefening: geen punten, geen
fouten, en er wordt niets bewaard. De terminal tekent (terminal/schermen/les.py)."""

import random
import re
from dataclasses import dataclass, field

from .getal import lees_getal
from .werkwijze import LEEG, NOG_NIET

_GETAL = re.compile(r"\d+(?:,\d+)?")
KLAAR = "Dat is de uitkomst."
KIJK_ERBOVEN = NOG_NIET + " Kijk naar de regel erboven."
ALLES_JUIST = "Alles klopt!"
ZO_KLOPT_HET = "Zo klopt het. Probeer het nu eens met andere getallen."


@dataclass(frozen=True)
class Regel:
    tekst: str                # "= 70 : 7 + 21 : 7"
    uitleg: str = ""          # wat er in deze regel gebeurt
    gat: tuple | None = None  # (begin, einde) in tekst van het getal dat het kind bij Probeer zelf invult

    @property
    def getal(self):
        return self.tekst[slice(*self.gat)] if self.gat else ""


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

    def kijk_na(self, i):
        """Geeft (de melding, haar rol) voor het gat in regel i."""
        if i in self.juist:
            return "", ""
        tekst = self.getypt.get(i, "").strip()
        if not tekst:
            return LEEG, "info"
        if lees_getal(tekst) != lees_getal(self.voorbeeld.regels[i].getal):
            return KIJK_ERBOVEN, "fout"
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
    p = o.parameters(o.jaar_voor(leerjaar)) or {}
    return [(s, naam, bv) for s, (naam, bv) in o.les.items() if s in p.get("soorten", ())]


def voorbeeld(o, soort, leerjaar, vorige=None, rng=random):
    """Een nieuw voorbeeld van deze soort, met andere getallen dan het vorige."""
    vermijd = (vorige.vraag.sleutel,) if vorige else ()
    v = o.maak(leerjaar, vermijd=vermijd, rng=rng, data={"soort": soort})
    return Voorbeeld(v, _regels(v.tekst.rstrip(" ="), o.oplossing(v).stappen, o.tip(v)))


def _regels(vraag, stappen, tip):
    """De oplossing regel per regel. Eén stap (91 : 7 = 70 : 7 + 21 : 7 = 10 + 3 = 13) krijgt een regel per =-teken; meer
    stappen (82 × 10 = 820 en 820 : 2 = 410) elk een regel."""
    if len(stappen) == 1 and stappen[0].reken.startswith(vraag + " = "):
        teksten = ["= " + deel for deel in stappen[0].reken.split(" = ")[1:]]
    else:
        teksten = [st.reken for st in stappen]
    waarom = " ".join(st.waarom for st in stappen if st.waarom)
    uit, bekend = [Regel(vraag)], set(_GETAL.findall(vraag))
    for i, tekst in enumerate(teksten):
        laatste = i == len(teksten) - 1
        uitleg = tip if i == 0 else waarom if i == 1 and not laatste else KLAAR if laatste else ""
        uit.append(Regel(tekst, uitleg, _gat(tekst, bekend)))
        bekend = set(_GETAL.findall(tekst)) | (set() if tekst.startswith("=") else bekend)
    return uit


def _gat(tekst, bekend):
    """Het laatste getal van de regel dat niet in de regel erboven staat. Staan ze er allemaal, dan het laatste getal."""
    plaatsen = list(_GETAL.finditer(tekst))
    nieuw = [m for m in plaatsen if m[0] not in bekend] or plaatsen
    return nieuw[-1].span()
