"""PDCA module 4 (Frans): wat de tocht door alle Frans-schermen vond, en de regels die het nu bewaken."""

import random
import unittest

from leeravontuur.kern import catalogus  # noqa: F401  (alle onderwerpen laden)
from leeravontuur.kern.leerjaren import LEERJAREN
from leeravontuur.kern.onderwerp import ONDERWERPEN
from leeravontuur.kern.werkwijze import HINTS, ONLEESBAAR, hint_voor, soort_hint


class TestGetallenHint(unittest.TestCase):
    """De getallen tot 100: "Welk getal is ‘cinquante-trois’?" kreeg de hint van Wiskunde ("Kommagetal? …
    Negatief? …"), terwijl het antwoord altijd een getal in cijfers is zonder komma of min."""

    def test_een_getal_typen_zonder_komma_of_min(self):
        o = ONDERWERPEN["frans.woordenschat.getallen"]
        gezien = 0
        for jaar in LEERJAREN:
            if not o.aangeboden(jaar):
                continue
            rng = random.Random(4)
            for _ in range(60):
                v = o.maak(jaar, rng=rng)
                if v.invoer != "getal":
                    continue
                gezien += 1
                self.assertEqual(soort_hint(v), "getal_frans")
                self.assertNotIn("Kommagetal", hint_voor(v))
                self.assertNotIn("komma", ONLEESBAAR[soort_hint(v)])
        self.assertGreater(gezien, 0, "geen enkele vraag 'Welk getal is …?' gemaakt")

    def test_wiskunde_houdt_de_gewone_hint(self):
        v = ONDERWERPEN["wiskunde.hoofdrekenen.tafels"].maak("5", rng=random.Random(1))
        self.assertEqual(hint_voor(v), HINTS["getal"])


if __name__ == "__main__":
    unittest.main()
