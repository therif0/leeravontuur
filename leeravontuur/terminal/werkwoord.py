"""De werkwoordmachine: een zin met een gat, het denkschema in stappen (Taal › Werkwoordspelling, docs/taal.md). Een
invoer-object voor terminal/oefenaar.py, zoals de zinsontleder (eigen_tekst, eigen_tip, extra, uitleg_na).

De vader (10/11):
- stap voor stap zoals bij Zinsdelen: wie doet het, de stam, de regel ('t kofschip), dan de vorm typen;
- **Tab** = meteen de vorm typen (en terug); op Moeilijk typ je altijd meteen;
- een fout geeft een uitleg die bij de fout past en een tweede kans; daarna het juiste antwoord.
De stappen zijn data uit de kern (kern/taal/werkwoorden.stappen): een keuze (cijfer, ↑↓ + Enter, of een klik), een
woord typen, of (Zet in de verleden tijd, 0.26.2) een woord aanduiden in de zin (←→ + Enter, of een klik). Het antwoord van de vraag is de getypte vorm; een fout in een stap ervoor telt als "met een tweede kans"
(dan komt de vraag in de herhaalbak, zoals bij de zinsontleder).
"""

import curses
import textwrap

from ..kern.taal import werkwoorden as W
from .scherm import BACKSPACE, ENTER, ESC, HULP, teken_van
from .stappenhulp import StappenHulp

TAB = 9
RIJ = 6                # de zin: RIJ rijen onder de opdracht (onder het maatje), op kolom x0 + 3
OPDRACHT_BREED = 56    # tot rij 9 staat rechts het maatje
MAX_WOORD = 16         # zoveel letters kan je typen


