"""Een invoer-object in het vak Vraag (fase 2 en 4b): het rooster en de staartdeling (Cijferen), de breukbalk, het
honderdveld, de schatkaart en de wijzers. Mengklasse van OefenScherm (oefenscherm.py); de lus is Oefenaar.vraag_lus."""

import random
import re
from types import SimpleNamespace

from . import digitaal as DG
from . import indeling as I
from . import tekens, vak
from ..kern import licht
from ..kern.werkwijze import (GEEN_TIPS, KORT_HULP, LOF, NOG_EENS, NOG_EENS_MAATJE, kop_fout, kop_goed,
                              kop_onderweg, tweede_kans)
from .scherm import HULP
from .tekst import hint_regels, melding_regels, regels, uitleg_regels
from .werkwijze import GEEN_TWEEDE_KANS, INVOER

# de invoer-objecten in het vak Vraag: het rooster en de staartdeling (fase 2), de breukbalk, het honderdveld, de
# schatkaart en de wijzers (fase 4b), de meerkeuzevraag en de ordenlijst (0.46), de invultabel (0.49)
INVOER_VAK = {"rooster", "staart", "balk", "snij", "veld", "coord", "wijzers", "meerkeuze", "orden", "invultabel", "raster",
              "leestekst", "leestekst_zin", "frans_tabel"}
GEEN_TIP = {"rooster": "F1 = een tip voor dit vakje.", "staart": "F1 = een tip voor deze stap."}


VRAAG_MAX = 3  # zoveel rijen mag de vraag boven een invoer-object krijgen (een lange zin breekt af, 0.48)


def ruim(tekst):
    """De vraag met meer lucht rond + − × : = (ze moet opvallen; groter kan niet in een terminal). Een zin (een woord
    van 4 letters) niet: "Foutenjager: …" blijft zoals het is (zoals vraag_ruim bij een gewone vraag)."""
    if re.search(r"[^\W\d_]{4}", tekst):
        return tekst
    return re.sub(r" ?([+−×:=]) ?", r"  \1  ", tekst).strip()


def vraag_regels(tekst, breed):
    """De vraag boven een invoer-object, afgebroken op breed: hoogstens VRAAG_MAX rijen."""
    uit = regels(tekst, breed)
    if len(uit) > VRAAG_MAX:
        uit = uit[:VRAAG_MAX]
        uit[-1] = uit[-1][:breed - 1].rstrip(" ,") + "…"
    return uit


