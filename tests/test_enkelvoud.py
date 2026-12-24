"""Na 1 komt het enkelvoud: "1 punt", niet "1 punten" (#312, #317). Voor elk onderwerp, elk leerjaar en elk niveau, in alles wat het kind leest."""

import random
import re
import unittest
from decimal import Decimal

from leeravontuur.kern import blad as B
from leeravontuur.kern.getal import met_eenheid, telt
from leeravontuur.kern.modellen import Verhaal
from leeravontuur.kern.onderwerp import Vraag
from leeravontuur.kern.toetsen import matrijs as M
from leeravontuur.kern.wiskunde import breuken, data, vraagstukken
from leeravontuur.terminal import curriculum as CU

ZAADJES = 40
# een los getal 1 (geen deel van een som, breuk, kommagetal of uur) met een woord op -en, -s of 's erna
FOUT_WERKWOORD = re.compile(r"\b(?:zijn|blijven)(?: er)? 1(?![\d.,/])(?! [+−×:])")
FOUT = re.compile(r"(?<![\d.,/])(?<![\d:×=+−-] )1 ([a-zé]+(?:en|s|'s))\b")
GEEN_MEERVOUD = {"is", "waren", "plaats", "augustus", "verlies", "symmetrieas", "miljoen", "les", "glas", "mens", "doos", "fles", "reis", "bus", "tas", "keuken", "examen"}


def teksten(v, o):
    return [v.tekst, v.verwacht, *(o.uitleg(v) if hasattr(o, "uitleg") else ()), *([o.tip(v) or ""] if hasattr(o, "tip") else ())]


class TestEnkelvoud(unittest.TestCase):
    def test_elk_onderwerp(self):
        regels = dict.fromkeys(r for d in CU.domeinen() for _, b in CU.bladen(d) for r in b.regels)
        for r in regels:
            fouten = set()
            for jaar in B.JAREN:
                if not B._bestaat(r, jaar):
                    continue
                o = M.onderwerp(r, jaar)
                for niveau in M.niveaus(r, jaar):
                    for zaad in range(ZAADJES):
                        for t in teksten(M.maak(r, jaar, niveau, zaad), o):
                            t = t if isinstance(t, str) else " ".join(map(str, t))
                            fouten |= {m.group() for m in FOUT.finditer(t) if m[1] not in GEEN_MEERVOUD}
                            fouten |= {m.group() for m in FOUT_WERKWOORD.finditer(t)}
            self.assertEqual(fouten, set(), M.naam(r))

    def test_woorden(self):
        self.assertEqual([telt(n, "vakje", "vakjes") for n in (0, 1, 2)], ["0 vakjes", "1 vakje", "2 vakjes"])
        self.assertEqual([met_eenheid(1, e) for e in ("punten", "kinderen", "cm")], ["1 punt", "1 kind", "1 cm"])

    def test_het_antwoord(self):
        self.assertEqual([Vraag("x", "x", "?", Decimal(n), "punten").verwacht for n in (1, 2)], ["1 punt", "2 punten"])

    def test_elke_eenheid_van_een_grafiek(self):
        for eenheid in (g.eenheid for g in data.STAVEN + data.LIJNEN):
            if eenheid.endswith(("en", "s")):
                self.assertNotEqual(met_eenheid(1, eenheid), f"1 {eenheid}")

    def test_pizza(self):
        """De sleutel van de vraag blijft wat hij was."""
        o = next(x for x in vars(breuken).values() if isinstance(x, breuken._Breuken) and hasattr(x, "_deling"))
        teksten = {}
        for a in (1, 3):
            v = o._deling({}, random.Random(1), {"a": a, "b": 5, "zin": 0})
            teksten[a] = v.tekst
            self.assertTrue(v.sleutel.endswith(f":deling:{a}:5:0"))
        self.assertTrue(teksten[1].startswith("1 pizza wordt eerlijk"))
        self.assertTrue(teksten[3].startswith("3 pizza's worden eerlijk"))

    def test_de_antwoordzin(self):
        def zin(n, voor, na):
            return vraagstukken.antwoordzin(Verhaal([], {}, [], "", [], (voor, na)), Decimal(n))
        self.assertEqual(zin(1, "Er blijven ", " bezoekers over."), "Er blijft 1 bezoeker over.")
        self.assertEqual(zin(2, "Er blijven ", " bezoekers over."), "Er blijven 2 bezoekers over.")
        self.assertEqual(zin(1, "Dat zijn er ", " meer."), "Dat is er 1 meer.")
        self.assertEqual(zin(1, "Noor legt ", " km af."), "Noor legt 1 km af.")


if __name__ == "__main__":
    unittest.main()
