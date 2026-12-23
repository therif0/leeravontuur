"""Woordsoorten aanduiden: een zin als woordblokjes, elk woord zijn woordsoort (Taal T1, werk/taal/README.md). Een
invoer-object voor de Oefenaar in vakken (terminal/taalvakken.py), zoals de zinsontleder (terminal/zinsdelen.py).

- **Stap voor stap** (Makkelijk, Normaal): "Duid alle zelfstandige naamwoorden aan": ←→ = woord, Spatie (of een
  klik) = aan of uit, Enter = klaar (ook als er geen zijn). Dan lidw, bn, ww; daarna **de rest**: de woorden die
  overblijven krijgen een cijfer (5 telw, 6 vz …).
- **Vrij kleuren** (Tab; op Moeilijk meteen): elk woord een cijfer (1 zn · 2 lidw · … · 9 vnw). Een klik op een
  woordsoort in het vak Stappen doet hetzelfde als het cijfer.
- Een woord van een soort die de oefening niet vraagt, staat er al gekleurd (en kan je niet kiezen).
- Een fout geeft een tip en een tweede kans; daarna het juiste antwoord met de uitleg.
Elk woord staat in een vak van minstens 4 tekens breed, zodat de afkorting eronder (lidw, bijw) nooit tegen die van
het volgende woord plakt; alle woorden even ruim, zodat de plaats niets verraadt. Al het nakijken gebeurt in de kern
(kern/taal/woordsoorten.py).
"""

import curses
import textwrap

from ..kern.taal import woordsoorten as W
from ..kern.werkwijze import KLEUR_EERST, zonder_nakijken
from .scherm import BACKSPACE, ENTER, ENTER_TOETS, ESC, HULP, TAB, teken_van
from .stappenhulp import StappenHulp

CEL = 4  # zo breed is een woord minstens (de langste afkorting: lidw, telw, bijw)


def rol(soort):
    return f"w_{soort}"


