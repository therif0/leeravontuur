"""F9 · 0.77.0 Frans: check + act (werk/frans/check.md). Bewaakt wat de check vond:
"Ook goed" hoogstens 2 andere vormen, de naam van het niveau zonder haakjes in haakjes, en de ASCII-modus (#177):
geen snelcodes in de hint en œ als oe."""

import copy
import unittest
from types import SimpleNamespace
from unittest import mock

from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
from leeravontuur.kern.frans import lezen as LZ
from leeravontuur.kern.frans.woordenschat import JAAR_NAAM
from leeravontuur.kern.kaartjes import juiste
from leeravontuur.kern.taal import spelling as SP
from leeravontuur.kern.werkwijze import HINTS, hint_voor
from leeravontuur.terminal import tekst as T

try:
    from .test_f8_frans import FAMILLE, gat
    from .test_schermen import ESC, OK, Basis, naar
except ImportError:
    from test_f8_frans import FAMILLE, gat
    from test_schermen import ESC, OK, Basis, naar

NAAR_FR = catalogus.ONDERWERPEN["frans.lezen.naar_fr"]


class TestOokGoed(unittest.TestCase):
    def test_hoogstens_twee_andere_vormen(self):
        lang = 0
        for k in NAAR_FR.alle():
            with self.subTest(k=k["id"]):
                uit = NAAR_FR.uitleg_auto(k)
                self.assertTrue(uit[0].endswith(juiste(k)[0]))
                if len(uit) == 1:
                    continue
                vormen = uit[1].removeprefix("Ook goed: ").split(" (en nog ")[0].split(" · ")
                self.assertLessEqual(len(vormen), LZ.NaarFrans.OOK_GOED_MAX)
                zonder_komma = [v.replace(",", "") for v in [juiste(k)[0], *vormen]]
                self.assertEqual(len(zonder_komma), len(set(zonder_komma)), "alleen een komma anders telt niet")
                lang += " (en nog " in uit[1]
        self.assertGreater(lang, 0, "er is minstens één kaartje met meer dan 2 andere vormen")

    def test_en_nog_telt_juist(self):
        k = max((k for k in NAAR_FR.alle() if k["soort"] in ("typ", "typ_lang")), key=lambda k: len(juiste(k)))
        rest = int(NAAR_FR.uitleg_auto(k)[1].split(" (en nog ")[1].split()[0])
        anders = {j.replace(",", "") for j in juiste(k)} - {juiste(k)[0].replace(",", "")}
        self.assertEqual(rest, len(anders) - LZ.NaarFrans.OOK_GOED_MAX)


class TestNiveau(unittest.TestCase):
    def test_geen_haakjes_in_haakjes(self):
        for jaar, naam in JAAR_NAAM.items():
            self.assertNotIn("(", naam, jaar)
        self.assertEqual(JAAR_NAAM["4"], "begin Frans, 5de leerjaar")


class TestAscii(unittest.TestCase):
    def test_hint_zonder_snelcodes(self):
        for zn in (False, True):
            v = SimpleNamespace(invoer="frans", data={"zn": zn})
            self.assertIn("e'", hint_voor(v))
            with mock.patch.object(SP, "ZONDER_TEKENS", True):
                self.assertNotIn("e'", hint_voor(v))
                self.assertTrue(HINTS["frans_zn" if zn else "frans"].startswith(hint_voor(v)))
                self.assertTrue(hint_voor(v).endswith("."))

    def test_andere_hints_blijven(self):
        v = SimpleNamespace(invoer="getal", data={})
        with mock.patch.object(SP, "ZONDER_TEKENS", True):
            self.assertEqual(hint_voor(v), HINTS["getal"])

    def test_oe_voor_het_afbreken(self):
        self.assertEqual(T.regels("une sœur", 40), ["une sœur"])
        with mock.patch.object(SP, "ZONDER_TEKENS", True):
            self.assertEqual(T.regels("une sœur, un Œuf", 40), ["une soeur, un Oeuf"])
            self.assertEqual(T.regels("ma sœur", 7), ["ma", "soeur"])   # gemeten mét de oe


class TestSchermAscii(Basis):
    def test_soeur_niet_sour(self):
        v = gat(FAMILLE, "très")
        with mock.patch.object(SP, "ZONDER_TEKENS", True), \
                mock.patch.object(type(FAMILLE), "maak_met", side_effect=lambda p, rng, data=None: copy.deepcopy(v)):
            scherm, _ = self.speel([*naar(FAMILLE.id, "Enter", niveau=OK), *"tres", OK, ESC, ESC, ESC],
                                   voorrang={"ascii": True})
        self.assertTrue(self.ergens(scherm, "soeur"))
        self.assertFalse(self.ergens(scherm, " sour"))
        self.assertFalse(self.ergens(scherm, "e = e'"))
        self.assertTrue(self.ergens(scherm, "Typ in het Frans en druk Enter."))


if __name__ == "__main__":
    unittest.main()


class TestReviewer(unittest.TestCase):
    """F9: bevindingen van de reviewer over de lijsten (werk/frans/check.md)."""

    def test_vlaamse_vertalingen_tellen_mee(self):
        from leeravontuur.kern.frans.woordenschat import juiste_nl, woord
        self.assertIn("huistaak", juiste_nl(woord("devoirs")))   # kaal: zonder de of het
        self.assertIn("speeltje", juiste_nl(woord("jouet")))

    def test_morgen_mag_ook_met_de_nabije_toekomst(self):
        k = next(k for k in NAAR_FR.alle() if k["id"] == "t_vais")
        self.assertIn("Demain, je vais aller à Bruxelles.", juiste(k))
        self.assertIn("Demain, j'irai à Bruxelles.", juiste(k))
