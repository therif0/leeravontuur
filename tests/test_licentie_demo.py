"""Starten zonder geldige licentie, met de licenties aan (1.7.0, werk/licentie.md): eerst de keuze demo, sleutel of
ouder/leraar. De rapporten blijven altijd te bekijken. Uitgeschakeld (de standaard) verandert er niets."""

import contextlib
import io
import os
import random
import tempfile
import textwrap
from datetime import timedelta
from pathlib import Path
from unittest import mock

from leeravontuur import __main__ as hoofd
from leeravontuur.kern import ed25519, klok, licentie, onboarding
from leeravontuur.kern.opslag import Opslag
from leeravontuur.terminal.app import App
from leeravontuur.terminal.nepscherm import HangtFout, NepScherm, ToetsenOp

try:
    from .test_ouder import WW, OuderBasis
    from .test_schermen import ESC, OK, hm
    from . import test_stabiliteit   # de module, niet de klasse: anders draait de aapjestest hier nog eens
except ImportError:
    from test_ouder import WW, OuderBasis
    from test_schermen import ESC, OK, hm
    import test_stabiliteit

GEHEIM = bytes(range(32))  # alleen voor de tests
PUBLIEK = ed25519.publieke_sleutel(GEHEIM).hex()


def sleutel(van="2026-01-01", tot="2099-12-31", kinderen=0):
    return licentie.maak_sleutel(GEHEIM, {"v": 1, "id": "t", "klant": "Testschool", "editie": "volledig",
                                          "van": van, "tot": tot, "kinderen": kinderen})


class DemoBasis(OuderBasis):
    def setUp(self):
        super().setUp()
        for patch in (mock.patch.object(licentie, "ACTIEF", True),
                      mock.patch.object(licentie, "PUBLIEKE_SLEUTEL", PUBLIEK)):
            patch.start()
            self.addCleanup(patch.stop)


