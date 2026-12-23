"""Zelf schrijven (Taal › Begrijpend lezen, 1.23): een eigen tekst bij een opdracht. Het programma kan zo'n tekst niet
nakijken; ouder/leraar leest ze en schrijft er iets bij.

- De opdrachten staan in inhoud/taal/schrijven/opdrachten.json (8 per leerjaar, 4de tot 6de).
- De weg: schrijven → zelf nakijken (vinkjes) → ingeleverd → gelezen. Na het lezen mag het kind verbeteren en opnieuw inleveren.
- Eén tekst per opdracht en per kind, bewaard in `algemeen` van de opslag (dus geen migratie). Geen punten bij het inleveren,
  wel de eerste keer dat ouder/leraar de tekst goedkeurt.
- `Schrijfveld` is het blad zelf: de tekst, de cursor en hoe de regels breken. Geen curses.
"""

import json
from dataclasses import asdict, dataclass, field
from functools import lru_cache
from pathlib import Path

from .. import klok
from ..punten import BONUS_TEKST

MENU_ID = "taal.lezen.schrijven"   # ouder/leraar kan het uitzetten (Instellingen.verborgen)
PAD = Path(__file__).resolve().parent.parent.parent / "inhoud" / "taal" / "schrijven" / "opdrachten.json"
BEZIG, INGELEVERD, GELEZEN = "bezig", "ingeleverd", "gelezen"
LANGST = 6000   # tekens: ruim 1000 woorden
VASTE_VINKJES = ("Elke zin begint met een hoofdletter en eindigt met een leesteken.",
                 "Ik las mijn tekst nog eens helemaal na.")
STAPPEN = [
    ("SCHRIJVEN IN 4 STAPPEN", "accent"),
    ("  1. Denk: voor wie schrijf je, en wat moet er zeker in? Zet eerst een paar woorden op papier.", ""),
    ("  2. Schrijf: gewoon door, van begin tot einde. Een fout verbeter je straks.", ""),
    ("  3. Lees na: lees je tekst stil en dan luidop. Waar je struikelt, kan het beter.", ""),
    ("  4. Verbeter: eerst wat je zegt, dan hoe je het schrijft (hoofdletters, leestekens, werkwoorden).", ""),
    ("", ""),
    ("EEN GOEDE TEKST", "accent"),
    ("  Eén idee per alinea: een lege regel ertussen.", ""),
    ("  Niet elke zin begint met en toen: gebruik daarna, plots, even later, intussen, ten slotte.", ""),
    ("  Een reden: want, omdat, daarom. Het tegendeel: maar, toch, hoewel.", ""),
    ("  Iemand zegt iets: \"Kom mee\", fluisterde ze.", ""),
]


@lru_cache(maxsize=1)
def opdrachten():
    return tuple(json.loads(PAD.read_text(encoding="utf-8"))["opdrachten"])


def voor(leerjaar):
    """De opdrachten van dit leerjaar; jonger dan het 4de krijgt die van het 4de, ouder dan het 6de die van het 6de."""
    alle = opdrachten()
    jaren = sorted({o["leerjaar"] for o in alle})
    jaar = leerjaar if leerjaar in jaren else jaren[0] if leerjaar < jaren[0] else jaren[-1]
    return [o for o in alle if o["leerjaar"] == jaar]


def vinkjes(opdracht):
    return (*opdracht["denk_aan"], *VASTE_VINKJES)


def woorden(tekst):
    return sum(any(c.isalnum() for c in w) for w in tekst.split())


@dataclass
class Tekst:
    """De tekst van een kind bij één opdracht."""
    opdracht: str
    tekst: str = ""
    stand: str = BEZIG
    gevinkt: list = field(default_factory=list)   # wat het kind zelf aanvinkte bij het inleveren
    nota: list = field(default_factory=list)      # wat ouder/leraar erbij schreef (regels)
    gezien: bool = True                           # zag het kind de nota al?
    beloond: bool = False
    gewijzigd: str = ""


def _sleutel(kind_id, opdracht_id):
    return f"schrijven:{kind_id}:{opdracht_id}"


def laad(opslag, kind_id, opdracht_id):
    """De bewaarde tekst, of een nieuwe. Onleesbaar of van later: wat bekend is, blijft."""
    try:
        d = json.loads(opslag.algemeen(_sleutel(kind_id, opdracht_id)) or "{}")
        return Tekst(**{**{k: v for k, v in d.items() if k in Tekst.__dataclass_fields__}, "opdracht": opdracht_id})
    except (ValueError, AttributeError):
        return Tekst(opdracht_id)


def bewaar(opslag, kind_id, t):
    t.gewijzigd = klok.iso()
    opslag.zet_algemeen(_sleutel(kind_id, t.opdracht), json.dumps(asdict(t), ensure_ascii=False))


def lever_in(opslag, kind_id, t, gevinkt):
    t.stand, t.gevinkt = INGELEVERD, list(gevinkt)
    bewaar(opslag, kind_id, t)


