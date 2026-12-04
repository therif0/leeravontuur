"""Een vraagstuk oplossen in 4 stappen: Lees (gegeven en gevraagd), Plan, Reken (klad) en Controle (antwoord).

Een invoer-object voor terminal/oefenaar.py (zie terminal/rooster.py), met een paar extra's:
  eigen_tekst  het object tekent zelf het verhaal (de Oefenaar zet de vraag niet bovenaan)
  eigen_tip    '?' gaat naar het object: elke keer een volgende tip (die tekent het object zelf)
  extra        wat er bij het antwoord bewaard wordt (tips, klad, eerste poging …), ook voor de punten
  uitleg_na    de uitleg na het nakijken (in de plaats van Onderwerp.uitleg)
Meteen antwoorden mag. Is dat fout, dan krijgt het kind één keer een hulpje en de vraag om klad te maken.
"""

import curses
import textwrap

from ..kern import verhaal as V
from ..kern.wiskunde import vraagstukken as VS
from ..kern.wiskunde.grootheden import klok_cijfers
from .invoer import Plaats
from .kladblad import LEEG_ENTER, Kladblad
from .scherm import BACKSPACE, ENTER, ESC, HULP, teken_van

TAB = 9
X = 2                       # linkerrand
KOP = 15                    # waar de inhoud van een stap begint
LEES, PLAN, REKEN, CONTROLE = range(4)
OPWOORD = {"+": "optellen", "−": "aftrekken", "×": "vermenigvuldigen", ":": "delen", "omzet": "omzetten",
           "pct": "het procent berekenen", "heel": "delen", "rest": "delen (de rest)", "boven": "delen"}
PLAN_TOETS = {"+": "+", "-": "−", "−": "−", "x": "×", "X": "×", "*": "×", ":": ":", "/": ":", "o": "omzetten"}
ANTW_TEKENS = set("0123456789,.€ -:umin")  # ook 11.20 en 1 u 35 min
MAX_KLAD = 8
NAAST_MAATJE, MAATJE_ONDER = 58, 9   # tot rij 9 staat rechts het maatje: daar is een regel hoogstens 58 breed


