"""Een nagemaakt curses-venster om schermen te testen zonder echte terminal (ook in CI op Windows/macOS).

Toetsen geef je op als tekens ("a", "\\n"), curses-codes (curses.KEY_DOWN) of muisacties:
("klik", y, x), ("klik_op", actie), ("klik_rand", actie) en ("wiel", 1) of ("wiel", -1). ("wacht",) doet alsof er
even niets getypt wordt.
("klik_op", actie) klikt op de zone met die actie (de laatst getekende), zoals het kind erop klikt: zo blijft een
test juist als een vak verschuift. Is er geen zone met die actie, dan faalt de test (GeenZone).
("grootte", h, w) maakt het venster h × w (zoals een gebruiker die het venster versleept).

Schrijft een scherm door de rand van zijn kader (Scherm.nieuw), dan is dat een fout (DoorDeRand).
Een onverwachte fout gaat niet naar het foutenlogboek, maar komt boven (foutlog.streng). Test je het vangnet zelf, zet dat dan uit.
Tekent een scherm heel vaak zonder op een toets te wachten, dan hangt het: dat geeft een fout (HangtFout).
"""

import curses

from ..kern import foutlog
from ..kern.schermmaat import MINIMUM
from .venster import Klokvenster

foutlog.streng = True  # het vangnet mag in een test geen fout verbergen


class ToetsenOp(Exception):
    """Alle opgegeven toetsen zijn gebruikt."""


class GeenZone(AssertionError):
    """("klik_op", actie): er staat geen klikzone met die actie op het scherm."""


class HangtFout(Exception):
    """Het scherm wordt steeds opnieuw getekend zonder dat het op een toets wacht (een eindeloze lus)."""


class DoorDeRand(AssertionError):
    """Een tekst loopt door de rand van het kader, of plakt eraan."""


MAX_ZONDER_TOETS = 200


class NepScherm:
    nep = True
    schermmaat = False  # het scherm Venster bij het opstarten: alleen in de tests die het zelf aanzetten

    def __init__(self, toetsen=(), hoogte=MINIMUM[1], breedte=MINIMUM[0], schermmaat=False):
        self.h, self.w = hoogte, breedte
        self.schermmaat = schermmaat
        self.toetsen = list(toetsen)
        self.raster = [[" "] * breedte for _ in range(hoogte)]
        self.laatste = None  # het beeld toen de toetsen op waren
        self.beelden = []  # tekst van elk getoond scherm (bij elke refresh)
        self._muis = (0, 0, 0, 0, 0)
        self._zonder_toets = 0
        self.kader = None  # de rand rond het werk (dat zet het Scherm zelf)
        self.zones = None  # de klikzones van het Scherm (dat zet het zelf)

    # --- wat curses ook heeft ---
    def getmaxyx(self):
        return self.h, self.w

    def keypad(self, aan):
        pass

    def timeout(self, ms):
        pass

    def erase(self):
        self.raster = [[" "] * self.w for _ in range(self.h)]
        self.kader = None

    def addstr(self, y, x, s, attr=0):
        if not (0 <= y < self.h and 0 <= x < self.w):
            raise curses.error("buiten het scherm")
        for i, ch in enumerate(s):
            if x + i >= self.w:
                raise curses.error("buiten het scherm")
            self.raster[y][x + i] = ch

    def move(self, y, x):
        pass

    def instr(self, y, x, n=None):
        """Wat er op het scherm staat (voor een melding met F12), als bytes zoals curses."""
        rij = "".join(self.raster[y][x:] if n is None else self.raster[y][x:x + n])
        return rij.encode("utf-8")

    def refresh(self):
        self._zonder_toets += 1
        if self._zonder_toets > MAX_ZONDER_TOETS:
            raise HangtFout(f"{MAX_ZONDER_TOETS} keer getekend zonder op een toets te wachten")
        self._kijk_rand_na()
        tekst = self.tekst()
        if not self.beelden or self.beelden[-1] != tekst:
            self.beelden.append(tekst)

    def _kijk_rand_na(self):
        r = self.kader
        for y in range(r.y + 1, r.onder - 1) if r else ():
            links, rechts = self.raster[y][r.x:r.x + 2], self.raster[y][r.rechts - 2:r.rechts]
            if links[0] not in "│|" or rechts[1] not in "│|" or (links[1], rechts[0]) != (" ", " "):
                raise DoorDeRand("".join(self.raster[y]))

    def get_wch(self):
        self._zonder_toets = 0
        if not self.toetsen:
            self.laatste = self.laatste or (self.beelden[-1] if self.beelden else "")
            raise ToetsenOp()
        k = self.toetsen.pop(0)
        if isinstance(k, tuple):
            if k[0] == "wacht":
                raise curses.error("geen toets")
            if k[0] == "grootte":
                self.h, self.w = k[1], k[2]
                self.erase()
                return curses.KEY_RESIZE
            if k[0] == "klik_op":
                k = ("klik", *self.plek_van(k[1]))
            elif k[0] == "klik_rand":
                k = ("klik", *self.plek_van(k[1], rand=True))
                self.laatste_klik = k[1:]
            if k[0] == "klik":
                self._muis = (0, k[2], k[1], 0, curses.BUTTON1_PRESSED)
            elif k[0] == "wiel":
                knop = getattr(curses, "BUTTON5_PRESSED", 0x200000) if k[1] > 0 \
                    else getattr(curses, "BUTTON4_PRESSED", 0x10000)
                self._muis = (0, 0, 0, 0, knop)
            return curses.KEY_MOUSE
        return k

    def getmouse(self):
        return self._muis

    # --- hulp voor tests ---
    def plek_van(self, actie, rand=False):
        """(y, x) van de laatst getekende zone met deze actie; met rand: het meest rechtse vakje van de zones met deze
        actie (("klik_rand", actie): naast de tekst klikken)."""
        zones = [z for z in (self.zones.zones if self.zones else []) if z[4] == actie]
        if zones and rand:
            zy, zx, _, zw, _ = max(zones, key=lambda z: z[1] + z[3])
            return zy, zx + zw - 1
        if zones:
            return zones[-1][0], zones[-1][1]
        raise GeenZone(f"geen klikzone met de actie {actie!r} op het scherm")

    def tekst(self):
        return "\n".join("".join(r).rstrip() for r in self.raster)

    def zoek(self, woord):
        """(y, x) van de eerste plek waar dit woord op het scherm staat, of None."""
        for y, r in enumerate(self.raster):
            x = "".join(r).find(woord)
            if x >= 0:
                return y, x
        return None


class NepKlokvenster(Klokvenster):
    """Een klokvenster zonder proces, voor schermtests: bewaart wat het venster kreeg, en geeft `berichten`
    (bv. {"klik": [0, -50]} of {"toets": "Enter"}) door zodra het venster te zien is, zoals een echt kind."""

    def __init__(self, berichten=()):
        super().__init__()
        self.wacht = list(berichten)
        self.gekregen = []

    def _start(self):
        self.proc = True
        return True

    def _stuur(self, **bericht):
        self.gekregen.append(bericht)
        return True

    def stop(self):
        self.proc = None

    def volgende(self):
        if self.zichtbaar and self.wacht and self.uit.empty():
            self.uit.put(self.wacht.pop(0))
        return super().volgende()
