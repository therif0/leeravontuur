"""Lopende reeksen (1.3.0): een reeks die nog niet af is, kan later verder, ook als het programma onverwacht stopte.

- **Hoogstens MAX_OPEN per kind.** Zijn alle plaatsen vol, dan kiest het kind welke reeks stopt (terminal/schermen/reeksen.py).
- **De pot:** de punten van een reeks wachten tot ze af is (betaal_uit). Alleen als het kind zelf een reeks laat vallen
  (laat_vallen), is de pot weg; haar vragen kunnen dan later weer punten geven (Opslag.al_juist). Kan een reeks niet
  meer open (kapotte gegevens), dan wordt de pot gewoon uitbetaald (Stand.betaal_uit).
- **In één keer:** wie een volle reeks afmaakt zonder zelf te stoppen, krijgt P.BONUS_IN_EEN_KEER.

Bewaard in `algemeen`, in twee stukken per reeks: `reeks:<kind>:<id>` (de vragen, zoals het kind ze zag; verandert
bijna niet) en `stand:<kind>:<id>` (de antwoorden, de pot en de toetsen van de vraag van nu; na elk antwoord). Zo blijft de
pot leesbaar, ook als een vraag niet meer past bij een nieuwe versie van het programma.

De vraag van nu komt terug met haar klad, tips en tweede kans doordat de getypte toetsen bewaard worden; het scherm
speelt ze opnieuw af (Oefenaar.vraag_lus)."""

import json
import time

from . import badges, dagboek, klok, reeks
from . import punten as P
from .bewaarvorm import Onleesbaar, pak, pak_uit
from .getal import met_eenheid
from .onderwerp import ONDERWERPEN
from .opslag import _nieuw_id
from .wiskunde import eenheden as E
from .wiskunde.echt import MatenMetEcht

MAX_OPEN = 5
BIJNA = 2            # zoveel vragen (of minder) te gaan: "bijna klaar!"
MAX_FOUTEN = 3       # zo vaak loopt het programma vast in dezelfde vraag: dan stopt de reeks en krijgt het kind zijn pot
BEWAAR_NA = 1.0      # seconden: letters en cijfers gaan hoogstens zo vaak naar de databank, al de rest meteen
VRAGEN, STAND = "reeks", "stand"


# ---- een onderwerp bewaren -----------------------------------------------------------------

def onderwerp_data(o):
    """Wat er nodig is om dit onderwerp terug te vinden (Maten is een object met de gekozen eenheden)."""
    if isinstance(o, E.Maten):
        return {"maten": "echt" if isinstance(o, MatenMetEcht) else "gewoon", "eenheden": pak(o.eenheden),
                "tabel": bool(o.tabel)}
    return {"id": o.id}


def onderwerp_uit(d):
    if "maten" in d:
        eenheden = pak_uit(d["eenheden"])
        return MatenMetEcht(eenheden) if d["maten"] == "echt" else E.Maten(eenheden, tabel=d["tabel"])
    if d["id"] not in ONDERWERPEN:
        raise Onleesbaar(f"het onderwerp {d['id']} bestaat niet meer")
    return ONDERWERPEN[d["id"]]


def is_volledig(modus, vragen):
    """Een volle reeks (van 10, van 20, of een hele leestekst): alleen die geeft een bonus op het einde."""
    n = len(vragen)
    if (modus, n) in (("reeks", reeks.DOMEIN_AANTAL), ("tabel", reeks.DOMEIN_AANTAL),
                      ("gemengd", reeks.GEMENGD_AANTAL), ("gemengd", reeks.DOMEIN_AANTAL)):
        return True
    return modus == "reeks" and bool(getattr(vragen[0][0], "hele_tekst", False))


# ---- de stand ------------------------------------------------------------------------------