class VraagstukInvoer(Plaats):
    x0 = X                      # de linkerkant (het verhaal, de namen van de stappen)

    @property
    def x_stap(self):
        """Waar de inhoud van een stap begint."""
        return self.x0 + KOP - X

    @property
    def rechter(self):
        """De rechterkant: in een vak die van het vak, anders kolom 78 (zoals vroeger)."""
        return self.x0 + self.breed if self.in_vak else 78

    eigen_tekst = True
    eigen_tip = True
    geen_tweede_kans = True  # een eigen tweede kans per stap
    uitwerking = True        # na het nakijken de oplossing tonen; zonder hulp (een examen) niet: dat zet de Oefenaar
    tweede_kans = True       # de eigen tweede kans (een hulpje en klad maken); een examen: uit (zet de Oefenaar)

    def __init__(self, v, o):
        self.v, self.o, self.m = v, o, v.model
        self.lijnen = V.regels(self.m.zinnen, VS.BREEDTE)
        self.ids = []
        for regel in self.lijnen:
            for woord in regel:
                for _, gid, _ in woord:
                    if gid and gid not in self.ids:
                        self.ids.append(gid)
        self.fase, self.onder = LEES, False   # onder = in stap 1 op de rij 'Gevraagd'
        self.cur, self.aangeduid = 0, []
        self.optie, self.gevraagd, self.gevraagd_eerst = 0, None, None
        self.kb = Kladblad()                  # stap 3: hetzelfde klad als in elke rekenoefening
        self.plan, self.antw = [], ""
        self.tips, self.tiptekst = 0, ""
        self.eerste = None                    # het eerste (foute) directe antwoord
        self.melding, self.melding_rol = "", "fout"
        self.fouten, self.diagnose, self.cursor_pos = 0, None, None
        self.uitleg_na = []
        self.hint = ""
        # de schermen met vakken: daar staat de vraagzin in een eigen kleur en werken Tab en ↑↓ anders
        vraag = self.m.zinnen[-1] if self.m.zinnen else []
        self.vraag_vanaf = len(V.woorden(self.m.zinnen[:-1])) if "?" in "".join(st.tekst for st in vraag) else None
        self.vakken, self.van = False, None   # van = (stap, onder) waar Tab vandaan kwam
        self.klad_breed = 54

    @property
    def klad(self):
        return self.kb.regels

    @property
    def buf(self):
        return self.kb.buf

    @buf.setter
    def buf(self, tekst):
        self.kb.buf = tekst

    # ---- vorm ----------------------------------------------------------------------------------------
    def verhaal_h(self):
        return len(self.lijnen) + 2

    def klad_h(self):
        return max(2, min(MAX_KLAD, 16 - self.verhaal_h() - 6))

    def hoogte(self, nagekeken=False):
        if nagekeken and not self.uitwerking:
            return self.verhaal_h() + 1
        if nagekeken:
            return self.verhaal_h() + 4 + len(self.m.stappen) + len(self.controle_regels())
        return self.verhaal_h() + 4 + self.klad_h() + 2

    def knoppen(self):
        k = [("Tab", ("uit het klad" if self.fase == REKEN else "klad") if self.vakken else "volgende stap", TAB)]
        if self.fase == LEES:
            k.append(("Spatie", "aanduiden" if not self.onder else "kiezen", ord(" ")))
        k.append(("F1", "spiekbrief" if self.tips_op else f"tip ({max(0, 4 - self.tips)} over)", HULP))
        k.append(("Enter", "controleren" if self.fase == CONTROLE else "ok", 10))
        return k + [("Esc", "stoppen", ESC)]

    # ---- tekenen -------------------------------------------------------------------------------------
    def teken(self, s, y, uitslag=None, hulp=False):
        bezig = uitslag is None
        self.cursor_pos = None
        self.teken_verhaal(s, y, bezig)
        r = y + self.verhaal_h()
        if bezig:
            self.teken_stappen(s, r)
            self.hint = self.hint_tekst()
        elif self.uitwerking:
            self.teken_uitwerking(s, r, uitslag)
        else:  # zonder hulp (een examen): alleen wat het kind zelf schreef, niet of het juist was
            s.put(r, self.x0, "Antwoord:", "bold")
            s.put(r, self.x_stap, self.jouw_antwoordzin()[:max(0, self.rechter - self.x_stap)], "")

    def jouw_antwoordzin(self):
        voor, na = self.m.antwoordzin
        return f"{voor}{self.antw.strip()}{na}"

    def teken_verhaal(self, s, y, bezig):
        breed = VS.BREEDTE + 4
        s.put(y, self.x0, "┌ Het verhaal " + "─" * (breed - 15) + "┐", "dim")
        for i in range(len(self.lijnen)):
            s.put(y + 1 + i, self.x0, "│", "dim")
            s.put(y + 1 + i, self.x0 + breed - 1, "│", "dim")
        self.teken_tekst(s, y + 1, self.x0 + 2, bezig)
        s.put(y + len(self.lijnen) + 1, self.x0, "└" + "─" * (breed - 2) + "┘", "dim")

    def teken_tekst(self, s, y, x0, bezig, vraagzin=False):
        """Het verhaal zelf (zonder kader), vanaf rij y en kolom x0: de gegevens om aan te duiden (klikbaar), na tip 1
        de sleutelwoorden. vraagzin: de laatste zin (de vraag) in de rol `vraagzin` (de schermen met vakken)."""
        nodig = {k for k, g in self.m.gegevens.items() if g.nodig}
        nr = 0  # het hoeveelste woord: vanaf vraag_vanaf hoort het bij de vraagzin
        for i, regel in enumerate(self.lijnen):
            yy = y + i
            x = x0
            for woord in regel:
                in_vraag = vraagzin and self.vraag_vanaf is not None and nr >= self.vraag_vanaf
                for tekst, gid, sleutel in woord:
                    rol = "vraagzin" if in_vraag else ""
                    if gid:
                        if bezig and self.fase == LEES and not self.onder and self.ids[self.cur] == gid:
                            rol = self.cursor_rol
                        elif gid in self.aangeduid and (bezig or self.uitwerking):
                            rol = "goedvak" if gid in nodig else "foutvak"
                        elif self.tips >= 1 or not bezig and self.uitwerking:
                            rol = "accent2" if gid in nodig else "dim"
                        else:
                            rol = "bold"
                        if bezig:
                            s.zones.voeg(yy, x, 1, len(tekst), ("gegeven", gid))
                    elif sleutel and (self.tips >= 1 or not bezig and self.uitwerking):
                        rol = "accent"
                    s.put(yy, x, tekst, rol)
                    x += len(tekst)
                x += 1
                nr += 1

    @property
    def cursor_rol(self):
        """De cursor op een getal of een keuze: in de schermen met vakken donkergeel (zoals in het rooster)."""
        return "invulcursor" if self.vakken else "cursor"

    def kop(self, s, y, fase):
        plan = VS.STAPPENPLAN[fase]
        actief = fase == self.fase
        tekst = f"{'▸' if actief else ' '}{plan['nr']} {plan['naam']}"
        s.put(y, self.x0, tekst, "accent" if actief else "bold")
        s.zones.voeg(y, self.x0, 1, KOP - X - 1, ("fase", fase))

    def teken_lees(self, s, r, x, rechts=78, gevraagd_onder=False):
        """Stap 1: de aangeduide gegevens (rij r) en wat er gevraagd wordt (rij r + 1, of met gevraagd_onder de keuze
        op de rij eronder, voor een smal vak). Geeft het aantal rijen."""
        m = self.m
        s.put(r, x, "Gegeven:", "dim")
        xx = x + (10 if self.vakken else 9)  # met vakken: onder elkaar met Gevraagd en Plan
        if not self.aangeduid:
            s.put(r, xx, "duid aan wat nodig is (←→ en spatie, klik)"[:max(0, rechts - xx)], "dim")
        for gid in self.aangeduid:
            g = m.gegevens[gid]
            stuk = f"{g.tekst} {'✔' if g.nodig else '(niet nodig)'}"
            if xx + len(stuk) > rechts:
                s.put(r, xx, "…", "dim")
                break
            s.put(r, xx, stuk, "goed" if g.nodig else "dim")
            s.zones.voeg(r, xx, 1, len(stuk), ("gegeven", gid))
            xx += len(stuk) + 3
        s.put(r + 1, x, "Gevraagd:", "dim")
        gy, gx = (r + 2, x + 2) if gevraagd_onder else (r + 1, x + 10)
        if self.gevraagd is None:
            kies = self.fase == LEES and self.onder
            tekst = m.opties[self.optie]
            teller = f"▸ ({self.optie + 1}/{len(m.opties)})"
            if gevraagd_onder and gx + 3 + len(tekst) + len(teller) > rechts:
                tekst = tekst[:max(1, rechts - gx - 4 - len(teller))] + "…"
            s.put(gy, gx, "◂", "accent" if kies else "dim")
            s.put(gy, gx + 2, tekst, self.cursor_rol if kies else "")
            s.put(gy, gx + 3 + len(tekst), teller, "accent" if kies else "dim")
            s.zones.voeg(gy, gx, 1, 1, ("optie", -1))
            s.zones.voeg(gy, gx + 2, 1, len(tekst), ("kies",))
            s.zones.voeg(gy, gx + 3 + len(tekst), 1, 1, ("optie", 1))
        else:
            ok = m.opties[self.gevraagd] == m.gevraagd
            tekst = m.opties[self.gevraagd]
            uitleg = "✔" if ok else "✘ lees de vraag nog eens (←→ = opnieuw kiezen)"
            s.put(gy, gx, tekst, "goed" if ok else "fout")
            ux = gx + 1 + len(tekst)
            if (gevraagd_onder or self.vakken) and ux + len(uitleg) > rechts:
                uitleg = "✔" if ok else "✘ (←→ = opnieuw)"
            s.put(gy, ux, uitleg[:max(1, rechts - ux)] if self.vakken else uitleg, "goed" if ok else "fout")
        return 3 if gevraagd_onder else 2

    def plan_tekst(self):
        return "  ".join(("eerst " if i == 0 else "dan ") + op for i, op in enumerate(self.plan))

    def teken_plan(self, s, r, x, knop_y=None, knop_x=46):
        """Stap 2: het plan op rij r; tijdens de stap de knoppen + − × : op knop_y (standaard dezelfde rij)."""
        if self.plan:
            tekst = self.plan_tekst()
            s.put(r, x, tekst[:30] if self.fase == PLAN and knop_y is None else tekst, "bold")
        elif self.fase == PLAN:
            s.put(r, x, "welke bewerking eerst?", "dim")
        else:
            s.put(r, x, "(mag je overslaan)", "dim")
        if self.fase == PLAN:
            ky, kx = (r if knop_y is None else knop_y), knop_x
            for op in ("+", "−", "×", ":", "omzetten", "⌫"):
                s.put(ky, kx, f"[{op}]", "knop")
                s.zones.voeg(ky, kx, 1, len(op) + 2, ("plan", op))
                kx += len(op) + 3

    def teken_controle(self, s, y, x, rechts=None):
        """Stap 4: de antwoordzin met het vak. Past ze niet tot rechts, dan komt het einde op de rij eronder. Geeft het
        aantal rijen."""
        voor, na = self.m.antwoordzin
        s.put(y, x, voor, "")
        vak = x + len(voor)
        tekst = self.antw
        if self.antw and getattr(self.m, "soort", "getal") == "klok" and (c := klok_cijfers(self.antw)):
            tekst = f"{c[:2]}:{c[2:]}".strip()  # een tijdstip zoals op een digitaal klokje: 16:1_ (#21)
        s.tekstvak(y, vak, tekst, 10, "veld" if self.fase == CONTROLE else "dim", ("fase", CONTROLE))
        rijen = 1
        if rechts is not None and vak + 12 + len(na) > rechts:
            s.put(y + 1, x, na.strip(), "")
            rijen = 2
        else:
            s.put(y, vak + 12, na, "")
        if self.fase == CONTROLE:
            self.cursor_pos = (y, vak + 1 + len(tekst))
        return rijen

    def teken_samenvatting(self, s, y, x, rechts):
        """Stap 1 en 2 in één regel (de schermen met vakken, als het klad onder de vraag staat): de aangeduide getallen
        en het plan; een klik = naar die stap."""
        nodig = [self.m.gegevens[g].tekst for g in self.aangeduid if self.m.gegevens[g].nodig]
        links = "Gegeven: " + (" · ".join(nodig) if nodig else "nog niets aangeduid")
        s.put(y, x, links[:max(0, rechts - x)], "" if nodig else "dim")
        s.zones.voeg(y, x, 1, min(len(links), max(0, rechts - x)), ("fase", LEES))
        px = x + len(links) + 3
        plan = "Plan: " + (self.plan_tekst() if self.plan else "—")
        if px + len(plan) <= rechts:
            s.put(y, px, plan, "" if self.plan else "dim")
            s.zones.voeg(y, px, 1, len(plan), ("fase", PLAN))

    def teken_stappen(self, s, r):
        # 1 Lees: gegeven en gevraagd
        self.kop(s, r, LEES)
        self.teken_lees(s, r, self.x_stap)
        # 2 Plan
        self.kop(s, r + 2, PLAN)
        self.teken_plan(s, r + 2, self.x_stap)
        # 3 Reken: het klad
        self.kop(s, r + 3, REKEN)
        kh = self.klad_h()
        plek = self.kb.teken(s, r + 3, self.x_stap, 54, kh, self.fase == REKEN, ("fase", REKEN))
        if plek:
            self.cursor_pos = plek
        # 4 Controle: de antwoordzin
        yc = r + 3 + kh
        self.kop(s, yc, CONTROLE)
        self.teken_controle(s, yc, self.x_stap)
        # de tip
        if self.tiptekst:
            for i, stuk in enumerate(textwrap.wrap(self.tiptekst, self.breed if self.in_vak else 76)[:2]):
                s.put(yc + 1 + i, self.x0, stuk, "accent")

    def stappen_regels(self, uitslag=None, examen=False):
        """Het vak Stappen (de schermen met vakken): per stap (tekst, rol, klik), ✔ gedaan, ▸ nu, met eronder kort wat
        er al is (bv. "3 van 3", "+ dan :", "2 regels ✔")."""
        m = self.m
        nodig = [k for k, g in m.gegevens.items() if g.nodig]
        gevonden = sum(1 for k in self.aangeduid if k in nodig)
        gevraagd_ok = self.gevraagd is not None and m.opties[self.gevraagd] == m.gevraagd
        klad_ok = bool(self.klad) and all(r.juist is not False for _, r in self.klad)
        gedaan = {LEES: gevraagd_ok and gevonden == len(nodig), PLAN: bool(self.plan), REKEN: bool(self.klad),
                  CONTROLE: uitslag is True}
        kort = {LEES: f"{gevonden} van {len(nodig)}" if self.aangeduid else "",
                PLAN: " dan ".join(self.plan)[:12],
                REKEN: (f"{len(self.klad)} regel{'s' if len(self.klad) != 1 else ''}" + (" ✔" if klad_ok else ""))
                if self.klad else "",
                CONTROLE: "bewaard" if examen and uitslag is not None else ""}
        uit = []
        for fase in (LEES, PLAN, REKEN, CONTROLE):
            plan = VS.STAPPENPLAN[fase]
            if uitslag is None and fase == self.fase:
                teken, rol = "▸", "bold"
            elif fase == CONTROLE and uitslag is not None:
                teken, rol = ("·", "") if examen else ("✔", "goed") if uitslag else ("✘", "fout")
            elif fase == REKEN and uitslag is not None and not examen and (self.extra or {}).get("klad_fout"):
                teken, rol = "!", "accent"
            else:
                teken, rol = ("✔", "goed") if gedaan[fase] else (" ", "dim" if uitslag is None else "")
            uit.append((f"{teken} {plan['nr']} {plan['naam']}", rol, ("fase", fase) if uitslag is None else None))
            if kort[fase]:
                uit.append((f"    {kort[fase]}", "dim", ("fase", fase) if uitslag is None else None))
        return uit

    def teken_uitwerking(self, s, r, uitslag):
        m = self.m
        nodig = [g for g in m.gegevens.values() if g.nodig]
        overbodig = [g for g in m.gegevens.values() if not g.nodig]
        s.put(r, self.x0, "Gegeven:", "bold")
        tekst = "  ·  ".join(f"{g.tekst} ({g.naam})" for g in nodig)
        if len(tekst) > 66:
            tekst = "  ·  ".join(g.tekst for g in nodig)
        if self.in_vak:  # in een vak: alleen wat binnen de rand past
            ruimte = self.rechter - self.x_stap
            s.put(r, self.x_stap, tekst[:ruimte], "")
            rest = ruimte - len(tekst) - 3
            if overbodig and rest > 0:
                s.put(r, self.x_stap + len(tekst) + 3, f"niet nodig: {overbodig[0].tekst}"[:rest], "dim")
        else:
            s.put(r, self.x_stap, tekst[:66], "")
            if overbodig:
                s.put(r, self.x_stap + min(len(tekst), 66) + 3,
                      f"niet nodig: {overbodig[0].tekst}"[:78 - KOP - len(tekst) - 3], "dim")
        s.put(r + 1, self.x0, "Gevraagd:", "bold")
        s.put(r + 1, self.x_stap, m.gevraagd, "")
        s.put(r + 2, self.x0, "Oplossing:", "bold")
        for i, st in enumerate(m.stappen):
            s.put(r + 2 + i, self.x_stap, st.reken, "")
            rest = (self.rechter - self.x_stap if self.in_vak else 78 - KOP) - len(st.reken) - 3
            if rest > 0 or not self.in_vak:
                s.put(r + 2 + i, self.x_stap + len(st.reken) + 3, f"← {st.naam}"[:rest], "dim")
        ya = r + 2 + len(m.stappen)
        s.put(ya, self.x0, "Antwoord:", "bold")
        s.put(ya, self.x_stap, VS.antwoordzin(m, self.v.antwoord), "goed" if uitslag else "")
        for i, regel in enumerate(self.controle_regels()):
            s.put(ya + 1 + i, self.x_stap, regel, "dim")

    def controle_regels(self):
        """'Kan dat? …' onder het antwoord, over hoogstens 2 regels."""
        if not self.m.controle:
            return []
        return textwrap.wrap(f"Kan dat? {self.m.controle[2]}", self.rechter - self.x_stap)[:2]

    def hint_tekst(self):
        hint = self._hint()
        if self.vakken and self.fase != LEES:  # de schermen met vakken: ↑↓ = een andere stap
            hint += " · ↑↓ = andere stap" if self.fase < CONTROLE else " · ↑ = Reken"
        return hint

    def _hint(self):
        if self.fase == LEES:
            return ("←→ = wat wordt er gevraagd? · spatie = kiezen · ↑ = terug naar de getallen"
                    if self.onder else "←→ = naar een getal · spatie = aanduiden · ↓ = gevraagd · a = antwoorden")
        if self.fase == PLAN:
            return "Typ de bewerkingen in volgorde: + - x : (o = omzetten) · Enter = verder"
        if self.fase == REKEN:
            return "Eén stap per regel · typ x voor maal, : voor delen · Enter = nakijken"
        soort = getattr(self.m, "soort", "getal")
        if soort == "klok":
            return "Typ een tijdstip, bv. 11.20 of 1120 (de : komt vanzelf), en druk Enter."
        if soort == "duur":
            return "Typ uren en minuten, bv. 1 u 35 min (of 95 voor 95 minuten), en druk Enter."
        if self.vakken:  # korter: zo past "↑ = Reken" er nog bij
            return "Typ je antwoord (een getal, met een komma), dan Enter."
        return "Typ je antwoord (een getal, met een komma) en druk Enter."

    # ---- toetsen -------------------------------------------------------------------------------------
    def ga(self, fase):
        if self.fase == REKEN and fase % 4 != REKEN:  # weg uit het klad: een halve regel niet kwijt (#22)
            self.kb.rond_af()
            if self.kb.melding:
                self.melding, self.melding_rol = self.kb.melding, self.kb.melding_rol
        self.fase = fase % 4
        self.onder = self.fase == LEES and self.onder
        self.van = None  # Tab terug uit het klad: alleen naar waar je met Tab vandaan kwam

    def toets(self, k):
        if isinstance(k, tuple):
            return self.klik(k)
        if k == HULP:
            self.volgende_tip()
            return None
        if self.vakken and self.toets_vakken(k):
            return None
        if k == TAB:
            self.ga(self.fase + 1)
            return None
        if k == getattr(curses, "KEY_BTAB", -99):
            self.ga(self.fase - 1)
            return None
        ch = teken_van(k)
        if self.fase in (LEES, PLAN):
            if ch in ("a", "A") and self.fase == LEES:
                self.ga(CONTROLE)
                return None
            if ch and ch.isdigit():  # een getal typen = meteen in het klad
                self.ga(REKEN)
        if self.fase == LEES:
            return self.toets_lees(k, ch)
        if self.fase == PLAN:
            return self.toets_plan(k, ch)
        if self.fase == REKEN:
            return self.toets_reken(k, ch)
        return self.toets_antwoord(k, ch)

    def toets_vakken(self, k):
        """De schermen met vakken: Tab = naar het klad (stap 3) en terug naar waar je was; ↑↓ = de vorige/volgende stap
        (in stap 1 eerst naar Gevraagd); ←→ blijven binnen een stap. Geeft True als de toets hier gebruikt is."""
        if k == TAB:
            if self.fase == REKEN:
                fase, onder = self.van or (CONTROLE, False)
                self.ga(fase)
                self.onder = onder
            else:
                van = (self.fase, self.onder)
                self.ga(REKEN)
                self.van = van
            return True
        if k == getattr(curses, "KEY_BTAB", -99):
            return True  # Shift-Tab doet niets meer (de vader, 4/12)
        if self.fase == LEES:
            return False  # ↑↓ in stap 1: zie toets_lees (↓ = Gevraagd, dan stap 2)
        if k == curses.KEY_UP:
            vorige = self.fase - 1
            self.ga(vorige)
            self.onder = vorige == LEES
            return True
        if k == curses.KEY_DOWN:
            if self.fase < CONTROLE:
                self.ga(self.fase + 1)
            return True
        return False

    def klik(self, k):
        soort = k[0]
        if soort == "fase":
            self.ga(k[1])
        elif soort == "gegeven":
            self.ga(LEES)
            self.onder = False
            self.cur = self.ids.index(k[1])
            self.duid_aan()
        elif soort == "optie":
            self.ga(LEES)
            self.onder = True
            self.optie = (self.optie + k[1]) % len(self.m.opties)
            if self.gevraagd is not None and self.m.opties[self.gevraagd] != self.m.gevraagd:
                self.gevraagd = None
        elif soort == "kies":
            self.ga(LEES)
            self.onder = True
            self.kies_gevraagd()
        elif soort == "plan":
            self.ga(PLAN)
            if k[1] == "⌫":
                self.plan = self.plan[:-1]
            elif len(self.plan) < 5:
                self.plan.append(k[1])
        elif soort == "klad":
            self.ga(REKEN)
            self.kb.haal_terug(k[1])
        return None

    def toets_lees(self, k, ch):
        if k == curses.KEY_DOWN:
            if self.onder:
                self.ga(PLAN)
            self.onder = not self.onder and self.fase == LEES
            return None
        if k == curses.KEY_UP:
            self.onder = False
            return None
        if k in (curses.KEY_LEFT, curses.KEY_RIGHT):
            stap = -1 if k == curses.KEY_LEFT else 1
            if self.onder:
                self.optie = (self.optie + stap) % len(self.m.opties)
                if self.gevraagd is not None and self.m.opties[self.gevraagd] != self.m.gevraagd:
                    self.gevraagd = None  # fout gekozen: opnieuw kiezen
            elif self.ids:
                self.cur = (self.cur + stap) % len(self.ids)
            return None
        if ch == " ":
            if self.onder:
                self.kies_gevraagd()
            else:
                self.duid_aan()
            return None
        if k in ENTER:
            if self.onder or self.gevraagd is not None and self.m.opties[self.gevraagd] != self.m.gevraagd:
                self.onder = True
                self.kies_gevraagd()
            elif self.gevraagd is None:
                self.onder = True
            else:
                self.ga(PLAN)
        return None

    def duid_aan(self):
        if not self.ids:
            return
        gid = self.ids[self.cur]
        if gid in self.aangeduid:
            self.aangeduid.remove(gid)
            self.melding = ""
            return
        self.aangeduid.append(gid)
        g = self.m.gegevens[gid]
        if g.nodig:
            self.melding, self.melding_rol = f"✔ {g.tekst}: {g.naam}.", "goed"
        else:
            self.melding, self.melding_rol = f"! {g.tekst} ({g.naam}) heb je niet nodig. Spatie = weer weg.", "accent"
        nodig = [k for k, x in self.m.gegevens.items() if x.nodig]
        if all(n in self.aangeduid for n in nodig) and self.gevraagd is None:
            self.melding += " Kies nu wat er gevraagd wordt (↓)."

    def kies_gevraagd(self):
        if self.gevraagd is not None and self.m.opties[self.gevraagd] != self.m.gevraagd:
            self.gevraagd = None  # opnieuw kiezen
            return
        self.gevraagd = self.optie
        ok = self.m.opties[self.optie] == self.m.gevraagd
        if self.gevraagd_eerst is None:
            self.gevraagd_eerst = ok
        if ok:
            self.melding, self.melding_rol = "✔ Dat wordt er gevraagd. Tab = verder naar het plan.", "goed"
            self.onder = False
        else:
            self.melding, self.melding_rol = "✘ Lees de vraag (de laatste zin) nog eens.", "fout"

    def toets_plan(self, k, ch):
        if k in BACKSPACE:
            self.plan = self.plan[:-1]
        elif ch in PLAN_TOETS and len(self.plan) < 5:
            self.plan.append(PLAN_TOETS[ch])
        elif k in ENTER:
            self.ga(REKEN)
        return None

    def toets_reken(self, k, ch):
        self.kb.melding = ""
        if self.kb.toets(k, ch, self.klad_breed) == LEEG_ENTER:
            self.ga(CONTROLE)
        elif self.kb.melding:
            self.melding, self.melding_rol = self.kb.melding, self.kb.melding_rol
        return None

    def toets_antwoord(self, k, ch):
        if k in BACKSPACE:
            self.antw = self.antw[:-1]
            return None
        if k in ENTER:
            return self.controleer()
        if ch and ch in ANTW_TEKENS and len(self.antw) < 10:
            if getattr(self.m, "soort", "getal") == "klok" and klok_cijfers(self.antw + ch) is None:
                return None  # een tijdstip: alleen wat er een kan worden (zoals op het digitale klokje, #21)
            self.antw += ch
            self.melding = ""
        return None

    # ---- nakijken ------------------------------------------------------------------------------------
    def controleer(self):
        if not self.antw.strip():
            self.melding, self.melding_rol = "Typ eerst je antwoord.", "fout"
            return None
        getal = self.o.lees_vraag(self.v, self.antw)
        if getal is None:
            self.melding, self.melding_rol = {"klok": "Typ een tijdstip, bv. 11.20.",
                                              "duur": "Typ bv. 1 u 35 min (minuten: hoogstens 59)."}.get(
                getattr(self.m, "soort", "getal"), "Typ een getal, bv. 7,60."), "fout"
            return None
        juist = self.o.nakijken(self.v, getal)
        analyse = VS.analyseer_klad(self.m, [r for _, r in self.klad])
        if not juist and self.eerste is None and self.tweede_kans:
            # eerste poging fout: een hulpje en klad maken
            self.eerste = self.antw.strip()
            d = self.o.diagnose(self.v, getal)
            hulp = d[1] if d else "Dat is nog niet juist."
            if not self.klad:
                hulp += " Maak eens klad: duid eerst de gegevens aan en reken stap voor stap."
                self.ga(LEES)
            else:
                hulp += " Kijk je klad nog eens na." + (f" {analyse['eerste'][2]}" if analyse["eerste"] else "")
                self.ga(REKEN)
            self.melding, self.melding_rol = "! " + hulp, "accent"
            self.antw = ""
            return None
        if not juist:
            self.diagnose = self.o.diagnose(self.v, getal) or (
                (analyse["eerste"][1], analyse["eerste"][2]) if analyse["eerste"] else None)
        klad_ok = bool(self.klad) and analyse["eerste"] is None and analyse["compleet"]
        self.extra = {"vraagstuk": 1, "tips": self.tips, "eerste_fout": self.eerste,
                      "klad": [t for t, _ in self.klad], "klad_ok": klad_ok, "aangeduid": list(self.aangeduid),
                      "gevraagd_ok": self.gevraagd_eerst, "plan": " ".join(self.plan),
                      "klad_fout": analyse["eerste"][1] if analyse["eerste"] else None}
        self.uitleg_na = self.maak_uitleg(juist, klad_ok, analyse)
        return self.antw.strip(), getal

    def maak_uitleg(self, juist, klad_ok, analyse):
        uit = []
        if juist:
            if klad_ok:
                uit.append("Je klad is helemaal juist. Netjes gewerkt!")
            elif not self.klad:
                uit.append("Juist, zonder klad! Bij moeilijkere vraagstukken helpt klad om niets te vergeten.")
            elif analyse["eerste"]:
                uit.append(f"Juist antwoord! Maar kijk nog eens naar je klad. {analyse['eerste'][2]}")
            elif not analyse["compleet"]:
                uit.append("Juist antwoord, maar laat ook je tussenstappen zien in je klad.")
            if self.eerste is not None:
                uit.append(f"Eerst schreef je {self.eerste}: knap dat je het daarna zelf vond.")
        elif analyse["eerste"]:
            uit.append(analyse["eerste"][2])
        uit += [f"Waarom? {st.waarom}" for st in self.m.stappen][:3]
        return uit

    # ---- tips ----------------------------------------------------------------------------------------
    def volgende_tip(self):
        if self.tips >= 4:
            self.tiptekst = "Meer tips zijn er niet. Probeer iets en kijk na het nakijken naar de uitleg."
            return
        self.tips += 1
        m = self.m
        if self.tips == 1:
            self.tiptekst = ("Tip 1: de belangrijke woorden en de getallen die je nodig hebt, zijn nu aangeduid in "
                             "het verhaal.")
        elif self.tips == 2:
            self.tiptekst = f"Tip 2: gevraagd is {m.gevraagd}" + (f" (in {m.eenheid})." if m.eenheid else ".")
        elif self.tips == 3:
            rest = [OPWOORD.get(st.op, st.op) for st in m.stappen[1:]]
            self.tiptekst = "Tip 3: " + m.stappen[0].hint + (f" Daarna: {', dan '.join(rest)}." if rest else "")
        else:
            analyse = VS.analyseer_klad(m, [r for _, r in self.klad])
            nodig = [k for k, g in m.gegevens.items() if g.nodig]
            if analyse["eerste"]:
                self.tiptekst = "Tip 4: " + analyse["eerste"][2]
            elif not all(n in self.aangeduid for n in nodig):
                self.tiptekst = "Tip 4: je hebt nog niet alle getallen aangeduid die je nodig hebt (stap 1)."
            elif not self.klad:
                self.tiptekst = f"Tip 4: begin je klad (stap 3) met {m.stappen[0].naam}."
            else:
                ontbreekt = [st.naam for st in m.stappen if st.id not in analyse["gedekt"]]
                self.tiptekst = ("Tip 4: je klad ziet er goed uit. Nog uit te rekenen: " + ", ".join(ontbreekt) + "."
                                 if ontbreekt else "Tip 4: je klad is klaar. Schrijf je antwoord in stap 4.")
        if len(textwrap.wrap(self.tiptekst + " Nog eens F1: je spiekbrief.", 76)) <= 2:
            self.tiptekst += " Nog eens F1: je spiekbrief."

    @property
    def tips_op(self):
        """Alle tips gegeven: de Oefenaar opent dan bij ? de spiekbrief (#20)."""
        return self.tips >= 4

    def spiekbrief_bekeken(self):
        self.tips += 1  # telt als een tip (voor de punten)

    def hulp(self, o):
        return self.tiptekst

    def rijen(self):
        return []

    extra = None


