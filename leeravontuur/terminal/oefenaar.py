"""De Oefenaar: het oefenscherm voor elk onderwerp uit kern/onderwerp.py (vraag → antwoord), in vakken.

Vrij oefenen, reeks van 10 met rapport, fouten opnieuw, gelijkaardige vragen, herhaalbak, spiekbrief,
punten en het oefenmaatje: voor elk onderwerp hetzelfde. Hier staat de loop (niveau, reeks, rapport); de vakken
tekenen: oefenscherm.py (gewone vragen, het rooster, de invoer-objecten), vraagstukvakken.py (vraagstukken) en
taalvakken.py (Zinsdelen, Werkwoordspelling). De vaste werkwijze (soorten invoer, klad, tips): werkwijze.py.
"""

import curses
import random
from decimal import Decimal
from types import SimpleNamespace

from ..kern import avatar as A
from ..kern import badges, dagboek, foutlog, herhaling, leerjaren, licht, lopend, reeks, selectie
from ..kern import punten as P
from ..kern import vervagen as VV
from ..kern.frans import taalniveau as FT
from ..kern.getal import met_eenheid
from ..kern.klad import analyseer
from ..kern.rapporten import seconden
from ..kern.werkwijze import LOF, MEER_HULP, bewaard_tekst, tip_titel
from .nog_niet import NogNiet
from .oefenscherm import OefenScherm
from .scherm import ENTER, ENTER_TOETS, ESC, HULP, NIET_GELEERD, NIETS, TAAL, TerugNaar, Vergrendeld, teken_van
from .schermen.reeksen import haal, maak_plaats
from .tekst import klein
from .taalvakken import TaalVakken
from .vraagstukvakken import VraagstukVakken
from .werkwijze import INVOER, REEKS


BIJREEKS = ("fouten_opnieuw", "gelijkaardig")  # een reeks na een reeks
VORM_NAAM = {"vrij": "Vrij oefenen", "reeks": "Reeks van 10"}


def vorm_naam(o, vorm):
    """De naam van de oefenvorm in de broodkruimel: een leestekst is geen reeks van 10, maar één tekst (T8)."""
    return "Een tekst" if vorm == "reeks" and getattr(o, "hele_tekst", False) else VORM_NAAM[vorm]


class HerspeelFout(Exception):
    """De bewaarde toetsen van een vraag passen niet meer: de vraag begint opnieuw (stel_vraag)."""


