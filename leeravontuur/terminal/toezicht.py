"""Toezicht op een toets (werk/toetsen.md, E3): het wachtwoord, de redenen, de pauze en het aftellen. De kern: kern/toetsen/."""

import time

from ..kern import klok, wachtwoord
from ..kern.toetsen import toezicht as TZ
from . import digitaal, vak
from .scherm import ENTER, ENTER_TOETS, ESC

VRAAG_WACHTWOORD = "Wachtwoord van je ouder of leraar:"
MAX_REDEN = 60
GEEN_SLOT = ("Deze toets kan hier nog niet starten.", "", "Vraag het aan je leraar. Die kiest een toetswachtwoord op zijn computer:",
             "Mijn toetsen › de toets › Voor een klas. Daarmee start de toets op elke computer.")
BREED = 60


class Toezicht:
    def __init__(self, app, kruimel, toetswachtwoord="", van_elders=False):
        self.app, self.s, self.kruimel, self.toetswachtwoord = app, app.s, list(kruimel), toetswachtwoord
        self.van_elders = van_elders         # de toets komt uit de toetsmap: dit is misschien niet de computer van de leraar

    def mag(self):
        """Het toetswachtwoord van deze toets, of dat van ouder/leraar. False bij Esc."""
        sloten = [w for w in (self.toetswachtwoord, self.app.opslag.ouder_wachtwoord()) if w]
        if not sloten and self.van_elders:   # een kind mag hier zelf geen wachtwoord kiezen
            self.s.lezer(self.kruimel, [(r, "bold" if not i else "") for i, r in enumerate(GEEN_SLOT)], [("Enter", "ok", ENTER_TOETS)],
                         {k: None for k in (*ENTER, ESC)})
            return False
        if not sloten:   # nog nooit een gekozen: dan kiest de leraar er nu een
            from .schermen.ouder import Ouderdeel
            return Ouderdeel(self.app).toegang()
        vraag = VRAAG_WACHTWOORD
        while True:
            tekst = self.s.invoer(self.kruimel, vraag, verborgen=True, max_lengte=40)
            if tekst is None:
                return False
            if any(wachtwoord.controleer(tekst, w) for w in sloten):
                return True
            vraag = "Niet juist. Probeer nog eens:"

    def reden(self, vraag, redenen=TZ.REDENEN):
        """De reden, voor het verslag, of None bij Esc."""
        while True:
            k = self.s.menu(self.kruimel, vraag, [(r.capitalize(), "zelf typen" if r == TZ.ANDERE else "") for r in redenen])
            if k is None or redenen[k] != TZ.ANDERE:
                return None if k is None else redenen[k]
            if tekst := self.s.invoer(self.kruimel, "Welke reden?", max_lengte=MAX_REDEN, vrij=True):
                return tekst

    def mag_met_reden(self, vraag, redenen=TZ.REDENEN):
        return self.reden(vraag, redenen) if self.mag() else None

    # ---- wachten ----

    def _wacht(self, regels, tot):
        """Een leeg vak met deze regels() midden op het scherm, tot tot() iets geeft (of Esc of Enter: dat)."""
        s = self.s
        while True:
            if klaar := tot():
                return klaar
            if s.te_klein():
                continue
            s.cursor(False)
            knoppen, inhoud = regels()
            s.nieuw(self.kruimel, knoppen, kader=False)
            h, w = s.maat()
            y, x = (h - len(inhoud) - 2) // 2, (w - BREED) // 2
            vak.teken(s, y, x, len(inhoud) + 2, BREED)
            for i, (tekst, rol) in enumerate(inhoud):
                s.put(y + 1 + i, x + (BREED - len(tekst)) // 2, tekst, rol)
            k = s.toets(1000)
            if k == ESC or k in ENTER:
                return k

    def pauze(self, afname):
        """F9: wachtwoord en reden, dan een leeg scherm met alleen de pauzetijd. De toetstijd staat stil vanaf F9."""
        s, begin, gebruikt = self.s, time.monotonic(), afname.gebruikt
        reden = self.mag_met_reden("Waarom een pauze?", TZ.REDENEN_PAUZE)
        if reden is None:
            return
        afname.gebruikt = gebruikt
        afname.meld(afname.PAUZE, reden)
        sinds = time.monotonic()

        def regels():
            afname.leeft(0)
            return [("Enter", "verder, met het wachtwoord", ENTER_TOETS)], [("", ""), (f"Pauze: {minuten(time.monotonic() - sinds)}", "bold"), ("", "")]
        with s.wekker_stil():
            while self._wacht(regels, lambda: None) == ESC or not self.mag():
                pass
        afname.meld(afname.VERDER, duur=round(time.monotonic() - sinds))
        afname.pauze(time.monotonic() - begin)

    def rust(self, afname):
        """Het einde van een deel, voor een kind dat in delen werkt: de vragen zijn weg, de toetstijd staat stil, en het kind gaat zelf
        verder."""
        afname.meld(afname.PAUZE, "einde van een deel")
        sinds = time.monotonic()

        def regels():
            afname.leeft(0)
            return [("Enter", "verder", ENTER_TOETS)], [
                ("", ""), ("Dit deel is klaar.", "bold"), ("Rust even. Je tijd staat stil.", ""), ("", ""),
                (minuten(time.monotonic() - sinds), "accent"), ("", "")]
        with self.s.wekker_stil():
            while self._wacht(regels, lambda: None) == ESC:
                pass
        afname.meld(afname.VERDER, duur=round(time.monotonic() - sinds))

    def aftellen(self, titel, begin):
        """Klaargezet: aftellen tot het begin (een datetime); dan start de toets vanzelf. False bij Esc."""
        def regels():
            nog = (begin - klok.nu()).total_seconds()
            return [("Esc", "terug", ESC)], [
                ("", ""), (titel, "bold"), (self.app.kind.naam, ""), ("", ""), (f"Je toets begint om {uur(begin)}", ""),
                (f"nog {minuten(nog)}", "accent"), ("", ""), ("Leg alles klaar wat je nodig hebt.", "dim"), ("", "")]
        while True:
            k = self._wacht(regels, lambda: klok.nu() >= begin)
            if k in (True, ESC):
                return k is True


def minuten(seconden):
    """90 -> "1:30"."""
    m, s = divmod(max(0, int(seconden)), 60)
    return f"{m}:{s:02}"


def uur(d):
    return f"{d.hour}.{d.minute:02} u."


def grote_klok(s, y, x):
    """Het uur van de computer, groot: staat het fout, dan ziet de leraar het."""
    nu = klok.nu()
    digitaal.teken(s, y, x, f"{nu.hour:02}{nu.minute:02}")
