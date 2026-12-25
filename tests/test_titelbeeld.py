"""Het titelscherm (terminal/titelbeeld.py): past in elke maat, de tekst is overal leesbaar, en de kleurparen blijven beperkt."""

import unittest

from leeravontuur.kern import werkwijze as W
from leeravontuur.kern.opslag import Opslag
from leeravontuur.terminal import titelbeeld as T
from leeravontuur.terminal.app import App
from leeravontuur.terminal.nepscherm import NepScherm
from leeravontuur.terminal.scherm import ESC

TEKST = dict(teksten=("Motto", "x" * 64, "rekenen"), klein="versie", vraag="Druk op een toets om te beginnen", demo="Demo: alles is open, er wordt niets bewaard")


def _licht(k):
    w = [int(k[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = (x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in w)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast(a, b):
    a, b = sorted((_licht(a), _licht(b)))
    return (b + 0.05) / (a + 0.05)


class TestTitelbeeld(unittest.TestCase):
    def test_elke_maat_elk_moment_elk_beeld(self):
        for b, h in ((120, 29), (120, 39), (200, 60)):
            for m in T.KLEUREN:
                paren = set()
                for stap in range(T.VERTREK):
                    with self.subTest(b=b, h=h, m=m, stap=stap):
                        rijen = T.beeld(b=b, h=h, m=m, stap=stap, **TEKST)
                        self.assertEqual((len(rijen), {len(r) for r in rijen}), (h, {b}))
                        for c, voor, achter, _ in (v for r in rijen for v in r):
                            paren.add((voor, achter))
                            if c not in " ▀█":
                                self.assertGreaterEqual(_contrast(voor, achter), 4.5)
                self.assertLess(len(paren), 64)

    def test_niets_zit_verstopt_achter_de_laars(self):
        """Wat er in de lucht en op de heuvels staat, is in elke maat helemaal te zien."""
        pixels = {"ochtend": ("#1c1c1c", 28), "dag": (T.WIT, 42), "avond": ("#ffff5f", 14), "nacht": (T.WIT, 7)}
        for h in range(29, 61):
            for b in (120, 161, 200):
                for m, (kleur, aantal) in pixels.items():
                    vakjes = [v for rij in T.beeld(b=b, h=h, m=m) for v in rij]
                    with self.subTest(b=b, h=h, m=m):
                        self.assertEqual(sum(2 if c == " " and achter == kleur else (voor, achter).count(kleur) for c, voor, achter, _ in vakjes), aantal)

    def test_zonder_kleuren_alleen_rollen(self):
        for r in T.beeld(h=29, kleur=False, **TEKST):
            for _, voor, achter, _ in r:
                self.assertIn(voor, (None, "", "accent", "bold", "dim", "goed", "info"))
                self.assertIsNone(achter)

    def test_het_moment_volgt_de_klok(self):
        self.assertEqual([T.moment(u) for u in (0, 5, 6, 8, 9, 16, 17, 20, 21, 23)],
                         ["nacht"] * 2 + ["ochtend"] * 2 + ["dag"] * 2 + ["avond"] * 2 + ["nacht"] * 2)

    def test_niet_bewaard_staat_er_ook(self):
        """De titelbalk is weg op dit scherm, de waarschuwing dat er niets bewaard wordt niet."""
        o = Opslag()
        self.addCleanup(o.sluit)
        scherm = NepScherm([ESC])
        app = App(scherm, o)
        o.bewaart = False
        with self.assertRaises(SystemExit):
            app.startscherm()
        self.assertIn(W.NIET_BEWAARD_KORT, scherm.beelden[-1].splitlines()[0])


if __name__ == "__main__":
    unittest.main()
