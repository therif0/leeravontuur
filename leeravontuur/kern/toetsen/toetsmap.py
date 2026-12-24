"""Een toets in een klas: één toetsmap voor alle computers (een gedeelde map van de school, of een USB-stick).

In de map staan 4 soorten bestanden, elk van één schrijver, zodat 20 computers elkaar nooit overschrijven:
- `<ID>.klas`: de toets, haar uur en haar gehashte toetswachtwoord. Geschreven door de leraar.
- `<ID>-<kind>-<poging>.werk`: wat een kind maakte. Geschreven door zijn computer: bij het begin, bij het stoppen en bij het inleveren.
- `<ID>-<kind>-<poging>.terug`: wat de leraar ermee deed (verbeterd, vrijgegeven, mag opnieuw). De computer van het kind haalt dat op;
  pas dan telt de toets daar mee.
- `<ID>.kopie`: elke toets die de leraar maakt, vanzelf. Een reservekopie, en een kind kan ze op elke computer openen. Ze heeft geen
  toetswachtwoord: ze start met dat van ouder/leraar op die computer (terminal/toezicht.py). Is de toets gewist, dan opent niemand ze nog, maar
  de leraar kan ze terughalen. Haar naam zegt niets over de toets, want kinderen zien de map misschien ook.

De computer van de leraar zet elk .werk in zijn eigen databank, bij een kind "van elders" (Opslag.gast): zo werkt het verslag er
precies zoals bij een kind op deze computer. Is de map er even niet, dan gaat er niets verloren: `POST` onthoudt wat al verstuurd is, en
bij de volgende start probeert het programma opnieuw. De inhoud is onleesbaar voor wie een bestand gewoon opent; een kluis is dat niet."""

import hashlib
import json
import os
import re
import threading
import uuid
from datetime import datetime, timedelta
from pathlib import Path

from .. import klok, leerjaren
from ..bewaarvorm import Onleesbaar, pak
from . import afname as AF
from . import deel as DL
from . import publicatie as PB
from . import resultaat as RS
from . import verslag as VS

MAP = "toetsmap"                       # de sleutel in `algemeen`; LEERAVONTUUR_TOETSMAP gaat voor (ICT)
VELDEN = ("van", "tot", "wachtwoord", "gemaakt", "versie", "variant_van", "meteen", "aanpassingen")   # wat er naast de vragen in .klas staat
POST = "toetspost"                     # toetspost:<kind>:<ID>:<poging> = een afdruk van wat laatst verstuurd is
KOP = "LEERAVONTUUR-KLAS-1\n"
MINSTENS = 10                          # tekens in een toetswachtwoord
WACHT = 5.0                            # seconden: langer wachten we nooit op een netwerkmap
NAAM = 20                              # tekens, met het klasnummer erbij
BLIJF_KIJKEN = timedelta(days=60)      # zolang kan de leraar na het vrijgeven nog een nieuwe poging geven
_NAAM = re.compile(r"([A-Z0-9]{5})-([0-9a-f-]{36})-(\d{1,3})\.werk")
WEG = "De toetsmap is er nu niet. Kijk of de stick erin zit, of de computer op het netwerk is."


class MapWeg(OSError):
    """De toetsmap is niet ingesteld of niet te bereiken."""


# ---- de map ------------------------------------------------------------------------------------------------------------------

def map_van(opslag):
    """Het pad, of None als er geen toetsmap is ingesteld."""
    pad = os.environ.get("LEERAVONTUUR_TOETSMAP") or opslag.algemeen(MAP)
    return Path(pad) if pad else None


def van_ict():
    return bool(os.environ.get("LEERAVONTUUR_TOETSMAP"))


def zet_map(opslag, pad):
    if pad:
        opslag.zet_algemeen(MAP, str(pad))
    else:
        opslag.verwijder_algemeen(MAP)


def _op_tijd(doe, *args):
    """doe(*args) op de achtergrond, hoogstens WACHT seconden: een netwerkmap die weg is, houdt het programma niet tegen."""
    uit = []

    def werk():
        try:
            uit.append((doe(*args), None))
        except OSError as e:
            uit.append((None, e))
    draad = threading.Thread(target=werk, daemon=True)
    draad.start()
    draad.join(WACHT)
    if not uit:
        raise MapWeg(WEG)
    if uit[0][1]:
        raise MapWeg(WEG) from uit[0][1]
    return uit[0][0]


