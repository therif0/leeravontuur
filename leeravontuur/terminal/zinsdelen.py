"""De zinsontleder: een zin als woordblokjes, de zinsdelen aanduiden (Taal, docs/taal.md). Een invoer-object voor
terminal/oefenaar.py, zoals het vraagstuk (eigen_tekst, eigen_tip, extra, uitleg_na).

De vader (7/11):
- stap voor stap zoals op school (pv → o → lv → mv; op Makkelijk eerst in zinsdelen verdelen);
- **Tab** wisselt naar vrij kleuren (Makkelijk, Normaal); op Moeilijk is vrij kleuren meteen aan;
- een fout geeft een tip en een tweede kans; daarna het juiste antwoord met de uitleg.
Een zin met meer dan één pv (0.25.1, alleen op Moeilijk): altijd stap voor stap (Tab = vrij kleuren). Stap 1 = alle
persoonsvormen aanduiden (Spatie = aan of uit, Enter = klaar), daarna het onderwerp bij elke pv.
Een zin is juist als elk zinsdeel juist is (ook na de tweede kans; dan komt hij wel in de herhaalbak, zoals bij een
vraagstuk). Al het nakijken gebeurt in de kern (kern/taal/zinsontleding.py).
"""

import curses
import textwrap

from ..kern.taal import zinsontleding as Z
from .scherm import BACKSPACE, ENTER, ESC, HULP, teken_van
from .stappenhulp import StappenHulp

TAB = 9
RIJ = 6                # de zin: RIJ rijen onder de opdracht, op kolom x0 + 3 (2 spaties tussen de woorden)
OPDRACHT_BREED = 56    # tot rij 9 staat rechts het maatje
VERDELEN = "verdelen"
LETTERS = {"p": "pv", "o": "o", "g": "wwg", "n": "nwg", "l": "lv", "m": "mv", "b": "bwb"}
VRAAG = {"pv": "Zoek de persoonsvorm (pv).", "o": "Zoek het onderwerp (o).",
         "wwg": "Zoek het werkwoordelijk gezegde (wwg).", "nwg": "Zoek het naamwoordelijk gezegde (nwg).",
         "lv": "Is er een lijdend voorwerp (lv)?", "mv": "Is er een meewerkend voorwerp (mv)?",
         "bwb": "Is er een bijwoordelijke bepaling (bwb)?", VERDELEN: "Verdeel de zin in zinsdelen."}
KAN_GEEN = {"lv", "mv", "bwb"}  # die zitten niet in elke zin: N = er is er geen


def rol(label):
    return f"z_{Z.soort(label)}"


