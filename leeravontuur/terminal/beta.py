"""De nieuwe schermen (schermen 1.0, werk/schermen.md): de oefeningen in vakken, zoals btop. Standaard aan (0.37.0);
de ouder kan ze per kind uitzetten (Ouders › Kinderen › kind › Weergave › Nieuwe schermen). LEERAVONTUUR_BETA=1 geeft
altijd de nieuwe schermen, LEERAVONTUUR_BETA=0 altijd de oude (testen, of terug als er iets misloopt): zie aan().

De gewone schermen blijven zoals ze zijn. BetaOefenaar tekent in de domeinen van DOMEINEN twee soorten vragen anders:
- een rooster of een staartdeling (Cijferen, fase 2);
- een vraag met een gewoon antwoordvak (fase 3): Vraag, Klad (waar er klad is), Tip, Spiekbrief, Maatje en Reeks;
  Rustig (F3) toont alleen Vraag, Antwoord en Klad. Een model, de getallenlijn (ook aanduiden, met zoom) en het
  digitale klokje staan in het vak Vraag (fase 4a);
- een invoer-object (fase 4b): de breukbalk, het honderdveld, de schatkaart en de wijzers, en Eenheden omzetten (een
  object met een eigen scherm: teken_scherm, met schermen/eenheden.BetaMatenOefenaar).
Al de rest (niveau, reeks, rapport, herhaalbak, punten) is de gewone Oefenaar. Het nakijken en bewaren gebeurt zoals in
Oefenaar._stel_vraag.
"""

import curses
import dataclasses
import os
import random
import re
import textwrap
from types import SimpleNamespace

from . import avatar as AV
from . import digitaal as DG
from . import indeling as I
from . import modellen as M
from . import tekens, vak
from ..kern import avatar as A
from ..kern import overzicht as OZ
from ..kern.getal import fmt
from ..kern.klad import analyseer
from ..kern.modellen import Getallenlijn, Wijzerklok
from ..kern.wiskunde.grootheden import klok_cijfers
from .invoer import _Meetvlak
from .kladblad import LEEG_ENTER, Kladblad, kort
from .oefenaar import (ANTWOORD, GEEN_TWEEDE_KANS, HINTS, INVOER, KLAD, KLAD_BREED, KLAD_HINT, KORT_HULP, LOF,
                       MEER_HULP, ONLEESBAAR, TAB, VAK, Oefenaar, vraagtekst)
from .beta_taal import TaalVakken
from .beta_vraagstuk import VraagstukVakken
from .scherm import ENTER, ESC, HULP, teken_van

# waar de beta geldt (het label van het domein in het leerplan): Cijferen (fase 2) en de domeinen van fase 3
DOMEINEN = {"Cijferen", "Getallen", "Hoofdrekenen", "Breuken en procenten", "Meten", "Tijd, geld en snelheid",
            "Meetkunde", "Vraagstukken", "Zinsontleding", "Werkwoordspelling"}
# de invoer-objecten in het vak Vraag: het rooster en de staartdeling (fase 2), de breukbalk, het honderdveld, de
# schatkaart en de wijzers (fase 4b)
INVOER_BETA = {"rooster", "staart", "balk", "veld", "coord", "wijzers"}
GEEN_TIP = {"rooster": "F1 = een tip voor dit vakje.", "staart": "F1 = een tip voor deze stap."}
RUSTIG = curses.KEY_F3  # Rustig: alleen Vraag, Antwoord en Klad (de keuze van het kind wordt onthouden)
SPIEK_TIP = "Kijk in de leerstof hieronder: het stuk met ▸ hoort bij deze vraag."
DIGI_B = 4 * (DG.CIJFER_B + 1) + 2  # het digitale klokje zonder kader (compact): 22 kolommen
HOOG = 7  # een model met meer rijen is hoog: wat eronder zou komen (het antwoord, de melding) komt ernaast
KLAD_ONDER = 5  # het klad onder de vraag (als een breed model geen plaats laat voor een klad-kolom): minstens zoveel rijen


def gewoon(v):
    """Een vraag in het vak Vraag: een gewoon antwoordvak (fase 3), met een model, de getallenlijn (aanduiden) of het
    digitale klokje (fase 4a). Een invoer-object (INVOER_BETA) heeft zijn eigen weg (_stel_rooster)."""
    return v.invoer not in INVOER


def vraag_ruim(tekst):
    """Een berekening krijgt meer lucht rond + − × : = (ruim); een zin niet (die heeft een woord van 4 letters)."""
    if re.search(r"[^\W\d_]{4}", tekst):
        return tekst
    return re.sub(r" ([+−×:=])(?= |$)", r"  \1 ", tekst).strip()


def aan(app=None):
    """De nieuwe schermen? LEERAVONTUUR_BETA=1: altijd, LEERAVONTUUR_BETA=0: nooit; anders de keuze voor het kind van
    nu (Instellingen.nieuwe_schermen, standaard aan). Zonder app (en zonder LEERAVONTUUR_BETA): de oude schermen."""
    keuze = os.environ.get("LEERAVONTUUR_BETA")
    if keuze in ("0", "1"):
        return keuze == "1"
    return bool(getattr(getattr(app, "inst", None), "nieuwe_schermen", False))


def oefenaar_klasse(domein, app=None):
    """De Oefenaar voor een domein: de nieuwe schermen als ze aan staan (aan) en het domein ze heeft, anders de oude."""
    return BetaOefenaar if domein in DOMEINEN and aan(app) else Oefenaar


def oefenaar_voor(app):
    """De Oefenaar voor vragen uit verschillende domeinen (Herhalen, Gemengd oefenen, 0.37.1): de nieuwe schermen als
    ze aan staan (aan). BetaOefenaar kan elke soort vraag aan (wat geen vakken heeft, tekent de gewone Oefenaar)."""
    return BetaOefenaar if aan(app) else Oefenaar


def ruim(tekst):
    """De vraag met meer lucht rond + − × : = (ze moet opvallen; groter kan niet in een terminal)."""
    return re.sub(r" ?([+−×:=]) ?", r"  \1  ", tekst).strip()


def regels(tekst, breed, inspring=""):
    return textwrap.wrap(tekst, breed, subsequent_indent=inspring) or [""]


def hint_regels(tekst, breed):
    """Een hint met " · " ertussen: een nieuwe regel tussen de stukken, niet midden in een stuk."""
    uit = [""]
    for stuk in tekst.split(" · "):
        if uit[-1] and len(uit[-1]) + 3 + len(stuk) > breed:
            uit.append("")
        uit[-1] += (" · " if uit[-1] else "") + stuk
    return [r for u in uit for r in regels(u, breed)]


