"""Bouwsteen B4 (werk/wiskunde/README.md, 0.49): de invultabel, bv. een verhoudingstabel. Een invoer-object in het vak
Vraag (vraag_object.py), zoals de meerkeuzevraag: rijen met een kop (meestal 2; een grondplan meer, 0.52), het kind
vult de lege vakjes in. De tabel en het antwoord komen uit de kern (kern/modellen.py: Invultabel, invul_tekst,
lees_invul)."""

import curses

from ..kern.frans import accenten as FA
from ..kern.modellen import invul_tekst, invul_waarden, lees_invul
from ..kern.taal import spelling as SP
from ..kern.werkwijze import GEEN_GETAL, HINTS
from .accentbalk import accentbalk
from .keuzes import _Object
from .scherm import BACKSPACE, ENTER, ENTER_TOETS, ESC, HULP, TAB, teken_van

TOEGELATEN = "0123456789,."  # een verhoudingstabel heeft geen negatieve getallen
VUL_ALLES = "Vul eerst alle lege vakjes in."


class InvultabelInvoer(_Object):
    """B4: de lege vakjes van een tabel invullen. Typ een getal; ←→, Tab of een klik = een ander vakje, ↑↓ = het lege
    vakje in de rij erboven of eronder; Enter = nakijken (pas als alles ingevuld is)."""

    def __init__(self, v, o):
        super().__init__(v, o)
        self.lege = self.m.lege()
        self.bufs = ["" for _ in self.lege]
        self.cursor = 0
        self.hint = HINTS["invultabel"]

    # ---- maten -------------------------------------------------------------------------------------------------
    def kop_b(self):
        return max(len(k) for k in self.m.koppen) + 1

    def cel_b(self):
        juist = invul_waarden(self.v.antwoord) if isinstance(self.v.antwoord, str) else []
        langste = max([len(c) for rij in self.m.rijen for c in rij if c] + [len(j) for j in juist] + [2])
        return langste + 3  # lucht om te typen

    def kolommen(self):
        """De x van elke cel (de binnenkant, na de │)."""
        x, cw = self.x0 + self.kop_b() + 1, self.cel_b()
        return [x + 1 + k * (cw + 1) for k in range(len(self.m.rijen[0]))]

    def naast(self):
        """Het ✔ of ✘ naast het vakje (in plaats van eronder) als er meer lege vakjes in één kolom staan."""
        return len({k for _, k in self.lege}) < len(self.lege)

    def hoogte(self, nagekeken=False):
        return 2 * len(self.m.rijen) + 2  # rand en rij per rij, de onderrand en de rij met ✔ ✘ (2 rijen: 6)

    def knoppen(self):
        return [("Tab", "volgend vakje", TAB), ("Enter", "klaar", ENTER_TOETS), ("F1", "tip", HULP),
                ("Esc", "stoppen", ESC)]

    # ---- tekenen -----------------------------------------------------------------------------------------------
    def oordeel(self):
        """Na het nakijken: per leeg vakje juist (True) of fout (False)."""
        juist = invul_waarden(self.v.antwoord)
        gegeven = invul_waarden(lees_invul(invul_tekst(self.bufs)) or "") if all(self.bufs) else []
        return [i < len(gegeven) and i < len(juist) and gegeven[i] == juist[i] for i in range(len(self.lege))]

    def teken(self, s, y, uitslag=None, hulp=False):
        bezig = uitslag is None
        cw, xs = self.cel_b(), self.kolommen()
        n = len(xs)
        x = xs[0] - 1
        lijn = lambda l, m, r: l + m.join(["─" * cw] * n) + r  # noqa: E731
        n_r = len(self.m.rijen)
        s.put(y, x, lijn("┌", "┬", "┐"), "dim")
        for r in range(1, n_r):
            s.put(y + 2 * r, x, lijn("├", "┼", "┤"), "dim")
        s.put(y + 2 * n_r, x, lijn("└", "┴", "┘"), "dim")
        oordeel = None if bezig else self.oordeel()
        self.cursor_pos = None
        for r, rij in enumerate(self.m.rijen):
            ry = y + 1 + 2 * r
            s.put(ry, self.x0, self.m.koppen[r].ljust(self.kop_b()), "bold")
            s.put(ry, x, "│", "dim")
            for k, cel in enumerate(rij):
                cx = xs[k]
                if cel is not None:
                    s.put(ry, cx, cel.rjust(cw - 1) + " ", "")
                else:
                    i = self.lege.index((r, k))
                    tekst = self.bufs[i]
                    if bezig:
                        rol = "cursor" if i == self.cursor else "accent"
                        s.put(ry, cx, (tekst.rjust(cw - 1) + " ") if tekst else ("·" * (cw - 2)).center(cw), rol)
                        s.zones.voeg(ry, cx, 1, cw, ("cel", i))
                        if i == self.cursor:
                            self.cursor_pos = (ry, cx + cw - 1)
                    else:
                        goed = oordeel[i]
                        s.put(ry, cx, tekst.rjust(cw - 1) + " ", "goedvak" if goed else "foutvak")
                        teken, rol = ("✔", "goed") if goed else ("✘", "fout")
                        if self.naast():  # meer lege vakjes in één kolom (aanzicht van rechts, 0.53): ernaast
                            s.put(ry, cx + cw + 2, teken, rol)
                        else:
                            s.put(y + 2 * n_r + 1, cx + cw // 2, teken, rol)
                s.put(ry, cx + cw, "│", "dim")

    # ---- toetsen -----------------------------------------------------------------------------------------------
    def toets(self, k):
        if isinstance(k, tuple):
            if k[0] == "cel" and 0 <= k[1] < len(self.lege):
                self.cursor = k[1]
                self.melding = ""
            return None
        n = len(self.lege)
        if k in (TAB, curses.KEY_RIGHT):
            self.cursor = (self.cursor + 1) % n
        elif k == curses.KEY_LEFT:
            self.cursor = (self.cursor - 1) % n
        elif k in (curses.KEY_UP, curses.KEY_DOWN):
            self.andere_rij(1 if k == curses.KEY_DOWN else -1)
        elif k in BACKSPACE:
            self.bufs[self.cursor] = self.bufs[self.cursor][:-1]
        elif k in ENTER:
            return self.klaar()
        else:
            ch = teken_van(k)
            if ch and ch in TOEGELATEN and len(self.bufs[self.cursor]) < self.cel_b() - 2:
                self.bufs[self.cursor] += "," if ch == "." else ch
                self.melding = ""
        return None

    def andere_rij(self, stap):
        """Naar de volgende rij met een leeg vakje, naar onder (1) of naar boven (-1), en na de laatste weer naar de
        eerste. Daar het lege vakje dat het dichtst bij deze kolom staat."""
        r, k = self.lege[self.cursor]
        n = len(self.m.rijen)
        anders = [((rr - r) * stap % n, abs(kk - k), i) for i, (rr, kk) in enumerate(self.lege) if rr != r]
        if anders:
            self.cursor = min(anders)[2]

    def klaar(self):
        leeg = [i for i, b in enumerate(self.bufs) if not b.strip()]
        if leeg:
            self.cursor, self.melding, self.melding_rol = leeg[0], VUL_ALLES, "fout"
            return None
        gelezen = lees_invul(invul_tekst(self.bufs), len(self.lege))
        if gelezen is None:
            self.melding, self.melding_rol = GEEN_GETAL, "fout"
            return None
        self.melding = ""
        return invul_tekst(self.bufs), gelezen


INVOER = {"invultabel": InvultabelInvoer}


class FransTabelInvoer(InvultabelInvoer):
    """Frans (F3, 0.68): vervoegen in een tabel. Eén kolom met de vormen van één werkwoord (je … ils, elles); typen
    met letters, de snelcodes (e' wordt é) en de letterbalk. Het vakje is juist volgens de kern (o.cel_juist: een accent
    telt niet in de ASCII-modus, j'aime mag ook in het vakje van j'). ✔ of ✘ staat naast elk vakje."""
    TEKENS = "'’- " + FA.SNEL_TEKENS

    def __init__(self, v, o):
        super().__init__(v, o)
        self.hint = HINTS["frans_tabel"].replace(" (é = e')", "") if SP.ZONDER_TEKENS else HINTS["frans_tabel"]

    def kop_b(self):
        return max(len(k) for k in self.m.koppen) + 2

    def cel_b(self):
        juist = [j.strip() for j in str(self.v.antwoord).split(";")]
        # + 6: het onderwerp mag erbij (elles parlent)
        return max([len(c) for rij in self.m.rijen for c in rij if c] + [len(j) for j in juist] + [6]) + 4 + 6

    def naast(self):
        return True

    def hoogte(self, nagekeken=False):
        return len(self.m.rijen) + 2 + (0 if nagekeken or SP.ZONDER_TEKENS else 2)

    def oordeel(self):
        return [bool(b.strip()) and self.o.cel_juist(self.v, i, b) for i, b in enumerate(self.bufs)]

    def teken(self, s, y, uitslag=None, hulp=False):
        bezig = uitslag is None
        kb, cw, x = self.kop_b(), self.cel_b(), self.x0
        n = len(self.m.rijen)
        s.put(y, x, "┌" + "─" * kb + "┬" + "─" * cw + "┐", "dim")
        s.put(y + 1 + n, x, "└" + "─" * kb + "┴" + "─" * cw + "┘", "dim")
        oordeel = None if bezig else self.oordeel()
        self.cursor_pos = None
        for r, rij in enumerate(self.m.rijen):
            ry, cx = y + 1 + r, x + 2 + kb
            s.put(ry, x, "│", "dim")
            s.put(ry, x + 1, (" " + self.m.koppen[r]).ljust(kb), "bold")
            s.put(ry, x + 1 + kb, "│", "dim")
            if rij[0] is not None:
                s.put(ry, cx, (" " + rij[0]).ljust(cw), "")
            else:
                i = self.lege.index((r, 0))
                tekst = self.bufs[i]
                if bezig:
                    rol = "cursor" if i == self.cursor else "accent"
                    s.put(ry, cx, (" " + (tekst or "·" * (cw - 3))).ljust(cw), rol)
                    s.zones.voeg(ry, cx, 1, cw, ("cel", i))
                    if i == self.cursor:
                        self.cursor_pos = (ry, cx + 1 + len(tekst))
                else:
                    goed = oordeel[i]
                    s.put(ry, cx, (" " + tekst).ljust(cw), "goedvak" if goed else "foutvak")
                    s.put(ry, cx + cw + 2, "✔" if goed else "✘", "goed" if goed else "fout")
            s.put(ry, cx + cw, "│", "dim")
        if bezig and not SP.ZONDER_TEKENS:
            accentbalk(s, y + n + 3, x, max(10, (self.breed or 60)))

    def toets(self, k):
        if isinstance(k, tuple) and k[0] != "teken":
            return super().toets(k)
        n = len(self.lege)
        if k in (TAB, curses.KEY_DOWN):
            self.cursor = (self.cursor + 1) % n
        elif k == curses.KEY_UP:
            self.cursor = (self.cursor - 1) % n
        elif k in BACKSPACE:
            self.bufs[self.cursor] = self.bufs[self.cursor][:-1]
        elif k in ENTER:
            return self.klaar()
        else:
            ch = teken_van(k)
            buf = self.bufs[self.cursor]
            if ch and (ch.isalpha() or ch in self.TEKENS) and len(buf) < self.cel_b() - 2:
                self.bufs[self.cursor] = FA.snelcode(buf + ch)
                self.melding = ""
        return None

    def klaar(self):
        leeg = [i for i, b in enumerate(self.bufs) if not b.strip()]
        if leeg:
            self.cursor, self.melding, self.melding_rol = leeg[0], VUL_ALLES, "fout"
            return None
        tekst = "; ".join(b.strip() for b in self.bufs)
        self.melding = ""
        return tekst, self.o.lees_vraag(self.v, tekst)


INVOER["frans_tabel"] = FransTabelInvoer
