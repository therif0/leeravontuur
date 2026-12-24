"""Eén kind maakt één toets: vrij bladeren, overslaan, verbeteren en inleveren.

Van elke vraag apart bewaren we het antwoord, de getypte toetsen (zo komt ook het klad terug: het scherm speelt ze
opnieuw af, zoals bij kern/lopend.py) en de tijd. Alles staat in `algemeen`, los van de gewone antwoorden:
- `toets:<ID>`: de gepubliceerde toets (kern/toetsen/publicatie.py);
- `afname:<kind>:<ID>:<poging>`: waar het kind is, de tijd en wat er gebeurde (de tijdlijn van het verslag);
- `toetsvraag:<kind>:<ID>:<poging>:<vast nummer>`: één vraag.

Bladeren telt vanaf 0, in de volgorde van dit kind; `nummer` geeft het vaste nummer, dat van de oplossingensleutel."""

import copy
import json
import time

from ... import VERSIE
from .. import klok
from .. import punten as P
from ..bewaarvorm import Onleesbaar, pak, pak_uit
from . import aanpassing
from . import matrijs as M
from . import recept

AFNAME, VRAAG = "afname", "toetsvraag"   # het begin van de sleutels in `algemeen`
TOETSPUNTEN = "toets"                    # het begin van de sleutel in het puntenlogboek
BEZIG, INGELEVERD = "bezig", "ingeleverd"
INGEVULD, OVERGESLAGEN, NIET_GEZIEN = "ingevuld", "overgeslagen", "niet gezien"
# wat er gebeurde, voor de tijdlijn: elk {"wat", "uur"} en soms "reden" en "duur" (seconden)
GESTART, PAUZE, VERDER, GESTOPT, WEG, HERVAT, TIJD_OP, INGELEVERD_ZELF, AFGESLOTEN, SLIEP = (
    "gestart", "pauze", "verder", "gestopt", "weg", "hervat", "tijd op", "ingeleverd", "afgesloten", "computer sliep")
HARTSLAG = 5.0           # seconden: zo vaak bewaren we dat het kind nog bezig is
BEWAAR_NA = 1.0          # seconden: letters en cijfers gaan hoogstens zo vaak naar de databank, al de rest meteen


# ---- één vraag ----------------------------------------------------------------------------------------------------

class Vraagstaat:
    """Wat het kind met één vraag deed."""

    def __init__(self, data=None):
        d = data or {}
        self.gezien = bool(d.get("gezien"))
        self.toetsen = list(d.get("toetsen") or [])    # al ingepakt
        self.vast = int(d.get("vast") or 0)            # zoveel toetsen horen bij het antwoord dat bewaard is
        self.tijd = float(d.get("tijd") or 0)          # seconden, over alle bezoeken samen
        self.antwoord = d.get("antwoord")              # {"gegeven", "goed", "diagnose", "extra", "uur"} of None
        self.vorige = list(d.get("vorige") or [])      # wat het kind eerder antwoordde en veranderde

    @property
    def stand(self):
        return INGEVULD if self.antwoord else OVERGESLAGEN if self.gezien else NIET_GEZIEN


# ---- de afname -------------------------------------------------------------------------------------------------------

