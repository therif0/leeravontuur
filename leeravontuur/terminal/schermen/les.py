"""Kijk en Probeer (werk/leerstof.md): een voorbeeld komt regel per regel, en daarna vult het kind zelf de gaten in.

Wat er staat en wat juist is, komt uit de kern (kern/les.py). Het is geen oefening: geen punten, geen fouten, niets bewaard."""

import curses

from ...kern import les as L
from .. import vak
from ..indeling import blok
from ..scherm import BACKSPACE, ENTER, ENTER_TOETS, ESC, HULP, TAB, TerugNaar, teken_van
from ..tekst import regels as breek

UITLEG_X = 46      # hier begint de uitleg naast een regel, of verder als een regel met haar gat zo lang is
RIJ_H = 3          # een regel van het voorbeeld met zijn uitleg (hoogstens 2 regels) en een lege rij
KIJK, PROBEER = "Kijk", "Probeer"
ANDERE, OEFENEN = "n", "o"
DELEN = {"k": KIJK, "p": PROBEER}


class Les:
    def __init__(self, app, onderwerp):
        self.app, self.s, self.o = app, app.s, onderwerp
        self.jaar = app.leerjaar_voor(onderwerp.id)

    def kies(self, kr):
        """Welke soort, of alles op 1 blad. True = het kind wil nu oefenen."""
        from ..navigatie import ALLES_OP_1_BLAD
        soorten, sel = L.soorten(self.o, self.jaar), 0
        while True:
            try:
                k = self.s.menu(kr, "Wat wil je bekijken?", [(naam, f"bv. {bv}") for _, naam, bv in soorten]
                                + [(ALLES_OP_1_BLAD, "")], start=sel)
                if k is None:
                    return False
                sel = k
                if k == len(soorten):
                    self.blad(kr + [ALLES_OP_1_BLAD])
                elif self.toon(kr + [soorten[k][1]], soorten[k][0]):
                    return True
            except TerugNaar as t:   # een klik op de broodkruimel: terug naar dit menu, of nog verder
                if t.niveau < len(kr) - 1:
                    raise

    def blad(self, kr):
        from ..oefenaar import Oefenaar
        Oefenaar(self.app, kr, [self.o], "").spiekbrief(kr, self.o)

    # ---- één soort --------------------------------------------------------------------------------------------

    def toon(self, kr, soort):
        """Kijk en Probeer voor deze soort, tot Esc (False) of Nu oefenen (True)."""
        self.nieuw(soort)
        self.deel = KIJK
        vorige, self.s.melden_extra = self.s.melden_extra, self.melden
        try:
            while True:
                if self.s.te_klein():
                    continue
                self.teken(kr)
                k = self.s.toets()
                letter = (teken_van(k) or "").lower()
                if k == ESC:
                    return False
                if letter == OEFENEN:
                    return True
                if letter == ANDERE:
                    self.nieuw(soort, self.voorbeeld)
                elif letter in DELEN:
                    self.deel = DELEN[letter]
                else:
                    (self.toets_kijk if self.deel == KIJK else self.toets_probeer)(k, soort)
        finally:
            self.s.melden_extra = vorige
            self.s.cursor(False)

    def nieuw(self, soort, vorige=None):
        self.voorbeeld = L.voorbeeld(self.o, soort, self.jaar, vorige)
        self.zichtbaar = 1                            # Kijk: zoveel regels staan er al
        self.invullen = L.Invullen(self.voorbeeld)    # Probeer
        self.nu = self.invullen.plaatsen[0]
        self.melding = "", ""

    def melden(self):
        """F12: wat er bij dit voorbeeld hoort."""
        v = self.voorbeeld.vraag
        return {"onderwerp": self.o.id, "sleutel": v.sleutel, "vraag": v.tekst, "juist": str(v.antwoord), "leerjaar": v.leerjaar,
                "nagekeken": self.deel == KIJK or self.invullen.klaar, "stappen": [r.tekst for r in self.voorbeeld.regels[1:]]}

    # ---- toetsen ----------------------------------------------------------------------------------------------

    def toets_kijk(self, k, _soort):
        if k in ENTER or k in (ord(" "), curses.KEY_DOWN):
            if self.zichtbaar < len(self.voorbeeld.regels):
                self.zichtbaar += 1
            elif k in ENTER:
                self.deel = PROBEER

    def toets_probeer(self, k, soort):
        inv = self.invullen
        if k in ENTER and inv.klaar:
            self.nieuw(soort, self.voorbeeld)
        elif k in ENTER:
            self.melding = inv.kijk_na(self.nu)
            if self.nu in inv.juist:
                self.nu = inv.volgende(self.nu)
        elif k == HULP:
            self.melding = inv.toon(self.nu)
            self.nu = inv.volgende(self.nu)
        elif isinstance(k, tuple) and k[0] == "gat":
            self.nu = k[1]
        elif k in (TAB, curses.KEY_DOWN, curses.KEY_UP):
            p = inv.plaatsen
            self.nu = p[(p.index(self.nu) + (-1 if k == curses.KEY_UP else 1)) % len(p)]
        elif self.nu not in inv.juist:
            ch = teken_van(k)
            if k in BACKSPACE:
                inv.wis(self.nu)
            elif ch and ch in L.TEKENS:
                inv.typ(self.nu, ch)
                self.melding = "", ""

    # ---- tekenen ----------------------------------------------------------------------------------------------

    def knoppen(self):
        kijk = self.deel == KIJK
        if kijk:
            enter = "volgende regel" if self.zichtbaar < len(self.voorbeeld.regels) else "zelf proberen"
        else:
            enter = "andere getallen" if self.invullen.klaar else "nakijken"
        bezig = not kijk and not self.invullen.klaar
        return [("Enter", enter, ENTER_TOETS),
                *([("Tab", "volgend vakje", TAB), ("F1", "toon het getal", HULP)] if bezig else []),
                ("P", "probeer", ord("p")) if kijk else ("K", "kijk", ord("k")),
                *([("N", "andere getallen", ord(ANDERE))] if kijk or bezig else []),
                ("O", "nu oefenen", ord(OEFENEN)), ("Esc", "terug", ESC)]

    def uitleg_x(self):
        """Voor alle regels van een voorbeeld dezelfde plaats, ook bij Kijk en Probeer."""
        gat = self.invullen.breedte + 2
        return max(UITLEG_X, *(5 + 2 + len(r.tekst) - len(r.getal) + gat + 3 for r in self.voorbeeld.regels if r.gat))

    def teken(self, kr):
        s = self.s
        s.cursor(False)
        s.nieuw(kr + [self.deel], self.knoppen(), kader=False)
        b = blok(*s.maat())
        regels = self.voorbeeld.regels
        vak.teken(s, b.y, b.x, 2 + RIJ_H * len(regels) + 2, b.w, self.deel, focus=True)
        x, y, ux = b.x + 5, b.y + 2, b.x + self.uitleg_x()
        kijk = self.deel == KIJK
        for i, regel in enumerate(regels[:self.zichtbaar] if kijk else regels):
            ry = y + RIJ_H * i
            inspring = 0 if not i or not regel.tekst.startswith("=") else 2
            if not i:   # de vraag: een zin mag over 2 regels
                for j, stuk in enumerate(breek(regel.tekst, b.rechts - 4 - x)[:2]):
                    s.put(ry + j, x, stuk, "accent" if kijk and self.zichtbaar == 1 else "bold")
            elif kijk:
                nieuw = kijk and i == self.zichtbaar - 1
                s.put(ry, x + inspring, regel.tekst, "accent" if nieuw else "bold")
            else:
                self.teken_gat(ry, x + inspring, i, regel)
            if regel.uitleg and (kijk or regel.vooraf or i in self.invullen.juist):
                for j, stuk in enumerate(breek(regel.uitleg, b.rechts - 4 - ux)[:2]):
                    s.put(ry + j, ux, stuk, "dim")
        tekst, rol = self.melding
        if tekst and not kijk:
            symbool = {"goed": "✔ ", "fout": "✘ "}.get(rol, "! ")
            s.put(y + RIJ_H * len(regels), x, symbool + tekst, rol)
        if not kijk and not self.invullen.klaar:
            s.cursor(True, *self.cursor_plek)

    def teken_gat(self, y, x, i, regel):
        s, inv = self.s, self.invullen
        a, e = regel.gat
        s.put(y, x, regel.tekst[:a], "bold")
        gx = x + a
        tekst = inv.getypt.get(i, "")
        juist = i in inv.juist
        rol = "goedvak" if juist else "cursor" if i == self.nu else "accent"
        breed = inv.breedte + 2
        s.put(y, gx, (" " + (tekst or "·" * inv.breedte)).ljust(breed), rol)
        s.zones.voeg(y, gx, 1, breed, ("gat", i))
        s.put(y, gx + breed, regel.tekst[e:] + ("" if not juist else "  !" if i in inv.getoond else "  ✔"),
              "bold" if not juist else "info" if i in inv.getoond else "goed")
        if i == self.nu:
            self.cursor_plek = y, gx + 1 + len(tekst)
