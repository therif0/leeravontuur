"""De spin (#295, 1.37.0): het getal in het midden als een spinnetje, elke poot is een zin met een vakje erin. Hij kijkt naar het
vakje waar het kind typt en knippert af en toe. De vraag, het antwoord en het nakijken zijn die van de invultabel."""
import curses
import time
from decimal import Decimal

from ..kern.getal import fmt_groot
from . import thema
from .avatar import kan_pixels
from .invultabel import InvultabelInvoer

VAK_B = 9                      # een vakje: ✔ of ✘ (of een spatie), 7 cijfers en een spatie, of 8 cijfers
LIJF_B, HOOGTE = 11, 7
POOT_B = 6                     # van het lijf tot de zin
BREED = 94                     # zo breed is het vak Vraag naast het maatje
KNIPPER_ELKE, KNIPPER_DUUR = 12.0, 0.2   # seconden
WIT, PUPIL = "#ffffff", "#1f5fd0"
# poot i: 0 = linksboven, 1 = rechtsboven, 2 = linksonder, 3 = rechtsonder (dezelfde volgorde als het antwoord)
LINKS, RECHTS, BOVEN = (0, 2), (1, 3), (0, 1)


class SpinInvoer(InvultabelInvoer):
    """Dezelfde vakjes, hetzelfde antwoord en hetzelfde nakijken als de invultabel; alleen anders getekend."""

    def __new__(cls, v, o):
        """Een spin; elke andere invultabel blijft een gewone InvultabelInvoer."""
        return super().__new__(cls) if (v.data or {}).get("vorm") == "spin" else InvultabelInvoer(v, o)

    def __init__(self, v, o):
        super().__init__(v, o)
        self.begin = time.monotonic()
        self.beweegt = False

    # ---- maten -----------------------------------------------------------------------------------------------
    def zin_b(self, poten):
        """De langste zin van deze poten, met het vakje in plaats van de …"""
        return max(len(self.m.koppen[i]) - 1 + VAK_B for i in poten)

    def nodig(self):
        return self.zin_b(LINKS) + self.zin_b(RECHTS) + 2 * POOT_B + LIJF_B

    def past(self):
        """In een smal vak (de leraar kijkt een toets na, met de uitwerking ernaast) blijft het de gewone tabel."""
        return self.breed is None or self.nodig() <= self.breed

    def lijf_x(self):
        """Het lijf staat in het midden van het vak; bij een heel lange zin schuift het net genoeg op."""
        breed = max(self.breed or BREED, self.nodig())
        midden = (breed - LIJF_B) // 2
        return self.x0 + min(max(midden, self.zin_b(LINKS) + POOT_B), breed - self.zin_b(RECHTS) - POOT_B - LIJF_B)

    def hoogte(self, nagekeken=False):
        return HOOGTE if self.past() else super().hoogte(nagekeken)

    # ---- de ogen ---------------------------------------------------------------------------------------------
    def fase(self):
        return (time.monotonic() - self.begin) % KNIPPER_ELKE

    def ogen_dicht(self):
        return self.beweegt and self.fase() >= KNIPPER_ELKE - KNIPPER_DUUR

    def wacht_ms(self):
        """Zo lang hoogstens wachten op een toets: tot de ogen dicht of weer open moeten. Zonder beweging: None."""
        if not self.beweegt:
            return None
        rest = (KNIPPER_ELKE if self.ogen_dicht() else KNIPPER_ELKE - KNIPPER_DUUR) - self.fase()
        return max(20, int(rest * 1000) + 10)

    def teken_oog(self, s, y, x):
        """Een oog = 2 tekens breed, 2 × 2 pixels: de pupil staat in de hoek van het vakje waar het kind typt."""
        if self.ogen_dicht():
            s.put(y, x, "──", "accent")
        elif getattr(s, "inst", None) is None or not kan_pixels(s):
            s.put(y, x, "● " if self.cursor in LINKS else " ●", "accent")
        else:
            for k in range(2):
                hier = (k == 0) == (self.cursor in LINKS)
                boven = PUPIL if hier and self.cursor in BOVEN else WIT
                onder = PUPIL if hier and self.cursor not in BOVEN else WIT
                s.put(y, x + k, "▀", thema.pixel(boven, onder))

    # ---- tekenen ---------------------------------------------------------------------------------------------
    def teken_lijf(self, s, y, x):
        r, binnen = "accent", LIJF_B - 2
        s.put(y, x, "╭" + "─" * binnen + "╮", r)
        for dy, (links, rechts) in enumerate(("││", "┤├", "││", "┤├"), 1):
            s.put(y + dy, x, links, r)
            s.put(y + dy, x + LIJF_B - 1, rechts, r)
        s.put(y + 5, x, "╰" + "─" * binnen + "╯", r)
        for ox in (x + 2, x + 7):
            s.put(y + 1, ox, "━━", r)          # de wenkbrauwen
            self.teken_oog(s, y + 2, ox)
        s.put(y + 4, x + 1, fmt_groot(Decimal(self.v.data["x"])).center(binnen), "bold")

    def teken_poten(self, s, y, x):
        """De 4 poten, links en rechts gespiegeld. x = de linkerkant van het lijf."""
        for dy, dx, stuk in ((0, -4, "╭─╮"), (1, -5, "─╯ │"), (2, -2, "╰─"),
                             (4, -2, "╭─"), (5, -4, "╭─╯"), (6, -5, "─╯")):
            s.put(y + dy, x + dx, stuk, "dim")
        r = x + LIJF_B
        for dy, dx, stuk in ((0, 1, "╭─╮"), (1, 1, "│ ╰─"), (2, 0, "─╯"),
                             (4, 0, "─╮"), (5, 1, "╰─╮"), (6, 3, "╰─")):
            s.put(y + dy, r + dx, stuk, "dim")

    def teken_zin(self, s, y, x, i, bezig, goed):
        """De omschrijving, met het vakje op de plaats van de …"""
        voor, na = self.m.koppen[i].split("…")
        s.put(y, x, voor, "bold")
        cx, tekst = x + len(voor), self.bufs[i]
        if bezig:
            inhoud = tekst.rjust(VAK_B - 1) + " " if tekst else ("·" * (VAK_B - 2)).center(VAK_B)
            s.put(y, cx, inhoud, "cursor" if i == self.cursor else "accent")
            s.zones.voeg(y, cx, 1, VAK_B, ("cel", i))
            if i == self.cursor:
                self.cursor_pos = (y, cx + VAK_B - 1)
        else:
            s.put(y, cx + 1, (tekst.rjust(VAK_B - 2) + " ")[:VAK_B - 1], "goedvak" if goed else "foutvak")
            s.put(y, cx, "✔" if goed else "✘", "goed" if goed else "fout")
        s.put(y, cx + VAK_B, na, "bold")

    def teken(self, s, y, uitslag=None, hulp=False):
        bezig = uitslag is None
        self.beweegt = False
        if not self.past():
            return super().teken(s, y, uitslag, hulp)
        inst = getattr(s, "inst", None)   # meten zonder scherm: geen beweging
        self.beweegt = bezig and not self.stil and inst is not None and inst.animaties
        self.cursor_pos = None
        x = self.lijf_x()
        self.teken_poten(s, y, x)
        self.teken_lijf(s, y, x)
        oordeel = [None] * 4 if bezig else self.oordeel()
        for i, kop in enumerate(self.m.koppen):
            zx = x - POOT_B - (len(kop) - 1 + VAK_B) if i in LINKS else x + LIJF_B + POOT_B
            self.teken_zin(s, y + (1 if i in BOVEN else 6), zx, i, bezig, oordeel[i])

    # ---- toetsen ---------------------------------------------------------------------------------------------
    def cel_b(self):
        return VAK_B + 1 if self.past() else super().cel_b()   # het kind mag cel_b() - 2 = 8 cijfers typen

    def toets(self, k):
        kant = {curses.KEY_LEFT: self.cursor & 2, curses.KEY_RIGHT: self.cursor | 1,
                curses.KEY_UP: self.cursor & 1, curses.KEY_DOWN: self.cursor | 2}.get(k)
        if kant is not None:
            self.cursor = kant
            return None
        return super().toets(k)


INVOER = {"invultabel": SpinInvoer}   # na die van invultabel.py (werkwijze.py)
