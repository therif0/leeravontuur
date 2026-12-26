"""Kijk, Probeer en Speel (werk/leerstof.md): een voorbeeld komt regel per regel, dan vult het kind zelf de gaten in, en dan
verandert het zelf de getallen.

Wat er staat en wat juist is, komt uit de kern (kern/les.py). Het is geen oefening: geen punten, geen fouten, niets bewaard."""

import curses

from ...kern import les as L
from .. import tekening, vak
from ..indeling import blok
from ..modellen import teken_model
from ..scherm import BACKSPACE, ENTER, ENTER_TOETS, ESC, HULP, NIETS, TAB, TerugNaar, teken_van
from ..tekst import regels as breek

UITLEG_X = 46      # hier begint de uitleg naast een regel, of verder als een regel met haar gat zo lang is
RIJ_H = 3          # een regel van het voorbeeld met zijn uitleg (hoogstens 2 regels) en een lege rij
TEKENING_X, TEKENING_Y = 51, 5   # een les met een tekening: de tekening rechts, met de uitleg eronder
BEELD_MS, LICHT_MS = 900, 650    # zo lang blijft een beeld staan voor het volgende komt, en zo lang licht een getal op
KIJK, PROBEER, SPEEL = "Kijk", "Probeer", "Speel"
ANDERE, OEFENEN = "n", "o"
LETTERS = "abcdefghi"            # de regels waaruit het kind kiest; hoogstens 9, en geen letter van een knop
DOOR_ELKAAR = "Regels door elkaar"
DELEN = {"k": KIJK, "p": PROBEER, "s": SPEEL}
DRAAI = {curses.KEY_UP: 1, curses.KEY_DOWN: -1, ("scroll", -1): 1, ("scroll", 1): -1, curses.KEY_PPAGE: 10, curses.KEY_NPAGE: -10}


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
        """Kijk, Probeer en Speel voor deze soort, tot Esc (False) of Nu oefenen (True)."""
        self.nieuw(soort)
        self.deel, plaats = KIJK, None
        vorige, self.s.melden_extra = self.s.melden_extra, self.melden
        try:
            while True:
                if self.s.te_klein():
                    continue
                nu = self.plaats()
                if nu != plaats:
                    plaats = nu
                    self.film = self.maak_film()
                self.teken(kr)
                k = self.s.toets(self.film[0][2] if self.film else None)
                if k == NIETS:
                    self.film = self.film[1:]
                    continue
                self.film = []                        # een toets wacht nooit op de tekening
                letter = "" if self.typt_woord() else (teken_van(k) or "").lower()
                if k == ESC:
                    return False
                if letter == OEFENEN:
                    return True
                if letter == ANDERE:
                    self.ander(soort)
                elif letter in DELEN and (letter != "s" or self.spelen):
                    self.deel, self.net = DELEN[letter], None
                else:
                    {KIJK: self.toets_kijk, PROBEER: self.toets_probeer, SPEEL: self.toets_speel}[self.deel](k, soort)
        finally:
            self.s.melden_extra = vorige
            self.s.cursor(False)

    def typt_woord(self):
        """Is het kind een woord aan het typen? Dan zijn k, n, o en p gewone letters."""
        return self.deel == PROBEER and self.nu not in self.invullen.juist and self.voorbeeld.regels[self.nu].is_woord

    def ander(self, soort):
        """Een ander voorbeeld. Bij regels komen ze bij Probeer door elkaar: anders weet het kind al welke regel past."""
        self.nieuw(soort, self.voorbeeld, door_elkaar=self.o.les_met_regels and self.o.les_door_elkaar and self.deel == PROBEER)

    def nieuw(self, soort, vorige=None, door_elkaar=False):
        self.door_elkaar = door_elkaar
        self.voorbeeld = L.voorbeeld(self.o, soort, self.jaar, vorige, door_elkaar=door_elkaar)
        self.zichtbaar = 1                            # Kijk: zoveel regels staan er al
        self.invullen = L.Invullen(self.voorbeeld)    # Probeer
        self.spelen = L.Spelen(self.o, self.voorbeeld, self.jaar) if L.speelt(self.o, self.voorbeeld, self.jaar) else None
        self.nu = self.invullen.plaatsen[0]
        self.melding = "", ""
        self.net = None                               # Probeer, met een tekening: het getal dat net juist was
        self.film = []                                # wat de tekening nog moet tonen voor ze stilstaat: [(beeld, Licht of None, ms)]

    def stap(self):
        """De regel waar de tekening en de uitleg eronder over gaan. Bij Probeer wacht de tekening bij het eerste open gat:
        de tekening van een latere regel toont wat het kind daar nog zoekt."""
        if self.deel == KIJK:
            return self.zichtbaar - 1
        return min(self.invullen.open, default=self.nu) if self.net is None else self.net

    def gevonden(self):
        """Mag de tekening het getal van deze regel tonen?"""
        return self.deel == KIJK or self.stap() in self.invullen.juist

    def plaats(self):
        """Verandert dit, dan begint de tekening opnieuw: een ander voorbeeld, een andere regel, of het getal is gevonden."""
        return self.voorbeeld.vraag.sleutel, self.deel, self.stap(), self.gevonden()

    def maak_film(self):
        """Eerst de beelden van deze regel, dan licht elk getal samen op met zijn deel van de tekening. Bij Probeer lichten de
        gegevens op terwijl het kind zoekt, en het getal zelf als het juist is."""
        t, i = self.voorbeeld.tekening, self.stap()
        if not t or not self.app.inst.animaties or self.deel == SPEEL:     # Speel: alles verandert meteen
            return []
        klaar, n = self.gevonden(), t.beelden(i)
        beelden = [(b, None, BEELD_MS) for b in range(n)] if klaar and n > 1 else []
        lichten = [z for z in self.voorbeeld.lichten(i, not klaar) if self.deel == KIJK or not klaar or z.gat]
        return beelden + [(n - 1, z, LICHT_MS) for z in lichten]

    def melden(self):
        """F12: wat er bij dit voorbeeld hoort."""
        vb = self.spelen.voorbeeld if self.deel == SPEEL else self.voorbeeld
        v = vb.vraag
        return {"onderwerp": self.o.id, "sleutel": v.sleutel, "vraag": v.tekst, "juist": str(v.antwoord), "leerjaar": v.leerjaar,
                "nagekeken": self.deel != PROBEER or self.invullen.klaar, "stappen": [r.tekst for r in vb.regels[1:]]}

    # ---- toetsen ----------------------------------------------------------------------------------------------

    def toets_kijk(self, k, _soort):
        if k in ENTER or k in (ord(" "), curses.KEY_DOWN):
            if self.zichtbaar < len(self.voorbeeld.regels):
                self.zichtbaar += 1
            elif k in ENTER:
                self.deel = PROBEER

    def toets_probeer(self, k, soort):
        inv, net, self.net = self.invullen, self.net, None
        keuzes = self.voorbeeld.regels[self.nu].keuzes if self.nu not in inv.juist else ()
        if k in ENTER and inv.klaar:
            self.ander(soort)
        elif k in ENTER and net is not None:
            pass                                      # de tekening is bekeken: verder met het volgende gat
        elif k in ENTER or k == HULP:
            self.melding = inv.toon(self.nu) if k == HULP else inv.kijk_na(self.nu)
            if self.nu in inv.juist:
                self.net = self.nu if self.voorbeeld.rechts else None
                self.nu = inv.volgende(self.nu)
        elif isinstance(k, tuple) and k[0] == "gat":
            self.nu = k[1]
        elif isinstance(k, tuple) and k[0] == "keuze":
            self.kies_regel(k[1])
        elif keuzes and k in (curses.KEY_DOWN, curses.KEY_UP):
            inv.schuif(self.nu, 1 if k == curses.KEY_DOWN else -1)
            self.melding = "", ""
        elif keuzes and (letter := (teken_van(k) or "").lower()) and letter in (*LETTERS[:len(keuzes)], *keuzes):
            self.kies_regel((keuzes if letter in keuzes else LETTERS).index(letter))    # een < mag het kind ook gewoon typen
        elif k in (TAB, curses.KEY_DOWN, curses.KEY_UP):
            p = inv.plaatsen
            self.nu = p[(p.index(self.nu) + (-1 if k == curses.KEY_UP else 1)) % len(p)]
        elif self.nu not in inv.juist:
            ch = teken_van(k)
            if k in BACKSPACE:
                inv.wis(self.nu)
            elif ch and self.voorbeeld.regels[self.nu].past(ch):
                inv.typ(self.nu, ch)
                self.melding = "", ""

    def keuzeplek(self):
        """De regel waar de lijst onderaan bij hoort: die van nu, anders de eerste waar het kind nog moet kiezen, of None."""
        plekken = [i for i, r in enumerate(self.voorbeeld.regels) if r.keuzes]
        open_ = [i for i in plekken if i not in self.invullen.juist]
        return self.nu if self.nu in plekken else (open_ or plekken[-1:] or [None])[0]

    def kies_regel(self, n):
        """Een letter en een klik op een regel uit de lijst kiezen ze."""
        self.nu = self.keuzeplek()
        self.invullen.kies(self.nu, n)
        self.melding = "", ""

    def toets_speel(self, k, _soort):
        """←→ kiest een getal, ↑↓ verandert het; een klik op het getal of op een pijltje doet hetzelfde."""
        sp = self.spelen
        if k in (curses.KEY_RIGHT, TAB):
            sp.kies(sp.nu + 1)
        elif k == curses.KEY_LEFT:
            sp.kies(sp.nu - 1)
        elif isinstance(k, tuple) and k[0] == "getal":
            sp.kies(k[1])
        elif isinstance(k, tuple) and k[0] == "draai":
            sp.kies(k[1])
            sp.draai(k[2])
        elif k in DRAAI:
            sp.draai(DRAAI[k])

    # ---- tekenen ----------------------------------------------------------------------------------------------

    def knoppen(self):
        if self.deel == SPEEL:
            return [("↑", "groter", curses.KEY_UP), ("↓", "kleiner", curses.KEY_DOWN),
                    *([("→", "volgend getal", curses.KEY_RIGHT)] if len(self.spelen.draaien) > 1 else []), ("K", "kijk", ord("k")), ("P", "probeer", ord("p")), ("N", "andere getallen", ord(ANDERE)),
                    ("O", "nu oefenen", ord(OEFENEN)), ("Esc", "terug", ESC)]
        kijk = self.deel == KIJK
        if kijk:
            enter = "volgende regel" if self.zichtbaar < len(self.voorbeeld.regels) else "zelf proberen"
        else:
            enter = f"andere {self.o.les_wat}" if self.invullen.klaar else "nakijken" if self.net is None else "verder"
        bezig = not kijk and not self.invullen.klaar
        toon = "toon het" if self.o.les_met_regels else "toon het getal"
        begin = [("Enter", enter, ENTER_TOETS), *([("Tab", "volgend", TAB), ("F1", toon, HULP)] if bezig else [])]
        if self.typt_woord():        # K, N en O zijn nu letters
            return begin + [("Esc", "terug", ESC)]
        if bezig and self.voorbeeld.regels[self.nu].keuzes:
            begin.insert(0, ("↑↓", "kiezen", None))
        return [*begin,
                ("P", "probeer", ord("p")) if kijk else ("K", "kijk", ord("k")),
                *([("S", "speel", ord("s"))] if self.spelen else []),
                *([("N", f"andere {self.o.les_wat}" if kijk else "andere", ord(ANDERE))] if kijk or bezig else []),
                ("O", "nu oefenen", ord(OEFENEN)), ("Esc", "terug", ESC)]

    def uitleg_x(self):
        """Voor alle regels van een voorbeeld dezelfde plaats, ook bij Kijk en Probeer."""
        return max(UITLEG_X, *(5 + 2 + len(r.tekst) - len(r.getal) + (self.invullen.breedte(i) + 2 if r.gat else 0) + 3
                               for i, r in enumerate(self.voorbeeld.regels) if i))

    def teken(self, kr):
        s = self.s
        s.cursor(False)
        s.nieuw(kr[:-1] + [DOOR_ELKAAR if self.door_elkaar else kr[-1], self.deel], self.knoppen(), kader=False)
        b = blok(*s.maat())
        if self.deel == SPEEL:
            self.teken_speel(b)
            return
        regels = self.voorbeeld.regels
        lijst = 0 if self.deel == KIJK else max(len(r.keuzes) for r in regels)
        hoog = 2 + RIJ_H * len(regels) + 2 + (lijst + 1 if lijst else 0)
        vak.teken(s, b.y, b.x, b.h if self.voorbeeld.rechts else hoog, b.w, self.deel, focus=True)
        x, y, ux = b.x + 5, b.y + 2, b.x + self.uitleg_x()
        kijk = self.deel == KIJK
        for i, regel in enumerate(regels[:self.zichtbaar] if kijk else regels):
            ry = y + RIJ_H * i
            inspring = 0 if not i or not regel.tekst.startswith("=") else 2
            if not i:   # de vraag: een zin mag over 2 regels
                vanaf = 0
                for j, stuk in enumerate(breek(regel.tekst, b.rechts - 4 - x)[:2]):
                    vanaf = regel.tekst.index(stuk, vanaf)
                    self.teken_regel(ry + j, x, i, vanaf, vanaf + len(stuk), "accent" if kijk and self.zichtbaar == 1 else "bold")
            elif kijk or not regel.gat:
                nieuw = kijk and i == self.zichtbaar - 1
                self.teken_regel(ry, x + inspring, i, 0, len(regel.tekst), "accent" if nieuw else "bold")
            else:
                self.teken_gat(ry, x + inspring, i)
            if not self.voorbeeld.rechts:
                self.teken_uitleg(ry, ux, b.rechts - 4, regel.uitleg if kijk or not regel.gat or i in self.invullen.juist else regel.hint)
        if self.voorbeeld.tekening:
            self.teken_tekening(b)
        elif self.voorbeeld.beeld:
            self.teken_beeld(b)
        tekst, rol = self.melding
        if tekst and not kijk:
            symbool = {"goed": "✔ ", "fout": "✘ "}.get(rol, "! ")
            s.put(y + RIJ_H * len(regels), x, symbool + tekst, rol)
        if lijst:
            self.teken_keuzes(y + RIJ_H * len(regels) + 2, x)
        if not kijk and not self.invullen.klaar and not regels[self.nu].keuzes:
            s.cursor(True, *self.cursor_plek)

    def teken_keuzes(self, y, x):
        """De regels waaruit het kind kiest: een letter, ↑↓ of een klik."""
        i = self.keuzeplek()
        keuzes = self.voorbeeld.regels[i].keuzes
        gekozen, open_ = self.invullen.getypt.get(i), i not in self.invullen.juist
        for n, keuze in enumerate(keuzes):
            rol = "dim" if not open_ else "accent" if keuze == gekozen else ""
            self.s.put(y + n, x, f"{'▸' if keuze == gekozen else ' '} {LETTERS[n]}) {keuze}", rol)
            if open_:
                self.s.zones.voeg(y + n, x, 1, len(keuze) + 5, ("keuze", n))

    def teken_speel(self, b):
        """Het voorbeeld met de getallen van het kind. Wat net veranderde, heeft een andere kleur."""
        s, sp = self.s, self.spelen
        regels, t = sp.voorbeeld.regels, sp.voorbeeld.tekening
        vak.teken(s, b.y, b.x, b.h if t else 2 + RIJ_H * len(regels) + 3, b.w, SPEEL, focus=True)
        x, y, ux = b.x + 5, b.y + 3, b.x + max(UITLEG_X, *(5 + 2 + len(r.tekst) + 3 for r in regels[1:]))
        s.put(y - 2, x, sp.zoek, "info")
        for i, regel in enumerate(regels):
            ry, rx = y + RIJ_H * i + (1 if i else 0), x + (2 if i and regel.tekst.startswith("=") else 0)
            if not i:
                self.teken_draaien(ry + 1, rx, regel.tekst)
                continue
            s.put(ry, rx, regel.tekst, "bold")
            for van, tot in sp.veranderd(i):
                s.put(ry, rx + van, regel.tekst[van:tot], "accent")
            if not t:
                self.teken_uitleg(ry, ux, b.rechts - 4, regel.uitleg)
        if t:
            stap = t.speel % len(regels)
            raster = t.raster(stap)
            ty = b.y + TEKENING_Y + 1       # onder de pijltjes van een lange vraag
            tekening.teken(s, ty, b.x + TEKENING_X, raster)
            self.teken_uitleg(ty + len(raster.vakjes) + 1, b.x + TEKENING_X, b.x + TEKENING_X + 66,
                              tekening.tekst(s, regels[stap].uitleg), "")

    def teken_draaien(self, y, x, tekst):
        """De vraag, met een pijltje boven en onder elk getal dat het kind kan veranderen."""
        s, sp = self.s, self.spelen
        s.put(y, x, tekst, "bold")
        for i, (van, tot) in enumerate(sp.plaatsen):
            nu, midden = i == sp.nu, x + van + (tot - van - 1) // 2
            s.put(y, x + van, tekst[van:tot], "cursor" if nu else "accent")
            s.zones.voeg(y, x + van, 1, tot - van, ("getal", i))
            for dy, pijl, stap in ((-1, "▲", 1), (1, "▼", -1)):
                s.put(y + dy, midden, pijl, "accent" if nu else "dim")
                s.zones.voeg(y + dy, x + van, 1, tot - van, ("draai", i, stap))

    def licht(self, i):
        """Het stuk van regel i dat nu oplicht, of None."""
        return self.film[0][1] if self.film and i == self.stap() else None

    def teken_regel(self, y, x, i, van, tot, rol, tekst=None):
        """Dit stuk van regel i. tekst = wat er in de plaats staat (met een ? voor wat het kind nog zoekt)."""
        self.s.put(y, x, tekst or self.voorbeeld.regels[i].tekst[van:tot], rol)
        z = self.licht(i)
        if z and van <= z.van and z.tot <= tot:
            self.s.put(y, x + z.van - van, self.voorbeeld.regels[i].tekst[z.van:z.tot], "cursor")

    def teken_uitleg(self, y, x, rechts, uitleg, rol="dim"):
        for j, stuk in enumerate(breek(uitleg, rechts - x)[:2] if uitleg else ()):
            self.s.put(y + j, x, stuk, rol)

    def teken_tekening(self, b):
        """De tekening bij de regel van nu, met haar uitleg eronder. Tikte het kind de bekende denkfout, dan toont ze die."""
        t, i, inv = self.voorbeeld.tekening, self.stap(), self.invullen
        klaar, licht = self.gevonden(), ()
        if inv.denkfout is not None and not klaar:
            raster, uitleg = t.fout_raster(inv.denkfout), t.fout_uitleg(inv.denkfout)
        else:
            beeld, z, _ = self.film[0] if self.film else (None, None, 0)
            raster = t.raster(i, beeld, zoek=not klaar)
            licht = raster.cellen(z.deel) if z else ()
            uitleg = self.voorbeeld.regels[i].uitleg if klaar else self.voorbeeld.regels[i].hint
        tekening.teken(self.s, b.y + TEKENING_Y, b.x + TEKENING_X, raster, licht)
        self.teken_uitleg(b.y + TEKENING_Y + len(raster.vakjes) + 1, b.x + TEKENING_X, b.x + TEKENING_X + 66, tekening.tekst(self.s, uitleg), "")

    def teken_beeld(self, b):
        """Het beeld van de vraag zelf, zoals bij het oefenen, met de uitleg van de regel van nu eronder."""
        i, klaar = self.stap(), self.gevonden()
        einde = klaar and i == len(self.voorbeeld.regels) - 1
        hoog, _ = teken_model(self.s, b.y + TEKENING_Y, self.voorbeeld.beeld[einde], b.x + TEKENING_X, eigen_venster=False)
        regel = self.voorbeeld.regels[i]
        self.teken_uitleg(b.y + TEKENING_Y + hoog + 1, b.x + TEKENING_X, b.x + TEKENING_X + 66, regel.uitleg if klaar or not regel.gat else regel.hint)

    def teken_gat(self, y, x, i):
        s, inv = self.s, self.invullen
        ervoor, erna = inv.rond_gat(i)
        r = self.voorbeeld.regels[i]
        self.teken_regel(y, x, i, 0, r.gat[0], "bold", ervoor)
        gx = x + len(ervoor)
        tekst = inv.getypt.get(i, "")
        juist = i in inv.juist
        z = self.licht(i)
        rol = ("cursor" if z and z.gat else "goedvak") if juist else "cursor" if i == self.nu else "accent"
        breed = inv.breedte(i) + 2
        s.put(y, gx, (" " + (tekst or "·" * inv.breedte(i))).ljust(breed), rol)
        s.zones.voeg(y, gx, 1, breed, ("gat", i))
        self.teken_regel(y, gx + breed, i, r.gat[1], len(r.tekst), "bold", erna)
        if juist:
            s.put(y, gx + breed + len(erna) + 2, *(("!", "info") if i in inv.getoond else ("✔", "goed")))
        if i == self.nu:
            self.cursor_plek = y, gx + 1 + len(tekst)
