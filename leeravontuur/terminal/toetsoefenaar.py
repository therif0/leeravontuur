"""Het kind maakt een toets (werk/toetsen.md, E2): dezelfde vragen en dezelfde vakken als bij het oefenen, maar stil.

- Vrij bladeren: PgUp en PgDn, of een klik op de balk (● ingevuld, ○ overgeslagen, · nog niet gezien, ▶ hier). Een antwoord
  veranderen kan tot het inleveren.
- Enter bewaart en gaat verder. Wie weggaat zonder Enter: wat er staat, telt ook, als het een antwoord is. Waar Enter neemt
  waar de cursor staat (meerkeuze), moet het kind wel kiezen.
- Uit: het maatje, tips, leerstof, punten, F5 en elk teken van juist of fout, ook in het klad.
- De tijd in minuten (titelbalk), met één melding bij 5 minuten; F3 verbergt haar. Is ze om, dan telt wat er staat.
- F9 = pauze en Esc = stoppen: allebei met het wachtwoord van de leraar weer verder (terminal/toezicht.py). F9 staat niet op het
  scherm, wel in de handleiding.
- Na de laatste vraag komt het overzicht; inleveren kan alleen daar.
De kern (kern/toetsen/afname.py) bewaart per vraag het antwoord, de toetsen en de tijd."""

import contextlib
import curses
from dataclasses import replace
from types import SimpleNamespace

from ..kern import reeks, slot
from ..kern.frans import taalniveau as FT
from ..kern.toetsen import afname as AF
from ..kern.toetsen.matrijs import opsomming
from ..kern.toetsen.toezicht import MELDING_BIJ, Toetsklok
from ..kern.werkwijze import zonder_nakijken
from . import vak
from .indeling import Rechthoek, oefenscherm
from .oefenaar import HerspeelFout, Oefenaar
from .scherm import ENTER, ENTER_TOETS, ESC, HULP, NIET_GELEERD, NIETS, TAAL, TAB, TijdOp, teken_van
from .vraag_gewoon import REGEL_NAKIJKEN, RUSTIG
from .werkwijze import INVOER, KLAD

STIL_BREED = 60                       # zo breed is de vraag in het midden minstens
UIT = (HULP, NIET_GELEERD)    # deze toetsen doen niets in een toets
TEKEN = {AF.INGEVULD: "●", AF.OVERGESLAGEN: "○", AF.NIET_GEZIEN: "·"}
PAUZE = curses.KEY_F9
WEG = ("Wil je stoppen?", "Als je stopt, kan alleen je ouder of leraar je weer laten beginnen.", "Stoppen", "Verder werken")
STOP = "stop"