INVOER = {"vraagstuk": VraagstukInvoer}


# ---- de Speurneus en de keuzevragen (schatten, kan dat kloppen?) ------------------------------------------

def teken_kader(s, y, lijnen, sleutels=False, titel="Het verhaal", x0=X):
    """Het verhaal in een kader (zonder aanduiden). Geeft de hoogte."""
    breed = VS.BREEDTE + 4
    s.put(y, x0, f"┌ {titel} " + "─" * (breed - 4 - len(titel)) + "┐", "dim")
    for i, regel in enumerate(lijnen):
        yy = y + 1 + i
        s.put(yy, x0, "│", "dim")
        s.put(yy, x0 + breed - 1, "│", "dim")
        x = x0 + 2
        for woord in regel:
            for tekst, gid, sleutel in woord:
                s.put(yy, x, tekst, "bold" if gid else "accent" if sleutel and sleutels else "")
                x += len(tekst)
            x += 1
    s.put(y + len(lijnen) + 1, x0, "└" + "─" * (breed - 2) + "┘", "dim")
    return len(lijnen) + 2


class _MetTip(Plaats):
    uitwerking = True  # na het nakijken tonen wat juist was; zonder hulp (een examen) niet: dat zet de Oefenaar
    x0 = X
    """Een invoer-object dat zelf de tip toont (onderaan) en bewaart of er een tip gebruikt werd."""
    eigen_tekst = True
    eigen_tip = True
    tip_aan = False

    @property
    def tips_op(self):
        """De tip is gegeven: de Oefenaar opent dan bij ? de spiekbrief (#20)."""
        return self.tip_aan

    def spiekbrief_bekeken(self):
        pass  # de tip telt al

    def tip_h(self):
        return 1 if self.tip_aan else 0

    def teken_tip(self, s, y):
        if self.tip_aan:
            s.put(y, self.x0, ("Tip: " + self.o.tip(self.v))[:76], "accent")

    def bewaar(self):
        self.extra = {"tips": 1} if self.tip_aan else None


