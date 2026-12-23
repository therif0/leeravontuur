"""Invullen in een rooster (cijferen onder elkaar) en de staartdeling stap voor stap.

Beide zijn 'invoer-objecten' voor terminal/oefenaar.py (met de rechthoek van terminal/invoer.Plaats):
  teken(s, y, uitslag, hulp)  tekent (uitslag = None tijdens het invullen, anders True/False)
  toets(k)                    verwerkt een toets of klik; geeft None of (getypt antwoord, getal) als het kind klaar is
  hoogte(nagekeken), knoppen(), hint, melding, fouten, diagnose, cursor_pos, hulp(o), rijen()
"""

import curses

from ..kern.getal import lees_getal
from ..kern.werkwijze import LEEG
from .invoer import Plaats
from .scherm import BACKSPACE, ENTER, ENTER_TOETS, ESC, HULP, TAB

MAATJE_X, MAATJE_ONDER = 60, 9  # tot rij 9 staat rechts het maatje (vanaf kolom 60)


class RoosterInvoer(Plaats):
    geen_tweede_kans = True  # het object kijkt zelf stap voor stap na
    x0 = 9  # de linkerkant: het teken (+ − ×); de eerste kolom staat 3 verder

    def __init__(self, v, o):
        self.v, self.o, self.r = v, o, v.model
        self.cellen = [{} for _ in self.r.invul]
        self.onth = {}
        self.komma = None
        self.rij = 0
        self.typ_rij = None  # de laatste rij waarin het kind typte: ↓ uit de onthouden-rij gaat daarheen (#16)
        self.kol = self.r.breedte - 1
        self.links = True  # typrichting: van rechts naar links
        self.plaatswaarden = False  # E T H … boven de kolommen (#18; de Oefenaar zet de keuze van het kind)
        self.melding, self.melding_rol = "", "fout"
        self.fouten, self.diagnose, self.cursor_pos = 0, None, None
        self.hint = "Typ van rechts naar links · ↑ = onthouden-rij · Tab = volgende rij"
        self.niveau = 1  # Normaal; de Oefenaar zet het gekozen niveau (zet_niveau)
        self.verlaten = set()  # de maalrijen die het kind al afwerkte (en verliet): F1 kijkt ze na (#19)
        self.onth_fout = set()  # Makkelijk: de kolommen van de onthouden-rij die niet kloppen (in het rood, #19)

    def zet_niveau(self, niveau):
        """0 = Makkelijk, 1 = Normaal … (leerjaren.NIVEAUS). Makkelijk: de aanpak bij × in de hint (#19)."""
        self.niveau = niveau
        if self.maal() and niveau == 0 and self.o.aanpak(self.v):
            self.hint = self.o.aanpak(self.v) + " · " + self.hint

    def zet_stil(self):
        super().zet_stil()
        self.niveau = 1   # niets nakijken onderweg (Makkelijk kijkt de onthouden-rij na, #19)

    def maal(self):
        """× met meer rijen of niet: alleen daar is de hulp van #19."""
        return self.r.teken == "×" and hasattr(self.o, "rij_klopt")

    # ---- vorm --------------------------------------------------------------------------
    def hoogte(self, nagekeken=False):
        n = len(self.r.invul)
        return self.boven() + 1 + len(self.r.gegeven) + 1 + n + (1 if n > 1 else 0)

    def boven(self):
        """In een vak staat de rij E T H … binnen de hoogte van het object (op de gewone schermen erboven)."""
        return 1 if self.in_vak and self.toont_plaatswaarden() else 0

    def randtekst(self):
        return "typrichting ←" if self.links else "typrichting →"

    def rij_y(self, y):
        n = len(self.r.invul)
        eerste = y + 1 + len(self.r.gegeven) + 1
        uit = {-1: y}
        for i in range(n):
            uit[i] = eerste + i + (1 if n > 1 and i == n - 1 else 0)
        return uit

    def toont_plaatswaarden(self):
        return self.plaatswaarden and self.r.plaatswaarden_kloppen()

    def x(self, kol):
        return self.x0 + 3 + (3 if self.toont_plaatswaarden() else 2) * kol  # met plaatswaarden iets breder (TD, HD)

    def knoppen(self):
        k = [("Enter", "klaar", ENTER_TOETS), ("F1", "hulp", HULP), ("r", "richting", ord("r"))]
        if self.r.komma_zelf:
            k.append((",", "komma", ord(",")))
        if self.r.plaatswaarden_kloppen():  # naast [,] komma past "plaatswaarden" niet in 80 tekens
            k.append(("p", "E T H" if self.r.komma_zelf else "plaatswaarden", ord("p")))
        return k + [("Esc", "stoppen", ESC)]

    # ---- tekenen ------------------------------------------------------------------------
    def teken(self, s, y, uitslag=None, hulp=False):
        r = self.r
        y += self.boven()
        ys = self.rij_y(y)
        bezig = uitslag is None
        links, rechts = self.x0, self.x(r.breedte - 1)
        cursor, cijfer = ("invulcursor", "") if self.in_vak else ("cursor", "bold")  # in een vak: rustiger
        if self.toont_plaatswaarden():
            self.teken_plaatswaarden(s, y - 1, rechts, bezig)
        # welke vakjes van de gegeven getallen oplichten bij hulp: {(rij, kolom)}
        licht = set()
        if hulp and bezig:
            n = len(r.invul)
            if r.teken != "×":
                licht = {(i, self.kol) for i in range(len(r.gegeven))}
            elif n == 1 or self.rij < n - 1:  # een maalrij: cijfer van boven × één cijfer van onder
                rij = max(self.rij, 0) if n > 1 else 0
                licht = {(0, self.kol + rij), (1, r.breedte - 1 - rij)}
        # onthouden-rij
        for c in range(r.breedte):
            tekst = self.onth.get(c, "·")
            rol = cursor if bezig and self.rij == -1 and c == self.kol else \
                ("fout" if bezig and c in self.onth_fout else ("accent2" if c in self.onth else "dim"))
            s.put(y, self.x(c), tekst, rol)
            if bezig:
                s.zones.voeg(y, self.x(c), 1, 1, ("cel", -1, c))
        if bezig and self.rij == -1:
            s.put(y, rechts + 3, "← onthouden", "dim")
        # de gegeven getallen
        for i, tekst in enumerate(r.gegeven):
            yy = y + 1 + i
            cellen, komma = r.plaats(tekst)
            for c, cijfer_tekst in cellen.items():
                s.put(yy, self.x(c), cijfer_tekst, "accent" if (i, c) in licht else cijfer)
            if komma is not None:
                s.put(yy, self.x(komma) + 1, ",", "bold")
            if i == len(r.gegeven) - 1:
                s.put(yy, links, r.teken, "bold")
        s.put(y + 1 + len(r.gegeven), links, "─" * (rechts - links + 1), "dim")
        # de rijen om in te vullen
        n = len(r.invul)
        if n > 1:
            s.put(ys[n - 1] - 1, links, "+", "bold")
            s.put(ys[n - 1] - 1, links + 2, "─" * (rechts - links - 1), "dim")
        for i in range(n):
            yy = ys[i]
            laatste = i == n - 1
            for c in range(r.breedte):
                if bezig and self.rij == i and c == self.kol:
                    rol = cursor
                elif not bezig and laatste:
                    rol = "goedvak" if uitslag else "foutvak"
                else:
                    rol = "veld"
                s.put(yy, self.x(c), self.cellen[i].get(c, " "), rol)
                if bezig:
                    s.zones.voeg(yy, self.x(c), 1, 1, ("cel", i, c))
                    if laatste and r.komma_zelf and c < r.breedte - 1:
                        s.zones.voeg(yy, self.x(c) + 1, 1, 1, ("komma", c))
            komma = self.komma if r.komma_zelf else r.vaste_komma()
            if laatste and komma is not None:
                s.put(yy, self.x(komma) + 1, ",", "bold")
            if n > 1 and not laatste:
                s.put(yy, rechts + 3, r.invul[i], "dim")
        if bezig:  # in een vak staat de typrichting in de rand (randtekst)
            pijl = "←" if self.links else "→"
            s.put(ys[n - 1], rechts + 3, "uitkomst" if self.in_vak else f"uitkomst  (typrichting {pijl})", "dim")

    def teken_plaatswaarden(self, s, y, rechts, bezig):
        """De rij E T H … boven de kolommen (#18); de letter van je kolom licht op, erachter wat ze betekent."""
        for c in range(self.r.breedte):
            naam = self.r.plaats_naam(c)
            if naam:
                s.put(y, self.x(c) + 1 - len(naam[0]), naam[0],
                      ("invulcursor" if self.in_vak else "cursor") if bezig and c == self.kol else "dim")
        naam = self.r.plaats_naam(self.kol)
        zin = f"◂ je staat bij de {naam[0]} ({naam[1]})" if naam else ""
        grens = self.x0 + self.breed if self.in_vak else (MAATJE_X if y <= MAATJE_ONDER else 79)
        if bezig and zin and rechts + 3 + len(zin) <= grens:
            s.put(y, rechts + 3, zin, "dim")

    # ---- invoer -------------------------------------------------------------------------
    def rijen_lijst(self):
        return [-1] + list(range(len(self.r.invul)))

    def stap(self, richting):
        """Een vakje verder in de typrichting (richting = +1) of terug (−1)."""
        d = (-1 if self.links else 1) * richting
        self.kol = min(self.r.breedte - 1, max(0, self.kol + d))

    def toets(self, k):
        van = self.rij
        uit = self._toets(k)
        if self.rij != van:
            self.nieuwe_rij(van, isinstance(k, tuple))
        return uit

    def nieuwe_rij(self, van, klik):
        """Na een rijwissel bij × (#19): de verlaten maalrij onthouden (F1 kijkt ze na); op Makkelijk schuift een lege
        rij 2 vanzelf op, en wie naar de uitkomst gaat, krijgt de onthouden-rij nagekeken."""
        if not self.maal():
            return
        n = len(self.r.invul)
        if 0 <= van < n - 1 and self.cellen[van]:
            self.verlaten.add(van)
        if self.niveau != 0:
            return
        nullen = {self.r.breedte - 1 - j: "0" for j in range(max(self.rij, 0))}
        if 1 <= self.rij < n - 1 and self.cellen[self.rij] in ({}, nullen):  # nog leeg (of alleen de 0 van ons)
            self.cellen[self.rij].update(nullen)
            self.typ_rij = self.rij  # ↓ uit de onthouden-rij komt hier terug (#16)
            if not klik:
                self.kol = self.r.breedte - 1 - self.rij
            self.melding, self.melding_rol = self.o.opschuiven(self.rij), "info"
        elif self.rij == n - 1 and n > 1:
            self.kijk_onthouden()

    def kijk_onthouden(self):
        """Makkelijk (#19): de onthouden-rij nakijken; wat niet klopt, staat in het rood. True = er is een fout."""
        self.onth_fout = self.o.onthouden_fout(self.v, self.onth)
        if self.onth_fout:
            self.melding = "! Redeneringsfout in de onthouden-rij (in het rood). Kijk het nog eens na."
            self.melding_rol = "fout"
        return bool(self.onth_fout)

    def _toets(self, k):
        r = self.r
        rij_cellen = self.onth if self.rij == -1 else self.cellen[self.rij]
        if isinstance(k, tuple):
            if k[0] == "cel":
                self.rij, self.kol = k[1], k[2]
            elif k[0] == "komma":
                self.zet_komma(k[1])
            return None
        if k in ENTER:
            tekst, melding = r.lees(self.cellen[-1], self.komma)
            if tekst is None:
                self.melding, self.melding_rol = melding, "fout"
                return None
            if self.maal() and self.niveau == 0:  # Makkelijk: eerst de onthouden-rij; nog eens Enter = toch (#19)
                getoond = self.onth_fout
                if self.kijk_onthouden() and self.onth_fout != getoond:
                    self.melding += " Enter = toch nakijken."
                    return None
            return tekst, lees_getal(tekst)
        if k == curses.KEY_LEFT:
            self.kol = max(0, self.kol - 1)
        elif k == curses.KEY_RIGHT:
            self.kol = min(r.breedte - 1, self.kol + 1)
        elif k == curses.KEY_DOWN and self.rij == -1 and self.typ_rij is not None:
            self.rij = self.typ_rij
        elif k in (curses.KEY_UP, curses.KEY_DOWN):
            lijst = self.rijen_lijst()
            i = lijst.index(self.rij) + (-1 if k == curses.KEY_UP else 1)
            self.rij = lijst[max(0, min(len(lijst) - 1, i))]
        elif k == TAB:
            lijst = self.rijen_lijst()[1:]
            self.rij = lijst[(lijst.index(self.rij) + 1) % len(lijst)] if self.rij in lijst else lijst[0]
            self.kol = r.breedte - 1
        elif k in BACKSPACE:
            if self.kol not in rij_cellen:
                self.stap(-1)
            rij_cellen.pop(self.kol, None)
            if self.rij == -1:
                self.onth_fout.discard(self.kol)
        elif k in (ord(" "), curses.KEY_DC):
            rij_cellen.pop(self.kol, None)
            self.stap(1)
        elif k in (ord("r"), ord("R")):
            self.links = not self.links
            self.melding, self.melding_rol = f"Typrichting: {'← van rechts naar links' if self.links else '→ van links naar rechts'}", "info"
            return None
        elif k in (ord("p"), ord("P")):
            if not r.plaatswaarden_kloppen():
                self.melding = "Bij × met een komma reken je eerst zonder komma: geen plaatswaarden."
            else:
                self.plaatswaarden = not self.plaatswaarden
                self.melding = f"Plaatswaarden {'aan' if self.plaatswaarden else 'uit'} (p)"
            self.melding_rol = "info"
            return None
        elif k == ord(","):
            if r.komma_zelf and self.rij == len(r.invul) - 1:
                self.zet_komma(self.kol)
            elif r.komma_zelf:
                self.melding, self.melding_rol = "De komma zet je in de uitkomst (de onderste rij).", "info"
                return None
            else:
                self.melding, self.melding_rol = "Bij + en − staat de komma al onder de komma.", "info"
                return None
        elif isinstance(k, int) and 48 <= k <= 57:
            rij_cellen[self.kol] = chr(k)
            if self.rij == -1:  # onthouden: blijf in deze kolom, ↓ = het cijfer eronder (#16)
                self.onth_fout.discard(self.kol)  # verbeterd: niet meer in het rood
                self.melding = ""
                return None
            self.typ_rij = self.rij
            self.stap(1)
        else:
            return None
        self.melding = ""
        return None

    def zet_komma(self, kol):
        self.komma = None if self.komma == kol or kol >= self.r.breedte - 1 else kol
        self.rij = len(self.r.invul) - 1

    def hulp(self, o):
        if self.maal() and self.niveau <= 1:  # Makkelijk en Normaal: eerst een afgewerkte rij die niet klopt (#19)
            for i in sorted(self.verlaten):
                if self.cellen[i] and not o.rij_klopt(self.v, i, self.cellen[i]):
                    return o.redeneringsfout(self.v, i)
        return o.kolom_hulp(self.v, self.rij, self.kol)

    def rijen(self):
        uit = []
        for i, cellen in enumerate(self.cellen):
            laatste = i == len(self.cellen) - 1
            uit.append(self.r.lees(cellen, self.komma if laatste else None)[0])
        return uit


