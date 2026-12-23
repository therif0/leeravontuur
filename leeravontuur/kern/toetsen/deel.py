"""Een toets delen met een andere computer (werk/toetsen.md, "Delen"): als deelcode of als toetsbestand.

- De **deelcode** is het recept: kort genoeg voor een mail. De andere computer maakt de vragen opnieuw en rekent de vingerafdruk na;
  maakt hij een vraag anders, dan weigert hij (recept.AndereVragen).
- Het **toetsbestand** bevat de vragen zelf en werkt dus ook in een andere versie.
Allebei zijn ze de oplossingensleutel: ze zijn voor de leraar, nooit voor een kind. Er staat niets in over een kind of een
wachtwoord. De titel en het ID blijven altijd die van de maker."""

import base64
import binascii
import json
import re
import zlib

from ... import VERSIE
from .. import klok
from ..bewaarvorm import Onleesbaar, pak, pak_uit
from ..paden import documenten_map, vindplaatsen
from . import publicatie as PB
from . import recept
from . import matrijs as M
from .recept import ReceptFout

CODE, BESTAND = "LT1-", "LEERAVONTUUR-TOETS-1\n"     # waarmee ze beginnen; een nieuwe vorm = een nieuw nummer
EINDE = ".toets"
GROOTST = 8_000_000                                 # tekens: groter is geen toets (en maakt de computer niet vast)
STUURTEKEN = re.compile(r"[\x00-\x09\x0b-\x1f\x7f-\x9f\u202a-\u202e\ud800-\udfff]")   # alles behalve een nieuwe regel
GEEN_CODE = "Dit is geen deelcode, of er ontbreekt een stuk."
GEEN_BESTAND = "Dit is geen toetsbestand, of het is beschadigd."


# ---- inpakken ----------------------------------------------------------------------------------------------------------

def dicht(gegevens):
    return base64.urlsafe_b64encode(zlib.compress(json.dumps(gegevens, ensure_ascii=False, separators=(",", ":")).encode(), 9)).decode()


def open_(tekst, fout):
    """De gegevens terug, of ReceptFout. Wat van buiten komt, mag groot noch vreemd zijn."""
    try:
        uit = zlib.decompressobj()
        data = uit.decompress(base64.b64decode(tekst, altchars=b"-_", validate=True), GROOTST)
        if not uit.eof:
            raise ReceptFout(fout)
        return json.loads(data.decode())
    except (binascii.Error, zlib.error, ValueError, RecursionError) as e:
        raise ReceptFout(fout) from e


def gewoon(x):
    """Alleen tekst die een scherm mag tonen: geen stuurtekens."""
    if isinstance(x, str):
        return not STUURTEKEN.search(x)
    if isinstance(x, dict):
        return all(gewoon(k) and gewoon(w) for k, w in x.items())
    return all(gewoon(y) for y in x) if isinstance(x, list) else True


# ---- de deelcode ---------------------------------------------------------------------------------------------------------

def code(publicatie):
    return CODE + dicht([recept.naar_recept(publicatie.toets), publicatie.variant_van]).rstrip("=")


def is_code(tekst):
    return "".join((tekst or "").split()).startswith(CODE)


def van_code(tekst):
    """De Publicatie uit een deelcode (nog niet bewaard). Spaties en regeleinden uit een mail tellen niet. ReceptFout of
    AndereVragen, met een melding voor de leraar."""
    kaal = "".join((tekst or "").split())
    if not kaal.startswith(CODE):
        raise ReceptFout(GEEN_CODE)
    kaal = kaal[len(CODE):]
    gegevens = open_(kaal + "=" * (-len(kaal) % 4), GEEN_CODE)
    if not (isinstance(gegevens, list) and len(gegevens) == 2 and isinstance(gegevens[0], dict)):
        raise ReceptFout(GEEN_CODE)
    return PB.Publicatie(recept.van_recept(gegevens[0]), variant_van=id_of_leeg(gegevens[1]), gemaakt=klok.iso(), versie=gegevens[0]["versie"])


def id_of_leeg(x):
    return x if isinstance(x, str) and re.fullmatch(f"[A-Z0-9]{{{recept.ID_LENGTE}}}", x) else ""


# ---- het toetsbestand ------------------------------------------------------------------------------------------------------

def bestand(publicatie):
    """De tekst van het toetsbestand."""
    return BESTAND + dicht({"id": publicatie.id, "variant_van": publicatie.variant_van, "versie": publicatie.versie,
                             "toets": pak(publicatie.toets)}) + "\n"


def van_bestand(tekst):
    """De Publicatie uit een toetsbestand (nog niet bewaard), of ReceptFout."""
    tekst = tekst.replace("\r\n", "\n")
    if not tekst.startswith(BESTAND):
        raise ReceptFout(GEEN_BESTAND)
    d = open_(tekst[len(BESTAND):].strip(), GEEN_BESTAND)
    try:
        if not gewoon(d):
            raise ReceptFout(GEEN_BESTAND)
        try:
            toets = pak_uit(d["toets"])
            kent = isinstance(toets, recept.Toets) and all(M.doet_mee(r) for r in toets.matrijs.regels)
        except Onleesbaar:
            kent = False
        if not kent and recept.is_nieuwer(d["versie"]):
            raise ReceptFout(f"Dit bestand is gemaakt met {d['versie']}. Jij hebt {VERSIE}. Werk eerst bij.")
        if not kent or toets.id != d["id"]:
            raise ReceptFout(GEEN_BESTAND)
        return PB.Publicatie(toets, variant_van=id_of_leeg(d["variant_van"]), gemaakt=klok.iso(), versie=str(d["versie"]))
    except ReceptFout:
        raise
    except (KeyError, IndexError, TypeError, ValueError, AttributeError, RecursionError) as e:
        raise ReceptFout(GEEN_BESTAND) from e


def bewaar_bestand(publicatie, map_=None):
    """Schrijft het toetsbestand (standaard in Documenten › Leeravontuur) en geeft het pad. Mag OSError geven."""
    map_ = map_ or documenten_map()
    map_.mkdir(parents=True, exist_ok=True)
    naam = re.sub(r"[^\w\- ]", "", PB.naam(publicatie).replace(" · ", " ")).strip() or "Toets"
    pad = map_ / f"{naam} ({publicatie.id}){EINDE}"
    pad.write_text(bestand(publicatie), encoding="ascii", newline="\n")
    return pad


def lees_bestand(pad):
    """De Publicatie in dit bestand, of ReceptFout."""
    try:
        if pad.stat().st_size > GROOTST:
            raise ReceptFout(GEEN_BESTAND)
        return van_bestand(pad.read_text(encoding="ascii"))
    except (OSError, ValueError) as e:
        raise e if isinstance(e, ReceptFout) else ReceptFout(GEEN_BESTAND) from e


def bestanden():
    """De toetsbestanden waar een leraar ze zou zetten of downloaden, het nieuwste eerst."""
    uit = {}
    for map_ in vindplaatsen():
        try:
            uit.update({p.resolve(): p.stat().st_mtime for p in map_.glob(f"*{EINDE}")})
        except OSError:
            continue
    return sorted(uit, key=lambda p: (-uit[p], p.name))


def voeg_toe(opslag, publicatie):
    """Bewaart een toets van iemand anders bij de eigen toetsen. Staat ze er al, dan blijft die (met haar uur). Geeft de Publicatie."""
    if al := PB.laad(opslag, publicatie.id):
        return al
    PB.bewaar(opslag, publicatie)
    return publicatie
