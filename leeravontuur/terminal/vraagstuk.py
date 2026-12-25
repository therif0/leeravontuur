"""Een vraagstuk oplossen in 4 stappen (Oplossen): Lees (gegeven en gevraagd), Plan, Reken (klad) en Controle (antwoord).

Een invoer-object voor terminal/oefenaar.py (zie terminal/rooster.py), met een paar extra's:
  extra        wat er bij het antwoord bewaard wordt (tips, klad, eerste poging …), ook voor de punten
  uitleg_na    de uitleg na het nakijken (in de plaats van Onderwerp.uitleg)
Meteen antwoorden mag. Is dat fout, dan krijgt het kind één keer een hulpje en de vraag om klad te maken.
"""

import curses

from ..kern import verhaal as V
from ..kern.werkwijze import (KLAD_NAKIJKEN, LEEG, VRAAGSTUK_ANDERE_STAP, VRAAGSTUK_HINTS, VRAAGSTUK_NAAR_REKEN, VRAAGSTUK_ONLEESBAAR, ander_voorbeeld,
                              zonder_nakijken)
from ..kern.wiskunde import vraagstukken as VS
from ..kern.wiskunde.grootheden import klok_cijfers
from .invoer import Plaats
from .kladblad import LEEG_ENTER, Kladblad
from .scherm import BACKSPACE, ENTER, ENTER_TOETS, ESC, HULP, TAB, teken_van

X = 2                       # linkerrand
LEES, PLAN, REKEN, CONTROLE = range(4)
PLAN_TOETS = {"+": "+", "-": "−", "−": "−", "x": "×", "X": "×", "*": "×", ":": ":", "/": ":", "o": "omzetten"}
ANTW_TEKENS = set("0123456789,.€ -:umin")  # ook 11.20 en 1 u 35 min


