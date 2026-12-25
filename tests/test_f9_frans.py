"""F9 · 0.77.0 Frans: check + act (werk/afgewerkt/frans/check.md). Bewaakt wat de check vond:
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
            v = SimpleNamespace(invoer="frans", data={"zn": zn}, verwacht="le chat")
            self.assertIn("e'", hint_voor(v))
            with mock.patch.object(SP, "ZONDER_TEKENS", True):
                self.assertNotIn("e'", hint_voor(v))
                self.assertTrue(HINTS["frans_zn" if zn else "frans"].startswith(hint_voor(v)))
                self.assertTrue(hint_voor(v).endswith("."))

    def test_andere_hints_blijven(self):
        v = SimpleNamespace(invoer="getal", data={}, verwacht="12")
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


class TestReviewer(unittest.TestCase):
    """F9: bevindingen van de reviewer over de lijsten (werk/afgewerkt/frans/check.md)."""

    def test_vlaamse_vertalingen_tellen_mee(self):
        from leeravontuur.kern.frans.woordenschat import juiste_nl, woord
        self.assertIn("huistaak", juiste_nl(woord("devoirs")))   # kaal: zonder de of het
        self.assertIn("speeltje", juiste_nl(woord("jouet")))

    def test_morgen_mag_ook_met_de_nabije_toekomst(self):
        k = next(k for k in NAAR_FR.alle() if k["id"] == "t_vais")
        self.assertIn("Demain, je vais aller à Bruxelles.", juiste(k))
        self.assertIn("Demain, j'irai à Bruxelles.", juiste(k))



class TestAsciiOveral(Basis):
    """#177 (code review): œ als oe ook in de leestekst, de stukken van Zinnen maken, de werkwoordzin, het menu en de
    spiekbrief zonder snelcodes."""

    def setUp(self):
        super().setUp()
        p = mock.patch.object(SP, "ZONDER_TEKENS", True)
        p.start()
        self.addCleanup(p.stop)

    def test_leestekst(self):
        from leeravontuur.terminal.leestekst import regels_van
        m = SimpleNamespace(alineas=[(False, ["J'ai une sœur."]), (True, ["six œufs"])], koppen=set())
        tekst = " ".join(t for stukken, _ in regels_van(m, 40) for t, _ in stukken)
        self.assertIn("une soeur.", tekst)
        self.assertIn("six oeufs", tekst)

    def test_werkwoordzin(self):
        from leeravontuur.kern.instellingen import Instellingen
        from leeravontuur.terminal.nepscherm import NepScherm
        from leeravontuur.terminal.scherm import Scherm
        from leeravontuur.terminal.werkwoord import WerkwoordInvoer
        nep = NepScherm()
        s = Scherm(nep, Instellingen(), False)
        rijen = WerkwoordInvoer.leg(SimpleNamespace(), s, 0, 0, 40, [dict(t="Ma"), dict(t="sœur"), dict(t="mange.")])
        self.assertEqual(rijen, 1)
        self.assertIn("Ma soeur mange.", nep.tekst())

    def test_zinnen_maken(self):
        from leeravontuur.kern.frans.zinnen import BOUWEN
        import random
        v = BOUWEN.vraag(next(k for k in BOUWEN.alle() if k["id"] == "devoirs"), random.Random(1))
        with mock.patch.object(type(BOUWEN), "maak_met", side_effect=lambda p, rng, data=None: copy.deepcopy(v)):
            scherm, _ = self.speel([*naar(BOUWEN.id, "Enter", niveau=OK), ESC, ESC, ESC], voorrang={"ascii": True})
        self.assertTrue(self.ergens(scherm, "soeur"))
        self.assertFalse(self.ergens(scherm, " sour"))

    def test_spiekbrief_zonder_snelcodes(self):
        from leeravontuur.kern.frans.woordenschat import WOORDEN
        for o in (NAAR_FR, next(iter(WOORDEN.values()))):
            with self.subTest(o=o.id):
                regels = " ".join(r[0] for r in o.spiekbrief())
                self.assertNotIn("e'", regels)
        with mock.patch.object(SP, "ZONDER_TEKENS", False):
            self.assertIn("e' →", " ".join(r[0] for r in NAAR_FR.spiekbrief()))


    def test_elk_tekenpad(self):
        """Ook wat niet vooraf door leesbaar gaat (het overzicht na de reeks, een gesprek): oe bij het tekenen."""
        from leeravontuur.terminal import tekens
        self.assertEqual(tekens.oe_uitschrijven("ta sœur?"), "ta soeur?")
        self.assertEqual(tekens.oe_uitschrijven("| sœur   "), "| soeur  ")   # de spaties achteraan vangen het op
        self.assertEqual(tekens.oe_uitschrijven("Œuf"), "Oeuf")
        gemarkeerd = tekens.oe_uitschrijven(tekens.markeer("un œuf", [3, 4, 5]))   # het gevraagde woord valt op
        self.assertEqual([(i, t) for i, t, op in tekens.stukken(gemarkeerd) if op], [(3, "oeuf")])
        from leeravontuur.kern.instellingen import Instellingen
        from leeravontuur.terminal.nepscherm import NepScherm
        from leeravontuur.terminal.scherm import Scherm
        nep = NepScherm()
        s = Scherm(nep, Instellingen(), False)
        s.ascii = True
        s.put(0, 0, "Emma: Tu as des frères ou des sœurs?")
        self.assertIn("des soeurs?", nep.tekst())



class TestOeTypen(Basis):
    """Geen toetsenbord heeft œ: typ oe, en in een woord met œ wordt het vanzelf œ (de ontwikkelaar, 14/12)."""

    @staticmethod
    def typ(tekst):
        from leeravontuur.kern.frans import accenten as A
        buf = ""
        for ch in tekst:
            buf = A.snelcode(buf + ch)
        return buf

    def test_de_woorden_met_oe(self):
        for getypt, wordt in (("soeur", "sœur"), ("Ma soeur", "Ma sœur"), ("Soeur", "Sœur"), ("soeurs", "sœurs"),
                              ("coeur", "cœur"), ("oeuf", "œuf"), ("oeufs", "œufs"), ("Oeuf", "Œuf"),
                              ("un oeil", "un œil"), ("e'te'", "été")):
            with self.subTest(getypt=getypt):
                self.assertEqual(self.typ(getypt), wordt)

    def test_andere_woorden_met_oe_blijven(self):
        for woord in ("poeme", "Noel", "coefficient", "moelle", "goeland"):
            with self.subTest(woord=woord):
                self.assertNotIn("œ", self.typ(woord))

    def test_niet_in_ascii(self):
        with mock.patch.object(SP, "ZONDER_TEKENS", True):
            self.assertEqual(self.typ("soeur"), "soeur")

    def test_in_het_antwoordvak(self):
        v = gat(FAMILLE, "sœur")
        with mock.patch.object(type(FAMILLE), "maak_met", side_effect=lambda p, rng, data=None: copy.deepcopy(v)):
            scherm, _ = self.speel([*naar(FAMILLE.id, "Enter", niveau=OK), *"soeur", OK, ESC, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "[?].   sœur  "))   # het vak toont sœur terwijl je typt
        self.assertTrue(self.ergens(scherm, "✔ "))   # juist (de lof zelf is willekeurig)



class TestMerci(Basis):
    """Het testkind typte bij merci "dank u" of "dankje" (de ontwikkelaar, 14/12): alle vormen van dank je/dank u/bedankt zijn
    juist; aan elkaar (dankje) is Bijna! met een tweede kans."""

    def setUp(self):
        super().setUp()
        import random
        from leeravontuur.kern.frans.woordenschat import woord
        self.O = catalogus.ONDERWERPEN["frans.woordenschat.familie"]
        self.v = self.O.vraag(woord("merci"), "lees_typ", random.Random(0))

    def test_alle_vormen_juist(self):
        for a in ("dank je", "dank u", "Dank u.", "bedankt", "dank je wel", "dankjewel", "dankuwel", "merci"):
            with self.subTest(a=a):
                self.assertTrue(self.O.nakijken(self.v, self.O.lees_vraag(self.v, a)))

    def test_aan_elkaar_is_bijna(self):
        for a in ("dankje", "danku"):
            with self.subTest(a=a):
                code, tekst = self.O.diagnose(self.v, self.O.lees_vraag(self.v, a))
                self.assertEqual(code, "fr_nl_los")
                self.assertTrue(tekst.startswith("Bijna!"))

    def test_op_het_scherm(self):
        v = self.v
        with mock.patch.object(type(self.O), "maak_met", side_effect=lambda p, rng, data=None: copy.deepcopy(v)):
            scherm, _ = self.speel([*naar(self.O.id, "Enter", niveau=OK), *"dankje", OK, ESC, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "Dank je en dank u schrijf je los"))
        with mock.patch.object(type(self.O), "maak_met", side_effect=lambda p, rng, data=None: copy.deepcopy(v)):
            scherm, _ = self.speel([*naar(self.O.id, "Enter", niveau=OK), *"dank u", OK, ESC, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "✔ "))


if __name__ == "__main__":
    unittest.main()