class ObjectVraag:
    """Het deel van de Oefenaar dat een vraag met een invoer-object stelt en tekent (mengklasse)."""

    def _stel_rooster(self, kr, o, v, soort, ses, nr, resultaten, vrij):
        """Een invoer-object in vakken: het rooster en de staartdeling (fase 2), de breukbalk, het honderdveld, de
        schatkaart en de wijzers (fase 4b). Hetzelfde nakijken en bewaren als _stel_gewoon, ook de tweede
        kans (niet waar het object zelf stap voor stap nakijkt: GEEN_TWEEDE_KANS)."""
        obj = INVOER[v.invoer](v, o)
        if hasattr(obj, "plaatswaarden"):  # het rooster: de keuze van het kind (#18)
            obj.plaatswaarden = self.plaatswaarden
        if hasattr(obj, "zet_niveau"):  # het rooster: hulp op Makkelijk en Normaal (#19)
            obj.zet_niveau(self.niveau)
        if self.hulp.stil:
            obj.zet_stil()
        spiek = bool(o.spiekbrief()) and self.hulp.spiekbrief
        t = SimpleNamespace(goed=None, buf="", tip=False, gezicht="normaal", ballon="", spring=False, kop="", rol="",
                            uitleg=[], eerste_fout=None, laatste_hulp=None, obj=obj)  # laatste_hulp: nog eens F1 = de spiekbrief
        tip_gebruikt = False
        tweede = v.invoer not in GEEN_TWEEDE_KANS and self.hulp.tweede_kans
        self.kans_melding = ""  # na een eerste fout: het hulpje (tot de volgende toets), in plaats van obj.melding
        self.blad = {}  # de leerstof opent bij het stuk van de vraag
        self.herkansing = False
        self.begin_leerstof(o, v)
        ses.vraag_getoond()
        lof = random.choice(LOF)

        def toets(k):
            nonlocal tip_gebruikt
            if k == HULP:
                if not self.hulp.tips:
                    return
                t.tip = tip_gebruikt = True
                self.licht_stand = licht.NA_HULP
                hulp = obj.hulp(o)
                if spiek and hulp == t.laatste_hulp:
                    if self.leerstof:
                        self.leerstof.spiek()
                    t.laatste_hulp, t.tip = None, False
                    self.spiekbrief(kr + ["Leerstof"], o, v)
                else:
                    t.laatste_hulp = hulp
                return
            uit = obj.toets(k)
            if obj.fouten:   # een fout onderweg (stap voor stap)
                self.licht_stand = licht.NA_HULP
            if getattr(obj, "plaatswaarden", None) not in (None, self.plaatswaarden):
                self.zet_plaatswaarden(obj.plaatswaarden)
            if uit is None or self.zet_alleen:
                self.kans_melding = ""
                return
            t.buf, getal = uit
            goed = o.nakijken(v, getal) and not obj.fouten
            d = (obj.diagnose or o.diagnose_rijen(v, obj.rijen())) or o.diagnose(v, getal)
            if self.leerstof:
                self.leerstof.poging(goed, tip_gebruikt)
            if not goed and tweede and t.eerste_fout is None:  # de tweede kans (zoals _stel_gewoon)
                t.eerste_fout = t.buf.strip()
                self.licht_stand = licht.NA_HULP
                self.kans_melding = tweede_kans(o.hint_bij_fout(v, d)) + NOG_EENS
                t.gezicht, t.ballon = "denken", NOG_EENS_MAATJE
                return
            t.goed = goed
            self.herkansing = t.eerste_fout is not None
            extra_data = {"stapfouten": obj.fouten} if obj.fouten else {}
            if t.eerste_fout is not None:
                extra_data["eerste_fout"] = t.eerste_fout
            tijd, punten = self.bewaar_antwoord(ses, o, v, t, t.buf, goed, d, tip_gebruikt, extra_data or None)
            extra = tijd + punten
            if goed:
                # vrij: de uitwerking; anders wat het onderwerp bij een juist antwoord zegt (Cultuur: het weetje)
                t.kop, t.rol, t.uitleg = kop_goed(lof, extra), "goed", (self.uitwerking(o, v) if vrij else
                                                                         list(getattr(o, "bij_juist", lambda *_: [])(v, getal)))
            elif obj.fouten and getal == v.antwoord:
                t.kop, t.rol = kop_onderweg(obj.fouten, extra), "accent"
                t.uitleg = ([d[1]] if d else []) + o.uitleg(v)
            else:
                juist_staat_er = getattr(v.model, "toon_juist", False)   # T10: de kolom toont de juiste volgorde
                t.kop, t.rol = kop_fout(None if juist_staat_er else v.verwacht, extra), "fout"
                t.uitleg = ([d[1]] if d else []) + self.uitwerking(o, v)
            if not self.hulp.uitleg_na:
                self.zonder_uitslag(t)
                t.uitleg = []

        teken = self.teken_leestekst if getattr(obj, "leestekst", False) else self.teken  # TB5: een eigen scherm
        return self.vraag_lus(kr, nr, vrij, t, lambda: self.zonder_f1(obj.knoppen()),
                              lambda: teken(o, v, obj, soort, ses, nr, resultaten, vrij, t.goed, t.tip, spiek,
                                                 t.kop, t.rol, t.uitleg, t.gezicht, t.ballon, t.spring),
                              toets, wacht=getattr(obj, "wacht_ms", lambda: None))

    def indeling(self, obj):
        """De vakken voor deze vraag; het object krijgt zijn plaats links in het vak Vraag. Is het breder dan dat vak,
        dan krijgt het de volle breedte (zonder maatje)."""
        s = self.s
        h, w = s.maat()
        breed = obj.breedte(s)  # eerst meten: de wijzers zetten zo ook de klok in het klokvenster (of niet)
        klok = s.klokvenster is not None and s.klokvenster.toont()
        ind = I.oefenscherm(h, w, maatje=self.met_maatje, klokvenster=klok)
        obj.plaats(ind.links.binnen.x, ind.links.binnen.w)
        if ind.maatje and max(breed, obj.breedte(s)) > ind.links.binnen.w:
            ind = I.oefenscherm(h, w, maatje=False)
            obj.plaats(ind.links.binnen.x, ind.links.binnen.w)
        return ind

    def tekst_naast(self, obj, b, ob=None):
        """Komen de melding en de hint naast het object (een hoog object, als er rechts genoeg plaats is)?"""
        ob = obj.breedte(self.s) if ob is None else ob
        return bool(getattr(obj, "naast", None)) and b.w - ob - 3 >= DG.COMPACT_B

    def teken(self, o, v, obj, soort, ses, nr, resultaten, vrij, goed, tip, spiek, kop, rol, uitleg,
              gezicht, ballon, spring):
        s = self.s
        ind = self.indeling(obj)
        kader = ind.links
        links = self.midden(kader, max(obj.breedte(s) + 2 * I.BINNEN_X, len(ruim(v.tekst)) + 8))
        if links is not kader:
            obj.plaats(links.binnen.x, links.binnen.w)
        b = links.binnen
        bezig = goed is None
        self.teken_reeks(ind, ses, nr, resultaten, vrij, goed)
        vy = links.y + 2      # de vraag, op een band met een rij erboven en eronder
        vraag = vraag_regels(ruim(tekens.markeer(v.tekst, v.nadruk)), links.w - 8)
        oy = vy + len(vraag) + 2  # het object, na een lege rij
        melding = self.taal(getattr(self, "kans_melding", "") or obj.melding)
        open_tip = self.taal(obj.hulp(o)) if bezig and tip and self.hulp.tips else ""
        kop, uitleg = self.taal(kop), self.taal(list(uitleg))   # Frans op Moeilijk: in het Frans (#180)
        tip_h = 0 if self.hulp.stil else self.tip_rijen(links, open_tip)
        alles = [] if bezig else [(kop, rol), ("", "")] + list(uitleg)  # na het nakijken: de kop en de uitleg
        obj.teken(s, oy, goed, tip)   # eerst: de wijzers weten pas dan of de klok in het klokvenster staat
        # de eerste rij onder het object: daar komt de rand (of de melding); gemeten, want niet elk object telt zijn
        # hoogte vanaf dezelfde rij (de wijzers tekenen een rij lager)
        onder = oy + max(obj.hoogte(not bezig), obj.meet(s, staten=(goed,)).onder)
        melding_rol = "fout" if getattr(self, "kans_melding", "") else obj.melding_rol
        ob = obj.breedte(s)
        naast = self.tekst_naast(obj, b, ob)  # een hoog object: de tekst ernaast
        if naast:
            # een laag object (breuk × breuk op het rasterveld, 0.54): de tekst begint bovenaan, anders 3 rijen lager
            mx, mw, my = b.x + ob + 3, b.w - ob - 3, oy + (3 if onder - oy >= 8 else 0)
        else:
            mx, mw, my = b.x, b.w, onder + 1
        mel = melding_regels(melding, mw, I.MELDING_NAAST_MAX if naast else I.MELDING_ONDER_MAX,
                             melding_rol) if bezig and melding else []
        hint = hint_regels(obj.hint, mw) if bezig else []  # de hele hint (#86)
        grens = onder if naast else links.onder - 1 - tip_h  # de onderrand van Vraag, dan Tip (minstens 3 rijen)
        tussen = max(1, len(mel))  # een rij voor de melding, ook als er (nog) geen is
        if not naast and my + tussen + len(hint) > grens and not mel:
            tussen = 0  # te weinig plaats: eerst de lege rij voor de melding weg
        if not naast and my + tussen + len(hint) > grens:
            my -= 1  # dan de lege rij onder het object
        while hint and my + tussen + len(hint) > grens:
            hint.pop()
        if bezig:  # de melding en de hint: onder het object (na een lege rij) of ernaast
            onder_hint = vak.melding_hint(s, my, mx, mel, melding_rol, hint, tussen)
            if not naast:
                onder = onder_hint
        if self.hulp.stil:
            vraag_r, tip_r, spiek_r = kader, None, None
        elif bezig:
            teksten = (self.taal(obj.hulp(o) + KORT_HULP), open_tip) if open_tip and spiek else (open_tip,)
            vraag_r, tip_r, spiek_r = self.verdeel_tip(links, onder - links.y + 1,
                                                       spiek and getattr(o, "leerstof_tijdens_vraag", True), *teksten)
        else:
            vraag_r, tip_r, spiek_r = self.verdeel_uitleg(links, onder - links.y + 1, spiek, alles)
        ernaast = []  # past de uitleg niet onder een hoog object, dan ernaast (waar tijdens de vraag de hint stond)
        if not bezig and naast and len(uitleg_regels(alles, tip_r.binnen.w)) > tip_r.h - 2:
            ernaast = uitleg_regels(alles, mw)
            if my + len(ernaast) <= onder:
                vraag_r, tip_r, spiek_r = links, None, None
            else:
                ernaast = []
        titel, niveau = self.vraag_titel(links, soort, nr, vrij, goed)
        richting = getattr(obj, "links", None)  # het rooster: een klik op de typrichting = r
        vak.teken(s, vraag_r.y, vraag_r.x, vraag_r.h, vraag_r.w, titel, niveau, obj.randtekst() if bezig else "",
                  ord("r") if bezig and richting is not None else None)
        for i, (stuk, ro) in enumerate(ernaast):
            s.put(my + i, mx, stuk, ro)
        for r in range(vy - 1, vy + len(vraag) + 1):  # de band: één spatie van de rand
            s.put(r, links.x + 2, " " * (links.w - 4), "band")
        for i, regel in enumerate(vraag):
            s.put(vy + i, links.x + 4, regel, "vraag")
        if tip_r:
            self.teken_tip(o, v, obj, tip_r, b.w, bezig, tip, spiek, kop, rol, uitleg)
        if spiek_r:  # de spiekbrief, altijd open (de ontwikkelaar, 22/11); in een examen niet
            self.teken_spiek(o, v, spiek_r)
        if ind.maatje:
            self.teken_maatje(ind.maatje, goed, tip, gezicht, ballon, spring)
        if bezig and obj.cursor_pos:
            s.cursor(True, *obj.cursor_pos)
        else:
            s.cursor(False)

    def teken_tip(self, o, v, obj, r, tw, bezig, tip, spiek, kop, rol, uitleg):
        """Het vak onder een invoer-object: de tip tijdens het rekenen, de uitleg na het nakijken (dezelfde vakken als
        bij een gewone vraag: teken_tipvak en teken_uitleg)."""
        if not bezig:
            self.teken_uitleg(r, rol, [(kop, rol), ("", "")] + list(uitleg))
            return
        if not self.hulp.tips:
            tekst, trol = GEEN_TIPS, "dim"
        elif tip:
            tekst, trol = obj.hulp(o), "accent"
            if spiek and len(regels(self.taal(tekst + KORT_HULP), tw)) <= r.h - 2:
                tekst += KORT_HULP
            tekst = self.taal(tekst)
        else:
            tekst, trol = GEEN_TIP.get(v.invoer, "F1 = een tip."), "dim"
        self.teken_tipvak(r, "Tip", "F1" if self.hulp.tips else "", tekst, trol)
