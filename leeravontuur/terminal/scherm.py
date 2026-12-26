"""De basis van elk scherm: tekenen met rollen, titel met broodkruimel, knoppen, muis en invoer."""

import contextlib
import curses
import functools
import sys
import time
from dataclasses import dataclass

from ..kern import bladeren as BL
from ..kern import foutlog, schermmaat
from ..kern import werkwijze as W
from ..kern.taal import spelling as SP
from . import tekens, thema, vak
from .indeling import Rechthoek
from .klikzones import Klikzones
from .tekst import leesbaar
from .tekst import regels as breek

ENTER = (10, 13, curses.KEY_ENTER)
ENTER_TOETS = ENTER[0]  # de toets achter een knop [Enter] (een klik op de knop = Enter)
TAB = 9
BACKSPACE = (curses.KEY_BACKSPACE, 127, 8)
ESC = 27
NIETS = -1
PLAKTIJD = 1000  # ms: zo lang na een regeleinde kan de volgende regel van een geplakte tekst nog komen
MELDEN = curses.KEY_F12  # overal: een opmerking met wat er op het scherm staat (kern/feedback.py)
HULP = curses.KEY_F1  # de hulp-toets (tip, hulp, spiekbrief). Niet ?: dat typt het kind in zijn klad (#14, 0.21.7)
TAAL = curses.KEY_F4  # Frans (#180): de vraag in het Frans of in het Nederlands (de schakelaar, ook de knop NL/FR)
NIET_GELEERD = curses.KEY_F5  # tijdens een vraag: "dit leerde ik nog niet in de klas" (terminal/nog_niet.py)
# toetsen die het klokvenster doorgeeft (terminal/venster.py)
VENSTER_TOETSEN = {"Enter": 10, "Escape": 27, "Left": curses.KEY_LEFT, "Right": curses.KEY_RIGHT,
                   "Up": curses.KEY_UP, "Down": curses.KEY_DOWN, "BackSpace": curses.KEY_BACKSPACE, "Tab": 9,
                   "F1": curses.KEY_F1, "F4": curses.KEY_F4, "F5": curses.KEY_F5, "F12": curses.KEY_F12}

# het numeriek klavier (#11) geeft soms een eigen toetscode in plaats van het teken:
# - Windows (PDCurses): vaste codes voor / * - + . en Enter (ncurses gebruikt die codes niet);
# - Linux/macOS (ncurses), als de terminal het klavier in "toepassingsmodus" zet: extra toetsen met een naam
#   (kpADD …) en een code boven KEY_MAX die per terminal verschilt; daarom op naam.
KLAVIER_PDCURSES = {getattr(curses, naam, code): teken for naam, code, teken in (
    ("PADSLASH", 458, ord("/")), ("PADENTER", 459, 10), ("CTL_PADENTER", 460, 10), ("ALT_PADENTER", 461, 10),
    ("PADSTOP", 462, ord(".")), ("PADSTAR", 463, ord("*")), ("PADMINUS", 464, ord("-")), ("PADPLUS", 465, ord("+")))}
KLAVIER = KLAVIER_PDCURSES if sys.platform == "win32" else {}
KLAVIER_NAMEN = {"kpADD": ord("+"), "kpSUB": ord("-"), "kpMUL": ord("*"), "kpDIV": ord("/"), "kpDOT": ord("."),
                 "kpCMA": ord(","), "kpZRO": ord("0")}


def vertaal_klavier(k):
    """Een toets van het numeriek klavier als het gewone teken (of Enter); elke andere toets ongewijzigd."""
    if not isinstance(k, int):
        return k
    if k in KLAVIER:
        return KLAVIER[k]
    if k > curses.KEY_MAX:
        try:
            return KLAVIER_NAMEN.get(curses.keyname(k).decode("ascii", "replace"), k)
        except (ValueError, curses.error, AttributeError):
            return k
    return k

WIEL_OP = getattr(curses, "BUTTON4_PRESSED", 0x10000)
WIEL_NEER = getattr(curses, "BUTTON5_PRESSED", 0x200000)
KLIK = curses.BUTTON1_PRESSED | curses.BUTTON1_CLICKED


def is_functietoets(k):
    """Een curses-toetscode (pijltje, F1, KEY_RESIZE …), geen getypt teken."""
    return isinstance(k, int) and curses.KEY_MIN <= k <= curses.KEY_MAX


def teken_van(k):
    """Het getypte teken bij een toets, of None (functietoets, Enter, klik …).

    Tekens met een code in het bereik van de curses-toetscodes (bv. œ, ą) komen van toets() als ("teken", ch),
    zodat ze nooit met een pijltje verward worden (chr(KEY_LEFT) is 'Ą')."""
    if isinstance(k, tuple) and len(k) == 2 and k[0] == "teken":
        return k[1]
    if isinstance(k, int) and 32 <= k < 0x110000 and k != 127 and not is_functietoets(k):
        return chr(k)
    return None


class TerugNaar(Exception):
    """Klik op de broodkruimel: ga terug naar het scherm op dit niveau (0 = hoofdmenu)."""

    def __init__(self, niveau):
        super().__init__(niveau)
        self.niveau = niveau


class Vergrendeld(Exception):
    """Te lang niets gedaan in een beveiligd deel (bv. het ouderdeel)."""


class TijdOp(Exception):
    """De wekker loopt af (Scherm.met_wekker): de tijd in de winkel en de kast is op voor vandaag."""


@dataclass
class Bewaker:
    """Een oefenscherm met iets dat nog niet nagekeken is (zie Scherm.bewaak)."""
    actief: object        # () -> bool: is er nu iets te verliezen?
    ses: object           # de Sessie (de tijd in het kader telt niet mee), of None
    ronde: bool           # snelrekenen: "deze ronde" in plaats van "deze vraag"
    pauze: object         # (seconden) -> None, bv. de klok van snelrekenen stilzetten, of None
    klok: object          # waarmee de tijd in het kader gemeten wordt
    diepte: int           # Esc hoort alleen op deze diepte bij de bewaker
    tekst: object = None  # () -> (vraag, uitleg) in het kader, of None = de gewone tekst


def deelscherm(f):
    """Een scherm bovenop een ander (menu, lezer, invoer, kader): zijn Esc is van hemzelf, niet van de bewaker van
    het oefenscherm eronder (bv. Esc in de spiekbrief vanuit een vraag = terug naar de vraag)."""
    @functools.wraps(f)
    def binnen(self, *args, **kwargs):
        self._diepte += 1
        try:
            return f(self, *args, **kwargs)
        finally:
            self._diepte -= 1
    return binnen


