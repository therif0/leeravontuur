"""Het scherm met vakken (schermen 1.0, werk/afgewerkt/schermen.md), zoals btop: hoe de Oefenaar een vraag stelt en tekent.

- een rooster of een staartdeling (Cijferen);
- een vraag met een gewoon antwoordvak: Vraag, Klad (waar er klad is), Tip, Spiekbrief, Maatje en Reeks;
  Rustig (F3) toont alleen Vraag, Antwoord en Klad. Een model, de getallenlijn (ook aanduiden, met zoom) en het
  digitale klokje staan in het vak Vraag;
- een invoer-object: de breukbalk, het honderdveld, de schatkaart en de wijzers; Eenheden omzetten en de tabel hebben
  een eigen scherm (teken_scherm, via Oefenaar._stel_vraag_scherm; schermen/eenheden.MatenOefenaar).
Vraagstukken: vraagstukvakken.py; Taal: taalvakken.py. De loop (niveau, reeks, rapport, herhaalbak, punten) staat in
oefenaar.py.
"""


from . import avatar as AV
from . import breuk as BR
from . import indeling as I
from . import vak
from ..kern import avatar as A
from ..kern import bladeren as BL
from ..kern import licht
from ..kern import overzicht as OZ
from ..kern.frans import taalniveau as FT
from .kladblad import kort
from .scherm import HULP
from .tekst import regels, uitleg_regels
from .leestekst import LeestekstScherm
from .vraag_gewoon import GewoneVraag
from .vraag_object import INVOER_VAK, ObjectVraag


def naast_elkaar(vaag, breed):
    """De regels van het voorbeeld (rol bold) achter elkaar, zoveel als er in de breedte passen."""
    uit = []
    for tekst, rol in vaag:
        stuk = tekst.strip()
        erbij = ("   " if stuk.startswith("=") else "  ·  ") + stuk
        if uit and rol == uit[-1][1] == "bold" and len(uit[-1][0] + erbij) <= breed:
            uit[-1] = uit[-1][0] + erbij, rol
        else:
            uit.append((tekst, rol))
    return uit


