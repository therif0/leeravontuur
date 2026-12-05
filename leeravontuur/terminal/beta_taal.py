"""Schermen 1.0, fase 6 (beta): Taal in vakken. 6a = Zinsdelen (werk/schermen.md, scherm 3).

Dezelfde lus als de vraagstukken (VraagstukVakken._stel_vraagstuk: nakijken en bewaren zoals de gewone Oefenaar);
hier alleen het tekenen. Links: Vraag (de opdracht, de zin, de melding en de hint; in de rand "Tab vrij" of
"Tab stappen", klikbaar), Tip en de spiekbrief. Rechts: het maatje en Stappen (✔ gevonden, ▸ nu, ✘ niet gevonden).
Na het nakijken: de juiste ontleding in Vraag, de uitleg eronder, dan de spiekbrief (waar er plaats is).
Het ontleden zelf (toetsen, klikken, nakijken) blijft in terminal/zinsdelen.py; de logica in kern/taal/.
"""

import re

from . import indeling as I
from . import vak
from .indeling import Rechthoek
from .oefenaar import KORT_HULP, TAB
from .zinsdelen import VERDELEN


class TaalVakken:
    """Voor BetaOefenaar: teken_zinsdelen (de vakken van Zinsdelen)."""

    def zinsdelen_tip(self, obj, spiek):
        """Wat in het vak Tip komt: (titel, knop in de rand, tekst, rol)."""
        if not self.hulp.tips:
            return "Tip", "", "Geen tips in deze reeks.", "dim"
        if not obj.tiptekst:
            return "Tip", "F1", f"F1 = tip 1 van {obj.tip_aantal()}" + (", daarna de spiekbrief." if spiek else "."), \
                "dim"
        nummer = re.match(r"^Tip (\d+): ", obj.tiptekst)
        tekst = obj.tiptekst[nummer.end():] if nummer else obj.tiptekst  # het nummer staat in de rand
        if tekst.endswith(KORT_HULP):
            tekst = tekst[:-len(KORT_HULP)]
        if spiek and obj.tips_op:
            tekst += KORT_HULP
        titel = f"Tip {nummer.group(1)} van {obj.aantal_tips}" if nummer else "Tip"
        return titel, "F1 spiekbrief" if spiek and obj.tips_op else "F1 volgende", tekst, "accent"

    def teken_zinsdelen(self, o, v, obj, soort, ses, nr, resultaten, vrij, goed, tip, spiek, kop, rol, uitleg,
                        gezicht, ballon, spring):
        from .beta import hint_regels, regels
        s = self.s
        ind, maatje_r, stappen_r = self.vraagstuk_indeling(klad=False)
        links, b = ind.links, ind.links.binnen
        bezig = goed is None
        obj.plaats(b.x, b.w)
        zin_h = obj.zin_hoogte(b.w)
        if bezig:
            boven = obj.opdracht_regels(b.w)
            mel = regels(obj.melding, b.w)[:2] if obj.melding else []
            hint = hint_regels(obj.hint_tekst(), b.w)[:2]
            grens = links.h - 3  # het vak Tip krijgt minstens 3 rijen

            def hoogte():
                return 1 + len(boven) + 1 + zin_h + max(1, len(mel)) + len(hint) + 1
            while hoogte() > grens and (hint or len(mel) > 1):  # te hoog: eerst de hint, dan een regel van de melding
                (hint or mel).pop()
        else:
            boven = [(r, rol) for r in regels(kop, b.w)]
            if self.hulp.uitleg_na:
                boven += [("", ""), ("Zo ontleed je deze zin:", "bold")]
            mel, hint = [], []

            def hoogte():
                return 1 + len(boven) + 1 + zin_h + 1
        self.teken_reeks(ind, ses, nr, resultaten, vrij, goed)
        titel, niveau = self.vraag_titel(links, soort, nr, vrij, goed)
        vraag_r, tip_r, spiek_r = I.verdeel(links, min(hoogte(), links.h), bezig, spiek)
        wissel = bezig and obj.stap_voor_stap and obj.label != VERDELEN
        vak.teken(s, vraag_r.y, vraag_r.x, vraag_r.h, vraag_r.w, titel, niveau,
                  ("Tab stappen" if obj.vrij else "Tab vrij") if wissel else "", TAB if wissel else None)
        y = vraag_r.y + 1
        for tekst, ro in boven:
            s.put(y, b.x, tekst, ro)
            y += 1
        y += 1
        if bezig:
            obj.teken_zin(s, y, obj.kleuren_nu(), bezig=True, x0=b.x, breed=b.w)
        else:  # de juiste ontleding in kleur; in een examen de zin zonder kleuren
            obj.teken_zin(s, y, obj.juiste_kleuren() if self.hulp.uitleg_na else {}, bezig=False, x0=b.x, breed=b.w)
        y += zin_h
        for i, stuk in enumerate(mel):
            s.put(y + i, b.x, stuk, obj.melding_rol)
        for i, stuk in enumerate(hint):
            s.put(y + max(1, len(mel)) + i, b.x, stuk, "dim")
        self.spiek_zicht = None
        if bezig:
            v.data["spiek_kop"] = obj.spiek_kop()  # de spiekbrief staat open: ▸ bij de stap van nu
            inhoud = self.zinsdelen_tip(obj, spiek)
            tip_r, spiek_r = self.groei_tip(tip_r, spiek_r, inhoud[2])
            if tip_r and tip_r.h >= 3:
                self.teken_tipvak(tip_r, *inhoud)
        else:
            spiek_r = self.zinsdelen_uitleg(links, vraag_r, rol, uitleg, spiek)
        if spiek_r:
            self.teken_spiek(o, v, spiek_r)
        if stappen_r and stappen_r.h >= 4:
            obj.stappen_breed, obj.stappen_hoog = stappen_r.w - 4, stappen_r.h - 2
            self.teken_stappenvak(obj, stappen_r, goed)
        if maatje_r:
            self.teken_maatje(maatje_r, goed, tip, gezicht, ballon, spring)
        s.cursor(False)

    def zinsdelen_uitleg(self, links, vraag_r, rol, uitleg, spiek):
        """Na het nakijken: de uitleg onder Vraag, zo hoog als nodig (dat is het leerstuk); de spiekbrief krijgt wat
        overblijft (minstens SPIEK_MIN rijen). Geeft de rechthoek van de spiekbrief (of None)."""
        from .beta import regels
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
