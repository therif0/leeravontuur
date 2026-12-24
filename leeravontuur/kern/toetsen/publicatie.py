"""De gepubliceerde toets op deze computer: de toets zelf, wanneer ze mag starten en haar toetswachtwoord.

Bewaard in `algemeen` als `toets:<ID>`, met de vragen zelf: een update van het programma verandert er niets aan. Wat bij de
dag hoort (het venster en het wachtwoord), hoort niet bij het ID: een collega neemt dezelfde toets op een andere dag af."""

import json
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta

from ... import VERSIE
from .. import klok
from ..bewaarvorm import Onleesbaar, pak, pak_uit
from . import aanpassing
from .recept import Toets

TOETS = "toets"          # het begin van de sleutel in `algemeen`
BINNEN, VROEG, LAAT, ALTIJD_VRAGEN = "binnen", "vroeg", "laat", "altijd vragen"


@dataclass(frozen=True)
class Publicatie:
    toets: Toets
    van: str = ""             # het venster om te starten, ISO met tijdzone ("" = geen venster: altijd het wachtwoord)
    tot: str = ""
    wachtwoord: str = ""      # het toetswachtwoord, gehasht (kern/wachtwoord.py), of ""
    gemaakt: str = ""
    versie: str = VERSIE
    variant_van: str = ""     # een variant B: het ID van de eerste toets
    meteen: bool = False      # ziet het kind zijn resultaat meteen na het inleveren? Anders pas als de leraar vrijgeeft
    klas: bool = False        # staat ze in de toetsmap (toetsmap.py)?
    eigen: bool = True        # is dit de computer van de leraar? False = opgehaald uit de toetsmap
    kopie: str = ""           # de toetsmap waarin haar kopie staat (toetsmap.kopieer), of "" = nog te maken
    aanpassingen: dict = field(default_factory=dict)   # voor één keer anders: {kind-id of klasnummer: aanpassing.Aanpassing.data()}

    @property
    def id(self):
        return self.toets.id

    def start(self, nu=None):
        """Mag het kind nu zelf starten? BINNEN, VROEG, LAAT of ALTIJD_VRAGEN (geen venster)."""
        if not self.van:
            return ALTIJD_VRAGEN
        nu = nu or klok.nu()
        return VROEG if nu < moment(self.van) else LAAT if nu > moment(self.tot) else BINNEN

    def nog_met_de_klas(self, limiet, nu=None):
        """Hoeveel hele minuten een laatkomer nog heeft als hij stopt met de klas (de laatste die op tijd startte), of None
        als dat niet kan (geen venster, geen tijdslimiet, of de klas is al klaar)."""
        if not self.tot or not limiet:
            return None
        over = (moment(self.tot) + timedelta(minutes=limiet) - (nu or klok.nu())).total_seconds() // 60
        return int(over) if 0 < over < limiet else None


def moment(tekst):
    return datetime.fromisoformat(tekst)


def bewaar(opslag, publicatie):
    opslag.zet_algemeen(f"{TOETS}:{publicatie.id}", json.dumps(
        {**vars(publicatie), "toets": pak(publicatie.toets), "gemaakt": publicatie.gemaakt or klok.iso()}, ensure_ascii=False))


def lees(tekst):
    """De Publicatie in deze tekst, of None als ze niet te lezen is."""
    try:
        d = json.loads(tekst or "null")
        p = Publicatie(**{**{v: str(d[v]) for v in ("van", "tot", "wachtwoord", "gemaakt", "versie", "variant_van")}, "meteen": bool(d.get("meteen")),
                          "klas": bool(d.get("klas")), "eigen": bool(d.get("eigen", True)), "kopie": str(d.get("kopie", "")), "aanpassingen": aanpassing.schoon(d.get("aanpassingen")),
                          "toets": pak_uit(d["toets"])})
        goed = isinstance(p.toets, Toets) and (not p.van or moment(p.van) <= moment(p.tot))
        return p if goed else None
    except (Onleesbaar, ValueError, KeyError, TypeError):
        return None


def laad(opslag, id_):
    """De gepubliceerde toets, of None als ze hier niet staat of niet meer te lezen is."""
    return lees(opslag.algemeen(f"{TOETS}:{id_}"))


def alle(opslag):
    """Alle gepubliceerde toetsen op deze computer, de nieuwste eerst; wat niet te lezen is, staat er niet bij."""
    lijst = [p for _, tekst in opslag.algemeen_met(f"{TOETS}:") if (p := lees(tekst))]
    return sorted(lijst, key=lambda p: p.gemaakt, reverse=True)


def naam(publicatie):
    """De titel, met een B erbij voor de variant."""
    return publicatie.toets.matrijs.titel + (" · B" if publicatie.variant_van else "")


def verander(opslag, publicatie, **velden):
    """Dezelfde toets met een ander uur, wachtwoord of andere aanpassingen: het ID blijft. Haar kopie in de toetsmap is dan oud."""
    p = replace(publicatie, **{"kopie": "", **velden})
    bewaar(opslag, p)
    return p


def wis(opslag, id_):
    opslag.verwijder_algemeen(f"{TOETS}:{id_}")