class Oefenaar(OefenScherm, TaalVakken, VraagstukVakken, NogNiet):
    scherm_id = "oefenaar"  # welk scherm een lopende reeks weer opent (schermen/reeksen.py)
    toon_soort = False  # Gemengd oefenen: per vraag het thema en het onderwerp in de rand van Vraag (vraag_titel)
    uitleg_naast = False  # na het nakijken: de uitleg staat naast een hoog model (vraag_inhoud)

    def __init__(self, app, kruimel, onderwerpen=(), domein=""):
        self.app = app
        self.s = app.s
        self.kruimel = list(kruimel)   # tot en met de naam van het domein
        self.onderwerpen = list(onderwerpen)
        self.domein = domein
        self.totaal = REEKS
        self.verdiend = 0
        self.vrij_goed = self.vrij_aantal = 0
        self.laatste_d = None
        self.herkansing = False  # het laatste antwoord was pas juist na een tweede kans (telt als fout om te herhalen)
        self.hulp = reeks.Hulp.ALLES  # welke hulp er is (een examen zet ze later uit: kern/reeks.py)
        self.niveau = 1  # het gekozen niveau (leerjaren.NIVEAUS): Normaal, behalve na "Hoe moeilijk?" (start)
        self.per_thema = ""  # Gemengd oefenen: "Per thema: …" in het resultaat
        self.uitslag_extra = {}  # wat een invoer-object over het laatste antwoord meegeeft (Maten: de tabel juist?)
        self.af = False  # de laatste reeks is tot het einde gespeeld
        self.themas = None  # Gemengd oefenen: per vraag de naam van het thema (voor per_thema)
        self.lopend = None  # de reeks die nu loopt (kern/lopend.py), of None (vrij oefenen, een toets)
        self.bij_antwoord = None  # speel: wat er samen met het antwoord bewaard wordt (resultaat, herhaalbak, stand)
        self.speelt_af = False  # de bewaarde toetsen van een vraag worden afgespeeld (vraag_lus)
        self._af_te_spelen = []
        self.regelmaat = []   # dagdoel of weekdoel gehaald tijdens de laatste reeks (kern/regelmaat.py)
        self.in_een_keer = 0  # de bonus "in één keer" van de laatste reeks

    # ---- niveau en start ------------------------------------------------------------

    def kies_niveau(self, kr, o):
        """Hoe moeilijk? Een niveau waarvan het leerjaar het onderwerp nog niet kent (bv. Snelheid pas vanaf het
        6de), kan niet: de keuze start dan op het dichtste niveau dat wel kan, en kiezen zegt waarom (#27)."""
        eigen = self.app.leerjaar_voor(o.id)
        jaren = [leerjaren.leerjaar_voor_niveau(eigen, i) for i in range(len(leerjaren.NIVEAUS))]
        kan = [o.aangeboden(j) for j in jaren]
        wel = [j for j in leerjaren.LEERJAREN if o.aangeboden(j)]

        def wanneer(j):
            """Waarom dit leerjaar niet kan: het onderwerp begint later, of het stopt vroeger."""
            later = leerjaren.LEERJAREN.index(j) < leerjaren.LEERJAREN.index(wel[0])
            return f"pas vanaf het {leerjaren.NAMEN[wel[0]]}" if later else f"tot en met het {leerjaren.NAMEN[wel[-1]]}"

        opties = [(naam, o.jaar_naam(j) + ("" if kan[i] or not wel else f"  ({wanneer(j)})"))
                  for i, ((naam, _), j) in enumerate(zip(leerjaren.NIVEAUS, jaren))]
        gekozen = self.app.niveau_voor(o.id)   # wat ouder/leraar koos voor dit domein (stap 3), of None
        doel = gekozen if gekozen is not None else 1
        start = leerjaren.dichtste_niveau(kan, doel)
        info = [f"Jouw leerjaar: {leerjaren.NAMEN[eigen]}"]
        if gekozen is not None and gekozen != 1:
            info[0] += f" · voor jou klaargezet: {leerjaren.NIVEAUS[gekozen][0]}"
        while True:
            k = self.s.menu(kr, "Hoe moeilijk?", opties, start=start, info=info)
            if k is None or kan[k] or not any(kan):
                return k
            info = info[:1] + ["", f"Dit oefen je {wanneer(jaren[k])}. "
                                   f"Kies {leerjaren.NIVEAUS[start][0]}."]

    def start(self, o, vorm, niveau):
        jaar = leerjaren.leerjaar_voor_niveau(self.app.leerjaar_voor(o.id), niveau)
        self.niveau = niveau
        soort = f"{o.naam} · {leerjaren.NIVEAUS[niveau][0]} ({o.jaar_naam(jaar)})"
        if vorm == "vrij":
            self.vrij_oefenen(o, jaar, soort)
        else:
            self.reeks(o, jaar, soort)

    def spiekbrief(self, kr, o, v=None, weg=False):
        """De spiekbrief. Met een vraag v (vanuit de oefening, #20): bij het kopje van die vraag, en Esc = terug naar
        de vraag. weg = die vraag komt niet terug (F5: nog niet geleerd)."""
        if self.speelt_af:  # het kind las ze al
            return
        regels = []
        alle = o if isinstance(o, (list, tuple)) else [o]
        for x in alle:  # een domein kan meer spiekbrieven hebben
            regels += ([("", "")] if regels else []) + (x.spiekbrief() or [(x.naam, "accent"), ("", ""),
                                                                            (x.omschrijving, "")])
        regels = FT.leerstof(alle[0], regels) if alle else regels  # Frans: onderaan "Les consignes" (#180)
        self.s.lezer(kr, regels, [("Esc", "terug naar je vraag" if v and not weg else "terug", ("terug",))],
                     {k: None for k in (ESC, ord("q"), *ENTER, ("terug",))},
                     begin=o.kop_op_spiekbrief(v) if v is not None else None)

    # ---- één vraag ------------------------------------------------------------------

    def stel_vraag(self, kr, o, v, soort, ses, nr=None, resultaten=None, vrij=False):
        """Eén vraag volgens de vaste werkwijze: lees, reken in het klad (Tab), antwoord. ? = de volgende tip,
        fout = één tweede kans. Geeft (getypt antwoord, goed?, stoppen?) of None bij Esc.
        Zolang ze niet nagekeken is, vragen Esc en de broodkruimel eerst "Wil je stoppen?" (Scherm.bewaak, #33).
        Een invoer-object met een eigen scherm (Maten) tekent alles onder de voortgang zelf."""
        self.open = True
        self.uitslag_extra = {}
        self.ses = ses
        self.leerstof = None
        lp = self.lopend
        self._af_te_spelen = []
        if lp:  # een reeks die weer opengaat: de toetsen van deze vraag, met de keuzes van toen
            self._af_te_spelen = lp.begin_vraag(self.app.inst.plaatswaarden, list(self.tekst_open))
            if self._af_te_spelen and lp.plaatswaarden is not None:
                self.app.inst.plaatswaarden = lp.plaatswaarden
            ses.al_bezig = lp.tijd
        self.onderwerp_nu = o
        self.vraag_nu = FT.pas_toe(v, self.niveau)  # Frans: de taal van het gekozen niveau (#180), eerst weer Frans
        vorige = self.s.melden_extra
        self.s.melden_extra = lambda: {"onderwerp": o.id, "sleutel": v.sleutel, "vraag": v.tekst,
                                       "juist": str(v.antwoord), "leerjaar": v.leerjaar, "niveau": self.niveau,
                                       "soort": soort,
                                       "nagekeken": not self.open and self.hulp.uitleg_na,
                                       "stappen": self.stappen_tekst(o, v)}  # F12: wat er bij deze vraag hoort
        try:
            with self.s.bewaak(lambda: self.open or bool(self.lopend and self.lopend.bonus_op_spel), ses,
                               tekst=self.stop_tekst):
                stel = (self._stel_vraag_scherm if getattr(INVOER.get(v.invoer), "eigen_scherm", False)
                        else self._stel_vraag)
                try:
                    return stel(kr, o, v, soort, ses, nr, resultaten, vrij)
                except HerspeelFout:  # dan zonder de toetsen van toen
                    lp.opnieuw()
                    return stel(kr, o, v, soort, ses, nr, resultaten, vrij)
        finally:
            self.s.melden_extra = vorige

    licht_stand = licht.ALTIJD  # hoe ver het kind met deze vraag is (kern/licht.py)
    leerstof = None  # de leerstof die vervaagt bij deze vraag (kern/vervagen.py), of None: het gewone blad

    def begin_leerstof(self, o, v):
        """Bij het begin van een vraag (en opnieuw als haar toetsen niet meer passen): de stap ligt dan vast."""
        self.licht_stand = licht.ALTIJD
        lp = self.lopend
        self.leerstof = VV.bij_vraag(self.app.opslag, self.app.kind.id, o, v, self.app.inst.leerstof_open,
                                     lp.leerstof if lp and self._af_te_spelen else None) if self.hulp.spiekbrief else None
        if lp:
            lp.leerstof = self.leerstof.stap if self.leerstof else None

    def stop_tekst(self):
        """Wat er in het kader "Wil je stoppen?" staat: een reeks wacht op het kind (kern/lopend.py)."""
        lp = self.lopend
        if not lp or not lp.gedaan:
            return "Wil je stoppen met deze vraag?", "Ze is nog niet nagekeken."
        uitleg = [lp.wacht_tekst]
        if lp.bonus_op_spel:
            uitleg.append(f"Enkel de bonus van {P.BONUS_IN_EEN_KEER} punten voor 'in één keer' vervalt.")
        return "Wil je stoppen?", uitleg

    def _speel_af(self, teken, toets):
        """De bewaarde toetsen van deze vraag opnieuw, elk op een getekend scherm (zo klopt ook een klik): het klad, de
        tips en de eerste foute poging staan er weer. Past er iets niet (meer), dan HerspeelFout."""
        toetsen, self._af_te_spelen = self._af_te_spelen, []
        self.speelt_af = True
        try:
            for k in toetsen:
                self.blad_zicht = {}
                teken()
                if not self.blader(k):
                    toets(k)
        except Exception as e:  # noqa: BLE001 (een nieuwe versie, vreemde gegevens: dan begint de vraag opnieuw)
            raise HerspeelFout from e
        finally:
            self.speelt_af = False

    # ---- de ene lus voor elke vraag (E2, 0.43.2) --------------------------------------
    # Elke soort vraag (gewoon antwoordvak, invoer-object, vraagstuk of Taal, eigen scherm) gebruikt dezelfde lus en
    # hetzelfde bewaren; per soort verschillen alleen de knoppen, het tekenen en wat een toets doet.

    def vraag_lus(self, kr, nr, vrij, t, knoppen, teken, toets, volgende="volgende vraag", eerst=None,
                  bladert=lambda k: True, wacht=lambda: None):
        """Tot de vraag nagekeken is en het kind verder wil. t = de staat (goed, buf, spring); knoppen() = de knoppen
        tijdens de vraag; teken() tekent alles; toets(k) = een toets tijdens de vraag (nakijken zet t.goed).
        eerst(k) = True als de toets al afgehandeld is (vóór het bladeren: F3); bladert(k) = mag deze toets
        bladeren (de getallenlijn houdt het wiel voor zichzelf); wacht() = hoogstens zoveel ms op een toets wachten
        en dan opnieuw tekenen (een stippenveld dat verdwijnt, 0.53), of None. Geeft (antwoord, goed?, stoppen?) of None bij
        Esc (al bevestigd in het kader: Scherm.bewaak, #33)."""
        s = self.s
        while True:
            if s.te_klein():
                continue
            if t.goed is not None:
                laatste = not vrij and nr == self.totaal - 1
                kn = [("Enter", "naar je resultaat" if laatste else volgende, ENTER_TOETS), ("Esc", "stoppen", ESC)]
            else:
                kn = self.met_nog_niet(knoppen())
            s.nieuw(kr, self.met_taalknop(kn), kader=False)
            self.blad_zicht = {}  # wat er nu te bladeren valt: het tekenen vult het in (OefenScherm.pagina)
            if self._af_te_spelen:
                self._speel_af(teken, toets)
                continue
            teken()
            if t.spring:
                s.pauze(170)
                t.spring = False
                continue
            self.open = t.goed is None  # voor de bewaker: nog niet nagekeken
            k = s.toets(wacht() if t.goed is None else None)
            if k in (curses.KEY_RESIZE, NIETS):  # opnieuw tekenen (ook na "Nee, verder" in het kader)
                continue
            if k == TAAL and FT.wissel(self.vraag_nu):  # F4 of de knop: Frans ↔ Nederlands (#180)
                continue
            if k == NIET_GELEERD:  # F5 of de knop: dit leerde ik nog niet (nog_niet.py)
                if t.goed is None and self.zeg_nog_niet(kr, self.ses.modus):
                    s.cursor(False)
                    return None
                continue
            if eerst and eerst(k):
                continue
            if bladert(k) and self.blader(k):
                if self.lopend and t.goed is None:  # later verder op dezelfde pagina
                    self.lopend.toets(k, self.ses.bezig(), meteen=False)
                continue
            if t.goed is not None:
                if k in ENTER or k == ord(" "):
                    return t.buf, t.goed, False
                if k == ESC:
                    return t.buf, t.goed, True
                continue
            if k == ESC:
                s.cursor(False)
                return None
            toets(k)
            if self.lopend and t.goed is None:  # om deze vraag later terug te halen zoals ze nu is
                self.lopend.toets(k, self.ses.bezig(), meteen=k in ENTER or teken_van(k) is None)

    vraag_nu = onderwerp_nu = None  # de vraag die nu getoond wordt (voor F4 en F5), en haar onderwerp

    def met_taalknop(self, knoppen):
        """Frans op Normaal of Moeilijk (#180): de knop F4 vóór Esc, met de taal waar ze naartoe gaat (NL of FR)."""
        v = self.vraag_nu
        if v is None or not FT.kan_wisselen(v):
            return knoppen
        knop = ("F4", "NL" if FT.in_het_frans(v) else "FR", TAAL)
        i = next((i for i, kn in enumerate(knoppen) if kn[2] == ESC), len(knoppen))
        return list(knoppen[:i]) + [knop] + list(knoppen[i:])

    def zonder_f1(self, knoppen):
        """Zonder hulp (een examen): geen knop F1."""
        return knoppen if self.hulp.tips else [kn for kn in knoppen if kn[2] != HULP]

    def bewaar_antwoord(self, ses, o, v, t, buf, goed, d, hulp, extra, springt=True):
        """Na het nakijken, voor elke soort vraag: bewaren (met de punten) en het maatje laten reageren.
        Geeft (de tijd, de punten) als tekst voor de kop. In een reeks wachten de punten in de pot."""
        if self.speelt_af:  # een antwoord wordt nooit bewaard door toetsen van vroeger
            raise HerspeelFout
        self.laatste_d, self.licht_stand = d, licht.NAGEKEKEN
        if self.leerstof:
            extra = {**(extra or {}), **self.leerstof.gegevens()}
            self.leerstof.klaar = True
        with self.app.opslag.samen():  # het antwoord, de punten, de herhaalbak en de stand van de reeks
            ses.antwoord(v.sleutel, reeks.vraagtekst(v), buf.strip(), goed, d[0] if d else None, hulp=hulp, extra=extra,
                         verwacht=v.verwacht, vaardigheid=reeks.vaardigheid_van(o, v), leerjaar=v.leerjaar)
            pot = ses.punten
            if self.bij_antwoord:
                self.bij_antwoord(buf, goed)
        t.gezicht, t.ballon = A.reactie(goed, ses.op_rij, d[0] if d else None)
        t.spring = goed and springt and self.app.inst.animaties and self.met_maatje
        n = ses.laatste_punten
        if not self.app.opslag.bewaart:
            return self.tijd_tekst(ses), "  · niet bewaard"
        return self.tijd_tekst(ses), ("" if not n else f"  +{n} · in de pot: {pot}" if self.lopend else
                                      f"  +{n} punten")

    def zonder_uitslag(self, t):
        """Zonder hulp (een examen): niet zeggen of het juist was; het maatje blijft gewoon."""
        t.gezicht, t.ballon, t.spring = "normaal", "", False
        t.kop, t.rol = bewaard_tekst(self.app.opslag)

    @property
    def object_app(self):
        """De App voor een object dat een instelling van het kind verandert (de typrichting van de tabel)."""
        return self.app

    def _stel_vraag_scherm(self, kr, o, v, soort, ses, nr, resultaten, vrij):
        """Een vraag met een invoer-object dat het hele scherm onder de voortgang zelf tekent (terminal/tabel.py).
        De Oefenaar tekent de voortgang en het maatje, en kijkt na, bewaart en geeft de punten."""
        obj = INVOER[v.invoer](v, o)
        obj.app, obj.vrij = self.object_app, vrij
        t = SimpleNamespace(goed=None, buf="", gezicht="normaal", ballon="", spring=False, obj=obj)
        self.herkansing = False
        ses.vraag_getoond()
        lof = random.choice(LOF) if obj.lof else ""

        def toets(k):
            uit = obj.toets(k)
            if obj.wil_spiekbrief:  # na de tip: de spiekbrief (#20); Esc = terug naar de vraag
                obj.wil_spiekbrief = False
                self.spiekbrief(kr + ["Leerstof"], o, v)
                return
            if uit is None or self.zet_alleen:
                return
            buf, getal = uit
            t.goed = goed = o.nakijken(v, getal)
            d = o.diagnose(v, getal)
            self.uitslag_extra = obj.uitslag or {}
            tijd, punten = self.bewaar_antwoord(ses, o, v, t, buf, goed, d, obj.hulp_gebruikt, obj.extra,
                                                springt=obj.springt)
            t.buf = obj.buf
            if not self.hulp.uitleg_na:
                self.zonder_uitslag(t)
            obj.nagekeken(goed, d, tijd, punten, lof, self.hulp.uitleg_na)

        return self.vraag_lus(kr, nr, vrij, t, obj.knoppen,
                              lambda: self.teken_scherm(obj, ses, soort, nr, resultaten, vrij, t.goed, t.gezicht,
                                                        t.ballon, t.spring),
                              toets, volgende=obj.volgende, bladert=lambda k: False)

    @classmethod
    def volgende_tip(cls, o, v, tips, nr, kb, spiek=False):
        """Tip nr (vanaf 1): de vaste tips van het onderwerp (de aanpak, het begin van het klad), dan hulp bij het
        klad, dan (spiek) de spiekbrief (#20): dan geeft dit None. Daarna opnieuw van voren af aan (#15).
        Nooit het antwoord."""
        aantal = max(1, len(tips) + (kb is not None))
        i = (nr - 1) % (aantal + spiek) + 1
        if i > aantal:
            return None
        tekst = cls._tip(o, v, tips, i, aantal, kb)
        return tekst + MEER_HULP if spiek and i == aantal else tekst

    @staticmethod
    def _tip(o, v, tips, i, aantal, kb):
        if not tips and kb is None:
            return "Tip: lees de vraag nog eens rustig."
        kop = tip_titel(i if aantal > 1 else 0, aantal)
        if i <= len(tips):
            return f"{kop}: {tips[i - 1]}"
        opl = o.oplossing_of_niets(v)
        if not kb.regels:
            return f"{kop}: schrijf je eerste stap in het klad (Tab)."
        a = analyseer(opl.stappen, opl.paden, kb.gelezen) if opl else None
        if a and a["eerste"]:
            return f"{kop}: {a['eerste'][2]}"
        return f"{kop}: je klad ziet er goed uit. Reken verder, of vul je antwoord in (Tab)."

    def stappen_tekst(self, o, v):
        """Hoe het programma aan het antwoord komt, als gewone regels (F12 › Er klopt iets niet)."""
        try:
            return [r[0] if isinstance(r, tuple) else str(r) for r in self.uitwerking(o, v) or []]
        except Exception as e:  # noqa: BLE001 (melden mag een oefening nooit stoppen)
            foutlog.schrijf(f"Melden: {v.sleutel}", e)
            return []

    @staticmethod
    def uitwerking(o, v):
        """Na het nakijken: "Zo kan het:" met de oplossing in klad-regels, en daaronder het waarom."""
        opl = o.oplossing_of_niets(v)
        if not opl or not opl.stappen:
            return o.uitleg(v)
        regels = [("Zo kan het:", "bold")] + [("  " + st.reken, "") for st in opl.stappen]
        return regels + o.waarom_na(v, opl)

    @staticmethod
    def lijn_toets(lijnen, cursor, k, v):
        """Een toets of klik op de getallenlijn. Geeft (nieuwe cursor, gekozen?). lijnen = zoomstapel."""
        lijn = lijnen[-1]
        laatste = len(lijn.streepjes()) - 1
        minste = Decimal(v.data.get("minste", "1"))
        if k == curses.KEY_LEFT:
            return max(0, cursor - 1), False
        if k == curses.KEY_RIGHT:
            return min(laatste, cursor + 1), False
        if k == ("scroll", -1):  # wiel omhoog = inzoomen, omlaag = uitzoomen (zoals op een kaart)
            k = ord("+")
        elif k == ("scroll", 1):
            k = ord("-")
        if isinstance(k, tuple) and k[0] == "lijn":
            return k[1], False
        if k in (ord("+"), ord("=")) and lijn.kan_inzoomen(minste):
            links = min(cursor, laatste - 1)
            lijnen.append(lijn.inzoomen(lijn.streepjes()[links]))
            return (0 if cursor == links else len(lijnen[-1].streepjes()) - 1), False
        if k in (ord("-"), ord("−")) and len(lijnen) > 1:
            weg = lijnen.pop()
            return lijnen[-1].streepjes().index(lijnen[-1].dichtst(weg.van)), False
        return cursor, k in ENTER

    def tijd_tekst(self, ses):
        if not self.app.inst.timer_zichtbaar:
            return ""
        return f"  ({round(ses.laatste_tijd_ms / 1000)} s)"

    # ---- reeksen ------------------------------------------------------------------------

    def verwerk(self, o, v, goed, item=None):
        opslag, kind = self.app.opslag, self.app.kind
        if not self.hulp.herhaalbak:
            return
        if item is not None:
            if goed:
                if herhaling.juist(opslag, item):
                    self.ses.bonus(P.BONUS_BEHEERST, "onderwerp beheerst in de herhaalbak")
            else:
                herhaling.fout(opslag, kind.id, item["vaardigheid"], item["onderwerp"], item["data"])
        elif not goed:
            herhaling.fout(opslag, kind.id, reeks.vaardigheid_van(o, v), o.onderwerp(v), o.herhaal_data(v))

    def gewichten(self, o):
        recent = self.app.opslag.recente_antwoorden(self.app.kind.id, o.id, 100)
        if hasattr(o, "alle_onderwerpen"):  # Maten: ook de paren die nog niet geoefend werden
            return selectie.gewichten(recent, o.onderwerp_van_sleutel, o.alle_onderwerpen())
        onderwerpen = {o.onderwerp_van_sleutel(a["sleutel"]) for a in recent} - {None}
        return selectie.gewichten(recent, o.onderwerp_van_sleutel, onderwerpen) if onderwerpen else None

    def speel(self, kr, soort, modus, jaar, vragen, items=None, vaardigheid=None, soorten=None, verder=None):
        """vragen = [(onderwerp, vraag)]; soorten = per vraag de regel onder de voortgang (anders soort).
        verder = een lopende reeks (kern/lopend.py) om af te maken. Geeft (resultaten, gestopt?)."""
        if verder is None and self.hulp.punten:
            if not maak_plaats(self.app):  # alle plaatsen vol: het kind maakte er een af, of koos terug
                self.lopend = None
                return [], True
            verder = lopend.Lopend.nieuw(
                self.app.opslag, self.app.kind.id, self.naam_van(soort, modus), modus, vragen,
                dict(kr=list(kr), soort=soort, jaar=jaar, vaardigheid=vaardigheid, soorten=soorten,
                     themas=None if modus in BIJREEKS else self.themas,
                     niveau=self.niveau, scherm=self.scherm_id),
                begin=None if modus == "herhaalbak" else self.app.laatste_oefening(), items=items)
        lp = self.lopend = verder
        self.toon_soort = bool(soorten)
        resultaten = lp.resultaten() if lp else []
        self.totaal = len(vragen)
        self.verdiend = self.in_een_keer = 0
        self.regelmaat = []
        gesteld = [(r["o"], r["v"]) for r in resultaten]  # wat echt gesteld werd (Maten maakt een vraag pas op tijd)
        nieuw = {}

        def bij_antwoord(buf, goed):  # samen met het antwoord: het resultaat, de herhaalbak en de stand van de reeks
            nr, o, v = nieuw["vraag"]
            r = dict(antw=buf, goed=goed, tijd=ses.laatste_tijd_ms, d=self.laatste_d, **self.uitslag_extra,
                     soort=soorten[nr] if soorten else None)  # voor Fouten opnieuw (#85)
            nieuw["r"] = dict(r, o=o, v=v)
            self.verwerk(o, v, goed and not self.herkansing, items[nr] if items else None)
            if lp:
                self.in_een_keer = lp.antwoord(r, ses.op_rij)

        with self.app.sessie(modus, vaardigheid or vragen[0][0].id, jaar, punten=self.hulp.punten, pot=lp) as ses:
            if lp:
                lp.sessies.append(ses.id)
                lp.bewaar()
            self.bij_antwoord = bij_antwoord
            try:
                while (nr := len(resultaten)) < len(vragen):
                    o, v = vragen[nr]
                    if lp and nr >= len(lp.vragen):
                        lp.voeg(o, v)
                    gesteld.append((o, v))
                    nieuw["vraag"] = nr, o, v
                    uit = self.stel_vraag(kr, o, v, soorten[nr] if soorten else soort, ses, nr, resultaten)
                    if uit is not None:
                        resultaten.append(nieuw.pop("r"))
                        if not uit[-1]:
                            self.vangnet(kr, modus, o, v, uit[1])
                    if self.nog_niet and self.alleen_dit(self.nog_niet, modus):
                        if lp and lp.open:
                            lp.betaal_uit()
                        break
                    if self.nog_niet:  # Gemengd, herhalen: de reeks gaat verder zonder dit onderwerp
                        houden = self.zonder_onderwerp(vragen, len(resultaten))
                        vragen, soorten, items = ([x[i] for i in houden] if x else x for x in (vragen, soorten, items))
                        self.themas = [self.themas[i] for i in houden] if self.themas and modus not in BIJREEKS else self.themas
                        self.totaal = len(vragen)
                        if lp and lp.open:
                            lp.schrap(houden, dict(soorten=soorten, themas=None if modus in BIJREEKS else self.themas))
                        if self.uitleg_na:
                            self.spiekbrief(kr + ["Leerstof"], o)
                        self.nog_niet = None
                        continue
                    if uit is None or uit[-1]:
                        break
                if lp:
                    lp.onderbreek()  # niet af: het kind stopte zelf
            except BaseException as e:
                if lp and isinstance(e, TerugNaar):
                    lp.onderbreek()
                elif lp and isinstance(e, Exception) and not isinstance(e, Vergrendeld):
                    lp.liep_vast()
                elif lp and lp.open:  # het programma sluit (of gaat op slot): dat koos het kind niet
                    lp.bewaar()
                raise
            finally:
                self.bij_antwoord = None
                self.regelmaat = ses.regelmaat
                self.verdiend = lp.pot if lp else ses.punten  # ook bij stoppen: de punten van wat al gedaan is
                for o in {id(o): o for o, _ in gesteld}.values():  # niet elk onderwerp erft van Onderwerp (Maten)
                    if klaar := getattr(o, "reeks_klaar", None):
                        klaar([v for oo, v in gesteld if oo is o])
        if self.nog_niet:
            self.na_nog_niet(kr)
        return resultaten, not resultaten or len(resultaten) < len(vragen)

    def wacht_regel(self, gestopt):
        """De regel in het resultaat van een reeks die op het kind wacht, of None als ze af is."""
        lp = self.lopend
        return (f"★ {lp.wacht_tekst}", "accent") if gestopt and lp and lp.open else None

    def naam_van(self, soort, modus):
        """De naam van een lopende reeks (▶ Verder): "breuken optellen", "tafels (fouten opnieuw)" …"""
        naam = soort.split(" · ")[0]
        extra = {"fouten_opnieuw": " (fouten opnieuw)", "gelijkaardig": " (gelijkaardig)", "tabel": " (tabel)"}
        return "herhaalvragen" if modus == "herhaalbak" else klein(naam) + extra.get(modus, "")

    def ga_verder(self, lp):
        """Een lopende reeks afmaken, vanaf de vraag waar het kind was. Geeft (resultaten, gestopt?)."""
        k = lp.kader
        self.niveau, self.themas = k["niveau"], k["themas"]
        if lp.blad:  # een leestekst gaat open op de pagina waar het kind was
            self.tekst_open = tuple(lp.blad)
        vragen = lp.vragen
        if len(vragen) < lp.totaal:  # Maten: de volgende vragen bestaan nog niet
            o = vragen[0][0]
            vermijd = selectie.recent_gezien(self.app.opslag, self.app.kind.id, o.id) | {v.sleutel for _, v in vragen}
            vragen = EenVoorEen(o, k["jaar"], vermijd, self.gewichten(o), lp.totaal, vragen)
        return self.speel(k["kr"], k["soort"], lp.modus, k["jaar"], vragen, lp.items, k["vaardigheid"], k["soorten"],
                          verder=lp)

    def na_verder(self, res, gestopt):
        """Het resultaat van een reeks die weer openging. True = nog een reeks."""
        lp, k = self.lopend, self.lopend.kader
        self.is_af(res, gestopt)
        kr = k["kr"][:-1] if lp.modus in BIJREEKS else k["kr"]
        return bool(res) and self.na_reeks(kr, k["soort"], k["jaar"], res, gestopt)

    def is_af(self, res, gestopt):
        """Na een reeks: is ze af (▶ Verder stelt daarna eerst herhalen voor), en hoe ging het per thema? Fouten opnieuw
        en gelijkaardige vragen horen bij de reeks ervoor."""
        if self.lopend is not None and self.lopend.modus in BIJREEKS:
            return
        self.af = not gestopt
        self.app.oefening_af(self.af)
        if self.themas:
            self.per_thema = self.thema_regel(res)

    def thema_regel(self, res):
        u = reeks.Uitslag.van([(reeks.Reeksvraag(t, "", None), r["goed"], r["tijd"]) for t, r in zip(self.themas, res)])
        return "Per thema: " + " · ".join(f"{t} {g}/{n}" for t, (g, n) in u.per_thema.items())

    def nieuwe_vragen(self, o, jaar, aantal=REEKS):
        if getattr(o, "hele_tekst", False):  # Begrijpend lezen: een reeks = de vragen van één tekst (T8)
            return [(o, v) for v in o.reeks_vragen(jaar, self.app.opslag.laatst_gezien(self.app.kind.id, o.id))]
        vermijd = selectie.recent_gezien(self.app.opslag, self.app.kind.id, o.id)
        gew = self.gewichten(o)
        if getattr(o, "een_voor_een", False):  # Maten: elke vraag pas als ze aan de beurt is
            return EenVoorEen(o, jaar, vermijd, gew, aantal)
        uit = []
        for _ in range(aantal):
            v = o.maak(jaar, vermijd, gew)
            vermijd.add(v.sleutel)
            uit.append((o, v))
        return uit

    def kies_tekst(self, kr, o, jaar):
        """Begrijpend lezen: het kind kiest zelf zijn tekst (1.3.1). Geeft de vragen van die tekst, of None bij Esc."""
        gezien = self.app.opslag.laatst_gezien(self.app.kind.id, o.id)
        rij = o.keuze(jaar, gezien)
        opties, info = o.keuze_tekst(rij)
        i = self.s.menu(kr, "Welke tekst wil je lezen?", opties + [("Verras mij", "")], [info] if info else [])
        if i is None:
            return None
        return [(o, v) for v in o.reeks_vragen(jaar, gezien, tekst=rij[i][0] if i < len(rij) else None)]

    def reeks(self, o, jaar, soort, modus="reeks", naam=None):
        naam = naam or vorm_naam(o, "reeks")
        kr = self.kruimel + ([o.naam] if len(self.onderwerpen) > 1 else []) + [naam]
        while True:
            self.app.oefening_af(False)
            vragen = self.kies_tekst(kr, o, jaar) if getattr(o, "zelf_kiezen", False) else self.nieuwe_vragen(o, jaar)
            if vragen is None:
                return
            res, gestopt = self.speel(kr, soort, modus, jaar, vragen)
            self.is_af(res, gestopt)
            if (gestopt and not res) or not self.na_reeks(kr, soort, jaar, res, gestopt):
                return

    def na_reeks(self, kr, soort, jaar, res, gestopt=False):
        """Het resultaat (ook van een gestopte reeks: wat al gedaan is), en daarna eventueel verder met die reeks,
        fouten opnieuw of gelijkaardige vragen. True = nog een reeks."""
        while True:
            keuze = self.rapport(kr, soort, res, gestopt)
            fouten = [r for r in res if self.is_fout(r)]
            soorten = [r["soort"] for r in fouten] if all(r.get("soort") for r in fouten) else None  # #85
            if keuze == "verder":
                lp = haal(self.app, self.lopend)
                if lp is None:
                    return False
                res, gestopt = self.ga_verder(lp)
                self.is_af(res, gestopt)
            elif keuze == "fouten" and fouten:
                res, gestopt = self.speel(kr + ["Fouten opnieuw"], soort, "fouten_opnieuw", jaar,
                                          [(r["o"], r["v"]) for r in fouten], soorten=soorten)
            elif keuze == "gelijkaardig" and fouten:
                vermijd = {r["v"].sleutel for r in res}
                vragen = [(r["o"], r["o"].maak_herhaling(r["o"].herhaal_data(r["v"]), jaar, vermijd)) for r in fouten]
                res, gestopt = self.speel(kr + ["Gelijkaardige vragen"], soort, "gelijkaardig", jaar, vragen,
                                          soorten=soorten)
            else:
                return keuze == "nieuw"
            if gestopt and not res:
                return False

    def rapport(self, kr, soort, resultaten, gestopt=False):
        naam = self.app.inst.naam
        totaal = len(resultaten)
        goed = sum(r["goed"] for r in resultaten)
        if goed == totaal and gestopt:
            bericht, rol = "Tot nu toe alles juist!", "goed"
        elif goed == totaal:
            bericht, rol = f"Perfect{', ' + naam if naam else ''}! Alles juist!", "goed"
        elif goed >= 0.8 * totaal:
            bericht, rol = "Heel goed gedaan!", "goed"
        elif goed >= 0.6 * totaal:
            bericht, rol = "Goed bezig! Lees de uitleg bij je fouten en probeer ze opnieuw.", "accent"
        else:
            bericht, rol = "Blijf oefenen, je kan het! Lees de uitleg hieronder rustig na.", "accent"
        n, j = self.app.vandaag()
        # weinig kleuren (1.58.2): de score groen of geel, geel voor wat je verdiende en een kop, de rest gewone tekst
        regels = [(f"Je score: {goed} / {totaal}", rol), (bericht, rol), (soort, "dim")]
        if self.per_thema:  # Gemengd oefenen: wat zakt er weg?
            regels.append((self.per_thema, ""))
        wacht = self.wacht_regel(gestopt)
        if gestopt:  # een onderbroken reeks: het resultaat van wat al gedaan is
            regels.insert(0, (f"Je stopte na {totaal} van de {self.totaal} vragen.", ""))
        if wacht:
            regels.append(wacht)
        elif self.verdiend:
            regels.append((f"★ Je verdiende {met_eenheid(self.verdiend, 'punten')}. Je hebt er nu "
                           f"{self.app.opslag.punten_saldo(self.app.kind.id)}.", "accent"))
        if self.in_een_keer:
            regels.append((f"In één keer afgemaakt: {self.in_een_keer} punten extra (al meegeteld).", "accent"))
        regels += [(f"★ {tekst}", "accent") for tekst in self.regelmaat + badges.melding(self.app.nieuwe_badges())]
        blad = self.app.inst.dagboek and dagboek.Dagboek(self.app.opslag, self.app.kind.id).wacht
        if blad:
            regels.append((dagboek.NIEUW, "bold"))
        if self.app.inst.timer_zichtbaar and totaal:
            gem = round(sum(r['tijd'] for r in resultaten) / totaal / 1000)
            regels.append((f"Gemiddeld {seconden(gem)} per vraag.", ""))
        regels += [("", ""), (f"Vandaag in totaal: {j} van {n} juist.", ""), ("", "")]
        weetje = None if gestopt or not resultaten else self.weetje_van(resultaten)
        if weetje:
            regels += [("Wist je dat?", "accent"), (weetje, ""), ("", "")]
        fouten = [(i, r) for i, r in enumerate(resultaten) if self.is_fout(r)]
        if not fouten:
            regels.append(("Geen enkele fout. Proficiat!", "goed"))
        else:
            regels += [("Wat ging er mis? Lees de uitleg goed:", "accent"), (self.FG_UITLEG, "dim"), ("", "")]
        for i, r in fouten:
            regels += self.fout_regels(i, r)
        toetsen = {ord("n"): "nieuw", ord("N"): "nieuw", ESC: "menu", ("nieuw",): "nieuw", ("menu",): "menu",
                   **self.rapport_toetsen}
        toetsen.update({k: "verder" if wacht else "nieuw" for k in ENTER})
        knoppen = [("Enter", "nieuw", ("nieuw",))]
        if wacht:  # Enter = meteen verder met deze reeks
            toetsen[("verder",)] = "verder"
            knoppen = [("Enter", "verder", ("verder",))]
        if fouten:
            toetsen.update({ord("f"): "fouten", ord("F"): "fouten", ("fouten",): "fouten",
                            ord("g"): "gelijkaardig", ord("G"): "gelijkaardig", ("gelijk",): "gelijkaardig"})
            knoppen = [("F", "fouten opnieuw", ("fouten",)), ("G", "gelijkaardig", ("gelijk",))] + knoppen
        if blad:   # vóór Enter: die blijft "nieuw" (of "verder")
            toetsen.update({k: "dagboek" for k in (ord("d"), ord("D"), ("dagboek",))})
            knoppen.insert(-1, ("D", "dagboek", ("dagboek",)))
        knoppen.append(("Esc", "menu", ("menu",)))
        if wacht:  # achteraan: in een smal venster valt deze knop weg, niet Esc
            knoppen.append(("N", "nieuw", ("nieuw",)))
        kr = kr + ["Resultaat"]
        while (keuze := self.s.lezer(kr, regels, knoppen, toetsen)) == "dagboek":   # daarna weer hetzelfde resultaat
            self.app.mijn_dagboek(kr)
            if not dagboek.Dagboek(self.app.opslag, self.app.kind.id).wacht:   # gelezen: dan is ze niet meer nieuw
                regels = [r for r in regels if r[0] != dagboek.NIEUW]
        return keuze

    @staticmethod
    def weetje_van(resultaten):
        """Na een hele tekst: het weetje dat erbij hoort (Begrijpend lezen), of None."""
        o = resultaten[0]["o"]
        return o.weetje([r["v"] for r in resultaten]) if getattr(o, "hele_tekst", False) else None

    FG_UITLEG = "Met F probeer je dezelfde vragen opnieuw, met G gelijkaardige vragen."
    rapport_toetsen = {}  # extra toetsen in het resultaat (Maten: m = menu)

    @staticmethod
    def is_fout(r):
        """Telt dit antwoord als een fout in het resultaat (fouten opnieuw, gelijkaardige vragen)?"""
        return not r["goed"]

    @staticmethod
    def fout_regels(i, r):
        """De regels bij een fout in het resultaat: de vraag, wat het kind schreef, de denkfout en de uitleg."""
        o, v = r["o"], r["v"]
        regels = [(f"Vraag {i + 1}:  {reeks.vraagtekst(v)}", "bold")]
        juist = getattr(v, "verwacht", None) or o.verwacht_tekst(v)
        regels.append((f"   ✘ Jij schreef: {r['antw'].strip()}    Juist is: {juist}", "fout"))
        d = r.get("d") or o.diagnose(v, o.lees_vraag(v, r["antw"]))
        if d:   # Frans op Moeilijk: de melding en de uitleg in het Frans, zoals tijdens de vraag (#180)
            regels.append(("   " + FT.toon(d[1], v), ""))
        return regels + [("   " + l, "") for l in FT.toon(list(o.uitleg(v)), v)] + [("", "")]

    def vrij_oefenen(self, o, jaar, soort):
        kr = self.kruimel + ([o.naam] if len(self.onderwerpen) > 1 else []) + ["Vrij oefenen"]
        self.app.oefening_af(False)  # vrij oefenen is nooit "af"
        self.vrij_goed = self.vrij_aantal = 0
        self.lopend = None  # geen reeks: de punten komen er meteen bij
        fouten = []
        vermijd = selectie.recent_gezien(self.app.opslag, self.app.kind.id, o.id)
        gew = self.gewichten(o)
        with self.app.sessie("vrij", o.id, jaar) as ses:
            while True:
                v = o.maak(jaar, vermijd, gew)
                vermijd.add(v.sleutel)
                uit = self.stel_vraag(kr, o, v, soort, ses, vrij=True)
                if uit is None:
                    break
                self.vrij_aantal += 1
                self.vrij_goed += uit[1]
                self.verwerk(o, v, uit[1] and not self.herkansing)
                if not uit[1]:
                    fouten.append(dict(o=o, v=v, antw=uit[0], goed=False, tijd=ses.laatste_tijd_ms))
                if uit[2] or self.vangnet(kr, "vrij", o, v, uit[1]):
                    break
        if self.nog_niet:
            self.na_nog_niet(kr)
        if fouten:
            k = self.s.menu(kr, f"Je had {len(fouten)} {'fout' if len(fouten) == 1 else 'fouten'}. "
                                "Wil je ze nog eens proberen?",
                            [("Dezelfde vragen", "precies dezelfde vragen opnieuw"),
                             ("Gelijkaardige vragen", "dezelfde soort, met nieuwe getallen"), ("Nee, stoppen", "")])
            if k in (0, 1):
                vragen = ([(r["o"], r["v"]) for r in fouten] if k == 0 else
                          [(r["o"], r["o"].maak_herhaling(r["o"].herhaal_data(r["v"]), jaar, vermijd)) for r in fouten])
                res, gestopt = self.speel(kr + ["Fouten opnieuw"], soort, "fouten_opnieuw" if k == 0 else "gelijkaardig",
                                          jaar, vragen)
                if res:  # ook gestopt: het resultaat van wat al gedaan is
                    self.na_reeks(kr, soort, jaar, res, gestopt)

    def speel_plan(self, kr, plan, namen, labels=None):
        """Een Reeksplan (kern/reeks.py) spelen: Gemengd oefenen (later ook een examen). namen = {thema: label},
        labels = {vaardigheid: label in het menu} (anders de naam uit de kern).
        Geeft (af?, nog een reeks?): af = tot het resultaat gekomen (niet gestopt)."""
        self.hulp = plan.hulp
        vragen = [(reeks.onderwerp_van(rv.vaardigheid), rv.vraag) for rv in plan.vragen]
        labels = labels or {}
        soorten = [f"{namen.get(rv.thema, rv.thema)} · {labels.get(rv.vaardigheid, o.naam)}"
                   for rv, (o, _) in zip(plan.vragen, vragen)]
        self.themas = [namen.get(rv.thema, rv.thema) for rv in plan.vragen]
        res, gestopt = self.speel(kr, plan.titel, plan.soort, plan.leerjaar, vragen, soorten=soorten,
                                  vaardigheid=plan.soort)
        if gestopt and not res:
            return False, False
        self.is_af(res, gestopt)
        try:
            nog = self.na_reeks(kr, plan.titel, plan.leerjaar, res, gestopt)
        finally:
            self.per_thema = ""
        return self.af, nog

    def herhalen(self, kr, items, onderwerp_van, soort="Herhalen", namen=None):
        """Herhaalbak-items (met nieuwe getallen), op het eigen leerjaar. namen = {vaardigheid: "domein · onderwerp"}
        uit het leerplan: de regel in de rand van Vraag, zodat het kind weet waarover de vraag gaat (#85)."""
        jaar = self.app.inst.leerjaar
        vragen, soorten = [], []
        for i in items:
            o = onderwerp_van[i["vaardigheid"]]
            vragen.append((o, o.maak_herhaling(i["data"], self.app.leerjaar_voor(i["vaardigheid"]))))
            soorten.append((namen or {}).get(i["vaardigheid"], o.naam))
        return self.speel(kr, soort, "herhaalbak", jaar, vragen, items, soorten=soorten if namen else None)


class EenVoorEen:
    """De vragen van een reeks die pas gemaakt worden als ze aan de beurt zijn (Maten: de vorige vraag bepaalt mee
    de volgende, zoals vroeger in het scherm van de eenheden)."""

    def __init__(self, o, jaar, vermijd, gewichten, aantal, vragen=()):
        """vragen = wat er al gesteld werd (een reeks die weer opengaat)."""
        self.o, self.jaar, self.vermijd, self.gew, self.aantal = o, jaar, vermijd, gewichten, aantal
        self.vragen = list(vragen)
        o.vorige = next((v.data["omzetting"] for _, v in reversed(self.vragen) if "omzetting" in v.data), None)

    def __len__(self):
        return self.aantal

    def __getitem__(self, i):
        while len(self.vragen) <= i < self.aantal:
            v = self.o.maak(self.jaar, self.vermijd, self.gew)
            self.vermijd.add(v.sleutel)
            self.vragen.append((self.o, v))
        return self.vragen[i]

    def __iter__(self):
        return (self[i] for i in range(self.aantal))
