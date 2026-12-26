"""Twee bouwstenen voor elk onderwerp (werk/wiskunde/README.md, 0.46): de gewone meerkeuzevraag (B1: a, b, c of d)
en de ordenlijst (B2: getallen in volgorde zetten). Invoer-objecten in het vak Vraag (vraag_object.py), zoals het
honderdveld; de opties en de getallen komen uit de kern (kern/modellen.py: Meerkeuze, Ordenlijst)."""

import curses
import textwrap
from datetime import timedelta

from ..kern import klok
from ..kern.modellen import LETTERS, juiste_opties, orden_tekst
from ..kern.werkwijze import HINTS, NOG_LOS
from . import modellen as M
from .invoer import Plaats
from .scherm import ENTER, ENTER_TOETS, ESC, HULP, teken_van
from .tekst import leesbaar

BREED = 60  # zo breed hoogstens zonder vak


class _Object(Plaats):
    x0 = 8

    def __init__(self, v, o):
        self.v, self.o, self.m = v, o, v.model
        self.melding, self.melding_rol = "", "fout"
        self.fouten, self.diagnose, self.cursor_pos = 0, None, None

    def breed_tekst(self):
        return max(10, (self.breed or BREED) - 2)

    def hulp(self, o):
        return o.tip(self.v)

    def rijen(self):
        return []


class MeerkeuzeInvoer(_Object):
    """B1: een gewone meerkeuzevraag: de letter typen, ↑↓ en Enter, of klikken op een optie."""
    geen_tweede_kans = True  # kiezen: raden is te makkelijk
    cursor_is_keuze = True

    def __init__(self, v, o):
        super().__init__(v, o)
        self.sel, self.gekozen = 0, None
        self.hint = HINTS["meerkeuze"]
        self.begin = None  # wanneer het stippenveld voor het eerst getoond werd (aantal schatten, 0.53)

    def letters(self):
        return LETTERS[:len(self.m.opties)]

    def al_bezig(self, seconden):   # de stippen blijven weg als het kind terugkomt
        self.begin = klok.nu() - timedelta(seconds=seconden)

    def regels(self, uitslag=None):
        """[(tekst, rol, actie)] per rij: elke optie met haar letter, lange opties afgebroken."""
        bezig = uitslag is None
        uit = [(r, "", None) for r in getattr(self.m, "boven", []) or []]
        uit += self.stippenveld(bezig)
        juist = juiste_opties(self.m)
        for j, optie in enumerate(self.m.opties):
            teken, rol = ("▸", "bold") if bezig and self.sel == j else (" ", "")
            if not bezig:  # nagekeken: alleen elke juiste en de gekozen optie (zo is er plaats voor de uitleg, 0.48)
                if optie in juist:
                    teken, rol = "✔", "goed"
                elif j == self.gekozen:
                    teken, rol = "✘", "fout"
                else:
                    continue
            stukken = textwrap.wrap(leesbaar(f"{LETTERS[j]}) {optie}"), self.breed_tekst() - 2, subsequent_indent="   ") or [""]
            for k, stuk in enumerate(stukken):
                uit.append(((f"{teken} " if k == 0 else "  ") + stuk, rol, ("optie", j) if bezig else None))
        return uit

    def stippenveld(self, bezig):
        """De rijen van het stippenveld (aantal schatten, 0.53): na verdwijn_na seconden leeg (dan kiezen); na het
        nakijken weer te zien. Altijd even hoog, zodat de opties niet verspringen."""
        stippen = getattr(self.m, "stippen", None) or []
        if not stippen:
            return []
        hoog, breed = max(r for r, _ in stippen) + 1, max(k for _, k in stippen) + 1
        if bezig and self.verborgen():
            return [("(de stippen zijn weg: kies nu je schatting)", "dim", None)] + [("", "", None)] * (hoog - 1)
        rijen = [[" "] * breed for _ in range(hoog)]
        for r, k in stippen:
            rijen[r][k] = "•"
        return [("".join(rij), "accent", None) for rij in rijen]

    def verborgen(self):
        na = getattr(self.m, "verdwijn_na", 0)
        return bool(na) and self.begin is not None and (klok.nu() - self.begin).total_seconds() >= na

    def wacht_ms(self):
        """Zolang de stippen nog te zien zijn: zo lang hoogstens op een toets wachten, dan opnieuw tekenen."""
        return 250 if getattr(self.m, "verdwijn_na", 0) and not self.verborgen() else None

    def balken(self, uitslag=None):
        """De balken boven de opties (Breuken zien, 1.20), of None."""
        na = getattr(self.m, "balken_na", None) if uitslag is not None else None
        return na or getattr(self.m, "balken", None)

    def boven_hoogte(self, uitslag=None):
        balken = self.balken(uitslag)
        return M.balken_hoogte(balken) + 1 if balken else 0

    def hoogte(self, nagekeken=False):
        uitslag = nagekeken or None
        return self.boven_hoogte(uitslag) + len(self.regels(uitslag))  # meteen onder de lege rij na de vraag (0.48: plaats voor de uitleg)

    def knoppen(self):
        return [("↑↓", "kiezen", None), ("Enter", "ok", ENTER_TOETS), ("F1", "tip", HULP), ("Esc", "stoppen", ESC)]

    def teken(self, s, y, uitslag=None, hulp=False):
        if self.begin is None:
            self.begin = klok.nu()
        if self.balken(uitslag):
            M.teken_model(s, y, self.balken(uitslag), self.x0)
            y += self.boven_hoogte(uitslag)
        for i, (tekst, rol, actie) in enumerate(self.regels(uitslag)):
            s.put(y + i, self.x0, tekst, rol)
            if actie:
                s.zones.voeg(y + i, self.x0, 1, max(len(tekst), 4), actie)

    def toets(self, k):
        if isinstance(k, tuple):
            if k[0] == "optie" and 0 <= k[1] < len(self.m.opties):
                self.sel = k[1]
                return self.klaar()
            return None
        ch = teken_van(k)
        if k in (curses.KEY_UP, curses.KEY_DOWN):
            self.sel = (self.sel + (1 if k == curses.KEY_DOWN else -1)) % len(self.m.opties)
        elif ch and ch.lower() in self.letters():
            self.sel = self.letters().index(ch.lower())
            return self.klaar()
        elif k in ENTER:
            return self.klaar()
        return None

    def klaar(self):
        self.gekozen = self.sel
        optie = self.m.opties[self.sel]
        return f"{LETTERS[self.sel]}) {optie}", optie


