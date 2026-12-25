"""Het wachtwoord van ouder/leraar ontgrendelen via Solve It Now (kern/herstel.py, `--wachtwoord-vergeten`).

De regel die dit bewaakt: een kind kan het wachtwoord niet zelf wissen. Zonder een ontgrendelcode die met de geheime
sleutel van Solve It Now gemaakt is, verandert er niets; `JA` werkt niet meer; een code werkt maar één keer.
"""

import io
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from leeravontuur import __main__ as hoofd
from leeravontuur.kern import ed25519, herstel, wachtwoord
from leeravontuur.kern.opslag import Opslag

WORTEL = Path(__file__).resolve().parent.parent
GEHEIM = bytes(range(32))           # alleen voor de tests
PUBLIEK = ed25519.publieke_sleutel(GEHEIM)
ANDER = bytes(range(1, 33))


class TestCodes(unittest.TestCase):
    def setUp(self):
        self.o = Opslag()

    def test_vraag_blijft_dezelfde_tot_ontgrendeld(self):
        v = herstel.vraag(self.o)
        self.assertTrue(v.startswith("HV-"))
        self.assertEqual(herstel.vraag(self.o), v)
        self.assertIsNotNone(herstel.vraag_bytes(v))

    def test_vragen_zijn_willekeurig(self):
        self.assertNotEqual(herstel.vraag(Opslag()), herstel.vraag(Opslag()))

    def test_echte_code_klopt_ook_getypt_met_spaties_en_kleine_letters(self):
        v = herstel.vraag(self.o)
        code = herstel.maak_code(GEHEIM, v)
        self.assertTrue(code.startswith("HO1-"))
        self.assertTrue(herstel.klopt(v, code, PUBLIEK))
        rommelig = "  " + code.lower().replace("-", " ") + "\n"
        self.assertTrue(herstel.klopt(v, rommelig, PUBLIEK))

    def test_valse_codes_kloppen_nooit(self):
        v = herstel.vraag(self.o)
        andere_vraag = herstel.vraag(Opslag())
        self.assertFalse(herstel.klopt(v, herstel.maak_code(ANDER, v), PUBLIEK))            # andere sleutel
        self.assertFalse(herstel.klopt(v, herstel.maak_code(GEHEIM, andere_vraag), PUBLIEK))  # andere vraag
        for onzin in ("", "JA", "ja", "HO1", "HO1-AAAAA", "LA1-ABCDE", v, None, 123, "HO1-!!!!"):
            self.assertFalse(herstel.klopt(v, onzin, PUBLIEK), onzin)

    def test_licentiehandtekening_is_geen_ontgrendelcode(self):
        """Hetzelfde sleutelpaar als de licenties: een handtekening over iets anders telt niet (eigen voorvoegsel)."""
        v = herstel.vraag(self.o)
        ruw = herstel.vraag_bytes(v)
        zonder_domein = herstel._naar_tekst(herstel.CODE_VOORVOEGSEL, ed25519.onderteken(GEHEIM, ruw))
        self.assertFalse(herstel.klopt(v, zonder_domein, PUBLIEK))

    def test_zonder_publieke_sleutel_kan_niets(self):
        v = herstel.vraag(self.o)
        with mock.patch.object(herstel, "PUBLIEKE_SLEUTEL", None):
            self.assertFalse(herstel.mogelijk())
            self.assertFalse(herstel.klopt(v, herstel.maak_code(GEHEIM, v)))
        with mock.patch.object(herstel, "PUBLIEKE_SLEUTEL", "geen hex"):
            self.assertFalse(herstel.klopt(v, herstel.maak_code(GEHEIM, v)))

    def test_de_publieke_sleutel_van_solve_it_now_staat_erin(self):
        """Zonder sleutel kan niemand een vergeten wachtwoord ontgrendelen; ze moet een geldig punt zijn."""
        self.assertTrue(herstel.mogelijk())
        sleutel = bytes.fromhex(herstel.PUBLIEKE_SLEUTEL)
        self.assertEqual(len(sleutel), 32)
        self.assertIsNotNone(ed25519._decomprimeer(sleutel))
        v = herstel.vraag(self.o)
        self.assertFalse(herstel.klopt(v, herstel.maak_code(GEHEIM, v)))   # een testsleutel past er niet op

    def test_geen_omgevingsvariabele_voor_de_sleutel(self):
        bron = (WORTEL / "leeravontuur" / "kern" / "herstel.py").read_text(encoding="utf-8")
        self.assertNotIn("os.environ", bron)
        self.assertNotIn("import os", bron)

    def test_ontgrendelen_wist_wachtwoord_en_vraag_eenmalig(self):
        self.o.zet_ouder_wachtwoord(wachtwoord.maak("geheim1"))
        v = herstel.vraag(self.o)
        code = herstel.maak_code(GEHEIM, v)
        self.assertFalse(herstel.ontgrendel(self.o, "JA", PUBLIEK))
        self.assertIsNotNone(self.o.ouder_wachtwoord())
        self.assertTrue(herstel.ontgrendel(self.o, code, PUBLIEK))
        self.assertIsNone(self.o.ouder_wachtwoord())
        # een nieuw wachtwoord; dezelfde code werkt nooit meer (de vraag is weg, een nieuwe is anders)
        self.o.zet_ouder_wachtwoord(wachtwoord.maak("geheim2"))
        self.assertFalse(herstel.ontgrendel(self.o, code, PUBLIEK))
        self.assertNotEqual(herstel.vraag(self.o), v)
        self.assertFalse(herstel.ontgrendel(self.o, code, PUBLIEK))
        self.assertIsNotNone(self.o.ouder_wachtwoord())


