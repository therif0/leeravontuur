"""Bouwsteen TB5 (T8, 0.62): een leestekst met vragen (Taal › Begrijpend lezen;
werk/afgewerkt/taal/begrijpend-lezen.md).

Het scherm (OefenScherm via `teken_leestekst`, dezelfde lus en hetzelfde bewaren als elk invoer-object):
- bovenaan de reeks; dan het vak met de tekst (de titel in de rand) op pagina's van hoogstens PAGINA_H regels: bladeren
  met PgUp/PgDn, het wieltje of een klik op ◀ ▶ in de rand); de zin waarover de vraag gaat licht op (▸ in de kantlijn);
- daaronder het vak Vraag: de vraag op een band en de keuzes (a, b, c, d), of bij "Waar staat het?" alleen de vraag:
  dan kies je een zin in de tekst (↑↓, Enter, of een klik op de zin);
- onderaan het vak Tip (F1; de tweede tip slaat de pagina open waar het staat, met ▸ naast die alinea); na het nakijken de uitleg, en in de
  tekst licht de zin op waar het antwoord staat.
De pagina's zijn op elk scherm dezelfde ("het stond op pagina 3"): de tekst is altijd TEKST_B breed en een pagina past
altijd helemaal; is er weinig plaats, dan wijken eerst de hint en de lege rijen. Het maatje staat er alleen als er
plaats voor is naast een tekst van TEKST_B breed.
De logica (de teksten, nakijken, denkfouten, tips) staat in kern/taal/lezen.py; het model in kern/modellen.Leestekst.
"""

import curses

from . import indeling as I
from . import vak
from ..kern import bladeren as BL
from ..kern.werkwijze import GEEN_TIPS, HINTS, KORT_HULP
from .keuzes import MeerkeuzeInvoer
from .scherm import ENTER, ENTER_TOETS, ESC, HULP
from .tekst import hint_regels, leesbaar, melding_regels, regels, uitleg_regels

TEKST_B = 74      # zo breed is een regel van de tekst, op elk scherm (rustig lezen, en overal dezelfde pagina's)
PAGINA_H = 7      # zoveel regels heeft een pagina hoogstens; geen alinea is langer (test_bladeren)
KANT = "▸"        # in de kantlijn: deze zin licht op, of (na tip 2) hier staat het


def regels_van(model, breed, luchtig=False):
    """De tekst als regels om te tekenen: [(stukken, alinea)] met stukken = [(tekst, zin-nummer)]; tussen twee alinea's
    een lege regel (stukken = []). Een gewone alinea loopt door (afgebroken op breed), een lijst (tabel, opsomming)
    houdt een regel per zin (te lang: afgeknipt). luchtig = elke zin op een nieuwe regel, met een lege regel ertussen."""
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
            if luchtig and regel:
                uit += [(regel, a), ([], a)]
                regel, lang = [], 0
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


def paginas_van(model, luchtig=False):
    """(de regels van `regels_van`, de pagina's [(van, tot)]): alleen hele alinea's op een pagina."""
    lijnen = regels_van(model, TEKST_B, luchtig)
    return lijnen, BL.paginas([not stukken for stukken, _ in lijnen], PAGINA_H)


