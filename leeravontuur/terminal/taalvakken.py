"""Schermen 1.0, fase 6: Taal in vakken. 6a = Zinsdelen (werk/afgewerkt/schermen.md, scherm 3), 6b = Werkwoordspelling
(werk/afgewerkt/werkwoord-scherm.md).

Dezelfde lus als de vraagstukken (VraagstukVakken._stel_vraagstuk: nakijken en bewaren zoals de gewone Oefenaar);
hier alleen het tekenen. Links: Vraag (de opdracht, het werk, de melding en de hint; in de rand Tab, klikbaar), Tip
en de leerstof. Rechts: het maatje en Stappen (✔ gevonden, ▸ nu, ✘ niet gevonden; niet bij één stap).
Na het nakijken: de juiste ontleding of vorm in Vraag, de uitleg eronder, dan de leerstof (waar er plaats is).
De toetsen, klikken en het nakijken blijven in terminal/zinsdelen.py en terminal/werkwoord.py; de logica in
kern/taal/.
"""

import re

from . import indeling as I
from . import vak
from .indeling import Rechthoek
from .oefenscherm import hint_regels, regels
from .scherm import TAB
from .werkwijze import KORT_HULP


class TaalVakken:
    """Voor de Oefenaar (mengklasse): teken_taal (de vakken van Zinsdelen en Werkwoordspelling)."""

    def taal_tip(self, obj, spiek):
        """Wat in het vak Tip komt: (titel, knop in de rand, tekst, rol)."""
        if not self.hulp.tips:
            return "Tip", "", "Geen tips in deze reeks.", "dim"
        if not obj.tiptekst:
            return "Tip", "F1", f"F1 = tip 1 van {obj.tip_aantal()}" + (", daarna de leerstof." if spiek else "."), \
                "dim"
        nummer = re.match(r"^Tip (\d+): ", obj.tiptekst)
        tekst = obj.tiptekst[nummer.end():] if nummer else obj.tiptekst  # het nummer staat in de rand
        if tekst.endswith(KORT_HULP):
            tekst = tekst[:-len(KORT_HULP)]
        if spiek and obj.tips_op:
            tekst += KORT_HULP
        titel = f"Tip {nummer.group(1)} van {obj.aantal_tips}" if nummer else "Tip"
        return titel, "F1 leerstof" if spiek and obj.tips_op else "F1 volgende", tekst, "accent"

    def teken_taal(self, o, v, obj, soort, ses, nr, resultaten, vrij, goed, tip, spiek, kop, rol, uitleg,
                   gezicht, ballon, spring):
        """Zinsdelen en Werkwoordspelling: het object geeft de stukken (opdracht_regels, vak_hoogte en teken_vak,
        na_regels, hint_tekst, tab_tekst, stappen_regels, toon_stappen, tip_aantal, spiek_kop)."""
        s = self.s
        ind, maatje_r, stappen_r = self.vraagstuk_indeling(klad=False, stappen=obj.toon_stappen)
        links, b = ind.links, ind.links.binnen
        bezig = goed is None
        examen = not self.hulp.uitleg_na
        obj.plaats(b.x, b.w)
        uitslag = None if bezig else goed
        werk_h = obj.vak_hoogte(b.w, uitslag, examen)
        if bezig:
            boven = obj.opdracht_regels(b.w)
            mel = regels(obj.melding, b.w)[:I.MELDING_KLEIN_MAX] if obj.melding else []
            hint = hint_regels(obj.hint_tekst(), b.w)[:I.HINT_KLEIN_MAX]
            grens = links.h - 3  # het vak Tip krijgt minstens 3 rijen

            def hoogte():
                return 1 + len(boven) + 1 + werk_h + max(1, len(mel)) + len(hint) + 1
            while hoogte() > grens and (hint or len(mel) > 1):  # te hoog: eerst de hint, dan een regel van de melding
                (hint or mel).pop()
        else:
            boven = [(r, rol) for r in regels(kop, b.w)] + obj.na_regels(examen)
            mel, hint = [], []

            def hoogte():
                return 1 + len(boven) + (1 + werk_h if werk_h else 0) + 1
        self.teken_reeks(ind, ses, nr, resultaten, vrij, goed)
        titel, niveau = self.vraag_titel(links, soort, nr, vrij, goed)
        vraag_r, tip_r, spiek_r = I.verdeel(links, min(hoogte(), links.h), bezig, spiek)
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
        for i, stuk in enumerate(mel):
            s.put(y + i, b.x, stuk, obj.melding_rol)
        for i, stuk in enumerate(hint):
            s.put(y + max(1, len(mel)) + i, b.x, stuk, "dim")
        self.spiek_zicht = None
        if bezig:
            v.data["spiek_kop"] = obj.spiek_kop()  # de leerstof staat open: ▸ bij de stap van nu
            inhoud = self.taal_tip(obj, spiek)
            tip_r, spiek_r = self.groei_tip(tip_r, spiek_r, inhoud[2])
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
        y, rest = vraag_r.onder, links.onder - vraag_r.onder
        nodig = sum(len(regels(t, links.binnen.w)) for t, _ in inhoud) + 2
        uh = min(nodig, rest) if inhoud else 0
        if uh >= 3:
            self.teken_uitleg(Rechthoek(y, links.x, uh, links.w), rol, inhoud)
        else:
            uh = 0
        over = rest - uh
        return Rechthoek(y + uh, links.x, over, links.w) if spiek and over >= I.SPIEK_MIN else None
