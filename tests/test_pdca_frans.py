"""PDCA module 4 (Frans): wat de tocht door alle Frans-schermen vond, en de regels die het nu bewaken."""

import random
import unittest
from decimal import Decimal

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

    def test_wiskunde_tafels_zonder_kommagetal(self):
        """#185 (PDCA 5): bij de tafels kan geen kommagetal of negatief getal: dan ook geen hint daarover."""
        v = ONDERWERPEN["wiskunde.hoofdrekenen.tafels"].maak("5", rng=random.Random(1))
        self.assertEqual(hint_voor(v), HINTS["getal_heel"])
        self.assertNotIn("komma", ONLEESBAAR[soort_hint(v)])


class TestGetalHintPerOnderwerp(unittest.TestCase):
    """#185: de hint onder een getal hangt af van het onderwerp en het leerjaar, niet van de vraag."""

    def test_kommagetal_waar_het_kan(self):
        for vid, jaar in (("wiskunde.breuken.kommagetal", "5"), ("wiskunde.hoofdrekenen.plusmin", "5"),
                          ("wiskunde.getallen.afronden", "6")):
            v = ONDERWERPEN[vid].maak(jaar, rng=random.Random(2))
            if v.invoer == "getal":
                self.assertEqual(hint_voor(v), HINTS["getal_komma"], vid)

    def test_zelfde_hint_voor_elke_vraag_van_een_onderwerp(self):
        """Niet per vraag: anders verklapt de hint of het antwoord een kommagetal is. Alleen als het antwoord zelf 0,25 is, staat er
        een ander kommagetal als voorbeeld."""
        rng = random.Random(3)
        hints = {(v.antwoord == Decimal("0.25"), hint_voor(v)) for v in (ONDERWERPEN["wiskunde.hoofdrekenen.plusmin"].maak("5", rng=rng)
                                                                        for _ in range(2000)) if v.invoer == "getal"}
        self.assertEqual(hints, {(False, HINTS["getal_komma"]), (True, HINTS["getal_komma"].replace("0,25", "0,35"))})

    def test_hangt_af_van_het_leerjaar(self):
        o, rng = ONDERWERPEN["wiskunde.hoofdrekenen.plusmin"], random.Random(4)

        def getalvraag(jaar):
            return next(v for v in (o.maak(jaar, rng=rng) for _ in range(100)) if v.invoer == "getal")
        self.assertEqual(hint_voor(getalvraag("3")), HINTS["getal_heel"])
        self.assertEqual(hint_voor(getalvraag("4")), HINTS["getal_komma"])

    def test_onbekend_onderwerp_houdt_de_volledige_hint(self):
        from types import SimpleNamespace
        v = SimpleNamespace(invoer="getal", vaardigheid="bestaat.niet", data={}, leerjaar="5", verwacht="12")
        self.assertEqual(hint_voor(v), HINTS["getal"])


if __name__ == "__main__":
    unittest.main()
