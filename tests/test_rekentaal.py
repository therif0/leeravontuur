"""Rekentaal (1.21): "3 T vóór 899", het drievoud, en "750 is de helft van …" (werk/afgewerkt/wiskunde/rekentaal.md)."""
import random
import unittest
from decimal import Decimal as D

from leeravontuur.kern import snelrekenen as SR
from leeravontuur.kern.wiskunde.getallen import GETALLENKENNIS as GK, PLAATSWAARDE as PW
from leeravontuur.kern.wiskunde.hoofdrekenen import DUBBELHELFT as DH, WOORD_SOORTEN
from leeravontuur.kern.wiskunde.klok import KLOK

JAREN = ("3", "4", "5", "6", "m1")
PLAATS = {"T": 10, "H": 100, "D": 1000, "TD": 10_000, "HD": 100_000, "M": 1_000_000}


def vragen(ond, soort, jaren=JAREN, aantal=60):
    for jaar in jaren:
        for z in range(aantal):
            yield jaar, ond.maak(jaar, rng=random.Random(z), data={"soort": soort})


class TestStap(unittest.TestCase):
    """Een stap van 1 plaats, met een gewoon getal."""

    def test_het_antwoord_klopt_met_de_zin(self):
        for ond in (GK, PW):
            for jaar, v in vragen(ond, "stap"):
                d = v.data
                stap, x, t = d["n"] * PLAATS[d["afk"]], D(d["x"]), D(d["t"])
                self.assertEqual(t, x + stap if d["woord"] == "meer" else x - stap, v.tekst)
                self.assertEqual(v.antwoord, t if d["vorm"] == "plaats_uit" else x, v.tekst)
                self.assertGreater(t, 0, v.tekst)
                if " vóór " in v.tekst:
                    self.assertLess(t, x, v.tekst)
                if " na " in v.tekst:
                    self.assertGreater(t, x, v.tekst)

    def test_beide_zinnen_en_beide_richtingen(self):
        teksten = " | ".join(v.tekst for _, v in vragen(GK, "stap", ("5",), 100))
        for stuk in (" vóór ", " na ", " meer dan …", " minder dan …"):
            self.assertIn(stuk, teksten)

    def test_omgekeerd_en_verkeerde_plaats_worden_herkend(self):
        codes = set()
        for _, v in vragen(GK, "stap", ("4", "5")):
            self.assertTrue(GK.uitleg(v) and GK.tip(v), v.tekst)
            for fout in v.data["fout"]:
                codes.add((GK.diagnose(v, D(fout)) or ("",))[0])
        self.assertLessEqual({"relatie_omgedraaid", "relatie_plaats"}, codes)


class TestVoud(unittest.TestCase):
    """Drievoud tot tienvoud, en de omgekeerde vraag."""

    def test_het_antwoord_klopt_met_de_zin(self):
        keer = {"helft": 2, "dubbel": 2, "drievoud": 3, "viervoud": 4, "vijfvoud": 5, "tienvoud": 10}
        for soort in WOORD_SOORTEN:
            for jaar, v in vragen(DH, soort, JAREN if soort != "van_voud" else JAREN[1:]):
                f = next(f for woord, f in keer.items() if woord in v.tekst)
                getal = D(next(w for w in v.tekst.split() if w.isdigit()))
                self.assertEqual(v.antwoord, getal / f if soort == "van_voud" else getal * f, v.tekst)
                self.assertEqual(v.antwoord % 1, 0, v.tekst)

    def test_het_3de_krijgt_de_moeilijkste_nog_niet(self):
        self.assertNotIn("van_voud", DH.parameters("3")["soorten"])
        self.assertEqual({v.data["soort"] for z in range(200) for v in [DH.maak("3", rng=random.Random(z))]},
                         {"dubbel", "helft", "voud", "van_helft"})

    def test_klein_en_groot_verwisseld(self):
        for _, v in vragen(DH, "van_helft", ("5",), 20):
            self.assertEqual(DH.diagnose(v, D(v.data["klein"]) / 2)[0], "voud_omgekeerd")
        for _, v in vragen(DH, "van_voud", ("5",), 20):
            self.assertEqual(DH.diagnose(v, D(v.data["klein"]) * v.data["f"] ** 2)[0], "voud_omgekeerd")

    def test_een_bewaarde_vraag_van_vroeger_blijft_werken(self):
        """Antwoorden van voor 1.21 hebben alleen `getal` en `soort`."""
        for soort in ("dubbel", "helft"):
            v = DH.maak("5", rng=random.Random(1), data={"soort": soort})
            self.assertEqual(v.data["soort"], soort)
            self.assertIn("getal", v.data)


class TestSnelrekenen(unittest.TestCase):
    def test_een_snelle_ronde_blijft_kaal(self):
        """Geen zinnen om te lezen in 60 seconden: de records van vroeger blijven vergelijkbaar."""
        soorten = {v.data["soort"] for z in range(300) for ond, v in [SR.vraag("gemengd", "5", rng=random.Random(z))]
                   if ond is DH}
        self.assertEqual(soorten, {"dubbel", "helft"})


class TestKlok(unittest.TestCase):
    def test_nooit_nog_nul_minuten(self):
        for soort in ("later", "vroeger"):
            for _, v in vragen(KLOK, soort, ("3", "4", "5"), 150):
                self.assertNotIn("Nog 0 min", " ".join(KLOK.uitleg(v)), v.tekst)


if __name__ == "__main__":
    unittest.main()