def _schrijf(map_, naam, gegevens):
    """In één keer op zijn plaats: een andere computer leest nooit een half bestand."""
    def doe():
        if not map_.is_dir():
            raise FileNotFoundError(map_)
        tijdelijk = map_ / f"{naam}.{os.getpid()}.tmp"
        tijdelijk.write_bytes((KOP + DL.dicht(gegevens)).encode("ascii"))     # bytes: Windows zou de regeleinden veranderen
        os.replace(tijdelijk, map_ / naam)
    _op_tijd(doe)


def _lees(map_, patroon="", namen=()):
    """{bestandsnaam: gegevens} van de bestanden die zo heten; None = niet te lezen."""
    def doe():
        if not map_.is_dir():
            raise FileNotFoundError(map_)
        paden = sorted(map_.glob(patroon)) if patroon else [p for n in namen if (p := map_ / n).is_file()]
        return {p.name: p.read_bytes() for p in paden if p.stat().st_size <= DL.GROOTST}
    return {naam: _ontcijfer(ruw) for naam, ruw in _op_tijd(doe).items()}


def _ontcijfer(ruw):
    try:
        tekst = ruw.decode("ascii")
        d = DL.open_(tekst[len(KOP):].strip(), "") if tekst.startswith(KOP) else None
        return d if isinstance(d, dict) and DL.gewoon(d) else None
    except ValueError:
        return None


def probeer_map(pad):
    """Kan dit programma in deze map lezen en schrijven? MapWeg als het niet lukt."""
    pad, naam = Path(pad), f"proef-{uuid.uuid4()}.tmp"     # elke computer een eigen naam: ze proberen misschien samen
    _schrijf(pad, naam, {})
    _op_tijd(lambda: (pad / naam).unlink())


# ---- de toets ------------------------------------------------------------------------------------------------------------------

def zet_klaar(opslag, publicatie):
    """Deze toets in de map zetten, met haar uur, wachtwoord en aanpassingen van nu, en ze hier bewaren als klastoets. MapWeg als het
    niet lukt: dan verandert er niets."""
    map_, p = map_van(opslag), PB.replace(publicatie, klas=True, eigen=True, kopie="")
    if map_ is None:
        raise MapWeg(WEG)
    _schrijf(map_, f"{p.id}.klas", _gegevens(p))
    PB.bewaar(opslag, p)
    return p


def _gegevens(p):
    return {"id": p.id, **{v: getattr(p, v) for v in VELDEN}, "toets": pak(p.toets)}


def _publicatie(d, id_, **velden):
    """De toets in deze gegevens uit de map, of None als ze niet klopt."""
    p = d and PB.lees(json.dumps({**{v: d.get(v, "") for v in VELDEN}, "toets": d.get("toets"), **velden}))
    return p if p and p.id == id_ else None


def zoek(opslag, id_):
    """De toets met dit ID, zoals ze nu in de map staat en meteen bewaard op deze computer. Is de map er niet of staat ze er niet in, dan
    zoals ze hier al stond, of None. De computer van de leraar heeft zelf de laatste stand."""
    al, map_ = PB.laad(opslag, id_), map_van(opslag)
    if map_ is None or al and al.eigen or not DL.id_of_leeg(id_):
        return al
    try:
        gevonden = _lees(map_, namen=[f"{id_}.klas", f"{id_}.kopie"])
    except MapWeg:
        return al
    d = gevonden.get(f"{id_}.klas") or gevonden.get(f"{id_}.kopie")
    p = _publicatie(d, id_, klas=True, eigen=False) if d and not d.get("gewist") else None
    if not p:
        return al
    PB.bewaar(opslag, p)
    return p


def haal_weg(opslag, publicatie):
    """Niemand opent de toets nog uit de map; haar kopie blijft voor de leraar. Is de map er niet, dan geeft dit MapWeg."""
    map_, naam = map_van(opslag), f"{publicatie.id}.kopie"
    if map_ is not None:
        if d := _lees(map_, namen=[naam]).get(naam):
            _schrijf(map_, naam, {**d, "gewist": True})
        _op_tijd(lambda: (map_ / f"{publicatie.id}.klas").unlink(missing_ok=True))


# ---- de reservekopie ---------------------------------------------------------------------------------------------------------

def in_de_map(opslag, p):
    """Kan er van deze toets iets in de toetsmap staan: zijzelf, of het werk van een kind?"""
    return p.klas or bool(p.kopie) and p.kopie == str(map_van(opslag))


