"""Het startvenster (startvenster/, werk/startvenster.md): de instellingen, en het wachtwoord wissen als beheerder."""

import contextlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from leeravontuur import MOTTO
from leeravontuur.__main__ import lees_argumenten, maak_parser, main
from leeravontuur.kern import beheerder, herstel, wachtwoord
from leeravontuur.kern.opslag import Opslag
from leeravontuur.terminal import venstermaat

WORTEL = Path(__file__).resolve().parent.parent
GEGEVENS = json.loads((WORTEL / "leeravontuur" / "inhoud" / "startvenster.json").read_text(encoding="utf-8"))
CODE = (WORTEL / "startvenster" / "Zevenmijl.cs").read_text(encoding="utf-8")


class TestInstellingen(unittest.TestCase):
    def test_de_standaard_staat_eerst_en_verandert_niets(self):
        for i in GEGEVENS["instellingen"]:
            eerste, *andere = i["keuzes"]
            self.assertEqual(eerste["argumenten"], [], i["id"])
            self.assertEqual([k["naam"].endswith("(aanbevolen)") for k in i["keuzes"]], [True] + [False] * len(andere))
            self.assertEqual(len({k["id"] for k in i["keuzes"]}), len(i["keuzes"]))

    def test_zevenmijl_kent_elk_argument(self):
        leeg = vars(lees_argumenten([]))
        for i in GEGEVENS["instellingen"]:
            for k in i["keuzes"]:
                if k["argumenten"]:
                    self.assertNotEqual(vars(lees_argumenten(k["argumenten"])), leeg)

    def test_alleen_de_kleuren_staan_vooraan(self):
        self.assertEqual([i["id"] for i in GEGEVENS["instellingen"] if not i["geavanceerd"]], ["kleuren"])

    def test_elke_tekst_bestaat_en_wordt_gebruikt(self):
        gebruikt = set(re.findall(r'"(\w+)"', " ".join(re.findall(r'Teksten\[([^]]+)\]', CODE))))
        self.assertEqual(gebruikt, set(GEGEVENS["teksten"]))
        self.assertEqual(GEGEVENS["teksten"]["motto"], MOTTO)

    def test_het_venster_noemt_geen_eigen_instellingen(self):
        """C# kent alleen de 2 die het zelf uitvoert; al de rest komt uit het gegevensbestand."""
        self.assertEqual(set(re.findall(r'Gekozen\["(\w+)"\]', CODE)), {"venster", "terminal"})


class TestMaat(unittest.TestCase):
    def vraag(self, nu, doel):
        uit = io.StringIO()
        with mock.patch.object(venstermaat, "codes_aan", return_value=True):
            venstermaat.vraag(uit, meet=lambda _: nu, wacht=lambda _: None, doel=doel)
        return uit.getvalue()

    def test_precies_de_gekozen_maat(self):
        self.assertEqual(self.vraag((80, 25), (120, 40)), "\x1b[8;40;120t")
        self.assertEqual(self.vraag((120, 30), (120, 40)), "\x1b[8;40;120t")
        self.assertEqual(self.vraag((120, 40), (120, 40)), "")
        self.assertEqual(self.vraag((80, 25), None), "\x1b[8;30;120t")


class TestWissen(unittest.TestCase):
    def setUp(self):
        map_ = tempfile.TemporaryDirectory()
        self.addCleanup(map_.cleanup)
        self.map = map_.name
        weg = mock.patch.dict(os.environ, {"LEERAVONTUUR_DATA": self.map})
        weg.start()
        self.addCleanup(weg.stop)
        o = Opslag.open()
        self.kind = o.nieuw_kind("Mila", "5")
        o.zet_ouder_wachtwoord(wachtwoord.maak("geheim"))
        herstel.vraag(o)
        o.sluit()

    def wis(self, als_beheerder=True, map_=None):
        """(de code, wat er staat, is het wachtwoord er nog?). De beheerder heeft zelf een andere map met gegevens."""
        uit = io.StringIO()
        with tempfile.TemporaryDirectory() as ander, mock.patch.dict(os.environ, {"LEERAVONTUUR_DATA": ander}), \
                mock.patch.object(beheerder, "is_beheerder", return_value=als_beheerder), contextlib.redirect_stdout(uit):
            code = main(["--wachtwoord-wissen", map_ or self.map])
        o = Opslag.open()
        nog = bool(o.ouder_wachtwoord())
        self.assertEqual([k.naam for k in o.kinderen()], ["Mila"])     # al de rest blijft
        o.sluit()
        return code, uit.getvalue(), nog

    def test_als_beheerder(self):
        code, uit, nog = self.wis()
        self.assertEqual((code, nog), (beheerder.GEWIST, False))
        self.assertIn("Al het werk van je kind is er nog", uit)
        self.assertEqual(self.wis()[0], beheerder.GEEN_WACHTWOORD)

    def test_een_kind_kan_het_niet(self):
        self.assertEqual(self.wis(als_beheerder=False)[::2], (beheerder.GEEN_BEHEERDER, True))
        self.assertNotIn("wissen", maak_parser().format_help())     # het staat nergens uitgelegd in het programma

    @unittest.skipIf(os.name == "nt", "op Windows hangt het van de computer af")
    def test_buiten_windows_nooit(self):
        self.assertFalse(beheerder.is_beheerder())

    def test_op_windows_geeft_de_vraag_een_antwoord(self):
        self.assertIn(beheerder.is_beheerder(), (True, False))

    def test_staat_zevenmijl_nog_open(self):
        with mock.patch.object(beheerder.slot, "bezet", return_value="sinds 14:02"):
            self.assertEqual(self.wis()[::2], (beheerder.STAAT_OPEN, True))

    def test_een_map_zonder_gegevens_blijft_leeg(self):
        with tempfile.TemporaryDirectory() as leeg:
            self.assertEqual(self.wis(map_=leeg)[::2], (beheerder.MISLUKT, True))
            self.assertEqual(os.listdir(leeg), [])

    def test_de_proef_met_2_accounts(self):
        """De 3 stappen van proef.ps1: het kind maakt gegevens, de ouder wist het wachtwoord, het kind werkt verder."""
        proef = Path(__file__).resolve().parent.parent / "tools" / "startvenster_accounts.py"
        for stap in ("kind-maakt", "beheerder-wist", "kind-kijkt"):
            klaar = subprocess.run([sys.executable, str(proef), stap, os.path.join(self.map, "kind")], capture_output=True, text=True)
            self.assertEqual(klaar.returncode, 0, klaar.stderr)


if __name__ == "__main__":
    unittest.main()
