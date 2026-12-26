"""Spelling in stappen (Taal › Spelling, T2 0.56.0): de foutenjager en het splitsen in lettergrepen. Een
invoer-object voor de schermen met vakken (terminal/taalvakken.py), zoals de werkwoordmachine (terminal/werkwoord.py).

- De foutenjager (de ontwikkelaar 9/12, vraag 4): een zin met één fout geschreven woord. Stap 1: wijs het woord aan (←→ en
  Enter, of een klik). Stap 2: typ het juist.
- Open en gesloten lettergreep op Makkelijk en Normaal (vraag 6): stap 1 = hoe splits je, lange of korte klank (een
  cijfer, ↑↓ en Enter, of een klik); stap 2 = de letters op de plaats van _ typen.
- d/t, b/p, ch/g aan het eind op Makkelijk en Normaal (T3, vraag 7): stap 1 = maak het woord langer (twee …, een …,
  wij …: typen); stap 2 = de letters op de plaats van _ typen.
- Hoofdletters en leestekens (T4, de ontwikkelaar 12/12): de zin staat in kleine letters; duid de woorden aan die een
  hoofdletter krijgen (←→ en Spatie, of een klik = aan/uit; Enter = klaar). De foutenjager daar is één stap: wijs het
  woord aan met een hoofdletter te veel of te weinig.
- De -e en de -s (Frans, 1.14.0): hetzelfde aanduiden, voor de markeerders van het vrouwelijk en het meervoud.
- Het taaldossier (1.18): hetzelfde aanduiden, voor het onderwerp, de persoonsvorm of de bijvoeglijke naamwoorden.
- Tab = meteen typen (en terug). Per stap één tweede kans, daarna de uitleg en de volgende stap.
De stappen, het nakijken en de denkfouten komen uit de kern, van het onderwerp zelf (stappen, diagnose_stap,
juiste_zin, gemerkt; kern/taal/spelling.py en kern/frans/markeerders.py).
"""

import curses
import textwrap

from ..kern.frans import taalniveau as FT
from ..kern.taal import spelling as S
from ..kern.taal.zinnen import LT
from ..kern.werkwijze import HINTS
from .kiesrij import gekozen, kiesrij
from .scherm import BACKSPACE, ENTER, HULP, TAB, teken_van
from .stappenhulp import SPATIE, StapVoorStap

MAX_WOORD = 20         # zoveel letters kan je typen (zoals het gewone vak, VAK["spelling"])

# hoe een stap heet in het vak Stappen
STAP_NAAM = {"woord": "fout woord", "splits": "splitsen", "verleng": "verlengen", "vorm": "schrijven",
             "hoofdletters": "hoofdletters", "markeerders": "markeerders",
             "o": "onderwerp", "pv": "persoonsvorm", "bn": "bijvoeglijk nw"}
# hoe een stap heet in "Juist, met een tweede kans bij: …"
NAAM = {"woord": "het foute woord", "splits": "het splitsen", "verleng": "het verlengen", "vorm": "het woord",
        "hoofdletters": "de hoofdletters", "markeerders": "de markeerders",
        "o": "het onderwerp", "pv": "de persoonsvorm", "bn": "de bijvoeglijke naamwoorden"}
NAAM_FR = {"markeerders": "les marqueurs"}