class SpeurInvoer(_MetTip):
    """Kies de foute regel (of 'alles is juist'), en dan waarom (a, b of c)."""
    HINT_REGEL = "↑↓ = kies een regel · Enter = hier zit de fout (of kies 'Alles is juist')"
    geen_tweede_kans = True  # kiezen: raden is te makkelijk

    def __init__(self, v, o):
        self.v, self.o, self.m = v, o, v.model
        self.lijnen = V.regels(self.m.verhaal.zinnen, VS.BREEDTE)
        self.n = len(self.m.regels)
        self.sel, self.regel, self.reden = 1, None, 0   # sel: 1..n, of 0 = alles juist
        self.melding, self.melding_rol = "", "fout"
        self.fouten, self.diagnose, self.cursor_pos = 0, None, None
        self.uitleg_na, self.extra = [], None
        self.hint = self.HINT_REGEL

    def hoogte(self, nagekeken=False):
        return len(self.lijnen) + 2 + 1 + self.n + (1 if self.regel is None and not nagekeken else 0) + \
            (4 if self.regel and not nagekeken else 0) + (0 if nagekeken else self.tip_h())

    def knoppen(self):
        return [("↑↓", "kiezen", None), ("Enter", "ok", 10), ("F1", "spiekbrief" if self.tip_aan else "tip", HULP),
                ("Esc", "stoppen", ESC)]

    def teken(self, s, y, uitslag=None, hulp=False):
        bezig = uitslag is None
        r = y + teken_kader(s, y, self.lijnen, x0=self.x0)
        s.put(r, self.x0, f"{self.m.wie} loste het zo op. Zit er een fout in?", "bold")
        for i, tekst in enumerate(self.m.regels, 1):
            yy = r + i
            gekozen = self.regel == i or (self.regel is None and bezig and self.sel == i)
            teken = " "
            rol = "cursor" if gekozen and bezig else ""
            if not bezig and not self.uitwerking:  # een examen: alleen wat het kind koos
                teken = "•" if self.regel == i else " "
            elif not bezig:
                if i == self.m.fout:
                    teken, rol = "✘", "fout"
                elif self.regel == i:
                    teken, rol = "?", "accent"
            s.put(yy, self.x0 + 2, f"{i}. {teken} {tekst}"[:NAAST_MAATJE if yy <= MAATJE_ONDER else 76], rol)
            if bezig and self.regel is None:
                s.zones.voeg(yy, self.x0, 1, 76, ("regel", i))
        yy = r + self.n + 1
        if bezig and self.regel is None:
            s.put(yy, self.x0 + 2, "0.   Alles is juist!", "cursor" if self.sel == 0 else "goed")
            s.zones.voeg(yy, self.x0, 1, 30, ("regel", 0))
        elif bezig:
            s.put(yy, self.x0, f"Wat ging er mis in regel {self.regel}?", "bold")
            for j, reden in enumerate(self.m.redenen):
                s.put(yy + 1 + j, self.x0 + 2, f"{'abc'[j]}) {reden}"[:76], "cursor" if self.reden == j else "")
                s.zones.voeg(yy + 1 + j, self.x0, 1, 76, ("reden", j))
            yy += 3
        if bezig:
            self.teken_tip(s, yy + 1)

    def toets(self, k):
        if k == HULP:
            self.tip_aan = True
            return None
        if isinstance(k, tuple):
            if k[0] == "regel":
                self.sel = k[1]
                return self.kies_regel()
            if k[0] == "reden":
                self.reden = k[1]
                return self.klaar()
            if k[0] == "terug":  # een klik op stap 1 of op de gekozen regel: zoals Backspace
                self.andere_regel()
            return None
        ch = teken_van(k)
        if self.regel is None:
            if k in (curses.KEY_UP, curses.KEY_DOWN):
                volgorde = list(range(1, self.n + 1)) + [0]
                i = volgorde.index(self.sel) + (1 if k == curses.KEY_DOWN else -1)
                self.sel = volgorde[i % len(volgorde)]
            elif ch and ch.isdigit() and int(ch) <= self.n:
                self.sel = int(ch)
                return self.kies_regel()
            elif k in ENTER:
                return self.kies_regel()
            return None
        if k in (curses.KEY_UP, curses.KEY_DOWN):
            self.reden = (self.reden + (1 if k == curses.KEY_DOWN else -1)) % len(self.m.redenen)
        elif ch and ch.lower() in "abc"[:len(self.m.redenen)]:
            self.reden = "abc".index(ch.lower())
            return self.klaar()
        elif k in ENTER:
            return self.klaar()
        elif k in BACKSPACE:
            self.andere_regel()
        return None

    def andere_regel(self):
        """Toch een andere regel kiezen (Backspace, of een klik): terug naar stap 1, met de hint van stap 1."""
        self.regel = None
        self.hint = self.HINT_REGEL

    def vak_regels(self, breed, uitslag=None, kort=False):
        """De schermen met vakken: wat onder het verhaal komt, als (tekst, rol, klik) per rij, gebroken op breed.
        kort: als het vak te klein is (eens een regel gekozen: alleen die regel, geen lege rijen)."""
        bezig, m = uitslag is None, self.m
        uit = [(stuk, "bold", None) for stuk in textwrap.wrap(f"{m.wie} loste het zo op. Zit er een fout in?", breed)]
        if not kort:
            uit.append(("", "", None))
        for i, tekst in enumerate(m.regels, 1):
            if kort and bezig and self.regel is not None and i != self.regel:
                continue
            gekozen = self.regel == i or (self.regel is None and bezig and self.sel == i)
            teken, rol = ("▸", "bold") if gekozen and bezig else (" ", "")
            if not bezig and not self.uitwerking:  # een examen: alleen wat het kind koos
                teken = "•" if self.regel == i else " "
            elif not bezig:
                if i == m.fout:
                    teken, rol = "✘", "fout"
                elif self.regel == i:
                    teken, rol = "?", "accent"
            actie = ("regel", i) if bezig and self.regel is None else ("terug",) if bezig else None
            for j, stuk in enumerate(textwrap.wrap(tekst, breed - 5) or [""]):
                uit.append(((f"{teken} {i}  " if j == 0 else "     ") + stuk, rol, actie))
        if bezig and self.regel is None:
            uit.append((f"{'▸' if self.sel == 0 else ' '} 0  Alles is juist!", "bold" if self.sel == 0 else "goed",
                        ("regel", 0)))
        elif bezig:
            if not kort:
                uit.append(("", "", None))
            uit.append((f"Wat ging er mis in regel {self.regel}?", "bold", None))
            for j, reden in enumerate(m.redenen):
                for k, stuk in enumerate(textwrap.wrap(f"{'abc'[j]}) {reden}", breed - 2, subsequent_indent="   ")):
                    uit.append(((("▸ " if self.reden == j else "  ") if k == 0 else "  ") + stuk,
                                "bold" if self.reden == j else "", ("reden", j)))
        return uit

    def stappen_regels(self, uitslag=None, examen=False):
        """Het vak Stappen: 1 Welke regel? en 2 Waarom fout? (✔ gedaan, ▸ nu; na het nakijken ✔ of ✘)."""
        m = self.m
        if uitslag is None:
            een = ("✔", "goed") if self.regel else ("▸", "bold")
            twee = ("▸", "bold") if self.regel else (" ", "dim")
        elif examen:
            een, twee = ("·", ""), ((" ", "") if self.sel == 0 else ("·", ""))
        else:
            regel_ok = (self.sel == 0 and not m.fout) or (self.regel is not None and self.regel == m.fout)
            een = ("✔", "goed") if regel_ok else ("✘", "fout")
            twee = ((" ", "") if self.sel == 0 or self.regel is None or not regel_ok else
                    ("✔", "goed") if self.reden == m.reden else ("✘", "fout"))
        uit = [(f"{een[0]} 1 Welke regel?", een[1], ("terug",) if uitslag is None and self.regel else None)]
        if self.regel:
            uit.append((f"    regel {self.regel}", "dim", None))
        elif uitslag is not None and self.sel == 0:
            uit.append(("    alles juist", "dim", None))
        uit.append((f"{twee[0]} 2 Waarom fout?", twee[1], None))
        return uit

    def kies_regel(self):
        if self.sel == 0:
            return self.klaar()
        self.regel = self.sel
        self.melding, self.melding_rol = "", "fout"
        self.hint = "↑↓ of a, b, c = kies de reden · Enter = ok · Backspace = een andere regel"
        return None

    def klaar(self):
        antwoord = "0" if self.sel == 0 else f"{self.regel}{'abc'[self.reden]}"
        tekst = "alles is juist" if self.sel == 0 else f"regel {self.regel}, reden {'abc'[self.reden]}"
        self.uitleg_na = [self.m.uitleg] if self.m.fout else []
        self.bewaar()
        return tekst, antwoord

    def hulp(self, o):
        return o.tip(self.v)

    def rijen(self):
        return []


