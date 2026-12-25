"""Het dagboek (kern/dagboek.py, het ontwerp in werk/dagboek/dagboek-schermen.md): de kaart, een bladzijde, en waar je naartoe gaat.

Met 256 kleuren zie je beelden; anders (ASCII, hoog contrast, weinig kleuren) een kaart in tekens, met dezelfde tekst ernaast.
Alles staat in een blok van 118 x 28, in het midden van een groter venster.
"""

import curses
import textwrap

from ... import NAAM as HOOFD
from ...kern import avatar as A
from ...kern import dagboek as DB
from .. import avatar as AV
from .. import eilandkaart as EK
from .. import thema, vak
from ..scherm import ENTER, ENTER_TOETS, ESC, NIETS

BLOK_B, BLOK_H = 118, 28
TEKST_X, TEKST_B = 62, 53          # de tekst op het rechterblad
STAP_MS = 700                      # elk beeld van de wandeling
NAAM_OP_KAART, ONBEKEND = (255, 233), (187, 237)
KAART, ZEE, SLUIT = ("K", "kaart", ord("k")), ("Z", "de grote kaart", ord("z")), ("Esc", "sluiten", ESC)
RICHTING = {curses.KEY_LEFT: (-1, 0), curses.KEY_RIGHT: (1, 0), curses.KEY_UP: (0, -1), curses.KEY_DOWN: (0, 1)}


def buur(van, plaatsen, richting):
    """De dichtste plaats in deze richting (opzij telt dubbel), of dezelfde als er geen is."""
    def afstand(p):
        dx, dy = p.x - van.x, p.y - van.y
        vooruit, opzij = (dx * richting[0], abs(dy)) if richting[0] else (dy * richting[1], abs(dx))
        return vooruit + 2 * opzij if vooruit > 0 else None
    ver = [(afstand(p), i) for i, p in enumerate(plaatsen) if afstand(p) is not None]
    return plaatsen[min(ver)[1]] if ver else van