class LeestekstInvoer(MeerkeuzeInvoer):
    """Een meerkeuzevraag bij de tekst (zoals B1: de letter, ↑↓ en Enter, of een klik; geen tweede kans). Het object
    onthoudt ook wat de tekst doet: welke zin oplicht, welke pagina open moet, de tips."""
    leestekst = True
    geen_tweede_kans = True
    kies_zin = False

    def __init__(self, v, o):
        super().__init__(v, o)
        self.hint = HINTS["leestekst_zin" if self.kies_zin else "leestekst"]
        self.tips = list(o.tips(v))
        self.tip_nr, self.tiptekst = 0, ""
        self.naar = self.eerste_licht()  # de zin die in beeld moet (eerst de zin die oplicht), of None
        self.tip_alinea = None           # na de tweede tip: hier staat het (▸ in de kantlijn), geteld vanaf 0
        self.naar_alinea = False         # de pagina met die alinea moet nog open
        self.gekozen_zin = None

    @property
    def tips_op(self):
        return self.tip_nr >= len(self.tips)

    def eerste_licht(self):
        return self.m.licht[0] if self.m.licht else None

    def hulp(self, o):
        """F1: de volgende tip (de laatste blijft staan: nog eens F1 = de Leerstof). De tweede tip zegt in welke alinea
        het staat: die pagina gaat open, met ▸ naast de alinea."""
        if not self.tips:
            return o.tip(self.v)
        self.tip_nr = min(self.tip_nr + 1, len(self.tips))
        self.tiptekst = self.tips[self.tip_nr - 1]
        alinea = self.o.alinea(self.v) if self.tip_nr == 2 else None
        if alinea:
            self.tip_alinea, self.naar_alinea = alinea - 1, True
        return self.tiptekst

    def knoppen(self):
        return [("↑↓", "kiezen", None), ("Enter", "ok", ENTER_TOETS), ("PgDn", "bladeren", curses.KEY_NPAGE),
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
        return [("↑↓", "zin", None), ("Enter", "deze zin", ENTER_TOETS), ("PgDn", "bladeren", curses.KEY_NPAGE),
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
            if self.zichtbaar and self.zin not in self.zichtbaar:  # gebladerd: verder vanaf wat in beeld staat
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
    tekst_open = (None, 0)  # (de titel, de regel waar de pagina begint): de tekst die nog open ligt

    luchtig = False           # een lege regel tussen de zinnen (een toets met die aanpassing)

    def indeling_leestekst(self):
        s = self.s
        h, w = s.maat()
        klok = s.klokvenster is not None and s.klokvenster.toont()
        ind = I.oefenscherm(h, w, maatje=self.met_maatje, klokvenster=klok)
        if ind.maatje and ind.links.binnen.w < TEKST_B:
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
        melding_rol = "fout" if getattr(self, "kans_melding", "") else obj.melding_rol
        mel = melding_regels(melding, b.w, I.MELDING_ONDER_MAX, melding_rol) if bezig and melding else []
        hint = hint_regels(obj.hint, b.w)[:2] if bezig else []
        tiptekst = self.taal(obj.tiptekst + (KORT_HULP if spiek and obj.tips_op else "")) if obj.tiptekst else ""
        if bezig:
            onder_h = 0 if self.hulp.stil else 2 + max(1, len(regels(tiptekst, b.w)) if self.hulp.tips and tiptekst else 1)
        else:
            onder = [(self.taal(kop), rol), ("", "")] + list(uitleg)
            onder_h = 2 + len(uitleg_regels(onder, b.w))
        # een pagina past altijd helemaal. Te weinig plaats: eerst de hint weg (de tip vroeg het kind zelf), dan de lege
        # rijen; pas dan een kortere tip, of een uitleg op meer pagina's
        tussen, na = bool(keuzes), 1 if bezig else 0

        def rest():
            return links.h - onder_h - (2 + len(vraag) + tussen + len(keuzes) + na + len(mel) + len(hint))
        nodig = PAGINA_H + 2
        while rest() < nodig and hint:
            hint.pop()
        if rest() < nodig and not mel:
            na = 0
        if rest() < nodig:
            tussen = 0
        if rest() < nodig and not bezig:
            onder.pop(1)
            onder_h -= 1
        onder_h = onder_h and max(3, onder_h - max(0, nodig - rest()))
        tekst_h = min(rest(), nodig + 2)  # veel plaats: een lege rij boven en onder de tekst; de rest gaat naar onderen
        vraag_h = 2 + len(vraag) + tussen + len(keuzes) + na + len(mel) + len(hint)
        tekst_r = I.Rechthoek(links.y, links.x, tekst_h, links.w)
        vraag_r = I.Rechthoek(tekst_r.onder, links.x, vraag_h, links.w)
        onder_r = I.Rechthoek(vraag_r.onder, links.x, links.onder - vraag_r.onder, links.w)
        # Vraag
        titel, niveau = self.vraag_titel(links, soort, nr, vrij, goed)
        vak.teken(s, vraag_r.y, vraag_r.x, vraag_r.h, vraag_r.w, titel, niveau)
        y = vraag_r.y + 1
        for regel in vraag:
            s.put(y, links.x + 2, " " * (links.w - 4), "band")
            s.put(y, links.x + 4, regel, "vraag")
            y += 1
        if keuzes:
            y += tussen
            obj.teken(s, y, None if bezig else goed)
            y += len(keuzes)
        if bezig:
            y += na if mel else 0  # een lege regel tussen de vraag (of de keuzes) en de melding, niet onderaan
            vak.melding_hint(s, y, b.x, mel, melding_rol, hint,
                             na if not mel else None)
        # Tip of de uitleg
        if onder_r.h >= 3 and not self.hulp.stil:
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
        self.teken_tekstvak(obj, tekst_r, bezig, goed)  # na de uitleg: past die niet, dan bladeren PgUp en PgDn daar
        if ind.maatje:
            self.teken_maatje(ind.maatje, goed, tip, gezicht, ballon, spring)
        s.cursor(False)

    def teken_tekstvak(self, obj, r, bezig, goed):
        """Eén pagina van de tekst in haar vak. Bij een volgende vraag over dezelfde tekst ligt ze nog open op de
        pagina waar het kind was, tenzij de vraag, tip 2, de cursor of de uitslag een andere pagina nodig heeft."""
        s, b = self.s, r.binnen
        lijnen, bladen = paginas_van(obj.m, self.luchtig)
        eerste = {}  # zin -> de eerste regel waar ze staat
        for i, (stukken, _) in enumerate(lijnen):
            for _, n in stukken:
                eerste.setdefault(n, i)
        naar = None
        if not bezig and getattr(obj, "na_nakijken", True) and obj.m.bron and obj.toon_bron():
            naar, obj.na_nakijken = eerste.get(obj.m.bron[0]), False  # één keer: de zin met het antwoord in beeld
        elif obj.naar_alinea:
            naar = next((i for i, (stukken, a) in enumerate(lijnen) if stukken and a == obj.tip_alinea), None)
            obj.naar_alinea = False
        elif obj.naar is not None:
            naar, obj.naar = eerste.get(obj.naar), None
        if naar is not None:
            self.blad["tekst"] = naar
        elif "tekst" not in self.blad and self.tekst_open[0] == obj.m.titel:
            self.blad["tekst"] = self.tekst_open[1]
        van, tot, rand = self.pagina("tekst", bladen)
        self.tekst_open = (obj.m.titel, van)
        vak.teken(s, r.y, r.x, r.h, r.w, obj.m.titel)
        obj.zichtbaar = {n for n, i in eerste.items() if van <= i < tot}  # de zinnen op deze pagina
        y0 = r.y + 1 + (r.h - 2 > PAGINA_H)
        for i, (stukken, alinea) in enumerate(lijnen[van:tot]):
            y, x = y0 + i, b.x
            kant = ("accent", KANT) if bezig and stukken and alinea == obj.tip_alinea else None
            for j, (tekst, n) in enumerate(stukken):
                stijl = obj.zin_rol(n, bezig, goed)
                s.put(y, x, tekst, stijl[0] if stijl else ("bold" if n in obj.m.koppen else ""))  # een kop: vet, niet gekleurd
                if bezig and (zone := obj.zin_zone(n)):  # het laatste stuk van een regel: klikbaar tot aan de rand
                    s.zones.voeg(y, x, 1, b.x + b.w - x if j == len(stukken) - 1 else len(tekst), zone)
                if stijl and not kant and obj.tip_alinea is None:
                    kant = stijl
                elif stijl and (obj.kies_zin or not bezig):
                    kant = stijl
                x += len(tekst)
            if kant:
                s.put(y, b.x - 2, kant[1], kant[0] if kant[0] != "cursor" else "accent")
        rand(r)
