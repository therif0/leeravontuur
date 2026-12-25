"""Het ouderwachtwoord ontgrendelen via Solve It Now: vraag en antwoord (werk/afgewerkt/naar-1.0.md).

Een kind mag het wachtwoord van ouder/leraar niet zelf kunnen wissen. Daarom:
1. `--wachtwoord-vergeten` toont een vraagcode (`HV-…`): willekeurig, eenmalig, bewaard in de opslag (wie het commando
   opnieuw start, ziet dezelfde code).
2. De klant stuurt de vraagcode naar Solve It Now. Daar maakt `tools/licentie_maken.py --ontgrendel` met de geheime
   sleutel (alleen op de computer van de ontwikkelaar) een ontgrendelcode (`HO1-…`): een Ed25519-handtekening over de vraag.
3. Het programma kijkt de ontgrendelcode na met de publieke sleutel hieronder. Klopt ze, dan worden het wachtwoord en
   de vraag gewist: een ontgrendelcode werkt maar één keer.

Het programma kent alleen de publieke sleutel en kan dus nooit zelf een ontgrendelcode maken. De publieke sleutel staat
vast in de code: geen omgevingsvariabele kan ze vervangen. Nakijken geeft nooit een fout, alleen ja of nee.
"""

import base64
import secrets

from . import ed25519

# De publieke sleutel van Solve It Now (hex, 64 tekens), dezelfde als voor de licenties. None = ontgrendelen kan niet.
PUBLIEKE_SLEUTEL = "1d399d261134dccfeada6a826ad040d321db80aeeca70a0bedec4e0259ef50af"

VRAAG_VOORVOEGSEL = "HV"
CODE_VOORVOEGSEL = "HO1"
_DOMEIN = b"leeravontuur-herstel-1:"
_VRAAG_BYTES = 8
_SLEUTEL = "herstel_vraag"


def _naar_tekst(voorvoegsel, ruw):
    b32 = base64.b32encode(ruw).decode("ascii").rstrip("=")
    return "-".join([voorvoegsel, *(b32[i:i + 5] for i in range(0, len(b32), 5))])


def _uit_tekst(voorvoegsel, tekst):
    """De bytes uit een getypte of geplakte code (spaties, regeleinden, streepjes en kleine letters mogen), of None."""
    if not isinstance(tekst, str):
        return None
    schoon = "".join(tekst.split()).replace("-", "").upper()
    if not schoon.startswith(voorvoegsel) or len(schoon) == len(voorvoegsel):
        return None
    b32 = schoon[len(voorvoegsel):]
    try:
        return base64.b32decode(b32 + "=" * (-len(b32) % 8))
    except (ValueError, TypeError):
        return None


def vraag_bytes(vraag):
    """De bytes van een vraagcode (`HV-…`), of None als ze niet klopt."""
    ruw = _uit_tekst(VRAAG_VOORVOEGSEL, vraag)
    return ruw if ruw is not None and len(ruw) == _VRAAG_BYTES else None


def vraag(opslag):
    """De vraagcode van deze installatie: de bewaarde, of een nieuwe (die meteen bewaard wordt)."""
    bewaard = opslag.algemeen(_SLEUTEL)
    if bewaard and vraag_bytes(bewaard) is not None:
        return bewaard
    nieuw = _naar_tekst(VRAAG_VOORVOEGSEL, secrets.token_bytes(_VRAAG_BYTES))
    opslag.zet_algemeen(_SLEUTEL, nieuw)
    return nieuw


def maak_code(geheim, vraag_tekst):
    """De ontgrendelcode voor een vraagcode, met de geheime sleutel. Alleen voor tools/licentie_maken.py en de tests.
    Geeft None als de vraagcode niet klopt."""
    ruw = vraag_bytes(vraag_tekst)
    if ruw is None:
        return None
    return _naar_tekst(CODE_VOORVOEGSEL, ed25519.onderteken(geheim, _DOMEIN + ruw))


def klopt(vraag_tekst, code, publiek=None):
    """Hoort deze ontgrendelcode bij deze vraagcode? Nooit een fout."""
    try:
        sleutel = publiek if publiek is not None else (
            bytes.fromhex(PUBLIEKE_SLEUTEL) if PUBLIEKE_SLEUTEL else None)
    except ValueError:
        return False
    ruw = vraag_bytes(vraag_tekst)
    handtekening = _uit_tekst(CODE_VOORVOEGSEL, code)
    if sleutel is None or ruw is None or handtekening is None or len(handtekening) != 64:
        return False
    try:
        return bool(ed25519.controleer(sleutel, _DOMEIN + ruw, handtekening))
    except Exception:  # noqa: BLE001 (nakijken mag nooit crashen)
        return False


def mogelijk():
    """Kan dit programma ontgrendelen? (Is er een publieke sleutel?)"""
    return bool(PUBLIEKE_SLEUTEL)


def ontgrendel(opslag, code, publiek=None):
    """Klopt de ontgrendelcode bij de bewaarde vraag, dan het wachtwoord en de vraag wissen. Geeft True of False."""
    bewaard = opslag.algemeen(_SLEUTEL)
    if not bewaard or not klopt(bewaard, code, publiek):
        return False
    wis(opslag)
    return True


def wis(opslag):
    """Het wachtwoord en de vraag wissen: de volgende keer kiest de ouder een nieuw wachtwoord. Al de rest blijft."""
    opslag.zet_ouder_wachtwoord(None)
    opslag.verwijder_algemeen(_SLEUTEL)
