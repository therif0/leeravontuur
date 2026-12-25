"""Mijn avatar, de winkel en de kast (paskamer)."""

import curses
import textwrap

from ... import NAAM as HOOFD
from ...kern import avatar as A
from ...kern import winkel as W
from ...kern import instellingen, regelmaat, winkeltijd
from ...kern.getal import met_eenheid
from .. import avatar as AV
from ..scherm import BACKSPACE, ENTER, ENTER_TOETS, ESC, TerugNaar, TijdOp




GROOT_Y, GROOT_B = 4, 2 * A.GROOTTE   # de grote avatar, rechts op het scherm
NAAM = 24   # de kolom met de naam in het rek: de langste naam (Vergrootglas (Speurneus)) past volledig (#175)


def _items(n):
    """Het aantal in de winkel: "1 item", "9 items" (PDCA 5: niet "1 items")."""
    return f"{n} item" if n == 1 else f"{n} items"


class AvatarSchermen:
    def __init__(self, app):
        self.app = app
        self.s = app.s
        self.o = app.opslag

    @property
    def kind(self):
        return self.app.kind

    def saldo(self):
        return self.o.punten_saldo(self.kind.id)

    def config(self):
        return self.app.avatar_config()

    def melding(self, kr, regels, gezicht="blij"):
        rollen = [(r, "fout" if r.startswith("✘") else "goed" if r.startswith("✔") else "") for r in regels]
        self.s.lezer(kr, rollen, [("Enter", "ok", ("ok",))], {k: None for k in (*ENTER, ESC, ("ok",))})

    # ---- Mijn avatar ----------------------------------------------------------------

    def avatar_rechts(self, config=None, gezicht="blij", onder=""):
        """De avatar, groot, rechts op het scherm: in Mijn avatar, de winkel en het rek op dezelfde plaats."""
        x = self.s.maat()[1] - GROOT_B - 4
        AV.teken_groot(self.s, GROOT_Y, x, config or self.config(), gezicht)
        self.s.put(GROOT_Y + A.GROOTTE + 1, x, onder.center(GROOT_B).rstrip(), "dim")

    def uitleg_tot(self):
        return self.s.maat()[1] - GROOT_B - 6

    def hub(self):
        s = self.s
        kr = [HOOFD, "Mijn avatar"]
        gezichten = list(A.onderdelen()["uitdrukkingen"])
        i = gezichten.index("blij")

        def ander(stap):
            nonlocal i
            i = (i + stap) % len(gezichten)

        def teken():
            self.avatar_rechts(gezicht=gezichten[i], onder=f"◀ {gezichten[i]} ▶")
            x = s.maat()[1] - GROOT_B - 4
            s.zones.voeg(GROOT_Y, x, A.GROOTTE + 2, GROOT_B, curses.KEY_RIGHT)
        keuzes = [("Winkel", "koop iets nieuws", self.winkel), ("Kast", "trek iets anders aan", self.kast),
                  ("Badges", "wat heb je al verdiend?", self.badges), ("Schermkleuren", "kies andere kleuren", self.schermkleuren)]
        k = 0
        while True:
            info = []
            for b in W.onderweg(self.o, self.kind.id):
                item = W.zoek(b["laag"], b["sleutel"])
                gedaan, nodig, eenheid = W.voortgang(self.o, self.kind.id, b)
                info += [f"Pakje onderweg: {item.naam if item else b['sleutel']}",
                         f"  {'█' * gedaan}{'░' * (nodig - gedaan)} {gedaan}/{nodig} {eenheid}"]
            k = s.menu(kr, f"{self.kind.naam}, je hebt ★ {met_eenheid(self.saldo(), 'punten')}.",
                       [(naam, uitleg) for naam, uitleg, _ in keuzes], info=info, start=k, extra=teken, uitleg_tot=self.uitleg_tot(),
                       snel={"w": 0, "k": 1, "b": 2, "l": 3},
                       doe=(("←→", "gezichtje", None), {curses.KEY_LEFT: lambda: ander(-1), curses.KEY_RIGHT: lambda: ander(1)}))
            if k is None:
                return
            keuzes[k][2]()

    def badges(self):
        self.app.mijn_badges([HOOFD, "Mijn avatar", "Badges"])

    def schermkleuren(self):
        """De kleuren van het hele scherm (de thema's, ook kleurenblind en hoog contrast). Een keuze geldt meteen,
        zodat het kind het ziet; Esc = klaar. Bewaard per kind, zoals vroeger bij Opties."""
        s, app = self.s, self.app
        kr = [HOOFD, "Mijn avatar", "Schermkleuren"]
        themas = list(instellingen.THEMAS)

        def voorbeeld():
            h, _ = s.maat()
            y = h - 4
            s.put(y, 4, "Voorbeeld:", "dim")
            s.put(y, 15, "✔ juist", "goed")
            s.put(y, 25, "✘ fout", "fout")
            s.put(y, 34, "  5  ", "goedvak")
            s.put(y, 40, "! 6  ", "foutvak")
            s.put(y, 46, " actief ", "cursor")

        while True:
            nu = themas.index(app.inst.thema)
            k = s.menu(kr, "Welke kleuren wil je op het scherm?",
                       [(naam, "✔ nu" if i == nu else "") for i, naam in enumerate(instellingen.THEMAS.values())],
                       start=nu, extra=voorbeeld)
            if k is None:
                return
            app.inst.thema = themas[k]
            s.pas_toe()
            app.bewaar()

    # ---- de tijd in de winkel en de kast (kern/winkeltijd.py) --------------------------

    def met_tijd(self, kr, scherm):
        """De winkel of de kast, met de tijdslimiet van ouder/leraar. Is de tijd op, dan zegt het scherm dat en gaat het
        kind naar het hoofdmenu, waar Verder wacht."""
        if not self.app.inst.winkeltijd:
            return scherm(kr)
        try:
            with self.s.met_wekker(winkeltijd.Winkeltijd(self.o, self.kind.id, self.app.inst.winkeltijd)):
                return scherm(kr)
        except TijdOp:
            self.dicht(kr, "De winkel en de kast sluiten voor vandaag.", winkeltijd.GESLOTEN)
            raise TerugNaar(0) from None

    def dicht(self, kr, titel, regels):
        self.s.menu(kr, titel, [("Terug", "")], info=regels)

    # ---- de winkel --------------------------------------------------------------------

    def winkel(self, kr=None):
        """De winkel; ook rechtstreeks vanuit het hoofdmenu (dan met kr = [HOOFD, "Winkel"])."""
        kr = kr or [HOOFD, "Mijn avatar", "Winkel"]
        if dicht := regelmaat.winkel_dicht(self.app.opslag, self.app.kind.id, self.app.inst):
            self.dicht(kr, "De winkel is nu dicht.", dicht[1])
            return
        self.met_tijd(kr, self.toonzaal)

    def toonzaal(self, kr):
        categorieen = list(W.CATEGORIEEN.items())
        k = 0   # Esc in een rek: terug op dezelfde plaats, dan is ↓ meteen de volgende
        while True:
            k = self.s.menu(kr, f"Wat wil je bekijken? (je hebt {met_eenheid(self.saldo(), 'punten')})",
                            [(naam, _items(sum(len(W.catalogus(l)) for l in lagen)))
                             for naam, lagen in categorieen], start=k, extra=self.avatar_rechts, uitleg_tot=self.uitleg_tot())
            if k is None:
                return
            naam, lagen = categorieen[k]
            if len(lagen) == 1:
                self.rek(kr + [naam], lagen[0])
            else:
                self.soorten(kr + [naam], lagen)

    def soorten(self, kr, lagen):
        """Een categorie met meer dan één soort (Versieringen): Esc in een rek gaat hierheen terug."""
        k = 0
        while True:
            k = self.s.menu(kr, "Welke versiering wil je bekijken?",
                            [(W.LAGEN[l], _items(len(W.catalogus(l)))) for l in lagen], start=k, extra=self.avatar_rechts, uitleg_tot=self.uitleg_tot())
            if k is None:
                return
            self.rek(kr + [W.LAGEN[lagen[k]]], lagen[k])

    def status(self, item, kast, bezit):
        if (item.laag, item.sleutel) in kast:
            return "✔ in je kast", "goed"
        if (item.laag, item.sleutel) in bezit:
            return "pakje onderweg", "info"
        return f"{item.prijs} ★", "accent" if item.prijs <= self.saldo() else "dim"

    def rek(self, kr, laag):
        s = self.s
        items = W.catalogus(laag)
        sel = 0
        knoppen = [("↑↓", "kiezen", None), ("Enter", "kopen of aantrekken", ENTER_TOETS), ("Esc", "terug", ESC)]
        while True:
            if s.te_klein():
                continue
            kast, bezit = W.in_kast(self.o, self.kind.id), W.gekocht(self.o, self.kind.id)
            s.cursor(False)
            s.nieuw(kr, knoppen)
            s.put(3, 4, f"Je hebt ★ {met_eenheid(self.saldo(), 'punten')}. Kies iets om het te passen.", "bold")
            for i, item in enumerate(items):
                y = 5 + i
                status, rol = self.status(item, kast, bezit)
                naam = item.naam if len(item.naam) <= NAAM else item.naam[:NAAM - 1] + "…"
                s.put(y, 4, f" {naam:<{NAAM}} ", "cursor" if i == sel else "")
                s.put(y, 4 + NAAM + 4, status, rol)
                s.zones.voeg(y, 2, 1, NAAM + 22, ("kies", i))
            pas = dict(self.config(), **{laag: items[sel].sleutel})
            self.avatar_rechts(pas, onder="zo zie je eruit")
            k = s.toets()
            if isinstance(k, tuple):
                if k[0] == "kies":
                    if sel == k[1]:
                        self.koop(kr, items[sel])
                    sel = k[1]
                elif k[0] == "scroll":
                    sel = (sel + k[1]) % len(items)
                continue
            if k in (curses.KEY_UP, ord("k")):
                sel = (sel - 1) % len(items)
            elif k in (curses.KEY_DOWN, ord("j"), 9):
                sel = (sel + 1) % len(items)
            elif k in ENTER:
                self.koop(kr, items[sel])
            elif k in (ESC, ord("q")):
                return

    def vraag(self, kr, tekst, gezicht="denken", extra=()):
        """Een rekenvraag met een antwoordvak (alleen cijfers). Geeft het getal of None (Esc)."""
        s = self.s
        buf = ""
        knoppen = [("Enter", "ok", ENTER_TOETS), ("Esc", "toch niet kopen", ESC)]
        while True:
            if s.te_klein():
                continue
            s.nieuw(kr, knoppen)
            self.avatar_rechts(gezicht=gezicht)
            y = 3
            for regel in extra:
                s.put(y, 4, regel, "accent")
                y += 1
            y += 1
            stukken = textwrap.wrap(tekst, 52)
            for r in range(y, y + len(stukken) + 4):   # op een band, zoals een gewone vraag: zo zie je waar je typt
                s.put(r, 4, " " * 60, "band")
            for i, stuk in enumerate(stukken, start=y + 1):
                s.put(i, 6, stuk, "vraag")
            y += len(stukken) + 2
            s.put(y, 6, "Antwoord:", "vraag")
            s.tekstvak(y, 17, buf, 8, "veld")
            s.cursor(True, y, 18 + len(buf))
            k = s.toets()
            if k == ESC:
                s.cursor(False)
                return None
            if k in ENTER and buf:
                s.cursor(False)
                return int(buf)
            if isinstance(k, int):
                if k in BACKSPACE:
                    buf = buf[:-1]
                elif ord("0") <= k <= ord("9") and len(buf) < 7:
                    buf += chr(k)

    def koop(self, kr, item):
        """Kopen of aantrekken. Een aankoop mag altijd af, en telt niet mee in de tijd."""
        with self.s.wekker_stil():
            self._koop(kr, item)

    def _koop(self, kr, item):
        kast, bezit = W.in_kast(self.o, self.kind.id), W.gekocht(self.o, self.kind.id)
        if (item.laag, item.sleutel) in kast:
            W.draag(self.o, self.kind.id, item.laag, item.sleutel)
            self.melding(kr + [item.naam], [f"✔ Je draagt nu: {item.naam}."])
            return
        if (item.laag, item.sleutel) in bezit:
            gedaan, nodig, eenheid = W.voortgang(self.o, self.kind.id, bezit[(item.laag, item.sleutel)])
            self.melding(kr + [item.naam], [f"Je pakje met {item.naam} is onderweg.",
                                            f"Nog {nodig - gedaan} {eenheid}, dan komt het aan."])
            return
        saldo = self.saldo()
        if saldo < item.prijs:
            self.melding(kr + [item.naam], W.te_duur(item, saldo))
            return
        ch = W.challenge(saldo, item.prijs, self.app.inst.leerjaar_voor("wiskunde"))
        antw = self.vraag(kr + [item.naam], ch.vraag, "blij", [f"{item.naam} kopen? Reken eerst even mee."])
        if antw is None:
            return
        tweede = False
        if antw != ch.antwoord:
            antw = self.vraag(kr + [item.naam], ch.vraag, "verrast", ["Ben je zeker? Kijk nog eens goed."])
            if antw is None:
                return
            tweede = True
        juist = antw == ch.antwoord
        levering = W.koop(self.o, self.kind.id, item, ch.betalen, juist, self.app.inst.winkel_straf)
        if self.o.net_mislukt:   # niets betaald en niets gekocht
            self.s.niet_bewaard(kr + [item.naam])
            return
        if juist:
            lof = "Goed dat je het nakeek!" if tweede else "Goed gerekend!"
            regels = [f"✔ {lof} Je hebt nog {met_eenheid(ch.antwoord, 'punten')}.", "", f"{item.naam} zit in je kast."]
            k = self.s.menu(kr + [item.naam], f"Gekocht: {item.naam}! Meteen aantrekken?",
                            [("Ja, aantrekken", ""), ("Nee, later", "")], info=regels)
            if k == 0:
                W.draag(self.o, self.kind.id, item.laag, item.sleutel)
            return
        regels = [f"✘ Het juiste antwoord was {ch.antwoord}. Zo reken je het uit:", "", *ch.lesje, ""]
        straf = self.app.inst.winkel_straf
        if levering and levering["soort"] == "pakje":
            regels += ["Oei, de koerier is verdwaald!",
                       f"Je pakje met {item.naam} komt aan na {levering['nodig']} juiste antwoorden."]
        elif levering and levering["soort"] == "tijd":
            regels += ["Oei, de koerier is verdwaald!",
                       f"Je pakje met {item.naam} komt aan na {levering['minuten']} minuten oefenen."]
        elif straf == "kosten":
            regels += [f"Je krijgt {item.naam} meteen, maar je betaalt {W.VERZENDKOSTEN} punten verzendkosten."]
        else:
            regels += [f"{item.naam} zit toch in je kast. Probeer de volgende som goed te maken!"]
        self.melding(kr + [item.naam, "Lesje"], regels, "aanmoedigend")

    # ---- de kast (paskamer) -----------------------------------------------------------

    def kast(self):
        kr = [HOOFD, "Mijn avatar", "Kast"]
        if self.app.inst.winkel == instellingen.WINKEL_DICHT:
            self.dicht(kr, "De kast is nu dicht.", ["Je ouder of leraar deed de winkel en de kast dicht.",
                                                    "Je avatar blijft zoals hij is."])
            return
        if winkeltijd.is_op(self.o, self.kind.id, self.app.inst):
            self.dicht(kr, "De kast is nu dicht.", winkeltijd.GESLOTEN)
            return
        self.met_tijd(kr, self.paskamer)

    def paskamer(self, kr):
        s = self.s
        lagen = list(W.LAGEN)
        sel = 0
        knoppen = [("↑↓", "laag", None), ("←→", "wisselen", None), ("B", "bewaren", ord("b")),
                   ("C", "combinaties", ord("c")), ("Esc", "klaar", ESC)]
        while True:
            if s.te_klein():
                continue
            kast = W.in_kast(self.o, self.kind.id)
            config = self.config()
            s.cursor(False)
            s.nieuw(kr, knoppen)
            s.put(3, 4, "Kies wat je aantrekt. (← → om te wisselen)", "bold")
            for i, laag in enumerate(lagen):
                y = 5 + i
                naam = A.opties(laag).get(config[laag], "—") if config[laag] else "niets"
                aantal = len(self.keuzes(laag, kast))
                s.put(y, 4, f" {W.LAGEN[laag]:<12} ", "cursor" if i == sel else "")
                s.put(y, 19, f"◀ {naam} ▶", "accent")
                s.put(y, 39, f"({aantal})", "dim")
                s.zones.voeg(y, 2, 1, 16, ("kies", i))
                s.zones.voeg(y, 19, 1, 2, ("links", i))
                s.zones.voeg(y, 21 + len(naam), 1, 2, ("rechts", i))
            self.avatar_rechts(config)
            k = s.toets()
            richting = 0
            if isinstance(k, tuple):
                if k[0] == "kies":
                    sel = k[1]
                elif k[0] in ("links", "rechts"):
                    sel, richting = k[1], -1 if k[0] == "links" else 1
                elif k[0] == "scroll":
                    sel = (sel + k[1]) % len(lagen)
            elif k in (curses.KEY_UP, ord("k")):
                sel = (sel - 1) % len(lagen)
            elif k in (curses.KEY_DOWN, ord("j"), 9):
                sel = (sel + 1) % len(lagen)
            elif k == curses.KEY_LEFT:
                richting = -1
            elif k in (curses.KEY_RIGHT, *ENTER, ord(" ")):
                richting = 1
            elif k in (ord("b"), ord("B")):
                with s.wekker_stil():
                    naam = s.invoer(kr + ["Bewaren"], "Hoe noem je deze combinatie?", max_lengte=16)
                if naam:
                    self.o.bewaar_outfit(self.kind.id, naam, config)
            elif k in (ord("c"), ord("C")):
                self.combinaties(kr)
            elif k in (ESC, ord("q")):
                return
            if richting:
                laag = lagen[sel]
                keuzes = self.keuzes(laag, kast)
                nu = keuzes.index(config[laag]) if config[laag] in keuzes else 0
                W.draag(self.o, self.kind.id, laag, keuzes[(nu + richting) % len(keuzes)])

    @staticmethod
    def keuzes(laag, kast):
        uit = [s for (l, s) in sorted(kast) if l == laag]
        if A.STANDAARD[laag] is None:
            uit = [None] + uit
        return uit

    def combinaties(self, kr):
        outfits = self.o.outfits(self.kind.id)
        if not outfits:
            self.melding(kr + ["Combinaties"], ["Je hebt nog geen combinaties bewaard.",
                                                "Druk B in de kast om je huidige kleren te bewaren."])
            return
        k = self.s.menu(kr + ["Combinaties"], "Welke combinatie wil je aantrekken?",
                        [(o["naam"], "") for o in outfits] + [("Een combinatie weggooien", "")])
        if k is None:
            return
        if k == len(outfits):
            w = self.s.menu(kr + ["Weggooien"], "Welke combinatie gooi je weg?", [(o["naam"], "") for o in outfits])
            if w is not None:
                self.o.verwijder_outfit(outfits[w]["id"])
            return
        kast = W.in_kast(self.o, self.kind.id)
        config = A.geldig(outfits[k]["config"])
        for laag, sleutel in config.items():
            if laag in W.LAGEN and (sleutel is None or (laag, sleutel) in kast):
                W.draag(self.o, self.kind.id, laag, sleutel)