def kopieer(opslag):
    """Een kopie in de map van elke eigen toets die er nog geen heeft, of die veranderde. Eén keer: wie een kopie zelf wist, krijgt ze niet
    terug. MapWeg als de map er niet is; dan lukt het de volgende keer."""
    if (map_ := map_van(opslag)) is None:
        return
    for p in PB.alle(opslag):
        if p.eigen and p.kopie != str(map_):
            _schrijf(map_, f"{p.id}.kopie", {**_gegevens(p), "klas": p.klas})
            PB.verander(opslag, p, kopie=str(map_))


def kopieen(opslag):
    """De toetsen in de map die niet op deze computer staan, de nieuwste eerst. MapWeg als de map er niet is."""
    if (map_ := map_van(opslag)) is None:
        return []
    lijst = [_publicatie(d, naam.removesuffix(".kopie"), klas=bool(d.get("klas"))) for naam, d in _lees(map_, "*.kopie").items() if d]
    return sorted((p for p in lijst if p and not PB.laad(opslag, p.id)), key=lambda p: p.gemaakt, reverse=True)


# ---- een kind van een andere computer --------------------------------------------------------------------------------------

def gast(opslag, naam, nummer, leerjaar):
    """Het kind dat hier geen account heeft: voornaam en klasnummer. Kwam het hier al, dan is het dezelfde."""
    einde = f" ({int(nummer)})"
    voluit = naam.strip()[:NAAM - len(einde)].strip() + einde
    al = next((k for k in opslag.gasten() if k.naam.lower() == voluit.lower()), None)
    return al or opslag.gast(voluit, leerjaar)


# ---- van het kind naar de leraar ---------------------------------------------------------------------------------------------

def _werk(opslag, r):
    """Alles van deze poging, voor het .werk-bestand."""
    af = r.afname
    begin = f"{af.kind_id}:{af.id}:{af.poging}"
    return {"id": af.id, "kind": af.kind_id, "naam": r.kind.naam, "leerjaar": r.kind.leerjaar, "poging": af.poging,
            "afname": opslag.algemeen(f"{AF.AFNAME}:{begin}"), "resultaat": opslag.algemeen(f"{RS.RESULTAAT}:{begin}") or "",
            "vragen": {str(n): opslag.algemeen(f"{AF.VRAAG}:{begin}:{n}") or "null" for n in af.nummers}}


def _terug(r):
    return {"id": r.toets.id, "verbeterd": {str(n): v for n, v in r.verbeterd.items()}, "vrijgegeven": r.vrijgegeven, "opnieuw": r.opnieuw}


def verstuur(opslag, r):
    """Zet in de map wat er sinds de vorige keer veranderde: het werk van een kind op deze computer, of wat de leraar deed bij een
    kind van elders. False = het lukte niet, later opnieuw."""
    map_, elders = map_van(opslag), opslag.van_elders(r.kind.id)
    gegevens = _terug(r) if elders else _werk(opslag, r)
    sleutel = f"{POST}:{r.kind.id}:{r.toets.id}:{r.afname.poging}"
    afdruk = hashlib.sha256(json.dumps(gegevens, sort_keys=True).encode()).hexdigest()[:16]
    if opslag.algemeen(sleutel) == afdruk:
        return True
    if map_ is None:
        return False
    try:
        _schrijf(map_, f"{r.toets.id}-{r.kind.id}-{r.afname.poging}.{'terug' if elders else 'werk'}", gegevens)
    except MapWeg:
        return False
    opslag.zet_algemeen(sleutel, afdruk)
    return True


# ---- van de leraar naar het kind ---------------------------------------------------------------------------------------------

def _neem_terug(r, d):
    """Wat de leraar deed met het werk van een kind op deze computer: pas nu telt het hier mee."""
    if not (r.ingeleverd and d and d.get("id") == r.toets.id):
        return
    try:
        verbeterd = {int(n): {"hoe": v["hoe"], "reden": str(v["reden"]), "uur": str(v["uur"])} for n, v in d["verbeterd"].items()}
        vrij, opnieuw = d["vrijgegeven"], str(d["opnieuw"])
    except (KeyError, TypeError, ValueError, AttributeError):
        return
    if any(n not in r.afname.staten or v["hoe"] not in (RS.GOED, RS.HALF, RS.FOUT) for n, v in verbeterd.items()):
        return
    if vrij and not r.vrijgegeven:
        r.verbeterd = verbeterd
        r.geef_vrij()
    if opnieuw != r.opnieuw:
        r.mag_opnieuw(opnieuw)


