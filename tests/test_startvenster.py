"""Het startvenster (startvenster/, werk/startvenster.md): de instellingen, en het wachtwoord wissen als beheerder."""

import contextlib
import io
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock

from leeravontuur import MOTTO, WEBADRES
from leeravontuur.__main__ import lees_argumenten, maak_parser, main
from leeravontuur.kern import beheerder, herstel, klok, startkeuze, wachtwoord
from leeravontuur.kern.opslag import Opslag
from leeravontuur.terminal import titelbeeld, venstermaat
from leeravontuur.venster import linux, startvenster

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
        gebruikt = set(re.findall(r'"(\w+)"', " ".join(re.findall(r'(?:Teksten\[|Knop\()([^],]+)', CODE))))
        self.assertEqual(gebruikt, set(GEGEVENS["teksten"]))
        self.assertEqual(GEGEVENS["teksten"]["motto"], MOTTO)

    def test_het_beeld_volgt_het_titelscherm(self):
        s = startkeuze.Start()
        for uur in range(24):
            with mock.patch.object(klok, "nu", return_value=datetime(2027, 1, 4, uur)):
                pad, _ = s.beeld()
            self.assertEqual(pad.stem, titelbeeld.moment(uur), uur)
            self.assertTrue(pad.is_file())

    def test_windows_en_linux_hetzelfde_ontwerp(self):
        """De kleuren en de maten staan in 2 talen: ze moeten gelijk blijven."""
        kleuren = {n: int(getattr(startvenster, p)[1:], 16) for n, p in (
            ("Achter", "ACHTER"), ("Vak", "VAK"), ("VakOp", "VAK_OP"), ("Tekst", "TEKST"), ("Zacht", "ZACHT"), ("Goud", "GOUD"), ("GoudOp", "GOUD_OP"),
            ("Rand", "RAND"), ("Ring", "RING"))}
        self.assertEqual({n: int(k, 16) for n, k in re.findall(r"(\w+) = Kies\(0x(\w+)", CODE) if n in kleuren}, kleuren)
        maten = {n: getattr(startvenster, p) for n, p in (
            ("Links", "LINKS"), ("Rechts", "RECHTS"), ("Marge", "MARGE"), ("Onder", "ONDER"), ("Blok", "BLOK"), ("RingDik", "RINGDIK"), ("Spleet", "SPLEET"),
            ("HoogStart", "START"), ("HoogKnop", "KNOP"), ("HoogLijst", "LIJST"), ("HoogLink", "LINK"), ("Woord", "WOORD"), ("Groot", "GROOT"), ("Gewone", "GEWOON"), ("Fijn", "FIJN"))}
        self.assertEqual({n: int(m) for n, m in re.findall(r"\b(\w+) = (\d+)[,;]", CODE.split("class Venster : Form")[1]) if n in maten}, maten)

    def test_het_open_venster_past_op_een_kleine_laptop(self):
        """1366 × 768 bij 150 %, met een titelbalk van 46 en een taakbalk van 72 (werk/startvenster.md)."""
        v = startvenster
        ring = 2 * (v.RINGDIK + v.SPLEET)
        for systeem in ("windows", "linux"):
            lijsten = sum(i["geavanceerd"] and i.get("systeem", systeem) == systeem for i in GEGEVENS["instellingen"])
            hoog = 28 * v.BLOK + v.ONDER + lijsten * (v.LIJST + ring) + 6 + v.KNOP + ring + v.ONDER
            self.assertLessEqual(1.5 * hoog + 46 + 72, 768)
            self.assertLessEqual(1.5 * (v.LINKS + v.RECHTS), 1366)

    def test_de_voorwaarden_staan_op_de_eigen_website(self):
        self.assertEqual(GEGEVENS["adres_voorwaarden"], f"https://{WEBADRES}/voorwaarden.html")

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
    def test_op_linux_alleen_met_sudo(self):
        for wie, mag in ((0, True), (1000, False)):
            with mock.patch.object(os, "geteuid", return_value=wie):
                self.assertEqual(beheerder.is_beheerder(), mag)
        for kaart, mag in (("0 0 4294967295", True), ("0 1000 1", False), ("", True)):
            with mock.patch.object(os, "geteuid", return_value=0), mock.patch.object(Path, "read_text", return_value=kaart):
                self.assertEqual(beheerder.is_beheerder(), mag)

    @unittest.skipIf(os.name == "nt", "alleen Linux")
    def test_op_linux_verder_als_het_kind(self):
        """Met sudo gaat het wissen verder als de eigenaar van de gegevens, in deze volgorde: na setuid mag de rest niet meer."""
        gedaan = []
        van = mock.Mock(**{"lstat.return_value": mock.Mock(st_uid=1001, st_gid=1002)})
        with mock.patch.object(os, "geteuid", return_value=0), mock.patch.object(os, "setgroups", lambda g: gedaan.append(g)), \
                mock.patch.object(os, "setgid", gedaan.append), mock.patch.object(os, "setuid", gedaan.append):
            beheerder._word_eigenaar(van)
        self.assertEqual(gedaan, [[], 1002, 1001])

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


