"""Eén kind maakt één toets: vrij bladeren, overslaan, verbeteren en inleveren.

Van elke vraag apart bewaren we het antwoord, de getypte toetsen (zo komt ook het klad terug: het scherm speelt ze
opnieuw af, zoals bij kern/lopend.py) en de tijd. Alles staat in `algemeen`, los van de gewone antwoorden:
- `toets:<ID>`: de gepubliceerde toets met haar vragen zelf, zodat een update van het programma niets verandert;
- `afname:<kind>:<ID>:<poging>`: waar het kind is;
- `toetsvraag:<kind>:<ID>:<poging>:<vast nummer>`: één vraag.

Bladeren telt vanaf 0, in de volgorde van dit kind; `nummer` geeft het vaste nummer, dat van de oplossingensleutel."""

import copy
import json
import time

from ... import VERSIE
from .. import klok
from ..bewaarvorm import Onleesbaar, pak, pak_uit
from . import matrijs as M
from . import recept

TOETS, AFNAME, VRAAG = "toets", "afname", "toetsvraag"   # het begin van de sleutels in `algemeen`
BEZIG, INGELEVERD = "bezig", "ingeleverd"
INGEVULD, OVERGESLAGEN, NIET_GEZIEN = "ingevuld", "overgeslagen", "niet gezien"
BEWAAR_NA = 1.0          # seconden: letters en cijfers gaan hoogstens zo vaak naar de databank, al de rest meteen


# ---- de gepubliceerde toets -----------------------------------------------------------------------------------

def bewaar_toets(opslag, toets):
    opslag.zet_algemeen(f"{TOETS}:{toets.id}", json.dumps({"versie": VERSIE, "toets": pak(toets)}, ensure_ascii=False))


def laad_toets(opslag, id_):
    """De gepubliceerde toets, of None als ze hier niet staat of niet meer te lezen is."""
    try:
        return pak_uit(json.loads(opslag.algemeen(f"{TOETS}:{id_}") or "null")["toets"])
    except (Onleesbaar, ValueError, KeyError, TypeError):
        return None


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

    def __init__(self, opslag, kind_id, toets, data):
        self.opslag, self.kind_id, self.toets, self.id = opslag, kind_id, toets, toets.id
        self.poging = int(data["poging"])
        self.delen = tuple(tuple(int(n) for n in deel) for deel in data["delen"])   # vaste nummers per deel
        self.nummers = tuple(n for deel in self.delen for n in deel)
        self.nu = int(data["nu"])                       # de plaats van de vraag van nu; `aantal` = het overzicht
        self.staat = str(data["staat"])
        self.keuzes = dict(data["keuzes"])              # hoe het rooster en de tabel stonden toen het kind begon
        self.begin, self.einde = str(data["begin"]), data.get("einde")
        self.versie = str(data["versie"])
        self._vragen = dict(toets.vragen)
        if sorted(self.nummers) != sorted(self._vragen) or not 0 <= self.nu <= len(self.nummers):
            raise Onleesbaar("de afname past niet bij de toets")
        self.staten = {n: self._lees(n) for n in self.nummers}
        self._sinds, self._bewaard = None, 0.0

    @classmethod
    def nieuw(cls, opslag, kind_id, toets, keuzes=None, poging=1):
        delen = recept.volgorde(toets, f"{toets.id}:{kind_id}:{poging}")
        a = cls(opslag, kind_id, toets, {"poging": poging, "delen": delen, "nu": 0, "staat": BEZIG, "versie": VERSIE,
                                         "keuzes": keuzes or {}, "begin": klok.iso()})
        a.bewaar()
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
        velden = ("poging", "delen", "nu", "staat", "keuzes", "begin", "einde", "versie")
        self.opslag.zet_algemeen(self._sleutel(AFNAME), json.dumps({v: getattr(self, v) for v in velden}))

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
        nieuw = {"gegeven": gegeven, "goed": bool(goed), "diagnose": diagnose, "extra": pak(extra), "uur": klok.iso()}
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
        self.bewaar_vraag()

    def lever_in(self):
        self.staat, self.einde = INGELEVERD, klok.iso()
        self.bewaar()
