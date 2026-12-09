"""Bouwsteen B5 (werk/wiskunde/README.md, 0.51): het rasterveld, een invoer-object in het vak Vraag zoals het
honderdveld. Het kind kleurt vakjes met de pijltjes en spatie of met een klik, Enter = nakijken. Het rooster, de
gegeven figuur en het antwoord komen uit de kern (kern/modellen.py: Rasterveld, raster_tekst)."""

import curses

from ..kern.modellen import lees_raster, raster_tekst
from ..kern.werkwijze import HINTS
from . import modellen as M
from .keuzes import _Object
from .scherm import ENTER, ENTER_TOETS, ESC, HULP

KLEUR_IETS = "Kleur eerst de vakjes (spatie of een klik)."


class RasterInvoer(_Object):
    """B5: vakjes kleuren op een rooster. De cursor begint op het eerste vrije vakje aan de kant van de as waar het
    antwoord komt (data["start"])."""
    naast = True  # een hoog object: de melding en de hint komen ernaast

    def __init__(self, v, o):
        super().__init__(v, o)
        self.gekleurd = set(self.m.gekleurd)
        self.cursor = tuple(v.data.get("start", (0, 0)))
        self.hint = HINTS["raster"]

    def hoogte(self, nagekeken=False):
        # minstens 5: naast een klein rooster (breuk × breuk, 0.54) past dan de melding van 3 regels
        return max(5, self.m.rijen + (1 if self.m.as_rij is not None else 0) + (1 if self.m.onder else 0) + 1)

    def knoppen(self):
        return [("spatie", "kleur", ord(" ")), ("Enter", "klaar", ENTER_TOETS), ("F1", "tip", HULP),
                ("Esc", "stoppen", ESC)]

    def model(self):
        from dataclasses import replace
        return replace(self.m, gekleurd=set(self.gekleurd))

    def teken(self, s, y, uitslag=None, hulp=False):
        bezig = uitslag is None
        juist = None if bezig else lees_juist(self.v.antwoord)
        M.teken_raster(s, y, self.model(), self.x0, self.cursor if bezig else None,
                       (lambda vak: ("vak", vak)) if bezig else None, juist)
        self.cursor_pos = None

    def toets(self, k):
        if isinstance(k, tuple):
            if k[0] == "vak":
                self.cursor = tuple(k[1])
                self.kleur()
            return None
        if k in ENTER:
            if not self.gekleurd:
                self.melding, self.melding_rol = KLEUR_IETS, "fout"
                return None
            self.melding = ""
            tekst = raster_tekst(self.gekleurd)
            return f"{len(self.gekleurd)} vakjes gekleurd", lees_raster(tekst)
        stap = {curses.KEY_LEFT: (0, -1), curses.KEY_RIGHT: (0, 1), curses.KEY_UP: (-1, 0), curses.KEY_DOWN: (1, 0)}
        if k in stap:
            r, c = self.cursor
            dr, dc = stap[k]
            self.cursor = (min(self.m.rijen - 1, max(0, r + dr)), min(self.m.kolommen - 1, max(0, c + dc)))
        elif k == ord(" "):
            self.kleur()
        return None

    def kleur(self):
        if self.cursor in self.m.vast:
            return
        self.gekleurd ^= {self.cursor}
        self.melding = ""


def lees_juist(antwoord):
    """De juiste vakjes uit het antwoord (raster_tekst)."""
    return {tuple(int(g) for g in stuk.split(",")) for stuk in (antwoord or "").split()}


INVOER = {"raster": RasterInvoer}
