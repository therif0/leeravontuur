#!/usr/bin/env python3
"""Maakt de iconen van het programma uit de laars (kern/laars.py), in leeravontuur/inhoud/icoon/. Opnieuw nodig als de laars verandert:

    python3 tools/icoon.py

zevenmijl.ico (16, 32, 48 en 256) is voor Windows, zevenmijl.png (256) voor Linux en zevenmijl.svg voor documenten. Alleen de
standaardbibliotheek; tests/test_laars.py kijkt na of ze nog bij de tekening passen."""

import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from leeravontuur.kern import laars  # noqa: E402

MAP = Path(__file__).resolve().parent.parent / "leeravontuur" / "inhoud" / "icoon"
MATEN = (16, 32, 48, 256)


def _punt(kleur, volgorde):
    """4 bytes voor een pixel; volgorde = waar rood, groen en blauw staan. None is doorzichtig."""
    return bytes(int(kleur[i:i + 2], 16) for i in volgorde) + b"\xff" if kleur else bytes(4)


def png(rijen):
    def stuk(soort, inhoud):
        return struct.pack(">I", len(inhoud)) + soort + inhoud + struct.pack(">I", zlib.crc32(soort + inhoud))
    data = b"".join(b"\0" + b"".join(_punt(k, (1, 3, 5)) for k in rij) for rij in rijen)
    kop = struct.pack(">IIBBBBB", len(rijen[0]), len(rijen), 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + stuk(b"IHDR", kop) + stuk(b"IDAT", zlib.compress(data, 9)) + stuk(b"IEND", b"")


def _bmp(rijen):
    """Een klein beeld in een .ico: van onder naar boven, blauw eerst, met daarachter een masker (1 = doorzichtig)."""
    maat = len(rijen)
    kleuren = b"".join(_punt(k, (5, 3, 1)) for rij in reversed(rijen) for k in rij)
    breed = (maat + 31) // 32 * 4
    masker = b"".join(int("".join("0" if k else "1" for k in rij).ljust(breed * 8, "0"), 2).to_bytes(breed, "big") for rij in reversed(rijen))
    return struct.pack("<IiiHHIIiiII", 40, maat, 2 * maat, 1, 32, 0, len(kleuren) + len(masker), 0, 0, 0, 0) + kleuren + masker


def ico():
    beelden = [(m, png(laars.icoon(m)) if m == 256 else _bmp(laars.icoon(m))) for m in MATEN]
    uit, plaats = struct.pack("<HHH", 0, 1, len(beelden)), 6 + 16 * len(beelden)
    for maat, inhoud in beelden:
        uit += struct.pack("<BBBBHHII", maat % 256, maat % 256, 0, 0, 1, 32, len(inhoud), plaats)      # 256 schrijf je als 0
        plaats += len(inhoud)
    return uit + b"".join(inhoud for _, inhoud in beelden)


def svg():
    """Het icoon als svg: de laars op het donkere vlak."""
    paden = "".join(f'<path d="{laars.pad(laars.LAARS, teken)}" fill="{kleur}"/>' for teken, kleur in laars.KLEUR.items())
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" shape-rendering="crispEdges"><rect width="20" height="20" rx="3" '
            f'fill="{laars.ACHTER}" shape-rendering="auto"/><g transform="translate(2 2)">{paden}</g></svg>\n')


def main():
    MAP.mkdir(exist_ok=True)
    for naam, inhoud in (("zevenmijl.ico", ico()), ("zevenmijl.png", png(laars.icoon(256))), ("zevenmijl.svg", svg().encode())):
        (MAP / naam).write_bytes(inhoud)
        print(f"{naam}: {len(inhoud)} bytes")


if __name__ == "__main__":
    main()
