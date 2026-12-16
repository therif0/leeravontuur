"""Bouwsteen TB5 (T8, 0.62): een leestekst met vragen (Taal › Begrijpend lezen;
werk/afgewerkt/taal/begrijpend-lezen.md).

Het scherm (OefenScherm via `teken_leestekst`, dezelfde lus en hetzelfde bewaren als elk invoer-object):
- bovenaan de reeks; dan het vak met de tekst (de titel in de rand, scrollen met PgUp/PgDn, het wieltje of een klik op
  PgUp/PgDn in de rand); de zin waarover de vraag gaat licht op (▸ in de kantlijn);
- daaronder het vak Vraag: de vraag op een band en de keuzes (a, b, c, d), of bij "Waar staat het?" alleen de vraag:
  dan kies je een zin in de tekst (↑↓, Enter, of een klik op de zin);
- onderaan het vak Tip (F1; de tweede tip scrolt naar de alinea waar het staat); na het nakijken de uitleg, en in de
  tekst licht de zin op waar het antwoord staat.
Het maatje staat er alleen als het vak Vraag dan nog breed genoeg is om rustig te lezen (TEKST_MIN).
De logica (de teksten, nakijken, denkfouten, tips) staat in kern/taal/lezen.py; het model in kern/modellen.Leestekst.
"""

import curses

from . import indeling as I
from . import vak
from ..kern.werkwijze import GEEN_TIPS, HINTS, KORT_HULP, NOG_NIET, NOG_EENS
from .keuzes import MeerkeuzeInvoer
from .scherm import ENTER, ENTER_TOETS, ESC, HULP
from .tekst import hint_regels, leesbaar, melding_regels, regels, uitleg_regels

TEKST_B = 74      # zo breed hoogstens een regel van de tekst (rustig lezen, ook op een breed scherm)
TEKST_MIN = 56    # smaller dan dit: geen maatje, de tekst krijgt de hele breedte
TEKST_MIN_H = 5   # zoveel regels tekst minstens
KANT = "▸"        # in de kantlijn: deze zin licht op


def regels_van(model, breed):
    """De tekst als regels om te tekenen: [(stukken, alinea)] met stukken = [(tekst, zin-nummer)]; tussen twee alinea's
    een lege regel (stukken = []). Een gewone alinea loopt door (afgebroken op breed), een lijst (tabel, opsomming)
    houdt een regel per zin (te lang: afgeknipt)."""
    uit, n, na_kop = [], 0, False
    for a, (lijst, zinnen) in enumerate(model.alineas):
        if uit and not na_kop:  # een tussentitel staat direct boven zijn alinea
            uit.append(([], a))
        na_kop = n in model.koppen
        if lijst:
            for z in zinnen:
                uit.append(([(leesbaar(z)[:breed], n)], a))
                n += 1
            continue
        regel, lang = [], 0
        for z in zinnen:
            for woord in leesbaar(z).split():   # ASCII: sœur als soeur, vóór het meten (#177)
                extra = len(woord) + (1 if lang else 0)
                if lang and lang + extra > breed:
                    uit.append((regel, a))
                    regel, lang, extra = [], 0, len(woord)
                if regel and regel[-1][1] == n:
                    regel[-1] = (regel[-1][0] + " " + woord, n)
                else:
                    regel.append(((" " if lang else "") + woord, n))
                lang += extra
            n += 1
        if regel:
            uit.append((regel, a))
    return uit