class Scherm:
    def __init__(self, win, inst, kleuren=True):
        self.win = win
        self.inst = inst
        self.kleuren = kleuren
        self.zones = Klikzones()
        if getattr(win, "nep", False):  # tests: klikken op de zone van een actie (NepScherm, ("klik_op", actie))
            win.zones = self.zones
        self.kruimel = []
        self.kader = None      # het vak rond het werk (nieuw), of None: het scherm heeft eigen vakken
        self.status = ""       # rechts in de titelbalk
        self.status_kort = ""  # als er weinig plaats is
        self.opslag = None     # App: de databank, om eerlijk te zijn als bewaren niet lukt (eerlijk, en rechts in de titelbalk)
        self.slot = None       # seconden zonder toets waarna Vergrendeld volgt (None = nooit)
        self.wekker = None     # een deel met een tijdslimiet (met_wekker): kern/winkeltijd.Winkeltijd, of None
        self.klokvenster = None  # terminal/venster.Klokvenster, of None (dan tekent de terminal de klok)
        self._laatste_toets = time.monotonic()
        self._bewakers = []    # Scherm.bewaak: de oefenschermen die nu lopen
        self._diepte = 0       # hoeveel deelschermen (menu, lezer …) er nu open zijn
        self._in_kader = False
        self.melder = None     # F12 (overal): melder(scherm_regels, kruimel, scherm_beeld) opent het berichtvak (App.melden)
        self._meldt = False
        self.in_toets = False  # een kind maakt een toets (terminal/toetsoefenaar.py)
        self.bij_toets = None  # bij elke toets of klik van het kind (App: het gebruikslog)
        self.melden_extra = None  # een oefening zet hier wat bij de vraag hoort (onderwerp, vraag …): een functie
        try:
            win.keypad(True)
        except (curses.error, AttributeError):
            pass
        self.pas_toe()

    def pas_toe(self):
        """(Opnieuw) het thema, de ASCII-terugval en de muis instellen volgens de instellingen."""
        self.ascii = tekens.ascii_nodig() if self.inst.ascii is None else self.inst.ascii
        self.c = thema.maak(self.inst.thema, self.kleuren)
        try:
            self.win.bkgd(" ", self.c[""])  # de eigen achtergrond, ook waar niets staat (thema.py)
        except (curses.error, AttributeError):
            pass
        self.muis = False
        self.windows = sys.platform == "win32" and not getattr(self.win, "nep", False)   # een test ziet overal hetzelfde beeld
        if getattr(self.win, "nep", False):
            self.muis = self.inst.muis
            return
        SP.ZONDER_TEKENS = self.ascii   # ASCII: geen keuze tussen ruïne en ruine (zou er hetzelfde uitzien)
        try:
            if self.inst.muis:
                curses.mousemask(curses.ALL_MOUSE_EVENTS)
                curses.mouseinterval(0)
                self.muis = True
            else:
                curses.mousemask(0)
        except (curses.error, AttributeError):
            self.muis = False

    # ---- tekenen ---------------------------------------------------------

    def maat(self):
        return self.win.getmaxyx()

    def put(self, y, x, s, rol=""):
        attr = self.c.get(rol, 0) if isinstance(rol, str) else rol
        h, w = self.win.getmaxyx()
        if y < 0 or y >= h or x < 0 or x >= w:
            return
        if self.ascii and not s.isascii():
            s = tekens.oe_uitschrijven(s)   # #177: soeur, niet sour (vóór het afknippen aan de rand)
        s = s[:max(0, w - x - (1 if y == h - 1 else 0))]
        for i, stuk, op in tekens.stukken(s):  # een gemarkeerd teken (tekens.markeer): omgekeerd
            stuk = tekens.naar_ascii(stuk) if self.ascii else tekens.voor_windows(stuk) if self.windows else stuk
            try:
                self.win.addstr(y, x + i, stuk,
                                attr ^ curses.A_REVERSE if op else attr)
            except curses.error:
                pass

    def cursor(self, aan, y=None, x=None):
        try:
            curses.curs_set(1 if aan else 0)
        except curses.error:
            pass
        if aan and y is not None:
            try:
                self.win.move(y, x)
            except curses.error:
                pass

    def nieuw(self, kruimel, knoppen=(), kader=True):
        """Leeg scherm met titelbalk (broodkruimel, klikbaar) en een voetbalk met knoppen. kader = een vak rond het
        werk, met de naam van het scherm in de rand (#95); de tekst staat in de rijen 2 tot h - 3. Een scherm met eigen
        vakken (een oefening, het titelscherm) zet het uit."""
        self.win.erase()
        if self.kleuren:
            thema.nieuw_beeld()
        if self.klokvenster:
            self.klokvenster.nieuw_beeld()
        self.zones.wis()
        h, w = self.win.getmaxyx()
        self.put(0, 0, " " * w, "titel")
        delen = [kruimel] if isinstance(kruimel, str) else list(kruimel)
        self.kruimel = list(delen)  # waar we zijn (voor het foutenlogboek)
        # te lang? kort de middelste stukken in (het eerste en het laatste blijven volledig)
        while sum(len(d) for d in delen) + 3 * (len(delen) - 1) + 2 > w and len(delen) > 2:
            midden = max(range(1, len(delen) - 1), key=lambda i: len(delen[i]))
            if len(delen[midden]) <= 4:
                break
            delen[midden] = delen[midden][:3] + "…"
        x = 1
        for i, deel in enumerate(delen):
            if i:
                self.put(0, x, " › ", "titel")
                x += 3
            self.put(0, x, deel, "titel")
            if i < len(delen) - 1:
                self.zones.voeg(0, x, 1, len(deel), ("kruimel", i))
            x += len(deel)
        self._wekkertekst = self.wekker.tekst() if self.wekker else ""
        kwijt = self._kwijt()
        for status in (f"{kwijt} · {self._wekkertekst}" if kwijt else self._wekkertekst, self._wekkertekst) if self.wekker else \
                (kwijt,) if kwijt else (self.status, self.status_kort):
            if status and x + 3 + len(status) < w:
                self.put(0, w - len(status) - 1, status, "titel")
                break
        self.kader = Rechthoek(1, 0, h - 2, w) if kader else None
        if getattr(self.win, "nep", False):
            self.win.kader = self.kader   # tests: niets mag door de rand schrijven (NepScherm)
        if kader:
            vak.teken(self, 1, 0, h - 2, w, delen[-1] if len(delen) > 1 else "")
        self.voet(knoppen)

    def _kwijt(self):
        return W.NIET_BEWAARD_KORT if self.opslag and not self.opslag.bewaart else ""

    def meld_niet_bewaard(self):
        """De waarschuwing rechtsboven, voor een scherm dat over de titelbalk tekent (het titelscherm)."""
        if kwijt := self._kwijt():
            self.put(0, self.win.getmaxyx()[1] - len(kwijt) - 2, f" {kwijt} ", "titel")

    def in_de_rand(self, tekst, rol="accent", boven=False, links=False):
        """Een korte tekst in de rand van het kader: hoe er meer is (▲ ▼), of een melding."""
        r = self.kader
        x = r.x + 2 if links else r.rechts - 6 - len(tekst)
        vak.label(self, r.y if boven else r.onder - 1, x, tekst, rol)

    def voet(self, knoppen):
        """knoppen = [(toets, uitleg, actie)]; elke knop is klikbaar en doet hetzelfde als de toets."""
        h, w = self.win.getmaxyx()
        self.put(h - 1, 0, " " * w, "voet")
        def breed(knop):
            return len(knop[0]) + 2 + (1 + len(knop[1]) if knop[1] else 0)
        weg = [k for k in knoppen if k[0] == "Esc"]  # Esc staat altijd als laatste, en valt nooit weg
        grens, x, past = w - 1 - sum(breed(k) + 2 for k in weg), 1, []
        for knop in knoppen:
            if knop not in weg:
                if x + breed(knop) > grens:
                    break
                past.append(knop)
                x += breed(knop) + 2
        x = 1
        for knop in past + weg:
            (label, uitleg, actie), breedte = knop, breed(knop)
            stuk = f"[{label}]"
            self.put(h - 1, x, stuk, "knop")
            if uitleg:
                self.put(h - 1, x + len(stuk), " " + uitleg, "voet")
            if actie is not None:
                self.zones.voeg(h - 1, x, 1, breedte, actie)
            x += breedte + 2

    def tekstvak(self, y, x, tekst, breedte, rol, actie=None):
        self.put(y, x, " " * (breedte + 2), rol)
        self.put(y, x + 1, tekst, rol)
        if actie is not None:
            self.zones.voeg(y, x, 1, breedte + 2, actie)

    # ---- invoer ----------------------------------------------------------

    @contextlib.contextmanager
    def bewaak(self, actief, ses=None, ronde=False, pauze=None, klok=time.monotonic, tekst=None):
        """Zolang een oefenscherm loopt (#33): weggaan vraagt eerst "Wil je stoppen?" (Nee gekozen) als actief()
        waar is, d.w.z. als er iets nog niet nagekeken is. Dat geldt voor een klik op de broodkruimel (ook vanuit een
        deelscherm, bv. de spiekbrief in een vraag) en voor Esc in het oefenscherm zelf. Nee: toets() geeft
        KEY_RESIZE (opnieuw tekenen, alles blijft staan); Ja: TerugNaar of ESC, zoals zonder bewaker.
        De tijd in het kader telt niet mee (Sessie.pauze, en pauze(seconden) voor een eigen klok).
        tekst() = wat er in het kader staat (vraag, uitleg), bv. voor een reeks die op het kind wacht."""
        self._bewakers.append(Bewaker(actief, ses, ronde, pauze, klok, self._diepte, tekst))
        try:
            yield
        finally:
            self._bewakers.pop()

    @contextlib.contextmanager
    def met_wekker(self, wekker):
        """Een deel met een tijdslimiet: de titelbalk toont wat er nog is, en is de tijd op, dan geeft toets() TijdOp.
        Elke minuut en bij het weggaan wordt de tijd bewaard."""
        self.wekker = wekker
        try:
            yield
        finally:
            self.wekker = None
            wekker.bewaar()

    @contextlib.contextmanager
    def wekker_stil(self):
        """Wat hierbinnen gebeurt, telt niet mee en wordt niet afgebroken (een aankoop, het berichtvak)."""
        wekker, self.wekker = self.wekker, None
        begin = time.monotonic()
        try:
            yield
        finally:
            self.wekker = wekker
            if wekker:
                wekker.sla_over(time.monotonic() - begin)

    def scherm_regels(self):
        """Wat er nu op het scherm staat, regel per regel (voor de context van een melding)."""
        h, w = self.win.getmaxyx()
        regels = []
        for y in range(h):
            try:
                bytes_ = self.win.instr(y, 0, 4 * w)   # curses telt bytes, en een teken kan er 4 hebben (│ heeft er 3)
                regels.append(bytes_.decode("utf-8", errors="replace").rstrip())
            except (curses.error, AttributeError, TypeError, ValueError):
                regels.append("")
        return regels

    def scherm_beeld(self, regels):
        """De regels van scherm_regels() met hun kleuren: per regel de stukken [tekst, tekstkleur, achtergrond, vlaggen]
        (papier/schermbeeld.py). Alleen wat het programma zelf tekende, nooit iets anders van de computer. [] als het niet kan."""
        vlaggen = ((curses.A_BOLD, 1), (curses.A_DIM, 2), (curses.A_UNDERLINE, 4), (curses.A_REVERSE, 8))
        kleuren = {}
        try:
            beeld = []
            for y, regel in enumerate(regels):
                rij = []
                for x, teken in enumerate(regel.ljust(self.win.getmaxyx()[1])):
                    a = self.win.inch(y, x)
                    paar = curses.pair_number(a) if self.kleuren else 0
                    if paar not in kleuren:
                        kleuren[paar] = curses.pair_content(paar) if paar else (-1, -1)
                    stijl = [*kleuren[paar], sum(v for b, v in vlaggen if a & b)]
                    if rij and rij[-1][1:] == stijl:
                        rij[-1][0] += teken
                    else:
                        rij.append([teken, *stijl])
                beeld.append(rij)
            return beeld
        except (curses.error, AttributeError):   # het nepscherm van de tests, een terminal zonder kleuren
            return []

    def _melden(self):
        """F12: het berichtvak (App.melden). De tijd van de vraag loopt niet door, behalve in een toets (in_toets: anders is
        het een gratis pauze); nooit een crash."""
        regels, kruimel = self.scherm_regels(), list(self.kruimel)
        beeld = self.scherm_beeld(regels)
        self._meldt = True
        begin = time.monotonic()
        try:
            with contextlib.nullcontext() if self.in_toets else self.wekker_stil():
                self.melder(regels, kruimel, beeld)
        except (TerugNaar, Vergrendeld, TijdOp):
            raise
        except Exception as e:  # noqa: BLE001 (melden mag een oefening nooit stoppen)
            foutlog.schrijf("Melden", e)
        finally:
            self._meldt = False
            duur = 0 if self.in_toets else time.monotonic() - begin
            for b in self._bewakers:
                if b.ses is not None:
                    b.ses.pauze(duur)
                if b.pauze:
                    b.pauze(duur)

    def _wil_weg(self, esc):
        """True = weg (zonder vraag, of Ja in het kader), False = Nee: blijven."""
        if not self._bewakers or self._in_kader:
            return True
        b = self._bewakers[-1]
        if (esc and self._diepte != b.diepte) or not b.actief():
            return True
        self._in_kader = True
        begin = b.klok()
        try:
            if b.ronde:
                return self.bevestig("Wil je stoppen met deze ronde?", "De klok staat stil tot je kiest.")
            if b.tekst:
                return self.bevestig(*b.tekst())
            return self.bevestig("Wil je stoppen met deze vraag?", "Ze is nog niet nagekeken.")
        finally:
            self._in_kader = False
            duur = b.klok() - begin
            if b.ses is not None:
                b.ses.pauze(duur)
            if b.pauze:
                b.pauze(duur)

    def toets(self, wacht_ms=None):
        """Wacht op een toets of klik (met wacht_ms: hoogstens zo lang, en dan NIETS).

        Geeft een getal (toetscode; letters als ord(teken)) of een tuple-actie van een klikzone,
        bv. ("kies", 2) of ("scroll", 1). Een klik op de broodkruimel geeft TerugNaar. Met een bewaker (bewaak)
        vragen de broodkruimel en Esc eerst of het kind echt wil stoppen.
        """
        k = self._toets(wacht_ms)
        if k not in (NIETS, curses.KEY_RESIZE):
            if self.bij_toets:
                self.bij_toets()
            if self.opslag:
                self.opslag.net_mislukt = False
        if isinstance(k, tuple) and k and k[0] == "kruimel":
            if not self._wil_weg(esc=False):
                return curses.KEY_RESIZE
            raise TerugNaar(k[1])
        if k == ESC and not self._wil_weg(esc=True):
            return curses.KEY_RESIZE
        return k

    def _toets(self, wacht_ms=None):
        self.win.refresh()
        self._kijk_wekker()
        venster = self.klokvenster
        if venster:
            venster.beeld_klaar()
        self._laatste_toets = time.monotonic()
        tik = 100 if venster else None  # met een klokvenster: kort wachten en dan het venster nakijken
        wacht = [w for w in (wacht_ms, tik) if w]
        try:
            self.win.timeout(min(wacht) if wacht else 1000 if self.slot or self.wekker else -1)
        except (curses.error, AttributeError):
            pass
        stap = (tik or wacht_ms or 1000) / 1000
        wachtbeurten = 0
        while True:
            k = self._van_venster(venster.volgende()) if venster else None
            if k is not None:
                if isinstance(k, str):  # een getypt teken in het klokvenster: zoals hieronder
                    return ("teken", k) if is_functietoets(ord(k)) else ord(k)
                return k
            try:
                k = self.win.get_wch()
            except curses.error:  # geen toets binnen de tijd
                wachtbeurten += 1
                stil = max(time.monotonic() - self._laatste_toets, wachtbeurten * stap)
                if wacht_ms and (not tik or stil * 1000 >= wacht_ms):
                    return NIETS
                if self.slot and stil >= self.slot:
                    raise Vergrendeld()
                self._kijk_wekker()
                if self.wekker and self.wekker.tekst() != self._wekkertekst:  # een minuut verder
                    self.wekker.bewaar()
                    return curses.KEY_RESIZE  # opnieuw tekenen
                continue
            k = vertaal_klavier(k)
            if k == MELDEN and self.melder and not self._meldt:
                self._melden()
                return curses.KEY_RESIZE  # opnieuw tekenen: de oefening staat er weer zoals ze was
            if k == curses.KEY_F2 and venster and venster.getekend:  # de klok in de terminal of terug in het venster
                venster.wissel()
                return curses.KEY_RESIZE  # opnieuw tekenen
            if isinstance(k, str):
                if len(k) != 1:
                    k = NIETS
                elif is_functietoets(ord(k)):
                    return ("teken", k)  # een echt teken dat toevallig dezelfde code heeft als een toets
                else:
                    k = ord(k)
            if k == curses.KEY_RESIZE:
                if sys.platform == "win32" and hasattr(curses, "resize_term"):
                    try:
                        curses.resize_term(0, 0)
                    except curses.error:
                        pass
                return k
            if k == curses.KEY_MOUSE:
                actie = self._muis()
                if actie is None:
                    continue
                if actie == ("klokvenster",):
                    if venster:
                        venster.wissel()
                    return curses.KEY_RESIZE
                return actie
            return k

    def _kijk_wekker(self):
        if self.wekker:
            self.wekker.tik()
            if self.wekker.op:
                raise TijdOp()

    @staticmethod
    def _van_venster(b):
        """Een bericht uit het klokvenster als toets: een code, een getypt teken (str), ("wijzer", dx, dy) of
        KEY_RESIZE (opnieuw tekenen, bv. toen het kind het venster sloot)."""
        if not b:
            return None
        if "toets" in b:
            t = b["toets"]
            if t in VENSTER_TOETSEN:
                return VENSTER_TOETSEN[t]
            return t if isinstance(t, str) and len(t) == 1 else None
        if "klik" in b:
            try:
                dx, dy = (float(x) for x in b["klik"])
            except (TypeError, ValueError):
                return None
            return ("wijzer", dx, dy)
        if b.get("dicht"):
            return curses.KEY_RESIZE
        return None

    def _muis(self):
        try:
            getmouse = getattr(self.win, "getmouse", None) or curses.getmouse
            _, x, y, _, knop = getmouse()
        except curses.error:
            return None
        if knop & WIEL_OP:
            return ("scroll", -1)
        if knop & WIEL_NEER:
            return ("scroll", 1)
        if knop & KLIK:
            return self.zones.zoek(y, x)
        return None

    @staticmethod
    def bewerk(buf, k, max_lengte=14, extra=""):
        """Typen in een antwoordvak. Geeft de nieuwe tekst terug. extra = tekens die dit vak ook neemt (een
        apostrof bij Spelling: auto's)."""
        if k in BACKSPACE:
            return buf[:-1]
        ch = teken_van(k)
        if ch is not None and len(buf) < max_lengte and (ch.isalnum() or ch in ",. -−/<>=%€:" + extra):
            return buf + ch
        return buf

    # ---- algemene schermen -----------------------------------------------

    def te_klein(self):
        h, w = self.win.getmaxyx()
        if schermmaat.is_genoeg(w, h):
            return False
        self.cursor(False)
        self.win.erase()
        self.zones.wis()
        for y, (tekst, rol) in enumerate(schermmaat.te_klein(w, h)):
            self.put(y, 0, tekst, rol)
        self.toets()
        return True

    def pauze(self, ms):
        """Even wachten (voor een korte animatie). Doet niets in tests."""
        if getattr(self.win, "nep", False):
            return
        self.win.refresh()
        try:
            curses.napms(ms)
        except curses.error:
            pass

    @deelscherm
    def menu(self, kruimel, vraag, opties, info=(), onder="", start=0, extra=None, toetsen=None, uitleg_tot=None,
             koppen=None, grijs=None, esc="terug", letters=None, snel=None, doe=None):
        """Keuzemenu. opties = [(label, uitleg)]. Geeft de index terug, of None bij Esc/terug.
        uitleg_tot = de kolom waar de uitleg moet stoppen (bv. vóór de avatar); te lang = ingekort met '…'.
        koppen = {index: "VAKKEN"}: een kopje vóór die keuze ("" = alleen een lege regel), zoals in een spel.
        grijs = {index: melding}: een keuze die je ziet maar niet kan kiezen (↑↓ slaan ze over; het cijfer of een
        klik toont de melding, bv. "Taal komt binnenkort."). esc = wat er bij [Esc] in de voetregel staat.
        letters = {"b": "badges"}: een extra toets voor het hele menu, ook in de voetregel; geeft de letter terug.
        snel = {"w": 0}: een letter die hetzelfde doet als die keuze. doe = (knop in de voetregel, {toets of actie: functie}):
        de functie wordt opgeroepen en het menu blijft staan (bv. ←→ = een ander gezichtje).

        toetsen (de aanroeper bepaalt ze per keuze): [[("Enter", uitleg), ("v", uitleg), …], …], de eerste is
        altijd Enter. Dan is de terugwaarde (index, toets): "Enter" bij Enter, een cijfer of een klik op de keuze,
        anders de kleine letter (ook met Shift). Een letter die niet bij de gemarkeerde keuze hoort, doet niets.
        De voetregel toont de toetsen van de gemarkeerde keuze; elke knop is klikbaar."""
        koppen, grijs = koppen or {}, grijs or {}
        sel = start
        while sel in grijs and len(grijs) < len(opties):
            sel = (sel + 1) % len(opties)
        breed = max(len(o[0]) for o in opties)
        letters = {ord(x): (x, uitleg) for x, uitleg in (letters or {}).items()}
        knoppen = [("↑↓", "kiezen", None), ("Enter", "ok", ENTER_TOETS),
                   *((x.upper(), uitleg, k) for k, (x, uitleg) in letters.items()), *([doe[0]] if doe else []), ("Esc", esc, ESC)]
        melding = ""

        def gekozen(i, toets="Enter"):
            return i if toetsen is None else (i, toets)

        def stap_naar(i, richting):
            for _ in range(len(opties)):
                i = (i + richting) % len(opties)
                if i not in grijs:
                    return i
            return i

        while True:
            if self.te_klein():
                continue
            self.cursor(False)
            if toetsen is not None:
                knoppen = [("Enter", uitleg, ENTER_TOETS) if t == "Enter" else (t.upper(), uitleg, ord(t))
                           for t, uitleg in toetsen[sel]] + [("Esc", esc, ESC)]
            self.nieuw(kruimel, knoppen)
            h, w = self.win.getmaxyx()
            self.put(3, 4, vraag, "bold")
            regels = list(info)
            if koppen:  # groepen: elke keuze één rij, een kopje (en een lege regel als er plaats is)
                nodig = 5 + len(opties) + sum(1 for t in koppen.values() if t) + len([i for i in koppen if i])
                rest = len(regels) + 1 if regels else 0
                ruim = nodig + rest <= h - 3  # anders zonder lege regels
                stap = 2 if nodig + rest + len(opties) <= h - 3 else 1  # een groot venster: om de andere rij
                lucht = nodig + rest + (len(opties) if stap == 2 else 0) < h - 3   # ook een lege rij boven het eerste kopje
                rijen, y = [], 6 if lucht else 5
                for i in range(len(opties)):
                    if i in koppen:
                        y += 1 if ruim and i and stap == 1 else 0
                        if koppen[i]:
                            self.put(y, 4, koppen[i], "accent")
                            y += 1
                    rijen.append(y)
                    y += stap
                info_y = y + (1 if ruim else 0)
            else:
                stap = 2 if 5 + 2 * len(opties) < h - 4 else 1
                rijen = [5 + stap * i for i in range(len(opties))]
                info_y = 6 + stap * len(opties)
            for i, (label, uitleg) in enumerate(opties):
                y = rijen[i]
                tekst = f" {(i + 1) % 10}. {label.ljust(breed)} "  # de 10de keuze heeft toets 0
                self.put(y, 6, tekst, "cursor" if i == sel else "dim" if i in grijs else "")
                if uitleg:
                    uitleg = leesbaar(uitleg)   # ASCII: ma sœur als ma soeur (#177)
                    ruimte = (uitleg_tot or w - 4) - 8 - len(tekst)
                    if len(uitleg) > ruimte > 1:
                        uitleg = uitleg[:ruimte - 1].rstrip(" ,·") + "…"
                    self.put(y, 8 + len(tekst), uitleg, "dim")
                self.zones.voeg(y, 4, 1, w - 6, ("kies", i))
            for j, regel in enumerate(regels):
                self.put(info_y + j, 4, regel, "info")
            if melding:  # een grijze keuze gekozen: onderaan, zodat het menu niet verspringt
                self.put(h - 3, 4, melding, "info")
            elif onder:
                self.put(h - 3, 4, onder, "dim")
            if extra:
                extra()
            k = self.toets()
            melding = ""
            if doe and k in doe[1]:
                doe[1][k]()
                continue
            if snel and (teken_van(k) or "").lower() in snel:
                return gekozen(snel[teken_van(k).lower()])
            if isinstance(k, tuple):
                if k[0] == "kies" and k[1] in grijs:
                    melding = grijs[k[1]]
                elif k[0] == "kies":
                    return gekozen(k[1])
                elif k[0] == "scroll":
                    sel = stap_naar(sel, k[1])
                continue
            if letters and k | 32 in letters:   # ook met Shift
                return letters[k | 32][0]
            if k in (curses.KEY_UP, ord("k")):
                sel = stap_naar(sel, -1)
            elif k in (curses.KEY_DOWN, ord("j"), 9):
                sel = stap_naar(sel, 1)
            elif isinstance(k, int) and ord("0") <= k <= ord("9") and (k - ord("1")) % 10 in grijs:
                melding = grijs[(k - ord("1")) % 10]
            elif ord("1") <= k < ord("1") + min(len(opties), 9):
                return gekozen(k - ord("1"))
            elif k == ord("0") and len(opties) >= 10:
                return gekozen(9)
            elif k in ENTER:
                return gekozen(sel)
            elif k in (ESC, ord("q")):
                return None
            elif toetsen is not None and (teken_van(k) or "").lower() in {t for t, _ in toetsen[sel][1:]}:
                return gekozen(sel, teken_van(k).lower())

    @deelscherm
    def afvink(self, kruimel, vraag, items, aan, koppen=None, ok="starten", leeg="Kies minstens één.", groep=""):
        """Een afvinklijst. items = [(id, label, uitleg)], aan = de ids die aan staan, koppen = {index: "WISKUNDE"}.
        Spatie, x of een klik = aan/uit, A = alles aan (of alles uit als alles al aan stond), Enter = ok.
        Geeft de aangevinkte ids (in de volgorde van items), of None bij Esc. Niets aanvinken kan niet (dan de melding
        leeg), behalve met leeg=None. groep = de naam van de knop D: alles onder dit kopje aan of uit (ook met een klik op het kopje).
        Een lange lijst (Gemengd oefenen met drie vakken) scrolt mee met de gekozen regel, met ▲/▼ als er meer is."""
        koppen = koppen or {}
        aan = {i for i, _, _ in items if i in set(aan)}
        sel, melding, top = 0, "", 0
        breed = max(len(label) for _, label, _ in items)
        knoppen = [("Spatie", "aan/uit", ord(" ")), *([("D", groep, ord("d"))] if groep else []), ("A", "alles", ord("a")),
                   ("Enter", ok, ENTER_TOETS), ("Esc", "terug", ESC)]
        kop_van, kop = [], 0    # bij elk item: waar zijn kopje begint
        for i in range(len(items)):
            kop = i if i in koppen else kop
            kop_van.append(kop)

        def met_groep(i):
            """aan, met alles onder het kopje van item i erbij; stond dat al allemaal aan, dan eraf."""
            onder = {id_ for (id_, _, _), van in zip(items, kop_van) if van == kop_van[i]}
            return aan - onder if onder <= aan else aan | onder

        rijen = []  # elke regel van de lijst: ("kop", tekst), ("leeg", None) of ("item", index)
        for i in range(len(items)):
            if i in koppen:
                rijen += ([("leeg", None)] if i else []) + [("kop", i)]
            rijen.append(("item", i))
        rij_van = {i: r for r, (soort, i) in enumerate(rijen) if soort == "item"}
        while True:
            if self.te_klein():
                continue
            self.cursor(False)
            self.nieuw(kruimel, knoppen)
            h, w = self.win.getmaxyx()
            self.put(3, 4, vraag, "bold")
            zicht = max(1, h - 7)  # regels 5 … h-3; de melding, ▲ en ▼ staan in de rand
            r = rij_van[sel]
            if r < top:
                top = r - 1 if r and rijen[r - 1][0] == "kop" else r  # naar boven: het kopje mee in beeld
            elif r >= top + zicht:
                top = r - zicht + 1
            top = max(0, min(top, len(rijen) - zicht))
            for y, (soort, waarde) in enumerate(rijen[top:top + zicht], start=5):
                if soort == "kop":
                    self.put(y, 4, koppen[waarde], "accent")
                    if groep:
                        self.zones.voeg(y, 4, 1, w - 6, ("groep", waarde))
                elif soort == "item":
                    id_, label, uitleg = items[waarde]
                    vak = "[x]" if id_ in aan else "[ ]"
                    tekst = f" {vak} {label.ljust(breed)} "
                    self.put(y, 6, tekst, "cursor" if waarde == sel else "")
                    if uitleg:
                        self.put(y, 8 + len(tekst), uitleg[:max(0, w - 10 - len(tekst))], "dim")
                    self.zones.voeg(y, 4, 1, w - 6, ("vink", waarde))
            if top > 0:
                self.in_de_rand("▲ meer", boven=True)
            if top + zicht < len(rijen):
                self.in_de_rand("▼ meer")
            if melding:
                self.in_de_rand(melding, "fout", links=True)
            k = self.toets()
            melding = ""
            if isinstance(k, tuple):
                if k[0] == "vink":
                    sel = k[1]
                    aan ^= {items[sel][0]}
                elif k[0] == "groep":
                    sel = k[1]
                    aan = met_groep(sel)
                elif k[0] == "scroll":
                    sel = (sel + k[1]) % len(items)
                continue
            if k in (curses.KEY_UP, ord("k")):
                sel = (sel - 1) % len(items)
            elif k in (curses.KEY_DOWN, ord("j"), 9):
                sel = (sel + 1) % len(items)
            elif k in (ord(" "), ord("x"), ord("X")):
                aan ^= {items[sel][0]}
            elif groep and k in (ord("d"), ord("D")):
                aan = met_groep(sel)
            elif k in (ord("a"), ord("A")):
                alle = {i for i, _, _ in items}
                aan = set() if aan == alle else alle
            elif k in ENTER:
                if aan or leeg is None:
                    return [i for i, _, _ in items if i in aan]
                melding = leeg
            elif k in (ESC, ord("q")):
                return None

    def eerlijk(self, regels):
        """Lukte het bewaren net niet, dan geen "✔ … is bewaard" (de eerste regel), en geen beloning ("★ Je verdiende …")."""
        if not self.opslag or self.opslag.bewaart and not self.opslag.net_mislukt:
            return regels
        if self.opslag.net_mislukt and next((t for t, _ in regels if t.strip()), "").startswith("✔"):
            return [(t, "" if i else "fout") for i, t in enumerate(W.NIET_BEWAARD)]
        over = [r for r in regels if not r[0].startswith("★")]
        return over if len(over) == len(regels) else [(W.PUNTEN_KWIJT, "fout"), ("", ""), *over]

    def niet_bewaard(self, kruimel):
        self.lezer(kruimel, [(t, "" if i else "fout") for i, t in enumerate(W.NIET_BEWAARD)], [("Enter", "ok", ("ok",))],
                   {k: None for k in (*ENTER, ESC, ("ok",))})

    @deelscherm
    def lezer(self, kruimel, regels, knoppen, toetsen, begin=None):
        """Lezen op pagina's (kern/bladeren.py): PgDn, PgUp, ↑↓, spatie, het wieltje of een klik op ◀ ▶.
        regels = [(tekst, rol)]; toetsen = {toets of actie: terugwaarde}; begin = de tekst van een regel (bv. een
        kopje): de pagina met die regel gaat eerst open, met ▸ ernaast. Een lijst om iets in op te zoeken: `lijst_lezer`."""
        regels = self.eerlijk(regels)
        van = None  # de regel waar de pagina begint
        x = 6 if begin else 4   # met een begin: plaats voor ▸, zoals in het vak Leerstof
        stappen = {curses.KEY_UP: -1, curses.KEY_DOWN: 1, ord(" "): 1}
        while True:
            if self.te_klein():
                continue
            self.cursor(False)
            h, w = self.win.getmaxyx()
            lijnen, vervolg = self._gebroken(regels, w - 4 - x)
            bladen = BL.paginas([BL.is_leeg(x) for x in lijnen], h - 4, BL.knippen(lijnen, vervolg))
            if van is None:
                van = next((i for i, (t, _) in enumerate(lijnen) if begin and t.strip() == begin), 0)
            nr = BL.pagina_van(bladen, van)
            self.nieuw(kruimel, knoppen)
            y = self.eerste_rij(len(lijnen) if len(bladen) == 1 else h)
            for i, (tekst, rol) in enumerate(lijnen[slice(*bladen[nr])]):
                self.put(y + i, x, tekst, rol)
                if begin and tekst.strip() == begin:  # hier staat wat bij de vraag past
                    self.put(y + i, 4, "▸", "accent")
            if len(bladen) > 1:
                vak.blad_rand(self, self.kader, "lezer", nr, len(bladen))
            k = self.toets()
            if k in toetsen:
                return toetsen[k]
            if isinstance(k, tuple) and k[0] == "blad":
                stap = k[2]
            else:
                stap = vak.blad_stap(k) or stappen.get(k, 0)
            nr = {curses.KEY_HOME: 0, curses.KEY_END: len(bladen) - 1}.get(k, nr + stap)
            if k != curses.KEY_RESIZE:
                van = bladen[max(0, min(len(bladen) - 1, nr))][0]

    def eerste_rij(self, aantal):
        """De rij waar de tekst van een scherm begint: na een lege rij onder de rand, zoals een menu, als dat past."""
        return 3 if aantal <= self.win.getmaxyx()[0] - 5 else 2

    @staticmethod
    def _gebroken(regels, breed):
        """De regels gebroken op breed (met dezelfde inspringing), en de nummers van de vervolgregels."""
        lijnen, vervolg = [], []
        for tekst, rol in regels:
            inspring = " " * (len(tekst) - len(tekst.lstrip()))
            stukken = breek(tekst, breed, inspring + "  ")  # een getal als 10 000 blijft heel
            vervolg += range(len(lijnen) + 1, len(lijnen) + len(stukken))
            lijnen += [(s, rol) for s in stukken]
        return lijnen, vervolg

    def lijst_lezer(self, kruimel, regels, knoppen, toetsen, klik=None):
        """Een lange lijst om iets in op te zoeken (ouder/leraar: rapport, gebruik, een antwoord): scrollen, regel per
        regel. regels en toetsen zoals bij `lezer`. klik = {regel: toets}: een klik op die regel doet hetzelfde als de toets."""
        regels, top = self.eerlijk(regels), 0
        while True:
            if self.te_klein():
                continue
            self.cursor(False)
            h, w = self.win.getmaxyx()
            lijnen, _ = self._gebroken(regels, w - 8)
            zicht = h - 4
            top = max(0, min(top, len(lijnen) - zicht))
            self.nieuw(kruimel, [("↑↓", "scrollen", None)] + list(knoppen))
            y = self.eerste_rij(len(lijnen))
            for i, (tekst, rol) in enumerate(lijnen[top:top + zicht]):
                stukken = rol if isinstance(rol, tuple) else ()  # ((plaats, lengte, rol), …): alleen dat stuk in een kleur
                self.put(y + i, 4, tekst, "" if stukken else rol)
                for plaats, lengte, kleur in stukken:
                    self.put(y + i, 4 + plaats, tekst[plaats:plaats + lengte], kleur)
                if klik and tekst in klik:
                    self.zones.voeg(y + i, 4, 1, len(tekst), klik[tekst])
            if top + zicht < len(lijnen):
                self.in_de_rand("▼ meer")
            k = self.toets()
            if k in toetsen:
                return toetsen[k]
            if isinstance(k, tuple):
                if k[0] == "scroll":
                    top += 3 * k[1]
                continue
            if k == curses.KEY_UP:
                top -= 1
            elif k == curses.KEY_DOWN:
                top += 1
            elif k == curses.KEY_PPAGE:
                top -= zicht - 1
            elif k in (curses.KEY_NPAGE, ord(" ")):
                top += zicht - 1
            elif k == curses.KEY_HOME:
                top = 0
            elif k == curses.KEY_END:
                top = len(lijnen)

    @deelscherm
    def bevestig(self, vraag, uitleg="", ja="Ja, stoppen", nee="Nee, verder"):
        """Een kader midden over het scherm met twee knoppen: [ja] links, [nee] rechts en al gekozen (#33).
        ← → (of Tab) kiest, Enter of spatie bevestigt, Esc = nee; een klik op een knop kiest die. True = ja.
        uitleg = een regel, of een lijst van regels (het kader groeit mee)."""
        uitleg = [uitleg] if isinstance(uitleg, str) else list(uitleg)
        extra = max(0, len(uitleg) - 1)
        sel = 1  # 0 = ja, 1 = nee
        knoppen = [f"[ {ja} ]", f"[ {nee} ]"]
        while True:
            h, w = self.win.getmaxyx()
            breed = max(len(vraag), *map(len, uitleg), len(knoppen[0]) + len(knoppen[1]) + 3) + 6
            y, x = max(1, h // 2 - 4 - extra), max(0, (w - breed) // 2)
            self.zones.wis()
            self.cursor(False)
            for i in range(1, 6 + extra):
                self.put(y + i, x, " " * breed)
            vak.teken(self, y, x, 7 + extra, breed, rand="accent")
            self.put(y + 1, x + 3, vraag, "bold")
            for i, regel in enumerate(uitleg):
                self.put(y + 2 + i, x + 3, regel, "dim")
            kx = x + (breed - len(knoppen[0]) - len(knoppen[1]) - 3) // 2
            for i, tekst in enumerate(knoppen):
                self.put(y + 4 + extra, kx, tekst, "cursor" if sel == i else "knop")
                self.zones.voeg(y + 4 + extra, kx, 1, len(tekst), ("bevestig", i == 0))
                kx += len(tekst) + 3
            self.voet([("←→", "kiezen", None), ("Enter", "ok", ENTER_TOETS), ("Esc", nee.split(",")[-1].strip(), ESC)])
            k = self.toets()
            if isinstance(k, tuple) and k[0] == "bevestig":
                return k[1]
            if k == curses.KEY_LEFT:
                sel = 0
            elif k == curses.KEY_RIGHT:
                sel = 1
            elif k in (9, curses.KEY_BTAB):
                sel = 1 - sel
            elif k in ENTER or k == ord(" "):
                return sel == 0
            elif k in (ESC, curses.KEY_RESIZE):
                return False

    @deelscherm
    def invoer(self, kruimel, vraag, start="", max_lengte=20, verborgen=False, uitleg=(), cijfers=False,
               vrij=False, breedte=None, volledig=None):
        """Eén regel tekst laten typen (bv. een naam of wachtwoord). Geeft de tekst of None bij Esc.

        verborgen = toon bolletjes in plaats van de tekens; cijfers = alleen cijfers (pincode);
        vrij = alle tekens (ook leestekens), bv. voor een opmerking; breedte = zo breed is het vak (standaard
        max_lengte): een langere tekst schuift, het einde blijft zichtbaar (bv. een licentiesleutel);
        volledig = een functie die zegt of deze tekst af is, voor iets langs dat je plakt: zolang ze False geeft en er meteen tekst volgt, was
        Enter een regeleinde in het geplakte stuk. Is ze af, dan valt de rest van het geplakte stuk weg.
        """
        buf, volgende = start, None
        breedte = breedte or max_lengte
        knoppen = [("Enter", "ok", ENTER_TOETS), ("Esc", "terug", ESC)]
        while True:
            if self.te_klein():
                continue
            self.nieuw(kruimel, knoppen)
            self.put(4, 4, vraag, "bold")
            zicht = ("•" * len(buf) if verborgen else buf)[-breedte:]
            self.tekstvak(6, 4, zicht, breedte, "veld")
            for i, regel in enumerate(uitleg):
                self.put(8 + i, 4, regel, "dim")
            self.cursor(True, 6, 5 + len(zicht))
            k, volgende = self.toets() if volgende is None else volgende, None
            if k == ESC:
                self.cursor(False)
                return None
            if k in ENTER and buf and volledig and not volledig(buf):
                volgende = self.toets(PLAKTIJD)
                if volgende in ENTER or teken_van(volgende) is not None:
                    continue
            if k in ENTER:
                if volledig:
                    with contextlib.suppress(curses.error):   # zonder echte terminal (de tests) is er niets weg te gooien
                        curses.flushinp()
                self.cursor(False)
                return buf.strip()
            ch = teken_van(k)
            if k in BACKSPACE:
                buf = buf[:-1]
            elif ch is None or len(buf) >= max_lengte:
                pass
            elif cijfers:
                if ch in "0123456789":
                    buf += ch
            elif verborgen or vrij or ch.isalnum() or ch in " -'":
                buf += ch

    @deelscherm
    def regels_invoer(self, kruimel, vraag, regels=(), max_regels=8, max_lengte=40, uitleg=(), klaar="bewaren"):
        """Een tekst van een paar regels laten typen of plakken (bv. een versje om van buiten te leren). Enter = een
        nieuwe regel (zo werkt plakken ook), ↑↓ of een klik = een andere regel, Backspace in een lege regel = terug
        naar de vorige. Een te lange regel loopt door op de volgende (op een spatie). Zijn alle regels vol, dan valt
        de rest weg (nooit aan een andere regel geplakt). F2 = bewaren, F3 = alles leegmaken, Esc = terug zonder te
        bewaren. klaar = wat er bij F2 staat. Geeft de regels (een lijst) of None bij Esc."""
        rs = list(regels)[:max_regels] or [""]
        rij = len(rs) - 1
        weg = False   # na Enter op de laatste regel die er nog bij kon: de rest van een plakbeurt valt weg
        knoppen = [("F2", klaar, curses.KEY_F2), ("F3", "leegmaken", curses.KEY_F3), ("Esc", "terug", ESC)]
        while True:
            if self.te_klein():
                continue
            self.nieuw(kruimel, knoppen)
            self.put(2, 4, vraag, "bold")
            for i in range(max_regels):
                tekst = rs[i] if i < len(rs) else ""
                self.put(4 + i, 4, f"{i + 1}.", "dim")
                self.tekstvak(4 + i, 7, tekst, max_lengte, "veld" if i == rij else "dim", ("regel", i))
            for j, regel in enumerate(uitleg):
                self.put(5 + max_regels + j, 4, regel, "dim")
            if weg:
                self.put(6 + max_regels + len(uitleg), 4, f"! Hoogstens {max_regels} regels: de rest valt weg.", "fout")
            self.cursor(True, 4 + rij, 8 + len(rs[rij]))
            k = self.toets()
            ch = None if k in ENTER else teken_van(k)   # ook ("teken", "œ")
            if weg and ch is not None:
                continue   # wat na de laatste regel geplakt werd
            weg = False
            if isinstance(k, tuple) and k[0] == "regel":
                rij = min(k[1], len(rs) - 1)
                continue
            if k == ESC:
                self.cursor(False)
                return None
            if k == curses.KEY_F2:
                self.cursor(False)
                return [" ".join(r.split()) for r in rs if r.strip()]
            if k == curses.KEY_F3:
                rs, rij = [""], 0
            elif k in ENTER:   # een nieuwe regel na deze (ook tussen twee regels), zolang er plaats is
                if len(rs) < max_regels:
                    rs.insert(rij + 1, "")
                    rij += 1
                elif rij < len(rs) - 1:
                    rij += 1
                else:
                    weg = True
            elif k == curses.KEY_UP:
                rij = max(0, rij - 1)
            elif k == curses.KEY_DOWN:
                rij = min(len(rs) - 1, rij + 1)
            elif k in BACKSPACE:
                if rs[rij]:
                    rs[rij] = rs[rij][:-1]
                elif rij > 0:
                    del rs[rij]
                    rij -= 1
            else:
                if ch is None:
                    continue
                if len(rs[rij]) < max_lengte:
                    rs[rij] += ch
                elif len(rs) < max_regels:   # de regel is vol: verder op een nieuwe regel (het laatste woord gaat mee)
                    voor, spatie, laatste = rs[rij].rpartition(" ")
                    mee = laatste if spatie and voor else ""
                    rs[rij] = voor if mee else rs[rij]
                    rs.insert(rij + 1, (mee + ch).lstrip())
                    rij += 1