def _wacht_nog(r):
    """Kan er voor deze poging nog iets van de leraar komen?"""
    if r.afname.poging != AF.laatste_poging(r.opslag, r.kind.id, r.toets.id) or r.opnieuw:
        return False
    return not r.vrijgegeven or klok.nu() - datetime.fromisoformat(r.vrijgegeven) < BLIJF_KIJKEN


def werk_bij(opslag, kind_id=None):
    """Op de computer van een kind: versturen wat nog niet in de map staat, en ophalen wat de leraar deed. Voor dit kind, of voor
    iedereen. False = de map is er niet."""
    wacht = [r for p in PB.alle(opslag) if p.klas for r in RS.van_toets(opslag, p.toets)[0]
             if kind_id in (None, r.kind.id) and not opslag.van_elders(r.kind.id) and _wacht_nog(r)]
    if not wacht:
        return True
    map_, naam = map_van(opslag), lambda r: f"{r.toets.id}-{r.kind.id}-{r.afname.poging}.terug"
    if map_ is None:
        return False
    for r in wacht:
        if not verstuur(opslag, r):
            return False
    try:
        terug = _lees(map_, namen=[naam(r) for r in wacht])
    except MapWeg:
        return False
    for r in wacht:
        _neem_terug(r, terug.get(naam(r)))
    return True


# ---- de computer van de leraar -----------------------------------------------------------------------------------------------

def haal_op(opslag, toetsen=None):
    """Het werk van elk kind uit de map (toetsen None = van alles in de map), en terugschrijven wat de leraar deed. Geeft
    hoeveel bestanden niet te lezen zijn; MapWeg als de map er niet is."""
    toetsen, map_, stuk = [p for p in (PB.alle(opslag) if toetsen is None else toetsen) if in_de_map(opslag, p)], map_van(opslag), 0
    if not toetsen:
        return 0
    if map_ is None:
        raise MapWeg(WEG)
    for p in toetsen:
        for naam, d in _lees(map_, f"{p.id}-*.werk").items():
            m = _NAAM.fullmatch(naam)
            stuk += not (m and d and _neem_werk(opslag, p, m[2], int(m[3]), d))
        for r in RS.van_toets(opslag, p.toets)[0]:
            if opslag.van_elders(r.kind.id) and (r.vrijgegeven or r.opnieuw) and not verstuur(opslag, r):
                raise MapWeg(WEG)
    return stuk


def _neem_werk(opslag, p, kind_id, poging, d):
    """Eén .werk-bestand in de databank van de leraar. False als het niet klopt: dan blijft er niets van staan."""
    kind, begin = opslag.kind(kind_id), f"{kind_id}:{p.id}:{poging}"
    if kind and not opslag.van_elders(kind_id):          # dit kind werkt op deze computer: hier staat het echte werk
        return True
    if opslag.algemeen(f"{AF.AFNAME}:{begin}") == d.get("afname") and (
            not p.meteen or opslag.algemeen(f"{RS.RESULTAAT}:{begin}") or not d.get("resultaat")):
        return True                                      # niets nieuws
    try:
        with opslag.samen():
            naam, vragen = d["naam"].strip()[:NAAM], {int(n): t for n, t in d["vragen"].items()}
            if (d["id"], d["kind"], d["poging"]) != (p.id, kind_id, poging) or not naam or d["leerjaar"] not in leerjaren.LEERJAREN \
                    or set(vragen) != {n for n, _ in p.toets.vragen}:
                raise Onleesbaar("dit werk past niet bij deze toets")
            if not kind:
                opslag.gast(naam, d["leerjaar"], kind_id)
            opslag.zet_algemeen(f"{AF.AFNAME}:{begin}", _netjes(d["afname"]))
            for n, tekst in vragen.items():
                opslag.zet_algemeen(f"{AF.VRAAG}:{begin}:{n}", _netjes(tekst))
            if p.meteen and d["resultaat"]:              # het kind zag zijn resultaat al: verbeteren kan niet meer
                opslag.zet_algemeen(f"{RS.RESULTAAT}:{begin}", _netjes(d["resultaat"]))
            VS.regels(RS.laad(opslag, kind_id, p.toets, poging))     # is er een verslag van te maken?
        return True
    except (Onleesbaar, LookupError, TypeError, ValueError, AttributeError, ArithmeticError):
        return False


def _netjes(tekst):
    """Dezelfde tekst, als er alleen in staat wat een scherm mag tonen. De getypte toetsen speelt niemand hier opnieuw af."""
    d = json.loads(tekst)
    if not DL.gewoon({**d, "toetsen": []} if isinstance(d, dict) else d):
        raise Onleesbaar("er staan vreemde tekens in")
    return tekst