def lees_na(opslag, kind_id, t, nota):
    """Ouder/leraar las de tekst: de nota erbij en, alleen de eerste keer, de punten. Geeft de punten."""
    punten = 0 if t.beloond else BONUS_TEKST
    t.stand, t.nota, t.gezien, t.beloond = GELEZEN, list(nota), False, True
    with opslag.samen():
        bewaar(opslag, kind_id, t)
        if punten:
            opslag.punten_bij(kind_id, punten, "een eigen tekst geschreven")
    return punten


def ingeleverd(opslag, kind_id):
    """[(opdracht, Tekst)] die ouder/leraar kan lezen: eerst wat nog niet gelezen is, dan het nieuwste."""
    per_id = {o["id"]: o for o in opdrachten()}
    uit = []
    for sleutel, _ in opslag.algemeen_met(f"schrijven:{kind_id}:"):
        id_ = sleutel.rsplit(":", 1)[1]
        t = laad(opslag, kind_id, id_)
        if id_ in per_id and t.stand != BEZIG:
            uit.append((per_id[id_], t))
    uit.sort(key=lambda x: x[1].gewijzigd, reverse=True)
    return sorted(uit, key=lambda x: x[1].stand != INGELEVERD)


def nieuw(opslag, kind_ids):
    """Hoeveel ingeleverde teksten wachten op ouder/leraar."""
    return sum(t.stand == INGELEVERD for k in kind_ids for _, t in ingeleverd(opslag, k))


def stand_tekst(opdracht, t):
    """Naast de titel in het menu van het kind."""
    n = woorden(t.tekst)
    if t.stand == INGELEVERD:
        return "ingeleverd: ouder/leraar leest je tekst"
    if t.stand == GELEZEN:
        return "✔ gelezen" + ("" if t.gezien else ": kijk wat er bij je tekst staat")
    return f"{opdracht['soort']} · {n} {'woord' if n == 1 else 'woorden'}, nog bezig" if n else opdracht["soort"]


class Schrijfveld:
    """Een blad om op te schrijven: de tekst, de plaats van de cursor, en de regels op een bepaalde breedte."""

    def __init__(self, tekst="", langst=LANGST):
        self.tekst, self.plek, self.langst = tekst, len(tekst), langst
        self._kolom = None   # bij ↑↓ blijft de cursor in dezelfde kolom, ook na een korte regel

    def regels(self, breed):
        """[(begin, einde)] van elke regel op het scherm; een woord blijft heel als het past. De spatie waar een regel
        breekt, hoort bij de regel ervoor."""
        uit, begin = [], 0
        for alinea in self.tekst.split("\n"):
            einde = begin + len(alinea)
            while einde - begin > breed:
                knip = self.tekst.rfind(" ", begin, begin + breed + 1)
                knip = knip + 1 if knip >= begin else begin + breed
                uit.append((begin, knip))
                begin = knip
            uit.append((begin, einde))
            begin = einde + 1
        return uit

    def waar(self, breed):
        """(rij, kolom) van de cursor."""
        regels = self.regels(breed)
        rij = max(i for i, (b, _) in enumerate(regels) if b <= self.plek)
        return rij, self.plek - regels[rij][0]

    def typ(self, teken):
        if len(self.tekst) + len(teken) <= self.langst:
            self.tekst = self.tekst[:self.plek] + teken + self.tekst[self.plek:]
            self._naar(self.plek + len(teken))

    def wis(self):
        """Backspace: het teken vóór de cursor."""
        if self.plek:
            self.tekst = self.tekst[:self.plek - 1] + self.tekst[self.plek:]
            self._naar(self.plek - 1)

    def wis_na(self):
        """Delete: het teken na de cursor."""
        self.tekst = self.tekst[:self.plek] + self.tekst[self.plek + 1:]

    def _naar(self, plek):
        self.plek, self._kolom = max(0, min(len(self.tekst), plek)), None

    def opzij(self, stap):
        self._naar(self.plek + stap)

    def naar_rand(self, breed, einde):
        """Home en End: het begin of het einde van deze regel."""
        self.klik(self.waar(breed)[0], breed, einde)

    def klik(self, rij, breed, einde=True):
        regels = self.regels(breed)
        b, e = regels[max(0, min(rij, len(regels) - 1))]
        gebroken = e < len(self.tekst) and self.tekst[e] != "\n"   # anders staat de cursor al op de volgende regel
        self._naar(e - (1 if gebroken and e > b else 0) if einde else b)

    def verticaal(self, stap, breed):
        rij, kolom = self.waar(breed)
        kolom = kolom if self._kolom is None else self._kolom
        regels = self.regels(breed)
        doel = max(0, min(len(regels) - 1, rij + stap))
        if doel != rij:
            b, e = regels[doel]
            laatste = e - 1 if e < len(self.tekst) and self.tekst[e] != "\n" and e > b else e
            self._naar(min(b + kolom, laatste))
            self._kolom = kolom
