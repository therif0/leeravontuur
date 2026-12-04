"""Schermen 1.0, fase 5a: een vraagstuk (Oplossen) in vakken (werk/vraagstukken-scherm.md). Alleen met
LEERAVONTUUR_BETA=1; een mengklasse voor BetaOefenaar (terminal/beta.py).

- Vraag: het verhaal (zonder band, de vraagzin in de rol `vraagzin`), daaronder de stap van nu (Lees, Plan, Controle),
  de melding en de hint. Na het nakijken: het verhaal en juist/fout.
- Klad: op een breed scherm een kolom naast Vraag; op 80×24 onder Vraag in stap 3 en 4, met Tip ernaast.
- Tip (de tips van het vraagstuk, "Tip n van 4" in de rand) en de Spiekbrief, waar er plaats is.
- Rechts het maatje en daaronder Stappen (✔ gedaan, ▸ nu, met kort wat er al is); zonder maatje de hele kolom.
- Na het nakijken: Jouw klad naast Zo kan het, en "Wat ging er mis?" (of "Goed!"); in een examen alleen jouw klad.
Het vraagstuk zelf (terminal/vraagstuk.py, VraagstukInvoer met vakken = True) doet de toetsen, de tips en het
nakijken; het bewaren gebeurt zoals in Oefenaar._stel_vraag (de weg van een object met eigen_tekst)."""

import curses
import random
import re
import textwrap

from . import indeling as I
from . import vak
from ..kern import avatar as A
from ..kern import verhaal as V
from ..kern.wiskunde import vraagstukken as VS
from .indeling import Rechthoek
from .kladblad import kort
from .oefenaar import KORT_HULP, LOF, TAB, vraagtekst
from .scherm import ENTER, ESC, HULP
from .vraagstuk import CONTROLE, LEES, PLAN, REKEN, VraagstukInvoer

VRAAG_B = VS.BREEDTE + 2 * I.BINNEN_X  # zo breed moet Vraag zijn voor een klad-kolom ernaast (het verhaal ongebroken)
KLAD_B = 34                            # het klad onder het verhaal (80×24); Tip krijgt de rest
ONDER_MIN = 5                          # het klad onder het verhaal: minstens zoveel rijen
UITLEG_MIN = 5                         # na het nakijken: zoveel rijen blijven minstens over voor de uitleg


def regels(tekst, breed, inspring=""):
    return textwrap.wrap(tekst, breed, subsequent_indent=inspring) or [""]