class KeuzeInvoer(_MetTip):
    """Een vraag bij een verhaal met 2 of 3 keuzes (a, b, c): typen, ↑↓ en Enter, of klikken."""
    geen_tweede_kans = True  # kiezen: raden is te makkelijk

    def __init__(self, v, o):
        self.v, self.o, self.m = v, o, v.model
        self.lijnen = V.regels(self.m.verhaal.zinnen, VS.BREEDTE)
        self.vraag = textwrap.wrap(self.m.vraag, NAAST_MAATJE)[:3]
        self.sel, self.gekozen = 0, None
        self.melding, self.melding_rol = "", "fout"
        self.fouten, self.diagnose, self.cursor_pos = 0, None, None
        self.uitleg_na, self.extra = [], None
        letters = ", ".join("abc"[:len(self.m.opties)])
        self.hint = f"{letters} (of ↑↓ en Enter, of klik) = kies"

    def hoogte(self, nagekeken=False):
        return len(self.lijnen) + 2 + len(self.vraag) + 1 + len(self.m.opties) + (0 if nagekeken else self.tip_h())

    def knoppen(self):
        return [("↑↓", "kiezen", None), ("Enter", "ok", 10), ("F1", "spiekbrief" if self.tip_aan else "tip", HULP),
                ("Esc", "stoppen", ESC)]

    def teken(self, s, y, uitslag=None, hulp=False):
        bezig = uitslag is None
        r = y + teken_kader(s, y, self.lijnen, x0=self.x0)
        for i, regel in enumerate(self.vraag):
            s.put(r + i, self.x0, regel, "bold")
        r += len(self.vraag) + 1
        for j, optie in enumerate(self.m.opties):
            teken, rol = " ", "cursor" if bezig and self.sel == j else ""
            if not bezig and not self.uitwerking:  # een examen: alleen wat het kind koos
                teken = "•" if j == self.gekozen else " "
            elif not bezig:
                if j == self.m.juist:
                    teken, rol = "✔", "goed"
                elif j == self.gekozen:
                    teken, rol = "✘", "fout"
            s.put(r + j, self.x0 + 2, f"{teken} {'abc'[j]}) {optie}", rol)
            if bezig:
                s.zones.voeg(r + j, self.x0, 1, 60, ("optie", j))
        if bezig:
            self.teken_tip(s, r + len(self.m.opties))

    def toets(self, k):
        if k == HULP:
            self.tip_aan = True
            return None
        if isinstance(k, tuple):
            if k[0] == "optie":
                self.sel = k[1]
                return self.klaar()
            return None
        ch = teken_van(k)
        if k in (curses.KEY_UP, curses.KEY_DOWN):
            self.sel = (self.sel + (1 if k == curses.KEY_DOWN else -1)) % len(self.m.opties)
        elif ch and ch.lower() in "abc"[:len(self.m.opties)]:
            self.sel = "abc".index(ch.lower())
            return self.klaar()
        elif k in ENTER:
            return self.klaar()
        return None

    def vak_regels(self, breed, uitslag=None, kort=False):
        """De schermen met vakken: de vraag en de keuzes onder het verhaal, als (tekst, rol, klik) per rij."""
        bezig = uitslag is None
        uit = [(stuk, "bold", None) for stuk in textwrap.wrap(self.m.vraag, breed)]
        if not kort:
            uit.append(("", "", None))
        for j, optie in enumerate(self.m.opties):
            teken, rol = ("▸", "bold") if bezig and self.sel == j else (" ", "")
            if not bezig and not self.uitwerking:  # een examen: alleen wat het kind koos
                teken = "•" if j == self.gekozen else " "
            elif not bezig:
                if j == self.m.juist:
                    teken, rol = "✔", "goed"
                elif j == self.gekozen:
                    teken, rol = "✘", "fout"
            for k, stuk in enumerate(textwrap.wrap(f"{'abc'[j]}) {optie}", breed - 2, subsequent_indent="   ")):
                uit.append(((f"{teken} " if k == 0 else "  ") + stuk, rol, ("optie", j) if bezig else None))
        return uit

    def klaar(self):
        self.gekozen = self.sel
        self.uitleg_na = list(self.m.uitleg)
        self.bewaar()
        return f"{'abc'[self.sel]}) {self.m.opties[self.sel]}", "abc"[self.sel]

    def hulp(self, o):
        return o.tip(self.v)

    def rijen(self):
        return []


INVOER.update({"speur": SpeurInvoer, "keuze": KeuzeInvoer})