class VraagstukInvoer(Plaats):
    x0 = X                      # de linkerkant (het verhaal, de namen van de stappen)

    geen_tweede_kans = True  # een eigen tweede kans per stap
    uitwerking = True        # na het nakijken de oplossing tonen; zonder hulp (een examen) niet: dat zet de Oefenaar
    tweede_kans = True       # de eigen tweede kans (een hulpje en klad maken); een examen: uit (zet de Oefenaar)
    aantal_tips = VS.AANTAL_TIPS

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

    # ---- in een toets ---
    def zet_stil(self):
        super().zet_stil()
        self.kb.stil = True

    @property
    def enter_bewaart(self):
        return self.fase == CONTROLE

    def naar_antwoord(self):
        self.ga(CONTROLE)

    # ---- vorm ----------------------------------------------------------------------------------------
    def knoppen(self):
        k = [("Tab", ("uit het klad" if self.fase == REKEN else "klad") if self.vakken else "volgende stap", TAB)]
        if self.fase == LEES:
            k.append(("Spatie", "aanduiden" if not self.onder else "kiezen", ord(" ")))
        k.append(("F1", "leerstof" if self.tips_op else f"tip ({max(0, self.aantal_tips - self.tips)} over)", HULP))
        k.append(("Enter", "controleren" if self.fase == CONTROLE else "ok", ENTER_TOETS))
        return k + [("Esc", "stoppen", ESC)]

    # ---- tekenen -------------------------------------------------------------------------------------
    def jouw_antwoordzin(self):
        voor, na = self.m.antwoordzin
        return f"{voor}{self.antw.strip()}{na}"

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
                            rol = "accent2" if self.stil else "goedvak" if gid in nodig else "foutvak"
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
            stuk = g.tekst if self.stil else f"{g.tekst} {'✔' if g.nodig else '(niet nodig)'}"
            if xx + len(stuk) > rechts:
                s.put(r, xx, "…", "dim")
                break
            s.put(r, xx, stuk, "accent2" if self.stil else "goed" if g.nodig else "dim")
            s.zones.voeg(r, xx, 1, len(stuk), ("gegeven", gid))
            xx += len(stuk) + 3
        s.put(r + 1, x, "Gevraagd:", "dim")
        gy, gx = (r + 2, x + 2) if gevraagd_onder else (r + 1, x + 10)
        if self.gevraagd is None:
            kies = self.fase == LEES and self.onder
            tekst = m.opties[self.optie]
            teller = f"▸ ({self.optie + 1}/{len(m.opties)})"
            if gevraagd_onder and gx + 3 + len(tekst) + len(teller) > rechts:
                tekst = tekst[:max(1, rechts - gx - 4 - len(teller))].rstrip(" ,") + "…"
            s.put(gy, gx, "◂", "accent" if kies else "dim")
            s.put(gy, gx + 2, tekst, self.cursor_rol if kies else "")
            s.put(gy, gx + 3 + len(tekst), teller, "accent" if kies else "dim")
            s.zones.voeg(gy, gx, 1, 1, ("optie", -1))
            s.zones.voeg(gy, gx + 2, 1, len(tekst), ("kies",))
            s.zones.voeg(gy, gx + 3 + len(tekst), 1, 1, ("optie", 1))
        else:
            ok = self.gevraagd_mis is False
            tekst = m.opties[self.gevraagd]
            if self.stil:
                s.put(gy, gx, tekst, "accent2")
                return 3 if gevraagd_onder else 2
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

    def stappen_regels(self, uitslag=None, examen=False):
        """Het vak Stappen (de schermen met vakken): per stap (tekst, rol, klik), ✔ gedaan, ▸ nu, met eronder kort wat
        er al is (bv. "3 van 3", "+ dan :", "2 regels ✔")."""
        m = self.m
        nodig = [k for k, g in m.gegevens.items() if g.nodig]
        gevonden = sum(1 for k in self.aangeduid if k in nodig)
        gevraagd_ok = self.gevraagd_mis is False
        klad_ok = bool(self.klad) and all(r.juist is not False for _, r in self.klad)
        gelezen = self.gevraagd is not None and bool(self.aangeduid) if self.stil else \
            gevraagd_ok and gevonden == len(nodig)
        gedaan = {LEES: gelezen, PLAN: bool(self.plan), REKEN: bool(self.klad),
                  CONTROLE: uitslag is True}
        kort = {LEES: "" if self.stil or not self.aangeduid else f"{gevonden} van {len(nodig)}",
                PLAN: " dan ".join(self.plan)[:12],
                REKEN: (f"{len(self.klad)} regel{'s' if len(self.klad) != 1 else ''}" + (" ✔" if klad_ok and not self.stil else ""))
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
                teken, rol = (("•", "") if self.stil else ("✔", "goed")) if gedaan[fase] else (" ", "dim" if uitslag is None else "")
            uit.append((f"{teken} {plan['nr']} {plan['naam']}", rol, ("fase", fase) if uitslag is None else None))
            if kort[fase]:
                uit.append((f"    {kort[fase]}", "dim", ("fase", fase) if uitslag is None else None))
        return uit

    def hint_tekst(self):
        """De hint van de stap van nu (de teksten in kern/werkwijze.py, VRAAGSTUK_HINTS)."""
        hint = ander_voorbeeld(VRAAGSTUK_HINTS[self._hint()], self.v.verwacht)
        if self.vakken and self.fase != LEES:  # de schermen met vakken: ↑↓ = een andere stap
            hint += VRAAGSTUK_ANDERE_STAP if self.fase < CONTROLE else VRAAGSTUK_NAAR_REKEN
        return zonder_nakijken(hint) if self.stil else hint

    def _hint(self):
        """Welke hint: de sleutel in VRAAGSTUK_HINTS."""
        if self.fase == LEES:
            return "lees_gevraagd" if self.onder else "lees"
        if self.fase == PLAN:
            return "plan"
        if self.fase == REKEN:
            return "reken"
        soort = getattr(self.m, "soort", "getal")
        if soort in ("klok", "duur"):
            return soort
        return "getal_kort" if self.vakken else "getal"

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
            return True  # Shift-Tab doet niets meer (de ontwikkelaar, 4/12)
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
            if self.nog_kiezen:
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

    @property
    def gevraagd_mis(self):
        """Koos het kind bij Gevraagd iets anders dan wat er gevraagd wordt? None = nog niets gekozen."""
        return None if self.gevraagd is None else self.m.opties[self.gevraagd] != self.m.gevraagd

    @property
    def nog_kiezen(self):
        """Mag het kind bij Gevraagd opnieuw kiezen? Oefenen: alleen als het fout is. Een toets: altijd."""
        return bool(self.gevraagd_mis) or self.stil and self.gevraagd is not None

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
                if self.nog_kiezen:
                    self.gevraagd = None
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
            if self.onder or self.gevraagd_mis and not self.stil:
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
        if self.stil:
            return
        g = self.m.gegevens[gid]
        if g.nodig:
            self.melding, self.melding_rol = f"✔ {g.tekst}: {g.naam}.", "goed"
        else:
            self.melding, self.melding_rol = f"! {g.tekst} ({g.naam}) heb je niet nodig. Spatie = weer weg.", "accent"
        nodig = [k for k, x in self.m.gegevens.items() if x.nodig]
        if all(n in self.aangeduid for n in nodig) and self.gevraagd is None:
            self.melding += " Kies nu wat er gevraagd wordt (↓)."

    def kies_gevraagd(self):
        if self.nog_kiezen:
            self.gevraagd = None  # opnieuw kiezen
            return
        self.gevraagd = self.optie
        ok = self.m.opties[self.optie] == self.m.gevraagd
        if self.gevraagd_eerst is None:
            self.gevraagd_eerst = ok
        if self.stil:
            self.onder = False
            return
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
            self.melding, self.melding_rol = LEEG, "fout"
            return None
        getal = self.o.lees_vraag(self.v, self.antw)
        if getal is None:
            tekst = VRAAGSTUK_ONLEESBAAR.get(getattr(self.m, "soort", "getal"), VRAAGSTUK_ONLEESBAAR["getal"])
            self.melding, self.melding_rol = ander_voorbeeld(tekst, self.v.verwacht), "fout"
            return None
        juist = self.o.nakijken(self.v, getal)
        analyse = VS.analyseer_klad(self.m, [r for _, r in self.klad])
        if not juist and self.eerste is None and self.tweede_kans:
            # eerste poging fout: een hulpje en klad maken
            self.eerste = self.antw.strip()
            hulp = self.o.hint_bij_fout(self.v, self.o.diagnose(self.v, getal))
            if not self.klad:
                hulp += " Maak eens klad: duid eerst de gegevens aan en reken stap voor stap."
                self.ga(LEES)
            else:
                hulp += KLAD_NAKIJKEN + (f" {analyse['eerste'][2]}" if analyse["eerste"] else "")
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
        if self.tips >= self.aantal_tips:
            self.tiptekst = VS.GEEN_TIPS_MEER
            return
        self.tips += 1
        self.tiptekst = VS.tip(self.m, self.tips, [r for _, r in self.klad], self.aangeduid)

    @property
    def tip_getoond(self):
        """Het nummer in de rand van het vak Tip ("Tip 2 van 4")."""
        return min(self.tips, self.aantal_tips)

    @property
    def tips_op(self):
        """Alle tips gegeven: de Oefenaar opent dan bij F1 de spiekbrief (#20)."""
        return self.tips >= self.aantal_tips

    def spiekbrief_bekeken(self):
        self.tips += 1  # telt als een tip (voor de punten)

    def hulp(self, o):
        return self.tiptekst

    def rijen(self):
        return []

    extra = None


INVOER = {"vraagstuk": VraagstukInvoer}


# ---- gedeeld door de Speurneus (speurneus.py) en de keuzevragen (schatten.py) ----------------------------

class _MetTip(Plaats):
    """Een invoer-object dat zelf de tip toont (onderaan) en bewaart of er een tip gebruikt werd."""
    uitwerking = True  # na het nakijken tonen wat juist was; zonder hulp (een examen) niet: dat zet de Oefenaar
    x0 = X
    tip_aan = False

    def knoppen(self):
        return [("↑↓", "kiezen", None), ("Enter", "ok", ENTER_TOETS), ("F1", "leerstof" if self.tip_aan else "tip", HULP),
                ("Esc", "stoppen", ESC)]

    @property
    def tips_op(self):
        """De tip is gegeven: de Oefenaar opent dan bij ? de spiekbrief (#20)."""
        return self.tip_aan

    def spiekbrief_bekeken(self):
        pass  # de tip telt al

    def bewaar(self):
        self.extra = {"tips": 1} if self.tip_aan else None
