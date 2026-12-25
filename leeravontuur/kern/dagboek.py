"""Het dagboek (1.56.0, werk/avontuur.md): na de eerste volle reeks van een dag komt er één bladzijde bij. Zonder curses.

- De plaatsen, de verhalen en de beelden staan in inhoud/dagboek.json, per gebied. Is een gebied uit, dan begint het volgende vanzelf, en `zee` is de grote kaart met alle gebieden.
- **De score telt niet:** `reeks_af` weet niet eens hoe de reeks ging. Er zijn ook geen punten voor een bladzijde.
- **Niets loopt af:** er wacht hoogstens één bladzijde, en ze blijft wachten. Wie wegblijft, verliest niets.
- De eerste en de laatste plaats van een gebied liggen vast. Daartussen kiest het kind telkens uit 2; `laat` komt pas als er geen 2 andere
  plaatsen meer over zijn (die verklappen bijna de oplossing).

Bewaard in `algemeen`: `dagboek:<kind>:blad:<nr>` = de plaats van die bladzijde (gelezen), `dagboek:<kind>:verdiend` = "<hoeveel>|<dag>" en
`dagboek:<kind>:keuze` = waar het kind de volgende keer naartoe wil."""

import json
import random
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from . import klok

BESTAND = Path(__file__).resolve().parent.parent / "inhoud" / "dagboek.json"
DAGBOEK = "dagboek"                                   # het begin van de sleutels in `algemeen`
NIEUW = "Er staat een nieuwe bladzijde in je dagboek."
LEEG = ["Je dagboek is nog leeg.", "", "Maak een reeks helemaal af. Dan staat hier je eerste bladzijde.", "Elke dag dat je oefent, kan er één bij komen."]


@dataclass(frozen=True, eq=False)
class Plaats:
    id: str
    naam: str
    verhaal: str
    echt_waar: str
    bron: tuple               # waar het weetje vandaan komt (niet op het scherm)
    beeld: tuple              # rijen van kleurnummers (xterm-256)
    x: int                    # het midden op de kaart, in pixels
    y: int
    grond: int                # de kleur van het land rond deze plaats
    letter: str               # het land rond deze plaats, in gewone tekens
    naam_onder: int           # zoveel rijen onder het midden staat de naam
    figuur: tuple             # waar het figuurtje staat, in pixels vanaf het midden
    tekening: tuple           # de kleine tekening op de kaart: rijen van kleurnummers (None = doorzichtig)
    vraag: str = ""
    uitsnede: tuple = None    # (x, y) in het beeld: het stuk bij het kiezen
    nog_uit: dict = field(default_factory=dict)   # {kleur: kleur}: wat bij het kiezen nog niet brandt
    verklapt: tuple = ()      # deze kleuren zijn de verrassing van de bladzijde: ze staan niet in de uitsnede


@dataclass(frozen=True, eq=False)
class Gebied:
    id: str
    naam: str
    vraag: str                # de vraag van het hele gebied
    eerst: Plaats
    laatst: Plaats
    laat: tuple
    plaatsen: tuple
    land: tuple               # rijen van de kaart: # = land, . = water
    bewaard: str              # wat je van dit gebied meenam: het staat onder de grote kaart zodra het uit is
    lamp: bool                # brandt er in het donker een lamp op de eerste plaats?

    @property
    def midden(self):
        """De plaatsen waar het kind zelf de volgorde kiest."""
        return [p for p in self.plaatsen if p not in (self.eerst, self.laatst)]


@dataclass(frozen=True, eq=False)
class Plek:
    """Een gebied op de grote kaart."""
    gebied: Gebied
    x: int
    y: int
    naam_onder: int
    tekening: tuple

    @property
    def naam(self):
        return self.gebied.naam


@dataclass(frozen=True, eq=False)
class Zee:
    """De grote kaart. Een lijn wijst van een gebied naar het licht in de verte, zodra dat gebied uit is."""
    beeld: tuple
    plekken: tuple
    lijnen: dict              # {id van het gebied: ((x, y), (x, y))}


def _tekening(d):
    return tuple(tuple(d["kleuren"].get(c) for c in rij) for rij in d["tekening"])


def _plaats(d):
    k = d["kaart"]
    return Plaats(d["id"], d["naam"], d["verhaal"], d["echt_waar"], tuple(d["bron"]), tuple(tuple(d["kleuren"][c] for c in rij) for rij in d["beeld"]),
                  k["x"], k["y"], k["grond"], k["letter"], k["naam_onder"], tuple(k["figuur"]),
                  _tekening(k), d.get("vraag", ""),
                  tuple(d["uitsnede"]) if "uitsnede" in d else None, {int(a): b for a, b in d.get("nog_uit", {}).items()}, tuple(d.get("verklapt", ())))


@lru_cache(maxsize=1)
def gebieden():
    uit = []
    for g in json.loads(BESTAND.read_text(encoding="utf-8"))["gebieden"]:
        p = {d["id"]: _plaats(d) for d in g["plaatsen"]}
        uit.append(Gebied(g["id"], g["naam"], g["vraag"], p[g["eerst"]], p[g["laatst"]], tuple(p[i] for i in g["laat"]), tuple(p.values()),
                          tuple(g["land"]), g["bewaard"], g.get("lamp", False)))
    return tuple(uit)