class Stand:
    """Wat er nodig is om een lopende reeks te tonen en de pot uit te betalen, zonder de vragen te lezen."""

    def __init__(self, opslag, kind_id, id_, data):
        self.opslag, self.kind_id, self.id = opslag, kind_id, id_
        self.naam = str(data["naam"])          # bv. "breuken optellen"
        self.modus = str(data["modus"])
        self.totaal = int(data["totaal"])
        self.begin = data.get("begin")         # de oefening zoals App.onthoud_oefening ze bewaart (of None: Herhalen)
        self.volledig = bool(data.get("volledig"))
        self.in_een_keer = bool(data.get("in_een_keer"))
        self.antwoorden = list(data.get("antwoorden") or [])       # per vraag wat het kind deed (al ingepakt)
        self.boekingen = [(int(p), str(r), s) for p, r, s in data.get("boekingen") or []]  # de pot
        self.op_rij = int(data.get("op_rij") or 0)
        self.sessies = [str(s) for s in data.get("sessies") or []]
        self.toetsen = list(data.get("toetsen") or [])             # van de vraag van nu (al ingepakt)
        self.tijd = float(data.get("tijd") or 0)                   # zoveel seconden al bezig met die vraag
        self.plaatswaarden = data.get("plaatswaarden")             # de keuze van het kind toen de vraag begon (#18)
        self.blad = data.get("blad")                               # waar de leestekst openlag toen de vraag begon
        self.leerstof = data.get("leerstof")                       # de stap van de leerstof toen de vraag begon (kern/vervagen.py)
        self.fouten = int(data.get("fouten") or 0)                 # zo vaak liep het programma vast in deze vraag
        self.gewijzigd = str(data.get("gewijzigd") or "")
        self.nieuwe = not self.gewijzigd       # nog nooit bewaard
        self.open = True

    @property
    def gedaan(self):
        return len(self.antwoorden)

    @property
    def pot(self):
        return sum(p for p, _, _ in self.boekingen)

    @property
    def wacht_tekst(self):
        return f"Je reeks wacht op je, met {met_eenheid(self.pot, 'punten')} in de pot." if self.pot else "Je reeks wacht op je."

    @property
    def bijna(self):
        return self.totaal - self.gedaan <= BIJNA

    @property
    def af(self):
        return self.gedaan >= self.totaal

    def sleutel(self, stuk):
        return f"{stuk}:{self.kind_id}:{self.id}"

    def bewaar(self):
        self.gewijzigd = klok.iso()
        velden = ("naam", "modus", "totaal", "begin", "volledig", "in_een_keer", "antwoorden", "boekingen", "op_rij",
                  "sessies", "toetsen", "tijd", "plaatswaarden", "blad", "leerstof", "fouten", "gewijzigd")
        self.opslag.zet_algemeen(self.sleutel(STAND), json.dumps({v: getattr(self, v) for v in velden}, ensure_ascii=False), self._mag_nieuw)
        self.nieuwe = False

    @property
    def _mag_nieuw(self):
        """Een reeks die een 2de venster intussen afmaakte (en uitbetaalde), komt nooit terug. Raakte er eerder iets niet bewaard, dan is ze
        misschien daarom weg, en komt ze er wel weer bij."""
        return self.nieuwe or self.opslag.iets_kwijt

    def wis(self):
        """False als de reeks er al niet meer was (afgemaakt in een 2de venster)."""
        self.open = False
        with self.opslag.samen():
            was_er = self.opslag.verwijder_algemeen(self.sleutel(STAND))
            self.opslag.verwijder_algemeen(self.sleutel(VRAGEN))
        return was_er

    def betaal_uit(self):
        """De pot gaat naar de punten van het kind en de reeks is weg: samen, dus nooit twee keer (ook niet met twee
        vensters open) en nooit verloren (ook niet als de reeks zelf eerder niet bewaard raakte)."""
        with self.opslag.samen():
            if self.wis() or self.opslag.iets_kwijt:
                for punten, reden, sleutel in self.boekingen:
                    self.opslag.punten_bij(self.kind_id, punten, reden, sleutel)

    def laat_vallen(self):
        """Het kind koos zelf om deze reeks te stoppen: de pot is weg, maar haar vragen tellen later weer mee."""
        with self.opslag.samen():
            for s in self.sessies:
                self.opslag.sessie_vervalt(self.kind_id, s)
            self.wis()