class LeestekstInvoer(MeerkeuzeInvoer):
    """Een meerkeuzevraag bij de tekst (zoals B1: de letter, ↑↓ en Enter, of een klik; geen tweede kans). Het object
    onthoudt ook wat de tekst doet: welke zin oplicht, waar hij moet staan (scrollen), de tips."""
    leestekst = True
    geen_tweede_kans = True
    kies_zin = False
    vraag_is_zin = True  # in het resultaat de vraag zoals ze is (geen " ?" erachter)

    def __init__(self, v, o):
        super().__init__(v, o)
        self.hint = HINTS["leestekst_zin" if self.kies_zin else "leestekst"]
        self.tips = list(o.tips(v))
        self.tip_nr, self.tiptekst = 0, ""
        self.naar = self.eerste_licht()  # de zin die in beeld moet (eerst de zin die oplicht), of None
        self.naar_alinea = None          # na de tweede tip: deze alinea bovenaan
        self.gekozen_zin = None

    @property
    def tips_op(self):
        return self.tip_nr >= len(self.tips)

    def eerste_licht(self):
        return self.m.licht[0] if self.m.licht else None

    def hulp(self, o):
        """F1: de volgende tip (de laatste blijft staan: nog eens F1 = de Leerstof). De tweede tip zegt in welke alinea
        het staat: die komt bovenaan in beeld."""
        if not self.tips:
            return o.tip(self.v)
        self.tip_nr = min(self.tip_nr + 1, len(self.tips))
        self.tiptekst = self.tips[self.tip_nr - 1]
        if self.tip_nr == 2:
            self.naar_alinea = self.o.alinea(self.v)
        return self.tiptekst

    def knoppen(self):
        return [("↑↓", "kiezen", None), ("Enter", "ok", ENTER_TOETS), ("PgDn", "tekst", curses.KEY_NPAGE),
                ("F1", "tip", HULP), ("Esc", "stoppen", ESC)]

    def zin_rol(self, n, bezig, uitslag):
        """(rol, teken in de kantlijn) van zin n, of None (gewoon)."""
        if bezig:
            return ("accent", KANT) if n in self.m.licht else None
        if n in self.m.bron and self.toon_bron():
            return ("goed", "✔") if self.kies_zin else ("accent", KANT)
        if self.kies_zin and n == self.gekozen_zin:
            return ("fout", "✘")
        return None

    def toon_bron(self):
        """Na het nakijken de zin met het antwoord tonen, behalve als 'Waar staat het?' nog volgt."""
        return not self.v.data.get("waar_volgt")

    def zin_zone(self, n):
        return None


class WaarInvoer(LeestekstInvoer):
    """Waar staat het? Kies de zin waar het antwoord staat: ↑↓ (de zin licht op en komt in beeld), Enter, of een klik
    op de zin. Hier wel een tweede kans (er zijn veel zinnen)."""
    geen_tweede_kans = False
    kies_zin = True

    def __init__(self, v, o):
        super().__init__(v, o)
        self.zin = 0
        self.zichtbaar = set()  # de zinnen die nu in beeld staan (het scherm vult dit in)
        self.aantal = sum(len(z) for _, z in self.m.alineas)
        self.naar = 0

    def regels(self, uitslag=None):
        return []

    def knoppen(self):
        return [("↑↓", "zin", None), ("Enter", "deze zin", ENTER_TOETS), ("PgDn", "tekst", curses.KEY_NPAGE),
                ("F1", "tip", HULP), ("Esc", "stoppen", ESC)]

    def zin_rol(self, n, bezig, uitslag):
        if bezig:
            return ("cursor", KANT) if n == self.zin else None
        return super().zin_rol(n, bezig, uitslag)

    def zin_zone(self, n):
        return ("zin", n)

    def toets(self, k):
        if isinstance(k, tuple):
            if k[0] == "zin" and 0 <= k[1] < self.aantal:
                self.zin = k[1]
                return self.klaar()
            return None
        if k in (curses.KEY_UP, curses.KEY_DOWN):
            omlaag = k == curses.KEY_DOWN
            if self.zichtbaar and self.zin not in self.zichtbaar:  # gescrold: verder vanaf wat in beeld staat
                self.zin = min(self.zichtbaar) if omlaag else max(self.zichtbaar)
            else:
                self.zin = max(0, min(self.aantal - 1, self.zin + (1 if omlaag else -1)))
            self.naar = self.zin
        elif k in ENTER:
            return self.klaar()
        return None

    def klaar(self):
        self.gekozen_zin = self.zin
        return f"zin {self.zin + 1}", self.zin


