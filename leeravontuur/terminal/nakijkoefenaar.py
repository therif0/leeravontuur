"""De leraar kijkt een toets na vóór hij publiceert: links elke vraag precies zoals het kind ze ziet, rechts het juiste antwoord,
de uitwerking en de foute antwoorden die het programma herkent (kern/toetsen/nakijken.py). Er wordt niets beantwoord of bewaard."""

import contextlib
import curses

from ..kern import leerjaren, reeks
from ..kern.toetsen import matrijs as M
from ..kern.toetsen import nakijken as NK
from ..kern.toetsen import raming as R
from . import indeling as I
from .indeling import Rechthoek
from .oefenaar import Oefenaar
from .scherm import ENTER, ESC, NIETS, TAB, teken_van
from .toetsoefenaar import STIL_BREED, teken_balk
from .werkwijze import INVOER

RECHTS = 42                # zo breed is de kolom met de uitwerking
KLAAR, TERUG, ANDERE, WEG = "klaar", "terug", "andere", "weg"


class NakijkOefenaar(Oefenaar):
    rustig = True
    met_maatje = False
    wat = "Nakijken"

    def __init__(self, app, kruimel, toets, standen, zag, wissel=True, haal_weg=True):
        """standen() = per vraag of ze al nagekeken is; zag(nr) = de leraar zag deze vraag. wissel en haal_weg: mag hij een vraag
        wisselen of weghalen?"""
        super().__init__(app, kruimel)
        self.toets, self.vragen, self.standen, self.zag = toets, toets.vragen, standen, zag   # vragen = [(vast nummer, Stuk, Vraag)]
        self.wissel, self.haal_weg, self.melding = wissel, haal_weg, ""
        self.hulp = reeks.Hulp.TOETS
        self.in_uitleg = False

    @property
    def zet_alleen(self):
        return True

    def toon(self, nr, melding=""):
        """Vraag nr (vanaf 0). Geeft (KLAAR, TERUG, ANDERE of WEG, nr), of (None, de vraag waar de leraar naartoe wil)."""
        self.nr, self.melding = nr, melding
        self.totaal = len(self.vragen)
        self.nummer, (self.stuk, v) = self.vragen[nr]
        self.regel = self.toets.matrijs.regels[self.stuk.regel]
        o = M.onderwerp(self.regel, v.leerjaar)
        self.niveau, self.onderwerp_nu, self.vraag_nu, self.in_uitleg = self.stuk.niveau, o, v, False
        self.zag(nr)
        stel = self._stel_vraag_scherm if getattr(INVOER.get(v.invoer), "eigen_scherm", False) else self._stel_vraag
        return stel(self.kruimel, o, v, "", _Niets(), nr, None, True)

    def uitwerking_leraar(self):
        o, v = self.onderwerp_nu, self.vraag_nu
        uit = [(f"Juist: {v.verwacht}", "bold"), ("", ""), *self.uitwerking(o, v)]
        if fouten := NK.denkfouten(o, v):
            uit += [("", ""), ("Deze fouten herkent het programma:", "bold")]
            for f, wat in fouten:
                uit += [(f, "accent"), (f"  {wat}", "")]
        return self.taal(uit)

    @contextlib.contextmanager
    def smal(self):
        """De vraag wordt getekend alsof het venster RECHTS smaller is."""
        s = self.s
        h, w = s.maat()
        s.maat = lambda: (h, w - RECHTS)
        b = I.blok(h, w - RECHTS)
        try:
            yield Rechthoek(b.y, b.x, I.REEKS_H, b.w + RECHTS), Rechthoek(b.y + I.REEKS_H, b.rechts, b.h - I.REEKS_H, RECHTS)
        finally:
            del s.maat

    def vraag_lus(self, kr, nr, vrij, t, knoppen, teken, toets, **_):
        s = self.s
        t.kb, uitleg = None, self.uitwerking_leraar()
        while True:
            if s.te_klein():
                continue
            s.cursor(False)
            s.nieuw(kr, self.nakijk_knoppen(), kader=False)
            self.blad_zicht = {}
            with self.smal() as (balk, rechts):
                teken()
            self.teken_uitleg(rechts, "", uitleg, getattr(self.vraag_nu, "gestapeld", False))
            s.cursor(False)
            teken_balk(s, balk, kr[-1], self.melding or self.wat, f"vraag {nr + 1} van {self.totaal}", self.tekens(), nr)
            k = s.toets()
            if k in (curses.KEY_RESIZE, NIETS):
                continue
            stap = {curses.KEY_PPAGE: -1, curses.KEY_NPAGE: 1}.get(k)
            if k == TAB and self.blad_zicht:
                self.in_uitleg = not self.in_uitleg
            elif (stap is None or self.in_uitleg) and self.blader(k):
                continue
            elif k in ENTER or stap:
                naar = nr + (stap or 1)
                if naar >= 0:
                    return (KLAAR, nr) if naar == self.totaal else (None, naar)
            elif isinstance(k, tuple) and k[0] == "vraag":
                return None, k[1]
            elif k == ESC:
                return TERUG, nr
            elif wat := self.letters().get((teken_van(k) or "").lower()):
                return wat, nr

    def letters(self):
        """{letter: wat toon() dan geeft}"""
        return {letter: wat for letter, wat, mag in (("w", ANDERE, self.wissel), ("x", WEG, self.haal_weg)) if mag}

    # ---- tekenen ----

    def tekens(self):
        return ["●" if al else "·" for al in self.standen()]

    def nakijk_knoppen(self):
        laatste = self.nr == self.totaal - 1
        uit = [("PgUp", "vorige", curses.KEY_PPAGE), ("PgDn", "klaar" if laatste else "volgende", curses.KEY_NPAGE)]
        wat = "tekst" if self.stuk.tekst else "vraag"
        uit += self.letter_knoppen(wat)
        if self.vraag_nu.invoer == "leestekst" or self.in_uitleg:
            uit.append(("Tab", "door de vragen bladeren" if self.in_uitleg else "door de tekst bladeren", TAB))
        return [*uit, ("Esc", "terug", ESC)]

    def letter_knoppen(self, wat):
        return [("W", f"andere {wat}", ord("w"))] * self.wissel + [("X", f"{wat} weg", ord("x"))] * self.haal_weg

    def vraag_titel(self, links, soort, nr, vrij, goed):
        duur = R.per_tekst(len(self.stuk.vragen)) if self.stuk.tekst else R.van_stuk(self.stuk)
        punten = self.regel.punten
        return (f"{M.naam(self.regel)} · {leerjaren.NIVEAUS[self.stuk.niveau][0]} · ± {_minuten(duur)}"
                f"{' voor de hele tekst' if self.stuk.tekst else ''} · {punten} {'punt' if punten == 1 else 'punten'}"), ""

    def vraagstuk_indeling(self, klad=True, stappen=True):
        """Zonder de kolom met stappen; bij een vraagstuk een smalle klad-kolom."""
        h, w = self.s.maat()
        return I.oefenscherm(h, w, maatje=False, klad=klad, vraag_b=I.blok(h, w).w - I.KLAD_MIN), None, None

    def midden(self, links, breed, hoog=0):
        w = min(links.w, max(STIL_BREED, breed))
        return Rechthoek(links.y, links.x + (links.w - w) // 2, links.h, w)

    def teken_reeks(self, ind, ses, nr, resultaten, vrij, goed):
        """De balk komt over de volle breedte (vraag_lus)."""


class _Niets:
    """In plaats van een sessie: er wordt niets gemeten of bewaard."""
    modus = "nakijken"

    def vraag_getoond(self):
        pass


def _minuten(duur):
    return f"{float(duur):g} min".replace(".", ",")
