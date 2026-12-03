"""De demo (0.29.1, werk/licentie.md): zonder geldige licentie en met de licenties aan zijn alleen de open domeinen
te kiezen, kan één kind oefenen en toont het ouderdeel alleen Licentie. Met een geldige sleutel gaat alles open.
Uitgeschakeld (de standaard) verandert er niets."""

import contextlib
import io
import os
import random
import tempfile
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock

from leeravontuur import __main__ as hoofd
from leeravontuur.kern import ed25519, herhaling, klok, licentie
from leeravontuur.terminal.app import App
from leeravontuur.terminal.nepscherm import HangtFout, NepScherm, ToetsenOp

try:
    from .test_ouder import WW, OuderBasis
    from .test_schermen import ESC, OK, hm
    from .test_stabiliteit import TestAapjes
except ImportError:
    from test_ouder import WW, OuderBasis
    from test_schermen import ESC, OK, hm
    from test_stabiliteit import TestAapjes

GEHEIM = bytes(range(32))  # alleen voor de tests
PUBLIEK = ed25519.publieke_sleutel(GEHEIM).hex()


def sleutel(van="2026-01-01", tot="2099-12-31", kinderen=0):
    return licentie.maak_sleutel(GEHEIM, {"v": 1, "id": "t", "klant": "Testschool", "editie": "volledig",
                                          "van": van, "tot": tot, "kinderen": kinderen})


class DemoBasis(OuderBasis):
    def setUp(self):
        super().setUp()
        for patch in (mock.patch.dict(os.environ, {"LEERAVONTUUR_LICENTIE": "1"}),
                      mock.patch.object(licentie, "PUBLIEKE_SLEUTEL", PUBLIEK)):
            patch.start()
            self.addCleanup(patch.stop)