INVOER = {"leestekst": LeestekstInvoer, "leestekst_zin": WaarInvoer}


class LeestekstScherm:
    """Voor de Oefenaar (mengklasse van OefenScherm): het scherm van een leestekst."""

    def indeling_leestekst(self):
        s = self.s
        h, w = s.maat()
        klok = s.klokvenster is not None and s.klokvenster.toont()
        ind = I.oefenscherm(h, w, maatje=self.app.inst.avatar, klokvenster=klok)
        if ind.maatje and ind.links.binnen.w < TEKST_MIN:
            ind = I.oefenscherm(h, w, maatje=False)
        return ind

    def teken_leestekst(self, o, v, obj, soort, ses, nr, resultaten, vrij, goed, tip, spiek, kop, rol, uitleg,
                        gezicht, ballon, spring):
        s = self.s
        uitleg = self.taal(list(uitleg))   # Frans op Moeilijk: de hulp in het Frans (#180)
        ind = self.indeling_leestekst()
        links, b = ind.links, ind.links.binnen
        bezig = goed is None
        obj.plaats(b.x, b.w)
        self.teken_reeks(ind, ses, nr, resultaten, vrij, goed)
        # het vak Vraag (onderaan) en het vak Tip of de uitleg: eerst meten, de tekst krijgt de rest
        from .vraag_object import vraag_regels  # hier pas: vraag_object kent dit scherm via werkwijze
        vraag = vraag_regels(v.tekst, links.w - 8)
        keuzes = obj.regels(None if bezig else goed)
        melding = self.taal(getattr(self, "kans_melding", "") or obj.melding)
        mel = melding_regels(melding, b.w, I.MELDING_ONDER_MAX) if bezig and melding else []
        hint = hint_regels(obj.hint, b.w)[:2] if bezig else []
        vraag_h = 2 + len(vraag) + (1 + len(keuzes) if keuzes else 0) + (1 + len(mel) + len(hint) if bezig else 0)
        tiptekst = self.taal(obj.tiptekst + (KORT_HULP if spiek and obj.tips_op else "")) if obj.tiptekst else ""
        if bezig:
            onder_h = 2 + min(3, len(regels(tiptekst, b.w))) if self.hulp.tips and tiptekst else 3
        else:
            onder = [(self.taal(kop), rol), ("", "")] + list(uitleg)
            onder_h = 2 + len(uitleg_regels(onder, b.w))
        tekst_h = links.h - vraag_h - onder_h
        while tekst_h < TEKST_MIN_H + 2 and hint:  # te weinig plaats: eerst de hint weg (de tip vroeg het kind zelf)
            hint.pop()
            vraag_h -= 1
            tekst_h += 1
        if tekst_h < TEKST_MIN_H + 2:  # dan de uitleg of de tip korter
            onder_h = max(3, onder_h - (TEKST_MIN_H + 2 - tekst_h))
            tekst_h = links.h - vraag_h - onder_h
        tekst_r = I.Rechthoek(links.y, links.x, max(3, tekst_h), links.w)
        vraag_r = I.Rechthoek(tekst_r.onder, links.x, vraag_h, links.w)
        onder_r = I.Rechthoek(vraag_r.onder, links.x, links.onder - vraag_r.onder, links.w)
        self.teken_tekstvak(obj, tekst_r, bezig, goed)
        # Vraag
        titel, niveau = self.vraag_titel(links, soort, nr, vrij, goed)
        vak.teken(s, vraag_r.y, vraag_r.x, vraag_r.h, vraag_r.w, titel, niveau)
        y = vraag_r.y + 1
        for regel in vraag:
            s.put(y, links.x + 2, " " * (links.w - 4), "band")
            s.put(y, links.x + 4, regel, "vraag")
            y += 1
        if keuzes:
            obj.teken(s, y + 1, None if bezig else goed)
            y += 1 + len(keuzes)
        if bezig:
            y += 1 if mel else 0  # een lege regel tussen de vraag (of de keuzes) en de melding, niet onderaan
            vak.melding_hint(s, y, b.x, mel, "fout" if getattr(self, "kans_melding", "") else obj.melding_rol, hint,
                             1 if not mel else None)
        # Tip of de uitleg
        if onder_r.h >= 3:
            if not bezig:
                self.teken_uitleg(onder_r, rol, onder)
            elif not self.hulp.tips:
                self.teken_tipvak(onder_r, "Tip", "", GEEN_TIPS, "dim")
            elif obj.tiptekst:
                self.teken_tipvak(onder_r, self.taal(f"Tip {obj.tip_nr} van {len(obj.tips)}"), "F1", tiptekst,
                                  "accent")
            else:
                self.teken_tipvak(onder_r, "Tip", "F1", f"F1 = tip 1 van {len(obj.tips)}" +
                                  (", daarna de leerstof." if spiek else "."), "dim")
        if ind.maatje:
            self.teken_maatje(ind.maatje, goed, tip, gezicht, ballon, spring)
        s.cursor(False)

    def teken_tekstvak(self, obj, r, bezig, goed):
        """De tekst in een vak met scrollen. Het scrollen gebruikt spiek_top en spiek_zicht van de Oefenaar: zo neemt
        de vraag-lus PgUp, PgDn en het wieltje over, ook na het nakijken."""
        s, b = self.s, r.binnen
        breed = min(TEKST_B, b.w)
        lijnen = regels_van(obj.m, breed)
        plaats = max(1, r.h - 2)
        eerste = {}  # zin -> de eerste regel waar ze staat
        for i, (stukken, _) in enumerate(lijnen):
            for _, n in stukken:
                eerste.setdefault(n, i)
        top = self.spiek_top or 0
        doel = None
        if not bezig and getattr(obj, "na_nakijken", True) and obj.m.bron and obj.toon_bron():
            doel, obj.na_nakijken = eerste.get(obj.m.bron[0]), False  # één keer: de zin met het antwoord in beeld
        elif obj.naar_alinea:
            doel = next((i for i, (_, a) in enumerate(lijnen) if a == obj.naar_alinea - 1), None)
            obj.naar_alinea = None
            if doel is not None:  # de alinea bovenaan, met haar tussentitel erboven (tip 2 noemt die titel)
                kop = doel > 0 and any(n in obj.m.koppen for _, n in lijnen[doel - 1][0])
                top = doel - 1 if kop else doel
                doel = None
        elif obj.naar is not None:
            doel = eerste.get(obj.naar)
            obj.naar = None
        if doel is not None and not top <= doel < top + plaats:  # in beeld, met een regel ervoor
            top = max(0, doel - 1)
        top = max(0, min(top, len(lijnen) - plaats))
        self.spiek_top = top
        self.spiek_zicht = (top, plaats) if len(lijnen) > plaats else None
        vak.teken(s, r.y, r.x, r.h, r.w, obj.m.titel)
        obj.zichtbaar = {n for n, i in eerste.items() if top <= i < top + plaats}  # de zinnen die in beeld beginnen
        for i, (stukken, _) in enumerate(lijnen[top:top + plaats]):
            y, x = r.y + 1 + i, b.x
            kant = None
            for j, (tekst, n) in enumerate(stukken):
                stijl = obj.zin_rol(n, bezig, goed)
                s.put(y, x, tekst, stijl[0] if stijl else ("bold" if n in obj.m.koppen else ""))  # een kop: vet, niet gekleurd
                if bezig and (zone := obj.zin_zone(n)):  # het laatste stuk van een regel: klikbaar tot aan de rand
                    s.zones.voeg(y, x, 1, b.x + b.w - x if j == len(stukken) - 1 else len(tekst), zone)
                if stijl and not kant:
                    kant = stijl
                x += len(tekst)
            if kant:
                s.put(y, b.x - 2, kant[1], kant[0] if kant[0] != "cursor" else "accent")
        if len(lijnen) > plaats:
            vak.scroll_rand(s, r.y, r.x, r.h, r.w, top > 0, top + plaats < len(lijnen))