class TestZonderVenster(unittest.TestCase):
    def test_zonder_lettertypen_komt_de_tekst(self):
        """Een Linux zonder één lettertype: tkinter opent wel, maar elk venster met tekst crasht."""
        for fout in (None, RuntimeError("failed to allocate font")):
            tk = mock.MagicMock()
            tk.font.nametofont.return_value.actual.side_effect = fout
            with mock.patch.dict(sys.modules, {"tkinter": tk, "tkinter.font": tk.font}), mock.patch.dict(os.environ, {"DISPLAY": ":1"}):
                self.assertIs(startvenster._tkinter(), None if fout else tk)
            tk.Tk.return_value.destroy.assert_called_once()


class TestLinux(unittest.TestCase):
    """Het startvenster op Linux: kern/startkeuze.py, venster/linux.py en de tekst van venster/startvenster.py. Het echte venster, een echte terminal en 2
    echte accounts: tools/startvenster_linux.py (op GitHub op 5 soorten Linux)."""

    def setUp(self):
        map_ = tempfile.TemporaryDirectory()
        self.addCleanup(map_.cleanup)
        self.map = Path(map_.name)
        for m in (mock.patch.dict(os.environ, {"LEERAVONTUUR_DATA": str(self.map / "data"), "XDG_DATA_HOME": str(self.map / "deel"), "XDG_CURRENT_DESKTOP": ""}),
                  mock.patch.object(linux, "WACHT", 0)):
            m.start()
            self.addCleanup(m.stop)

    def test_elke_tekst_wordt_gebruikt(self):
        bron = Path(startvenster.__file__).read_text(encoding="utf-8")
        for sleutel in startkeuze.Start().teksten:
            if sleutel not in ("niet_gevonden", "lukt_niet"):      # die zegt alleen Windows
                self.assertRegex(bron, f'"{sleutel}"|\\[\'{sleutel}\'\\]', sleutel)

    def test_zonder_iets_te_kiezen(self):
        s = startkeuze.Start()
        self.assertEqual([i["id"] for i in s.instellingen], [i["id"] for i in GEGEVENS["instellingen"] if i["id"] != "terminal"])
        self.assertEqual(s.argumenten(s.maat((1920, 1080))), ["--venster", "120x40"])
        self.assertEqual([s.maat(m) for m in ((1366, 768), (1180, 840), None)], ["120x30", "120x40", "120x30"])
        self.assertFalse(s.ini.exists())

    def test_de_keuze_blijft_bewaard(self):
        s = startkeuze.Start()
        s.kies("kleuren", s.instellingen[0]["keuzes"][2])
        s = startkeuze.Start()
        self.assertEqual(s.argumenten("120x30", ["--toets"]), ["--kleurenblind", "blauw-geel", "--venster", "120x30", "--toets"])
        s.ini.write_text("[start]\nkleuren = paars\nonzin\nmuis = uit\n", encoding="utf-8")
        self.assertEqual(startkeuze.Start().argumenten("120x30"), ["--geen-muis", "--venster", "120x30"])
        s.ini.write_bytes(b"\xff\xfe")
        self.assertEqual(startkeuze.Start().argumenten("120x30"), ["--venster", "120x30"])

    def test_elke_terminal_krijgt_de_hele_opdracht(self):
        wat = ["/usr/bin/python3", "/thuis/Zeven mijl/leeravontuur.py", "--venster", "120x40"]
        for t in linux.TERMINALS:
            o = linux.opdracht(t, "120x40", wat)
            self.assertEqual(o[0], t)
            self.assertTrue(o[-4:] == wat or shlex.split(o[-1]) == wat, o)
            self.assertNotIn("{", "".join(o))

    def test_de_terminal_van_het_bureaublad_eerst(self):
        with mock.patch.object(linux.shutil, "which", side_effect=lambda t: t in ("konsole", "gnome-terminal", "kgx", "xterm")):
            self.assertEqual(linux.terminals("KDE")[0], "konsole")
            self.assertEqual(linux.terminals("ubuntu:GNOME")[:2], ["gnome-terminal", "kgx"])
            self.assertEqual(set(linux.terminals("iets")), {"konsole", "gnome-terminal", "kgx", "xterm"})

    def test_lukt_een_terminal_niet_dan_de_volgende(self):
        with mock.patch.object(linux, "terminals", return_value=["konsole", "kitty", "xterm"]), \
                mock.patch.object(linux.subprocess, "Popen", side_effect=[OSError, mock.Mock(returncode=1), mock.Mock(returncode=None)]) as start:
            self.assertTrue(linux.open_terminal("120x40", ["zevenmijl"], self.map))
            self.assertEqual([c[0][0][0] for c in start.call_args_list], ["konsole", "kitty", "xterm"])
        with mock.patch.object(linux, "terminals", return_value=[]):
            self.assertFalse(linux.open_terminal("120x40", ["zevenmijl"], self.map))

    def test_in_het_menu_de_nieuwste(self):
        pad = self.map / "deel" / "applications" / "leeravontuur.desktop"
        self.assertTrue(linux.in_menu_bij_start())          # de eerste keer
        self.assertFalse(linux.in_menu_bij_start())
        nu = pad.read_text(encoding="utf-8")
        ander = self.map / "ander" / "leeravontuur"
        (ander / "inhoud" / "icoon").mkdir(parents=True)
        verwijst = f"[Desktop Entry]\nIcon={(ander / 'inhoud' / 'icoon' / 'zevenmijl.png').as_posix()}\n"
        for versie, blijft in (("99.10.0", True), ("0.9.1", False)):
            (ander / "__init__.py").write_text(f'VERSIE = "{versie}"\n', encoding="utf-8")
            pad.write_text(verwijst, encoding="utf-8")
            self.assertFalse(linux.in_menu_bij_start())
            self.assertEqual(pad.read_text(encoding="utf-8"), verwijst if blijft else nu)
        (ander / "__init__.py").unlink()                     # die map is weg
        pad.write_text(verwijst, encoding="utf-8")
        linux.in_menu_bij_start()
        self.assertEqual(pad.read_text(encoding="utf-8"), nu)

    def test_een_map_met_vreemde_tekens_in_het_menu(self):
        self.assertEqual(linux._tussen_aanhalingstekens("/thuis/100% $x"), '"/thuis/100%% \\\\$x"')

    def tekst(self, antwoorden, doe):
        uit = io.StringIO()
        with mock.patch("builtins.input", side_effect=[*antwoorden, EOFError]), contextlib.redirect_stdout(uit):
            klaar = doe(startkeuze.Start())
        return klaar, uit.getvalue()

    def test_als_tekst(self):
        self.assertEqual([self.tekst([n], startvenster.als_tekst)[0] for n in ("1", "2", "3", "", "10", "x")], [(), ("--toets",), ("--ouder",), None, None, None])
        klaar, uit = self.tekst(["4", "4", "1"], startvenster.als_tekst)
        self.assertEqual((klaar, startkeuze.Start().argumenten("120x30")[0]), ((), "--contrast"))
        self.assertIn("Kleuren: Hoog contrast", uit)
        self.tekst(["9", "10"], startvenster.als_tekst)
        self.assertEqual(startkeuze.Start().argumenten("120x30"), ["--venster", "120x30"])

    def test_met_sudo_alleen_het_wachtwoord(self):
        with mock.patch.object(startvenster, "accounts", return_value=[]):
            self.assertIn("nog geen gegevens", self.tekst([], startvenster.als_beheerder)[1])
        with mock.patch.object(startvenster, "accounts", return_value=[("Mila", Path("/a")), ("Noor", Path("/b"))]), \
                mock.patch.object(startvenster.subprocess, "run", return_value=mock.Mock(returncode=0)) as wis:
            self.assertEqual(self.tekst([""], startvenster.als_beheerder)[0], 1)
            wis.assert_not_called()
            code, uit = self.tekst(["2"], startvenster.als_beheerder)
            self.assertEqual((code, wis.call_args[0][0][-2:]), (0, ["--wachtwoord-wissen", str(Path("/b"))]))
        self.assertNotIn("Kleuren", uit)

    def test_wie_het_gewoon_opent_ziet_niets_van_het_wachtwoord(self):
        _, uit = self.tekst([""], startvenster.als_tekst)
        self.assertNotIn("achtwoord", uit)

    def test_het_startbestand(self):
        tekst = (WORTEL / "zevenmijl-linux.sh").read_text(encoding="utf-8")
        self.assertIn("[ $# -eq 0 ] && set -- --startvenster", tekst)
        self.assertNotIn("startvenster", maak_parser().format_help())


if __name__ == "__main__":
    unittest.main()
