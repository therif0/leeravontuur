"""De demo (kern/demo.py, `--demo`).

De regels die dit bewaakt: de demo heeft geen licentie nodig en alles is er open; ze schrijft niets in de gegevens of in
Documenten; het demokind en de democlas krijgen bruikbare geschiedenis; de klok staat daarna weer gewoon.
"""

import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from leeravontuur import __main__ as hoofd
from leeravontuur.kern import demo as DM
from leeravontuur.kern import feedback, klok, paden
from leeravontuur.kern.opslag import Opslag
from leeravontuur.terminal import curriculum as CU
from leeravontuur.terminal.app import App
from leeravontuur.terminal.nepscherm import NepScherm, ToetsenOp

from tests.test_ouder import OuderBasis
from tests.test_schermen import ESC, OK, hm

THEMAS = [(d.id, d.label, list(ids)) for _, d, ids in CU.gemengd_themas()]


class TestKern(unittest.TestCase):
    def test_demokind_met_geschiedenis(self):
        o = Opslag()
        (kind,) = DM.laad(o, THEMAS)
        self.assertEqual(kind.naam, "Mila (demo)")
        n, j = o.telling(kind.id, "2000-01-01", "2100-01-01")
        self.assertGreater(n, 100)
        self.assertGreater(o.punten_saldo(kind.id), 0)
        self.assertEqual(len(o.instellingen_van(kind.id).moeilijk), 2)
        self.assertIsNone(klok._vast)  # de klok staat weer gewoon

    def test_democlas(self):
        self.assertEqual(len(DM.laad(Opslag(), THEMAS, klas=True)), len(DM.KLAS))

    def test_antwoorden_zoals_een_kind_ze_typt(self):
        """Een komma, geen punt, en een fout is een echt fout antwoord, geen vraagteken."""
        o = Opslag()
        (kind,) = DM.laad(o, THEMAS)
        rijen = o.antwoorden(kind.id, "2000-01-01", "2100-01-01")
        self.assertGreater(len(rijen), 100)
        for r in rijen:
            for tekst in (r["gegeven"], r["verwacht"]):
                self.assertNotRegex(tekst, r"^-?\d+\.\d+(?! ?u\b|\d)", r["vraag"])   # wel: 14.00 u
            self.assertNotEqual(r["gegeven"], "?", r["vraag"])
        self.assertLess(sum(r["gegeven"] == "…" for r in rijen), len(rijen) * 0.2)

    def test_zonder_sporen(self):
        for oud in ({}, {"LEERAVONTUUR_DATA": "/ergens"}):
            with mock.patch.dict(os.environ, oud):
                if not oud:
                    os.environ.pop("LEERAVONTUUR_DATA", None)
                with DM.zonder_sporen():
                    map_ = paden.data_map()
                    self.assertTrue(feedback.bewaar("Mila", "een opmerking"))
                    self.assertTrue(map_.is_dir())
                self.assertFalse(map_.exists())
                self.assertEqual(os.environ.get("LEERAVONTUUR_DATA"), oud.get("LEERAVONTUUR_DATA"))