class OrdenInvoer(_Object):
    """B2: getallen, woorden of zinnen in volgorde zetten. Je kiest ze in de juiste volgorde (1.76, zoals op de website): een klik
    (of spatie) zet een los stuk achteraan in de rij, nog eens haalt het er weer uit. Een stuk in de rij schuift een plaats op
    met de pijltjes ernaast (of de pijltjestoetsen). Enter = klaar, als alles in de rij staat.
    `items` = eerst de `gelegd` stukken van de rij, dan wat nog los is."""

    def __init__(self, v, o):
        super().__init__(v, o)
        self.items = list(self.m.items)
        self.cursor, self.gelegd = 0, 0  # gelegd = zoveel stukken staan al in de rij, vooraan
        self.kolom = getattr(self.m, "kolom", False)   # één stuk per rij (Zin bouwen, T7)
        self.hint = HINTS["orden_kolom" if self.kolom else "orden"]

    def vakken(self):
        """De vakjes: [(x, tekst)] vanaf x0, allemaal even breed (zo verschuift er niets bij het wisselen). Past het niet
        met randjes ("[ 1 205 ] < "), dan zonder randjes, en pas als laatste zonder lucht rond het teken."""
        toon = [leesbaar(t) for t in self.items]   # ASCII: sœur als soeur, vóór het meten (#177)
        lang = max(len(t) for t in toon)
        n = len(toon)
        for rand, tussen in ((True, f" {self.m.teken} "), (False, f" {self.m.teken} "), (False, self.m.teken)):
            b = lang + 2 if rand else lang
            breed = n * (b + 2 if rand else b) + (n - 1) * len(tussen)
            if breed <= self.breed_tekst():
                break
        uit, x = [], self.x0
        for t in toon:
            uit.append((x, f"[{t.center(b)}]" if rand else t.rjust(b)))
            x += len(uit[-1][1]) + len(tussen)
        return uit, tussen

    def hoogte(self, nagekeken=False):
        return len(self.items) + 2 if self.kolom else 4

    def knoppen(self):
        naar, schuif = ("↑↓", "←→") if self.kolom else ("←→", "↑↓")
        return [(naar, "naar", None), ("spatie", "kies", ord(" ")), (schuif, "verschuif", None),
                ("Enter", "klaar", ENTER_TOETS), ("F1", "tip", HULP), ("Esc", "stoppen", ESC)]

    def pijltjes(self, s, y, x, i, tekens):
        """De 2 pijltjes van een stuk in de rij: een plaats vroeger of later. Waar het niet verder kan, staat er niets."""
        for stap, kx, teken, kan in ((-1, x, tekens[0], i > 0), (1, x + 2, tekens[1], i < self.gelegd - 1)):
            if kan:
                s.put(y, kx, teken, "accent2")
                s.zones.voeg(y, kx, 1, 2, ("schuif", i, stap))

    def teken_kolom(self, s, y, bezig):
        """Eén stuk per rij: "1  [ de juf ]". Wat nog los is, staat eronder, zonder nummer en wat naar rechts.
        Na het nakijken ✔ of ✘ per rij, tegen de juiste volgorde; met toon_juist (T10) staan de rijen dan in de
        juiste volgorde (✔ = het kind had dat stuk op die plaats)."""
        juist = self.v.antwoord.split(f" {self.m.teken} ") if not bezig else []
        lang = min(max(len(leesbaar(t)) for t in self.items), self.breed_tekst() - 17)
        toon = juist if juist and getattr(self.m, "toon_juist", False) else self.items   # T10: de juiste volgorde
        for i, tekst in enumerate(toon):
            tekst = leesbaar(tekst)
            rij, x = y + 1 + i, self.x0 + 2
            rol = "bold" if bezig and i == self.cursor else ""
            los = bezig and i >= self.gelegd
            if not bezig:
                rol = "goed" if i < len(juist) and self.items[i] == juist[i] else "fout"
            s.put(rij, self.x0, "▸" if bezig and i == self.cursor else " ", "accent")
            kort = tekst if len(tekst) <= lang else tekst[:lang - 1].rstrip(" ,") + "…"   # pas als het echt niet past
            s.put(rij, x + 2 * los, f"{' ' if los else i + 1}  [ {kort.ljust(lang)} ]", rol)
            if bezig:
                s.zones.voeg(rij, self.x0, 1, lang + 11, ("item", i))
                if not los:
                    self.pijltjes(s, rij, self.x0 + lang + 12, i, "▲▼")
            else:
                s.put(rij, self.x0 + lang + 12, "✔" if rol == "goed" else "✘", rol)

    def teken(self, s, y, uitslag=None, hulp=False):
        bezig = uitslag is None
        if self.kolom:
            return self.teken_kolom(s, y, bezig)
        vakken, tussen = self.vakken()
        juist = self.v.antwoord.split(f" {self.m.teken} ") if not bezig else []
        for i, (x, tekst) in enumerate(vakken):
            gelegd = i < self.gelegd
            rij, rol = y + 2, "bold" if bezig and i == self.cursor else ""
            if bezig:
                rij = y + 1 if gelegd else y + 2   # wat los is, staat een rij lager
            else:
                rol = "goed" if i < len(juist) and self.items[i] == juist[i] else "fout"
            if i and (gelegd or not bezig):
                s.put(rij, x - len(tussen), tussen, "dim")
            s.put(rij, x, tekst, rol)
            midden = x + len(tekst) // 2
            if bezig:
                s.put(y + 3, midden, "▲" if i == self.cursor else " ", "dim")
                s.zones.voeg(y + 1, x, 3, len(tekst), ("item", i))
                if gelegd:
                    self.pijltjes(s, y + 2, midden - 1, i, "◂▸")
            elif rol == "fout":
                s.put(y + 3, midden, "✘", "fout")

    def toets(self, k):
        if isinstance(k, tuple):
            if k[0] == "item" and 0 <= k[1] < len(self.items):
                self.kies(k[1])
            elif k[0] == "schuif" and k[1] < self.gelegd:
                self.schuif(k[1], k[2])
            return None
        terug, verder, vroeger, later = ((curses.KEY_UP, curses.KEY_DOWN, curses.KEY_LEFT, curses.KEY_RIGHT) if self.kolom else
                                         (curses.KEY_LEFT, curses.KEY_RIGHT, curses.KEY_UP, curses.KEY_DOWN))
        if k in (terug, verder):
            self.cursor = min(len(self.items) - 1, max(0, self.cursor + (1 if k == verder else -1)))
        elif k in (vroeger, later):
            self.schuif(self.cursor, 1 if k == later else -1)
        elif k == ord(" "):
            self.kies(self.cursor)
        elif k in ENTER:
            if self.gelegd < len(self.items):
                self.melding, self.melding_rol = NOG_LOS, "accent"
                return None
            tekst = orden_tekst(self.items, self.m.teken)
            return tekst, tekst
        return None

    def werk(self):
        return list(self.items), self.gelegd

    def kies(self, i):
        """Een los stuk achteraan in de rij, of een stuk uit de rij weer los. De cursor gaat naar het eerste losse stuk."""
        self.melding = ""
        stuk = self.items.pop(i)
        if i < self.gelegd:
            self.gelegd -= 1
            self.items.append(stuk)
        else:
            self.items.insert(self.gelegd, stuk)
            self.gelegd += 1
        self.cursor = min(self.gelegd, len(self.items) - 1)

    def schuif(self, i, stap):
        """Een stuk in de rij een plaats vroeger (-1) of later (1)."""
        naar = i + stap
        if i < self.gelegd and 0 <= naar < self.gelegd:
            self.melding = ""
            self.items[i], self.items[naar] = self.items[naar], self.items[i]
            self.cursor = naar


INVOER = {"meerkeuze": MeerkeuzeInvoer, "orden": OrdenInvoer}
