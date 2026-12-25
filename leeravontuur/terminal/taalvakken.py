"""Schermen 1.0, fase 6: Taal in vakken. 6a = Zinsdelen (werk/afgewerkt/schermen.md, scherm 3), 6b = Werkwoordspelling
(werk/afgewerkt/werkwoord-scherm.md).

Dezelfde lus als de vraagstukken (VraagstukVakken._stel_vraagstuk: nakijken en bewaren zoals de gewone Oefenaar);
hier alleen het tekenen. Links: Vraag (de opdracht, het werk, de melding en de hint; in de rand Tab, klikbaar), Tip
en de leerstof. Rechts: het maatje en Stappen (✔ gevonden, ▸ nu, ✘ niet gevonden; niet bij één stap).
Na het nakijken: de juiste ontleding of vorm in Vraag, de uitleg eronder, dan de leerstof (waar er plaats is).
De toetsen, klikken en het nakijken blijven in terminal/zinsdelen.py en terminal/werkwoord.py; de logica in
kern/taal/.
"""


from . import indeling as I
from . import vak
from ..kern.werkwijze import GEEN_TIPS, KORT_HULP, met_symbool, tip_titel, tip_zonder_nummer
from .indeling import Rechthoek
from .scherm import TAB
from .tekst import hint_regels, regels


TAAL_B = 84  # een toets: zo breed staat een zin in het midden


