"""W6 (0.51): de nieuwe structuren bij Vraagstukken › Oplossen (C9): ongelijk verdelen, een mengsel, intrest, een
groeipercentage en een ontbrekende dag bij het gemiddelde."""
import random
import unittest
from decimal import Decimal

from leeravontuur.kern.getal import fmt
from leeravontuur.kern.wiskunde import vraagstukken as VS

O = VS.VRAAGSTUKKEN
NIEUW = ["ongelijk/meer", "ongelijk/dubbel", "mengsel/gewoon", "intrest/gewoon", "intrest/alleen", "groei/gewoon",
         "gemiddelde/terug"]


def maak(jaar, keuze, zaad=1):
    s, v = keuze.split("/")
    return O.maak_met(O.parameters(jaar), random.Random(zaad), {"structuur": s, "variant": v})


class TestNieuweStructuren(unittest.TestCase):
    def test_in_de_leerlijn(self):
        self.assertTrue(set(NIEUW) <= set(O.parameters("6")["structuren"]))
        self.assertIn("ongelijk/meer", O.parameters("5")["structuren"])
        self.assertNotIn("intrest/gewoon", O.parameters("5")["structuren"])

    def test_de_uitkomst_klopt(self):
        for zaad in range(30):
            g = maak("6", "ongelijk/meer", zaad).model.gegevens
            x = maak("6", "ongelijk/meer", zaad).model.stappen[-1].uitkomst
            self.assertEqual(2 * x + g["v"].waarde, g["T"].waarde)
            m = maak("6", "ongelijk/dubbel", zaad).model
            self.assertEqual(m.stappen[-1].uitkomst * 3, m.gegevens["T"].waarde * 2)
            m = maak("6", "mengsel/gewoon", zaad).model
            g = m.gegevens
            self.assertEqual(m.stappen[-1].uitkomst * (g["pa"].waarde + g["pb"].waarde), g["T"].waarde * g["pa"].waarde)
            m = maak("6", "intrest/gewoon", zaad).model
            g = m.gegevens
            self.assertEqual(m.stappen[-1].uitkomst, g["K"].waarde * (100 + g["k"].waarde) / 100)
            self.assertLessEqual(g["k"].waarde, 5)
            m = maak("6", "groei/gewoon", zaad).model
            self.assertLessEqual(m.gegevens["k"].waarde, 25)  # een prijs stijgt niet met 75 %
            m = maak("6", "gemiddelde/terug", zaad).model
            g = m.gegevens
            totaal = g["a"].waarde + g["b"].waarde + g["c"].waarde + m.stappen[-1].uitkomst
            self.assertEqual(totaal, 4 * g["g"].waarde)

    def test_denkfouten_bij_het_antwoord(self):
        """Een fout eindantwoord met een eigen verklaring (de foute paden: code en eindwaarde)."""
        for keuze, code, fout in (("ongelijk/meer", "vs_ongelijk_ander", lambda g, x: x + g["v"].waarde),
                                  ("gemiddelde/terug", "vs_gemiddelde_terug", lambda g, x: g["g"].waarde),
                                  ("intrest/gewoon", "vs_procent_euro", lambda g, x: g["K"].waarde + g["k"].waarde)):
            m = maak("6", keuze, 4).model
            paden = {p[0]: p[2] for p in m.paden}
            self.assertIn(code, paden, keuze)
            self.assertEqual(paden[code], fout(m.gegevens, m.stappen[-1].uitkomst))

    def test_procent_als_factor_mag(self):
        """20 % duurder = × 1,2 in één keer: geen 'getal dat nergens vandaan komt'."""
        for zaad in range(10):
            m = maak("6", "groei/gewoon", zaad).model
            P, k, n = m.gegevens["P"].waarde, m.gegevens["k"].waarde, m.stappen[-1].uitkomst
            uit = VS.analyseer_klad(m, [f"{fmt(P)} x {fmt((100 + k) / Decimal(100))} = {fmt(n)}"])
            self.assertIsNone(uit["eerste"], uit)
            self.assertTrue(uit["compleet"])

    def test_codes_hebben_een_omschrijving(self):
        for code in ("vs_gemiddelde_terug", "vs_ongelijk_helft", "vs_ongelijk_ander", "vs_mengsel_deel"):
            self.assertIn(code, VS.DENKFOUTEN)


if __name__ == "__main__":
    unittest.main()
