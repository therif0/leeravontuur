"""Een vraag met een gewoon antwoordvak in vakken (fase 3 en 4a): Vraag (de band, een model, de getallenlijn met
aanduiden en zoomen, of het digitale klokje), Klad (waar er klad is), Tip, Spiekbrief, Maatje en Reeks. Rustig (F3)
toont alleen Vraag, Antwoord en Klad. Mengklasse van OefenScherm (oefenscherm.py); de lus is Oefenaar.vraag_lus."""

import curses
import dataclasses
import random
import re
from types import SimpleNamespace

from . import breuk as BR
from . import digitaal as DG
from . import indeling as I
from . import modellen as M
from . import tekens, vak
from ..kern import licht
from ..kern.frans import accenten as FA
from ..kern.getal import fmt
from ..kern.taal import spelling as SP
from ..kern.klad import analyseer
from ..kern.modellen import Getallenlijn, Wijzerklok
from ..kern.werkwijze import (KLAD_HINT, KLAD_NAKIJKEN, LEEG, LOF, MAAK_KLAD, MEER_HULP, NOG_EENS,
                              NOG_EENS_MAATJE, SPIEK_TIP, ander_voorbeeld, hint_voor, kop_fout, kop_goed,
                              onleesbaar_voor, tip_titel, tip_zonder_nummer, tweede_kans, zonder_verdwenen)
from ..kern.wiskunde.grootheden import klok_cijfers
from .accentbalk import accentbalk
from .invoer import _Meetvlak
from .kiesrij import ACTIE as KIESRIJ_ACTIE
from .kiesrij import KNOP as KIESRIJ_KNOP
from .kiesrij import gekozen, kiesrij
from .kladblad import LEEG_ENTER, Kladblad, kort
from .scherm import ENTER, ENTER_TOETS, ESC, HULP, TAB, teken_van
from .tekst import hint_regels, melding_regels, regels, uitleg_regels, vraag_regels
from .werkwijze import ANTWOORD, EXTRA_TEKENS, GEEN_TWEEDE_KANS, INVOER, KLAD, KLAD_BREED, vak_lengte

REGEL_NAKIJKEN = "regel nakijken"   # Enter in het klad
RUSTIG = curses.KEY_F3  # Rustig: alleen Vraag, Antwoord en Klad (de keuze van het kind wordt onthouden)


def gewoon(v):
    """Een vraag in het vak Vraag: een gewoon antwoordvak (fase 3), met een model, de getallenlijn (aanduiden) of het
    digitale klokje (fase 4a). Een invoer-object (INVOER_VAK) heeft zijn eigen weg (_stel_rooster)."""
    return v.invoer not in INVOER



def vraag_ruim(tekst):
    """Een berekening krijgt meer lucht rond + − × : = (ruim); een zin niet (die heeft een woord van 4 letters)."""
    if re.search(r"[^\W\d_]{4}", tekst):
        return tekst
    return re.sub(r" ([+−×:=])(?= |$)", r"  \1 ", tekst).strip()




