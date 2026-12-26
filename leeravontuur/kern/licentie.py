"""Licenties: een tijdslicentie per klant, ondertekend door Solve It Now (werk/licentie.md).

Een licentiesleutel is een tekst die de ouder plakt: `LA1-` + base32 van (de gegevens als JSON + een Ed25519-
handtekening van 64 bytes). Alleen Solve It Now kan sleutels maken (met de geheime sleutel, die alleen op de computer
van de ontwikkelaar staat: tools/licentie_maken.py); het programma kent alleen de publieke sleutel en kan dus alleen
controleren.

De licenties staan aan (ACTIEF). Is er geen geldige licentie, dan kiest de gebruiker de demo of voert hij een sleutel in
(schermen/demo.py); wat al bewaard was, blijft te bekijken. Een licentie nakijken geeft nooit een fout: alles wat niet klopt, is
"geen licentie".
"""

import base64
import json
import re
from dataclasses import dataclass
from datetime import date, timedelta

from .. import MAILADRES
from . import ed25519, herstel, klok
from .getal import met_eenheid

ACTIEF = True   # "actie" van de ontwikkelaar, 25/12/2026
# geen omgevingsvariabele kan de publieke sleutel vervangen: wie dat kon, maakte zijn eigen licenties
PUBLIEKE_SLEUTEL = herstel.PUBLIEKE_SLEUTEL
INGETROKKEN = frozenset()   # de nummers (id) van sleutels die niet meer mogen werken, bv. omdat er een uitlekte
VOORVOEGSEL = "LA1"
WAARSCHUW_DAGEN = 30  # zoveel dagen voor het einde staat er een melding
UITSTEL = 14   # zoveel dagen na het einde werkt alles nog, met dezelfde melding (de ontwikkelaar, 26/12)
HANDTEKENING = 64   # bytes
SLEUTEL_OPSLAG = "licentie"
GEZIEN_OPSLAG = "licentie_gezien"  # de laatste datum die het programma met deze sleutel zag (wie de klok terugzet, wint niets)
SPRONG = 7   # dagen


@dataclass(frozen=True)
class Licentie:
    geldig: bool
    reden: str  # "uitgeschakeld", "geldig", "geen", "onleesbaar", "vervalst", "ingetrokken", "verlopen", "nog niet geldig", "geen publieke sleutel"
    klant: str = ""
    editie: str = ""
    tot: str = ""  # leeg bij een geldige licentie = voor altijd
    kinderen: int = 0  # 0 = geen grens
    dagen_over: int = 0
    nummer: str = ""
    van: str = ""

    @property
    def altijd(self):
        return self.reden == "geldig" and not self.tot

    @property
    def bijna_op(self):
        return self.reden == "geldig" and not self.altijd and self.dagen_over <= WAARSCHUW_DAGEN


def actief():
    """Staan de licenties aan? Alleen de code beslist: geen omgevingsvariabele zet ze uit."""
    return ACTIEF


def _publiek(publiek):
    if publiek is not None:
        return publiek
    return bytes.fromhex(PUBLIEKE_SLEUTEL) if PUBLIEKE_SLEUTEL else None


# ---- de sleutel als tekst ------------------------------------------------------------------------------------

def _naar_tekst(ruw):
    b32 = base64.b32encode(ruw).decode("ascii").rstrip("=")
    blokken = [b32[i:i + 5] for i in range(0, len(b32), 5)]
    return "-".join([VOORVOEGSEL, *blokken])


def _uit_tekst(tekst):
    """De bytes uit een geplakte sleutel, of None. Alleen letters en cijfers tellen: spaties, regeleinden, > uit een mail,
    aanhalingstekens en onzichtbare tekens mogen ertussen staan, en er mag tekst voor en na de sleutel staan. De handtekening
    bewaakt dat er niets aan de sleutel zelf veranderde."""
    if not isinstance(tekst, str):
        return None
    schoon, eerste = re.sub(r"[^0-9A-Z]", "", tekst.upper()), None
    for begin in re.finditer(VOORVOEGSEL, schoon):
        ruw, volledig = _ontcijfer(re.match(r"[A-Z2-7]*", schoon[begin.end():])[0])
        if volledig:
            return ruw
        eerste = eerste or ruw
    return eerste


