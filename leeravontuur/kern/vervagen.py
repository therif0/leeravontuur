"""De leerstof naast een vraag vervaagt als het goed gaat, en komt terug als het misgaat (werk/leerstof.md, fase 2).

- 4 stappen: het hele voorbeeld, het voorbeeld met gaten, alleen het geheugensteuntje, dicht. Per soort vraag.
  Bij regels (Spelling): het blad met voorbeelden, het blad zonder voorbeelden, het geheugensteuntje, dicht. Per regel.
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
POGINGEN_VORM = 60   # als het voorbeeld ook dezelfde vorm moet hebben (Onderwerp.les_vorm)
KIJK_TERUG = 200   # antwoorden van het onderwerp; de oudste zegt zelf op welke stap ze stond

DICHTER = "Dit kan je al goed. De leerstof gaat een stukje dicht."
TERUG = "Hier is de leerstof terug."
LANG_GELEDEN = "Dit is even geleden. De leerstof staat weer een stukje open."
NOG_LASTIG = "Nog lastig? In het menu Leerstof kan je dit rustig bekijken en proberen."


class Leerstof:
    """De leerstof bij één vraag: ze ligt vast zodra de vraag begint."""

    def __init__(self, o, v, stap, bericht="", altijd_open=False):
        self.soort, self.stap, self.bericht, self.altijd_open = o.les_soort(v), stap, bericht, altijd_open
        self.naam = les.naam(o, self.soort)
        self.steun = o.steun[self.soort]
        self.op_blad = o.les_met_regels     # de regels staan op het gewone blad: eerst met hun voorbeelden, dan zonder
        self.voorbeeld = _ander_voorbeeld(o, self.soort, v) if self.naam and not self.op_blad else None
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

    def blad(self, brief):
        """Het gewone blad bij deze vraag: met de melding erboven, en op stap GATEN zonder de voorbeelden."""
        if self.op_blad and self.stap == GATEN and not (self.gespiekt or self.klaar):
            brief = [(tekst, rol) for tekst, rol in brief if rol != "dim"]
        return [(self.bericht, "info"), ("", "")] + brief if self.bericht and not self.klaar else brief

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
            ("  " + regel, "bold") for regel in (_met_gaten(self.voorbeeld) if stap == GATEN else [r.tekst for r in self.voorbeeld.regels])]


def _met_gaten(voorbeeld):
    """De regels zoals bij Probeer: een getal dat in een gat hoort, staat ook niet in de regels eronder."""
    invullen = les.Invullen(voorbeeld)
    return [GAT.join(invullen.rond_gat(i)) if r.gat else r.tekst for i, r in enumerate(voorbeeld.regels)]


def _ander_voorbeeld(o, soort, v):
    """Een andere vraag van dezelfde soort (en vorm), liefst zonder één getal van de vraag of haar antwoord (anders verklapt ze iets).
    Kan dat niet (kleine getallen, een vaste schaal), dan telt het antwoord eerst: dat staat liefst in geen enkele regel.
    Het toeval hangt vast aan de vraag: een reeks die weer opengaat, toont hetzelfde voorbeeld."""
    rng, zelf = random.Random(v.sleutel), les.Voorbeeld(v, [])
    eigen, antwoord = _getallen(f"{v.tekst} {v.verwacht}"), _getallen(v.verwacht)
    beste, minst, leerjaar, vorm = None, None, les.jaar_met(o, soort, v.leerjaar), o.les_vorm(v)
    for _ in range(POGINGEN if vorm is None else POGINGEN_VORM):
        vb = les.voorbeeld(o, soort, leerjaar, vorige=zelf, rng=rng)
        verklapt = (o.les_vorm(vb.vraag) != vorm,
                    antwoord <= _getallen(" ".join(r.tekst for r in vb.regels)),
                    len(eigen & _getallen(f"{vb.vraag.tekst} {vb.vraag.verwacht}")))
        if minst is None or verklapt < minst:
            beste, minst = vb, verklapt
        if minst == (False, False, 0):
            break
    return beste


def _getallen(tekst):
    """De getallen in een tekst; een breuk (3/4) en een uur (9.45) zijn één getal."""
    return set(re.findall(r"\d+(?:[,./]\d+)?", str(tekst)))


def bij_vraag(opslag, kind_id, o, v, altijd_open=False, stap=None):
    """De Leerstof bij deze vraag, of None: dit onderwerp vervaagt niet. stap = van een vraag die weer opengaat."""
    soort = o.les_soort(v) if o.steun else None
    if soort not in o.steun:
        return None
    if altijd_open:
        return Leerstof(o, v, OPEN, altijd_open=True)
    nu, bericht = stand(opslag.recente_antwoorden(kind_id, o.id, KIJK_TERUG)[::-1], soort, klok.nu().date(), bool(les.naam(o, soort)))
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
    """Meteen juist, zonder hulp (spieken telt in het antwoord ook als hulp)."""
    return bool(a["juist"] and not a["hulp"] and not e.get("ls_fout"))


def gegevens(antwoord):
    try:
        e = json.loads(antwoord.get("extra") or "{}")
    except (TypeError, ValueError):
        return {}
    return e if isinstance(e, dict) else {}