class TestScherm(OuderBasis):
    def start(self, toetsen, demo=True):
        o, scherm = Opslag(), NepScherm(toetsen)
        app = App(scherm, o, kleuren=False, demo=demo)
        try:
            app.start()
        except (ToetsenOp, SystemExit):
            pass
        return scherm, app

    def test_alleen_in_de_demo(self):
        scherm, _ = self.start([OK, ESC, ESC, ESC], demo=False)
        self.assertFalse(self.ergens(scherm, "Wat wil je zien?"))

    def test_demokind_en_het_hoofdmenu(self):
        scherm, app = self.start([OK, "1", OK, OK, hm("Wiskunde"), "2", ESC, ESC, ESC, ESC])  # OK = het titelscherm
        self.assertTrue(self.ergens(scherm, "Demo: alles is open, er wordt niets bewaard"))
        self.assertTrue(self.ergens(scherm, "✔ Geladen: Mila (demo)."))
        self.assertTrue(self.ergens(scherm, "Dit is de demo: alles is open, maar er wordt niets bewaard."))
        self.assertTrue(self.ergens(scherm, "Hoofdrekenen: wat wil je oefenen?"))
        self.assertFalse(self.ergens(scherm, "Welkom bij"))   # geen eerste start na het laden

    def test_democlas_en_leeg_beginnen(self):
        _, app = self.start([OK, "2", OK, ESC, ESC])
        self.assertEqual(len(app.opslag.kinderen()), len(DM.KLAS))
        _, app = self.start([OK, "3", ESC, ESC, ESC])
        self.assertEqual(app.opslag.kinderen(), [])

    def test_ouder_leraar_zonder_wachtwoord(self):
        scherm, _ = self.start([OK, "1", OK, "3", "1", "1", ESC, ESC, ESC, ESC, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "Rapporten"))
        self.assertTrue(self.ergens(scherm, "Welke periode"))

    def test_exporteren_schrijft_niets(self):
        from leeravontuur.terminal.schermen.ouder import Ouderdeel
        with tempfile.TemporaryDirectory() as docs, mock.patch.dict(os.environ, {"LEERAVONTUUR_DOCUMENTEN": docs}):
            _, app = self.start([OK, "1", OK, ESC, ESC])
            deel = Ouderdeel(app)
            deel.melding = lambda titel, regels: meldingen.append(regels[0])
            meldingen = []
            deel.exporteer_alles(app.opslag.kinderen()[0])
            deel.exporteer(None)
            self.assertEqual(len(meldingen), 2)
            self.assertIn("niets bewaard", meldingen[0])
            self.assertEqual(list(Path(docs).iterdir()), [])


class TestHoofd(unittest.TestCase):
    """Van het startargument tot het sluiten, met een nepscherm in plaats van curses."""

    def draai(self, argv, toetsen, data):
        schermen, uit = [], io.StringIO()

        def wrapper(f):
            scherm = NepScherm(toetsen.pop(0))
            schermen.append(scherm)
            try:
                return f(scherm)
            except ToetsenOp:
                return None

        echt = App.__init__
        with mock.patch.dict(os.environ, {"LEERAVONTUUR_DATA": str(data)}), \
                mock.patch("curses.wrapper", wrapper), mock.patch("locale.setlocale"), \
                mock.patch("leeravontuur.terminal.venstermaat.vraag"), \
                mock.patch.object(App, "__init__", lambda self, win, o, v=None, demo=False:
                                  echt(self, win, o, v, kleuren=False, demo=demo)), \
                contextlib.redirect_stdout(uit):
            code = hoofd.main(argv)
        return code, schermen, uit.getvalue()

    def test_demo_laat_geen_spoor(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "data"
            code, _, uit = self.draai(["--demo"], [[OK, "1", OK, OK, ESC, ESC, ESC]], data)
            self.assertEqual(code, 0)
            self.assertIn("Mila (demo)", uit)
            self.assertFalse(data.exists())

    def test_zonder_licentie_kiezen_voor_de_demo(self):
        """De licenties staan aan: eerst de keuze, dan de demo in het geheugen. In de echte opslag komt niets bij."""
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {"LEERAVONTUUR_LICENTIE": "1"}):
            o = Opslag.open(Path(tmp) / "leeravontuur.db")
            o.nieuw_kind("Lien", "5")
            o.sluit()
            _, schermen, _ = self.draai([], [["1"], [OK, "1", OK, OK, ESC, ESC, ESC]], Path(tmp))
            self.assertEqual(len(schermen), 2)
            o = Opslag.open(Path(tmp) / "leeravontuur.db")
            self.assertEqual([k.naam for k in o.kinderen()], ["Lien"])
            o.sluit()


if __name__ == "__main__":
    unittest.main()