@lru_cache(maxsize=1)
def zee():
    d = json.loads(BESTAND.read_text(encoding="utf-8"))["zee"]
    g = {x.id: x for x in gebieden()}
    return Zee(tuple(tuple(d["kleuren"][c] for c in rij) for rij in d["beeld"]),
               tuple(Plek(g[k["id"]], k["x"], k["y"], k["naam_onder"], _tekening(k)) for k in d["gebieden"]),
               {i: tuple(map(tuple, lijn)) for i, lijn in d["lijnen"].items()})


class Dagboek:
    """Het dagboek van één kind. Alles komt telkens uit de databank, dus een 2de venster klopt ook."""

    def __init__(self, opslag, kind_id):
        self.opslag, self.kind_id = opslag, kind_id

    def _sleutel(self, wat):
        return f"{DAGBOEK}:{self.kind_id}:{wat}"

    @property
    def bladen(self):
        """De gelezen bladzijden, in volgorde (een plaats die niet meer bestaat, telt niet mee)."""
        alle = {p.id: p for g in gebieden() for p in g.plaatsen}
        return [alle[w] for _, w in self.opslag.algemeen_met(self._sleutel("blad:")) if w in alle]

    @property
    def gebied(self):
        """Het gebied waar het kind nu is: het eerste dat nog niet uit is, anders het laatste."""
        gelezen = self.bladen
        return next((g for g in gebieden() if g.laatst not in gelezen), gebieden()[-1])

    def bezocht(self, gebied):
        """De gelezen bladzijden van een gebied, in volgorde."""
        return [p for p in self.bladen if p in gebied.plaatsen]

    @property
    def hier(self):
        return self.bezocht(self.gebied)

    @property
    def bekend(self):
        """De gebieden waar het kind al was. Het laatste is dat van de laatste bladzijde."""
        gelezen = self.bladen
        return [g for g in gebieden() if any(p in gelezen for p in g.plaatsen)]

    def klaar(self, gebied):
        return gebied.laatst in self.bladen

    @property
    def uit(self):
        return self.gebied.laatst in self.bladen

    # ---- verdienen --------------------------------------------------------------------------

    def _verdiend(self):
        aantal, _, dag = (self.opslag.algemeen(self._sleutel("verdiend")) or "0|").partition("|")
        return int(aantal), dag

    @property
    def wacht(self):
        """Wacht er een bladzijde die nog niet gelezen is?"""
        return not self.uit and self._verdiend()[0] > len(self.bladen)

    def verdien(self):
        """Een volle reeks is af. Alleen de eerste van de dag geeft een bladzijde, en er wacht er nooit meer dan één."""
        if self.uit or self.wacht or self._verdiend()[1] == klok.dag():
            return
        self.opslag.zet_algemeen(self._sleutel("verdiend"), f"{len(self.bladen) + 1}|{klok.dag()}")

    # ---- waar naartoe? ------------------------------------------------------------------------

    def keuze(self):
        """De 2 plaatsen om uit te kiezen, of [] als er niets te kiezen valt. Even later weer kijken geeft dezelfde 2."""
        g, hier = self.gebied, self.hier
        over = [p for p in g.midden if p not in hier]
        if not hier or len(over) < 2:
            return []
        random.Random(f"{self.kind_id}:{len(self.bladen)}").shuffle(over)
        return sorted(over, key=lambda p: p in g.laat)[:2]

    @property
    def gekozen(self):
        """Waar het kind de volgende keer naartoe wil, of None."""
        w = self.opslag.algemeen(self._sleutel("keuze"))
        return next((p for p in self.keuze() if p.id == w), None)

    def kies(self, plaats):
        self.opslag.zet_algemeen(self._sleutel("keuze"), plaats.id)

    @property
    def volgende(self):
        """De plaats van de volgende bladzijde, of None: het kind moet nog kiezen, of het verhaal is uit."""
        g, hier = self.gebied, self.hier
        if not hier:
            return g.eerst
        if self.keuze():
            return self.gekozen
        return next((p for p in [*g.midden, g.laatst] if p not in hier), None)

    def lees(self, plaats):
        """De wachtende bladzijde gaat open: vanaf nu staat ze in het dagboek."""
        if self.wacht and plaats not in self.bladen:
            self.opslag.zet_algemeen(self._sleutel(f"blad:{len(self.bladen) + 1:04}"), plaats.id)

    def dag(self, plaats):
        """De hoeveelste bladzijde dit is (niet de dag op de kalender: wegblijven kost niets)."""
        return self.bladen.index(plaats) + 1

    def balk(self):
        """Onder de badges in het hoofdmenu: [(tekst, rol)]."""
        n = len(self.bladen)
        return [("DAGBOEK", "accent"), ("nieuwe bladzijde", "goed") if self.wacht else (f"dag {n}" if n else "nog leeg", "")]


def reeks_af(opslag, kind_id):
    """Een volle reeks is af (kern/lopend.py). Heeft ouder/leraar het dagboek uitgezet, dan komt er geen bladzijde bij."""
    if opslag.instellingen_van(kind_id).dagboek:
        Dagboek(opslag, kind_id).verdien()
