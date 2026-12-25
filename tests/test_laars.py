"""De laars (kern/laars.py): de tekening staat op één plaats, en de iconen, het papier en het klokvenster volgen haar."""

import struct
import sys
import unittest
import zlib
from pathlib import Path

WORTEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WORTEL / "tools"))

import icoon  # noqa: E402
from leeravontuur.kern import laars  # noqa: E402
from leeravontuur.papier import pagina  # noqa: E402


def _png(inhoud):
    """(breedte, hoogte, de pixels) van een png. De ingepakte bytes zelf mogen verschillen per versie van zlib."""
    kop, plaats, data = None, 8, b""
    while plaats < len(inhoud):
        lang, soort = struct.unpack(">I4s", inhoud[plaats:plaats + 8])
        stuk = inhoud[plaats + 8:plaats + 8 + lang]
        kop, data = stuk if soort == b"IHDR" else kop, data + stuk if soort == b"IDAT" else data
        plaats += 12 + lang
    return (*struct.unpack(">II", kop[:8]), zlib.decompress(data))


def _ico(inhoud):
    """{maat: het beeld} van een .ico."""
    beelden = {}
    for i in range(struct.unpack("<HHH", inhoud[:6])[2]):
        maat, *_, lang, plaats = struct.unpack("<BBBBHHII", inhoud[6 + 16 * i:22 + 16 * i])
        beelden[maat or 256] = inhoud[plaats:plaats + lang]
    return beelden


class TestLaars(unittest.TestCase):
    def test_de_tekeningen_passen_op_elkaar(self):
        for tekening, tekens in ((laars.LAARS, ".#+"), (laars.LAARS_EEN, ".#")):
            self.assertEqual((len(tekening), {len(r) for r in tekening}), (16, {15}))
            self.assertEqual(set("".join(tekening)), set(tekens))
        for twee, een in zip(laars.LAARS, laars.LAARS_EEN):
            self.assertTrue(set(een) == {"."} or een == twee.replace("+", "#"))

    def test_elk_vakje_is_een_heel_aantal_pixels(self):
        for maat in icoon.MATEN:
            pixels = [k for rij in laars.icoon(maat) for k in rij]
            for teken, kleur in laars.KLEUR.items():
                heel, rest = divmod(pixels.count(kleur), "".join(laars.LAARS).count(teken))
                self.assertEqual((rest, heel), (0, {16: 1, 32: 4, 48: 4, 256: 144}[maat]), (maat, teken))

    def test_de_bestanden_passen_bij_de_tekening(self):
        """Rood? Voer python3 tools/icoon.py uit."""
        echt = {p.suffix: p.read_bytes() for p in icoon.MAP.iterdir()}
        self.assertEqual(echt[".svg"].decode().split(), icoon.svg().split())
        self.assertEqual(_png(echt[".png"]), _png(icoon.png(laars.icoon(256))))
        oud, nieuw = _ico(echt[".ico"]), _ico(icoon.ico())
        self.assertEqual(list(oud), list(icoon.MATEN))
        for maat in oud:
            self.assertEqual(*(_png(b[maat]) if maat == 256 else b[maat] for b in (oud, nieuw)), maat)

    def test_onderaan_elk_blad(self):
        self.assertTrue(pagina.onderaan().startswith(laars.svg()))
        self.assertNotIn(laars.GEEL, laars.svg())      # op papier in de kleur van de tekst


if __name__ == "__main__":
    unittest.main()
