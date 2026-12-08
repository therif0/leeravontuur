"""Schatten en controleren: een vraag bij een verhaal met 2 of 3 keuzes (ongeveer hoeveel? kan dat kloppen?).
Een invoer-object voor de Oefenaar (vraagstukvakken.py tekent de vakken)."""

import curses
import textwrap

from ..kern import verhaal as V
from ..kern.wiskunde import vraagstukken as VS
from .scherm import ENTER, ENTER_TOETS, ESC, HULP, teken_van
from .vraagstuk import _MetTip

NAAST_MAATJE = 58  # de vraag: hoogstens zo breed (zo staat ze naast het maatje)


class KeuzeInvoer(_MetTip):
    """Een vraag bij een verhaal met 2 of 3 keuzes (a, b, c): typen, ↑↓ en Enter, of klikken."""
    geen_tweede_kans = True  # kiezen: raden is te makkelijk

    def __init__(self, v, o):
        self.v, self.o, self.m = v, o, v.model
        self.lijnen = V.regels(self.m.verhaal.zinnen, VS.BREEDTE)
        self.vraag = textwrap.wrap(self.m.vraag, NAAST_MAATJE)[:3]
        self.sel, self.gekozen = 0, None
        self.melding, self.melding_rol = "", "fout"
        self.fouten, self.diagnose, self.cursor_pos = 0, None, None
        self.uitleg_na, self.extra = [], None
        letters = ", ".join("abc"[:len(self.m.opties)])
        self.hint = f"{letters} (of ↑↓ en Enter, of klik) = kies"

    def knoppen(self):
        return [("↑↓", "kiezen", None), ("Enter", "ok", ENTER_TOETS), ("F1", "leerstof" if self.tip_aan else "tip", HULP),
                ("Esc", "stoppen", ESC)]

    def toets(self, k):
        if k == HULP:
            self.tip_aan = True
            return None
        if isinstance(k, tuple):
            if k[0] == "optie":
                self.sel = k[1]
                return self.klaar()
            return None
        ch = teken_van(k)
        if k in (curses.KEY_UP, curses.KEY_DOWN):
            self.sel = (self.sel + (1 if k == curses.KEY_DOWN else -1)) % len(self.m.opties)
        elif ch and ch.lower() in "abc"[:len(self.m.opties)]:
            self.sel = "abc".index(ch.lower())
            return self.klaar()
        elif k in ENTER:
            return self.klaar()
        return None

    def vak_regels(self, breed, uitslag=None, kort=False):
        """De schermen met vakken: de vraag en de keuzes onder het verhaal, als (tekst, rol, klik) per rij."""
        bezig = uitslag is None
        uit = [(stuk, "bold", None) for stuk in textwrap.wrap(self.m.vraag, breed)]
        if not kort:
            uit.append(("", "", None))
        for j, optie in enumerate(self.m.opties):
            teken, rol = ("▸", "bold") if bezig and self.sel == j else (" ", "")
            if not bezig and not self.uitwerking:  # een examen: alleen wat het kind koos
                teken = "•" if j == self.gekozen else " "
            elif not bezig:
                if j == self.m.juist:
                    teken, rol = "✔", "goed"
                elif j == self.gekozen:
                    teken, rol = "✘", "fout"
            for k, stuk in enumerate(textwrap.wrap(f"{'abc'[j]}) {optie}", breed - 2, subsequent_indent="   ")):
                uit.append(((f"{teken} " if k == 0 else "  ") + stuk, rol, ("optie", j) if bezig else None))
        return uit

    def klaar(self):
        self.gekozen = self.sel
        self.uitleg_na = list(self.m.uitleg)
        self.bewaar()
        return f"{'abc'[self.sel]}) {self.m.opties[self.sel]}", "abc"[self.sel]

    def hulp(self, o):
        return o.tip(self.v)

    def rijen(self):
        return []


INVOER = {"keuze": KeuzeInvoer}