class StaartInvoer(Plaats):
    geen_tweede_kans = True  # het object kijkt zelf stap voor stap na
    x0 = 6  # de linkerkant: de vraag van de stap; de staartdeling zelf staat 2 verder
    VENSTER = 7  # zoveel regels van de staartdeling passen tijdens het rekenen
    STAPPEN = "deel → maal → min → neer"

    def __init__(self, v, o):
        self.v, self.o, self.m = v, o, v.model
        self.i = 0
        self.buf = ""
        self.pogingen = 0
        self.melding, self.melding_rol = "", "fout"
        self.fouten, self.diagnose, self.cursor_pos = 0, None, None
        self.hint = "Typ het antwoord op de stap en druk Enter. Zo bouw je de staartdeling op."
        self.niveau = 1
        self.papier = False  # Moeilijk en Heel moeilijk: alles zelf, zoals op papier (#17 S2)

    def zet_niveau(self, niveau):
        """Makkelijk = het stappenplan (de vraag per stap); vanaf Normaal alleen de soort stap, en je typt in de
        staartdeling zelf; neer = spatie (#17)."""
        self.niveau = niveau
        if niveau >= 2:
            self.papier = True
            self.vel, self.q, self.komma = {}, {}, None  # het vel: regel → {index: cijfer}; het quotiënt {plaats: cijfer}
            self.pos, self.terug, self.links = (1, 0), 1, True  # (regel, index) of ("q", plaats); typrichting ←
            self.fout = None  # na het nakijken: de eerste fout op papier (die licht op)
            self.hint = "Pijltjes = verplaatsen · Tab = volgende regel · , = komma · Enter = klaar"
        elif self.zelf():
            self.hint = "Typ op de plaats van de cursor en druk Enter · Neer: spatie haalt het cijfer naar beneden"

    def zet_stil(self):
        """Een toets: alles zelf, zoals op papier. Stap voor stap zegt het object bij elke stap of ze juist is."""
        super().zet_stil()
        self.zet_niveau(2)

    def zelf(self):
        return self.niveau >= 1

    def hoogte(self, nagekeken=False):
        return self.VENSTER + 2

    def knoppen(self):
        if self.papier:
            return [("Enter", "klaar", ENTER_TOETS), ("F1", "hulp", HULP), ("r", "richting", ord("r")), (",", "komma", ord(",")),
                    ("Esc", "stoppen", ESC)]
        return [("Enter", "ok", ENTER_TOETS), ("F1", "tip", HULP), ("Esc", "stoppen", ESC)]

    def randtekst(self):
        if self.papier:
            return f"{self.STAPPEN} · typrichting {'←' if self.links else '→'}"
        return self.STAPPEN

    def teken(self, s, y, uitslag=None, hulp=False):
        if self.papier:
            return self.teken_papier(s, y, uitslag)
        m = self.m
        bezig = uitslag is None
        nu = m.stappen[self.i] if bezig and self.i < len(m.stappen) else None
        typen = nu is not None and (self.zelf() or nu.soort == "neer")  # Makkelijk: alleen de stippellijn van neer
        t = m.tekening(self.i, (self.buf if self.zelf() else "") if typen else None)
        regels, quotient = t["regels"], t["quotient"]
        venster = self.VENSTER if bezig else self.VENSTER + 2
        weg = max(0, len(regels) - (venster - 2)) if len(regels) > venster else 0

        def rij(r):  # de rij op het scherm (None = weggevallen boven "⋮")
            return r if not weg or r == 0 else (r - weg + 2 if r >= weg else None)
        if weg:
            regels = [regels[0], "  ⋮"] + regels[weg:]
        x2 = self.x0 + 2
        for j, regel in enumerate(regels):
            s.put(y + j, x2, regel, "bold" if j == 0 else "")
        for r, x in t["stippels"]:  # de stippellijn: welk cijfer naar beneden kwam (of komt)
            if rij(r) is not None:
                s.put(y + rij(r), x2 + x, "┆", "dim")
        for r, x in t["getypt"]:
            if rij(r) is not None:
                s.put(y + rij(r), x2 + x, t["regels"][r][x], "accent")
        xb = x2 + m.kolom(len(m.cijfers()) - 1) + 3
        for j in range(max(3, len(regels))):
            s.put(y + j, xb, "│" if j != 1 else "├", "dim")
        breed = max(len(str(m.deler)), len(quotient), 3) + 2
        s.put(y, xb + 2, str(m.deler), "bold")
        s.put(y + 1, xb + 1, "─" * breed, "dim")
        s.put(y + 2, xb + 2, quotient, "goed" if uitslag else "accent" if bezig else "fout")
        if not bezig and m.rest and not self.v.data.get("dec"):
            s.put(y + 3, xb + 2, f"rest {m.rest}", "accent")
        self.cursor_pos = None
        if nu is not None and self.zelf():  # alleen de soort stap; de cursor staat in de staartdeling (#17)
            yy, x = y + self.VENSTER + 1, self.x0
            s.put(yy, x, f"Stap {self.i + 1}: {nu.soort}", "bold")
            plek = t["plek"]
            if plek and plek[0] == "q":
                self.cursor_pos = (y + 2, xb + 2 + plek[1])
            elif plek and rij(plek[0]) is not None:
                self.cursor_pos = (y + rij(plek[0]), x2 + plek[1])
        elif nu is not None:
            st = nu
            yy = y + self.VENSTER + 1
            vraag = f"Stap {self.i + 1}: {st.vraag}"
            x = self.x0
            s.put(yy, x, vraag, "bold")
            s.tekstvak(yy, x + len(vraag) + 2, self.buf, 6, "veld")
            self.cursor_pos = (yy, x + len(vraag) + 3 + len(self.buf))
            if not self.in_vak:  # in een vak staat het in de rand (randtekst)
                s.put(yy, x + len(vraag) + 12, self.STAPPEN[:max(0, 78 - len(vraag) - 18)], "dim")

    def toets(self, k):
        if self.papier:
            return self.toets_papier(k)
        m = self.m
        if isinstance(k, tuple):
            return None
        nu = m.stappen[self.i] if self.i < len(m.stappen) else None
        if self.zelf() and nu is not None and nu.soort == "neer":  # neer: spatie (of Enter) haalt het cijfer neer
            if k == ord(" ") or k in ENTER:
                self.buf = ""
                self.melding, self.melding_rol = f"✔ De {m.cijfers()[nu.plaats]} komt naar beneden → {nu.antwoord}", "goed"
                return self.verder()
            if isinstance(k, int) and 48 <= k <= 57:
                self.melding, self.melding_rol = "Druk op spatie: het cijfer komt vanzelf naar beneden.", "info"
            return None
        if k in BACKSPACE:
            self.buf = self.buf[:-1]
            return None
        if isinstance(k, int) and 48 <= k <= 57 and len(self.buf) < self.ruimte(nu):
            self.buf += chr(k)
            return None
        if k not in ENTER:
            return None
        if not self.buf:
            self.melding, self.melding_rol = LEEG, "fout"
            return None
        st = m.stappen[self.i]
        gegeven = int(self.buf)
        self.buf = ""
        if gegeven == st.antwoord:
            self.melding, self.melding_rol = f"✔ {st.vraag.rstrip(' =?')} → {gegeven}", "goed"
            return self.verder()
        self.fouten += 1
        code, uitleg = self.o.stap_fout(self.v, st, gegeven)
        if self.diagnose is None:
            self.diagnose = (code, uitleg)
        self.pogingen += 1
        if self.pogingen >= 2:
            self.melding, self.melding_rol = f"! Het is {st.antwoord}. {uitleg}", "accent"
            return self.verder()
        self.melding, self.melding_rol = f"✘ {uitleg} Probeer nog eens.", "fout"
        return None

    def ruimte(self, nu):
        """Hoeveel cijfers het kind mag typen. Normaal typt in de staartdeling zelf: een cijfer van het quotiënt, of een
        getal dat links niet buiten het deeltal komt."""
        if nu is None or not self.zelf():
            return 6
        return 1 if nu.soort == "deel" else nu.plaats + 1

    def verder(self):
        self.i += 1
        self.pogingen = 0
        if self.i < len(self.m.stappen):
            return None
        tekst = self.v.verwacht + (f" ({self.fouten} {'fout' if self.fouten == 1 else 'fouten'} onderweg)"
                                   if self.fouten else "")
        return tekst, self.v.antwoord

    def hulp(self, o):
        if self.papier:
            return o.papier_hulp(self.v, self.vel, self.q, self.komma)
        if self.i < len(self.m.stappen):
            return self.m.stappen[self.i].tip
        return o.tip(self.v)

    def rijen(self):
        return []

    # ---- op papier (Moeilijk en Heel moeilijk, #17 S2): het kind schrijft alles zelf -----------------------------
    def teken_papier(self, s, y, uitslag):
        m, bezig = self.m, uitslag is None
        n = len(m.cijfers())
        r_nu = self.pos[0] if bezig and self.pos[0] != "q" else 0
        t = m.papier(self.vel, self.q, self.komma, tot=r_nu)
        regels = t["regels"]
        fout = self.fout if uitslag is False else None
        venster = self.VENSTER if bezig else self.VENSTER + 2
        if bezig:
            focus = m.lijn(r_nu) if r_nu else len(regels) - 1
        else:
            focus = m.lijn(fout["rij"]) if fout and fout["soort"] != "q" else len(regels) - 1
        start = 1
        if len(regels) > venster and focus >= venster:  # te lang: het deeltal, dan ⋮ en het stuk rond de cursor (of de fout)
            start = max(2, min(focus - (venster - 3), len(regels) - (venster - 2)))

        def rij(lijn):  # de rij op het scherm (None = niet in beeld)
            if lijn == 0 or start == 1:
                return lijn if lijn < venster else None
            return lijn - start + 2 if start <= lijn < start + venster - 2 else None
        x2 = self.x0 + 2
        cursor = "invulcursor" if self.in_vak else "cursor"
        if start > 1:
            s.put(y + 1, x2, "  ⋮", "dim")
        for j, regel in enumerate(regels):
            if rij(j) is not None:
                s.put(y + rij(j), x2, regel, "bold" if j == 0 else "")
        for lijn, x in t["stippels"]:  # de stippellijn: welk cijfer naar beneden kwam (ook een fout cijfer)
            if rij(lijn) is not None:
                fel = fout and fout["soort"] == "neer" and fout.get("stippel") is not None and x == m.kolom(fout["stippel"])
                s.put(y + rij(lijn), x2 + x, "┆", "fout" if fel else "dim")
        if fout and fout["soort"] != "q" and rij(m.lijn(fout["rij"])) is not None:  # de eerste fout: in het rood, met ✘
            yy = y + rij(m.lijn(fout["rij"]))
            s.put(yy, self.x0, "✘", "fout")
            for i, c in (self.vel.get(fout["rij"]) or {}).items():
                s.put(yy, x2 + m.kolom(i), c, "fout")
        if bezig:  # de vakjes: klikken = daar schrijven
            for r in range(1, min(m.max_regels(), max([r_nu] + list(self.vel)) + 1) + 1):
                if rij(m.lijn(r)) is not None:
                    for i in range(n):
                        s.zones.voeg(y + rij(m.lijn(r)), x2 + m.kolom(i), 1, 1, ("cel", r, i))
        xb = x2 + m.kolom(n - 1) + 3
        hoog = min(venster, max(3, len(regels) if start == 1 else venster))
        for j in range(hoog):
            s.put(y + j, xb, "│" if j != 1 else "├", "dim")
        breed = max(len(str(m.deler)), n + 1, 3) + 2
        s.put(y, xb + 2, str(m.deler), "bold")
        s.put(y + 1, xb + 1, "─" * breed, "dim")
        rol_q = "goed" if uitslag else ("accent" if bezig else "fout")
        for k in range(n):
            x = xb + 2 + self.q_x(k)
            if k in self.q:
                s.put(y + 2, x, self.q[k], "fout" if fout and fout["soort"] == "q" and fout.get("vak") == k else rol_q)
            if self.komma == k and k < n - 1:
                s.put(y + 2, x + 1, ",", rol_q)
            if bezig:
                s.zones.voeg(y + 2, x, 1, 1, ("q", k))
        if fout and fout["soort"] == "q":
            s.put(y + 2, xb + 2 + self.q_x(n - 1) + 2, "✘", "fout")
        self.cursor_pos = None
        if bezig:
            if self.pos[0] == "q":
                yy, xx = y + 2, xb + 2 + self.q_x(self.pos[1])
                tekst = self.q.get(self.pos[1], " ")
            else:
                r, i = self.pos
                yy, xx = (y + rij(m.lijn(r)) if rij(m.lijn(r)) is not None else None), x2 + m.kolom(i)
                regel = regels[m.lijn(r)] if m.lijn(r) < len(regels) else ""
                tekst = (self.vel.get(r) or {}).get(i) or ("┆" if (m.lijn(r), m.kolom(i)) in t["stippels"] else
                                                           regel[m.kolom(i)] if m.kolom(i) < len(regel) else " ")
            if yy is not None:
                s.put(yy, xx, tekst, cursor)
                self.cursor_pos = (yy, xx)

    def q_x(self, k):
        """De kolom van plaats k van het quotiënt (na de komma een plaats verder)."""
        return k + (1 if self.komma is not None and self.komma < k else 0)

    def toets_papier(self, k):
        m = self.m
        n, laatste = len(m.cijfers()), m.max_regels()
        if isinstance(k, tuple):
            if k[0] == "cel":
                self.ga(k[1], k[2])
            elif k[0] == "q":
                self.pos = ("q", k[1])
            return None
        in_q = self.pos[0] == "q"
        if k in ENTER:
            uit = self.o.papier_nakijken(self.v, self.vel, self.q, self.komma)
            if uit[0] is None:
                self.melding, self.melding_rol = uit[1], "fout"
                return None
            tekst, getal, self.diagnose = uit
            self.fout = m.nakijken_papier(self.vel, self.q, self.komma)["fout"]
            return tekst, getal
        if k in (ord("r"), ord("R")):
            self.links = not self.links
            self.melding, self.melding_rol = (f"Typrichting: {'← van rechts naar links' if self.links else '→ van links naar rechts'}"
                                              " (het quotiënt schrijf je altijd van links naar rechts)"), "info"
            return None
        if k == ord(","):
            if not in_q:
                self.melding, self.melding_rol = "De komma zet je in het quotiënt (rechts, onder de deler).", "info"
                return None
            plek = self.pos[1] if self.pos[1] in self.q else self.pos[1] - 1  # na het cijfer dat je net schreef
            self.komma = None if self.komma == plek or plek < 0 else plek
            self.melding = ""
            return None
        if in_q:
            j = self.pos[1]
            if k == curses.KEY_LEFT:
                if j == 0:
                    self.ga(self.terug, n - 1)
                else:
                    self.pos = ("q", j - 1)
            elif k == curses.KEY_RIGHT:
                self.pos = ("q", min(n - 1, j + 1))
            elif k in (curses.KEY_DOWN, TAB):
                self.ga(self.terug if k == curses.KEY_DOWN else 1, None)
            elif k in BACKSPACE:
                if j not in self.q and j > 0:
                    j -= 1
                self.q.pop(j, None)
                self.pos = ("q", j)
                if not self.q:
                    self.komma = None
            elif k in (ord(" "), curses.KEY_DC):
                self.q.pop(j, None)
                self.pos = ("q", min(n - 1, j + 1))
            elif isinstance(k, int) and 48 <= k <= 57:
                self.q[j] = chr(k)
                self.pos = ("q", min(n - 1, j + 1))
            else:
                return None
            self.melding = ""
            return None
        r, i = self.pos
        cel = self.vel.setdefault(r, {})
        if k == curses.KEY_LEFT:
            self.pos = (r, max(0, i - 1))
        elif k == curses.KEY_RIGHT:
            if i >= n - 1:
                self.terug = r
                self.pos = ("q", min(len(self.q), n - 1))
            else:
                self.pos = (r, i + 1)
        elif k == curses.KEY_UP:
            if r == 1:
                self.terug = r
                self.pos = ("q", min(len(self.q), n - 1))
            else:
                self.pos = (r - 1, i)
        elif k == curses.KEY_DOWN:
            self.pos = (min(laatste, r + 1), i)
        elif k == TAB:
            self.ga(min(laatste, r + 1), None)
        elif k in BACKSPACE:
            if i not in cel:
                self.stap(-1)
            cel.pop(self.pos[1], None)
        elif k in (ord(" "), curses.KEY_DC):
            cel.pop(i, None)
            self.stap(1)
        elif isinstance(k, int) and 48 <= k <= 57:
            cel[i] = chr(k)
            self.stap(1)
        else:
            return None
        self.melding = ""
        return None

    def ga(self, r, i):
        """Naar regel r; i = None: waar je daar begint (wat er al staat, of onder de regel erboven)."""
        n = len(self.m.cijfers())
        if i is None:
            cel = self.vel.get(r) or self.vel.get(r - 1) or {}
            if cel:
                i = max(cel) if self.links else min(cel)
            else:
                i = (len(str(self.m.deler)) - 1) if self.links else 0
        self.pos = (max(1, min(r, self.m.max_regels())), max(0, min(n - 1, i)))
        self.terug = self.pos[0]

    def stap(self, richting):
        """Een vakje verder in de typrichting (richting = +1) of terug (−1), binnen de regel."""
        r, i = self.pos
        d = (-1 if self.links else 1) * richting
        self.pos = (r, max(0, min(len(self.m.cijfers()) - 1, i + d)))


INVOER = {"rooster": RoosterInvoer, "staart": StaartInvoer}
