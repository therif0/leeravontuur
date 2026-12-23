"""Zelf schrijven (Taal › Begrijpend lezen, 1.23): een opdracht kiezen, het blad om op te schrijven, zelf nakijken en
inleveren. Ouder/leraar leest de teksten in het deel ouder/leraar (ouder.py). De regels staan in kern/taal/zelf_schrijven.py."""

import curses

from ...kern.taal import zelf_schrijven as ZS
from .. import vak
from ..scherm import BACKSPACE, ENTER, ESC, NIETS, teken_van
from ..tekst import regels as breek

BEWAAR_NA = 5000   # ms zonder toets: wat er al staat, wordt bewaard


LEESBREED = 110   # past altijd in het kleinste venster (120 breed)


def tekst_regels(tekst):
    """De tekst van een kind als regels voor de lezer, gebroken zoals op zijn blad (zonder inspringen dat het niet typte)."""
    veld = ZS.Schrijfveld(tekst.strip() or "(nog leeg)")
    return [(veld.tekst[b:e].rstrip(), "") for b, e in veld.regels(LEESBREED)]


class Schrijven:
    def __init__(self, app, kr):
        self.app, self.s, self.o, self.kr = app, app.s, app.opslag, kr
        self.kind = app.kind.id

    def stappen(self, kr):
        self.s.lezer(kr, ZS.STAPPEN, [("Esc", "terug", ("terug",))], {k: None for k in (*ENTER, ESC, ("terug",))})

    def kies(self):
        """Welke opdracht? Eén tekst per opdracht: wat al begonnen is, gaat gewoon verder."""
        start = 0
        while True:
            lijst = ZS.voor(self.app.leerjaar_voor("taal.lezen.schrijven"))
            teksten = [ZS.laad(self.o, self.kind, o["id"]) for o in lijst]
            k = self.s.menu(self.kr, "Wat ga je schrijven?",
                            [(o["titel"], ZS.stand_tekst(o, t)) for o, t in zip(lijst, teksten)], start=start,
                            info=["Je tekst wordt vanzelf bewaard. Je kan altijd stoppen en later verder schrijven."])
            if k is None:
                return
            start = k
            self.open(lijst[k], teksten[k])

    def open(self, opdracht, t):
        """Wat al ingeleverd is, eerst lezen (met wat ouder/leraar erbij schreef); T = nog iets verbeteren."""
        kr = self.kr + [opdracht["titel"]]
        if t.stand != ZS.BEZIG:
            regels = [(opdracht["opdracht"], "dim"), ("", "")]
            if t.stand == ZS.GELEZEN:
                regels += [("OUDER/LERAAR SCHREEF ERBIJ", "accent")]
                regels += [(f"  {r}", "") for r in t.nota or ["Je tekst is gelezen."]] + [("", "")]
                if not t.gezien:
                    t.gezien = True
                    ZS.bewaar(self.o, self.kind, t)
            regels += [("JOUW TEKST", "accent")] + tekst_regels(t.tekst)
            toetsen = {**{k: None for k in (*ENTER, ESC, ("terug",))}, ord("t"): True, ord("T"): True, ("verder",): True}
            if not self.s.lezer(kr, regels, [("T", "verbeteren", ("verder",)), ("Esc", "terug", ("terug",))], toetsen):
                return
            t.stand = ZS.BEZIG
        self.schrijf(kr, opdracht, t)

    def schrijf(self, kr, opdracht, t):
        """Het blad. Wat er staat, wordt bewaard bij elke pauze en bij elk vertrek (ook via de broodkruimel)."""
        veld = ZS.Schrijfveld(t.tekst)
        try:
            while True:
                k = self.vraag_toets(kr, opdracht, t, veld)
                if k == ESC:
                    return
                if k == curses.KEY_F1:
                    self.stappen(kr)
                elif k == curses.KEY_F2 and self.inleveren(kr, opdracht, t, veld):
                    return
        finally:
            self.s.cursor(False)
            self.bewaar(t, veld)

    def bewaar(self, t, veld):
        if veld.tekst != t.tekst:
            t.tekst = veld.tekst
            ZS.bewaar(self.o, self.kind, t)

    def vraag_toets(self, kr, opdracht, t, veld):
        """Tekent het blad en verwerkt het typen; geeft F1, F2 of Esc terug."""
        s, top = self.s, 0
        knoppen = [("F2", "klaar", curses.KEY_F2), ("F1", "hoe schrijf ik een goede tekst?", curses.KEY_F1),
                   ("Esc", "bewaren en terug", ESC)]
        while True:
            if s.te_klein():
                continue
            s.nieuw(kr, knoppen, kader=False)
            h, w = s.maat()
            uitleg = breek(opdracht["opdracht"], w - 8) + [f"· {d}" for d in opdracht["denk_aan"]]
            opdracht_tot = len(uitleg)
            if t.nota:   # verbeteren na het lezen: de opmerking blijft in beeld
                uitleg += breek("Ouder/leraar: " + " ".join(t.nota), w - 8)[:3]
            boven = len(uitleg) + 2
            vak.teken(s, 1, 1, boven, w - 2, titel=opdracht["titel"], rechts=opdracht["soort"])
            for i, r in enumerate(uitleg):
                s.put(2 + i, 4, r, "dim" if r.startswith("· ") else "accent" if t.nota and i >= opdracht_tot else "")
            y, zicht, breed = boven + 1, h - boven - 4, w - 9
            n = ZS.woorden(veld.tekst)
            vak.teken(s, y, 1, zicht + 2, w - 2, titel="Jouw tekst", focus=True,
                      rechts=f"{n} {'woord' if n == 1 else 'woorden'} · ongeveer {opdracht['woorden']} is goed")
            regels = veld.regels(breed)
            rij, kolom = veld.waar(breed)
            top = max(0, min(max(top, rij - zicht + 1), rij, max(0, len(regels) - zicht)))
            for i, (b, e) in enumerate(regels[top:top + zicht]):
                s.put(y + 1 + i, 4, veld.tekst[b:e].rstrip(" "), "")
                s.zones.voeg(y + 1 + i, 3, 1, w - 6, ("blad", top + i))
            if top:
                s.put(y + 1, w - 4, "▲", "dim")
            if top + zicht < len(regels):
                s.put(y + zicht, w - 4, "▼", "dim")
            s.cursor(True, y + 1 + rij - top, 4 + kolom)
            k = s.toets(BEWAAR_NA)
            if k == NIETS:
                self.bewaar(t, veld)
            elif k in (ESC, curses.KEY_F1, curses.KEY_F2):
                return k
            else:
                self.typ(veld, k, breed, zicht)

    @staticmethod
    def typ(veld, k, breed, zicht):
        if isinstance(k, tuple) and k[0] == "blad":
            veld.klik(k[1], breed)
        elif isinstance(k, tuple) and k[0] == "scroll":
            veld.verticaal(3 * k[1], breed)
        elif k in ENTER:
            veld.typ("\n")
        elif k in BACKSPACE:
            veld.wis()
        elif k == curses.KEY_DC:
            veld.wis_na()
        elif k in (curses.KEY_LEFT, curses.KEY_RIGHT):
            veld.opzij(1 if k == curses.KEY_RIGHT else -1)
        elif k in (curses.KEY_UP, curses.KEY_DOWN, curses.KEY_PPAGE, curses.KEY_NPAGE):
            stap = 1 if k in (curses.KEY_UP, curses.KEY_DOWN) else zicht - 1
            veld.verticaal(-stap if k in (curses.KEY_UP, curses.KEY_PPAGE) else stap, breed)
        elif k in (curses.KEY_HOME, curses.KEY_END):
            veld.naar_rand(breed, k == curses.KEY_END)
        elif teken_van(k) is not None:
            veld.typ(teken_van(k))

    def inleveren(self, kr, opdracht, t, veld):
        """Zelf nakijken met de vinkjes, dan inleveren. False = terug naar het blad."""
        self.bewaar(t, veld)
        self.s.cursor(False)
        if not ZS.woorden(veld.tekst):
            self.s.lezer(kr, [("Er staat nog niets op je blad.", "bold"), ("", ""), ("Schrijf eerst je tekst.", "")],
                         [("Enter", "ok", ("ok",))], {k: None for k in (*ENTER, ESC, ("ok",))})
            return False
        lijst = [(v, v, "") for v in ZS.vinkjes(opdracht)]
        aan = self.s.afvink(kr + ["Nakijken"], "Kijk je tekst na. Vink aan wat klopt; klopt er iets nog niet, ga dan terug (Esc).",
                            lijst, t.gevinkt, ok="inleveren", leeg="Vink aan wat klopt.")
        if aan is None:
            return False
        ZS.lever_in(self.o, self.kind, t, aan)
        self.s.lezer(kr, [("✔ Je tekst is ingeleverd.", "goed"), ("", ""),
                          ("Vraag aan je mama, papa of leraar om ze te lezen (Ouder/leraar › Teksten).", ""),
                          (f"Daarna krijg je {ZS.BONUS_TEKST} punten, en zie je hier wat er bij je tekst staat." if not t.beloond
                           else "Daarna zie je hier wat er bij je tekst staat.", "")],
                     [("Enter", "ok", ("ok",))], {k: None for k in (*ENTER, ESC, ("ok",))})
        return True
