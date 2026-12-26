"""Een kind opent een toets (werk/toetsen.md, "De toets starten" en "Toezicht"): beginnen, klaarzetten, verdergaan, inleveren."""

from ...kern import punten as P
from ...kern.bewaarvorm import Onleesbaar
from ...kern.getal import met_eenheid
from ...kern.instellingen import WINKEL_DICHT
from ...kern.toetsen import aanpassing as AP
from ...kern.toetsen import afname as AF
from ...kern.toetsen import matrijs as M
from ...kern.toetsen import publicatie as PB
from ...kern.toetsen import resultaat as RS
from ...kern.toetsen import toetsmap as TM
from .. import digitaal, vak
from ..scherm import ENTER, ENTER_TOETS, ESC
from ..toezicht import Toezicht, grote_klok, uur
from ..toetsoefenaar import ToetsOefenaar
from .toetsverslag import voor_het_kind

BREED = 66


class ToetsStart:
    def __init__(self, app, publicatie):
        self.app, self.s, self.p = app, app.s, publicatie
        self.matrijs = publicatie.toets.matrijs
        self.kr = [f"{M.SOORTEN[self.matrijs.soort].naam}: {self.matrijs.titel}"]
        self.toezicht = Toezicht(app, self.kr, publicatie.wachtwoord, van_elders=not publicatie.eigen)

    def open(self):
        """True als de toets nu ingeleverd is."""
        if self.p.klas:
            TM.werk_bij(self.app.opslag, self.app.kind.id)     # gaf de leraar iets vrij, of mag het kind opnieuw?
        try:
            af = AF.Afname.laad(self.app.opslag, self.app.kind.id, self.p.toets,
                                AF.laatste_poging(self.app.opslag, self.app.kind.id, self.p.id))
        except Onleesbaar:   # nooit een crash, en nooit stil opnieuw beginnen
            return self.melding(["! Je toets is niet meer te lezen.", "", "Zeg het aan je ouder of leraar."])
        if af and af.staat == AF.INGELEVERD:
            r = RS.Resultaat(self.app.opslag, af)
            if not r.opnieuw:
                return self.ingeleverd(r)
            af = self.begin(af.poging + 1, r.opnieuw)
        else:
            af = self.verder(af) if af else self.begin()
        if af is None:
            return False
        self.verstuur(af)
        if af.staat == AF.BEZIG and not ToetsOefenaar(self.app, af, self.toezicht).maak():
            self.verstuur(af)
            return False
        return self.klaar(af)

    # ---- de tijd voor dit kind ----

    @property
    def anders(self):
        """Wat dit kind anders krijgt dan de rest (kern/toetsen/aanpassing.py)."""
        return AP.voor(self.p, self.app.kind, self.app.inst)

    @property
    def limiet(self):
        return self.anders.limiet(self.matrijs.limiet)

    def verstuur(self, af):
        """In een klas: het werk naar de toetsmap. False als dat (nog) niet lukt; het programma probeert het later opnieuw."""
        return not self.p.klas or TM.verstuur(self.app.opslag, RS.Resultaat(self.app.opslag, af))

    # ---- beginnen ----

    def begin(self, poging=1, waarom=""):
        """Het startscherm. Geeft de nieuwe Afname, of None bij Esc. waarom = de reden van een nieuwe poging."""
        stand = self.p.start()
        if not self.startscherm(stand):
            return None
        stand, limiet, reden = self.p.start(), self.limiet, ""   # het uur kan intussen gekomen zijn
        if stand == PB.ALTIJD_VRAGEN:
            if not self.toezicht.mag():
                return None
        elif stand != PB.BINNEN:
            keuze = self.vroeg() if stand == PB.VROEG else self.laat()
            if keuze is None:
                return None
            limiet, reden = keuze
        keuzes = {**ToetsOefenaar.keuzes(self.app.inst), "punten": not self.p.klas and self.app.inst.winkel != WINKEL_DICHT}
        return AF.Afname.nieuw(self.app.opslag, self.app.kind.id, self.p.toets, keuzes, anders=self.anders, poging=poging, limiet=limiet, reden=" · ".join(x for x in (waarom, reden) if x))

    def startscherm(self, stand):
        s = self.s
        begin = {PB.BINNEN: "beginnen", PB.ALTIJD_VRAGEN: "beginnen, met je ouder of leraar"}.get(stand, "vraag je ouder of leraar")
        while True:
            if s.te_klein():
                continue
            s.cursor(False)
            s.nieuw(self.kr, [("Enter", begin, ENTER_TOETS), ("Esc", "terug", ESC)], kader=False)
            h, w = s.maat()
            regels = self.regels(stand)
            hoog = digitaal.HOOGTE + len(regels) + 3
            y, x = (h - hoog) // 2, (w - BREED) // 2
            vak.teken(s, y, x, hoog, BREED)
            grote_klok(s, y + 1, x + (BREED - digitaal.BREEDTE) // 2)
            for i, (tekst, rol) in enumerate(regels):
                s.put(y + digitaal.HOOGTE + 2 + i, x + (BREED - len(tekst)) // 2, tekst, rol)
            k = s.toets(1000)   # de klok loopt mee
            if k in ENTER:
                return True
            if k == ESC:
                return False
            if self.p.start() != stand:   # het is tijd, of net te laat
                return self.startscherm(self.p.start())

    def regels(self, stand):
        n = len(self.p.toets.vragen)
        tijd = f"{self.limiet} minuten" if self.limiet else "zonder tijdslimiet"
        uit = [(self.matrijs.titel, "bold"), (self.app.kind.naam, "accent"), ("", ""), (f"{met_eenheid(n, 'vragen')} · {tijd}", "")]
        if stand == PB.VROEG:
            uit.append((f"Deze toets begint om {uur(PB.moment(self.p.van))}", ""))
        elif stand == PB.LAAT:
            uit.append((f"Beginnen kon tot {uur(PB.moment(self.p.tot))}", ""))
        return uit

    def vroeg(self):
        """Te vroeg: (limiet, reden) om te beginnen, of None."""
        reden = self.toezicht.mag_met_reden("Waarom vroeger?")
        if reden is None:
            return None
        van = PB.moment(self.p.van)
        k = self.s.menu(self.kr, "Klaarzetten of nu starten?", [
            ("Klaarzetten", f"de toets begint vanzelf om {uur(van)}"), ("Nu starten", "")])
        if k is None or k == 0 and not self.toezicht.aftellen(self.matrijs.titel, van):
            return None
        return self.limiet, reden

    def laat(self):
        """Te laat: (limiet, reden) om te beginnen, of None."""
        reden = self.toezicht.mag_met_reden("Waarom later?")
        if reden is None:
            return None
        over = self.p.nog_met_de_klas(self.matrijs.limiet)
        if over is None:
            return self.limiet, reden
        k = self.s.menu(self.kr, "Hoeveel tijd?", [("Volle tijd", f"{self.limiet} minuten"),
                                                   ("Stoppen samen met de klas", f"nog {met_eenheid(over, 'minuten')}")])
        return None if k is None else (self.limiet if k == 0 else over, reden)

    # ---- een onderbroken toets ----

    def verder(self, af):
        """Alleen de leraar laat het kind verdergaan, of sluit de toets af. Geeft de Afname, of None."""
        self.s.lezer(self.kr, [("Je toets is onderbroken.", "bold"), ("", ""), ("Alles wat je maakte, is bewaard.", ""),
                               ("Vraag je ouder of leraar om verder te doen.", "")],
                     [("Enter", "je ouder of leraar is er", ("ok",))], {k: None for k in (*ENTER, ESC, ("ok",))})
        reden = self.toezicht.mag_met_reden("Waarom was de toets onderbroken?")
        if reden is None:
            return None
        k = self.s.menu(self.kr, "Wat nu?", [("Verder werken", "bij dezelfde vraag, met de tijd die nog over is"),
                                            ("Afsluiten", "inleveren zoals de toets nu is")])
        if k is None:
            return None
        if k == 0:
            af.hervat(reden)
        else:
            af.lever_in(AF.AFGESLOTEN, reden)
        return af

    # ---- klaar ----

    def klaar(self, af):
        eerst = ["De tijd is om. Wat je al maakte, is ingeleverd."] if af.gebeurd[-1]["wat"] == AF.TIJD_OP else \
            ["✔ Je toets is ingeleverd."]
        if af.kreeg_punten:
            eerst.append(f"+{P.BONUS_TOETS} punten voor het inleveren")
        r = RS.Resultaat(self.app.opslag, af)
        meteen = self.p.meteen and not r.na_te_kijken     # bijna juist: eerst kijkt de leraar
        if meteen:
            r.geef_vrij()
        if not self.verstuur(af):
            eerst += ["", "! Je toets staat nog niet in de toetsmap van je leraar. Er is niets kwijt:",
                      "het programma probeert het opnieuw als het nog eens start."]
        if meteen:
            self.melding(eerst)
            voor_het_kind(self.app, self.kr, r)
        else:
            self.melding([*eerst, "", "Zeg het aan je ouder of leraar."])
        return True

    def ingeleverd(self, r):
        """De toets nog eens openen: het resultaat, als de leraar het vrijgaf."""
        if not r.vrijgegeven:
            return self.melding(["Je hebt deze toets al ingeleverd.", "", "Je ziet je resultaat als je ouder of leraar alles nagekeken heeft."])
        voor_het_kind(self.app, self.kr, r)
        return False

    def melding(self, regels):
        self.s.lezer(self.kr, [(r, "bold" if not i else "") for i, r in enumerate(regels)],
                     [("Enter", "ok", ("ok",))], {k: None for k in (*ENTER, ESC, ("ok",))})
        return False
