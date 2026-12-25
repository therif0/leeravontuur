"""Licenties: een tijdslicentie per klant, ondertekend door Solve It Now (werk/licentie.md).

Een licentiesleutel is een tekst die de ouder plakt: `LA1-` + base32 van (de gegevens als JSON + een Ed25519-
handtekening van 64 bytes). Alleen Solve It Now kan sleutels maken (met de geheime sleutel, die alleen op de computer
van de ontwikkelaar staat: tools/licentie_maken.py); het programma kent alleen de publieke sleutel en kan dus alleen
controleren.

De schakelaar: zolang ACTIEF uit staat (en LEERAVONTUUR_LICENTIE niet "1" is), is alles open zoals vroeger. Staat hij
aan en is er geen geldige licentie, dan draait het programma als demo (kern zegt alleen *of*; wat de demo toelaat,
beslissen het leerplan en de schermen). Een licentie nakijken geeft nooit een fout: alles wat niet klopt, is
"geen licentie".
"""

import base64
import json
import os
from dataclasses import dataclass
from datetime import date, timedelta

from . import ed25519, klok
from .getal import met_eenheid

ACTIEF = True   # "actie" van de ontwikkelaar, 25/12/2026
# geen omgevingsvariabele kan de publieke sleutel vervangen: wie dat kon, maakte zijn eigen licenties
PUBLIEKE_SLEUTEL = herstel.PUBLIEKE_SLEUTEL
INGETROKKEN = frozenset()   # de nummers (id) van sleutels die niet meer mogen werken, bv. omdat er een uitlekte
VOORVOEGSEL = "LA1"
WAARSCHUW_DAGEN = 30  # zoveel dagen voor het einde krijgt de ouder een melding
SLEUTEL_OPSLAG = "licentie"
GEZIEN_OPSLAG = "licentie_gezien"  # de laatste datum die het programma zag (wie de klok terugzet, wint niets)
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

    @property
    def altijd(self):
        return self.reden == "geldig" and not self.tot

    @property
    def bijna_op(self):
        return self.reden == "geldig" and not self.altijd and self.dagen_over <= WAARSCHUW_DAGEN


def actief():
    """Staan de licenties aan? (ACTIEF in de code, of LEERAVONTUUR_LICENTIE=1 om te testen.)"""
    return ACTIEF or os.environ.get("LEERAVONTUUR_LICENTIE") == "1"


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
    """De bytes uit een geplakte sleutel (spaties, regeleinden, streepjes en kleine letters mogen), of None."""
    if not isinstance(tekst, str):
        return None
    schoon = "".join(tekst.split()).replace("-", "").upper()
    if not schoon.startswith(VOORVOEGSEL):
        return None
    b32 = schoon[len(VOORVOEGSEL):]
    if not b32:
        return None
    try:
        return base64.b32decode(b32 + "=" * (-len(b32) % 8))
    except (ValueError, TypeError):
        return None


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
    if ruw is None or len(ruw) <= 64:
        return Licentie(False, "onleesbaar")
    bericht, handtekening = ruw[:-64], ruw[-64:]
    if not ed25519.controleer(sleutel, bericht, handtekening):
        return Licentie(False, "vervalst")
    try:
        g = json.loads(bericht.decode("utf-8"))
        van, tot = date.fromisoformat(g.get("van", "2000-01-01")), g["tot"] and date.fromisoformat(g["tot"])   # tot = "": voor altijd
        klant, editie, kinderen = str(g.get("klant", "")), str(g.get("editie", "volledig")), int(g.get("kinderen", 0))
    except (ValueError, KeyError, TypeError, AttributeError):
        return Licentie(False, "onleesbaar")
    dag = vandaag or klok.nu().date()
    gegevens = dict(klant=klant, editie=editie, tot=tot.isoformat() if tot else "", kinderen=kinderen, nummer=str(g.get("id", "")))
    if gegevens["nummer"] in INGETROKKEN:
        return Licentie(False, "ingetrokken", **gegevens)
    if dag < van:
        return Licentie(False, "nog niet geldig", **gegevens)
    if tot and dag > tot:
        return Licentie(False, "verlopen", **gegevens)
    return Licentie(True, "geldig", dagen_over=(tot - dag).days if tot else 0, **gegevens)


# ---- voor het programma (met de opslag) --------------------------------------------------------------------------

def _vandaag(opslag):
    """Vandaag, maar nooit vroeger dan de laatste datum die het programma al zag; die datum wordt bijgewerkt. Ze schuift per
    keer hoogstens SPRONG dagen op: één start met een klok die jaren voorloopt, maakt een licentie niet voorgoed ongeldig."""
    vandaag = klok.nu().date()
    try:
        gezien = date.fromisoformat(opslag.algemeen(GEZIEN_OPSLAG) or "")
    except (ValueError, TypeError):
        gezien = None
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
    lic = controleer(tekst, _vandaag(opslag), publiek)
    if lic.geldig:
        opslag.zet_algemeen(SLEUTEL_OPSLAG, "".join(str(tekst).split()))
    return lic


def uitleg(lic):
    """Een korte zin voor de ouder over deze licentie."""
    if lic.reden == "uitgeschakeld":
        return "Licenties staan uit: alles is open."
    if lic.reden == "geldig":
        wie = f" voor {lic.klant}" if lic.klant else ""
        if lic.altijd:
            return f"Geldige licentie{wie}, voor altijd."
        return f"Geldige licentie{wie}, tot {_datum(lic.tot)} (nog {met_eenheid(lic.dagen_over, 'dagen')})."
    return {"geen": "Er is nog geen licentie: dit is de demo.",
            "onleesbaar": "Dat is geen licentiesleutel. Kijk of je ze helemaal gekopieerd hebt.",
            "vervalst": "Deze licentiesleutel klopt niet.",
            "ingetrokken": "Deze licentiesleutel werkt niet meer. Vraag een nieuwe aan Solve It Now.",
            "verlopen": f"Deze licentie liep af op {_datum(lic.tot)}: dit is de demo.",
            "nog niet geldig": "Deze licentie is nog niet geldig.",
            "geen publieke sleutel": "In dit programma is nog geen licentie mogelijk."}.get(lic.reden, lic.reden)


def looptijd(lic):
    """Tot wanneer een geldige licentie loopt."""
    return "voor altijd" if lic.altijd else f"tot en met {_datum(lic.tot)}"


def _datum(iso):
    try:
        return klok.datum(date.fromisoformat(iso))
    except (ValueError, TypeError):
        return iso
