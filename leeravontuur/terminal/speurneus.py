"""De Speurneus: een ander kind loste een vraagstuk op; kies de foute regel (of 'alles is juist') en waarom.
Een invoer-object voor de Oefenaar (vraagstukvakken.py tekent de vakken)."""

import curses
import textwrap

from ..kern import verhaal as V
from ..kern.wiskunde import vraagstukken as VS
from .scherm import BACKSPACE, ENTER, ENTER_TOETS, ESC, HULP, teken_van
from .vraagstuk import _MetTip


class SpeurInvoer(_MetTip):
    """Kies de foute regel (of 'alles is juist'), en dan waarom (a, b of c)."""
    HINT_REGEL = "↑↓ = kies een regel · Enter = hier zit de fout (of kies 'Alles is juist')"
    geen_tweede_kans = True  # kiezen: raden is te makkelijk

    def __init__(self, v, o):
        self.v, self.o, self.m = v, o, v.model
        self.lijnen = V.regels(self.m.verhaal.zinnen, VS.BREEDTE)
        self.n = len(self.m.regels)
        self.sel, self.regel, self.reden = 1, None, 0   # sel: 1..n, of 0 = alles juist
        self.melding, self.melding_rol = "", "fout"
        self.fouten, self.diagnose, self.cursor_pos = 0, None, None
        self.uitleg_na, self.extra = [], None
        self.hint = self.HINT_REGEL

    def knoppen(self):
        return [("↑↓", "kiezen", None), ("Enter", "ok", ENTER_TOETS), ("F1", "leerstof" if self.tip_aan else "tip", HULP),
                ("Esc", "stoppen", ESC)]

    def toets(self, k):
        if k == HULP:
            self.tip_aan = True
            return None
        if isinstance(k, tuple):
            if k[0] == "regel":
                self.sel = k[1]
                return self.kies_regel()
            if k[0] == "reden":
                self.reden = k[1]
                return self.klaar()
            if k[0] == "terug":  # een klik op stap 1 of op de gekozen regel: zoals Backspace
                self.andere_regel()
            return None
        ch = teken_van(k)
        if self.regel is None:
            if k in (curses.KEY_UP, curses.KEY_DOWN):
                volgorde = list(range(1, self.n + 1)) + [0]
                i = volgorde.index(self.sel) + (1 if k == curses.KEY_DOWN else -1)
                self.sel = volgorde[i % len(volgorde)]
            elif ch and ch.isdigit() and int(ch) <= self.n:
                self.sel = int(ch)
                return self.kies_regel()
            elif k in ENTER:
                return self.kies_regel()
            return None
        if k in (curses.KEY_UP, curses.KEY_DOWN):
            self.reden = (self.reden + (1 if k == curses.KEY_DOWN else -1)) % len(self.m.redenen)
        elif ch and ch.lower() in "abc"[:len(self.m.redenen)]:
            self.reden = "abc".index(ch.lower())
            return self.klaar()
        elif k in ENTER:
            return self.klaar()
        elif k in BACKSPACE:
            self.andere_regel()
        return None

    def andere_regel(self):
        """Toch een andere regel kiezen (Backspace, of een klik): terug naar stap 1, met de hint van stap 1."""
        self.regel = None
        self.hint = self.HINT_REGEL

    def vak_regels(self, breed, uitslag=None, kort=False):
        """De schermen met vakken: wat onder het verhaal komt, als (tekst, rol, klik) per rij, gebroken op breed.
        kort: als het vak te klein is (eens een regel gekozen: alleen die regel, geen lege rijen)."""
        bezig, m = uitslag is None, self.m
        uit = [(stuk, "bold", None) for stuk in textwrap.wrap(VS.speur_vraag(m), breed)]
        if not kort:
            uit.append(("", "", None))
        for i, tekst in enumerate(m.regels, 1):
            if kort and bezig and self.regel is not None and i != self.regel:
                continue
            gekozen = self.regel == i or (self.regel is None and bezig and self.sel == i)
            teken, rol = ("▸", "bold") if gekozen and bezig else (" ", "")
            if not bezig and not self.uitwerking:  # een examen: alleen wat het kind koos
                teken = "•" if self.regel == i else " "
            elif not bezig:
                if i == m.fout:
                    teken, rol = "✘", "fout"
                elif self.regel == i:
                    teken, rol = "?", "accent"
            actie = ("regel", i) if bezig and self.regel is None else ("terug",) if bezig else None
            for j, stuk in enumerate(textwrap.wrap(tekst, breed - 5) or [""]):
                uit.append(((f"{teken} {i}  " if j == 0 else "     ") + stuk, rol, actie))
        if bezig and self.regel is None:
            uit.append((f"{'▸' if self.sel == 0 else ' '} 0  Alles is juist!", "bold" if self.sel == 0 else "goed",
                        ("regel", 0)))
        elif bezig:
            if not kort:
                uit.append(("", "", None))
            uit.append((f"Wat ging er mis in regel {self.regel}?", "bold", None))
            for j, reden in enumerate(m.redenen):
                for k, stuk in enumerate(textwrap.wrap(f"{'abc'[j]}) {reden}", breed - 2, subsequent_indent="   ")):
                    uit.append(((("▸ " if self.reden == j else "  ") if k == 0 else "  ") + stuk,
                                "bold" if self.reden == j else "", ("reden", j)))
        return uit

    def stappen_regels(self, uitslag=None, examen=False):
        """Het vak Stappen: 1 Welke regel? en 2 Waarom fout? (✔ gedaan, ▸ nu; na het nakijken ✔ of ✘)."""
        m = self.m
        if uitslag is None:
            een = ("✔", "goed") if self.regel else ("▸", "bold")
            twee = ("▸", "bold") if self.regel else (" ", "dim")
        elif examen:
            een, twee = ("·", ""), ((" ", "") if self.sel == 0 else ("·", ""))
        else:
            regel_ok = (self.sel == 0 and not m.fout) or (self.regel is not None and self.regel == m.fout)
            een = ("✔", "goed") if regel_ok else ("✘", "fout")
            twee = ((" ", "") if self.sel == 0 or self.regel is None or not regel_ok else
                    ("✔", "goed") if self.reden == m.reden else ("✘", "fout"))
        uit = [(f"{een[0]} 1 Welke regel?", een[1], ("terug",) if uitslag is None and self.regel else None)]
        if self.regel:
            uit.append((f"    regel {self.regel}", "dim", None))
        elif uitslag is not None and self.sel == 0:
            uit.append(("    alles juist", "dim", None))
        uit.append((f"{twee[0]} 2 Waarom fout?", twee[1], None))
        return uit

    def kies_regel(self):
        if self.sel == 0:
            return self.klaar()
        self.regel = self.sel
        self.melding, self.melding_rol = "", "fout"
        self.hint = "↑↓ of a, b, c = kies de reden · Enter = ok · Backspace = een andere regel"
        return None

    def klaar(self):
        antwoord = "0" if self.sel == 0 else f"{self.regel}{'abc'[self.reden]}"
        tekst = "alles is juist" if self.sel == 0 else f"regel {self.regel}, reden {'abc'[self.reden]}"
        self.uitleg_na = [self.m.uitleg] if self.m.fout else []
        self.bewaar()
        return tekst, antwoord

    def hulp(self, o):
        return o.tip(self.v)

    def rijen(self):
        return []


INVOER = {"speur": SpeurInvoer}
