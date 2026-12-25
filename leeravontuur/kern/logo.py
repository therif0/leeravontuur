"""Het logo van de school op een blad (werk/afdrukken.md, fase 4). Er is geen keuze in het programma: ouder/leraar zet 1 afbeelding in de
map Documenten › Zevenmijl › Logo. De soort en de maten komen uit het bestand zelf, want een naam kan liegen."""

import base64
import struct
from dataclasses import dataclass

MAP = "Logo"
LEES_MIJ = "lees mij.txt"
BREED, HOOG = 40, 20                         # mm op papier
MINST_BREED, MINST_HOOG = 480, 240           # beeldpunten: 300 per duim, als het logo zijn vak in de breedte of in de hoogte vult
MEEST = 1024 * 1024                          # bytes: het logo gaat mee in elk blad
NIET = (LEES_MIJ, "desktop.ini", "thumbs.db")          # wat er ook in de map kan staan

EISEN = f"""Het logo van de school

Zet hier 1 afbeelding. Ze komt dan bovenaan elk blad dat je afdrukt. De naam van het bestand maakt niet uit.
Een ander logo? Vervang de afbeelding. Geen logo meer? Haal ze weg.

De eisen:
- png of jpg
- minstens {MINST_BREED} beeldpunten breed of {MINST_HOOG} hoog, anders is het op papier niet scherp
- hoogstens 1 MB

Dit helpt ook:
- een witte of doorzichtige achtergrond
- goed leesbaar in zwart-wit, want bladen worden vaak gekopieerd

Op papier is er plaats voor {BREED} x {HOOG} mm. Het logo wordt nooit uitgerekt.
"""


class LogoFout(ValueError):
    """Het logo kan niet gebruikt worden; de tekst zegt waarom."""


@dataclass(frozen=True)
class Logo:
    soort: str                # png of jpeg
    breed: int
    hoog: int
    inhoud: bytes

    @property
    def adres(self):
        """Het hele logo als tekst, zodat het in het blad zelf zit."""
        return f"data:image/{self.soort};base64,{base64.b64encode(self.inhoud).decode('ascii')}"


def zet_klaar(documenten):
    """Maakt de map met de eisen erin, en geeft de map. Lukt dat niet, dan is er gewoon geen logo."""
    map_ = documenten / MAP
    try:
        map_.mkdir(parents=True, exist_ok=True)
        if not (map_ / LEES_MIJ).exists():
            (map_ / LEES_MIJ).write_text(EISEN, encoding="utf-8-sig", newline="\r\n")
    except OSError:
        pass
    return map_


def zoek(documenten):
    """Het logo in de map, of None als er geen is. LogoFout als het niet aan een eis voldoet."""
    try:
        bestanden = [p for p in (documenten / MAP).iterdir() if p.is_file() and p.name.lower() not in NIET and not p.name.startswith(".")]
    except OSError:
        return None
    if not bestanden:
        return None
    if len(bestanden) > 1:
        raise LogoFout(f"Er staan {len(bestanden)} bestanden in de map Logo. Laat er 1 staan.")
    try:
        if bestanden[0].stat().st_size > MEEST:
            raise LogoFout("Je logo is groter dan 1 MB. Maak het kleiner.")
        inhoud = bestanden[0].read_bytes()
    except OSError:
        raise LogoFout("Je logo kan niet gelezen worden.") from None
    return lees(inhoud)


def kies(mappen):
    """(het Logo, de map ervan, wat er fout is): het logo uit de eerste van deze mappen waar iets in staat. (None, None, "") = nergens een."""
    for documenten in mappen:
        try:
            if logo := zoek(documenten):
                return logo, documenten / MAP, ""
        except LogoFout as e:
            return None, documenten / MAP, str(e)
    return None, None, ""


def lees(inhoud):
    """Een Logo uit de bytes van een bestand."""
    maten = _png(inhoud) or _jpg(inhoud)
    if not maten:
        raise LogoFout("Je logo is geen png of jpg, of het bestand is beschadigd.")
    soort, breed, hoog = maten
    if breed < MINST_BREED and hoog < MINST_HOOG:
        raise LogoFout(f"Je logo is {breed} × {hoog} beeldpunten. Het moet minstens {MINST_BREED} breed of {MINST_HOOG} hoog zijn.")
    return Logo(soort, breed, hoog, inhoud)


def _png(b):
    if b[:8] != b"\x89PNG\r\n\x1a\n" or b[12:16] != b"IHDR" or len(b) < 24 or b"IEND" not in b[-16:]:
        return None
    breed, hoog = struct.unpack(">II", b[16:24])
    return ("png", breed, hoog) if breed and hoog else None


def _jpg(b):
    """Een jpg is een rij stukken: FF, de soort, de lengte. De maten staan in het stuk SOF (C0 tot CF, zonder C4, C8 en CC)."""
    if b[:3] != b"\xff\xd8\xff":
        return None
    i = 2
    while i + 9 <= len(b) and b[i] == 0xFF:
        soort = b[i + 1]
        if soort == 0xFF:                    # opvulling
            i += 1
            continue
        if 0xC0 <= soort <= 0xCF and soort not in (0xC4, 0xC8, 0xCC):
            hoog, breed = struct.unpack(">HH", b[i + 5:i + 9])
            return ("jpeg", breed, hoog) if breed and hoog else None
        i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
    return None
