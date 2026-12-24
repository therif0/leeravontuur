"""De leerstof naast een vraag vervaagt als het goed gaat, en komt terug als het misgaat (werk/leerstof.md, fase 2).

- 4 stappen: het hele voorbeeld, het voorbeeld met gaten, alleen het geheugensteuntje, dicht. Per soort vraag.
- 2 keer na elkaar zelf juist = 1 stap dichter; 2 fouten na elkaar = 1 stap terug. Met een tip of spieken telt een vraag niet mee.
- Een soort die DAGEN dagen niet aan de beurt kwam, begint 1 stap opener.
- Berekend uit de bewaarde antwoorden (`Leerstof.gegevens` staat in `extra` van elk antwoord); er wordt niets anders bewaard.
Een onderwerp doet mee met `Onderwerp.steun`; het voorbeeld komt uit kern/les.py. De terminal tekent (oefenscherm.teken_spiek)."""

import json
import random
import re
from datetime import date

from . import klok, les
from .werkwijze import LEERSTOF_DICHT

OPEN, GATEN, STEUN, DICHT = 1, 2, 3, 4
NODIG = 2      # zoveel keer na elkaar juist (of fout)
DAGEN = 7
GAT = "___"    # altijd even breed: de plaats verklapt niets
POGINGEN = 12
KIJK_TERUG = 200   # antwoorden van het onderwerp; de oudste zegt zelf op welke stap ze stond

DICHTER = "Dit kan je al goed. De leerstof gaat een stukje dicht."
TERUG = "Hier is de leerstof terug."
LANG_GELEDEN = "Dit is even geleden. De leerstof staat weer een stukje open."
NOG_LASTIG = "Nog lastig? In het menu Leerstof kan je dit rustig bekijken en proberen."


class Leerstof:
    """De leerstof bij één vraag: ze ligt vast zodra de vraag begint."""

    def __init__(self, o, v, stap, bericht="", altijd_open=False):
        self.soort, self.stap, self.bericht, self.altijd_open = v.data["soort"], stap, bericht, altijd_open
        self.naam = o.les[self.soort][0] if self.soort in o.les else ""
        self.steun = o.steun[self.soort]
        self.voorbeeld = _ander_voorbeeld(o, self.soort, v) if self.naam else None
        self.gespiekt = False
        self.klaar = False    # nagekeken: ze verklapt niets meer
        self.fout = None      # was de eerste poging fout, zonder hulp?

    def spiek(self):
        """Het kind vraagt de leerstof: dat mag altijd, voor deze ene vraag."""
        self.gespiekt = True

    def poging(self, goed, hulp):
        """Een antwoord is nagekeken; alleen het eerste telt."""
        if self.fout is None:
            self.fout = not goed and not hulp

    def gegevens(self):
        """Wat er in `extra` van het antwoord bij komt."""
        uit = {"ls_soort": self.soort, "ls_stap": self.stap, "ls_spiek": self.gespiekt, "ls_fout": bool(self.fout)}
        return {k: w for k, w in uit.items() if w is not False}

    def regels(self):
        """[(tekst, rol)] voor het vak Leerstof, of None: het gewone blad (een soort zonder voorbeeld in stappen)."""
        stap = OPEN if self.gespiekt or self.klaar else self.stap
        uit = [(self.bericht, "info")] if self.bericht and not self.klaar else []
        if stap == DICHT:
            return uit + [(LEERSTOF_DICHT, "dim")]
        if stap == STEUN:
            return uit + [(self.steun, "")]
        if self.voorbeeld is None:
            return None
        return uit + [(f"▸ {self.naam}", "accent"), (self.steun, "")] + [
            ("  " + (_met_gat(r) if stap == GATEN else r.tekst), "bold") for r in self.voorbeeld.regels]


def _met_gat(regel):
    if not regel.gat:
        return regel.tekst
    van, tot = regel.gat
    return regel.tekst[:van] + GAT + regel.tekst[tot:]


def _ander_voorbeeld(o, soort, v):
    """Een andere vraag van dezelfde soort, liefst zonder één getal van de vraag of haar antwoord (anders verklapt ze iets).
    Het toeval hangt vast aan de vraag: een reeks die weer opengaat, toont hetzelfde voorbeeld."""
    rng, zelf = random.Random(v.sleutel), les.Voorbeeld(v, [])
    eigen = _getallen(v)
    pogingen = [les.voorbeeld(o, soort, v.leerjaar, vorige=zelf, rng=rng) for _ in range(POGINGEN)]
    return min(pogingen, key=lambda vb: len(eigen & _getallen(vb.vraag)))


def _getallen(v):
    return set(re.findall(r"\d+(?:,\d+)?", f"{v.tekst} {v.verwacht}"))


def bij_vraag(opslag, kind_id, o, v, altijd_open=False, stap=None):
    """De Leerstof bij deze vraag, of None: dit onderwerp vervaagt niet. stap = van een vraag die weer opengaat."""
    soort = v.data.get("soort")
    if soort not in o.steun:
        return None
    if altijd_open:
        return Leerstof(o, v, OPEN, altijd_open=True)
    nu, bericht = stand(opslag.recente_antwoorden(kind_id, o.id, KIJK_TERUG)[::-1], soort, klok.nu().date(), soort in o.les)
    return Leerstof(o, v, stap or nu, bericht if stap in (None, nu) else "")


def stand(antwoorden, soort, vandaag, met_voorbeeld=True):
    """(stap, bericht) voor de volgende vraag van deze soort. antwoorden: oudste eerst."""
    trap = (OPEN, GATEN, STEUN, DICHT) if met_voorbeeld else (OPEN, STEUN, DICHT)
    i = juist = fout = 0
    vorige, bericht = None, ""

    for a in antwoorden:
        e = gegevens(a)
        if e.get("ls_soort") != soort or e.get("ls_stap") not in trap:
            continue
        if trap.index(e["ls_stap"]) != i:   # het antwoord zegt zelf op welke stap het stond (na 7 dagen, of altijd open)
            i, juist, fout = trap.index(e["ls_stap"]), 0, 0
        vorige, bericht = date.fromisoformat(a["dag"]), ""
        if e.get("ls_fout"):
            juist, fout = 0, fout + 1
        elif zelf_juist(a, e):
            juist, fout = juist + 1, 0
        if juist == NODIG:
            juist = 0
            if i < len(trap) - 1:
                i, bericht = i + 1, DICHTER
        elif fout == NODIG:
            fout, bericht = 0, TERUG if i else NOG_LASTIG
            i = max(0, i - 1)
    if i and (vandaag - vorige).days >= DAGEN:
        return trap[i - 1], LANG_GELEDEN
    return trap[i], bericht


def zelf_juist(a, e):
    """Meteen juist, zonder hulp (spieken gaat via F1 en telt dus ook als hulp)."""
    return bool(a["juist"] and not a["hulp"] and not e.get("ls_fout"))


def gegevens(antwoord):
    try:
        e = json.loads(antwoord.get("extra") or "{}")
    except (TypeError, ValueError):
        return {}
    return e if isinstance(e, dict) else {}