class SpellingInvoer(StapVoorStap):

    def __init__(self, v, o):
        self.v, self.o, self.zin = v, o, v.model
        self.foutenjager = v.data.get("vorm") == "foutenjager"
        self.alleen_zin = o.alleen_zin                            # één stap: woorden aanwijzen in de zin
        self.met_zin = self.foutenjager or self.alleen_zin
        self.gemerkt = set()                                      # de aangeduide woorden
        self.alle = o.stappen(v)
        self.kan_wisselen = len(self.alle) > 1
        self.direct = False
        self.stappen = self.alle
        self.stap, self.keuze, self.buf = 0, 0, ""
        self.plekken = [i for i, w in enumerate(self.zin.woorden) if w.soort != LT] if self.met_zin else []
        if self.plekken:
            self.keuze = self.plekken[0]
        self.gedaan, self.pogingen, self.mislukt = {}, {}, []
        self.begin_hulp()
        self.eerste_fout, self.diagnose, self.fouten = None, None, 0
        self.melding, self.melding_rol = "", "fout"
        self.cursor_pos, self.extra, self.uitleg_na = None, None, []
        self.hint = ""
        self.getypt = ""

    def werk(self):
        return set(self.gemerkt) if self.nu.soort == "woorden" else None

    def opdracht_regels(self, breed):
        stap = self.nu
        vraag = FT.in_taal(self.v, stap.vraag, stap.vraag_fr)
        kop = vraag if len(self.stappen) == 1 else f"Stap {self.stap + 1} van {len(self.stappen)}: {vraag}"
        uit = [(r, "bold") for r in textwrap.wrap(kop, breed)]
        if stap.sub and not self.foutenjager and stap.soort != "woorden":
            uit += [(r, "dim") for r in textwrap.wrap(stap.sub, breed)]
        return uit

    def hint_tekst(self):
        return {"keuze": "↑↓ of het cijfer, Enter = kies", "woord": "←→ woord, Enter = dit woord is fout",
                "woorden": "←→ woord, Spatie of klik = aan/uit, Enter = klaar"
                }.get(self.nu.soort, HINTS["typ_woord"] if self.foutenjager or self.nu.naam == "verleng"
                      else "Typ de letters, Enter = klaar")

    def juist_getypt(self):
        return bool(self.getypt) and self.o.nakijken(self.v, self.getypt)

    def na_regels(self, examen):
        if self.alleen_zin:
            return [] if examen else [("", ""), (FT.toon(self.o.na_kop, self.v), "bold")]
        uit = [(f"Jij schreef: ‘{self.getypt}’", "")] if self.getypt and (examen or not self.juist_getypt()) else []
        if not examen:
            uit += [("", ""), (self.o.na_kop, "bold")]
        return uit

    def teken_vak(self, s, y, x, breed, uitslag=None, examen=False):
        """Het werk in Vraag: de zin (foutenjager) of de keuzes en het woord met het gat. Nagekeken: de zin of het
        woord zoals het hoort. Geeft het aantal rijen; met s = None wordt er alleen gemeten."""
        y0 = y
        if uitslag is not None:
            if examen:
                return 0
            if self.met_zin:
                return self.leg_zin(s, y, x, breed, juist=True)
            if s:
                s.put(y, x, self.juist_met_hulp(self.o.w(self.v))[:breed], "goed")
            return 1
        stap = self.nu
        if self.met_zin:
            y += self.leg_zin(s, y, x, breed)
        if stap.soort == "keuze":
            y += 1 if y > y0 else 0
            for i, tekst in enumerate(stap.opties):
                regel = f" {i + 1}  {tekst} "
                if s:
                    s.put(y, x, regel[:breed], "cursor" if i == self.keuze else "")
                    s.zones.voeg(y, x, 1, min(len(regel), breed), ("optie", i))
                y += 1
        elif stap.soort == "typ":
            y += 1 if y > y0 else 0
            voor = f"{self.v.data.get('fout', '')} →" if self.foutenjager else stap.voor
            if s:
                s.put(y, x, voor[:breed], "bold")
                tx = x + len(voor) + 1
                s.tekstvak(y, tx, self.buf, min(MAX_WOORD, max(4, breed - len(voor) - 3)), "veld")
                self.cursor_pos = (y, tx + 1 + len(self.buf))
            y += 1
            if stap.keuzes:
                y = kiesrij(s, y + 1, x, breed, stap.keuzes, self.keuze_nr)
        return y - y0

    @property
    def keuze_nr(self):
        """Het hoeveelste antwoord van de kiesrij er in het vakje staat, of None."""
        getypt = S.normaal(self.buf)
        return next((i for i, keuze in enumerate(self.nu.keuzes) if S.normaal(keuze) == getypt), None)

    @staticmethod
    def juist_met_hulp(w):
        """Na het nakijken: het woord, met de lettergrepen (bo-men) of het langere woord (twee honden)."""
        if w.get("lettergrepen"):
            return f"{S.juist(w)}  ({w['lettergrepen']})"
        if w.get("verlengd"):
            return f"{S.juist(w)}  ({w['lang']} {w['verlengd']})"
        return S.juist(w)

    def leg_zin(self, s, y, x, breed, juist=False):
        """De zin woord per woord (een lange zin breekt af). Bij het aanwijzen: elk woord klikbaar, het gekozen woord
        met een streep eronder; daarna staat het foute woord in de kleur van fout. Geeft het aantal rijen."""
        zoeken = not juist and self.nu.soort in ("woord", "woorden")
        plek = self.v.data.get("plek")
        zoals_het_hoort = self.o.juiste_zin(self.v) if juist else None
        cx, rij, stap = x, 0, 2 if zoeken else 1
        for i, wd in enumerate(self.zin.woorden):
            t, veranderd = zoals_het_hoort[i] if juist else (wd.tekst, False)
            if i in self.gemerkt and not juist:
                t = self.o.gemerkt(t)
            lt = wd.soort == LT
            spatie = 0 if lt or cx == x else 1
            if cx > x and cx + spatie + len(t) > x + breed:
                cx, rij, spatie = x, rij + stap, 0
            cx += spatie
            if veranderd:
                rol = "goed"
            elif not juist and i == plek and "woord" in self.gedaan:
                rol = "fout"
            elif i in self.gemerkt and not juist:
                rol = "accent"
            elif zoeken and i == self.keuze:
                rol = "bold"
            else:
                rol = ""
            if s:
                s.put(y + rij, cx, t[:breed], rol)
                if zoeken and not lt:
                    s.zones.voeg(y + rij, cx, 1, len(t), ("woord", i))
                    # ▀ = hier sta je, ─ = aangeduid, █ = allebei (dus nooit alleen met een kleur)
                    streep = {(True, False): "▀", (False, True): "─", (True, True): "█"}.get(
                        (i == self.keuze, i in self.gemerkt))
                    if streep:
                        s.put(y + rij + 1, cx, streep * len(t), "accent")
            cx += len(t)
        return rij + stap

    def stappen_regels(self, uitslag=None, examen=False):
        """Het vak Stappen: ✔ gedaan (met het antwoord eronder), ✘ niet gevonden, ▸ nu."""
        nagekeken = uitslag is not None
        uit = []
        breed = (self.stappen_breed or 99) - 5
        for nr, st in enumerate(self.stappen, 1):
            vorm = st.naam == "vorm"
            klaar = st.naam in self.gedaan or (vorm and nagekeken)
            if examen and klaar:
                teken, r = "·", ""
            elif st.naam in self.mislukt or (vorm and nagekeken and not self.juist_getypt()):
                teken, r = "✘", "fout"
            elif klaar:
                teken, r = "✔", "goed"
            elif not nagekeken and nr - 1 == self.stap:
                teken, r = "▸", "bold"
            else:
                teken, r = " ", "dim"
            uit.append((f"{teken} {nr}  {STAP_NAAM.get(st.naam, st.naam)}", r, None))
            tekst = (S.juist(self.o.w(self.v)) if vorm else self.gedaan.get(st.naam, "")) \
                if klaar and not examen else ""
            if tekst:
                uit.append((f"     {tekst if len(tekst) <= breed else tekst[:breed - 1] + '…'}", "", None))
        return uit

    # ---- toetsen ------------------------------------------------------------------------------------
    def toets(self, k):
        stap = self.nu
        if stap.soort == "typ" and (keuze := gekozen(k, stap.keuzes, self.keuze_nr)) is not None:
            self.buf, self.melding = keuze, ""
            return None
        if isinstance(k, tuple) and k[0] != "teken":
            if k[0] == "optie" and stap.soort == "keuze" and k[1] < len(stap.opties):
                self.keuze = k[1]
                return self.kies(k[1])
            if k[0] == "woord" and stap.soort == "woord" and k[1] in self.plekken:
                self.keuze = k[1]
                return self.kies(k[1])
            if k[0] == "woord" and stap.soort == "woorden" and k[1] in self.plekken:
                self.keuze = k[1]
                self.gemerkt ^= {k[1]}
                self.melding = ""
            return None
        if k == SPATIE and stap.soort == "woorden":
            if self.keuze in self.plekken:
                self.gemerkt ^= {self.keuze}
            self.melding = ""
            return None
        if k == HULP:
            self.geef_tip(self.nu.tips, self.nu.kop)
            return None
        if k == TAB:
            if self.kan_wisselen:
                self.wissel()
            return None
        if stap.soort in ("woord", "woorden"):
            i = self.plekken.index(self.keuze) if self.keuze in self.plekken else 0
            if k == curses.KEY_LEFT:
                self.keuze = self.plekken[max(0, i - 1)]
            elif k == curses.KEY_RIGHT:
                self.keuze = self.plekken[min(len(self.plekken) - 1, i + 1)]
            elif k in ENTER:
                return self.kies(S.hl_antwoord(self.gemerkt) if stap.soort == "woorden" else self.keuze)
            else:
                return None
            self.melding = ""
            return None
        if stap.soort == "keuze":
            n = len(stap.opties)
            if k in (curses.KEY_UP, curses.KEY_LEFT):
                self.keuze = (self.keuze - 1) % n
            elif k in (curses.KEY_DOWN, curses.KEY_RIGHT):
                self.keuze = (self.keuze + 1) % n
            elif k in ENTER:
                return self.kies(self.keuze)
            else:
                ch = teken_van(k) or ""
                if ch.isdigit() and 1 <= int(ch) <= n:
                    self.keuze = int(ch) - 1
                    return self.kies(self.keuze)
                return None
            self.melding = ""
            return None
        # typen
        if k in ENTER:
            if not self.buf.strip():
                self.melding, self.melding_rol = "Typ eerst het woord." if self.foutenjager or self.nu.naam == "verleng" else \
                    "Typ eerst de letters.", "accent"
                return None
            return self.kies(self.buf.strip())
        if k in BACKSPACE or k == curses.KEY_DC:
            self.buf = self.buf[:-1]
        else:
            ch = teken_van(k)
            if ch is None or not (ch.isalpha() or ch in "'’-.") or len(self.buf) >= MAX_WOORD:
                return None
            self.buf += ch
        self.melding = ""
        return None

    def wissel(self):
        """Tab: van de stappen naar meteen typen en terug. Wat al gevonden was, blijft staan."""
        self.direct = not self.direct
        if self.direct:
            self.stappen, self.stap = self.o.stappen(self.v, direct=True), 0
        else:
            self.stappen = self.alle
            self.stap = next((i for i, st in enumerate(self.alle) if st.naam not in self.gedaan), len(self.alle) - 1)
        if self.nu.naam != "vorm":
            self.buf = ""
        self.keuze = self.plekken[0] if self.nu.soort == "woord" and self.plekken else 0
        self.melding = ""
        self.tip_nr, self.tiptekst, self.tip_getoond = 0, "", 0

    # ---- een stap nakijken --------------------------------------------------------------------------
    def kies(self, antwoord):
        stap = self.nu
        laatste = stap.naam == "vorm" or self.alleen_zin
        if S.nakijken_stap(stap, antwoord):
            if laatste:
                return self.klaar(str(antwoord))
            self.gedaan[stap.naam] = S.kort(stap, self.v)
            self.melding, self.melding_rol = "✔ " + stap.uitleg, "goed"
            return self.volgende()
        d = self.o.diagnose_stap(self.v, stap, antwoord)
        self.pogingen[stap.naam] = self.pogingen.get(stap.naam, 0) + 1
        if self.eerste_fout is None:
            self.eerste_fout = stap.naam
        if self.diagnose is None and d:
            self.diagnose = d
        if self.pogingen[stap.naam] == 1 and self.tweede_kans:
            self.melding = "✘ " + (d[1] if d else "Nog niet juist. Probeer nog eens (F1 = tip).")
            self.melding_rol = "fout"
            return None
        if laatste:
            return self.klaar(str(antwoord))
        self.mislukt.append(stap.naam)
        self.gedaan[stap.naam] = S.kort(stap, self.v)
        self.melding, self.melding_rol = "✘ " + stap.uitleg, "fout"
        return self.volgende()

    def volgende(self):
        self.stap += 1
        self.buf = ""
        self.keuze = 0
        self.tip_nr, self.tiptekst, self.tip_getoond = 0, "", 0
        return None

    # ---- klaar --------------------------------------------------------------------------------------
    def klaar(self, getypt):
        self.getypt = S.normaal(getypt)
        juist = self.o.nakijken(self.v, self.getypt)
        namen = ", ".join(dict.fromkeys(NAAM.get(n, n) for n in self.pogingen))
        self.extra = {"spelling": 1, "tips": self.tips, "eerste_fout": self.eerste_fout,
                      "mislukt": list(self.mislukt), "direct": self.direct}
        if juist and self.eerste_fout is None:
            kop = "Meteen juist!"
        elif juist:
            fr = ", ".join(dict.fromkeys(NAAM_FR[n] for n in self.pogingen if n in NAAM_FR))
            kop = FT.tweetalig(f"Juist, met een tweede kans bij: {namen}.",
                               f"Juste, avec une deuxième chance pour: {fr}." if fr else "")
        else:
            kop = self.o.na_kop
        self.uitleg_na = [kop, *self.o.uitleg(self.v)]
        return self.o.gegeven_tekst(self.v, self.getypt), self.getypt   # (wat bewaard wordt, wat nagekeken wordt)