class ToetsOefenaar(Oefenaar):
    rustig = True
    met_maatje = False

    def __init__(self, app, afname, toezicht):
        super().__init__(app, [f"Toets: {afname.toets.matrijs.titel}"])
        self.afname, self.toezicht, self.klok = afname, toezicht, Toetsklok(afname)
        self.hulp = reeks.Hulp.TOETS
        self.totaal = afname.aantal
        self.enter_bewaart = True
        self.luchtig = afname.aanpassing.lucht
        self.in_tekst = False     # een leestekst: bladeren PgUp en PgDn de tekst (True) of de vragen?

    # ---- de keuzes van het kind zelf blijven zoals ze zijn ----

    @staticmethod
    def keuzes(inst):
        """Hoe het rooster en de tabel nu staan: zo opent elke vraag van deze afname."""
        return {"plaatswaarden": inst.plaatswaarden, "typrichting": inst.typrichting}

    @property
    def plaatswaarden(self):
        return bool(self.afname.keuzes.get("plaatswaarden"))

    def zet_plaatswaarden(self, aan):
        pass

    @property
    def object_app(self):
        richting = self.afname.keuzes.get("typrichting") or 1
        return SimpleNamespace(inst=replace(self.app.inst, typrichting=richting), bewaar=lambda: None, opslag=self.app.opslag)

    @property
    def zet_alleen(self):
        return self.speelt_af

    # ---- de toets ----

    def maak(self):
        """Tot het kind inlevert (True) of stopt (False)."""
        af = self.afname
        with self.bezig(), self.s.met_wekker(self.klok):
            try:
                while af.staat == AF.BEZIG:
                    if af.is_rust():
                        self.toezicht.rust(af)
                    if (self.overzicht() if af.in_overzicht else self.een_vraag()) == STOP:
                        af.meld(AF.GESTOPT)
                        return False
            except TijdOp:
                af.lever_in(AF.TIJD_OP)
            return True

    @contextlib.contextmanager
    def bezig(self):
        """Zolang de toets loopt: geen 2de venster, en Ctrl-C doet niets."""
        from .app import zonder_onderbreken
        s = self.s
        s.in_toets = True
        slot.zet_toets(True)
        try:
            with zonder_onderbreken():
                yield
        finally:
            slot.zet_toets(False)
            s.in_toets = False

    def een_vraag(self):
        af = self.afname
        o, v, self.niveau = af.vraag(af.nu)
        self.onderwerp_nu, self.vraag_nu = o, FT.pas_toe(v, self.niveau)
        self.in_tekst = False
        stel = self._stel_vraag_scherm if getattr(INVOER.get(v.invoer), "eigen_scherm", False) else self._stel_vraag
        self._af_te_spelen = af.begin_vraag()
        with self.s.bewaak(lambda: True, af, tekst=lambda: WEG):
            try:
                return stel(self.kruimel, o, v, "", af, af.nu, None, False)
            except HerspeelFout:   # dan zonder de toetsen van toen
                af.opnieuw()
                return stel(self.kruimel, o, v, "", af, af.nu, None, False)

    def vraag_lus(self, kr, nr, vrij, t, knoppen, teken, toets, volgende="", eerst=None, bladert=None,
                  wacht=lambda: None):
        """Eén bezoek aan een vraag. Geeft STOP, of None als het kind naar een andere vraag gaat (af.nu)."""
        s, af = self.s, self.afname
        obj = t.obj
        self.met_tekst = bool(getattr(obj, "leestekst", False))
        begin = obj.werk() if obj else None
        if obj:
            obj.al_bezig(af.staat_nu.tijd)
        while True:
            if s.te_klein():
                continue
            self.enter_bewaart = obj is None or obj.enter_bewaart
            s.nieuw(kr, self.toets_knoppen(knoppen()), kader=False)
            self.blad_zicht = {}
            if self._af_te_spelen:
                self._speel_af(teken, toets)
                continue
            teken()
            try:
                k = s.toets(wacht())
                if self.voor_de_toets(k):
                    continue
            except TijdOp:   # wat er staat, telt
                with s.wekker_stil():
                    self.weg(t, toets, begin)
                raise
            if k in (curses.KEY_RESIZE, NIETS, *UIT) or k == TAAL and FT.wissel(self.vraag_nu):
                continue
            naar = {curses.KEY_PPAGE: nr - 1, curses.KEY_NPAGE: nr + 1}.get(k)
            if self.met_tekst:
                if k == TAB:
                    self.in_tekst = not self.in_tekst
                    continue
                if (naar is None or self.in_tekst) and self.blader(k):
                    af.typ(k, meteen=False, bladert=True)   # later verder op dezelfde pagina
                    continue
            if isinstance(k, tuple) and k[0] == "vraag":
                naar = k[1]
            if naar is not None and naar >= 0 or k == ESC:
                self.weg(t, toets, begin)
                af.ga(nr if k == ESC else naar)
                return STOP if k == ESC else None
            if naar is not None:
                continue
            af.typ(k, meteen=k in ENTER or teken_van(k) is None)
            toets(k)
            if t.goed is not None:   # bewaard (bewaar_antwoord)
                af.ga(nr + 1)
                return None

    def voor_de_toets(self, k):
        """De toetsen die bij elk scherm van de toets horen: F9 (pauze) en F3 (de tijd verbergen of tonen)."""
        if k == PAUZE:
            self.toezicht.pauze(self.afname)
        elif k == RUSTIG and self.afname.limiet:
            self.afname.wissel_tijd()
        return k in (PAUZE, RUSTIG)

    def tijd_knop(self):
        return [("F3", f"tijd {'verbergen' if self.afname.toon_tijd else 'tonen'}", RUSTIG)] if self.afname.limiet else []

    def weg(self, t, toets, begin):
        """Het kind gaat weg zonder Enter: wat er staat, telt als het een antwoord is."""
        af, obj = self.afname, t.obj
        if af.gewijzigd:
            if obj.cursor_is_keuze if obj else t.lijnen:
                af.terug_naar_antwoord()
            elif obj and begin is not None and obj.werk() == begin:
                af.geen_antwoord()
            else:
                if obj:
                    obj.naar_antwoord()
                elif t.kb and t.focus == KLAD:
                    t.focus = None
                toets(ENTER_TOETS)
                if t.goed is None:
                    af.geen_antwoord()
        af.sluit_vraag()
        self.s.cursor(False)

    def bewaar_antwoord(self, ses, o, v, t, buf, goed, d, hulp, extra, springt=True):
        self.afname.antwoord(buf.strip(), goed, d[0] if d else None, extra)
        return "", ""

    # ---- tekenen ----

    def toets_knoppen(self, knoppen):
        """De knoppen van de vraag zonder hulp, met bladeren ervoor."""
        uit = [("PgUp", "vorige", curses.KEY_PPAGE), ("PgDn", "volgende", curses.KEY_NPAGE)]
        if self.met_tekst:
            wat = "de tekst" if self.in_tekst else "de vragen"
            uit = [("PgUp PgDn", f"door {wat}", None), ("Tab", "de vragen" if self.in_tekst else "de tekst", TAB)]
        for label, uitleg, actie in knoppen:
            if actie in (*UIT, RUSTIG, ESC, curses.KEY_NPAGE):
                continue
            if actie == ENTER_TOETS and uitleg != REGEL_NAKIJKEN and self.enter_bewaart:
                uitleg = "bewaren"
            uit.append((label, zonder_nakijken(uitleg), actie))
        return self.met_taalknop(uit + self.tijd_knop() + [("Esc", "stoppen", ESC)])

    def vraag_titel(self, links, soort, nr, vrij, goed):
        af = self.afname
        return f"Vraag {nr + 1} van {af.aantal}", "bewaard" if af.staat_nu.antwoord and not af.gewijzigd else ""

    def midden(self, links, breed, hoog=0):
        w = min(links.w, max(STIL_BREED, breed))
        onder = max(0, (links.h - hoog) // 3) if hoog else 0
        return Rechthoek(links.y + onder, links.x + (links.w - w) // 2, links.h - onder, w)

    def teken_reeks(self, ind, ses, nr, resultaten, vrij, goed):
        """Bovenaan: de titel van de toets, het kind, en de balk met een teken per vraag (een klik = naar die vraag)."""
        s, r, af = self.s, ind.reeks, self.afname
        teken_balk(s, r, self.kruimel[0], self.app.kind.naam[:20], "overzicht" if nr is None else f"vraag {nr + 1} van {af.aantal}",
                   [TEKEN[stand] for stand in af.standen()], nr)
        if self.klok.bijna_om:
            vak.label(s, r.onder - 1, r.x + 3, f"nog {MELDING_BIJ} minuten: werk rustig verder", "accent")

    # ---- het overzicht ----

    def overzicht(self):
        """Na de laatste vraag: wat nog leeg is, en inleveren. Geeft STOP als het kind stopt."""
        s, af = self.s, self.afname
        while True:
            if s.te_klein():
                continue
            leeg = af.leeg()
            n = af.aantal - len(leeg)
            naar = leeg[0] if leeg else 0
            s.cursor(False)
            s.nieuw(self.kruimel, [("PgUp", "vorige", curses.KEY_PPAGE), *self.tijd_knop(), ("Esc", "stoppen", ESC)],
                    kader=False)
            h, w = s.maat()
            ind = oefenscherm(h, w, maatje=False)
            self.teken_reeks(ind, af, None, None, False, None)
            r = self.midden(ind.links, 76, 9)
            r = Rechthoek(r.y, r.x, 9, r.w)
            vak.teken(s, r.y, r.x, r.h, r.w, "Inleveren?")
            zin = f"{n} {'vraag' if n == 1 else 'vragen'} ingevuld"
            if leeg:
                nummers = opsomming([i + 1 for i in leeg]) if len(leeg) <= 12 else opsomming([i + 1 for i in leeg[:11]] + ["…"])
                zin += f", {len(leeg)} nog leeg: vraag {nummers}"
            s.put(r.y + 2, r.x + (r.w - len(zin)) // 2, zin, "bold")
            s.put(r.y + 3, r.x + (r.w - len(NA)) // 2, NA, "dim")
            knoppen = [(f"[1] naar vraag {naar + 1}", ord("1")), ("[2] inleveren", ord("2"))]
            x = r.x + (r.w - sum(len(k) + 6 for k, _ in knoppen) + 6) // 2
            for tekst, actie in knoppen:
                s.put(r.y + 6, x, tekst, "knop")
                s.zones.voeg(r.y + 6, x, 1, len(tekst), actie)
                x += len(tekst) + 6
            with s.bewaak(lambda: True, tekst=lambda: WEG):
                k = s.toets()
            if self.voor_de_toets(k):
                continue
            if k == ESC:
                return STOP
            if isinstance(k, tuple) and k[0] == "vraag":
                return af.ga(k[1])
            if k == ord("1"):
                return af.ga(naar)
            if k == curses.KEY_PPAGE:
                return af.ga(af.aantal - 1)
            if k == ord("2"):
                return af.lever_in()


def teken_balk(s, r, titel, links, rechts, tekens, nr):
    """Het vak bovenaan een toets: een teken per vraag, ▶ = hier (nr, of None). Een klik op een teken = ("vraag", plaats)."""
    vak.teken(s, r.y, r.x, r.h, r.w, titel)
    s.put(r.y + 1, r.x + 3, links, "bold")
    s.put(r.y + 1, r.rechts - 3 - len(rechts), rechts, "")
    tussen = 2 if len(links) + len(rechts) + 2 * len(tekens) <= r.w - 20 else 1
    x = r.x + max(len(links) + 5, (r.w - tussen * len(tekens)) // 2)
    for i, teken in enumerate(tekens):
        s.put(r.y + 1, x, "▶" if i == nr else teken, "accent" if i == nr else "")
        s.zones.voeg(r.y + 1, x, 1, tussen, ("vraag", i))
        x += tussen


NA = "Daarna kan je niets meer veranderen."