class VraagstukVakken:
    """Voor BetaOefenaar: _stel_vraagstuk (de lus) en teken_vraagstuk (de vakken)."""

    def _stel_vraagstuk(self, kr, o, v, soort, ses, nr, resultaten, vrij):
        s = self.s
        obj = VraagstukInvoer(v, o)
        obj.vakken = True
        obj.uitwerking = self.hulp.uitleg_na
        obj.tweede_kans = self.hulp.tweede_kans
        spiek = bool(o.spiekbrief()) and self.hulp.spiekbrief
        goed, buf, getal, d, extra = None, "", None, None, ""
        tip = tip_gebruikt = False
        gezicht, ballon, spring = "normaal", "", False
        kop, rol, uitleg = "", "", []
        self.spiek_top, self.spiek_zicht = None, None
        self.herkansing = False
        ses.vraag_getoond()
        lof = random.choice(LOF)
        while True:
            if s.te_klein():
                continue
            if goed is not None:
                laatste = not vrij and nr == self.totaal - 1
                knoppen = [("Enter", "naar je resultaat" if laatste else "volgende vraag", 10),
                           ("Esc", "stoppen", ESC)]
            else:
                knoppen = obj.knoppen()
            if not self.hulp.tips:  # zonder hulp (een examen): geen F1
                knoppen = [kn for kn in knoppen if kn[2] != HULP]
            s.nieuw(kr, knoppen)
            self.teken_vraagstuk(o, v, obj, soort, ses, nr, resultaten, vrij, goed, tip, spiek, kop, rol, uitleg,
                                 gezicht, ballon, spring)
            if spring:
                s.pauze(170)
                spring = False
                continue
            self.open = goed is None  # voor de bewaker: nog niet nagekeken
            k = s.toets()
            if k == curses.KEY_RESIZE:
                continue
            if self.spiek_zicht and (top := vak.scroll_stap(k, *self.spiek_zicht)) is not None:  # de spiekbrief
                self.spiek_top = max(0, top)
                continue
            if goed is not None:
                if k in ENTER or k == ord(" "):
                    return buf, goed, False
                if k == ESC:
                    return buf, goed, True
                continue
            if k == ESC:  # al bevestigd in het kader (Scherm.bewaak, #33)
                s.cursor(False)
                return None
            if k == HULP:
                if not self.hulp.tips:
                    continue
                if spiek and obj.tips_op:  # alle tips gegeven: de spiekbrief (zoals Oefenaar._stel_vraag)
                    tip = tip_gebruikt = True
                    obj.spiekbrief_bekeken()
                    self.spiekbrief(kr + ["Spiekbrief"], o, v)
                    continue
            uit = obj.toets(k)  # ook F1 (de volgende tip) en een klik
            if uit is None:
                continue
            buf, getal = uit
            # nakijken en bewaren zoals Oefenaar._stel_vraag (een object met eigen_tekst en een eigen tweede kans)
            goed = o.nakijken(v, getal) and not obj.fouten
            d = (obj.diagnose or o.diagnose_rijen(v, obj.rijen())) or o.diagnose(v, getal)
            extra_data = {"stapfouten": obj.fouten} if obj.fouten else None
            if obj.extra:
                extra_data = {**(extra_data or {}), **obj.extra}
                tip_gebruikt = tip_gebruikt or bool(obj.extra.get("tips"))
                self.herkansing = obj.extra.get("eerste_fout") is not None
                if goed:
                    d = None
            self.laatste_d = d
            ses.antwoord(v.sleutel, vraagtekst(v), buf.strip(), goed, d[0] if d else None, hulp=tip_gebruikt,
                         extra=extra_data or None, verwacht=v.verwacht, vaardigheid=o.id, leerjaar=v.leerjaar)
            extra = self.tijd_tekst(ses) + (f"  +{ses.laatste_punten} punten" if ses.laatste_punten else "")
            gezicht, ballon = A.reactie(goed, ses.op_rij, d[0] if d else None)
            spring = goed and self.app.inst.animaties and self.app.inst.avatar
            kop, rol = (("✔ " + lof + extra, "goed") if goed else
                        (f"✘ Niet juist. Het juiste antwoord is {v.verwacht}.{extra}", "fout"))
            uitleg = ([] if goed or not d else [d[1]]) + (obj.uitleg_na if goed is False or vrij else
                                                         obj.uitleg_na[:1])
            if not self.hulp.uitleg_na:  # zonder hulp (een examen): niet zeggen of het juist was
                gezicht, ballon, spring = "normaal", "", False
                kop, rol, uitleg = "Je antwoord is bewaard.", "info", []

    # ---- tekenen ---------------------------------------------------------------------------------------

    def vraagstuk_indeling(self):
        """De vakken: oefenscherm met een klad-kolom waar Vraag dan nog VRAAG_B breed is; de rechterkolom = het maatje
        (als het kind het wil) en daaronder Stappen. Geeft (ind, maatje, stappen)."""
        s = self.s
        h, w = s.maat()
        klok = s.klokvenster is not None and s.klokvenster.toont()
        ind = I.oefenscherm(h, w, maatje=not klok, klokvenster=klok, klad=True, vraag_b=VRAAG_B)
        kolom, maatje_r, stappen_r = ind.maatje, None, None
        if kolom and self.app.inst.avatar:
            maatje_r = Rechthoek(kolom.y, kolom.x, I.MAATJE_H, kolom.w)
            stappen_r = Rechthoek(kolom.y + I.MAATJE_H, kolom.x, kolom.h - I.MAATJE_H, kolom.w)
        elif kolom:
            stappen_r = kolom
        return ind, maatje_r, stappen_r

    def vraag_rijen(self, obj, b, wide, bezig, kop):
        """Wat er in Vraag komt (onder het verhaal) en hoeveel rijen: (stap_h, melding, hint, gevraagd_onder)."""
        m = obj.m
        if not bezig:
            kop_r = regels(kop, b.w)
            return len(kop_r) + (0 if obj.uitwerking else 1), [], [], False
        breedste = max(len(x) for x in m.opties)
        gevraagd_onder = b.x + 10 + 2 + breedste + 9 > b.rechts
        voor, na = m.antwoordzin
        antw_h = 2 if b.x + len(voor) + 12 + len(na) > b.rechts else 1
        if wide or obj.fase in (LEES, PLAN):
            stap_h = (3 if gevraagd_onder else 2) + 1 + (obj.fase == PLAN) + (antw_h + 1 if obj.fase == CONTROLE else 0)
        elif obj.fase == REKEN:
            stap_h = 1
        else:
            stap_h = antw_h
        from .beta import hint_regels
        mel = regels(obj.melding, b.w)[:2] if obj.melding else []
        hint = hint_regels(obj.hint_tekst(), b.w)[:2]
        return stap_h, mel, hint, gevraagd_onder

    def teken_vraagstuk(self, o, v, obj, soort, ses, nr, resultaten, vrij, goed, tip, spiek, kop, rol, uitleg,
                        gezicht, ballon, spring):
        s = self.s
        ind, maatje_r, stappen_r = self.vraagstuk_indeling()
        links = ind.links
        bezig = goed is None
        wide = ind.klad is not None
        breed = (ind.klad.rechts if wide else links.rechts) - links.x  # links en de klad-kolom samen
        b = links.binnen
        obj.plaats(b.x, b.w)
        obj.lijnen = V.regels(obj.m.zinnen, b.w)
        n = len(obj.lijnen)
        onder = bezig and not wide and obj.fase in (REKEN, CONTROLE)  # het klad onder het verhaal
        stap_h, mel, hint, gevraagd_onder = self.vraag_rijen(obj, b, wide, bezig, kop)
        rest = (max(1, len(mel)) + len(hint) + 1) if bezig else 0
        vraag_h = 1 + n + 1 + stap_h + 1 + rest
        grens = links.h - (ONDER_MIN if onder else 3 if bezig else UITLEG_MIN + 3)
        while vraag_h > grens and (hint or len(mel) > 1):  # te hoog: eerst de hint, dan een regel van de melding
            (hint or mel).pop()
            vraag_h -= 1
        self.teken_reeks(ind, ses, nr, resultaten, vrij, goed)
        titel, niveau = self.vraag_titel(links, soort, nr, vrij, goed)
        klad_r = tip_r = spiek_r = None
        if not bezig:
            vraag_r = Rechthoek(links.y, links.x, vraag_h, breed)
        elif wide:
            vraag_r, tip_r, spiek_r = I.verdeel(links, vraag_h, True, spiek)
            klad_r = ind.klad
            if spiek_r:  # de spiekbrief over de hele breedte; het klad stopt erboven
                spiek_r = Rechthoek(spiek_r.y, links.x, spiek_r.h, breed)
                klad_r = Rechthoek(klad_r.y, klad_r.x, spiek_r.y - klad_r.y, klad_r.w)
        elif onder:
            vraag_r = Rechthoek(links.y, links.x, vraag_h, links.w)
            h = links.onder - vraag_r.onder
            klad_r = Rechthoek(vraag_r.onder, links.x, h, KLAD_B)
            tip_r = Rechthoek(vraag_r.onder, links.x + KLAD_B, h, links.w - KLAD_B)
        else:
            vraag_r, tip_r, spiek_r = I.verdeel(links, vraag_h, True, spiek)
        # Vraag: het verhaal, dan de stap van nu (of juist/fout), de melding en de hint
        vak.teken(s, vraag_r.y, vraag_r.x, vraag_r.h, vraag_r.w, titel, niveau)
        x, rechts = vraag_r.x + I.BINNEN_X, vraag_r.rechts - I.BINNEN_X
        y = vraag_r.y + 1
        obj.teken_tekst(s, y, x, bezig, vraagzin=True)
        y += n + 1
        obj.cursor_pos = None
        if bezig:
            if wide or obj.fase in (LEES, PLAN):
                y += obj.teken_lees(s, y, x, rechts, gevraagd_onder)
                s.put(y, x, "Plan:", "dim")
                s.zones.voeg(y, x, 1, 5, ("fase", PLAN))
                obj.teken_plan(s, y, x + 10, knop_y=y + 1, knop_x=x + 10)
                y += 1 + (obj.fase == PLAN)
                if obj.fase == CONTROLE:
                    y += 1 + obj.teken_controle(s, y + 1, x, rechts)
            elif obj.fase == REKEN:
                obj.teken_samenvatting(s, y, x, rechts)
                y += 1
            else:
                y += obj.teken_controle(s, y, x, rechts)
            y += 1
            for i, stuk in enumerate(mel):
                s.put(y + i, x, stuk, obj.melding_rol)
            for i, stuk in enumerate(hint):
                s.put(y + max(1, len(mel)) + i, x, stuk, "dim")
        else:
            kop_r = regels(kop, rechts - x)
            for i, stuk in enumerate(kop_r):
                s.put(y + i, x, stuk, rol)
            if not obj.uitwerking:  # een examen: wat het kind schreef, zonder ✔ of ✘
                s.put(y + len(kop_r), x, kort("Jouw antwoord: " + obj.jouw_antwoordzin(), rechts - x), "")
        self.spiek_zicht = None
        if bezig:
            if klad_r:
                self.teken_vraagstuk_klad(obj, klad_r)
            self.teken_vraagstuk_tip(obj, tip_r, spiek)
        else:
            self.teken_vraagstuk_na(o, v, obj, links, vraag_r, breed, goed, rol, uitleg, spiek)
            spiek_r = None
        if spiek_r:
            self.teken_spiek(o, v, spiek_r)
        if stappen_r and stappen_r.h >= 4:
            self.teken_stappenvak(obj, stappen_r, goed)
        if maatje_r:
            self.teken_maatje(maatje_r, goed, tip, gezicht, ballon, spring)
        if bezig and obj.cursor_pos:
            s.cursor(True, *obj.cursor_pos)
        else:
            s.cursor(False)

    def teken_vraagstuk_klad(self, obj, r):
        """Stap 3: het klad in een vak (Tab in de rand); een klik in het vak = naar het klad."""
        s = self.s
        actief = obj.fase == REKEN
        vak.teken(s, r.y, r.x, r.h, r.w, "Klad", "", "Tab", TAB, focus=actief)
        s.zones.voeg(r.y + 1, r.x + 1, r.h - 2, r.w - 2, ("fase", REKEN))
        kx, kw = r.x + 2, r.w - 2  # het klad zet ✔ ✘ op kx + kw - 2, net binnen de rand (zoals teken_klad)
        obj.klad_breed = kw
        plek = obj.kb.teken(s, r.y + 1, kx, kw, max(2, r.h - 2), actief, ("fase", REKEN))
        if actief and plek:
            obj.cursor_pos = plek

    def teken_vraagstuk_tip(self, obj, r, spiek):
        """Het vak Tip: de tips van het vraagstuk, met "Tip n van 4" in de rand."""
        if r is None or r.h < 3:
            return
        if not self.hulp.tips:
            self.teken_tipvak(r, "Tip", "", "Geen tips in deze reeks.", "dim")
            return
        if obj.tiptekst:
            titel = f"Tip {min(obj.tips, 4)} van 4"
            tekst = re.sub(r"^Tip \d: ", "", obj.tiptekst)  # het nummer staat al in de rand
            tekst = tekst[:1].upper() + tekst[1:]
            if tekst.endswith(KORT_HULP):
                tekst = tekst[:-len(KORT_HULP)]
            if spiek and obj.tips_op and len(regels(tekst + KORT_HULP, r.binnen.w)) <= r.h - 2:
                tekst += KORT_HULP
            trol = "accent"
        else:
            titel, tekst, trol = "Tip", "F1 = tip 1 van 4", "dim"
        knop = "F1 spiekbrief" if spiek and obj.tips_op else "F1 volgende" if obj.tips else "F1"
        self.teken_tipvak(r, titel, knop, tekst, trol)

    def teken_stappenvak(self, obj, r, goed):
        """Rechts: de 4 stappen (✔ gedaan, ▸ nu) met eronder kort wat er al is; een klik = naar die stap."""
        s = self.s
        vak.teken(s, r.y, r.x, r.h, r.w, "Stappen")
        for i, (tekst, rol, actie) in enumerate(obj.stappen_regels(goed, examen=not self.hulp.uitleg_na)[:r.h - 2]):
            s.put(r.y + 1 + i, r.x + 2, tekst[:r.w - 4], rol)
            if actie:
                s.zones.voeg(r.y + 1 + i, r.x + 1, 1, r.w - 2, actie)

    def teken_vraagstuk_na(self, o, v, obj, links, vraag_r, breed, goed, rol, uitleg, spiek):
        """Na het nakijken: Jouw klad naast Zo kan het, daaronder de uitleg en (waar er plaats is) de spiekbrief.
        In een examen alleen Jouw klad (de tekens van het klad zag het kind al tijdens het rekenen)."""
        s, m, kb = self.s, obj.m, obj.kb
        rest = links.onder - vraag_r.onder
        toon = obj.uitwerking
        kh = max(len(kb.regels), len(m.stappen) if toon else 0, 1) + 2
        kh = max(3, min(kh, rest - (UITLEG_MIN if toon else 0)))
        jw = breed // 2 if toon else breed
        y = vraag_r.onder
        vak.teken(s, y, links.x, kh, jw, "Jouw klad")
        if not kb.regels:
            s.put(y + 1, links.x + 2, kort("Je maakte geen klad.", jw - 4), "dim")
        status = VS.analyseer_klad(m, [r for _, r in kb.regels]).get("status") if kb.regels and toon else None
        zicht = list(range(len(kb.regels)))[-(kh - 2):]
        for i, nr in enumerate(zicht):
            tekst, regel = kb.regels[nr]
            teken, trol = kb.merk(nr, status)
            s.put(y + 1 + i, links.x + 2, kort(regel.netjes or tekst, jw - 6), "")
            s.put(y + 1 + i, links.x + jw - 3, teken, trol)
        if not toon:
            return
        vak.teken(s, y, links.x + jw, kh, breed - jw, "Zo kan het")
        for i, st in enumerate(m.stappen[:kh - 2]):
            s.put(y + 1 + i, links.x + jw + 2, kort(st.reken, breed - jw - 4), "")
        uy = y + kh
        inhoud = list(dict.fromkeys(uitleg)) + [("Antwoord: " + VS.antwoordzin(m, v.antwoord), "")]  # geen dubbels
        if m.controle and not any(m.controle[2] in (r[0] if isinstance(r, tuple) else r) for r in inhoud):
            inhoud.append((f"Kan dat? {m.controle[2]}", "dim"))
        nodig = sum(len(regels(r[0] if isinstance(r, tuple) else r, breed - 2 * I.BINNEN_X)) for r in inhoud) + 2
        uh = min(I.UITLEG_H, nodig, links.onder - uy)  # zo hoog als de uitleg: de rest is voor de spiekbrief
        if uh >= 3:
            self.teken_uitleg(Rechthoek(uy, links.x, uh, breed), rol, inhoud)
        sy = uy + max(0, uh)
        if spiek and links.onder - sy >= I.SPIEK_MIN:
            self.teken_spiek(o, v, Rechthoek(sy, links.x, links.onder - sy, breed))