class TestDemo(DemoBasis):
    def test_titelscherm(self):
        scherm, app = self.speel([ESC])
        self.assertTrue(app.demo)
        self.assertTrue(self.ergens(scherm, "Demo: zonder licentie"))

    def test_dichte_domeinen_staan_grijs(self):
        scherm, _ = self.speel([OK, OK, hm("Wiskunde"), "2", "1", ESC, ESC, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "Hoofdrekenen: in de volledige versie"))
        self.assertTrue(self.ergens(scherm, "Getallen: wat wil je oefenen?"))
        scherm, _ = self.speel([OK, OK, hm("Taal"), "2", ESC, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "Werkwoordspelling: in de volledige versie"))

    def test_een_kind_in_de_demo(self):
        o = self.met_wachtwoord(("Anna", "5"), ("Bram", "4"))  # Anna is het laatst gekozen kind
        scherm, app = self.speel([OK, "2", "3", "1", ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "In de demo kan één kind oefenen"))
        self.assertEqual(app.kind.naam, "Anna")
        self.assertEqual(len(o.kinderen()), 2)  # niets gewist

    def test_ouderdeel_in_de_demo_en_een_sleutel_invoeren(self):
        o = self.met_wachtwoord(("Test", "5"))
        s = sleutel()
        scherm, app = self.speel([OK, "3", *WW, OK, "1", "s", *s, OK, ESC, ESC, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Dit is de demo"))
        self.assertTrue(self.ergens(scherm, "✔ Geldige licentie voor Testschool"))
        self.assertFalse(app.demo)
        self.assertTrue(self.ergens(scherm, "Rapporten"))  # daarna het hele ouderdeel
        scherm, _ = self.speel([OK, OK, hm("Wiskunde"), "2", ESC, ESC, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Hoofdrekenen: wat wil je oefenen?"))

    def test_verlopen_en_valse_sleutel(self):
        o = self.met_wachtwoord(("Test", "5"))
        scherm, app = self.speel([OK, "3", *WW, OK, "1", "s", *sleutel("2025-01-01", "2026-01-01"), OK,
                                  "s", *"LA1-ROMMEL", OK, ESC, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "✘ Deze licentie liep af op 01/01/2026"))
        self.assertTrue(self.ergens(scherm, "✘ Dat is geen licentiesleutel"))
        self.assertTrue(app.demo)

    def test_licentie_voor_twee_kinderen(self):
        o = self.met_wachtwoord(("Anna", "5"), ("Bram", "4"))
        licentie.bewaar(o, sleutel(kinderen=2))
        scherm, app = self.speel([OK, "3", "1", ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Deze licentie is voor 2 kinderen"))
        self.assertFalse(app.demo)

    def test_verder_en_herhalen_alleen_wat_open_is(self):
        o = self.opslag(("Test", "5"))
        kind = o.kinderen()[0]
        klok.zet(datetime.now().astimezone() - timedelta(days=2))
        herhaling.fout(o, kind.id, "wiskunde.hoofdrekenen.tafels", "tafel 7", {"tafel": 7, "onderwerp": "tafel 7"})
        herhaling.fout(o, kind.id, "wiskunde.getallen.afronden", "afronden", {"onderwerp": "afronden"})
        klok.zet(None)
        _, app = self.speel([OK, OK, ESC, ESC], opslag=o)
        self.assertEqual([i["vaardigheid"] for i in app.aan_de_beurt()], ["wiskunde.getallen.afronden"])
        self.assertFalse(app._open_in_demo({"onderwerp": "oefenaar", "vaardigheid": "wiskunde.hoofdrekenen.tafels"}))
        self.assertTrue(app._open_in_demo({"onderwerp": "oefenaar", "vaardigheid": "wiskunde.getallen.afronden"}))
        self.assertTrue(app._open_in_demo({"onderwerp": "gemengd"}))
        self.assertFalse(app._open_in_demo({"onderwerp": "eenheden"}))

    def test_licentie_uit_een_bestand(self):
        with tempfile.TemporaryDirectory() as tmp:
            pad = Path(tmp) / "licentie.txt"
            pad.write_text(sleutel() + "\n", encoding="utf-8")
            uit = io.StringIO()
            with contextlib.redirect_stdout(uit):
                self.assertEqual(hoofd.licentie_invoeren(str(pad)), 0)
                self.assertEqual(hoofd.licentie_invoeren(str(Path(tmp) / "bestaat-niet.txt")), 1)
            self.assertIn("✔ Geldige licentie", uit.getvalue())

    def test_aapjes_in_de_demo(self):
        rondes = int(os.environ.get("LEERAVONTUUR_AAP_RONDES", "1"))
        with mock.patch.dict(os.environ, {"LEERAVONTUUR_DEBUG": "1"}):
            for seed in range(3 * rondes):
                rng = random.Random(900 + seed)
                o = self.met_wachtwoord(("Anna", "5"), ("Bram", "4"))
                stappen = [OK, OK] + TestAapjes.gebeurtenissen(self, rng, 400)
                scherm = NepScherm(stappen + [ESC] * 12)
                try:
                    App(scherm, o, kleuren=False).start()
                except (ToetsenOp, SystemExit):
                    pass
                except HangtFout as e:
                    self.fail(f"seed {seed}: het programma hangt ({e})\n{scherm.tekst()}")
                except Exception as e:  # noqa: BLE001
                    raise AssertionError(f"seed {seed}: {type(e).__name__}: {e}\n{scherm.tekst()}") from e


class TestUitgeschakeld(OuderBasis):
    def test_geen_licentie_in_het_ouderdeel_en_alles_open(self):
        with mock.patch.dict(os.environ, {"LEERAVONTUUR_LICENTIE": ""}):
            o = self.met_wachtwoord(("Test", "5"))
            scherm, app = self.speel([OK, "3", *WW, OK, ESC, ESC], opslag=o)
            self.assertFalse(app.demo)
            self.assertFalse(self.ergens(scherm, "Licentie"))
            self.assertFalse(self.ergens(scherm, "Demo"))
            self.assertTrue(self.ergens(scherm, "Rapporten"))