class TestZonderLicentie(DemoBasis):
    def test_de_keuze_bij_het_starten(self):
        scherm, app = self.speel([ESC], opslag=Opslag())
        self.assertTrue(self.ergens(scherm, "Hoe wil je starten?"))
        self.assertFalse(self.ergens(scherm, "Ouder/leraar"))   # nog geen kinderen: niets te bekijken
        self.assertFalse(app.demo)

    def test_kiezen_voor_de_demo(self):
        app = App(NepScherm(["1"]), Opslag(), kleuren=False)
        self.assertIs(app.start(), True)

    def test_een_sleutel_invoeren(self):
        o = self.met_wachtwoord(("Test", "5"))
        scherm, app = self.speel(["2", "s", *sleutel(), OK, ESC, OK, OK, hm("Wiskunde"), "2", ESC, ESC, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "✔ Geldige licentie voor Testschool"))
        self.assertTrue(self.ergens(scherm, "Hoofdrekenen: wat wil je oefenen?"))

    def test_verlopen_en_valse_sleutel(self):
        o = self.met_wachtwoord(("Test", "5"))
        scherm, app = self.speel(["2", "s", *sleutel("2025-01-01", "2026-01-01"), OK,
                                  "s", *"LA1-ROMMEL", OK, ("wacht",), ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "✘ Deze licentie liep af op 01/01/2026"))
        self.assertTrue(self.ergens(scherm, "✘ Dat is geen licentiesleutel"))
        self.assertFalse(app.lic.geldig)

    def test_de_rapporten_blijven_open_na_de_licentie(self):
        o = self.met_wachtwoord(("Test", "5"))
        scherm, app = self.speel(["3", *WW, OK, "1", ESC, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Van welk kind?"))
        self.assertIsNone(app.kind)     # oefenen kan niet

    def test_licentie_voor_twee_kinderen(self):
        o = self.met_wachtwoord(("Anna", "5"), ("Bram", "4"))
        licentie.bewaar(o, sleutel(kinderen=2))
        scherm, app = self.speel([OK, "3", ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Deze licentie is voor 2 kinderen"))

    def test_een_geplakte_sleutel_op_meer_regels(self):
        for voor in ("", "> "):
            regels = [voor + r for r in textwrap.wrap(sleutel(), 70)]
            for tekst in ("\n".join(regels), "Hallo,\n\n" + "\n".join(regels) + "\n"):
                with self.subTest(tekst=tekst[:12]):
                    o = self.met_wachtwoord(("Test", "5"))
                    o.zet_algemeen(licentie.SLEUTEL_OPSLAG, "")
                    scherm, _ = self.speel(["2", "s", *tekst.replace("\n", "\r"), *([] if tekst.endswith("\n") else [OK]), ESC, ESC], opslag=o)
                    self.assertTrue(self.ergens(scherm, "✔ Geldige licentie voor Testschool"))

    def test_een_halve_sleutel_geeft_gewoon_een_melding(self):
        o = self.met_wachtwoord(("Test", "5"))
        scherm, _ = self.speel(["2", "s", *sleutel()[:80], OK, ("wacht",), ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "✘ Dat is geen licentiesleutel"))

    def test_de_melding_bij_wie_ben_jij(self):
        for dagen, tekst in ((10, "Zeg het aan je ouder of leraar. De licentie loopt af op"), (-3, "Oefenen kan nog tot en met"), (60, None)):
            with self.subTest(dagen=dagen):
                o = self.met_wachtwoord(("Test", "5"))
                licentie.bewaar(o, sleutel(tot=(klok.nu().date() + timedelta(days=dagen)).isoformat()))
                scherm, _ = self.speel([OK, ESC, ESC], opslag=o)
                self.assertEqual(self.ergens(scherm, tekst or "De licentie"), tekst is not None)

    def test_de_eerste_start_kent_de_grens(self):
        o = Opslag()
        licentie.bewaar(o, sleutel(kinderen=1))
        scherm, _ = self.speel([OK, OK, OK, *WW, OK, *WW, OK, *"Anna", OK, "3", "1", "2", *[ESC] * 6], opslag=o)
        self.assertTrue(self.ergens(scherm, "Deze licentie is voor 1 kind."))
        self.assertEqual(len(o.kinderen()), 1)

    def test_na_later_opent_ouder_leraar_de_eerste_start(self):
        """Esc = later: wie daarna Ouder/leraar opent, krijgt niet los de vraag naar een wachtwoord, maar de hele eerste start."""
        o = Opslag()
        licentie.bewaar(o, sleutel())
        o.nieuw_kind("Anna", "5")
        scherm, _ = self.speel([OK, ESC, "3", OK, OK, *WW, OK, *WW, OK, "2", OK, ESC, ESC, ESC], opslag=o)
        self.assertFalse(onboarding.nodig(o))
        self.assertTrue(o.ouder_wachtwoord())
        self.assertTrue(self.ergens(scherm, "Rapporten"))

    def test_licentie_uit_een_bestand(self):
        with tempfile.TemporaryDirectory() as tmp:
            pad = Path(tmp) / "licentie.txt"
            pad.write_text(sleutel() + "\n", encoding="utf-8")
            uit = io.StringIO()
            with contextlib.redirect_stdout(uit):
                self.assertEqual(hoofd.licentie_invoeren(str(pad)), 0)
                for codering in ("utf-8-sig", "utf-16"):
                    pad.write_text(sleutel() + "\n", encoding=codering)
                    self.assertEqual(hoofd.licentie_invoeren(str(pad)), 0)
                self.assertEqual(hoofd.licentie_invoeren(str(Path(tmp) / "bestaat-niet.txt")), 1)
            self.assertIn("✔ Geldige licentie", uit.getvalue())

    def test_aapjes_zonder_licentie(self):
        rondes = int(os.environ.get("LEERAVONTUUR_AAP_RONDES", "1"))
        with mock.patch.dict(os.environ, {"LEERAVONTUUR_DEBUG": "1"}):
            for seed in range(3 * rondes):
                rng = random.Random(test_stabiliteit.TestAapjes.BEGIN + 900 + seed)
                o = self.met_wachtwoord(("Anna", "5"), ("Bram", "4"))
                stappen = [OK, OK] + test_stabiliteit.TestAapjes.gebeurtenissen(self, rng, 400)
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
        with mock.patch.object(licentie, "ACTIEF", False):
            o = self.met_wachtwoord(("Test", "5"))
            scherm, app = self.speel([OK, "3", *WW, OK, ESC, ESC], opslag=o)
            self.assertFalse(app.demo)
            self.assertFalse(self.ergens(scherm, "Licentie"))
            self.assertFalse(self.ergens(scherm, "Demo"))
            self.assertTrue(self.ergens(scherm, "Rapporten"))