class Afname:
    """De Oefenaar gebruikt dit ook als zijn sessie: vraag_getoond, bezig en pauze meten de tijd per vraag."""
    met_punten, punten, op_rij, modus = False, 0, 0, "toets"
    PAUZE, VERDER = PAUZE, VERDER

    def __init__(self, opslag, kind_id, toets, data):
        self.opslag, self.kind_id, self.toets, self.id = opslag, kind_id, toets, toets.id
        self.poging = int(data["poging"])
        self.delen = tuple(tuple(int(n) for n in deel) for deel in data["delen"])   # vaste nummers per deel
        self.nummers = tuple(n for deel in self.delen for n in deel)
        self.nu = int(data["nu"])                       # de plaats van de vraag van nu; `aantal` = het overzicht
        self.staat = str(data["staat"])
        self.aanpassing = aanpassing.lees(data.get("aanpassing"))   # wat er voor dit kind gold, voor het verslag
        self.keuzes = dict(data["keuzes"])              # hoe het rooster en de tabel stonden toen het kind begon
        self.begin, self.einde = str(data["begin"]), data.get("einde")
        self.versie = str(data["versie"])
        self.limiet = data["limiet"] and int(data["limiet"])   # minuten voor dit kind, of None
        self.gebruikt = float(data["gebruikt"])         # seconden toetstijd: een pauze of onderbreking telt niet
        self.gebeurd = list(data["gebeurd"])
        self.leven = str(data["leven"])                 # het laatste teken van leven
        self.loopt = bool(data["loopt"])                # viel het programma stil, dan staat dit nog aan
        self.rust = [int(n) for n in data.get("rust") or ()]        # plaatsen waar nog een pauze komt (recept.rustpunten)
        self.onderwerpen = [list(o) for o in data["onderwerpen"]]   # [vaardigheid, menu-id]: dicht zolang de toets niet af is
        self._vragen = dict(toets.vragen)
        if sorted(self.nummers) != sorted(self._vragen) or not 0 <= self.nu <= len(self.nummers):
            raise Onleesbaar("de afname past niet bij de toets")
        self.staten = {n: self._lees(n) for n in self.nummers}
        self._sinds, self._bewaard, self._hartslag = None, 0.0, 0.0

    @classmethod
    def nieuw(cls, opslag, kind_id, toets, keuzes=None, poging=1, limiet=None, reden="", anders=None):
        """Het kind begint. limiet = de minuten voor dit kind (None = zonder), anders = zijn Aanpassing."""
        delen = recept.volgorde(toets, f"{toets.id}:{kind_id}:{poging}")
        a = cls(opslag, kind_id, toets, {"poging": poging, "delen": delen, "nu": 0, "staat": BEZIG, "versie": VERSIE,
                                         "keuzes": keuzes or {}, "begin": klok.iso(), "limiet": limiet, "gebruikt": 0,
                                         "gebeurd": [], "leven": klok.iso(), "loopt": True,
                                         "aanpassing": anders and anders.data(),
                                         "rust": recept.rustpunten(toets, delen) if anders and anders.delen else [],
                                         "onderwerpen": [(r.vaardigheid, r.menu) for r in toets.matrijs.regels]})
        a.meld(GESTART, reden)
        return a

    @classmethod
    def laad(cls, opslag, kind_id, toets, poging=1):
        """De afname zoals ze bewaard is, of None als dit kind nog niet begon."""
        tekst = opslag.algemeen(f"{AFNAME}:{kind_id}:{toets.id}:{poging}")
        try:
            return cls(opslag, kind_id, toets, json.loads(tekst)) if tekst else None
        except Onleesbaar:
            raise
        except (ValueError, KeyError, TypeError, AttributeError) as e:
            raise Onleesbaar(str(e)) from e

    # ---- bewaren ----

    def _sleutel(self, stuk, *rest):
        return ":".join(str(x) for x in (stuk, self.kind_id, self.id, self.poging, *rest))

    def _lees(self, nummer):
        try:
            return Vraagstaat(json.loads(self.opslag.algemeen(self._sleutel(VRAAG, nummer)) or "null"))
        except (ValueError, TypeError, AttributeError) as e:
            raise Onleesbaar(str(e)) from e

    def bewaar(self):
        velden = ("poging", "delen", "nu", "staat", "keuzes", "begin", "einde", "versie", "limiet", "gebruikt", "gebeurd", "leven",
                  "loopt", "onderwerpen", "rust")
        self.opslag.zet_algemeen(self._sleutel(AFNAME), json.dumps({**{v: getattr(self, v) for v in velden}, "aanpassing": self.aanpassing.data()}))

    def bewaar_vraag(self):
        self._bewaard = time.monotonic()
        self.opslag.zet_algemeen(self._sleutel(VRAAG, self.nummer(self.nu)),
                                 json.dumps(vars(self.staat_nu), ensure_ascii=False))

    # ---- welke vraag ----

    @property
    def aantal(self):
        return len(self.nummers)

    @property
    def in_overzicht(self):
        return self.nu >= self.aantal

    def nummer(self, plaats):
        return self.nummers[plaats]

    def vraag(self, plaats):
        """(onderwerp, vraag, niveau) op deze plaats. Een kopie: een scherm schrijft soms iets bij de vraag, en de toets (en haar
        ID) mag nooit veranderen."""
        stuk, v = self._vragen[self.nummer(plaats)]
        return M.onderwerp(self.toets.matrijs.regels[stuk.regel], v.leerjaar), copy.deepcopy(v), stuk.niveau

    @property
    def staat_nu(self):
        return self.staten[self.nummer(self.nu)]

    def standen(self):
        return [self.staten[n].stand for n in self.nummers]

    def leeg(self):
        """De plaatsen waar nog geen antwoord staat."""
        return [i for i, s in enumerate(self.standen()) if s != INGEVULD]

    def ga(self, plaats):
        """Naar een andere vraag (of, met plaats = aantal, naar het overzicht)."""
        self.nu = max(0, min(self.aantal, plaats))
        self.bewaar()

    def is_rust(self):
        """Komt het kind net aan het einde van een deel? Elke pauze komt één keer."""
        klaar = [n for n in self.rust if n <= self.nu]
        self.rust = self.rust[len(klaar):]
        return bool(klaar)

    # ---- de tijd per vraag ----

    def vraag_getoond(self):
        self._sinds = time.monotonic()
        if not self.staat_nu.gezien:
            self.staat_nu.gezien = True
            self.bewaar_vraag()

    def bezig(self):
        """Zoveel seconden is het kind al bezig met de vraag van nu, over alle bezoeken samen."""
        return self.staat_nu.tijd + (time.monotonic() - self._sinds if self._sinds is not None else 0)

    def pauze(self, seconden):
        """Zoveel seconden tellen niet mee."""
        if self._sinds is not None:
            self._sinds += seconden

    def _meet(self):
        self.staat_nu.tijd = self.bezig()
        self._sinds = time.monotonic()

    # ---- wat het kind doet ----

    def begin_vraag(self):
        """De toetsen van de vraag van nu, om opnieuw af te spelen."""
        try:
            return [pak_uit(k) for k in self.staat_nu.toetsen]
        except Onleesbaar:
            self.opnieuw()
            return []

    def typ(self, k, meteen, bladert=False):
        """Een toets in de vraag van nu. meteen = niet alleen een letter of cijfer: nu bewaren. bladert = de toets bladert
        alleen door de tekst: dat verandert het antwoord niet."""
        self.staat_nu.vast += bladert and not self.gewijzigd
        self.staat_nu.toetsen.append(pak(k))
        self._meet()
        if meteen or time.monotonic() - self._bewaard >= BEWAAR_NA:
            self.bewaar_vraag()

    @property
    def gewijzigd(self):
        """Typte het kind iets sinds het laatste antwoord?"""
        return len(self.staat_nu.toetsen) != self.staat_nu.vast

    def antwoord(self, gegeven, goed, diagnose, extra):
        st = self.staat_nu
        nieuw = {"gegeven": gegeven, "goed": bool(goed), "diagnose": None if goed else diagnose, "extra": pak(extra), "uur": klok.iso()}
        if st.antwoord and (st.antwoord["gegeven"], st.antwoord["goed"]) != (gegeven, bool(goed)):
            st.vorige.append(st.antwoord)
        st.antwoord, st.vast = nieuw, len(st.toetsen)
        self.sluit_vraag()

    def geen_antwoord(self):
        """Het kind gaat weg, en wat er nu staat, is geen antwoord (meer)."""
        st = self.staat_nu
        if st.antwoord:
            st.vorige.append(st.antwoord)
            st.antwoord = None
        st.vast = len(st.toetsen)

    def terug_naar_antwoord(self):
        """Het kind verplaatste alleen de cursor en gaat weg: dat telt niet, het vorige antwoord blijft."""
        del self.staat_nu.toetsen[self.staat_nu.vast:]

    def opnieuw(self):
        """De bewaarde toetsen passen niet meer (een andere versie): de vraag staat er leeg, het antwoord blijft."""
        self.staat_nu.toetsen, self.staat_nu.vast = [], 0

    def sluit_vraag(self):
        """Het kind gaat weg van deze vraag."""
        self._meet()
        self._sinds = None
        self.bewaar_vraag()

    def lever_in(self, wat=INGELEVERD_ZELF, reden=""):
        """Klaar: het kind levert in, de tijd is om, of de leraar sluit af."""
        with self.opslag.samen():
            if wat == AFGESLOTEN:   # de leraar, zonder dat het kind eerst weer begon
                self._viel_stil()
            self.staat, self.einde = INGELEVERD, klok.iso()
            self.meld(wat, reden)
            if self.verdient_punten:
                self.opslag.punten_bij(self.kind_id, P.BONUS_TOETS, f"toets ingeleverd: {self.toets.matrijs.titel}", self._beloning)

    @property
    def _beloning(self):
        return f"{TOETSPUNTEN}:{self.id}"

    @property
    def verdient_punten(self):
        """Punten voor het inleveren, nooit voor de score: minstens de helft is ingevuld, en één keer per toets.
        In een klas geen (keuzes["punten"])."""
        return self.keuzes.get("punten", True) and 2 * len(self.leeg()) <= self.aantal and not self.kreeg_punten

    @property
    def kreeg_punten(self):
        return bool(self.opslag.punten_dagen(self.kind_id, self._beloning, "", "9"))

    # ---- toezicht: de tijd en wat er gebeurde ----

    def meld(self, wat, reden="", uur=None, **meer):
        self.gebeurd.append({"wat": wat, "uur": uur or klok.iso(), **({"reden": reden} if reden else {}), **meer})
        self.leven = klok.iso()
        self.loopt = wat != GESTOPT and self.staat == BEZIG
        self.bewaar()

    def leeft(self, seconden, meteen=False):
        """Zoveel seconden toetstijd erbij, en af en toe bewaren dat het kind nog bezig is."""
        self.gebruikt += seconden
        nu = time.monotonic()
        if not meteen and nu - self._hartslag < HARTSLAG:
            return
        self._hartslag, self.leven = nu, klok.iso()
        self.bewaar()
        if self._sinds is not None and self.staat == BEZIG and not self.in_overzicht:
            self._meet()
            self.bewaar_vraag()

    def sliep(self, seconden):
        """Het programma liep een tijd niet (bv. de laptop was dicht): dat is geen toetstijd, maar het verslag zegt het."""
        self.pauze(seconden)
        self.meld(SLIEP, duur=round(seconden))

    def _viel_stil(self):
        """Het venster ging dicht zonder dat het kind stopte of inleverde: het laatste teken van leven telt."""
        if self.loopt and self.leven != klok.iso():
            self.meld(WEG, uur=self.leven)

    def hervat(self, reden):
        if self.loopt:
            self.meld(WEG, uur=self.leven)
        self.meld(HERVAT, reden)

    @property
    def toon_tijd(self):
        return self.keuzes.get("tijd", True)

    def wissel_tijd(self):
        """Het kind verbergt of toont de tijd."""
        self.keuzes["tijd"] = not self.toon_tijd
        self.bewaar()


def pogingen(opslag, id_):
    """[(kind-id, poging)] van elk kind dat deze toets begon."""
    delen = [k.split(":") for k, _ in opslag.algemeen_met(f"{AFNAME}:")]
    return [(kind_id, int(poging)) for _, kind_id, toets, poging in delen if toets == id_]


def van_toets(opslag, id_):
    """De ids van de kinderen die deze toets begonnen."""
    return {kind_id for kind_id, _ in pogingen(opslag, id_)}


def laatste_poging(opslag, kind_id, id_):
    """De hoogste poging van dit kind (1 als het nog niet begon)."""
    return max((int(k.rsplit(":", 1)[1]) for k, _ in opslag.algemeen_met(f"{AFNAME}:{kind_id}:{id_}:")), default=1)