class TaalVakken:
    """Voor de Oefenaar (mengklasse): teken_taal (de vakken van Zinsdelen en Werkwoordspelling)."""

    def taal_tip(self, obj, spiek):
        """Wat in het vak Tip komt: (titel, knop in de rand, tekst, rol)."""
        if not self.hulp.tips:
            return "Tip", "", GEEN_TIPS, "dim"
        if not obj.tiptekst:
            return "Tip", "F1", f"F1 = tip 1 van {obj.tip_aantal()}" + (", daarna de leerstof." if spiek else "."), \
                "dim"
        tekst = tip_zonder_nummer(obj.tiptekst)  # het nummer staat in de rand
        if tekst.endswith(KORT_HULP):
            tekst = tekst[:-len(KORT_HULP)]
        if spiek and obj.tips_op:
            tekst += KORT_HULP
        titel = tip_titel(obj.tip_getoond, obj.aantal_tips)
        return (self.taal(titel), "F1 leerstof" if spiek and obj.tips_op else "F1 volgende", self.taal(tekst),
                "accent")   # Frans op Moeilijk: de tip in het Frans (#180)

    def teken_taal(self, o, v, obj, soort, ses, nr, resultaten, vrij, goed, tip, spiek, kop, rol, uitleg,
                   gezicht, ballon, spring):
        """Zinsdelen en Werkwoordspelling: het object geeft de stukken (opdracht_regels, vak_hoogte en teken_vak,
        na_regels, hint_tekst, tab_tekst, stappen_regels, toon_stappen, tip_aantal, spiek_kop)."""
        s = self.s
        uitleg = self.taal(list(uitleg))   # Frans op Moeilijk: de uitleg in het Frans (#180)
        ind, maatje_r, stappen_r = self.vraagstuk_indeling(klad=False, stappen=obj.toon_stappen)
        kader = ind.links
        links = self.midden(kader, TAAL_B)
        b = links.binnen
        bezig = goed is None
        examen = not self.hulp.uitleg_na
        obj.plaats(b.x, b.w)
        uitslag = None if bezig else goed
        werk_h = obj.vak_hoogte(b.w, uitslag, examen)
        if bezig:
            boven = obj.opdracht_regels(b.w)
            mel = regels(met_symbool(self.taal(obj.melding), obj.melding_rol), b.w)[:I.MELDING_TAAL_MAX] if obj.melding else []
            hint = hint_regels(obj.hint_tekst(), b.w)[:I.HINT_KLEIN_MAX]
            grens = links.h - 3  # het vak Tip krijgt minstens 3 rijen

            def hoogte():
                return 1 + len(boven) + 1 + werk_h + max(1, len(mel)) + len(hint) + 1
            while hoogte() > grens and (hint or len(mel) > 1):  # te hoog: eerst de hint, dan een regel van de melding
                (hint or mel).pop()
        else:
            boven = [(r, rol) for r in regels(self.taal(kop), b.w)] + obj.na_regels(examen)
            mel, hint = [], []

            def hoogte():
                return 1 + len(boven) + (1 + werk_h if werk_h else 0) + 1
        self.teken_reeks(ind, ses, nr, resultaten, vrij, goed)
        titel, niveau = self.vraag_titel(links, soort, nr, vrij, goed)
        open_ = spiek and (not bezig or getattr(o, "leerstof_tijdens_vraag", True))  # Frans: het rijtje verklapt het
        inhoud = self.taal_tip(obj, spiek) if bezig else ("", "", "", "")
        vraag_r, tip_r, spiek_r = self.verdeel_tip(links, min(hoogte(), links.h), open_, inhoud[2])
        if self.hulp.stil:
            vraag_r, tip_r = kader, None
        rand = obj.tab_tekst() if bezig else ""
        vak.teken(s, vraag_r.y, vraag_r.x, vraag_r.h, vraag_r.w, titel, niveau, rand, TAB if rand else None)
        y = vraag_r.y + 1
        for tekst, ro in boven:
            s.put(y, b.x, tekst, ro)
            y += 1
        obj.cursor_pos = None
        if werk_h:
            obj.teken_vak(s, y + 1, b.x, b.w, uitslag, examen)
            y += 1 + werk_h
        vak.melding_hint(s, y, b.x, mel, obj.melding_rol, hint)
        if bezig:
            v.data["spiek_kop"] = obj.spiek_kop()  # de leerstof staat open: ▸ bij de stap van nu
            if tip_r and tip_r.h >= 3:
                self.teken_tipvak(tip_r, *inhoud)
        else:
            spiek_r = self.taal_uitleg(links, vraag_r, rol, uitleg, spiek)
        if spiek_r:
            self.teken_spiek(o, v, spiek_r)
        if stappen_r and stappen_r.h >= 4:
            obj.stappen_breed, obj.stappen_hoog = stappen_r.w - 4, stappen_r.h - 2
            self.teken_stappenvak(obj, stappen_r, goed)
        if maatje_r:
            self.teken_maatje(maatje_r, goed, tip, gezicht, ballon, spring)
        if bezig and obj.cursor_pos:
            s.cursor(True, *obj.cursor_pos)
        else:
            s.cursor(False)

    def taal_uitleg(self, links, vraag_r, rol, uitleg, spiek):
        """Na het nakijken: de uitleg onder Vraag, zo hoog als nodig (dat is het leerstuk); de spiekbrief krijgt wat
        overblijft (minstens SPIEK_MIN rijen). Geeft de rechthoek van de spiekbrief (of None)."""
        inhoud = []
        for regel in dict.fromkeys(uitleg):  # ✔ en ✘ in hun kleur, de rest als uitleg
            tekst = regel[0] if isinstance(regel, tuple) else regel
            inhoud.append(regel if isinstance(regel, tuple) else
                          (tekst, "goed" if tekst.startswith("✔") else "fout" if tekst.startswith("✘") else "accent"))
        return self.uitleg_en_spiek(Rechthoek(vraag_r.onder, links.x, links.onder - vraag_r.onder, links.w), rol, inhoud, spiek)

    def uitleg_en_spiek(self, plek, rol, inhoud, spiek):
        """De uitleg in plek (onder Vraag), zo hoog als nodig; geeft de rechthoek van de spiekbrief eronder (of None)."""
        if not inhoud or plek.h < 3:
            return plek if spiek and plek.h >= I.SPIEK_MIN else None
        _, uitleg_r, spiek_r = self.verdeel_uitleg(plek, 0, spiek, inhoud)
        self.teken_uitleg(uitleg_r, rol, inhoud)
        return spiek_r
