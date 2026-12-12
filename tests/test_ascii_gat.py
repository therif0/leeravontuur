"""#155 (0.64.1): in de ASCII-modus blijft een gat (…) een gat. Vroeger werd … een punt: "0,2 is . van 1",
"ik bak > wij .", "Amir ." (het leek een leesteken). Nu een _: één teken blijft één teken, niets verschuift.
Afgekapte tekst ("uitdrukkingen…", in menu's, de spiekbrief, het klad) houdt een punt: dat is geen gat."""

import random
import unittest

from leeravontuur.kern import catalogus, leerjaren
from leeravontuur.terminal.tekens import TABEL, naar_ascii


class TestGatInAscii(unittest.TestCase):
    def test_het_gat_wordt_een_liggend_streepje(self):
        self.assertEqual("…".translate(TABEL), "_")
        self.assertEqual(naar_ascii("0,2 is … van 1"), "0,2 is _ van 1")
        self.assertEqual(naar_ascii("ik bak → wij …"), "ik bak > wij _")
        self.assertEqual(naar_ascii("… + 5 = 12"), "_ + 5 = 12")

    def test_afgekapte_tekst_houdt_een_punt(self):
        self.assertEqual(naar_ascii("uitdrukkingen, letterlijk of…"), "uitdrukkingen, letterlijk of.")
        self.assertEqual(naar_ascii("3 cm…"), "3 cm.")
        self.assertEqual(naar_ascii("Één…"), "Een.")
        from leeravontuur.terminal import kladblad, navigatie
        for kap in (kladblad, navigatie):   # afkappen laat nooit een spatie of komma vlak voor de … staan
            for tekst in ("Synoniemen en tegenstellingen, ook trappen", "een , twee , drie , vier , vijf"):
                for breed in range(4, len(tekst)):
                    k = getattr(kap, "_kap", None) or getattr(kap, "kort", None)
                    if k is None:
                        break
                    uit = k(tekst, breed)
                    if uit.endswith("…"):
                        self.assertNotIn(uit[-2], " ,", uit)

    def test_elke_vraag_met_een_gat(self):
        """Elke vraag met … (Wiskunde en Taal): in ASCII even lang, met een _ op de plaats van elk gat."""
        rng, gezien = random.Random(7), 0
        for oid, o in catalogus.ONDERWERPEN.items():
            for jaar in leerjaren.LEERJAREN:
                if not o.aangeboden(jaar):
                    continue
                for _ in range(20):
                    v = o.maak(jaar, rng=rng)
                    for t in [v.tekst, *(getattr(v.model, "boven", None) or [])]:
                        if isinstance(t, str) and "…" in t:
                            gezien += 1
                            a = naar_ascii(t)
                            self.assertEqual(len(a), len(t), (oid, t))
                            self.assertEqual([i for i, c in enumerate(a) if c == "_" and t[i] == "…"],
                                             [i for i, c in enumerate(t) if c == "…"], (oid, t))
        self.assertGreater(gezien, 50)   # er zijn genoeg vragen met een gat (Getallen, Hoofdrekenen, Spelling …)


if __name__ == "__main__":
    unittest.main()