class BetaOefenaar(TaalVakken, VraagstukVakken, Oefenaar):
    toon_soort = False  # Gemengd oefenen: per vraag het thema en het onderwerp in de rand van Vraag (vraag_titel)
    uitleg_naast = False  # na het nakijken: de uitleg staat naast een hoog model (vraag_inhoud)

    def speel(self, *args, soorten=None, **kwargs):
        self.toon_soort = bool(soorten)
        return super().speel(*args, soorten=soorten, **kwargs)

    def _stel_vraag(self, kr, o, v, soort, ses, nr, resultaten, vrij):
        if v.invoer in ("vraagstuk", "speur", "keuze", "zinsdelen", "werkwoord"):  # vraagstukken (5), Taal (6)
            return self._stel_vraagstuk(kr, o, v, soort, ses, nr, resultaten, vrij)
        if v.invoer in INVOER_BETA:
            return self._stel_rooster(kr, o, v, soort, ses, nr, resultaten, vrij)
        if gewoon(v):
            return self._stel_gewoon(kr, o, v, soort, ses, nr, resultaten, vrij)
        return super()._stel_vraag(kr, o, v, soort, ses, nr, resultaten, vrij)

    def _stel_rooster(self, kr, o, v, soort, ses, nr, resultaten, vrij):
        """Een invoer-object in vakken: het rooster en de staartdeling (fase 2), de breukbalk, het honderdveld, de
        schatkaart en de wijzers (fase 4b). Hetzelfde nakijken en bewaren als Oefenaar._stel_vraag, ook de tweede
        kans (niet waar het object zelf stap voor stap nakijkt: GEEN_TWEEDE_KANS)."""
        s = self.s
        obj = INVOER[v.invoer](v, o)
        if hasattr(obj, "plaatswaarden"):  # het rooster: de keuze van het kind (#18)
            obj.plaatswaarden = self.app.inst.plaatswaarden
        spiek = bool(o.spiekbrief()) and self.hulp.spiekbrief
        goed, buf, getal, d, extra = None, "", None, None, ""
        tip = tip_gebruikt = False
        laatste_hulp = None  # nog eens F1 op dezelfde plek = de spiekbrief
        gezicht, ballon, spring = "normaal", "", False
        kop, rol, uitleg = "", "", []
        tweede = v.invoer not in GEEN_TWEEDE_KANS and self.hulp.tweede_kans
        eerste_fout = None
        self.kans_melding = ""  # na een eerste fout: het hulpje (tot de volgende toets), in plaats van obj.melding
        self.spiek_top, self.spiek_zicht = None, None  # None = bij het stuk van de vraag; zicht = (top, plaats)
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
            self.teken(o, v, obj, soort, ses, nr, resultaten, vrij, goed, tip, spiek, kop, rol, uitleg,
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
                tip = tip_gebruikt = True
                hulp = obj.hulp(o)
                if spiek and hulp == laatste_hulp:
                    laatste_hulp, tip = None, False
                    self.spiekbrief(kr + ["Leerstof"], o, v)
                else:
                    laatste_hulp = hulp
                continue
            uit = obj.toets(k)
            if getattr(obj, "plaatswaarden", None) not in (None, self.app.inst.plaatswaarden):
                self.app.inst.plaatswaarden = obj.plaatswaarden  # p: onthouden voor dit kind
                self.app.bewaar()
            if uit is None:
                self.kans_melding = ""
                continue
            buf, getal = uit
            goed = o.nakijken(v, getal) and not obj.fouten
            d = (obj.diagnose or o.diagnose_rijen(v, obj.rijen())) or o.diagnose(v, getal)
            if not goed and tweede and eerste_fout is None:  # de tweede kans (zoals Oefenaar._stel_vraag)
                eerste_fout = buf.strip()
                self.kans_melding = (d[1] if d else "Nog niet juist.") + " Probeer nog eens."
                goed, d, getal = None, None, None
                gezicht, ballon = "denken", "Probeer nog eens!"
                continue
            self.laatste_d = d
            self.herkansing = eerste_fout is not None
            extra_data = {"stapfouten": obj.fouten} if obj.fouten else {}
            if eerste_fout is not None:
                extra_data["eerste_fout"] = eerste_fout
            ses.antwoord(v.sleutel, vraagtekst(v), buf.strip(), goed, d[0] if d else None, hulp=tip_gebruikt,
                         extra=extra_data or None, verwacht=v.verwacht, vaardigheid=o.id, leerjaar=v.leerjaar)
            extra = self.tijd_tekst(ses) + (f"  +{ses.laatste_punten} punten" if ses.laatste_punten else "")
            gezicht, ballon = A.reactie(goed, ses.op_rij, d[0] if d else None)
            spring = goed and self.app.inst.animaties and self.app.inst.avatar
            if goed:
                kop, rol, uitleg = "✔ " + lof + extra, "goed", self.uitwerking(o, v) if vrij else []
            elif obj.fouten and getal == v.antwoord:
                kop, rol = f"! De uitkomst klopt, maar onderweg ging het {obj.fouten} keer mis.{extra}", "accent"
                uitleg = ([d[1]] if d else []) + o.uitleg(v)
            else:
                kop, rol = f"✘ Niet juist. Het juiste antwoord is {v.verwacht}.{extra}", "fout"
                uitleg = ([d[1]] if d else []) + self.uitwerking(o, v)
            if not self.hulp.uitleg_na:  # zonder hulp (een examen): niet zeggen of het juist was
                gezicht, ballon, spring = "normaal", "", False
                kop, rol, uitleg = "Je antwoord is bewaard.", "info", []

    # ---- tekenen in vakken -------------------------------------------------------------
    # bovenaan de reeks; links Vraag, Tip (of de uitleg) en de Spiekbrief; rechts het maatje (terminal/indeling.py).
    # Cijferen heeft geen klad (de vader 22/11: het rooster is het rekenwerk).

    def indeling(self, obj):
        """De vakken voor deze vraag; het object krijgt zijn plaats links in het vak Vraag. Is het breder dan dat vak,
        dan krijgt het de volle breedte (zonder maatje)."""
        s = self.s
        h, w = s.maat()
        breed = obj.breedte(s)  # eerst meten: de wijzers zetten zo ook de klok in het klokvenster (of niet)
        klok = s.klokvenster is not None and s.klokvenster.toont()
        ind = I.oefenscherm(h, w, maatje=self.app.inst.avatar, klokvenster=klok)
        obj.plaats(ind.links.binnen.x, ind.links.binnen.w)
        if ind.maatje and max(breed, obj.breedte(s)) > ind.links.binnen.w:
            ind = I.oefenscherm(h, w, maatje=False)
            obj.plaats(ind.links.binnen.x, ind.links.binnen.w)
        return ind

    def teken(self, o, v, obj, soort, ses, nr, resultaten, vrij, goed, tip, spiek, kop, rol, uitleg,
              gezicht, ballon, spring):
        s = self.s
        ind = self.indeling(obj)
        links, b, groot = ind.links, ind.links.binnen, ind.groot
        bezig = goed is None
        self.teken_reeks(ind, ses, nr, resultaten, vrij, goed)
        vy = links.y + 1 + groot      # de vraag, op een band (op een groot scherm 3 rijen hoog)
        oy = vy + 2 + groot           # het object, na een lege rij
        obj.teken(s, oy, goed, tip)   # eerst: de wijzers weten pas dan of de klok in het klokvenster staat
        # de eerste rij onder het object: daar komt de rand (of de melding); gemeten, want niet elk object telt zijn
        # hoogte vanaf dezelfde rij (de wijzers tekenen een rij lager)
        onder = oy + max(obj.hoogte(not bezig), obj.meet(s, staten=(goed,)).onder)
        melding = getattr(self, "kans_melding", "") or obj.melding
        melding_rol = "fout" if getattr(self, "kans_melding", "") else obj.melding_rol
        ob = obj.breedte(s)
        naast = bool(getattr(obj, "naast", None)) and b.w - ob - 3 >= DIGI_B  # een hoog object: de tekst ernaast
        if naast:
            mx, mw, my = b.x + ob + 3, b.w - ob - 3, oy + 3
        else:
            mx, mw, my = b.x, b.w, onder + 1
        mel = regels(melding, mw)[:3 if naast else 2] if bezig and melding else []
        hint = hint_regels(obj.hint, mw)[:4 if naast else 2] if bezig else []
        grens = onder if naast else links.onder - 4  # de onderrand van Vraag, dan Tip: minstens 3 rijen
        while hint and my + max(1, len(mel)) + len(hint) > grens:
            hint.pop()
        if bezig:  # de melding en de hint: onder het object (na een lege rij) of ernaast
            for i, stuk in enumerate(mel):
                s.put(my + i, mx, stuk, melding_rol)
            for i, stuk in enumerate(hint):
                s.put(my + max(1, len(mel)) + i, mx, stuk, "dim")
            if not naast:
                onder = my + max(1, len(mel)) + len(hint)
        if bezig:
            vraag_r, tip_r, spiek_r = I.verdeel(links, onder - links.y + 1, True, spiek)
        else:
            vraag_r, tip_r, spiek_r = self.verdeel_uitleg(links, onder - links.y + 1, spiek,
                                                          [(kop, rol), ("", "")] + list(uitleg))
        titel, niveau = self.vraag_titel(links, soort, nr, vrij, goed)
        richting = getattr(obj, "links", None)  # het rooster: een klik op de typrichting = r
        vak.teken(s, vraag_r.y, vraag_r.x, vraag_r.h, vraag_r.w, titel, niveau, obj.randtekst() if bezig else "",
                  ord("r") if bezig and richting is not None else None)
        for r in range(vy - groot, vy + groot + 1):  # de band: één spatie van de rand
            s.put(r, links.x + 2, " " * (links.w - 4), "band")
        s.put(vy, links.x + 4, ruim(tekens.markeer(v.tekst, v.nadruk))[:links.w - 8], "vraag")
        self.teken_tip(o, v, obj, tip_r, b.w, bezig, tip, spiek, kop, rol, uitleg)
        self.spiek_zicht = None
        if spiek_r:  # de spiekbrief, altijd open (de vader, 22/11); in een examen niet
            self.teken_spiek(o, v, spiek_r)
        if ind.maatje:
            self.teken_maatje(ind.maatje, goed, tip, gezicht, ballon, spring)
        if bezig and obj.cursor_pos:
            s.cursor(True, *obj.cursor_pos)
        else:
            s.cursor(False)

    def vraag_titel(self, links, soort, nr, vrij, goed):
        """De titel van het vak Vraag (de hoeveelste vraag) en rechts in de rand het niveau."""
        titel = (f"Vrij oefenen: {self.vrij_goed + bool(goed)} van {self.vrij_aantal + (goed is not None)} juist"
                 if vrij else f"Vraag {nr + 1} van {self.totaal}")
        niveau = soort.split(" · ")[-1]  # het onderwerp staat al in de broodkruimel
        if self.toon_soort and not vrij:
            # Gemengd oefenen: dezelfde broodkruimel voor elke vraag, dus het thema · het onderwerp in de rand; past
            # het niet, dan het onderwerp, korter, en anders links "7/20 · het onderwerp" (het mag nooit wegvallen)
            for n in (soort, niveau, niveau.split(" (")[0]):
                if len(n) + len(titel) + 14 <= links.w:
                    return titel, n
            links_titel = f"{nr + 1}/{self.totaal} · {niveau}"
            if len(links_titel) > links.w - 8:
                links_titel = kort(f"{nr + 1}/{self.totaal} · {niveau.split(' (')[0]}", links.w - 8)
            return links_titel, ""
        if len(niveau) + len(titel) + 14 > links.w:
            niveau = niveau.split(" (")[0]
        return titel, niveau

    def teken_scherm(self, obj, ses, soort, nr, resultaten, vrij, goed, gezicht, ballon, spring):
        """Een object met een eigen scherm (Eenheden omzetten: terminal/tabel.py, fase 4b) in vakken: de reeks, het
        vak Vraag met het object (dat zelf de vraag, de tip en de uitleg tekent) en het maatje. Past het object niet
        naast het maatje (breedte of hoogte, gemeten in beide toestanden), dan krijgt het de volle breedte."""
        s = self.s
        h, w = s.maat()
        klok = s.klokvenster is not None and s.klokvenster.toont()
        ind = I.oefenscherm(h, w, maatje=self.app.inst.avatar, klokvenster=klok)
        for poging in (1, 2):
            links, b = ind.links, ind.links.binnen
            obj.plaats(b.x, b.w, b.y + obj.lucht - obj.eerste_rij)
            m = obj.meet(s)
            if poging == 2 or not ind.maatje or (m.rechts <= b.rechts and m.onder <= links.onder - 1):
                break
            ind = I.oefenscherm(h, w, maatje=False)
        obj.onder = links.onder - 1  # de uitleg stopt boven de rand
        bezig = goed is None
        self.teken_reeks(ind, ses, nr, resultaten, vrij, goed)
        titel, niveau = self.vraag_titel(links, soort, nr, vrij, goed)
        vak.teken(s, links.y, links.x, links.h, links.w, titel, niveau, obj.randtekst() if bezig else "",
                  ("richting",) if bezig and obj.randtekst() else None)
        obj.teken(s, goed)
        if ind.maatje:
            self.teken_maatje(ind.maatje, goed, obj.denkt, gezicht, ballon, spring)

    def teken_tip(self, o, v, obj, r, tw, bezig, tip, spiek, kop, rol, uitleg):
        """Het vak onder een invoer-object: de tip tijdens het rekenen, de uitleg na het nakijken (dezelfde vakken als
        bij een gewone vraag: teken_tipvak en teken_uitleg)."""
        if not bezig:
            self.teken_uitleg(r, rol, [(kop, rol), ("", "")] + list(uitleg))
            return
        if not self.hulp.tips:
            tekst, trol = "Geen tips in deze reeks.", "dim"
        elif tip:
            tekst, trol = obj.hulp(o), "accent"
            if spiek and len(regels(tekst + KORT_HULP, tw)) <= r.h - 2:
                tekst += KORT_HULP
        else:
            tekst, trol = GEEN_TIP.get(v.invoer, "F1 = een tip."), "dim"
        self.teken_tipvak(r, "Tip", "F1" if self.hulp.tips else "", tekst, trol)

    def teken_reeks(self, ind, ses, nr, resultaten, vrij, goed):
        """Bovenaan, onder de broodkruimel: hoe ver je bent (de regel komt uit kern/overzicht.py). Op een groot scherm
        in een vak, anders één regel."""
        s, r = self.s, ind.reeks
        naam = "Vrij oefenen" if vrij else "Reeks"
        goed_lijst = [x["goed"] for x in resultaten or []] + ([goed] if goed is not None else [])  # vrij: geen lijst
        if ind.groot:
            vak.teken(s, r.y, r.x, r.h, r.w, naam)
            y, x = r.y + 1, r.x + 3
        else:
            s.put(r.y, r.x + 1, naam, "accent")
            y, x = r.y, r.x + 1 + len(naam) + 3
        regel = OZ.reeks_regel(goed_lijst, nr, self.totaal, ses.punten if ses.met_punten else None, ses.op_rij,
                               (self.vrij_goed + bool(goed), self.vrij_aantal + (goed is not None)) if vrij else None,
                               breed=r.rechts - 2 - x)
        for tekst, rol in regel:
            s.put(y, x, tekst[:max(0, r.rechts - 2 - x)], rol)
            x += len(tekst)

    def teken_spiek(self, o, v, r):
        """De spiekbrief in een vak, met het stuk van deze vraag in het licht (de rest gedimd). Past ze niet: PgUp,
        PgDn, het scrollwiel of een klik op PgUp/PgDn in de rand (vak.scroll_rand)."""
        s, b = self.s, r.binnen
        kop = o.kop_op_spiekbrief(v)
        brief, i_kop = [], None  # de regels, gebroken op de breedte van het vak (met dezelfde inspringing)
        for tekst, ro in o.spiekbrief():
            if tekst == kop:
                i_kop = len(brief)
            inspring = " " * (len(tekst) - len(tekst.lstrip()))
            brief += [(stuk, ro) for stuk in (textwrap.wrap(tekst, b.w, subsequent_indent=inspring + "  ")  # + "▸ " = r.w - 4
                                              if tekst.strip() else [""])]
        stuk, getoond = False, []
        for i, (tekst, ro) in enumerate(brief):
            if i_kop is not None:  # het stuk van de vraag: van het kopje tot de volgende lege regel
                stuk = i >= i_kop and (stuk or i == i_kop) and not (i > i_kop and not tekst.strip())
            getoond.append((("▸ " if i == i_kop else "  ") + tekst, (ro or "") if stuk or i_kop is None else "dim"))
        vak.teken(s, r.y, r.x, r.h, r.w, "Leerstof", o.naam)
        top = self.spiek_top if self.spiek_top is not None else (i_kop or 0)
        top, boven, onder = vak.lijst(s, r.y + 1, r.x + 2, r.h - 2, r.w - 4, getoond, top)
        if boven or onder:
            self.spiek_zicht = (top, r.h - 2)
            vak.scroll_rand(s, r.y, r.x, r.h, r.w, boven, onder)

    def teken_maatje(self, r, goed, tip, gezicht, ballon, spring):
        """De rechterkolom: het maatje, van boven tot onder."""
        s = self.s
        vak.teken(s, r.y, r.x, r.h, r.w, "Maatje")
        uitdrukking = "denken" if tip and goed is None else gezicht
        if AV.kan_pixels(s):
            AV.teken(s, r.y + 1 - spring, r.x + 2, self.app.avatar_config(), uitdrukking)
        else:
            s.put(r.y + 4, r.x + 2, A.TEKSTGEZICHT.get(uitdrukking, A.TEKSTGEZICHT["normaal"]), "accent")
        stukken = regels(ballon, r.w - 4) if ballon else []
        if len(stukken) <= min(3, r.onder - 1 - (r.y + I.MAATJE_H - 2)):  # heel of niet (een kort vak boven Stappen)
            for i, stuk in enumerate(stukken):
                s.put(r.y + I.MAATJE_H - 2 + i, r.x + 2, stuk, "accent")

    # ---- een vraag met een gewoon antwoordvak (fase 3) ----------------------------------

    def _stel_gewoon(self, kr, o, v, soort, ses, nr, resultaten, vrij):
        """Een vraag met een gewoon antwoordvak in vakken. Dezelfde werkwijze, hetzelfde nakijken en bewaren als
        Oefenaar._stel_vraag: klad (Tab, waar er klad is), getrapte tips (F1), dan de spiekbrief, één tweede kans.
        F3 = Rustig aan of uit (onthouden per kind)."""
        s = self.s
        lijnen = [v.model] if v.invoer == "lijn" else None  # aanduiden: de zoomstapel (zoals Oefenaar._stel_vraag)
        digi = v.invoer == "klok"  # een tijdstip typ je op het digitale klokje (#21)
        kb = Kladblad() if not lijnen and o.klad_voor(v) else None
        verplicht = kb is not None and o.klad_voor(v) == "verplicht"
        t = SimpleNamespace(buf="", melding="", melding_rol="fout", goed=None, tip=False, tiptekst="", tip_nr=0,
                            kb=kb, focus=KLAD if verplicht else ANTWOORD, plek=None, kop="", rol="", na=[], zo=[],
                            waarom=[], status=None, gezicht="normaal", ballon="", spring=False, lijnen=lijnen,
                            cursor=0)
        tips = o.tips(v)
        spiek = bool(o.spiekbrief()) and self.hulp.spiekbrief
        aantal = max(1, len(tips) + (kb is not None))  # zoals Oefenaar.volgende_tip
        periode = aantal + spiek
        tweede = v.invoer not in GEEN_TWEEDE_KANS and self.hulp.tweede_kans
        tip_gebruikt, eerste_fout, klad_ok, analyse = False, None, False, None
        self.spiek_top, self.spiek_zicht, self.spiek_open = None, None, False
        self.herkansing = False
        ses.vraag_getoond()
        lof = random.choice(LOF)
        while True:
            if s.te_klein():
                continue
            rustig = self.app.inst.rustig
            if t.goed is not None:
                laatste = not vrij and nr == self.totaal - 1
                knoppen = [("Enter", "naar je resultaat" if laatste else "volgende vraag", 10),
                           ("Esc", "stoppen", ESC)]
            else:
                tip_knop = "leerstof" if spiek and t.tip_nr % periode == periode - 1 else "tip"
                if lijnen:  # aanduiden: de pijl, zoomen en Enter (zoals Oefenaar._stel_vraag)
                    eerst = [("←→", "pijl", None), ("+", "zoom in", ord("+")), ("−", "zoom uit", ord("-")),
                             ("Enter", "hier!", 10)]
                else:
                    eerst = ([("Tab", "antwoord" if t.focus == KLAD else "klad", TAB)] if kb else []) + [
                        ("Enter", "regel nakijken" if t.focus == KLAD else "controleren", 10)]
                knoppen = eerst + ([("F1", tip_knop, HULP)] if self.hulp.tips else []) + [
                    ("Esc", "stoppen", ESC), ("F3", "alles tonen" if rustig else "rustig", RUSTIG)]
            s.nieuw(kr, knoppen)
            self.teken_gewoon(o, v, t, soort, ses, nr, resultaten, vrij, spiek, aantal, periode)
            if t.spring:
                s.pauze(170)
                t.spring = False
                continue
            self.open = t.goed is None  # voor de bewaker: nog niet nagekeken
            k = s.toets()
            if k == curses.KEY_RESIZE:
                continue
            if k == RUSTIG:  # Rustig aan of uit: onthouden voor dit kind
                self.app.inst.rustig = not rustig
                self.app.bewaar()
                continue
            wiel = isinstance(k, tuple) and k[0] == "scroll"
            if lijnen and wiel and t.goed is None:  # op de getallenlijn zoomt het wiel (zoals altijd)
                pass
            elif self.spiek_zicht and (top := vak.scroll_stap(k, *self.spiek_zicht)) is not None:  # de spiekbrief
                self.spiek_top = max(0, top)
                continue
            if t.goed is not None:
                if k in ENTER or k == ord(" "):
                    return t.buf, t.goed, False
                if k == ESC:
                    return t.buf, t.goed, True
                continue
            if k == ESC:  # al bevestigd in het kader (Scherm.bewaak, #33)
                s.cursor(False)
                return None
            if rustig and k != HULP:  # in Rustig staat een tip er maar even
                t.tip = False
            if k == HULP:
                if not self.hulp.tips:  # zonder hulp (een examen): F1 doet niets
                    continue
                t.tip = tip_gebruikt = True
                t.tip_nr += 1
                t.tiptekst = self.volgende_tip(o, v, tips, t.tip_nr, kb, spiek)
                if t.tiptekst is None:  # na de laatste tip: de spiekbrief (#20)
                    if self.spiek_open:  # ze staat al open: naar het stuk van deze vraag
                        self.spiek_top, t.tiptekst = None, SPIEK_TIP
                    else:  # geen plaats (of Rustig): over het hele scherm, zoals altijd
                        t.tip = False
                        self.spiekbrief(kr + ["Leerstof"], o, v)
                continue
            if kb and isinstance(k, tuple) and k[0] in ("focus", "klad"):  # een klik op het klad of het antwoord
                if k[0] == "klad":
                    t.focus = KLAD
                    kb.haal_terug(k[1])
                else:
                    t.focus = k[1]
                if t.focus != KLAD:
                    kb.rond_af()
                continue
            if kb and k == TAB:
                t.melding = ""
                if t.focus == KLAD:  # een regel zonder Enter verdwijnt niet: eerst nakijken (#22)
                    kb.melding = ""
                    kb.rond_af()
                    t.melding, t.melding_rol = kb.melding, kb.melding_rol or "fout"
                t.focus = ANTWOORD if t.focus == KLAD else KLAD
                continue
            if kb and t.focus == KLAD:
                kb.melding = ""
                if kb.toets(k, teken_van(k), KLAD_BREED) == LEEG_ENTER:
                    t.focus = ANTWOORD
                t.melding, t.melding_rol = kb.melding, kb.melding_rol or "fout"
                continue
            if lijnen:  # aanduiden: ←→, + −, het wiel of een klik; Enter = hier
                t.cursor, klaar = self.lijn_toets(lijnen, t.cursor, k, v)
                if not klaar:
                    continue
                t.buf = fmt(lijnen[-1].streepjes()[t.cursor])
            elif k not in ENTER:
                if digi and (ch := teken_van(k)) is not None and klok_cijfers(t.buf + ch) is None:
                    continue  # het klokje neemt alleen wat een tijdstip kan worden
                t.buf = s.bewerk(t.buf, k, VAK.get(v.invoer, 12))
                t.melding = ""
                continue
            getal = o.lees_vraag(v, t.buf)
            if verplicht and getal is not None:  # eerst het klad: zien hoe het kind het aanpakt
                ok, nodig = o.klad_klaar(v, kb.gelezen)
                if not ok:
                    t.melding, t.melding_rol, t.focus = nodig, "accent", KLAD
                    continue
            if getal is None:
                t.melding, t.melding_rol = ("Typ eerst je antwoord." if not t.buf.strip() else ONLEESBAAR.get(
                    v.invoer, "Dat is geen getal. Gebruik een komma voor kommagetallen, bv. 0,25.")), "fout"
                continue
            goed = o.nakijken(v, getal)
            d = o.diagnose(v, getal)
            opl = o.oplossing_of_niets(v) if kb else None
            if kb and kb.regels and opl:
                analyse = analyseer(opl.stappen, opl.paden, kb.gelezen)
                klad_ok = analyse["eerste"] is None and analyse["compleet"]
            if not goed and tweede and eerste_fout is None:
                # de tweede kans: een hulpje (als de denkfout herkend is) en de vraag om klad te maken
                eerste_fout = t.buf.strip()
                hulp = d[1] if d else "Nog niet juist."
                if kb:
                    hulp += (" Maak eens klad (Tab): reken stap voor stap." if not kb.regels else
                             " Kijk je klad nog eens na." + (f" {analyse['eerste'][2]}" if analyse and
                                                             analyse["eerste"] else ""))
                else:
                    hulp += " Probeer nog eens."
                t.melding, t.melding_rol = hulp, "fout"
                if not lijnen:  # op de getallenlijn blijft de pijl staan
                    t.buf = ""
                t.gezicht, t.ballon = "denken", "Probeer nog eens!"
                continue
            t.goed = goed
            werkwijze = {"tips": t.tip_nr, "eerste_fout": eerste_fout}
            if kb:
                werkwijze.update(klad=kb.teksten, klad_ok=klad_ok)
            extra_data = {k_: w for k_, w in werkwijze.items() if w not in (None, 0, [])}
            self.herkansing = eerste_fout is not None
            self.laatste_d = d
            ses.antwoord(v.sleutel, vraagtekst(v), t.buf.strip(), goed, d[0] if d else None, hulp=tip_gebruikt,
                         extra=extra_data or None, verwacht=v.verwacht, vaardigheid=o.id, leerjaar=v.leerjaar)
            extra = self.tijd_tekst(ses) + (f"  +{ses.laatste_punten} punten" if ses.laatste_punten else "")
            t.gezicht, t.ballon = A.reactie(goed, ses.op_rij, d[0] if d else None)
            t.spring = goed and self.app.inst.animaties and self.app.inst.avatar
            t.status = analyse["status"] if analyse else None
            self.nagekeken(o, v, t, goed, d, analyse, klad_ok, lof + extra if goed else extra, vrij)

    def nagekeken(self, o, v, t, goed, d, analyse, klad_ok, extra, vrij):
        """Wat er na het nakijken staat: de kop (in het vak Vraag), de uitleg ("Wat ging er mis?") en, waar de kern
        een voorbeeld heeft, "Zo kan het" (de stappen; naast jouw klad als er een klad-kolom is). Dezelfde teksten als
        in Oefenaar._stel_vraag."""
        opl = o.oplossing_of_niets(v) if o.klad_voor(v) else None
        stappen = [st.reken for st in opl.stappen] if opl and opl.stappen else []
        waarom = ([st.waarom for st in opl.stappen if st.waarom] or o.uitleg(v)[:2]) if stappen else o.uitleg(v)
        t.zo, t.waarom = [], []
        if goed:
            t.kop, t.rol = "✔ " + extra, "goed"
            t.na = ["Je klad is helemaal juist. Netjes gewerkt!"] if klad_ok else []
            if vrij:
                t.zo, t.waarom = stappen, waarom
        else:
            t.kop, t.rol = f"✘ Niet juist. Het juiste antwoord is {v.verwacht}.{extra}", "fout"
            eerste_klad = analyse["eerste"] if analyse else None
            in_klad = ([] if not eerste_klad else
                       [f"Dat zie je in je klad, regel {eerste_klad[0]} (!)."] if d and eerste_klad[1] == d[0] else
                       [f"In je klad: {eerste_klad[2]}"])
            t.na = ([d[1]] if d else []) + in_klad
            t.zo, t.waarom = stappen, waarom
        if not self.hulp.uitleg_na:  # zonder hulp (een examen): niet zeggen of het juist was
            t.gezicht, t.ballon, t.spring = "normaal", "", False
            t.kop, t.rol, t.na, t.zo, t.waarom, t.status = "Je antwoord is bewaard.", "info", [], [], [], None

    def zo_in_kolom(self, ind, t):
        """Komt "Zo kan het" in de klad-kolom (onder jouw klad)? Alleen als er een klad-kolom is en het past (ook in de
        breedte: anders in de uitleg, waar het niet afgekapt wordt)."""
        return bool(ind.klad and t.zo and ind.klad.h - (len(t.zo) + 2) >= 4
                    and all(len(r) <= ind.klad.w - 5 for r in t.zo))

    def uitleg_gewoon(self, ind, t):
        """De regels van het vak "Wat ging er mis?" (of "Goed!"): "Zo kan het" staat erin als het niet in de klad-kolom
        staat (zoals Oefenaar.uitwerking)."""
        if self.zo_in_kolom(ind, t) or not t.zo:
            return t.na + t.waarom
        return t.na + [("Zo kan het:", "bold")] + [("  " + r, "") for r in t.zo] + t.waarom

    # ---- het vak Vraag: de band, het model (of de getallenlijn), het antwoord, de melding (fase 3 en 4a) ----------

    def huidig_model(self, v, t):
        """Het model dat nu bij de vraag hoort: tijdens de vraag v.model, na het nakijken v.model_na (zoals
        Oefenaar._stel_vraag). Bij aanduiden is de getallenlijn zelf het antwoord: geen model."""
        if t.lijnen:
            return None
        return v.model if t.goed is None else (v.model_na or v.model)

    def vraag_inhoud(self, s, links, groot, v, t, bezig, max_y, krap=False, meten=False, naast_uitleg=None):
        """Wat er in het vak Vraag staat, van boven naar onder: de vraag op de band (het antwoordvak erachter als het
        past), het model of de getallenlijn, dan het antwoordvak of het digitale klokje, de melding en de hint (na het
        nakijken de kop). Naast een hoog model (HOOG) komt dat laatste ernaast, zoals op het gewone scherm.
        max_y = de eerste rij die niet meer mag (de hint wijkt); krap = geen lege rij onder de band; meten = op een
        _Meetvlak, om een indeling te kiezen (de melding telt dan voor één rij, de hint niet). naast_uitleg = na het
        nakijken de uitleg: naast een hoog model komt ze onder de kop als ze daar past (zoals op het gewone scherm),
        dan is self.uitleg_naast True en is er geen vak "Wat ging er mis?" nodig.
        Geeft (de rij onder de inhoud, de plaats van de cursor of None, de breedte die het model minstens nodig heeft)."""
        b = links.binnen
        lijn = t.lijnen[-1] if t.lijnen else None
        digi = v.invoer == "klok"
        vakje = lijn is None and not digi  # een gewoon antwoordvak
        vak_b = VAK.get(v.invoer, 12)
        ruimte = links.w - 7  # van links.x + 4 tot drie kolommen voor de rechterrand
        achter = (2 + vak_b + 2 + (1 + len(v.eenheid) if v.eenheid else 0)) if vakje else 0
        tekst = vraag_ruim(tekens.markeer(v.tekst, v.nadruk))
        if len(tekst) + achter > ruimte:  # met lucht past het vak er niet achter: dan zonder lucht
            tekst = tekens.markeer(v.tekst, v.nadruk)
        op_band = len(tekst) + achter <= ruimte
        lijnen = [tekst] if op_band else regels(tekst, ruimte)
        top = links.y + 1
        band_h = len(lijnen) + 2 * groot
        for r in range(top, top + band_h):
            s.put(r, links.x + 2, " " * (links.w - 4), "band")
        for i, regel in enumerate(lijnen):
            s.put(top + groot + i, links.x + 4, regel, "vraag")
        y = top + band_h + (0 if krap or lijn is not None else 1)  # aanduiden: de rij "Ingezoomd" is de lege rij
        rol = ("veld" if t.focus == ANTWOORD else "dim") if bezig else ("goedvak" if t.goed else "foutvak")
        actie = ("focus", ANTWOORD) if t.kb and bezig else None
        cursor = None
        if vakje and op_band:
            ay, ax = top + groot, links.x + 4 + len(tekst) + 2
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
        naast = mh > HOOG and b.w - mw - 3 >= DIGI_B
        if naast:
            fy, fx, fw = y, b.x + mw + 3, b.w - mw - 3
        else:
            fy, fx, fw = y + mh + (1 if mh else 0), b.x, b.w
        if vakje and not op_band:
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
            nodig = max(nodig, DIGI_B)
        in_klad = bool(t.kb and t.focus == KLAD)  # de melding staat dan bij het klad
        if bezig:
            if meten:
                fy += 1
            else:
                mel = regels(t.melding, fw)[:max(1, min(4, max_y - fy))] if t.melding and not in_klad else []  # voor de hint
                for i, stuk in enumerate(mel):
                    s.put(fy + i, fx, stuk, t.melding_rol)
                fy += max(1, len(mel))
                for stuk in hint_regels(HINTS.get(v.invoer, HINTS["getal"]), fw)[:3]:
                    if fy >= max_y:
                        break
                    s.put(fy, fx, stuk, "dim")
                    fy += 1
        else:
            for stuk in regels(t.kop, fw)[:3]:
                s.put(fy, fx, stuk, t.rol)
                fy += 1
            if naast and naast_uitleg and not meten:
                extra = self.uitleg_regels(naast_uitleg, fw)
                if fy + 1 + len(extra) <= links.onder - 1:
                    for i, (stuk, ro) in enumerate(extra):
                        s.put(fy + 1 + i, fx, stuk, ro)
                    fy += 1 + len(extra)
                    self.uitleg_naast = True
        return (max(fy, y + mh) if naast else fy), cursor, nodig

    def kies_indeling(self, v, t, bezig):
        """De indeling voor deze vraag: de eerste die past (gemeten op een _Meetvlak). Eerst met het maatje, dan
        zonder; met een klad eerst een klad-kolom (het vak Vraag 36 breed, dan zo breed als kan), dan het klad onder
        de vraag (als een breed model geen kolom toelaat); als het moet zonder lege rij onder de band (krap).
        Past niets, dan de indeling die het minst tekortkomt. Geeft (indeling, klad onder?, krap?)."""
        s = self.s
        h, w = s.maat()
        rustig = self.app.inst.rustig
        klok = s.klokvenster is not None and s.klokvenster.toont()
        met_maatje = [True, False] if self.app.inst.avatar and not rustig else [False]
        if t.kb is None:
            kandidaten = [(I.oefenscherm(h, w, maatje=m, klokvenster=klok), False) for m in met_maatje]
        else:
            kandidaten = []
            for m in met_maatje:
                breedst = I.blok(h, w).w - (I.MAATJE_B if m or klok else 0) - I.KLAD_MIN
                for vb in dict.fromkeys((36, max(36, breedst))):
                    kandidaten.append((I.oefenscherm(h, w, maatje=m, klokvenster=klok, klad=True, vraag_b=vb), False))
            kandidaten += [(I.oefenscherm(h, w, maatje=m, klokvenster=klok), True) for m in met_maatje]
        uitleg = not bezig and self.hulp.uitleg_na
        tip = bezig and self.hulp.tips and (not rustig or t.tip)
        beste = None
        for ind, onder in kandidaten:
            if t.kb is not None and not onder and ind.klad is None:
                continue  # geen plaats voor een klad-kolom
            reserve = KLAD_ONDER if onder else (3 if tip or uitleg else 0)
            for krap in (False, True):
                meet = _Meetvlak(s)
                meet.klokvenster = None  # meten opent geen klokvenster (vraag_inhoud kent het al)
                eind, _, nodig = self.vraag_inhoud(meet, ind.links, ind.groot, v, t, bezig, 0, krap, meten=True)
                b = ind.links.binnen
                tekort = (max(0, eind - (ind.links.onder - 1 - reserve)) +
                          100 * max(0, nodig - b.w, meet.rechts - (b.x + b.w)))
                if tekort == 0:
                    self.past = True
                    return ind, onder, krap
                if beste is None or tekort < beste[0]:
                    beste = (tekort, ind, onder, krap)
        self.past = False  # voor de tests: niets paste (dan de indeling die het minst tekortkomt)
        return beste[1:]

    def teken_gewoon(self, o, v, t, soort, ses, nr, resultaten, vrij, spiek, aantal, periode):
        """Bovenaan de reeks; links Vraag (de band, het model, het antwoordvak, de melding en de hint), Tip (na het
        nakijken de uitleg) en de Spiekbrief; het klad in een kolom ernaast (of onder de vraag); rechts het maatje.
        Rustig: alleen Vraag en Klad."""
        s = self.s
        rustig = self.app.inst.rustig
        bezig = t.goed is None
        model = self.huidig_model(v, t)
        if isinstance(model, Wijzerklok) and s.klokvenster is not None:  # eerst de klok in het venster zetten (of
            M.teken_model(_Meetvlak(s), 0, model, uitslag=t.goed, tekst=v.tekst)  # niet): dan weet toont() het
        ind, onder, krap = self.kies_indeling(v, t, bezig)
        links, groot = ind.links, ind.groot
        if not rustig:
            self.teken_reeks(ind, ses, nr, resultaten, vrij, t.goed)
        tip = bezig and self.hulp.tips and (not rustig or t.tip)
        reserve = KLAD_ONDER if onder else (3 if tip or (not bezig and self.hulp.uitleg_na) else 0)
        self.uitleg_naast = False
        naast_uitleg = self.uitleg_gewoon(ind, t) if not bezig and not onder and self.hulp.uitleg_na else None
        y, cursor, _ = self.vraag_inhoud(s, links, groot, v, t, bezig, links.onder - 1 - reserve, krap,
                                         naast_uitleg=naast_uitleg)
        vraag_h = min(y - links.y + 1, links.h - reserve)
        tip_r = spiek_r = None
        if onder:  # het klad onder de vraag, met Tip (of de uitleg) ernaast; geen spiekbrief
            vraag_r = I.Rechthoek(links.y, links.x, vraag_h, links.w)
            ry, rh = vraag_r.onder, links.onder - vraag_r.onder
            zij = tip or (not bezig and self.hulp.uitleg_na)

            def klad_r(zij):
                kw = max(I.KLAD_MIN, min(I.KLAD_MAX, links.w // 2)) if zij else links.w
                return I.Rechthoek(ry, links.rechts - kw, rh, kw)
            ind = dataclasses.replace(ind, klad=klad_r(zij))
            uitleg = [] if bezig else self.uitleg_gewoon(ind, t)
            if not bezig and not uitleg:
                zij = False
                ind = dataclasses.replace(ind, klad=klad_r(False))
            if zij:
                tip_r = I.Rechthoek(ry, links.x, rh, links.w - ind.klad.w)
        else:
            uitleg = [] if bezig or self.uitleg_naast else self.uitleg_gewoon(ind, t)
            if tip:
                vraag_r, tip_r, spiek_r = I.verdeel(links, vraag_h, True, spiek and not rustig)
            elif uitleg:
                vraag_r, tip_r, spiek_r = self.verdeel_uitleg(links, vraag_h, spiek and not rustig, uitleg)
            else:  # een examen, Rustig zonder tip, of niets uit te leggen: de vraag krijgt de vrije plaats
                vraag_r = links
        titel, niveau = self.vraag_titel(links, soort, nr, vrij, t.goed)
        vak.teken(s, vraag_r.y, vraag_r.x, vraag_r.h, vraag_r.w, titel, niveau,
                  "F3 alles" if rustig else "F3 rustig", RUSTIG)
        if tip_r and bezig:
            self.teken_tip_gewoon(t, tip_r, spiek, aantal, periode)
        elif tip_r:
            self.teken_uitleg(tip_r, t.rol, uitleg)
        self.spiek_zicht = None
        if spiek_r:  # de spiekbrief, open waar er plaats is (in een examen en in Rustig niet)
            self.teken_spiek(o, v, spiek_r)
        self.spiek_open = spiek_r is not None
        t.plek = None
        if ind.klad:
            self.teken_klad(ind, t, bezig)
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
        s, b = self.s, r.binnen
        i = (t.tip_nr - 1) % periode + 1 if t.tip_nr else 0
        if t.tip and t.tiptekst == SPIEK_TIP:
            titel, tekst, rol = "Leerstof", SPIEK_TIP, "accent"
        elif t.tip and t.tiptekst:
            titel = f"Tip {i} van {aantal}  " + "●" * i + "○" * (aantal - i) if aantal > 1 else "Tip"
            tekst = t.tiptekst.removesuffix(MEER_HULP)
            if tekst.startswith("Tip") and ": " in tekst:  # "Tip 1 van 3: …": het nummer staat al in de rand
                tekst = tekst.split(": ", 1)[1]
            rol = "accent"
        else:
            volgende = t.tip_nr % periode + 1
            titel, rol = "Tip", "dim"
            tekst = (f"F1 = tip {volgende} van {aantal}" if volgende <= aantal else "F1 = de leerstof")
        if spiek and t.tip_nr % periode == periode - 1:
            onder = "F1 leerstof"
        else:
            onder = "F1 volgende" if t.tip and t.tip_nr else "F1"
        self.teken_tipvak(r, titel, onder, tekst, rol)

    def teken_tipvak(self, r, titel, onder, tekst, rol):
        """Het vak Tip: de titel in de rand, onderaan F1 (klikbaar), de tekst gebroken op de breedte van het vak."""
        s, b = self.s, r.binnen
        vak.teken(s, r.y, r.x, r.h, r.w, titel, "", onder, HULP)
        vak.lijst(s, r.y + 1, b.x, r.h - 2, b.w, [(stuk, rol) for stuk in regels(tekst, b.w)])

    @staticmethod
    def uitleg_regels(uitleg, breed):
        """De regels van het vak "Wat ging er mis?", gebroken op breed."""
        uit = []
        for regel in uitleg:
            tekst, ro = regel if isinstance(regel, tuple) else (regel, "accent")
            uit += [(stuk, ro) for stuk in regels(tekst, breed, "  " if ro == "" else "")]
        return uit

    def verdeel_uitleg(self, links, vraag_h, spiek, uitleg):
        """Na het nakijken: Vraag, de uitleg en de Spiekbrief. Past de uitleg niet naast de Spiekbrief, dan wijkt de
        Spiekbrief: wat er misging, gaat voor (0.37.1; vroeger bleef er bij een hoog model één rij "…" over)."""
        vraag_r, tip_r, spiek_r = I.verdeel(links, vraag_h, False, spiek)
        if spiek_r and len(self.uitleg_regels(uitleg, tip_r.binnen.w)) > tip_r.h - 2:
            return I.verdeel(links, vraag_h, False, False)
        return vraag_r, tip_r, spiek_r

    def teken_uitleg(self, r, rol, uitleg):
        """Na het nakijken: "Wat ging er mis?" (of "Goed!") met de uitleg; past ze niet, dan eindigt ze op …"""
        s, b = self.s, r.binnen
        vak.teken(s, r.y, r.x, r.h, r.w, {"goed": "Goed!", "fout": "Wat ging er mis?"}.get(rol, "Uitleg"))
        uit = self.uitleg_regels(uitleg, b.w)
        if len(uit) > r.h - 2:
            uit = uit[:r.h - 3] + [("…", "dim")]
        vak.lijst(s, r.y + 1, b.x, r.h - 2, b.w, uit)

    def teken_klad(self, ind, t, bezig):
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
                onder = ([(stuk, t.melding_rol) for stuk in regels(t.melding, kw - 1)[:6]] if t.melding else
                         [(stuk, "dim") for deel in KLAD_HINT.split(" · ") for stuk in regels(deel, kw - 1)])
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