class OefenScherm(GewoneVraag, ObjectVraag, LeestekstScherm):
    """Het deel van de Oefenaar dat een vraag in vakken stelt en tekent (mengklasse: alleen samen met Oefenaar).
    Hier: welke soort vraag, en wat elke soort deelt (de titel, de reeks, de spiekbrief, het maatje, het vak Tip en
    de uitleg na het nakijken). Een gewone vraag: vraag_gewoon.py; een invoer-object: vraag_object.py."""

    blad, blad_zicht = {}, {}  # zie `pagina`
    zet_alleen = False  # de bewaarde toetsen van een toets: het object neemt ze aan, maar niets wordt nagekeken

    # hoe het kind het scherm wil; een toets kiest dat zelf (toetsoefenaar.py)
    @property
    def rustig(self):
        return self.app.inst.rustig

    @property
    def met_maatje(self):
        return self.app.inst.avatar

    @property
    def plaatswaarden(self):
        return self.app.inst.plaatswaarden

    def zet_plaatswaarden(self, aan):
        self.app.inst.plaatswaarden = aan  # p: onthouden voor dit kind
        self.app.bewaar()

    def midden(self, links, breed, hoog=0):
        """Het stuk van het vak Vraag waarin de vraag komt: het hele vak (een toets zet ze in het midden)."""
        return links

    def _stel_vraag(self, kr, o, v, soort, ses, nr, resultaten, vrij):
        if v.invoer in ("vraagstuk", "speur", "keuze", "zinsdelen", "woordsoorten", "werkwoord",
                       "spellingstappen"):  # vraagstukken (5), Taal (6)
            return self._stel_vraagstuk(kr, o, v, soort, ses, nr, resultaten, vrij)
        if v.invoer in INVOER_VAK:
            return self._stel_rooster(kr, o, v, soort, ses, nr, resultaten, vrij)
        # al de rest heeft een gewoon antwoordvak (gewoon(v)); Maten en de tabel hebben een eigen scherm
        # (Oefenaar._stel_vraag_scherm) en komen hier niet
        return self._stel_gewoon(kr, o, v, soort, ses, nr, resultaten, vrij)

    # ---- tekenen in vakken -------------------------------------------------------------
    # bovenaan de reeks; links Vraag, Tip (of de uitleg) en de Spiekbrief; rechts het maatje (terminal/indeling.py).
    # Cijferen heeft geen klad (de ontwikkelaar 22/11: het rooster is het rekenwerk).

    def vraag_titel(self, links, soort, nr, vrij, goed):
        """De titel van het vak Vraag (de hoeveelste vraag) en rechts in de rand het niveau."""
        # vrij oefenen: de score staat al in het vak erboven (teken_reeks)
        titel = f"Vraag {self.vrij_aantal + 1}" if vrij else f"Vraag {nr + 1} van {self.totaal}"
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
        ind = I.oefenscherm(h, w, maatje=self.met_maatje, klokvenster=klok)
        for poging in (1, 2):
            links = ind.links
            for _ in range(2):  # eerst meten; daarna eventueel in het midden (midden)
                b = links.binnen
                obj.plaats(b.x, b.w, b.y + obj.lucht - obj.eerste_rij)
                m = obj.meet(s)
                links = self.midden(links, m.rechts - b.x + 2 * I.BINNEN_X, m.onder - links.y)
            if poging == 2 or not ind.maatje or (m.rechts <= b.rechts and m.onder <= links.onder - 1):
                break
            ind = I.oefenscherm(h, w, maatje=False)
        obj.onder = links.onder - 1  # de uitleg stopt boven de rand
        bezig = goed is None
        self.teken_reeks(ind, ses, nr, resultaten, vrij, goed)
        kader = ind.links
        titel, niveau = self.vraag_titel(kader, soort, nr, vrij, goed)
        vak.teken(s, kader.y, kader.x, kader.h, kader.w, titel, niveau, obj.randtekst() if bezig else "",
                  ("richting",) if bezig and obj.randtekst() else None)
        obj.teken(s, goed)
        if ind.maatje:
            self.teken_maatje(ind.maatje, goed, obj.denkt, gezicht, ballon, spring)

    def teken_reeks(self, ind, ses, nr, resultaten, vrij, goed):
        """Bovenaan, onder de broodkruimel: hoe ver je bent (de regel komt uit kern/overzicht.py)."""
        s, r = self.s, ind.reeks
        naam = "Vrij oefenen" if vrij else "Reeks"
        goed_lijst = [x["goed"] for x in resultaten or []] + ([goed] if goed is not None else [])  # vrij: geen lijst
        vak.teken(s, r.y, r.x, r.h, r.w, naam)
        y, x = r.y + 1, r.x + 3
        regel = OZ.reeks_regel(goed_lijst, nr, self.totaal, ses.punten if ses.met_punten else None, ses.op_rij,
                               (self.vrij_goed + bool(goed), self.vrij_aantal + (goed is not None)) if vrij else None,
                               breed=r.rechts - 2 - x)
        for tekst, rol in regel:
            s.put(y, x, tekst[:max(0, r.rechts - 2 - x)], rol)
            x += len(tekst)

    # ---- bladeren (1.4.2, kern/bladeren.py) ---------------------------------------------
    # blad = {vak: de regel waar de pagina begint waar het kind naartoe bladerde} (zo blijft het bij hetzelfde stuk als
    # een vak groeit of krimpt);
    # blad_zicht = {vak: (de pagina's, het nummer)} van de vakken die nu op het scherm staan en meer dan één pagina
    # hebben. Het eerste vak dat getekend wordt, krijgt PgUp en PgDn; elk vak heeft klikbare pijlen.

    def pagina(self, naam, bladen, begin=0):
        """Welke pagina van dit vak staat er? bladen = de pagina's [(van, tot)]; begin = de regel die het eerst in
        beeld moet. Geeft (van, tot, tekenrand): tekenrand(r) zet de aanduiding in de rand van vak r."""
        nr = BL.pagina_van(bladen, self.blad.get(naam, begin))
        if len(bladen) < 2:
            return (*bladen[nr], lambda r: None)
        self.blad_zicht[naam] = (bladen, nr)
        toetsen = next(iter(self.blad_zicht)) == naam
        return (*bladen[nr], lambda r: vak.blad_rand(self.s, r, naam, nr, len(bladen), toetsen))

    def blader(self, k):
        """Een toets, het wieltje of een klik op een pijl: een pagina verder of terug. True als de toets daarvoor was."""
        if not self.blad_zicht:
            return False
        if isinstance(k, tuple) and k[0] == "blad":
            naam, stap = k[1], k[2]
        else:
            naam, stap = next(iter(self.blad_zicht)), vak.blad_stap(k)
        if stap is None or naam not in self.blad_zicht:
            return False
        bladen, nr = self.blad_zicht[naam]
        self.blad[naam] = bladen[max(0, min(len(bladen) - 1, nr + stap))][0]
        return True

    def teken_spiek(self, o, v, r):
        """De spiekbrief in een vak, met het stuk van deze vraag in het licht (de rest gedimd). Past ze niet, dan
        blader je; ze opent op de pagina met dat stuk. Zijn het te veel pagina's (I.SPIEK_BLADEN: een klein vak
        of een lang blad), dan staat alleen dat stuk er (1.4.3): de hele Leerstof staat achter F1 na de laatste tip, en
        in het menu Leerstof."""
        s, b = self.s, r.binnen
        if self.leerstof and (vaag := self.leerstof.regels()) is not None:
            self.teken_vaag(r, o, self.taal(vaag))   # Frans op Moeilijk: het geheugensteuntje in het Frans
            return
        heel = o.spiekbrief()
        if self.leerstof:
            heel = self.leerstof.blad(heel)
        heel = [(self.taal(t) if ro == "info" else t, ro) for t, ro in FT.leerstof(o, heel)]   # Frans: onderaan "Les consignes" (#180)
        kop, in_licht, eigen = licht.nummers(o, v, heel, self.licht_stand)
        brief, i_kop, vervolg, helder = [], None, [], []  # de regels, gebroken op de breedte van het vak (met dezelfde inspringing)
        for i, (tekst, ro) in enumerate(heel):
            if i == kop:
                i_kop = len(brief)
            inspring = " " * (len(tekst) - len(tekst.lstrip()))
            if eigen and i in in_licht and i != kop:   # valt op tussen de gedimde regels
                ro = {"": "bold", "dim": ""}.get(ro, ro)
            stukken = regels(tekst, b.w, inspring + "  ")  # + "▸ " = r.w - 4; 10 000 blijft heel
            vervolg += range(len(brief) + 1, len(brief) + len(stukken))
            brief += [(stuk, ro) for stuk in stukken]
            helder += [i in in_licht or ro == "info"] * len(stukken)
        begin, einde = (0, len(brief)) if i_kop is None else BL.stuk_van(brief, i_kop)
        getoond = [(("▸ " if i == i_kop else "  ") + tekst, (ro or "") if helder[i] else "dim")
                   for i, (tekst, ro) in enumerate(brief)]
        vak.teken(s, r.y, r.x, r.h, r.w, "Leerstof", o.naam)
        leeg, knip = [BL.is_leeg(x) for x in brief], BL.knippen(brief, vervolg)
        bladen = BL.paginas(leeg, r.h - 2, knip)
        if len(bladen) > I.SPIEK_BLADEN:
            bladen = [(begin + van, begin + tot) for van, tot in
                      BL.paginas(leeg[begin:einde], r.h - 2, knip[begin:einde])]
        eerste = next((i for i in range(begin + 1, einde) if helder[i]), begin)   # een regel verder in een lang stuk: die pagina
        van, tot, rand = self.pagina("leerstof", bladen, begin if eerste == begin + 1 else eerste)
        vak.lijst(s, r.y + 1, r.x + 2, r.h - 2, r.w - 4, getoond[van:tot])
        rand(r)

    def teken_vaag(self, r, o, vaag):
        """De leerstof die vervaagt (kern/vervagen.py). Het vak blijft even groot: het scherm verspringt niet. Past ze er niet
        in, dan staan de regels van het voorbeeld naast elkaar: een blad verder staan ze niet bij hun vraag."""
        s = self.s
        if sum(len(regels(tekst, r.w - 4)) for tekst, _ in vaag) > r.h - 2:
            vaag = naast_elkaar(vaag, r.w - 4)
        rijen = [(stuk, rol) for tekst, rol in vaag for stuk in regels(tekst, r.w - 4)]
        vak.teken(s, r.y, r.x, r.h, r.w, "Leerstof", o.naam)
        van, tot, rand = self.pagina("leerstof", BL.paginas([BL.is_leeg(x) for x in rijen], r.h - 2))
        vak.lijst(s, r.y + 1, r.x + 2, r.h - 2, r.w - 4, rijen[van:tot])
        rand(r)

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

    def taal(self, tekst):
        """Frans (#180): op Moeilijk komt de hulp (tip, melding, uitleg) in het Frans, tot het kind F4 drukt. Andere
        vragen: de tekst zoals hij is. Werkt op een tekst, (tekst, rol) en een lijst."""
        return FT.toon(tekst, getattr(self, "vraag_nu", None))

    def teken_tipvak(self, r, titel, onder, tekst, rol):
        """Het vak Tip: de titel in de rand, onderaan F1 (klikbaar), de tekst gebroken op de breedte van het vak."""
        s, b = self.s, r.binnen
        titel, tekst = OefenScherm.taal(self, titel), OefenScherm.taal(self, tekst)   # (ook "F1 = tip 1 van 2")
        vak.teken(s, r.y, r.x, r.h, r.w, titel, "", onder, HULP)
        vak.lijst(s, r.y + 1, b.x, r.h - 2, b.w, [(stuk, rol) for stuk in regels(tekst, b.w)])

    @staticmethod
    def tip_rijen(links, tekst):
        """Zoveel rijen heeft het vak Tip nodig voor deze open tip (met de rand; minstens 3). Het vak Vraag geeft er
        eerst zijn lege rijen en dan de hint voor op, nooit de vraag zelf (PDCA 2: de klok, Venndiagram, grafieken)."""
        return max(3, 2 + len(regels(tekst, I.Rechthoek(0, links.x, 3, links.w).binnen.w))) if tekst else 3

    @staticmethod
    def verdeel_tip(links, vraag_h, spiek, *teksten):
        """Tijdens de vraag: Vraag, Tip en Spiekbrief. teksten = wat er in Tip komt, de volledigste eerst: de eerste die
        naast de Spiekbrief past, telt. Een dichte tip is dus één regel, en na F1 groeit het vak."""
        for tekst in teksten or ("",):
            uit = I.verdeel(links, vraag_h, OefenScherm.tip_rijen(links, tekst), spiek)
            if uit[2]:
                break
        return uit

    @staticmethod
    def verdeel_uitleg(links, vraag_h, spiek, uitleg, gestapeld=False):
        """Na het nakijken: Vraag, de uitleg en de Spiekbrief. gestapeld: breuken zoals op papier (teken_uitleg), als de
        Spiekbrief er plaats voor laat."""
        rijen = uitleg_regels(uitleg, links.binnen.w)
        nodig = 2 + len(rijen)
        if gestapeld:
            hoog = 2 + sum(len(BR.stapel(tekst)) for tekst, _ in rijen)
            nodig = max(nodig, min(hoog, links.h - vraag_h - (I.SPIEK_MIN if spiek else 0)))
        return I.verdeel(links, vraag_h, nodig, spiek)

    def teken_uitleg(self, r, rol, uitleg, gestapeld=False):
        """Na het nakijken: "Wat ging er mis?" (of "Goed!") met de uitleg. Past ze niet, dan blader je
        zoals in de Leerstof (#189).
        gestapeld: breuken zoals op papier (terminal/breuk.py), zoveel regels als er passen (van onderaan)."""
        s, b = self.s, r.binnen
        titel = {"goed": "Goed!", "fout": "Wat ging er mis?"}.get(rol, "Uitleg")
        vak.teken(s, r.y, r.x, r.h, r.w, OefenScherm.taal(self, titel))   # Frans op Moeilijk: in het Frans (#180)
        uit, vervolg = uitleg_regels(uitleg, b.w), []
        if gestapeld:  # stapelen zoveel als past, van onderaan (meestal de som zelf); de rest plat (#124)
            hoog, i, delen = [], len(uit), []
            while i and len(uit[:i - 1]) + len(hoog) + len(BR.stapel(uit[i - 1][0])) <= r.h - 2:
                i -= 1
                rijen = [(rij, uit[i][1]) for rij in BR.stapel(uit[i][0])]
                hoog, delen = rijen + hoog, [0] + [1] * (len(rijen) - 1) + delen
            vervolg = [i + n for n, deel in enumerate(delen) if deel]  # een gestapelde som blijft op één pagina
            uit = uit[:i] + hoog
        bladen = BL.paginas([BL.is_leeg(x) for x in uit], r.h - 2, BL.knippen(uit, vervolg))
        van, tot, rand = self.pagina("uitleg", bladen)
        vak.lijst(s, r.y + 1, b.x, r.h - 2, b.w, uit[van:tot])
        rand(r)