class TestWachtwoordVergeten(unittest.TestCase):
    """De console: `--wachtwoord-vergeten`."""

    def setUp(self):
        self.map = tempfile.TemporaryDirectory()
        self.oud = os.environ.get("LEERAVONTUUR_DATA")
        os.environ["LEERAVONTUUR_DATA"] = self.map.name
        o = Opslag.open()
        o.zet_ouder_wachtwoord(wachtwoord.maak("geheim1"))
        o.sluit()
        self.sleutel = mock.patch.object(herstel, "PUBLIEKE_SLEUTEL", PUBLIEK.hex())
        self.sleutel.start()

    def tearDown(self):
        self.sleutel.stop()
        if self.oud is None:
            os.environ.pop("LEERAVONTUUR_DATA", None)
        else:
            os.environ["LEERAVONTUUR_DATA"] = self.oud
        self.map.cleanup()

    def start(self, antwoorden):
        """`--wachtwoord-vergeten` met deze antwoorden; geeft (code, uitvoer, vraag, wachtwoord nog bewaard?)."""
        rij = list(antwoorden)

        def invoer(_prompt):
            a = rij.pop(0)
            if isinstance(a, BaseException):
                raise a
            return a(self.vraagcode()) if callable(a) else a

        uit = io.StringIO()
        with redirect_stdout(uit):
            code = hoofd.wachtwoord_vergeten(invoer)
        o = Opslag.open()
        bewaard = o.ouder_wachtwoord() is not None
        o.sluit()
        return code, uit.getvalue(), bewaard

    def vraagcode(self):
        o = Opslag.open()
        try:
            return o.algemeen("herstel_vraag")
        finally:
            o.sluit()

    def test_ja_wist_niets_meer(self):
        code, uit, bewaard = self.start(["JA"])
        self.assertEqual(code, 1)
        self.assertTrue(bewaard)
        self.assertIn("HV-", uit)
        self.assertIn("hallo@zevenmijl.be", uit)

    def test_enter_of_ctrl_c_wist_niets(self):
        for a in ("", EOFError(), KeyboardInterrupt()):
            code, uit, bewaard = self.start([a])
            self.assertEqual(code, 1)
            self.assertTrue(bewaard)
            self.assertIn("Er is niets veranderd", uit)

    def test_vraagcode_op_het_scherm_is_de_bewaarde_en_blijft(self):
        _, uit1, _ = self.start([""])
        _, uit2, _ = self.start([""])
        v = self.vraagcode()
        self.assertIn(v, uit1)
        self.assertIn(v, uit2)

    def test_echte_ontgrendelcode_wist_het_wachtwoord(self):
        code, uit, bewaard = self.start([lambda v: herstel.maak_code(GEHEIM, v)])
        self.assertEqual(code, 0)
        self.assertFalse(bewaard)
        self.assertIn("✔", uit)
        self.assertIsNone(self.vraagcode())

    def test_valse_ontgrendelcode_wist_niets(self):
        code, uit, bewaard = self.start([lambda v: herstel.maak_code(ANDER, v)])
        self.assertEqual(code, 1)
        self.assertTrue(bewaard)
        self.assertIn("✘", uit)

    def test_zonder_publieke_sleutel_geen_vraag(self):
        with mock.patch.object(herstel, "PUBLIEKE_SLEUTEL", None):
            code, uit, bewaard = self.start([])
        self.assertEqual(code, 1)
        self.assertTrue(bewaard)
        self.assertNotIn("HV-", uit)

    def test_zonder_wachtwoord_niets_te_doen(self):
        o = Opslag.open()
        o.zet_ouder_wachtwoord(None)
        o.sluit()
        code, uit, _ = self.start([])
        self.assertEqual(code, 0)
        self.assertNotIn("HV-", uit)


class TestHetScherm(unittest.TestCase):
    def test_aanmeldscherm_verwijst_naar_de_website_en_legt_zelf_niets_uit(self):
        """Een kind leest mee: hoe je het wachtwoord wist, staat er dus niet."""
        from leeravontuur.terminal.schermen import ouder
        self.assertEqual(ouder.VERGETEN, "Vergeten? Kijk op zevenmijl.be bij Hulp.")


class TestHetProgrammaVanDeOntwikkelaar(unittest.TestCase):
    """tools/licentie_maken.py --ontgrendel (met een geheime sleutel buiten de repo)."""

    def test_ontgrendel_maakt_een_code_die_klopt(self):
        with tempfile.TemporaryDirectory() as d:
            pad = Path(d) / "geheim.key"
            pad.write_text(GEHEIM.hex() + "\n", encoding="ascii")
            v = herstel.vraag(Opslag())
            r = subprocess.run([sys.executable, str(WORTEL / "tools" / "licentie_maken.py"), "--sleutel", str(pad),
                                "--ontgrendel", v.lower()], capture_output=True, text=True, timeout=120)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue(herstel.klopt(v, r.stdout.strip(), PUBLIEK))
            r = subprocess.run([sys.executable, str(WORTEL / "tools" / "licentie_maken.py"), "--sleutel", str(pad),
                                "--ontgrendel", "HV-ONZIN"], capture_output=True, text=True, timeout=120)
            self.assertNotEqual(r.returncode, 0)


if __name__ == "__main__":
    unittest.main()