class WerkwoordInvoer(StappenHulp):

    def __init__(self, v, o):
        self.v, self.o, self.zin = v, o, v.model
        self.alle = W.stappen(self.zin, True)              # het hele denkschema
        self.kan_wisselen = v.data.get("stap_voor_stap", True) and len(self.alle) > 1
        self.direct = not self.kan_wisselen                  # alleen de vorm typen (Tab, of Moeilijk)
        self.stappen = self.alle if not self.direct else W.stappen(self.zin, False)
        self.stap, self.keuze, self.buf = 0, 0, ""
        self.woorden = self.zin.bron.split() if self.zin.omzetten else []  # de zin in de tegenwoordige tijd
        self.gedaan = {}            # naam van de stap -> kort wat het juiste antwoord was
        self.pogingen, self.mislukt = {}, []
        self.begin_hulp()
        self.eerste_fout, self.diagnose, self.fouten = None, None, 0
        self.melding, self.melding_rol = "", "fout"
        self.cursor_pos, self.extra, self.uitleg_na = None, None, []
        self.hint = ""
        self.getypt = ""            # de vorm die het kind typte (voor het beeld na het nakijken)

    # ---- wat er nu gevraagd wordt -------------------------------------------------------------------
    @property
    def nu(self):
        return self.stappen[min(self.stap, len(self.stappen) - 1)]

    # ---- vorm ---------------------------------------------------------------------------------------
    def hoogte(self, nagekeken=False):
        return RIJ + 2 if nagekeken else RIJ + 9

    def knoppen(self):
        if self.nu.soort == "keuze":
            k = [("↑↓", "kies", None), ("Enter", "ok", 10)]
        elif self.nu.soort == "woord":
            k = [("←→", "woord", None), ("Enter", "kies", 10)]
        else:
            k = [("Enter", "controleren", 10)]
        k.append(("F1", "tip", HULP))
        if self.kan_wisselen:
            k.append(("Tab", "stappen" if self.direct else "meteen typen", TAB))
        return k + [("Esc", "stoppen", ESC)]

    # ---- tekenen ------------------------------------------------------------------------------------
    def teken(self, s, y, uitslag=None, hulp=False):
        self.cursor_pos = None
        if uitslag is not None:  # nagekeken: de zin met de juiste vorm
            s.put(y + RIJ - 2, self.x0, "De zin in de verleden tijd:" if self.zin.omzetten else "De zin met de juiste vorm:",
                  "bold")
            self.teken_zin(s, y + RIJ, self.zin.antwoord, "goed")
            return
        stap = self.nu
        kop = stap.vraag if len(self.stappen) == 1 else f"Stap {self.stap + 1} van {len(self.stappen)}: {stap.vraag}"
        s.put(y, self.x0, kop, "bold")
        if stap.sub:
            s.put(y + 1, self.x0, stap.sub, "dim")
        rij = y + RIJ + 2
        if self.zin.omzetten:  # de zin van nu (met de pv aangeduid), en eronder de zin van toen met het vak
            self.teken_bron(s, y + RIJ)
            if stap.naam == "vorm":
                s.put(rij, self.x0, "Verleden tijd:", "dim")
                self.teken_zin(s, rij + 1, self.buf, "veld")
        else:
            self.teken_zin(s, y + RIJ, self.buf if stap.naam == "vorm" else None, "veld")
        if stap.soort == "keuze":
            for i, tekst in enumerate(stap.opties):
                regel = f" {i + 1}  {tekst} "
                s.put(rij + i, self.x0 + 3, regel, "cursor" if i == self.keuze else "")
                s.zones.voeg(rij + i, self.x0 + 3, 1, len(regel), ("optie", i))
        elif stap.soort == "typ" and stap.naam != "vorm":  # een woord typen (de stam)
            s.put(rij, self.x0 + 3, stap.voor, "bold")
            x = self.x0 + 3 + len(stap.voor) + 1
            s.tekstvak(rij, x, self.buf, MAX_WOORD, "veld")
            self.cursor_pos = (rij, x + 1 + len(self.buf))
        if any(st.kofschip for st in self.alle) and not self.direct:
            self.teken_kofschip(s, y + RIJ + 5)
        self.teken_gevonden(s, y + RIJ + 6)
        for i, regel in enumerate(textwrap.wrap(self.tiptekst, 72)[:2]):
            s.put(y + RIJ + 7 + i, self.x0, regel, "accent")
        self.hint = {"keuze": "↑↓ of het cijfer, Enter = kies", "woord": "←→ woord, Enter = dit is de persoonsvorm"
                     }.get(stap.soort, "Typ het woord, Enter = klaar")

    def teken_zin(self, s, y, vak, rol, x=None):
        """De zin (rij y): vak = None (het gat ___), of de tekst in het vak (bij het typen en na het nakijken)."""
        zin, x = self.zin, self.x0 + 3 if x is None else x
        if zin.voor:
            s.put(y, x, zin.voor)
            x += len(zin.voor) + 1
        if vak is None:
            s.put(y, x, W.GAT, "bold")
            x += len(W.GAT)
        elif rol == "veld":
            breed = max(len(zin.antwoord), len(vak), 8) + 2
            s.tekstvak(y, x, vak, breed, "veld")
            self.cursor_pos = (y, x + 1 + len(vak))
            x += breed + 2
        else:  # nagekeken: de juiste vorm, met een hoofdletter als de zin ermee begint
            vorm = vak if zin.voor else vak[:1].upper() + vak[1:]
            s.put(y, x, vorm, rol)
            x += len(vorm)
        na = zin.na if zin.na[:1] in ".?!," else " " + zin.na
        s.put(y, x, na)
        if not zin.omzetten:
            s.put(y, x + len(na) + 2, f"({zin.inf})", "dim")

    def teken_bron(self, s, y):
        """De zin in de tegenwoordige tijd, woord per woord: de cursor bij het zoeken van de pv; is de pv gevonden,
        dan staat ze in de kleur van de pv (zoals bij Zinsdelen)."""
        zoeken, x = self.nu.soort == "woord", self.x0 + 3
        for i, woord in enumerate(self.woorden):
            pv = i == self.zin.pv_plek and "pv" in self.gedaan
            s.put(y, x, woord, "cursor" if zoeken and i == self.keuze else "z_pv" if pv else "")
            if zoeken:
                s.zones.voeg(y, x, 1, len(woord), ("woord", i))
            x += len(woord) + 1

    def teken_kofschip(self, s, y, x=None):
        """'t kofschip, letter per letter; de letter van dit werkwoord licht op zodra die stap klaar is."""
        licht = next((st.kofschip for st in self.alle if st.kofschip and st.naam in self.gedaan), "")
        x = self.x0 + 3 if x is None else x
        for stuk in ("'t", "k", "o", "f", "s", "c", "h", "i", "p"):
            aan = bool(licht) and stuk.strip("'") in licht and stuk not in ("o", "i")
            s.put(y, x, stuk, "cursor" if aan else "dim")
            x += len(stuk) + 1 + (stuk == "'t")

    def teken_gevonden(self, s, y):
        stukken = [self.gedaan[st.naam] for st in self.alle if st.naam in self.gedaan and self.gedaan[st.naam]]
        if stukken and not self.direct:
            s.put(y, self.x0, ("✔ " + " · ".join(stukken))[:74], "goed")

    # ---- de schermen met vakken (terminal/beta_taal.py) ----------------------------------------------------
    stappen_breed = None  # de maat van het vak Stappen (gezet door het scherm): de tekst van een stap breekt af,
    stappen_hoog = None   # tenzij het dan niet meer past (dan één regel, met … op het einde)

    @property
    def toon_stappen(self):
        """Meteen typen (Tab, of Moeilijk) is één stap: dan geen vak Stappen (het maatje krijgt de kolom)."""
        return len(self.stappen) > 1

    def tab_tekst(self):
        return ("Tab stappen" if self.direct else "Tab meteen typen") if self.kan_wisselen else ""

    def opdracht_regels(self, breed):
        stap = self.nu
        kop = stap.vraag if len(self.stappen) == 1 else f"Stap {self.stap + 1} van {len(self.stappen)}: {stap.vraag}"
        return [(r, "bold") for r in textwrap.wrap(kop, breed)] + [(r, "dim") for r in textwrap.wrap(stap.sub, breed)]

    def hint_tekst(self):
        return {"keuze": "↑↓ of het cijfer, Enter = kies", "woord": "←→ woord, Enter = dit is de persoonsvorm"
                }.get(self.nu.soort, "Typ het woord, Enter = klaar")

    def tip_aantal(self):
        return len(self.nu.tips) or 1

    def spiek_kop(self):
        return self.nu.kop

    def juist_getypt(self):
        return bool(self.getypt) and W.nakijken(self.zin, self.getypt)

    def na_regels(self, examen):
        """Na het nakijken, onder juist/fout: wat het kind schreef (als het fout was, of in een examen), dan het kopje
        boven de zin met de juiste vorm (niet in een examen)."""
        uit = [(f"Jij schreef: ‘{self.getypt}’", "")] if self.getypt and (examen or not self.juist_getypt()) else []
        if not examen:
            uit += [("", ""), ("De zin in de verleden tijd:" if self.zin.omzetten else "De zin met de juiste vorm:",
                              "bold")]
        return uit

    def vak_hoogte(self, breed, uitslag=None, examen=False):
        return self.teken_vak(None, 0, 0, breed, uitslag, examen)

    def teken_vak(self, s, y, x, breed, uitslag=None, examen=False):
        """Het werk in Vraag (onder de opdracht): de zin met het gat of het vak; bij Zet in de verleden tijd de bron
        ("Nu:") en de zin met het vak ("Toen:"); de keuzes of het vak voor de stam; 't kofschip. Nagekeken: de zin
        met de juiste vorm (niet in een examen). Geeft het aantal rijen; met s = None wordt er alleen gemeten."""
        y0 = y
        if uitslag is not None:
            if examen:
                return 0
            return self.leg_zin(s, y, x, breed, self.zin.antwoord, "goed")
        stap = self.nu
        if self.zin.omzetten:
            zoeken = stap.soort == "woord"
            if s:
                s.put(y, x, "Nu:", "dim")
            stukken = []
            for i, woord in enumerate(self.woorden):
                pv = i == self.zin.pv_plek and "pv" in self.gedaan
                gekozen = zoeken and i == self.keuze
                stukken.append(dict(t=woord, rol="z_pv" if pv else "bold" if gekozen else "", spatie=2,
                                    zone=("woord", i) if zoeken else None, streep=gekozen))
            y += self.leg(s, y, x + 7, breed - 7, stukken, 2 if zoeken else 1)
            if stap.naam == "vorm":
                if s:
                    s.put(y, x, "Toen:", "dim")
                y += self.leg_zin(s, y, x + 7, breed - 7, self.buf, "veld")
        else:
            y += self.leg_zin(s, y, x, breed, self.buf if stap.naam == "vorm" else None, "veld")
        if stap.soort == "keuze":
            y += 1
            for i, tekst in enumerate(stap.opties):
                regel = f" {i + 1}  {tekst} "
                if s:
                    s.put(y, x, regel[:breed], "cursor" if i == self.keuze else "")
                    s.zones.voeg(y, x, 1, min(len(regel), breed), ("optie", i))
                y += 1
        elif stap.soort == "typ" and stap.naam != "vorm":  # een woord typen (de stam)
            y += 1
            if s:
                s.put(y, x, stap.voor, "bold")
                tx = x + len(stap.voor) + 1
                s.tekstvak(y, tx, self.buf, MAX_WOORD, "veld")
                self.cursor_pos = (y, tx + 1 + len(self.buf))
            y += 1
        if any(st.kofschip for st in self.alle) and not self.direct:
            y += 1
            if s:
                self.teken_kofschip(s, y, x)
            y += 1
        return y - y0

    def leg_zin(self, s, y, x, breed, vak, rol):
        """De zin zoals teken_zin, maar woord per woord binnen breed (een lange zin breekt af). Geeft het aantal
        rijen; met s = None wordt er alleen gemeten."""
        zin = self.zin
        stukken = [dict(t=w) for w in zin.voor.split()]
        if vak is None:
            stukken.append(dict(t=W.GAT, rol="bold"))
        elif rol == "veld":
            stukken.append(dict(t=vak, rol="veld", veld=max(len(zin.antwoord), len(vak), 8) + 2))
        else:  # nagekeken: de juiste vorm, met een hoofdletter als de zin ermee begint
            stukken.append(dict(t=vak if zin.voor else vak[:1].upper() + vak[1:], rol=rol))
        for i, w in enumerate(zin.na.split()):
            stukken.append(dict(t=w, spatie=0 if i == 0 and w[:1] in ".?!," else 1))
        if not zin.omzetten:
            stukken.append(dict(t=f"({zin.inf})", rol="dim", spatie=2))
        return self.leg(s, y, x, breed, stukken)

    def leg(self, s, y, x, breed, stukken, stap=1):
        """Stukken (t, rol, spatie ervoor, veld = breedte van een tekstvak, zone, streep = ▀ eronder) na elkaar
        binnen breed; past een stuk niet meer, dan op een nieuwe rij (stap rijen lager). Geeft het aantal rijen."""
        cx, rij = x, 0
        for st in stukken:
            w = min(st.get("veld") or len(st["t"]), breed)
            spatie = st.get("spatie", 1) if cx > x else 0
            if cx > x and cx + spatie + w > x + breed:
                cx, rij, spatie = x, rij + stap, 0
            cx += spatie
            if s:
                ry = y + rij
                if st.get("veld"):
                    s.tekstvak(ry, cx, st["t"], w, "veld")
                    self.cursor_pos = (ry, cx + 1 + len(st["t"]))
                else:
                    s.put(ry, cx, st["t"][:w], st.get("rol", ""))
                if st.get("streep"):
                    s.put(ry + 1, cx, "▀" * w, "accent")
                if st.get("zone"):
                    s.zones.voeg(ry, cx, 1, w, st["zone"])
            cx += w
        return rij + stap

    def stappen_regels(self, uitslag=None, examen=False):
        """Het vak Stappen: per stap (tekst, rol, klik): ✔ gedaan (met het juiste antwoord eronder), ✘ niet gevonden,
        ▸ nu. Na het nakijken ook de vorm: ✔ of ✘, met de juiste vorm."""
        nagekeken = uitslag is not None
        kop, lang, kort = [], [], []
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
            kop.append((f"{teken} {nr}  {STAP_NAAM.get(st.naam, st.naam)}", r, None))
            tekst = (self.zin.antwoord if vorm else self.gedaan.get(st.naam, "")) if klaar and not examen else ""
            tekst = tekst.split(": ", 1)[-1]  # "stam: bak" staat al onder "stam"
            lang.append([(f"     {stuk}", "", None) for stuk in textwrap.wrap(tekst, breed)])
            kort.append([(f"     {tekst if len(tekst) <= breed else tekst[:breed - 1] + '…'}", "", None)] if tekst else [])
        rijen = lang if not self.stappen_hoog or sum(1 + len(x) for x in lang) <= self.stappen_hoog else kort
        return [regel for k, rest in zip(kop, rijen) for regel in (k, *rest)]

    # ---- toetsen ------------------------------------------------------------------------------------
    def toets(self, k):
        stap = self.nu
        if isinstance(k, tuple) and k[0] != "teken":
            if k[0] == "optie" and stap.soort == "keuze" and k[1] < len(stap.opties):
                self.keuze = k[1]
                return self.kies(k[1])
            if k[0] == "woord" and stap.soort == "woord" and k[1] < len(self.woorden):
                self.keuze = k[1]
                return self.kies(k[1])
            return None
        if k == HULP:
            self.volgende_tip()
            return None
        if k == TAB:
            if self.kan_wisselen:
                self.wissel()
            return None
        if stap.soort == "woord":
            n = len(self.woorden)
            if k == curses.KEY_LEFT:
                self.keuze = max(0, self.keuze - 1)
            elif k == curses.KEY_RIGHT:
                self.keuze = min(n - 1, self.keuze + 1)
            elif k in ENTER:
                return self.kies(self.keuze)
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
                ch = (teken_van(k) or "").lower()
                if ch.isdigit() and 1 <= int(ch) <= n:
                    self.keuze = int(ch) - 1
                    return self.kies(self.keuze)
                if ch in ("j", "n") and stap.naam == "kofschip":
                    self.keuze = 0 if ch == "j" else 1
                    return self.kies(self.keuze)
                return None
            self.melding = ""
            return None
        # een woord typen
        if k in ENTER:
            if not self.buf.strip():
                self.melding, self.melding_rol = "Typ eerst het woord.", "accent"
                return None
            return self.kies(self.buf.strip())
        if k in BACKSPACE or k == curses.KEY_DC:
            self.buf = self.buf[:-1]
        else:
            ch = teken_van(k)
            if ch is None or not (ch.isalpha() or ch in "'-") or len(self.buf) >= MAX_WOORD:
                return None
            self.buf += ch
        self.melding = ""
        return None

    def wissel(self):
        """Tab: van de stappen naar meteen typen en terug. Wat al gevonden was, blijft staan."""
        self.direct = not self.direct
        if self.direct:
            self.stappen, self.stap = W.stappen(self.zin, False), 0
        else:
            self.stappen = self.alle
            self.stap = next((i for i, st in enumerate(self.alle) if st.naam not in self.gedaan), len(self.alle) - 1)
        if self.nu.naam != "vorm":
            self.buf = ""
        self.keuze, self.melding = 0, ""
        self.tip_nr, self.tiptekst = 0, ""

    # ---- een stap nakijken --------------------------------------------------------------------------
    def kies(self, antwoord):
        stap = self.nu
        if W.nakijken_stap(stap, antwoord) or (stap.naam == "vorm" and W.nakijken(self.zin, antwoord)):
            if stap.naam == "vorm":
                return self.klaar(antwoord)
            self.gedaan[stap.naam] = W.kort(self.zin, stap)
            self.melding, self.melding_rol = "✔ " + stap.uitleg, "goed"
            return self.volgende()
        d = W.diagnose_stap(self.zin, stap, antwoord)
        self.pogingen[stap.naam] = self.pogingen.get(stap.naam, 0) + 1
        if self.eerste_fout is None:
            self.eerste_fout = stap.naam
        if self.diagnose is None and d:
            self.diagnose = d
        if self.pogingen[stap.naam] == 1 and self.tweede_kans:
            self.melding = "✘ " + (d[1] if d else "Nog niet juist. Probeer nog eens (F1 = tip).")
            self.melding_rol = "fout"
            return None
        if stap.naam == "vorm":
            return self.klaar(antwoord)
        self.mislukt.append(stap.naam)
        self.gedaan[stap.naam] = W.kort(self.zin, stap)
        self.melding, self.melding_rol = "✘ " + stap.uitleg, "fout"
        return self.volgende()

    def volgende(self):
        self.stap += 1
        self.keuze, self.buf = 0, ""
        self.tip_nr, self.tiptekst = 0, ""
        return None

    # ---- tips ---------------------------------------------------------------------------------------
    def volgende_tip(self):
        self.geef_tip(self.nu.tips, self.nu.kop)

    # ---- klaar --------------------------------------------------------------------------------------
    def klaar(self, getypt):
        self.getypt = getypt.strip().lower()
        juist = W.nakijken(self.zin, self.getypt)
        namen = ", ".join(dict.fromkeys(NAAM.get(n, n) for n in self.pogingen))
        self.extra = {"werkwoord": 1, "tips": self.tips, "eerste_fout": self.eerste_fout,
                      "mislukt": list(self.mislukt), "direct": self.direct}
        if juist and self.eerste_fout is None:
            kop = "Meteen juist!"
        elif juist:
            kop = f"Juist, met een tweede kans bij: {namen}."
        else:
            kop = "Zo vind je de vorm:"
        self.uitleg_na = [kop, *W.uitleg(self.zin)]
        return self.getypt, self.getypt


# hoe een stap heet in het vak Stappen (de schermen met vakken)
STAP_NAAM = {"wie": "wie", "getal": "één of meer", "stam": "stam", "regel": "regel", "kofschip": "'t kofschip",
             "pv": "pv", "soort": "zwak/sterk", "vorm": "vorm"}

# hoe een stap heet in "Juist, met een tweede kans bij: …"
NAAM = {"wie": "wie het doet", "getal": "één of meer", "stam": "de stam", "regel": "de regel",
        "pv": "de persoonsvorm", "soort": "zwak of sterk",
        "kofschip": W.KOFSCHIP, "vorm": "de vorm"}