def _ontcijfer(b32):
    """(de bytes, staat de hele sleutel erin?). De gegevens zeggen zelf waar ze stoppen; daarna komt de handtekening, en wat nog volgt,
    hoort er niet bij."""
    while len(b32) % 8 not in (0, 2, 4, 5, 7):   # zo lang kan base32 niet zijn: er staat nog een letter van iets anders achter
        b32 = b32[:-1]
    ruw = base64.b32decode(b32 + "=" * (-len(b32) % 8))
    try:
        einde = json.JSONDecoder().raw_decode(ruw.decode("latin-1"))[1] + HANDTEKENING   # latin-1: 1 teken = 1 byte
    except ValueError:
        return ruw or None, False
    return ruw[:einde], len(ruw) >= einde


def maak_sleutel(geheim, gegevens):
    """Een licentiesleutel (tekst) voor deze gegevens, ondertekend met de geheime sleutel. Alleen voor
    tools/licentie_maken.py en de tests: de geheime sleutel zit nooit in het programma."""
    bericht = json.dumps(gegevens, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return _naar_tekst(bericht + ed25519.onderteken(geheim, bericht))


def controleer(tekst, vandaag=None, publiek=None):
    """Een licentiesleutel nakijken op een datum (standaard vandaag). Geeft een Licentie, nooit een fout."""
    sleutel = _publiek(publiek)
    if sleutel is None:
        return Licentie(False, "geen publieke sleutel")
    if not tekst or not str(tekst).strip():
        return Licentie(False, "geen")
    ruw = _uit_tekst(tekst)
    if ruw is None or len(ruw) <= HANDTEKENING:
        return Licentie(False, "onleesbaar")
    bericht, handtekening = ruw[:-HANDTEKENING], ruw[-HANDTEKENING:]
    if not ed25519.controleer(sleutel, bericht, handtekening):
        return Licentie(False, "vervalst")
    try:
        g = json.loads(bericht.decode("utf-8"))
        van, tot = date.fromisoformat(g.get("van", "2000-01-01")), g["tot"] and date.fromisoformat(g["tot"])   # tot = "": voor altijd
        klant, editie, kinderen = str(g.get("klant", "")), str(g.get("editie", "volledig")), int(g.get("kinderen", 0))
    except (ValueError, KeyError, TypeError, AttributeError):
        return Licentie(False, "onleesbaar")
    dag = vandaag or klok.nu().date()
    gegevens = dict(klant=klant, editie=editie, tot=tot.isoformat() if tot else "", kinderen=kinderen, nummer=str(g.get("id", "")), van=van.isoformat())
    if gegevens["nummer"] in INGETROKKEN:
        return Licentie(False, "ingetrokken", **gegevens)
    if dag < van:
        return Licentie(False, "nog niet geldig", **gegevens)
    if tot and dag > _laatste_dag(tot):
        return Licentie(False, "verlopen", **gegevens)
    return Licentie(True, "geldig", dagen_over=(tot - dag).days if tot else 0, **gegevens)


def _laatste_dag(tot):
    return tot + timedelta(days=UITSTEL)


def volledig(tekst):
    """Staat er een hele, echte sleutel in deze tekst (ook al is ze verlopen)? Een geplakte tekst kan over meer regels lopen."""
    return controleer(tekst).reden not in ("geen", "onleesbaar", "vervalst")


# ---- voor het programma (met de opslag) --------------------------------------------------------------------------

def _vandaag(opslag):
    """Vandaag, maar nooit vroeger dan de laatste datum die het programma met de bewaarde sleutel zag; die datum wordt bijgewerkt. Ze
    schuift per keer hoogstens SPRONG dagen op: één start met een klok die jaren voorloopt, maakt een licentie niet voorgoed ongeldig.
    Zonder bewaarde sleutel is er niets te onthouden."""
    vandaag = klok.nu().date()
    try:
        gezien = date.fromisoformat(opslag.algemeen(GEZIEN_OPSLAG) or "")
    except (ValueError, TypeError):
        gezien = None
    if not opslag.algemeen(SLEUTEL_OPSLAG):
        return vandaag
    if gezien is not None and gezien > vandaag:
        return gezien
    if gezien != vandaag:
        nu = vandaag if gezien is None else min(vandaag, gezien + timedelta(days=SPRONG))
        opslag.zet_algemeen(GEZIEN_OPSLAG, nu.isoformat())
    return vandaag


def status(opslag, publiek=None):
    """De licentie van deze installatie. Uitgeschakeld = alles open (geldig, reden "uitgeschakeld")."""
    if not actief():
        return Licentie(True, "uitgeschakeld")
    return controleer(opslag.algemeen(SLEUTEL_OPSLAG), _vandaag(opslag), publiek)


def bewaar(opslag, tekst, publiek=None):
    """Een geplakte sleutel nakijken en, als ze geldig is, bewaren. Geeft de Licentie (ook als ze niet geldig is)."""
    nu, vroeger = klok.nu().date(), controleer(opslag.algemeen(SLEUTEL_OPSLAG), publiek=publiek)
    lic = controleer(tekst, nu, publiek)
    if vroeger.van and (lic.nummer == vroeger.nummer or lic.van <= vroeger.van):   # geen nieuwere sleutel dan de bewaarde: de onthouden datum telt mee
        return _bewaar(opslag, tekst, controleer(tekst, _vandaag(opslag), publiek))
    return _bewaar(opslag, tekst, lic, vanaf=nu)


def _bewaar(opslag, tekst, lic, vanaf=None):
    """vanaf = de eerste sleutel, of een nieuwere: het onthouden van de datum begint opnieuw."""
    if lic.geldig:
        with opslag.samen():
            opslag.zet_algemeen(SLEUTEL_OPSLAG, _naar_tekst(_uit_tekst(tekst)))
            if vanaf:
                opslag.zet_algemeen(GEZIEN_OPSLAG, vanaf.isoformat())
    return lic


def melding(lic):
    """Eén regel als de licentie bijna afloopt, of afliep en nog even werkt; anders ""."""
    if not lic.bijna_op:
        return ""
    if lic.dagen_over < 0:
        return f"De licentie liep af op {_datum(lic.tot)}. Oefenen kan nog tot en met {_datum(_laatste_dag(date.fromisoformat(lic.tot)).isoformat())}."
    return f"De licentie loopt af op {_datum(lic.tot)} (nog {met_eenheid(lic.dagen_over, 'dagen')})."


def _verlopen(lic):
    """Klopt de klok niet, dan ziet de ouder het hier: anders zoekt niemand de oorzaak daar."""
    nu = klok.nu().date()
    if lic.tot and nu <= _laatste_dag(date.fromisoformat(lic.tot)):
        return f"De klok van deze computer liep ooit voor. Mail naar {MAILADRES}: je krijgt een nieuwe sleutel."
    return f"Deze licentie liep af op {_datum(lic.tot)}. Volgens deze computer is het vandaag {klok.datum(nu)}."


def uitleg(lic):
    """Een korte zin voor de ouder over deze licentie."""
    if lic.reden == "uitgeschakeld":
        return "Licenties staan uit: alles is open."
    if lic.reden == "geldig":
        wie = f" voor {lic.klant}" if lic.klant else ""
        if lic.altijd:
            return f"Geldige licentie{wie}, voor altijd."
        if lic.dagen_over < 0:
            return melding(lic)
        return f"Geldige licentie{wie}, tot {_datum(lic.tot)} (nog {met_eenheid(lic.dagen_over, 'dagen')})."
    return {"geen": "Er is nog geen licentie: dit is de demo.",
            "onleesbaar": "Dat is geen licentiesleutel. Kijk of je ze helemaal gekopieerd hebt.",
            "vervalst": "Deze licentiesleutel klopt niet.",
            "ingetrokken": "Deze licentiesleutel werkt niet meer. Vraag een nieuwe aan Solve It Now.",
            "verlopen": _verlopen(lic) if lic.reden == "verlopen" else "",
            "nog niet geldig": f"Deze licentie begint op {_datum(lic.van)}. Volgens deze computer is het vandaag {klok.datum(klok.nu().date())}.",
            "geen publieke sleutel": "In dit programma is nog geen licentie mogelijk."}.get(lic.reden, lic.reden)


def looptijd(lic):
    """Tot wanneer de licentie loopt."""
    if lic.reden == "geen":
        return "nog geen licentie"
    return "voor altijd" if lic.altijd else f"tot en met {_datum(lic.tot)}"


def _datum(iso):
    try:
        return klok.datum(date.fromisoformat(iso))
    except (ValueError, TypeError):
        return iso