class WoordsoortenInvoer(StappenHulp):
    toon_stappen = True

    def __init__(self, v, o):
        self.v, self.o, self.zin = v, o, v.model
        self.soorten = [s for s in W.SOORTEN if s in v.data.get("soorten", W.SOORTEN)]
        self.stappen = W.stappen(self.zin, self.soorten)
        self.stap_voor_stap = v.data.get("stap_voor_stap", True)
        self.vrij = not self.stap_voor_stap
        self.gegeven = W.gegeven(self.zin, self.soorten)
        self.stap, self.cur = 0, 0
        self.gekozen = set()   # stap voor stap (een soort): de woorden die het kind aanduidde
        self.gevonden = {}     # stap -> posities (een soort) of {positie: soort} (de rest), al nagekeken
        self.markering = {}    # de rest en vrij kleuren: positie -> soort
        self.pogingen, self.mislukt = {}, []
        self.vrij_poging = 0
        self.vrij_klaar = False
        self.begin_hulp()
        self.eerste_fout, self.diagnose, self.fouten = None, None, 0
        self.melding, self.melding_rol = "", "fout"
        self.cursor_pos, self.extra, self.uitleg_na = None, None, []
        self.hint = ""

    def zet_stil(self):
        """Een toets: meteen elk woord zijn soort; stap voor stap zegt het object bij elke stap of ze juist is."""
        super().zet_stil()
        self.stap_voor_stap, self.vrij = False, True

    def werk(self):
        return dict(self.markering)

    # ---- wat er nu gevraagd wordt -------------------------------------------------------------------
    @property
    def label(self):
        """De stap van nu: een woordsoort, W.REST, of None (klaar). Vrij kleuren: None."""
        if self.vrij:
            return None
        return self.stappen[self.stap] if self.stap < len(self.stappen) else None

    @property
    def kleuren(self):
        """Kiest het kind nu met een cijfer (de rest, vrij kleuren) in plaats van aan/uit?"""
        return self.vrij or self.label == W.REST

    def gevonden_kleuren(self):
        uit = {}
        for stap, posities in self.gevonden.items():
            uit.update(posities if isinstance(posities, dict) else {p: stap for p in posities})
        return uit

    def kiesbaar(self):
        """De woorden die het kind nu kan kiezen (posities in de zin)."""
        if self.vrij:
            return W.gevraagd(self.zin, self.soorten)
        if self.label == W.REST:
            return sorted(W.verwacht(self.zin, W.REST, self.soorten))
        vast = self.gevonden_kleuren()
        return [p for p in W.gevraagd(self.zin, self.soorten) if p not in vast]

    def keuzes(self):
        """De woordsoorten die je nu met een cijfer kan kiezen."""
        return self.soorten if self.vrij else W.rest_soorten(self.soorten) if self.label == W.REST else []

    @property
    def positie(self):
        k = self.kiesbaar()
        return k[min(self.cur, len(k) - 1)] if k else None

    # ---- vorm ---------------------------------------------------------------------------------------
    def knoppen(self):
        if self.kleuren:
            k = [(f"{W.CIJFER[self.keuzes()[0]]}-{W.CIJFER[self.keuzes()[-1]]}", "kleur", None),
                 ("Enter", "nakijken", ENTER_TOETS)]
        else:
            k = [("Spatie", "aan/uit", ord(" ")), ("Enter", "klaar", ENTER_TOETS)]
        k.append(("F1", "tip", HULP))
        if self.stap_voor_stap:
            k.append(("Tab", "stappen" if self.vrij else "vrij", TAB))
        return k + [("Esc", "stoppen", ESC)]

    def tab_tekst(self):
        if self.stap_voor_stap:
            return "Tab stappen" if self.vrij else "Tab vrij"
        return ""

    # ---- tekenen ------------------------------------------------------------------------------------
    def juiste_kleuren(self):
        return {p: self.zin.woorden[p].soort for p in W.woorden(self.zin)}

    def kleuren_nu(self):
        uit = dict(self.gegeven)
        uit.update(self.gevonden_kleuren())
        if self.kleuren:
            uit.update(self.markering)
        elif self.label:
            uit.update({p: self.label for p in self.gekozen})
        return uit

    def plekken(self, x0, breed=None):
        """[(rij, kolom)] per woord; de rij in stappen van 3 (woord, streep, afkorting). Een leesteken staat tegen
        het woord ervoor."""
        x, rij, uit = x0, 0, []
        woorden = self.zin.woorden
        for i, w in enumerate(woorden):
            if w.leesteken and i:
                r, vx = uit[-1]
                uit.append((r, vx + len(woorden[i - 1].tekst)))
                continue
            cel = max(CEL, len(w.tekst))
            lang = cel + sum(len(n.tekst) for n in woorden[i + 1:i + 2] if n.leesteken)
            if breed and x > x0 and x + lang > x0 + breed:
                x, rij = x0, rij + 3
            uit.append((rij, x))
            x += cel + 2
        return uit

    def zin_hoogte(self, breed=None):
        return self.plekken(0, breed)[-1][0] + 3

    def teken_zin(self, s, y, kleuren, bezig, x0, breed):
        plekken = self.plekken(x0, breed)
        kies = set(self.kiesbaar()) if bezig else set()
        nu = self.positie if bezig else None
        for i, w in enumerate(self.zin.woorden):
            r, x = plekken[i]
            soort = kleuren.get(i)
            s.put(y + r, x, w.tekst, rol(soort) if soort else "bold" if i == nu else "")
            if soort and not w.leesteken:
                s.put(y + r + 2, x, soort, rol(soort))
            if i == nu:
                s.put(y + r + 1, x, "▀" * len(w.tekst), "accent")
            if i in kies:
                s.zones.voeg(y + r, x, 1, max(len(w.tekst), 1), ("woord", i))

    def vak_hoogte(self, breed, uitslag=None, examen=False):
        return self.zin_hoogte(breed)

    def teken_vak(self, s, y, x, breed, uitslag=None, examen=False):
        if uitslag is None:
            self.teken_zin(s, y, self.kleuren_nu(), True, x, breed)
        else:
            self.teken_zin(s, y, {} if examen else self.juiste_kleuren(), False, x, breed)

    def na_regels(self, examen):
        return [] if examen else [("", ""), ("Zo zijn de woordsoorten:", "bold")]

    def legende(self, soorten):
        return " · ".join(f"{W.CIJFER[s]} {s}" for s in soorten)

    def opdracht_regels(self, breed):
        if self.vrij:
            kop = "Geef elk woord zijn woordsoort."
            onder = self.legende(self.soorten)
        else:
            nr = f"Stap {self.stap + 1} van {len(self.stappen)}: "
            if self.label == W.REST:
                kop, onder = nr + "Geef de andere woorden hun woordsoort.", self.legende(self.keuzes())
            else:
                kop = nr + f"Duid alle {W.MEERVOUD[self.label]} aan."
                onder = "Zijn er geen? Druk dan meteen Enter."
        return [(r, "bold") for r in textwrap.wrap(kop, breed)] + [(r, "dim") for r in textwrap.wrap(onder, breed)]

    def label_nu(self):
        """Waar de tips en de spiekbrief nu over gaan: de stap, of bij vrij kleuren en de rest de soort van het eerste
        woord dat nog niet juist is (None: alles juist)."""
        if not self.kleuren:
            return self.label
        posities = W.verwacht(self.zin, W.REST, self.soorten) if self.label == W.REST else \
            W.gevraagd(self.zin, self.soorten)
        fout = W.fout_gekleurd(self.zin, posities, self.markering)
        return self.zin.woorden[fout[0]].soort if fout else None

    def tip_aantal(self):
        return len(self._tips())

    def _tips(self):
        return W.tips(self.zin, self.label or "vrij", self.soorten, self.markering)

    def spiek_kop(self):
        """Het kopje van de leerstof bij de stap van nu. Vrij kleuren en de rest: pas na een tip bij de soort van het
        eerste foute woord (anders verraadt de open leerstof het antwoord)."""
        if self.kleuren and not self.tip_nr:
            return W.SPIEK_KOP["zn"]
        return W.SPIEK_KOP.get(self.label_nu() or "zn")

    stappen_breed = None
    stappen_hoog = None

    def stappen_regels(self, uitslag=None, examen=False):
        """Het vak Stappen: per stap ✔ / ✘ / ▸ met de gevonden woorden; bij vrij kleuren en de rest de woordsoorten
        met hun cijfer (een klik = dat woord die soort geven)."""
        breed = (self.stappen_breed or 99) - 5
        legende = self.legende_regels(1 if self.vrij else len(self.stappen) * 2 + 1)
        if self.vrij:
            if uitslag is None:
                return [("vrij kleuren", "dim", TAB if self.stap_voor_stap else None)] + legende
            mis = set(self.mislukt)
            return [(("· " if examen else "✘ " if s in mis else "✔ ") + s, "" if examen else "fout" if s in mis
                     else "goed", None) for s in W.SOORTEN if any(self.zin.woorden[p].soort == s for p in
                                                                    W.gevraagd(self.zin, self.soorten))]
        uit = []
        for nr, label in enumerate(self.stappen, 1):
            klaar = label in self.gevonden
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
            uit.append((f"{teken} {nr}  {'de rest' if label == W.REST else label}", r, None))
            if klaar and not examen and label != W.REST:
                posities = self.gevonden[label]
                tekst = ", ".join(self.zin.woorden[p].tekst for p in posities) if posities else "(geen)"
                tekst = tekst if len(tekst) <= breed else tekst[:breed - 1].rstrip(" ,") + "…"
                uit.append((f"     {tekst}", rol(label) if posities else "dim", None))
        if self.label == W.REST and uitslag is None:
            uit = [u for u in uit if not u[0].startswith("     ")]  # de rest: plaats voor de cijfers
            if self.stappen_hoog and len(uit) + 1 + len(self.keuzes()) > self.stappen_hoog:
                klaar = [l for l in self.stappen if l in self.gevonden]  # de gedane stappen op één of twee regels
                uit = [(f"{teken} {' '.join(ls)}", r, None) for teken, r, ls in (
                    ("✔", "goed", [l for l in klaar if l not in self.mislukt]),
                    ("✘", "fout", [l for l in klaar if l in self.mislukt])) if ls] + uit[-1:]
            uit += [("", "", None)] + self.legende_regels(len(uit) + 1)
        if self.stappen_hoog and len(uit) > self.stappen_hoog:  # te hoog: de woorden eronder weg
            uit = [u for u in uit if not u[0].startswith("     ")]
        return uit

    def legende_regels(self, al):
        """De woordsoorten met hun cijfer, elk een regel (een klik = het woord van nu die soort geven). Past dat niet
        in het vak Stappen (al = de regels die er al staan), dan twee per regel (klikken kan dan op het woord zelf:
        een tweede klik op het woord van nu geeft de volgende soort)."""
        keuzes = self.keuzes()
        if not self.stappen_hoog or al + len(keuzes) <= self.stappen_hoog:
            return [(f"{W.CIJFER[s]}  {s}", rol(s), ("kleur", s)) for s in keuzes]
        return [("   ".join(f"{W.CIJFER[s]} {s:<4}" for s in keuzes[i:i + 2]).rstrip(), "dim", None)
                for i in range(0, len(keuzes), 2)]

    def hint_tekst(self):
        if self.kleuren:
            hint = "←→ woord · cijfer: woordsoort · Backspace: wis · Enter: nakijken"
            return zonder_nakijken(hint) if self.stil else hint
        return "←→ woord · Spatie: aan of uit · Enter: klaar"

    # ---- toetsen ------------------------------------------------------------------------------------
    def toets(self, k):
        if isinstance(k, tuple):
            return self.klik(k)
        if k == HULP:
            self.volgende_tip()
            return None
        if k == TAB:
            if self.stap_voor_stap:
                self.wissel()
            return None
        n = len(self.kiesbaar())
        if k == curses.KEY_LEFT:
            self.cur = max(0, self.cur - 1)
        elif k == curses.KEY_RIGHT:
            self.cur = min(max(0, n - 1), self.cur + 1)
        elif k == ord(" "):
            if self.kleuren:
                self.cur = min(max(0, n - 1), self.cur + 1)
            elif self.positie is not None:
                self.gekozen ^= {self.positie}
        elif k in BACKSPACE or k == curses.KEY_DC:
            if self.positie is not None:
                self.markering.pop(self.positie, None)
                self.gekozen.discard(self.positie)
        elif k in ENTER:
            return self.nakijken()
        else:
            ch = teken_van(k) or ""
            if self.kleuren and ch in W.TOETS:
                self.kleur(W.TOETS[ch])
            return None
        self.melding = ""
        return None

    def klik(self, k):
        if k[0] == "woord" and k[1] in self.kiesbaar():
            nog_eens = k[1] == self.positie
            self.cur = self.kiesbaar().index(k[1])
            if not self.kleuren:
                self.gekozen ^= {k[1]}
            elif nog_eens:  # een tweede klik op het woord van nu: de volgende woordsoort (zonder het cijfer)
                keuzes = self.keuzes()
                nu = self.markering.get(k[1])
                self.markering[k[1]] = keuzes[(keuzes.index(nu) + 1) % len(keuzes)] if nu in keuzes else keuzes[0]
            self.melding = ""
        elif k[0] == "kleur" and self.kleuren:
            self.kleur(k[1])
        return None

    def kleur(self, soort):
        """Het woord van nu krijgt deze woordsoort; de cursor gaat naar het volgende woord zonder kleur."""
        if soort not in self.keuzes():
            self.melding, self.melding_rol = (
                f"Kies uit {self.legende(self.keuzes())}." if self.label == W.REST else
                "Die woordsoort vraagt deze oefening niet."), "accent"
            return
        if self.positie is None:
            return
        self.markering[self.positie] = soort
        self.melding = ""
        k = self.kiesbaar()
        verder = [i for i in range(self.cur + 1, len(k)) if k[i] not in self.markering]
        if verder:
            self.cur = verder[0]

    def wissel(self):
        """Tab: van stap voor stap naar vrij kleuren en terug. Wat al juist gevonden was, blijft staan."""
        if not self.vrij:
            self.markering = {p: s for p, s in self.kleuren_nu().items() if p not in self.gegeven}
        else:
            self.markering = {}
            self.stap = next((i for i, l in enumerate(self.stappen) if l not in self.gevonden), len(self.stappen))
        self.gekozen = set()
        self.vrij, self.cur = not self.vrij, 0
        self.melding = ""
        self.tip_nr, self.tiptekst, self.tip_getoond = 0, "", 0

    # ---- nakijken -----------------------------------------------------------------------------------
    def nakijken(self):
        if self.vrij:
            return self.nakijken_vrij()
        label = self.label
        keuze = {p: self.markering[p] for p in W.verwacht(self.zin, W.REST, self.soorten) if p in self.markering} \
            if label == W.REST else tuple(sorted(self.gekozen))
        if W.nakijken(self.zin, label, keuze, self.soorten):
            self.gevonden[label] = W.verwacht(self.zin, label, self.soorten)
            if label == W.REST:
                tekst = "✔ Elk woord heeft zijn woordsoort."
            else:
                tekst = (f"✔ {label}: {', '.join(self.zin.woorden[p].tekst for p in keuze)}." if keuze else
                         f"✔ Er is geen {W.NAAM[label]}.")
            self.melding, self.melding_rol = tekst, "goed"
            return self.volgende()
        d = W.diagnose(self.zin, label, keuze, self.soorten)
        self.fout(label, d)
        if self.pogingen.get(label, 0) == 1 and self.tweede_kans:
            self.melding = "✘ " + (d[1] if d else "Nog niet juist. Probeer nog eens (F1 = tip).")
            self.melding_rol = "fout"
            return None
        self.mislukt.append(label)
        self.gevonden[label] = W.verwacht(self.zin, label, self.soorten)
        self.melding, self.melding_rol = "✘ " + W.uitleg(self.zin, label, self.soorten), "fout"
        return self.volgende()

    def fout(self, label, d):
        self.pogingen[label] = self.pogingen.get(label, 0) + 1
        if self.eerste_fout is None:
            self.eerste_fout = label
        if self.diagnose is None and d:
            self.diagnose = d

    def volgende(self):
        self.stap += 1
        self.tip_nr, self.tiptekst, self.tip_getoond = 0, "", 0
        self.cur = 0
        self.gekozen = set()
        if self.stap < len(self.stappen):
            return None
        return self.klaar()

    def nakijken_vrij(self):
        if self.stil and not self.markering:
            return self.kies_iets(KLEUR_EERST)
        fout, d = W.nakijken_vrij(self.zin, self.soorten, self.markering)
        if not fout:
            return self.klaar()
        self.vrij_poging += 1
        soorten = list(dict.fromkeys(self.zin.woorden[p].soort for p in fout))
        for s in soorten:
            self.fout(s, d)
        if self.vrij_poging == 1 and self.tweede_kans:
            # hoogstens 3 regels (MELDING_TAAL_MAX): de denkfout alleen, anders het aantal
            self.melding = "✘ " + (d[1] if d else
                                   f"Nog niet alles juist ({len(fout)} {'woord' if len(fout) == 1 else 'woorden'}). F1 = tip.")
            self.melding_rol = "fout"
            return None
        self.mislukt += [s for s in soorten if s not in self.mislukt]
        return self.klaar()

    # ---- tips ---------------------------------------------------------------------------------------
    def volgende_tip(self):
        tips = self._tips()
        if self.kleuren and self.label_nu() is None:
            self.tiptekst, self.tip_getoond = tips[0], 0
            return
        self.geef_tip(tips, W.SPIEK_KOP.get(self.label_nu() or "zn"))

    # ---- klaar --------------------------------------------------------------------------------------
    @staticmethod
    def _namen(labels):
        return ", ".join("de rest" if l == W.REST else l for l in labels)

    def klaar(self):
        juist = not self.mislukt
        self.extra = {"woordsoorten": 1, "tips": self.tips, "eerste_fout": self.eerste_fout,
                      "mislukt": list(self.mislukt), "vrij": self.vrij}
        if self.stil:  # het antwoord zelf is maar "juist" of "fout": de leraar wil zien wat het kind koos
            self.extra["keuze"] = {self.zin.woorden[p].tekst: s for p, s in sorted(self.markering.items())}
        if juist and self.eerste_fout is None:
            kop = ["Elk woord juist, meteen!"]
        elif juist:
            kop = [f"Juist, met een tweede kans bij: {self._namen(self.pogingen)}."]
        else:
            kop = [f"Niet gevonden: {self._namen(self.mislukt)}. Lees de uitleg."]
        if self.vrij:
            regels = [("✘ " if r.split(":")[0] in self.mislukt else "✔ ") + r
                      for r in W.uitleg_vrij(self.zin, self.soorten)]
        else:
            regels = [("✘ " if l in self.mislukt else "✔ ") + W.uitleg(self.zin, l, self.soorten)
                      for l in self.stappen]
        self.uitleg_na = kop + regels
        antwoord = "juist" if juist else "fout"
        return antwoord, antwoord