def open_reeksen(opslag, kind_id):
    """De lopende reeksen van dit kind, de laatste eerst. Een onleesbare stand (kapotte gegevens) telt niet mee."""
    uit = []
    for sleutel, waarde in opslag.algemeen_met(f"{STAND}:{kind_id}:"):
        try:
            uit.append(Stand(opslag, kind_id, sleutel.rsplit(":", 1)[-1], json.loads(waarde)))
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
    return sorted(uit, key=lambda s: s.gewijzigd, reverse=True)


def vaardigheden(stand):
    """De bewaarde ids van de onderwerpen in deze reeks. Onleesbaar = geen."""
    try:
        d = json.loads(stand.opslag.algemeen(stand.sleutel(VRAGEN)) or "null")
        return {x.get("id", E.OMZETTEN.id) for x in d["onderwerpen"]}
    except (ValueError, KeyError, TypeError, AttributeError):
        return set()


# ---- de reeks met haar vragen --------------------------------------------------------------

class Lopend(Stand):
    """Een lopende reeks met haar vragen: zo speelt de Oefenaar ze. kader = wat het scherm nodig heeft om verder te
    gaan (broodkruimel, titel, leerjaar, niveau, de regel per vraag …); de kern kijkt er niet in."""

    def __init__(self, opslag, kind_id, id_, data, kader, vragen, items=None):
        super().__init__(opslag, kind_id, id_, data)
        self.kader = kader
        self.vragen = list(vragen)   # [(onderwerp, vraag)]; Maten maakt ze pas als ze aan de beurt zijn
        self.items = items           # per vraag het item uit de herhaalbak, of None
        self._bewaard = 0.0

    @classmethod
    def nieuw(cls, opslag, kind_id, naam, modus, vragen, kader, begin=None, items=None):
        """vragen = een lijst (of iets dat zich zo gedraagt en ze pas later maakt: dan komen ze er met voeg bij)."""
        data = {"naam": naam, "modus": modus, "totaal": len(vragen), "begin": begin, "in_een_keer": True,
                "volledig": is_volledig(modus, vragen)}
        r = cls(opslag, kind_id, _nieuw_id(), data, kader, vragen if isinstance(vragen, list) else [], items)
        with opslag.samen():
            r.bewaar_vragen()
            r.bewaar()
        return r

    def bewaar_vragen(self):
        soorten, rij = [], []
        for o, v in self.vragen:
            i = next((i for i, x in enumerate(soorten) if x is o), None)
            if i is None:
                i = len(soorten)
                soorten.append(o)
            rij.append([i, pak(v)])
        self.opslag.zet_algemeen(self.sleutel(VRAGEN), json.dumps(
            {"kader": pak(self.kader), "onderwerpen": [onderwerp_data(o) for o in soorten], "vragen": rij,
             "items": [[i["vaardigheid"], i["onderwerp"]] for i in self.items] if self.items else None},
            ensure_ascii=False), self._mag_nieuw)

    @classmethod
    def laad(cls, stand):
        """De hele reeks bij deze stand, of Onleesbaar."""
        try:
            opslag = stand.opslag
            d = json.loads(opslag.algemeen(stand.sleutel(VRAGEN)) or "null")
            onderwerpen = [onderwerp_uit(x) for x in d["onderwerpen"]]
            vragen = [(onderwerpen[i], pak_uit(v)) for i, v in d["vragen"]]
            items = None
            if d.get("items"):   # zoals ze nu in de herhaalbak staan (None: intussen beheerst)
                nu = {(i["vaardigheid"], i["onderwerp"]): i for i in opslag.herhaalbak(stand.kind_id)}
                items = [nu.get(tuple(i)) for i in d["items"]]
            data = json.loads(opslag.algemeen(stand.sleutel(STAND)))
            r = cls(opslag, stand.kind_id, stand.id, data, pak_uit(d["kader"]), vragen, items)
            if not vragen or r.gedaan >= r.totaal or r.gedaan > len(vragen):
                raise Onleesbaar("de antwoorden passen niet bij de vragen")
            r.resultaten()
            return r
        except Onleesbaar:
            raise
        except Exception as e:  # noqa: BLE001 (vreemde of oude gegevens: de pot wordt uitbetaald)
            raise Onleesbaar(str(e)) from e

    def voeg(self, o, v):
        """Een vraag die pas nu gemaakt is (Maten)."""
        self.vragen.append((o, v))
        self.bewaar_vragen()

    def schrap(self, houden, kader):
        """Het kind leerde sommige vragen nog niet in de klas: alleen deze plaatsen (nummers) blijven, met het kader dat
        daarbij hoort. Het is geen volle reeks meer (geen bonus); blijft er niets over, dan krijgt het kind zijn pot."""
        self.vragen = [self.vragen[i] for i in houden]
        self.items = [self.items[i] for i in houden] if self.items else self.items
        self.kader, self.totaal, self.volledig = dict(self.kader, **kader), len(houden), False
        self.toetsen, self.tijd, self.fouten = [], 0, 0
        with self.opslag.samen():
            if self.af:
                self.betaal_uit()
            else:
                self.bewaar_vragen()
                self.bewaar()

    # ---- wat er tijdens de reeks gebeurt ------------------------------------------------

    def boek(self, punten, reden, sleutel=None):
        """Punten in de pot (kern/sessie.py)."""
        self.boekingen.append((int(punten), reden, sleutel))

    def begin_vraag(self, plaatswaarden, blad=None):
        """De vraag van nu wordt getoond (blad = waar de leestekst nu openligt). Geeft de toetsen om opnieuw af te
        spelen."""
        if not self.toetsen:
            self.plaatswaarden, self.blad = plaatswaarden, blad
        return [pak_uit(k) for k in self.toetsen]

    def toets(self, k, tijd, meteen):
        """Een toets in de vraag van nu. meteen = niet alleen een letter of cijfer: nu bewaren."""
        self.toetsen.append(pak(k))
        self.tijd = tijd
        nu = time.monotonic()
        if meteen or nu - self._bewaard >= BEWAAR_NA:
            self._bewaard = nu
            self.bewaar()

    def opnieuw(self):
        """De vraag van nu begint opnieuw (de toetsen passen niet meer)."""
        self.toetsen, self.tijd = [], 0
        self.bewaar()

    def antwoord(self, r, op_rij):
        """De vraag van nu is nagekeken. r = het resultaat zonder onderwerp en vraag (die staan al bij de vragen). Was
        het de laatste, dan komen de bonussen erbij en wordt de pot uitbetaald. Geeft de bonus "in één keer"."""
        self.antwoorden.append(pak(r))
        self.toetsen, self.tijd, self.fouten, self.op_rij = [], 0, 0, op_rij
        if not self.af:
            self.bewaar()
            return 0
        bonus = 0
        if self.volledig:
            if all(a["goed"] for a in self.antwoorden):
                self.boek(P.BONUS_PERFECT, f"reeks van {self.totaal} zonder fout")
            if self.in_een_keer and self.boekingen:   # niet voor een reeks zonder één juist antwoord
                bonus = P.BONUS_IN_EEN_KEER
                self.boek(bonus, "reeks in één keer")
        with self.opslag.samen():
            if self.volledig:
                badges.reeks_af(self.opslag, self.kind_id, self.in_een_keer)
                dagboek.reeks_af(self.opslag, self.kind_id)
            self.betaal_uit()
        return bonus

    def resultaten(self):
        return [dict(pak_uit(a), o=o, v=v) for a, (o, v) in zip(self.antwoorden, self.vragen)]

    @property
    def bonus_op_spel(self):
        """Verliest het kind de bonus "in één keer" als het nu stopt?"""
        return self.open and self.volledig and self.in_een_keer and self.gedaan > 0

    def onderbreek(self):
        """Het kind stopt zelf (Esc of de broodkruimel). Nog niets beantwoord: dan is er geen reeks om op te wachten."""
        if not self.open:
            return
        if not self.antwoorden:
            self.wis()
        else:
            self.in_een_keer = False
            self.bewaar()

    def liep_vast(self):
        """Het programma liep vast in deze vraag. De tweede keer begint ze opnieuw; blijft het misgaan, dan stopt de
        reeks en krijgt het kind zijn pot (zo blijft nooit een plaats bezet)."""
        if not self.open:
            return
        self.fouten += 1
        if self.fouten >= MAX_FOUTEN:
            self.betaal_uit()
        elif self.fouten > 1:
            self.opnieuw()
        else:
            self.bewaar()