class DagboekSchermen:
    def __init__(self, app, kr=(HOOFD,)):
        self.app, self.s = app, app.s
        self.d = DB.Dagboek(app.opslag, app.kind.id)
        self.kr = [*kr, "Dagboek"]

    # ---- tekenen ------------------------------------------------------------------------------

    @property
    def beelden(self):
        return AV.kan_pixels(self.s) and thema.landschap_mogelijk()

    def begin(self, naam, knoppen):
        """Een leeg scherm. False: het venster is te klein (begin opnieuw)."""
        if self.s.te_klein():
            return False
        self.s.cursor(False)
        self.s.nieuw([*self.kr, *([naam] if naam else [])], knoppen, kader=False)
        h, w = self.s.maat()
        self.y, self.x = 1 + (h - 2 - BLOK_H) // 2, (w - BLOK_B) // 2
        return True

    def put(self, y, x, tekst, rol=""):
        self.s.put(self.y + y, self.x + x, tekst, rol)

    def beeld(self, y, x, p):
        """Zet pixels op het scherm: eerst de vakjes met 2 kleuren, dan de effen (thema.halfblok)."""
        rijen = [list(zip(p[r], p[r + 1])) for r in range(0, len(p), 2)]
        soorten = sorted({v for rij in rijen for v in rij}, key=lambda v: v[0] == v[1])
        hoe = {v: thema.halfblok(*v) for v in soorten}
        for r, rij in enumerate(rijen):
            begin = 0
            for i in range(1, len(rij) + 1):
                if i == len(rij) or hoe[rij[i]] != hoe[rij[begin]]:
                    teken, attr = hoe[rij[begin]]
                    self.put(y + r, x + begin, teken * (i - begin), attr)
                    begin = i

    def alinea(self, y, x, tekst, rol=""):
        regels = [r for stuk in tekst.split("\n") for r in textwrap.wrap(stuk, TEKST_B)]
        for i, r in enumerate(regels):
            self.put(y + i, x, r, rol)
        return y + len(regels)

    def figuur(self):
        return [[k and thema.nummer(k) for k in rij] for rij in A.teken_klein(self.app.avatar_config())]

    def linkerblad(self, g, plaats, bezocht):
        vak.teken(self.s, self.y, self.x, BLOK_H, 58)
        if self.beelden:
            self.beeld(1, 1, plaats.beeld)
            return
        for i, rij in enumerate(EK.in_tekens(g, 54, 20, bezocht, plaats)):
            self.put(2 + i, 2, rij, "bold")
        self.put(23, 3, "@ = deze plaats      * = hier was je al")
        self.put(24, 3, "? = nog niet gevonden")

    # ---- een bladzijde ------------------------------------------------------------------------

    def bladzijde(self, plaats, nieuw=False):
        """Een bladzijde lezen. Geeft "kaart" als het kind naar de kaart wil. Na een nieuwe bladzijde kiest het waar het naartoe gaat."""
        while True:
            kiezen = nieuw and bool(self.d.keuze())
            knoppen = [("Enter", "waar ga je naartoe?" if kiezen else "sluiten", ENTER_TOETS), KAART, SLUIT]
            if not self.begin(plaats.naam, knoppen):
                continue
            g = next(g for g in DB.gebieden() if plaats in g.plaatsen)
            hier = self.d.bezocht(g)
            self.linkerblad(g, plaats, hier[:hier.index(plaats) + 1])
            vak.teken(self.s, self.y, self.x + 58, BLOK_H, 60)
            dag = f"dag {self.d.dag(plaats)}"
            self.put(2, TEKST_X, plaats.naam, "bold")
            self.put(2, TEKST_X + TEKST_B - len(dag), dag, "rand")
            self.put(3, TEKST_X, "─" * TEKST_B, "rand")
            y = self.alinea(5, TEKST_X, plaats.verhaal)
            if plaats.vraag:
                y = self.alinea(y + 1, TEKST_X, plaats.vraag, "vraagzin")
            y = max(19, y + 1)
            self.put(y, TEKST_X, ("· " * TEKST_B)[:TEKST_B], "rand")
            self.put(y + 2, TEKST_X, "Echt waar:", "accent")
            self.alinea(y + 3, TEKST_X, plaats.echt_waar)
            k = self.s.toets()
            if k in ENTER and kiezen:
                return self.kiezen()
            if k in (*ENTER, ESC):
                return None
            if k in (ord("k"), ord("K")):
                return "kaart"

    # ---- waar ga je naartoe? ------------------------------------------------------------------

    def kiezen(self):
        """Kiezen uit 2 plaatsen. Geeft "kaart" na de keuze (daar staat waar het naartoe gaat), of None bij later kiezen."""
        s = self.s
        while True:
            twee = self.d.keuze()
            knoppen = [(str(i), p.naam.lower(), ("ga", i)) for i, p in enumerate(twee, 1)] + [("Esc", "later kiezen", ESC)]
            if not self.begin("Waar ga je naartoe?", knoppen):
                continue
            self.put(2, 3, "Waar ga je nu naartoe?" if self.d.wacht else "Waar wil je de volgende keer naartoe?", "vraagzin")
            hoog = 20 if self.beelden else 5
            for i, (p, x) in enumerate(zip(twee, (7, 61)), 1):
                vak.teken(s, self.y + 4, self.x + x, hoog, 50, p.naam)
                if self.beelden:
                    kx, ky = p.uitsnede
                    self.beeld(5, x + 1, [[p.nog_uit.get(k, k) for k in rij[kx:kx + 48]] for rij in p.beeld[ky:ky + 30]])
                self.put(2 + hoog, x + 3, f"[{i}]", "knop")
                self.put(2 + hoog, x + 8, p.naam, "bold")
                s.zones.voeg(self.y + 4, self.x + x, hoog, 50, ("ga", i))
            self.put(5 + hoog, 3, "De andere plaats blijft op de kaart staan voor later.")
            k = s.toets()
            if k == ESC:
                return None
            i = k[1] if isinstance(k, tuple) and k[0] == "ga" else {ord("1"): 1, ord("2"): 2}.get(k)
            if i:
                self.d.kies(twee[i - 1])
                return "kaart"

    # ---- de kaart -----------------------------------------------------------------------------

    def teken_kaart(self, g, bezocht, hier, gekozen=None, dag=True, weg=None, waar=None):
        """Het vak met de kaart. hier = waar het figuurtje staat, gekozen = de plaats met ▸ ◂."""
        s = self.s
        vak.teken(s, self.y, self.x, BLOK_H, BLOK_B, g.naam)
        if self.beelden:
            self.beeld(1, 1, EK.pixels(g, bezocht, dag, weg, self.figuur(), waar or EK.staat(hier)))
        else:
            for i, rij in enumerate(EK.in_tekens(g, EK.BREED, EK.HOOG // 2, bezocht, hier)):
                self.put(1 + i, 1, rij)
        for p in g.plaatsen:
            if p not in bezocht:
                if self.beelden:
                    self.put(1 + p.y // 2, p.x, " ? ", thema.vakje(*ONBEKEND))
                continue
            extra = "" if self.beelden or p is not hier else " (jij bent hier)"
            self.naam(p, p is gekozen, ("lees", p.id), extra)

    def naam(self, p, gekozen, actie, extra=""):
        """De naam van een plaats of een gebied op de kaart. Een klik op de naam of op de tekening doet hetzelfde."""
        y, x = EK.naam_plek(p, extra)
        tekst = p.naam + extra
        if gekozen:
            self.put(1 + y, x, f"▸{tekst}◂", "cursor")
        else:
            self.put(1 + y, x, f" {tekst} ", thema.vakje(*NAAM_OP_KAART) if self.beelden else "bold")
        self.s.zones.voeg(self.y + p.y // 2, self.x + p.x - 3, 3, 8, actie)
        self.s.zones.voeg(self.y + 1 + y, self.x + x, 1, len(tekst) + 2, actie)

    def kaart(self):
        """Rondkijken, te beginnen bij het gebied van de laatste bladzijde. De grote kaart geeft telkens het gebied om daarna te bekijken."""
        g = self.d.bekend[-1]
        while g and self.kaart_van(g) == "zee":
            g = self.zee(g)

    def kaart_van(self, g):
        """De kaart met de plaatsen waar het kind al was: kies er een om ze opnieuw te lezen. Geeft "zee" als het de grote kaart wil."""
        s = self.s
        gekozen, dag, uit = self.d.bezocht(g)[-1], True, self.d.klaar(g)
        while True:
            hier = self.d.bezocht(g)
            knoppen = [("← ↑ ↓ →", "andere plaats", None), ("Enter", "lees opnieuw", ENTER_TOETS), *([ZEE] if self.d.klaar(DB.gebieden()[0]) else []), SLUIT]
            if not self.begin("Kaart", knoppen):
                continue
            self.teken_kaart(g, hier, hier[-1], gekozen, dag, (hier[-2], hier[-1]) if len(hier) > 1 else None)
            if not uit:
                self.put(26, 3, g.vraag, "vraagzin")
                if straks := self.d.gekozen:
                    tekst = f"Volgende keer: {straks.naam}"
                    self.put(26, BLOK_B - 3 - len(tekst), tekst, "bold")
            elif self.beelden and g.lamp:                 # een grapje om zelf te vinden: het staat nergens op het scherm
                y, x, h, b = EK.lamp(g)
                s.zones.voeg(self.y + 1 + y, self.x + 1 + x, h, b, ord("l"))
            k = s.toets()
            if k == ESC:
                return
            if k in RICHTING:
                gekozen = buur(gekozen, hier, RICHTING[k])
            elif k in ENTER or isinstance(k, tuple) and k[0] == "lees":
                if isinstance(k, tuple):
                    gekozen = next(p for p in hier if p.id == k[1])
                self.bladzijde(gekozen)
            elif k in (ord("z"), ord("Z")) and ZEE in knoppen:
                return "zee"
            elif k in (ord("l"), ord("L")) and uit and self.beelden and g.lamp:
                dag = not dag

    # ---- de grote kaart -----------------------------------------------------------------------

    def teken_zee(self, gekozen=None, naar=None, waar=None):
        """Alle gebieden waar het kind al was. naar = het gebied waar het nu naartoe vaart."""
        z, d = DB.zee(), self.d
        bekend = [*d.bekend, *([naar.gebied] if naar else [])]
        plekken = [p for p in z.plekken if p.gebied in bekend]
        van = next(p for p in plekken if p.gebied is d.bekend[-1])
        vak.teken(self.s, self.y, self.x, BLOK_H, BLOK_B, "De zee")
        klaar, weg, waar = [g for g in bekend if d.klaar(g)], (van, naar) if naar else None, waar or EK.naast(naar or van)
        if self.beelden:
            self.beeld(1, 1, EK.zee(z, bekend, klaar, weg, self.figuur(), waar))
        else:
            for i, rij in enumerate(EK.zee_in_tekens(z, bekend, klaar, waar, weg)):
                self.put(1 + i, 1, rij)
        for p in plekken:
            self.naam(p, p is gekozen, ("gebied", p.gebied.id), "" if self.beelden or p is not (naar or van) else " (jij bent hier)")
        for i, g in enumerate(klaar[-2:]):
            self.put(25 + i, 3, g.bewaard)
        return plekken

    def zee(self, g):
        """De grote kaart: kies een gebied om er opnieuw rond te kijken. Geeft het gebied, of None."""
        gekozen = next(p for p in DB.zee().plekken if p.gebied is g)
        knoppen = [("← ↑ ↓ →", "ander gebied", None), ("Enter", "bekijk de kaart", ENTER_TOETS), SLUIT]
        while True:
            if not self.begin("De grote kaart", knoppen):
                continue
            plekken = self.teken_zee(gekozen)
            k = self.s.toets()
            if k == ESC:
                return None
            if k in RICHTING:
                gekozen = buur(gekozen, plekken, RICHTING[k])
            elif k in ENTER or isinstance(k, tuple) and k[0] == "gebied":
                return next(p.gebied for p in plekken if p.gebied.id == k[1]) if isinstance(k, tuple) else gekozen.gebied

    # ---- de nieuwe bladzijde ------------------------------------------------------------------

    def wandeling(self, van, naar):
        """3 stille beelden: hier, halfweg, daar. Elke toets gaat verder. Zonder animaties of beelden: alleen het laatste.
        Naar een nieuw gebied gaat het over de grote kaart."""
        g, bezocht = self.d.gebied, self.d.hier
        if bezocht:
            a, b = EK.staat(van), EK.staat(naar)
        else:
            plek = {p.gebied: p for p in DB.zee().plekken}
            a, b = EK.naast(plek[self.d.bekend[-1]]), EK.naast(plek[g])

        def teken(waar=None):
            if not bezocht:
                self.teken_zee(naar=plek[g], waar=waar)
            elif waar:
                self.teken_kaart(g, bezocht, van, weg=(van, naar), waar=waar)
            else:
                self.teken_kaart(g, [*bezocht, naar], naar, naar, weg=(van, naar))
        beweegt = self.beelden and self.app.inst.animaties
        for waar in (a, ((a[0] + b[0]) // 2, (a[1] + b[1]) // 2)) if beweegt else ():
            if self.begin("Kaart", [("Enter", "verder", ENTER_TOETS)]):
                teken(waar)
                if self.s.toets(STAP_MS) not in (NIETS, curses.KEY_RESIZE):
                    break
        while True:
            if self.begin("Kaart", [("Enter", "lees de nieuwe bladzijde", ENTER_TOETS)]):
                teken()
                k = self.s.toets()
                if k in (*ENTER, ESC) or isinstance(k, tuple) and k[0] in ("lees", "gebied"):
                    return

    def laatste_vraag(self):
        """Vóór de laatste bladzijde eerst zelf nadenken. False = later."""
        g = self.d.gebied
        while True:
            if not self.begin("De laatste bladzijde", [("Enter", "lees de laatste bladzijde", ENTER_TOETS), KAART, ("Esc", "later", ESC)]):
                continue
            self.linkerblad(g, g.eerst, self.d.hier)
            vak.teken(self.s, self.y, self.x + 58, BLOK_H, 60)
            self.put(8, TEKST_X, g.vraag, "vraagzin")
            self.put(11, TEKST_X, "Denk even na. Wat zag je onderweg?")
            self.put(13, TEKST_X, "Je mag je bladzijden eerst nog eens lezen.")
            k = self.s.toets()
            if k in ENTER:
                return True
            if k == ESC:
                return False
            if k in (ord("k"), ord("K")):
                self.kaart()

    def nieuw(self):
        """De wachtende bladzijde: eerst kiezen als dat nog niet gebeurd is, dan de wandeling, dan lezen."""
        d = self.d
        if d.volgende is None and self.kiezen() is None:
            return None
        naar, gelezen = d.volgende, d.bladen
        if naar is d.gebied.laatst and not self.laatste_vraag():
            return None
        if gelezen:
            self.wandeling(gelezen[-1], naar)
        d.lees(naar)
        return self.bladzijde(naar, nieuw=True)

    def open(self):
        """D: de nieuwe bladzijde als er een wacht, anders de kaart."""
        if self.d.wacht:
            if self.nieuw() == "kaart":
                self.kaart()
        elif self.d.bladen:
            self.kaart()
        else:
            self.s.lezer(self.kr, [(r, "") for r in DB.LEEG], [("Enter", "terug", ("ok",))], {k: None for k in (*ENTER, ESC, ("ok",))})