class ZinsdelenInvoer(StappenHulp):

    def __init__(self, v, o):
        self.v, self.o, self.zin = v, o, v.model
        self.gevraagd = ["pv", "o"] if self.zin.samengesteld else list(v.data.get("delen", ("pv", "o")))
        self.stappen = ([VERDELEN] if v.data.get("verdelen") else []) + Z.stappen(self.zin, self.gevraagd)
        self.stap_voor_stap = v.data.get("stap_voor_stap", True)
        self.vrij = not self.stap_voor_stap
        self.woorden = [i for i, w in enumerate(self.zin.woorden) if not w.leesteken]
        self.stap, self.cur, self.anker = 0, 0, 0
        self.gekozen = set()        # een zin met meer pv's: de woorden die het kind als pv aanduidde (posities)
        self.gevonden = {}          # label -> posities (of None: er is er geen), wat al nagekeken is
        self.markering = {}         # vrij kleuren: positie -> label
        self.grenzen = set()        # in zinsdelen verdelen: index k = een grens vóór self.woorden[k]
        self.verdeeld = False       # de stap "verdelen" is gedaan
        self.gat = 1                # in zinsdelen verdelen: de cursor staat op een gat tussen twee woorden
        self.pogingen, self.mislukt = {}, []
        self.vrij_poging = 0
        self.begin_hulp()
        self.eerste_fout, self.diagnose, self.fouten = None, None, 0
        self.melding, self.melding_rol = "", "fout"
        self.cursor_pos, self.extra, self.uitleg_na = None, None, []
        self.hint = ""
        if self.vrij and VERDELEN in self.stappen:
            self.stappen.remove(VERDELEN)

    # ---- wat er nu gevraagd wordt -------------------------------------------------------------------
    @property
    def label(self):
        return self.stappen[self.stap] if self.stap < len(self.stappen) else None

    @property
    def meer(self):
        """De stap "alle persoonsvormen" van een zin met meer dan één pv: Spatie duidt een woord aan (of wist het)."""
        return self.zin.samengesteld and self.label == "pv" and not self.vrij

    def vraag(self):
        if self.zin.samengesteld and self.label == "pv":
            return f"Zoek alle persoonsvormen ({len(Z.verwacht(self.zin, 'pv'))})."
        if Z.soort(self.label) != self.label:
            return f"Zoek het onderwerp bij ‘{Z._pv_van(self.zin, self.label)}’."
        return VRAAG[self.label]

    def groep(self):
        a, b = sorted((self.anker, self.cur))
        return tuple(self.woorden[a:b + 1])

    # ---- vorm ---------------------------------------------------------------------------------------
    def hoogte(self, nagekeken=False):
        return RIJ + 4 if nagekeken else RIJ + 9

    def knoppen(self):
        if self.label == VERDELEN:
            k = [("←→", "gat", None), ("Spatie", "grens", ord(" ")), ("Enter", "klaar", 10)]
        elif self.vrij:
            letters = " ".join(l.upper() for l, lab in LETTERS.items() if lab in self.gevraagd)
            k = [(letters, "kleur", None), ("Enter", "nakijken", 10)]
        elif self.meer:
            k = [("Spatie", "aanduiden", ord(" ")), ("Enter", "klaar", 10)]
        else:
            k = [("Spatie", "woord erbij", ord(" ")), ("Enter", "kies", 10)]
            if self.label in KAN_GEEN:
                k.append(("N", "geen", ord("n")))
        k.append(("F1", "tip", HULP))
        if self.stap_voor_stap and self.label != VERDELEN:
            k.append(("Tab", "stappen" if self.vrij else "vrij", TAB))
        return k + [("Esc", "stoppen", ESC)]

    # ---- tekenen ------------------------------------------------------------------------------------
    def teken(self, s, y, uitslag=None, hulp=False):
        self.cursor_pos = None
        if uitslag is None:
            self.teken_opdracht(s, y)
            self.teken_zin(s, y + RIJ, self.kleuren_nu(), bezig=True)
            self.teken_voortgang(s, y + RIJ + 4)
            for i, regel in enumerate(textwrap.wrap(self.tiptekst, 72)[:2]):
                s.put(y + RIJ + 6 + i, self.x0, regel, "accent")
            self.hint = self.hint_tekst()
        else:  # nagekeken: de juiste ontleding, in kleur
            s.put(y + RIJ - 2, self.x0, "Zo ontleed je deze zin:", "bold")  # onder het maatje (dat staat tot rij 9)
            self.teken_zin(s, y + RIJ, self.juiste_kleuren(), bezig=False)

    def juiste_kleuren(self):
        """positie -> label van de juiste ontleding (na het nakijken)."""
        juist = {}
        for label in self.stappen:
            if label != VERDELEN:
                for p in Z.verwacht(self.zin, label) or ():
                    juist.setdefault(p, label)
        return juist

    def teken_opdracht(self, s, y):
        if self.vrij:
            namen = " · ".join(f"{l.upper()} {LETTERS[l]}" for l in LETTERS if LETTERS[l] in self.gevraagd)
            s.put(y, self.x0, "Kleur alle persoonsvormen en hun onderwerp." if self.zin.samengesteld else
                  "Kleur de zinsdelen.", "bold")
            for i, regel in enumerate(textwrap.wrap(namen, OPDRACHT_BREED)[:2]):
                s.put(y + 1 + i, self.x0, regel, "dim")
        else:
            s.put(y, self.x0, f"Stap {self.stap + 1} van {len(self.stappen)}: {self.vraag()}", "bold")
            if self.label in KAN_GEEN:
                s.put(y + 1, self.x0, "Duid het aan, of druk N (er is er geen).", "dim")

    def kleuren_nu(self):
        """positie -> label van wat er nu gekleurd staat (nagekeken stappen, of wat het kind vrij kleurde)."""
        uit = {}
        for label, posities in self.gevonden.items():
            for p in posities or ():
                if label == "pv" or p not in uit:
                    uit[p] = label
        if self.vrij:
            uit.update(self.markering)
        elif self.meer:
            uit.update({p: "pv" for p in self.gekozen})
        return uit

    def plekken(self, x0, breed=None):
        """Waar elk woord staat: [(rij, kolom)], de rij in stappen van 3 (woorden, streep, afkorting). Met breed breekt
        de zin af (de schermen met vakken); een leesteken blijft tegen het woord ervoor."""
        x, rij, uit = x0, 0, []
        woorden = self.zin.woorden
        for i, w in enumerate(woorden):
            if w.leesteken and i:
                x -= 2  # een leesteken staat tegen het woord ervoor
            elif breed and x > x0:
                lang = len(w.tekst) + sum(len(n.tekst) for n in woorden[i + 1:i + 2] if n.leesteken)
                if x + lang > x0 + breed:
                    x, rij = x0, rij + 3
            uit.append((rij, x))
            x += len(w.tekst) + 2
        return uit

    def zin_hoogte(self, breed=None):
        return self.plekken(0, breed)[-1][0] + 3

    def teken_zin(self, s, y, kleuren, bezig, x0=None, breed=None):
        """De woorden (rij y), gemarkeerd als met een markeerstift in de kleur van het zinsdeel, met de afkorting
        eronder (y+2). Waar het kind staat (de groep die het kiest), staat een streep onder de woorden (y+1): zo lijkt
        de cursor niet op de gele pv. Met breed (de schermen met vakken) breekt de zin af, drie rijen per regel."""
        plekken = self.plekken(self.x0 + 3 if x0 is None else x0, breed)
        groep = set(self.groep()) if bezig and self.label != VERDELEN else set()
        n = len(self.zin.woorden)
        for i, w in enumerate(self.zin.woorden):
            r, x = plekken[i]
            s.put(y + r, x, w.tekst, rol(kleuren[i]) if i in kleuren else "bold" if i in groep else "")
            if i in groep:
                s.put(y + r + 1, x, "▀" * len(w.tekst), "accent")
                if i + 1 in groep and plekken[i + 1][0] == r:
                    s.put(y + r + 1, x + len(w.tekst), "▀▀", "accent")
            if bezig and not w.leesteken:
                s.zones.voeg(y + r, x, 1, len(w.tekst), ("woord", self.woorden.index(i)))
        # de markeerstift loopt door tussen de woorden van één zinsdeel (op dezelfde regel), de afkorting eronder
        i = 0
        while i < n:
            label = kleuren.get(i)
            if not label:
                i += 1
                continue
            j = i
            while j + 1 < n and kleuren.get(j + 1) == label and plekken[j + 1][0] == plekken[i][0] and not \
                    (Z.soort(label) == "pv" or kleuren.get(j) == "pv"):
                j += 1
            r = plekken[i][0]
            begin, eind = plekken[i][1], plekken[j][1] + len(self.zin.woorden[j].tekst)
            for k in range(i, j):
                s.put(y + r, plekken[k][1] + len(self.zin.woorden[k].tekst), "  ", rol(label))
            naam = Z.soort(label)
            s.put(y + r + 2, begin + max(0, (eind - begin - len(naam)) // 2), naam, rol(label))
            i = j + 1
        if bezig and self.label == VERDELEN:  # de grenzen tussen de woorden en de cursor op een gat
            for k in range(1, len(self.woorden)):
                r, x = plekken[self.woorden[k]]
                gx = x - 1
                teken = "|" if k in self.grenzen else " "
                s.put(y + r, gx, teken, "cursor" if k == self.gat else "accent")
                s.zones.voeg(y + r, gx - 1, 1, 2, ("gat", k))

    def teken_voortgang(self, s, y):
        if self.vrij or self.label == VERDELEN:
            return
        x = self.x0
        for label in self.stappen:
            if label == VERDELEN:
                continue
            if label in self.gevonden:
                posities = self.gevonden[label]
                tekst = Z.kort(self.zin, label, posities) if posities else "(geen)"
                stuk, r = f"{Z.soort(label)} {tekst}", rol(label)
            else:
                stuk, r = f"{Z.soort(label)} …", "dim"
            if x + len(stuk) > self.x0 + 74:
                break
            s.put(y, x, stuk, r)
            x += len(stuk) + 4

    # ---- de schermen met vakken (terminal/beta_taal.py) ----------------------------------------------------
    toon_stappen = True  # het vak Stappen staat er altijd

    def tab_tekst(self):
        """In de rand van Vraag (klikbaar = Tab), of niets als er niet gewisseld kan worden."""
        if self.stap_voor_stap and self.label != VERDELEN:
            return "Tab stappen" if self.vrij else "Tab vrij"
        return ""

    def na_regels(self, examen):
        """Na het nakijken, onder juist/fout in Vraag (boven de zin)."""
        return [] if examen else [("", ""), ("Zo ontleed je deze zin:", "bold")]

    def vak_hoogte(self, breed, uitslag=None, examen=False):
        return self.zin_hoogte(breed)

    def teken_vak(self, s, y, x, breed, uitslag=None, examen=False):
        """De zin in Vraag: tijdens de vraag wat er nu gekleurd is; nagekeken de juiste ontleding (een examen: zonder
        kleuren)."""
        if uitslag is None:
            self.teken_zin(s, y, self.kleuren_nu(), bezig=True, x0=x, breed=breed)
        else:
            self.teken_zin(s, y, {} if examen else self.juiste_kleuren(), bezig=False, x0=x, breed=breed)

    def opdracht_regels(self, breed):
        """De opdracht bovenaan het vak Vraag: [(tekst, rol)], gebroken op breed."""
        if self.vrij:
            namen = " · ".join(f"{l.upper()} {LETTERS[l]}" for l in LETTERS if LETTERS[l] in self.gevraagd)
            kop = "Kleur alle persoonsvormen en hun onderwerp." if self.zin.samengesteld else "Kleur de zinsdelen."
            return [(r, "bold") for r in textwrap.wrap(kop, breed)] + [(r, "dim") for r in textwrap.wrap(namen, breed)]
        uit = [(r, "bold") for r in textwrap.wrap(f"Stap {self.stap + 1} van {len(self.stappen)}: {self.vraag()}",
                                                  breed)]
        if self.label in KAN_GEEN:
            uit += [(r, "dim") for r in textwrap.wrap("Duid het aan, of druk N (er is er geen).", breed)]
        return uit

    def label_nu(self):
        """Waar de tips en de spiekbrief nu over gaan: de stap van nu (vrij kleuren: het eerste zinsdeel dat nog niet
        juist is, of None als alles juist is)."""
        if not self.vrij:
            return self.label
        uit = Z.nakijken_vrij(self.zin, self.gevraagd, self.markering)
        return next((l for l, (juist, _) in uit.items() if not juist), None)

    def tip_aantal(self):
        """Hoeveel tips de stap van nu heeft."""
        label = self.label_nu()
        if label is None:
            return 1
        return len(Z.TIP_VERDELEN if label == VERDELEN else Z.tips(self.zin, label))

    def spiek_kop(self):
        """Het kopje van de spiekbrief bij de stap van nu (zoals volgende_tip het na de laatste tip zet)."""
        kop = "twee" if self.zin.samengesteld else self.label_nu()
        return Z.SPIEK_KOP.get(kop, Z.SPIEK_KOP["pv"])

    stappen_breed = None  # de maat van het vak Stappen (gezet door het scherm): de tekst van een zinsdeel breekt af,
    stappen_hoog = None   # tenzij het dan niet meer past (dan één regel, met … op het einde)

    def stappen_regels(self, uitslag=None, examen=False):
        """Het vak Stappen: per stap (tekst, rol, klik): ✔ gevonden (met wat het is), ✘ niet gevonden (de uitleg kwam),
        ▸ nu. Vrij kleuren: de letters in de kleur van hun zinsdeel; na het nakijken ✔ of ✘ per zinsdeel."""
        if self.vrij and uitslag is None:
            return [("vrij kleuren", "dim", TAB if self.stap_voor_stap else None)] + [
                (f"{l.upper()}  {LETTERS[l]}", rol(LETTERS[l]), None) for l in LETTERS if LETTERS[l] in self.gevraagd]
        kop, lang, kort = [], [], []  # per stap: de kopregel, de regels eronder (afgebroken) en één korte regel
        for nr, label in enumerate(self.stappen, 1):
            naam = "verdelen" if label == VERDELEN else Z.soort(label)
            klaar = self.verdeeld if label == VERDELEN else label in self.gevonden
            if examen and (klaar or uitslag is not None):
                teken, r = "·", ""
            elif label in self.mislukt:
                teken, r = "✘", "fout"
            elif klaar:
                teken, r = "✔", "goed"
            elif uitslag is None and label == self.label:
                teken, r = "▸", "bold"
            else:
                teken, r = " ", "dim"
            kop.append((f"{teken} {nr}  {naam}", r, None))
            onder = []
            if naam != label and label != VERDELEN:  # een zin met twee pv's: bij welke pv dit onderwerp hoort
                onder.append((Z.naam_van_stap(self.zin, label)[len(naam) + 1:], "dim"))
            if label != VERDELEN and klaar and not examen:
                posities = self.gevonden.get(label)
                onder.append((Z.kort(self.zin, label, posities), rol(label)) if posities else ("(geen)", "dim"))
            breed = (self.stappen_breed or 99) - 5
            lang.append([(f"     {stuk}", ro, None) for tekst, ro in onder for stuk in textwrap.wrap(tekst, breed)])
            kort.append([(f"     {t if len(t) <= breed else t[:breed - 1] + '…'}", ro, None)
                         for t, ro in onder[-1:]])
        rijen = lang if not self.stappen_hoog or sum(1 + len(x) for x in lang) <= self.stappen_hoog else kort
        return [regel for k, rest in zip(kop, rijen) for regel in (k, *rest)]

    def hint_tekst(self):
        if self.label == VERDELEN:
            return "←→ naar een plek tussen twee woorden · Spatie: een grens |"
        if self.vrij:
            return "←→ woord · Spatie: woord erbij · letter: kleur · Backspace: wis"
        if self.meer:
            return "←→ woord · Spatie: aanduiden of wissen · Enter: klaar"
        naam = Z.soort(self.label)
        return f"←→ woord, Spatie = het volgende woord erbij, Enter = dit is {Z.LIDWOORD[naam]} {naam}."

    # ---- toetsen ------------------------------------------------------------------------------------
    def toets(self, k):
        if isinstance(k, tuple):
            return self.klik(k)
        if k == HULP:
            self.volgende_tip()
            return None
        if k == TAB:
            if self.stap_voor_stap and self.label != VERDELEN:
                self.wissel()
            return None
        if self.label == VERDELEN:
            return self.toets_verdelen(k)
        if self.meer:
            return self.toets_meer(k)
        n = len(self.woorden)
        sleft, sright = getattr(curses, "KEY_SLEFT", -1), getattr(curses, "KEY_SRIGHT", -1)
        if k == curses.KEY_LEFT:
            self.cur = self.anker = max(0, self.cur - 1)
        elif k == curses.KEY_RIGHT:
            self.cur = self.anker = min(n - 1, self.cur + 1)
        elif k == sright or k == ord(" "):
            self.cur = min(n - 1, self.cur + 1)
        elif k == sleft:
            self.cur = max(0, self.cur - 1)
        elif k in BACKSPACE or k == curses.KEY_DC:
            if self.vrij:
                for p in self.groep():
                    self.markering.pop(p, None)
            elif self.cur != self.anker:
                self.cur += 1 if self.cur < self.anker else -1
        elif k in ENTER:
            return self.nakijken_vrij() if self.vrij else self.kies(self.groep())
        else:
            ch = (teken_van(k) or "").lower()
            if not self.vrij and ch == "n" and self.label in KAN_GEEN:
                return self.kies(None)
            if self.vrij and ch in LETTERS:
                self.kleur(LETTERS[ch])
            return None
        self.melding = ""
        return None

    def toets_meer(self, k):
        """Alle persoonsvormen van een zin met meer pv's: ←→ = woord, Spatie = aanduiden of wissen, Enter = klaar."""
        n = len(self.woorden)
        if k == curses.KEY_LEFT:
            self.cur = self.anker = max(0, self.cur - 1)
        elif k == curses.KEY_RIGHT:
            self.cur = self.anker = min(n - 1, self.cur + 1)
        elif k == ord(" "):
            self.gekozen ^= {self.woorden[self.cur]}
        elif k in BACKSPACE or k == curses.KEY_DC:
            self.gekozen.discard(self.woorden[self.cur])
        elif k in ENTER:
            if not self.gekozen:
                self.melding, self.melding_rol = "Duid eerst elke persoonsvorm aan met Spatie.", "accent"
                return None
            return self.kies(tuple(sorted(self.gekozen)))
        else:
            return None
        self.melding = ""
        return None

    def klik(self, k):
        if k[0] == "gat" and self.label == VERDELEN:
            self.gat = k[1]
            self.grenzen ^= {k[1]}
        elif k[0] == "woord" and self.meer:  # een klik = dat woord aanduiden of wissen (zoals Spatie)
            self.cur = self.anker = k[1]
            self.gekozen ^= {self.woorden[k[1]]}
            self.melding = ""
        elif k[0] == "woord" and self.label != VERDELEN:
            a, b = sorted((self.anker, self.cur))
            if k[1] == b + 1 or k[1] == a - 1:  # een woord ernaast: de groep groter (slepen kan niet)
                self.cur = k[1]
                self.anker = a if k[1] > b else b
            else:
                self.cur = self.anker = k[1]
        return None

    def wissel(self):
        """Tab: van stap voor stap naar vrij kleuren en terug. Wat al juist gevonden was, blijft staan."""
        if not self.vrij:
            self.markering = {p: Z.soort(l) for p, l in self.kleuren_nu().items()}
        else:
            self.markering = {}
            klaar = set(self.gevonden) | ({VERDELEN} if self.verdeeld else set())
            self.stap = next((i for i, l in enumerate(self.stappen) if l not in klaar), len(self.stappen))
        self.vrij = not self.vrij
        self.melding = ""

    # ---- stap voor stap -----------------------------------------------------------------------------
    def kies(self, keuze):
        label = self.label
        if Z.nakijken(self.zin, label, keuze):
            self.gevonden[label] = Z.verwacht(self.zin, label)
            tekst = Z.kort(self.zin, label, keuze) if keuze else "er is er geen"
            self.melding, self.melding_rol = f"✔ {Z.naam_van_stap(self.zin, label)}: {tekst}.", "goed"
            return self.volgende()
        d = Z.diagnose(self.zin, label, keuze)
        self.fout(label, d)
        if self.pogingen.get(label, 0) == 1 and self.tweede_kans:
            self.melding = "✘ " + (d[1] if d else "Nog niet juist. Probeer nog eens (F1 = tip).")
            self.melding_rol = "fout"
            return None
        self.mislukt.append(label)
        self.gevonden[label] = Z.verwacht(self.zin, label)
        self.melding, self.melding_rol = "✘ " + Z.uitleg(self.zin, label), "fout"
        return self.volgende()

    def fout(self, label, d):
        self.pogingen[label] = self.pogingen.get(label, 0) + 1
        if self.eerste_fout is None:
            self.eerste_fout = Z.soort(label)
        if self.diagnose is None and d:
            self.diagnose = d

    def volgende(self):
        self.stap += 1
        self.tip_nr, self.tiptekst = 0, ""
        self.cur = self.anker = 0
        self.gekozen = set()
        if self.stap < len(self.stappen):
            return None
        return self.klaar()

    # ---- in zinsdelen verdelen ------------------------------------------------------------------------
    def toets_verdelen(self, k):
        n = len(self.woorden)
        if k == curses.KEY_LEFT:
            self.gat = max(1, self.gat - 1)
        elif k == curses.KEY_RIGHT:
            self.gat = min(n - 1, self.gat + 1)
        elif k == ord(" "):
            self.grenzen ^= {self.gat}
        elif k in ENTER:
            grenzen = [0, *sorted(self.grenzen), n]
            stukken = [tuple(self.woorden[a:b]) for a, b in zip(grenzen, grenzen[1:])]
            juist, fout = Z.nakijken_verdeling(self.zin, stukken)
            if juist:
                self.verdeeld = True
                self.melding, self.melding_rol = "✔ Zo is de zin goed verdeeld.", "goed"
                return self.volgende()
            self.fout(VERDELEN, None)
            if self.pogingen[VERDELEN] == 1 and self.tweede_kans:
                stuk = " ".join(self.zin.woorden[p].tekst for p in fout[0]) if fout else ""
                self.melding = (f"✘ Kijk nog eens naar ‘{stuk}’: is dat één zinsdeel?" if stuk else
                                "✘ Nog niet juist: er ontbreekt een grens.")
                return None
            self.mislukt.append(VERDELEN)
            self.verdeeld = True
            juist_stukken = Z.verdeling(self.zin)
            self.melding = "✘ Zo is het juist: " + " | ".join(" ".join(self.zin.woorden[p].tekst for p in st)
                                                            for st in juist_stukken)
            return self.volgende()
        return None

    # ---- vrij kleuren ---------------------------------------------------------------------------------
    def kleur(self, label):
        if label not in self.gevraagd:
            self.melding = "Dat zinsdeel vraagt deze oefening niet."
            return
        groep = self.groep()
        if label == "pv" and len(groep) > 1:
            self.melding = "De persoonsvorm is één woord."
            return
        for p in groep:
            self.markering[p] = label
        self.melding = ""

    def nakijken_vrij(self):
        uit = Z.nakijken_vrij(self.zin, self.gevraagd, self.markering)
        fout = [l for l, (juist, _) in uit.items() if not juist]
        if not fout:
            self.gevonden.update({l: Z.verwacht(self.zin, l) for l in uit})
            return self.klaar()
        self.vrij_poging += 1
        for l in fout:
            self.fout(l, uit[l][1])
        if self.vrij_poging == 1 and self.tweede_kans:
            namen = ", ".join(dict.fromkeys(Z.soort(l) for l in fout))
            self.melding = f"✘ Nog niet alles juist: kijk nog eens naar {namen} (F1 = tip)."
            self.melding_rol = "fout"
            return None
        self.mislukt += [l for l in fout if l not in self.mislukt]
        self.gevonden.update({l: Z.verwacht(self.zin, l) for l in uit})
        return self.klaar()

    # ---- tips ---------------------------------------------------------------------------------------
    def volgende_tip(self):
        label = self.label
        if self.vrij:  # de tip bij het eerste zinsdeel dat nog niet juist gekleurd is
            uit = Z.nakijken_vrij(self.zin, self.gevraagd, self.markering)
            label = next((l for l, (juist, _) in uit.items() if not juist), None)
            if label is None:
                self.tiptekst = "Alles ziet er juist uit. Druk Enter om na te kijken."
                return
        tips = Z.TIP_VERDELEN if label == VERDELEN else Z.tips(self.zin, label)
        kop = "twee" if self.zin.samengesteld else label
        self.geef_tip(tips, Z.SPIEK_KOP.get(kop, Z.SPIEK_KOP["pv"]))

    # ---- klaar --------------------------------------------------------------------------------------
    def klaar(self):
        juist = not self.mislukt
        def namen(labels):
            return ", ".join(dict.fromkeys(Z.soort(l) for l in labels))
        self.extra = {"zinsdelen": 1, "tips": self.tips, "eerste_fout": self.eerste_fout,
                      "mislukt": list(dict.fromkeys(Z.soort(l) for l in self.mislukt)), "vrij": self.vrij}
        if juist and self.eerste_fout is None:
            kop = ["Elk zinsdeel juist, meteen!"]
        elif juist:
            kop = [f"Juist, met een tweede kans bij: {namen(self.pogingen)}."]
        else:
            kop = [f"Niet gevonden: {namen(self.mislukt)}. Lees de uitleg."]
        stappen = [l for l in self.stappen if l != VERDELEN]
        self.uitleg_na = kop + [("✘ " if l in self.mislukt else "✔ ") + Z.uitleg(self.zin, l) for l in stappen]
        antwoord = "juist" if juist else "fout"
        return antwoord, antwoord