class GewoneVraag:
    """Het deel van de Oefenaar dat een vraag met een gewoon antwoordvak stelt en tekent (mengklasse)."""

    # ---- een vraag met een gewoon antwoordvak (fase 3) ----------------------------------

    def _stel_gewoon(self, kr, o, v, soort, ses, nr, resultaten, vrij):
        """Een vraag met een gewoon antwoordvak in vakken. De vaste werkwijze: klad (Tab, waar er klad is), getrapte tips (F1), dan de spiekbrief, één tweede kans.
        F3 = Rustig aan of uit (onthouden per kind)."""
        s = self.s
        lijnen = [v.model] if v.invoer == "lijn" else None  # aanduiden: de zoomstapel
        digi = v.invoer == "klok"  # een tijdstip typ je op het digitale klokje (#21)
        kb = Kladblad(self.hulp.stil) if not lijnen and o.klad_voor(v) else None
        verplicht = kb is not None and o.klad_voor(v) == "verplicht" and not self.hulp.stil
        t = SimpleNamespace(buf="", melding="", melding_rol="fout", goed=None, tip=False, tiptekst="", tip_nr=0,
                            kb=kb, focus=KLAD if verplicht else ANTWOORD, plek=None, kop="", rol="", na=[], zo=[],
                            waarom=[], status=None, gezicht="normaal", ballon="", spring=False, lijnen=lijnen,
                            keuzes=o.kleine_keuze(v), keuze_nr=None, cursor=0, verborgen=False, obj=None)
        tips = o.tips(v)
        spiek = bool(o.spiekbrief()) and self.hulp.spiekbrief
        aantal = max(1, len(tips) + (kb is not None))  # zoals Oefenaar.volgende_tip
        periode = aantal + spiek
        tweede = v.invoer not in GEEN_TWEEDE_KANS and self.hulp.tweede_kans
        tip_gebruikt, eerste_fout, klad_ok, analyse = False, None, False, None
        self.blad, self.spiek_open = {}, False
        self.herkansing = False
        self.begin_leerstof(o, v)
        ses.vraag_getoond()
        lof = random.choice(LOF)

        def knoppen():
            rustig = self.rustig
            tip_knop = "leerstof" if spiek and t.tip_nr % periode == periode - 1 else "tip"
            if lijnen:  # aanduiden: de pijl, zoomen en Enter
                eerst = [("←→", "pijl", None), ("+", "zoom in", ord("+")), ("−", "zoom uit", ord("-")),
                         ("Enter", "hier!", ENTER_TOETS)]
            else:
                eerst = ([("Tab", "antwoord" if t.focus == KLAD else "klad", TAB)] if kb else []) + [
                    ("Enter", REGEL_NAKIJKEN if t.focus == KLAD else "controleren", ENTER_TOETS)]
                if t.keuzes and t.focus != KLAD:
                    eerst.insert(-1, KIESRIJ_KNOP)
            return eerst + ([("F1", tip_knop, HULP)] if self.hulp.tips else []) + [
                ("Esc", "stoppen", ESC), ("F3", "alles tonen" if rustig else "rustig", RUSTIG)]

        def rustig_toets(k):
            if k == RUSTIG:  # Rustig aan of uit: onthouden voor dit kind
                self.app.inst.rustig = not self.app.inst.rustig
                self.app.bewaar()
                return True
            return False

        def bladert(k):  # op de getallenlijn zoomt het wiel (zoals altijd)
            return not (lijnen and isinstance(k, tuple) and k[0] == "scroll" and t.goed is None)

        def toets(k):
            nonlocal tip_gebruikt, eerste_fout, klad_ok, analyse
            if self.rustig and k != HULP:  # in Rustig staat een tip er maar even
                t.tip = False
            if k == HULP:
                if not self.hulp.tips:  # zonder hulp (een examen): F1 doet niets
                    return
                t.tip = tip_gebruikt = True
                self.licht_stand = licht.NA_HULP
                t.tip_nr += 1
                t.tiptekst = self.volgende_tip(o, v, tips, t.tip_nr, kb, spiek)
                if t.tiptekst is None:  # na de laatste tip: de spiekbrief (#20)
                    if self.leerstof:
                        self.leerstof.spiek()
                    if self.spiek_open:  # ze staat al open: naar het stuk van deze vraag
                        self.blad.pop("leerstof", None)
                        t.tiptekst = SPIEK_TIP
                    else:  # geen plaats (of Rustig): over het hele scherm, zoals altijd
                        t.tip = False
                        self.spiekbrief(kr + ["Leerstof"], o, v)
                return
            if kb and isinstance(k, tuple) and k[0] in ("focus", "klad"):  # een klik op het klad of het antwoord
                if k[0] == "klad":
                    t.focus = KLAD
                    kb.haal_terug(k[1])
                else:
                    t.focus = k[1]
                if t.focus != KLAD:
                    kb.rond_af()
                return
            if isinstance(k, tuple) and k[0] == KIESRIJ_ACTIE and kb:   # een klik op een antwoord: weg uit het klad
                kb.rond_af()
                t.focus = ANTWOORD
            if kb and k == TAB:
                t.melding = ""
                if t.focus == KLAD:  # een regel zonder Enter verdwijnt niet: eerst nakijken (#22)
                    kb.melding = ""
                    kb.rond_af()
                    t.melding, t.melding_rol = kb.melding, kb.melding_rol or "fout"
                t.focus = ANTWOORD if t.focus == KLAD else KLAD
                return
            if kb and t.focus == KLAD:
                kb.melding = ""
                if kb.toets(k, teken_van(k), KLAD_BREED) == LEEG_ENTER:
                    t.focus = ANTWOORD
                t.melding, t.melding_rol = kb.melding, kb.melding_rol or "fout"
                return
            if lijnen:  # aanduiden: ←→, + −, het wiel of een klik; Enter = hier
                t.cursor, klaar = self.lijn_toets(lijnen, t.cursor, k, v)
                if not klaar:
                    return
                t.buf = fmt(lijnen[-1].streepjes()[t.cursor])
            elif v.invoer == "breuk" and getattr(v, "gestapeld", False) and \
                    (nieuw := BR.breuk_toets(t.buf, k)) is not None:  # ↓ naar de noemer, ↑ terug naar de teller
                t.buf, t.melding = nieuw, ""
                return
            elif (keuze := gekozen(k, t.keuzes, o.gekozen_nr(v, t.buf))) is not None:
                t.buf, t.melding = keuze, ""
                return
            elif k not in ENTER:
                if digi and (ch := teken_van(k)) is not None and klok_cijfers(t.buf + ch) is None:
                    return  # het klokje neemt alleen wat een tijdstip kan worden
                lengte, extra = vak_lengte(v), EXTRA_TEKENS.get(v.invoer, "")
                if v.invoer == "frans":  # e' wordt é …, ook op de laatste plaats (de kern: kern/frans/accenten.py)
                    nieuw = FA.snelcode(s.bewerk(t.buf, k, lengte + 1, extra))
                    t.buf = nieuw if len(nieuw) <= lengte else t.buf
                    t.verborgen = t.verborgen or bool(t.buf)   # Uit het geheugen: de zin verdwijnt bij de eerste letter
                else:
                    t.buf = s.bewerk(t.buf, k, lengte, extra)
                t.melding = ""
                return
            getal = o.lees_vraag(v, t.buf)
            if verplicht and getal is not None:  # eerst het klad: zien hoe het kind het aanpakt
                ok, nodig = o.klad_klaar(v, kb.gelezen)
                if not ok:
                    t.melding, t.melding_rol, t.focus = nodig, "accent", KLAD
                    return
            if getal is None:
                t.melding, t.melding_rol = (LEEG if not t.buf.strip() else onleesbaar_voor(v)), "fout"
                return
            if self.zet_alleen:
                return
            goed = o.nakijken(v, getal)
            d = o.diagnose(v, getal)
            opl = o.oplossing_of_niets(v) if kb else None
            if kb and kb.regels and opl:
                analyse = analyseer(opl.stappen, opl.paden, kb.gelezen)
                klad_ok = analyse["eerste"] is None and analyse["compleet"]
            if self.leerstof:
                self.leerstof.poging(goed, tip_gebruikt)
            if not goed and tweede and eerste_fout is None:
                # de tweede kans: een hulpje (als de denkfout herkend is) en de vraag om klad te maken
                eerste_fout = t.buf.strip()
                self.licht_stand = licht.NA_HULP
                hulp = tweede_kans(o.hint_bij_fout(v, d))
                if kb:
                    hulp += (MAAK_KLAD if not kb.regels else
                             KLAD_NAKIJKEN + (f" {analyse['eerste'][2]}" if analyse and analyse["eerste"] else ""))
                else:
                    hulp += NOG_EENS
                t.melding, t.melding_rol = hulp, "fout"
                if not lijnen:  # op de getallenlijn blijft de pijl staan
                    t.buf = ""
                t.verborgen = False   # Uit het geheugen: de zin nog eens lezen
                t.gezicht, t.ballon = "denken", NOG_EENS_MAATJE
                return
            t.goed = goed
            werkwijze = {"tips": t.tip_nr, "eerste_fout": eerste_fout}
            if kb:
                werkwijze.update(klad=kb.teksten, klad_ok=klad_ok)
            extra_data = {k_: w for k_, w in werkwijze.items() if w not in (None, 0, [])}
            self.herkansing = eerste_fout is not None
            tijd, punten = self.bewaar_antwoord(ses, o, v, t, t.buf, goed, d, tip_gebruikt, extra_data or None)
            t.status = analyse["status"] if analyse else None
            self.nagekeken(o, v, t, goed, d, analyse, klad_ok, lof + tijd + punten if goed else tijd + punten, vrij)

        return self.vraag_lus(kr, nr, vrij, t, knoppen,
                              lambda: self.teken_gewoon(o, v, t, soort, ses, nr, resultaten, vrij, spiek, aantal,
                                                        periode),
                              toets, eerst=rustig_toets, bladert=bladert)

    def nagekeken(self, o, v, t, goed, d, analyse, klad_ok, extra, vrij):
        """Wat er na het nakijken staat: de kop (in het vak Vraag), de uitleg ("Wat ging er mis?") en, waar de kern
        een voorbeeld heeft, "Zo kan het" (de stappen; naast jouw klad als er een klad-kolom is)."""
        opl = o.oplossing_of_niets(v)
        stappen = [st.reken for st in opl.stappen] if opl and opl.stappen else []
        waarom = o.waarom_na(v, opl) if stappen else o.uitleg(v)
        t.zo, t.waarom = [], []
        if goed:
            t.kop, t.rol = kop_goed("", extra), "goed"
            t.na = list(o.bij_juist(v, o.lees_vraag(v, t.buf)) if t.buf else [])
            t.na += ["Je klad is helemaal juist. Netjes gewerkt!"] if klad_ok else []
            if vrij:
                t.zo, t.waarom = stappen, waarom
        else:
            t.kop, t.rol = kop_fout(v.verwacht, extra), "fout"
            eerste_klad = analyse["eerste"] if analyse else None
            in_klad = ([] if not eerste_klad else
                       [f"Dat zie je in je klad, regel {eerste_klad[0]} (!)."] if d and eerste_klad[1] == d[0] else
                       [f"In je klad: {eerste_klad[2]}"])
            t.na = ([d[1]] if d else []) + in_klad
            t.zo, t.waarom = stappen, waarom
        if not self.hulp.uitleg_na:  # zonder hulp (een examen): niet zeggen of het juist was
            self.zonder_uitslag(t)
            t.na, t.zo, t.waarom, t.status = [], [], [], None

    def zo_in_kolom(self, ind, t):
        """Komt "Zo kan het" in de klad-kolom (onder jouw klad)? Alleen als er een klad-kolom is en het past (ook in de
        breedte: anders in de uitleg, waar het niet afgekapt wordt)."""
        return bool(ind.klad and t.zo and ind.klad.h - (len(t.zo) + 2) >= 4
                    and all(len(r) <= ind.klad.w - 5 for r in t.zo))

    def uitleg_gewoon(self, ind, t):
        """De regels van het vak "Wat ging er mis?" (of "Goed!"): "Zo kan het" staat erin als het niet in de klad-kolom
        staat (zoals Oefenaar.uitwerking)."""
        if self.zo_in_kolom(ind, t) or not t.zo:
            return self.taal(t.na + t.waarom)   # Frans op Moeilijk: in het Frans (#180)
        return self.taal(t.na + [("Zo kan het:", "bold")] + [("  " + r, "") for r in t.zo] + t.waarom)

    # ---- het vak Vraag: de band, het model (of de getallenlijn), het antwoord, de melding (fase 3 en 4a) ----------

    def huidig_model(self, v, t):
        """Het model dat nu bij de vraag hoort: tijdens de vraag v.model, na het nakijken v.model_na. Bij aanduiden is de getallenlijn zelf het antwoord: geen model."""
        if t.lijnen:
            return None
        return v.model if t.goed is None else (v.model_na or v.model)

    def vraag_inhoud(self, s, links, v, t, bezig, max_y, krap=False, meten=False, naast_uitleg=None):
        """Wat er in het vak Vraag staat, van boven naar onder: de vraag op de band (het antwoordvak erachter als het
        past), het model of de getallenlijn, dan het antwoordvak of het digitale klokje, de melding en de hint (na het
        nakijken de kop). Naast een hoog model (I.HOOG) komt dat laatste ernaast, zoals op het gewone scherm.
        max_y = de eerste rij die niet meer mag (de hint wijkt); krap = geen lege rij onder de band; meten = op een
        _Meetvlak, om een indeling te kiezen (de melding telt dan voor één rij, de hint niet). naast_uitleg = na het
        nakijken de uitleg: naast een hoog model komt ze onder de kop als ze daar past (zoals op het gewone scherm),
        dan is self.uitleg_naast True en is er geen vak "Wat ging er mis?" nodig.
        Geeft (de rij onder de inhoud, de plaats van de cursor of None, de breedte die het model minstens nodig heeft)."""
        b = links.binnen
        lijn = t.lijnen[-1] if t.lijnen else None
        digi = v.invoer == "klok"
        vakje = lijn is None and not digi  # een gewoon antwoordvak
        vak_b = vak_lengte(v)
        stapelen = getattr(v, "gestapeld", False)  # breuken zoals op papier (terminal/breuk.py)
        breukvak = vakje and stapelen and v.invoer == "breuk"
        geheel = breukvak and BR.met_geheel(t.buf, v.tekst)
        vak_w = BR.breukvak_breedte(geheel) if breukvak else vak_b + 2
        ruimte = links.w - 7  # van links.x + 4 tot drie kolommen voor de rechterrand
        achter = (2 + vak_w + (1 + len(v.eenheid) if v.eenheid else 0)) if vakje else 0
        getoond = zonder_verdwenen(v) if bezig and t.verborgen else v.tekst
        tekst = vraag_ruim(tekens.markeer(getoond, v.nadruk))
        if len(tekst) + achter > ruimte:  # met lucht past het vak er niet achter: dan zonder lucht
            tekst = tekens.markeer(getoond, v.nadruk)
        op_band = len(tekst) + achter <= ruimte
        lijnen = [tekst] if op_band else vraag_regels(tekst, ruimte)
        if stapelen:  # een regel met een breuk wordt 3 rijen (nooit breder)
            lijnen = BR.stapel_regels(lijnen)
        top = links.y + 1
        hoog = 3 if breukvak and op_band else len(lijnen)  # het breukvak naast de vraag is 3 rijen hoog
        boven = (hoog - len(lijnen)) // 2 if op_band else 0
        band_h = max(hoog, len(lijnen)) + 2  # een rij erboven en eronder
        for r in range(top, top + band_h):
            s.put(r, links.x + 2, " " * (links.w - 4), "band")
        for i, regel in enumerate(lijnen):
            s.put(top + 1 + boven + i, links.x + 4, regel, "vraag")
        y = top + band_h + (0 if krap or lijn is not None else 1)  # aanduiden: de rij "Ingezoomd" is de lege rij
        rol = ("veld" if t.focus == ANTWOORD else "dim") if bezig else ("goedvak" if t.goed else "foutvak")
        actie = ("focus", ANTWOORD) if t.kb and bezig else None
        cursor = None
        if vakje and op_band:
            ax = links.x + 4 + max(len(r) for r in lijnen) + 2
            if breukvak:
                cursor = BR.teken_breukvak(s, top + 1, ax, t.buf, rol, actie, geheel)
            else:
                ay = top + 1 + (len(lijnen) - 1) // 2  # naast een gestapelde vraag: op de rij van de strepen
                s.tekstvak(ay, ax, t.buf, vak_b, rol, actie)
                if v.eenheid:
                    s.put(ay, ax + vak_b + 3, v.eenheid, "vraag")
                cursor = (ay, ax + 1 + len(t.buf))
        mh = mw = nodig = 0
        model = self.huidig_model(v, t)
        if lijn is not None:  # aanduiden: een rij voor "Ingezoomd", dan de lijn met de pijl van het kind
            if len(t.lijnen) > 1:
                s.put(y, b.x, kort(f"Ingezoomd ({len(t.lijnen) - 1}×): tussen {fmt(lijn.van)} en {fmt(lijn.tot)}",
                                   b.w), "info")
            ml, mr = M.lijn_marges(lijn)
            M.teken_getallenlijn(s, y + 1, lijn, t.cursor, "cursor" if bezig else ("goed" if t.goed else "fout"),
                                 v.antwoord if t.goed is False else None, (lambda i: ("lijn", i)) if bezig else None,
                                 x0=b.x + ml, breedte=b.w - ml - mr)
            mh, mw, nodig = 1 + M.HOOGTE, b.w, M.lijn_nodig(lijn)
        elif isinstance(model, Getallenlijn):
            ml, mr = M.lijn_marges(model)
            M.teken_getallenlijn(s, y, model, goed_bij=v.antwoord if t.goed is False else None, x0=b.x + ml,
                                 breedte=b.w - ml - mr)
            mh, mw, nodig = M.HOOGTE, b.w, M.lijn_nodig(model)
        elif model is not None:
            klokvenster = self.s.klokvenster is not None and self.s.klokvenster.toont()
            if isinstance(model, Wijzerklok) and klokvenster:  # de klok staat in het klokvenster: hier een verwijzing
                mh, mw = 2, len(M.VENSTER_HULP) + 2
            else:  # de echte maat, gemeten (niet elk model geeft zijn breedte op dezelfde manier)
                meet = _Meetvlak(self.s)
                meet.klokvenster = None
                mh = M.teken_model(meet, y, model, x0=b.x, breedte=b.w, uitslag=t.goed, tekst=v.tekst)[0]
                mw = meet.rechts - b.x
            if meten:
                s.put(y, b.x, "x" * mw)
            else:
                M.teken_model(s, y, model, x0=b.x, breedte=b.w, uitslag=t.goed, tekst=v.tekst)
        naast = mh > I.HOOG and b.w - mw - 3 >= DG.COMPACT_B
        if naast:
            fy, fx, fw = y, b.x + mw + 3, b.w - mw - 3
        else:
            fy, fx, fw = y + mh + (1 if mh else 0), b.x, b.w
        if vakje and not op_band and breukvak:
            cursor = BR.teken_breukvak(s, fy, fx, t.buf, rol, actie, geheel)
            fy += 4
        elif vakje and not op_band:
            s.tekstvak(fy, fx, t.buf, vak_b, rol, actie)
            if v.eenheid:
                s.put(fy, fx + vak_b + 3, v.eenheid, "bold")
            cursor = (fy, fx + 1 + len(t.buf))
            fy += 2
        elif digi:  # het digitale klokje: met kader als het past, anders compact (zoals naast een hoog model)
            compact = naast or fw < DG.BREEDTE
            DG.teken(s, fy, fx, klok_cijfers(t.buf), "bold" if bezig else ("goed" if t.goed else "fout"),
                     "accent" if bezig and t.focus == ANTWOORD else "dim", actie, compact=compact)
            fy += (DG.COMPACT_H if compact else DG.HOOGTE) + 1
            nodig = max(nodig, DG.COMPACT_B)
        in_klad = bool(t.kb and t.focus == KLAD)  # de melding staat dan bij het klad
        if bezig and v.invoer == "frans" and not SP.ZONDER_TEKENS:  # Frans: de letters met een accent
            fy = accentbalk(s, fy, fx, fw, meten)
        if bezig and t.keuzes:  # maar een paar antwoorden: ze staan er om uit te kiezen
            fy = kiesrij(s, fy, fx, fw, t.keuzes, t.keuze_nr)
        if bezig:
            if meten:
                fy += 1
            else:
                mel = melding_regels(self.taal(t.melding), fw, max(1, min(I.MELDING_MAX, max_y - fy)),
                                     t.melding_rol) if t.melding and not in_klad else []  # voor de hint
                hint = hint_regels(hint_voor(v), fw)[:max(0, max_y - fy - max(1, len(mel)))]
                fy = vak.melding_hint(s, fy, fx, mel, t.melding_rol, hint)  # de hint tot max_y (#86)
        else:
            for stuk in regels(self.taal(t.kop), fw)[:I.KOP_MAX]:
                s.put(fy, fx, stuk, t.rol)
                fy += 1
            if naast and naast_uitleg and not meten:
                extra = uitleg_regels(naast_uitleg, fw)
                plaats = links.onder - 1 - (fy + 1)
                if len(extra) > plaats > 1:  # past ze niet naast het model: in het vak eronder blader je (#189) ...
                    vraag_h = min(max(fy, y + mh) - links.y + 1, links.h - (links.onder - 1 - max_y))
                    onder = links.h - vraag_h - 2  # de rijen van het vak "Wat ging er mis?" onder de vraag
                    if onder < I.UITLEG_BLAD_MIN:  # ... tenzij dat vak te klein is: dan zoveel als past, hier
                        extra = extra[:plaats - 1] + [("…", "dim")]
                if fy + 1 + len(extra) <= links.onder - 1:
                    for i, (stuk, ro) in enumerate(extra):
                        s.put(fy + 1 + i, fx, stuk, ro)
                    fy += 1 + len(extra)
                    self.uitleg_naast = True
        return (max(fy, y + mh) if naast else fy), cursor, nodig

    @staticmethod
    def open_tip(t):
        """De tekst van de tip die openstaat (zonder nummer en zonder "meer hulp"), anders ""."""
        return (tip_zonder_nummer(t.tiptekst.removesuffix(MEER_HULP))
                if t.tip and t.tiptekst and t.tiptekst != SPIEK_TIP else "")

    def kies_indeling(self, v, t, bezig):
        """De indeling voor deze vraag: de eerste die past (gemeten op een _Meetvlak). Eerst met het maatje, dan
        zonder; met een klad een klad-kolom (het vak Vraag 36 breed, dan zo breed als kan); als het moet zonder lege
        rij onder de band (krap). Past niets, dan de indeling die het minst tekortkomt. Geeft (indeling, krap?); de rijen onder Vraag
        komen in self.reserve: bij een open tip (of na het nakijken de uitleg) zoveel als die helemaal nodig heeft,
        als de vraag dan nog past (PDCA 2)."""
        s = self.s
        h, w = s.maat()
        rustig = self.rustig
        klok = s.klokvenster is not None and s.klokvenster.toont()
        met_maatje = [True, False] if self.met_maatje and not rustig else [False]
        if t.kb is None:
            kandidaten = [I.oefenscherm(h, w, maatje=m, klokvenster=klok) for m in met_maatje]
        else:
            kandidaten = []
            for m in met_maatje:
                breedst = I.blok(h, w).w - (I.MAATJE_B if m or klok else 0) - I.KLAD_MIN
                for vb in dict.fromkeys((36, max(36, breedst))):
                    kandidaten.append(I.oefenscherm(h, w, maatje=m, klokvenster=klok, klad=True, vraag_b=vb))
        uitleg = not bezig and self.hulp.uitleg_na
        tip = bezig and self.hulp.tips and (not rustig or t.tip)
        open_tip = self.taal(self.open_tip(t)) if tip else ""

        def tekort(ind, reserve, krap):
            meet = _Meetvlak(s)
            meet.klokvenster = None  # meten opent geen klokvenster (vraag_inhoud kent het al)
            eind, _, nodig = self.vraag_inhoud(meet, ind.links, v, t, bezig, 0, krap, meten=True)
            b = ind.links.binnen
            return (max(0, eind - (ind.links.onder - 1 - reserve)) +
                    100 * max(0, nodig - b.w, meet.rechts - (b.x + b.w)))
        beste = None
        for ind in kandidaten:
            reserve = 3 if tip or uitleg else 0
            for krap in (False, True):
                te_weinig = tekort(ind, reserve, krap)
                if te_weinig == 0:
                    self.past, self.reserve = True, reserve
                    ruim = reserve
                    if open_tip:
                        ruim = self.tip_rijen(ind.links, open_tip)
                    elif uitleg and reserve:  # na het nakijken: plaats voor de hele uitleg
                        rijen = uitleg_regels(self.uitleg_gewoon(ind, t), I.Rechthoek(0, 0, 3, ind.links.w).binnen.w)
                        ruim = 2 + len(rijen) if rijen else reserve
                    for krap_tip in dict.fromkeys((krap, True)):  # dezelfde indeling, met plaats voor alles
                        if ruim > reserve and tekort(ind, ruim, krap_tip) == 0:
                            self.reserve = ruim
                            return ind, krap_tip
                    return ind, krap
                if beste is None or te_weinig < beste[0]:
                    beste = (te_weinig, ind, krap, reserve)
        self.past, self.reserve = False, beste[3]  # voor de tests: niets paste (de indeling die het minst tekortkomt)
        return beste[1:3]

    def teken_gewoon(self, o, v, t, soort, ses, nr, resultaten, vrij, spiek, aantal, periode):
        """Bovenaan de reeks; links Vraag (de band, het model, het antwoordvak, de melding en de hint), Tip (na het
        nakijken de uitleg) en de Spiekbrief; het klad in een kolom ernaast; rechts het maatje.
        Rustig: alleen Vraag en Klad."""
        s = self.s
        rustig = self.rustig
        bezig = t.goed is None
        t.keuze_nr = o.gekozen_nr(v, t.buf)
        model = self.huidig_model(v, t)
        if isinstance(model, Wijzerklok) and s.klokvenster is not None:  # eerst de klok in het venster zetten (of
            M.teken_model(_Meetvlak(s), 0, model, uitslag=t.goed, tekst=v.tekst)  # niet): dan weet toont() het
        ind, krap = self.kies_indeling(v, t, bezig)
        links = ind.links
        if not rustig or self.hulp.stil:
            self.teken_reeks(ind, ses, nr, resultaten, vrij, t.goed)
        tip = bezig and self.hulp.tips and (not rustig or t.tip)
        reserve = self.reserve  # de rijen onder Vraag: Tip (de hele open tip als dat kan) of de uitleg
        self.uitleg_naast = False
        naast_uitleg = self.uitleg_gewoon(ind, t) if not bezig and self.hulp.uitleg_na else None
        if self.hulp.stil:  # een toets: de vraag in het midden
            meet = _Meetvlak(s)
            meet.klokvenster = None
            eind = self.vraag_inhoud(meet, links, v, t, bezig, 0, krap, meten=True)[0]
            links = self.midden(links, meet.rechts - links.x + I.BINNEN_X + 1, eind - links.y)
        y, cursor, _ = self.vraag_inhoud(s, links, v, t, bezig, links.onder - 1 - reserve, krap,
                                         naast_uitleg=naast_uitleg)
        vraag_h = min(y - links.y + 1, links.h - reserve)
        tip_r = spiek_r = None
        uitleg = [] if bezig or self.uitleg_naast else self.uitleg_gewoon(ind, t)
        if tip:
            vraag_r, tip_r, spiek_r = self.verdeel_tip(
                links, vraag_h, spiek and not rustig and getattr(o, "leerstof_tijdens_vraag", True),
                self.taal(self.open_tip(t)))
        elif uitleg:
            vraag_r, tip_r, spiek_r = self.verdeel_uitleg(links, vraag_h, spiek and not rustig, uitleg,
                                                          getattr(v, "gestapeld", False))
        else:  # een examen, Rustig zonder tip, of niets uit te leggen: de vraag krijgt de vrije plaats
            vraag_r = ind.links
        if spiek_r and ind.klad:  # de Leerstof over de hele breedte; het klad stopt erboven (#127)
            smal = dataclasses.replace(ind, klad=I.Rechthoek(ind.klad.y, ind.klad.x, spiek_r.y - ind.klad.y,
                                                             ind.klad.w))
            if self.zo_in_kolom(smal, t) == self.zo_in_kolom(ind, t):  # "Zo kan het" verhuist niet
                spiek_r = I.Rechthoek(spiek_r.y, links.x, spiek_r.h, ind.klad.rechts - links.x)
                ind = smal
        titel, niveau = self.vraag_titel(links, soort, nr, vrij, t.goed)
        vak.teken(s, vraag_r.y, vraag_r.x, vraag_r.h, vraag_r.w, titel, niveau,
                  *(("", None) if self.hulp.stil else ("F3 alles" if rustig else "F3 rustig", RUSTIG)))
        if tip_r and bezig:
            self.teken_tip_gewoon(t, tip_r, spiek, aantal, periode)
        elif tip_r:
            self.teken_uitleg(tip_r, t.rol, uitleg, getattr(v, "gestapeld", False))
        if spiek_r:  # de spiekbrief, open waar er plaats is (in een examen en in Rustig niet)
            self.teken_spiek(o, v, spiek_r)
        self.spiek_open = spiek_r is not None
        t.plek = None
        if ind.klad:
            self.teken_klad(ind, v, t, bezig)
        if ind.maatje:
            self.teken_maatje(ind.maatje, t.goed, t.tip, t.gezicht, t.ballon, t.spring)
        if not bezig:
            s.cursor(False)
        elif t.focus == KLAD and t.plek:
            s.cursor(True, *t.plek)
        elif cursor:
            s.cursor(True, *cursor)
        else:  # de getallenlijn of het klokje: geen cursor
            s.cursor(False)

    def teken_tip_gewoon(self, t, r, spiek, aantal, periode):
        """Het vak Tip: vóór F1 alleen welke tip er komt; daarna "Tip 2 van 3 ●●○" in de rand en de tip."""
        i = (t.tip_nr - 1) % periode + 1 if t.tip_nr else 0
        if t.tip and t.tiptekst == SPIEK_TIP:
            titel, tekst, rol = "Leerstof", SPIEK_TIP, "accent"
        elif t.tip and t.tiptekst:
            titel = tip_titel(i if aantal > 1 else 0, aantal, bolletjes=True)
            tekst = tip_zonder_nummer(t.tiptekst.removesuffix(MEER_HULP))  # het nummer staat al in de rand
            rol = "accent"
        else:
            volgende = t.tip_nr % periode + 1
            titel, rol = "Tip", "dim"
            tekst = (f"F1 = tip {volgende} van {aantal}" if volgende <= aantal else "F1 = de leerstof")
        if spiek and t.tip_nr % periode == periode - 1:
            onder = "F1 leerstof"
        else:
            onder = "F1 volgende" if t.tip and t.tip_nr else "F1"
        if t.tip:   # Frans op Moeilijk: de tip in het Frans (#180)
            titel, tekst = self.taal(titel), self.taal(tekst)
        self.teken_tipvak(r, titel, onder, tekst, rol)

    def teken_klad(self, ind, v, t, bezig):
        """De klad-kolom: tijdens de vraag het klad (Tab in de rand); na het nakijken "Jouw klad" (✔ ✘ !) en,
        waar de kern een voorbeeld heeft, "Zo kan het" eronder. In een examen blijft het klad gewoon staan."""
        s, k, kb = self.s, ind.klad, t.kb
        kx, kw = k.x + 2, k.w - 2  # het klad zet ✔ ✘ op kx + kw - 2, net binnen de rand (zo past 4496 + 1000 = 5496)
        if bezig or not self.hulp.uitleg_na or kb is None:
            actief = bezig and t.focus == KLAD
            vak.teken(s, k.y, k.x, k.h, k.w, "Klad", "", "Tab" if bezig else "", TAB if bezig else None, focus=actief)
            if kb is None:
                return
            onder = []  # onderaan in het vak: de melding van het klad, of hoe het werkt
            if actief:
                onder = ([(stuk, t.melding_rol) for stuk in regels(t.melding, kw - 1)[:I.MELDING_UITLEG_MAX]] if t.melding else
                         [(stuk, "dim") for deel in ander_voorbeeld(KLAD_HINT, v.verwacht).split(" · ") for stuk in regels(deel, kw - 1)])
                onder = onder if len(kb.regels) + 2 + len(onder) <= k.h - 2 else onder[:max(0, k.h - 4 - len(kb.regels))]
            if bezig:  # een klik in het vak = naar het klad (een klik op een regel haalt die terug)
                s.zones.voeg(k.y + 1, k.x + 1, k.h - 2, k.w - 2, ("focus", KLAD))
            kh = k.h - 2 - (len(onder) + 1 if onder else 0)
            t.plek = kb.teken(s, k.y + 1, kx, kw, max(2, kh), actief, ("focus", KLAD) if bezig else None)
            for i, (stuk, rol) in enumerate(onder):
                s.put(k.onder - 1 - len(onder) + i, kx, stuk, rol)
            return
        zo_h = len(t.zo) + 2 if self.zo_in_kolom(ind, t) else 0
        jh = k.h - zo_h
        vak.teken(s, k.y, k.x, jh, k.w, "Jouw klad")
        zicht = list(range(len(kb.regels)))[-(jh - 2):] if jh > 2 else []
        if not kb.regels:
            s.put(k.y + 1, kx, kort("Je maakte geen klad.", kw - 2), "dim")
        for i, nr in enumerate(zicht):  # het nummer tegen de rand: "regel 2" in de uitleg
            tekst, regel = kb.regels[nr]
            teken, rol = kb.merk(nr, t.status)
            s.put(k.y + 1 + i, k.x + 1, str(nr + 1), "dim")
            s.put(k.y + 1 + i, k.x + 2 + len(str(nr + 1)), kort(regel.netjes or tekst, k.w - 5 - len(str(nr + 1))), "")
            s.put(k.y + 1 + i, k.rechts - 2, teken, rol)
        if zo_h:
            vak.teken(s, k.y + jh, k.x, zo_h, k.w, "Zo kan het")
            for i, reken in enumerate(t.zo):
                s.put(k.y + jh + 1 + i, k.x + 3, kort(reken, k.w - 5), "")
