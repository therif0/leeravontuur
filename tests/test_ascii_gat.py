"""#155 (0.64.1): in de ASCII-modus blijft een gat (…) een gat. Vroeger werd … een punt: "0,2 is . van 1",
"ik bak > wij .", "Amir ." (het leek een leesteken). Nu een _: één teken blijft één teken, niets verschuift."""

import random
import unittest

from leeravontuur.kern import catalogus, leerjaren
from leeravontuur.terminal.tekens import TABEL


class TestGatInAscii(unittest.TestCase):
    def test_het_gat_wordt_een_liggend_streepje(self):
        self.assertEqual("…".translate(TABEL), "_")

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
                            a = t.translate(TABEL)
                            self.assertEqual(len(a), len(t), (oid, t))
                            self.assertEqual([i for i, c in enumerate(a) if c == "_" and t[i] == "…"],
                                             [i for i, c in enumerate(t) if c == "…"], (oid, t))
        self.assertGreater(gezien, 50)   # er zijn genoeg vragen met een gat (Getallen, Hoofdrekenen, Spelling …)


if __name__ == "__main__":
    unittest.main()
