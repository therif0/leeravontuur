"""Wat een invoer-object met eigen stappen deelt (Zinsdelen, Werkwoordspelling): de tips per stap, de spiekbrief na
de laatste tip en de schakelaars die de Oefenaar volgens de `Hulp` zet. Zo maakt een nieuw object (Woordsoorten …)
geen derde kopie. StapVoorStap is er voor een denkschema uit de kern (Werkwoordspelling, Frans, Spelling)."""

from .invoer import Plaats
from .scherm import ENTER_TOETS, ESC, HULP, TAB

SPATIE = ord(" ")


class StappenHulp(Plaats):
    x0 = 4                    # de linkerkant: de opdracht; de zin staat 3 verder
    geen_tweede_kans = True   # het object kijkt zelf stap voor stap na (met een eigen tweede kans)
    vraag_is_zin = True       # in het rapport is de vraag de zin zelf (geen " ?" erachter)

    def begin_hulp(self):
        self.tips, self.tip_nr, self.tiptekst = 0, 0, ""
        self.tip_getoond = 0  # het nummer van de tip die er nu staat (0 = geen nummer): "Tip 2 van 3" in de rand
        self.tweede_kans = True     # de Oefenaar zet het volgens de Hulp (een examen later: uit)
        self.spiekbrief_aan = True  # idem: na de laatste tip opent F1 de spiekbrief (bij het kopje van de stap)
        self.aantal_tips = 2

    def kies_iets(self, tekst):
        """Een toets: Enter zonder dat er iets staat."""
        self.melding, self.melding_rol = tekst, "accent"

    def geef_tip(self, tips, kop):
        """De volgende tip van deze stap; `kop` = waar de spiekbrief daarna opent."""
        self.aantal_tips = len(tips)
        self.v.data["spiek_kop"] = kop
        if self.tip_nr >= len(tips):
            self.tiptekst, self.tip_getoond = "Meer tips zijn er niet. Probeer het, en lees daarna de uitleg.", 0
            return
        self.tips += 1
        self.tiptekst = f"Tip {self.tip_nr + 1}: {tips[self.tip_nr]}"
        self.tip_nr += 1
        self.tip_getoond = self.tip_nr
        if self.tip_nr >= len(tips) and self.spiekbrief_aan:
            self.tiptekst += " Nog eens F1: de leerstof."

    @property
    def tips_op(self):
        """Alle tips van deze stap gegeven: de Oefenaar opent dan bij F1 de spiekbrief (de vaste werkwijze, #20)."""
        return self.tip_nr >= self.aantal_tips

    def spiekbrief_bekeken(self):
        """Na de spiekbrief begint het weer bij tip 1 (de vaste werkwijze)."""
        self.tips += 1
        self.tip_nr, self.tiptekst, self.tip_getoond = 0, "", 0

    def hulp(self, o):
        return self.tiptekst

    def rijen(self):
        return []


class StapVoorStap(StappenHulp):
    """Een vraag in stappen (`stappen`, een lijst uit de kern; `stap` = de hoeveelste): een keuze, een woord aanduiden of
    typen, met Tab = meteen typen (`kan_wisselen`, `direct`)."""
    def zet_stil(self):
        """Een toets: meteen typen; stap voor stap zegt het object bij elke stap of ze juist is."""
        super().zet_stil()
        if self.kan_wisselen:
            self.wissel()
            self.kan_wisselen = False

    @property
    def cursor_is_keuze(self):
        return self.nu.soort in ("keuze", "woord")

    stappen_breed = None  # de maat van het vak Stappen (gezet door het scherm): de tekst van een stap breekt af,
    stappen_hoog = None   # tenzij het dan niet meer past (dan één regel, met … op het einde)

    @property
    def nu(self):
        return self.stappen[min(self.stap, len(self.stappen) - 1)]

    def knoppen(self):
        k = {"keuze": [("↑↓", "kies", None), ("Enter", "ok", ENTER_TOETS)],
             "woord": [("←→", "woord", None), ("Enter", "kies", ENTER_TOETS)],
             "woorden": [("←→", "woord", None), ("Spatie", "aan/uit", SPATIE), ("Enter", "klaar", ENTER_TOETS)],
             }.get(self.nu.soort, [("Enter", "controleren", ENTER_TOETS)])
        k.append(("F1", "tip", HULP))
        if self.kan_wisselen:
            k.append(("Tab", "stappen" if self.direct else "meteen typen", TAB))
        return k + [("Esc", "stoppen", ESC)]

    @property
    def toon_stappen(self):
        """Meteen typen (Tab, of Moeilijk) is één stap: dan geen vak Stappen (het maatje krijgt de kolom)."""
        return len(self.stappen) > 1

    def tab_tekst(self):
        return ("Tab stappen" if self.direct else "Tab meteen typen") if self.kan_wisselen else ""

    def tip_aantal(self):
        return len(self.nu.tips) or 1

    def spiek_kop(self):
        return self.nu.kop

    def vak_hoogte(self, breed, uitslag=None, examen=False):
        return self.teken_vak(None, 0, 0, breed, uitslag, examen)
