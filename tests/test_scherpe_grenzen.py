"""1.38.0: exacte grenzen en kleine fouten die een ruime test niet ziet (uit een nazicht: zulke fouten werden expres in de code
gezet, en geen enkele test werd rood)."""

import json
import random
import re
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from fractions import Fraction
from pathlib import Path
from unittest import mock

from leeravontuur.kern import klok, lopend, punten, rapporten, slot, winkel
from leeravontuur.kern.catalogus import ONDERWERPEN
from leeravontuur.kern.getal import lees_breuk, lees_getal
from leeravontuur.kern.herhaling import aan_de_beurt
from leeravontuur.kern.klad import lees_regel
from leeravontuur.kern.onderwerp import Vraag
from leeravontuur.kern.opslag import Opslag
from leeravontuur.kern.sessie import Sessie
from leeravontuur.terminal.klikzones import Klikzones

HIER = Path(__file__).resolve().parent.parent
INHOUD = HIER / "leeravontuur" / "inhoud"


class TestNakijken(unittest.TestCase):
    def test_een_nul_vooraan_is_een_kommagetal(self):
        for tekst, getal in (("0.250", "0.25"), ("0,250", "0.25"), ("1.250", "1250"), ("12.500", "12500"), ("1.25", "1.25"), ("1.250.000", "1250000")):
            self.assertEqual(lees_getal(tekst), Fraction(getal), tekst)

    def test_na_13_uur_telt_24_uur(self):
        o = ONDERWERPEN["wiskunde.eenheden.klok"]
        for soort, antwoord, getypt, juist in (("later", "13.25", "1.25", False), ("later", "13.25", "13.25", True), ("later", "12.55", "0.55", True),
                                               ("vroeger", "13.00", "1.00", False), ("24uur", "13.25", "1.25", False), ("later", "9.25", "21.25", True)):
            v = Vraag(o.id, "x", "", o_minuten(antwoord), data={"soort": soort}, invoer="klok")
            self.assertEqual(o.nakijken(v, o_minuten(getypt)), juist, (soort, antwoord, getypt))

    def test_een_gemengd_getal_heeft_een_kleine_breuk(self):
        o = ONDERWERPEN["wiskunde.breuken.herkennen"]
        for richting, goed, fout in (("naar_gemengd", ["3 6/7"], ["1 20/7", "2 13/7", "27/7", "4 6/7"]), ("naar_onecht", ["27/7"], ["3 6/7", "1 20/7"])):
            v = Vraag(o.id, "x", "", Fraction(27, 7), data={"soort": "onecht", "richting": richting}, invoer="breuk")
            for tekst in goed + fout:
                self.assertEqual(o.nakijken(v, lees_breuk(tekst)), tekst in goed, (richting, tekst))


def o_minuten(tekst):
    from leeravontuur.kern.wiskunde.grootheden import lees_klok
    return lees_klok(tekst)


class TestWerkwoordvormen(unittest.TestCase):
    """Het meervoud van de verleden tijd volgt uit het enkelvoud: zwom → zwommen (nooit "zwomen"), bleef → bleven, gaf → gaven."""

    @staticmethod
    def meervouden(enkel):
        if enkel.endswith(("te", "de")):
            return {enkel + "n"}
        voor, klank, na = re.fullmatch(r"(.*?)([aeiouy]+)([^aeiouy]*)", enkel).groups()
        if not na:
            return {enkel + "en", enkel + "den"}
        zacht = na[:-1] + {"f": "v", "s": "z"}.get(na[-1], na[-1])
        if len(na) == 1 and len(klank) == 1:   # een korte klank: dubbel, of een lange a (nam → namen)
            return {voor + klank + na * 2 + "en"} | ({voor + klank + zacht + "en"} if klank == "a" else set())
        if len(na) == 1 and klank[0] == klank[1:]:
            return {voor + klank[0] + zacht + "en"}
        return {enkel + "en", voor + klank + zacht + "en"}

    def test_alle_lijsten(self):
        lijsten = [json.loads((INHOUD / "taal" / f"{n}.json").read_text(encoding="utf-8")) for n in ("werkwoorden", "woorden")]
        vormen = {}
        for w in (w for lijst in lijsten for rij in lijst.values() if isinstance(rij, list) for w in rij if isinstance(w, dict) and "vt" in w):
            enkel, meer = w["vt"]
            if w["inf"] != "zijn":
                self.assertIn(meer, self.meervouden(enkel), w["inf"])
            self.assertEqual(vormen.setdefault(w["inf"], w["vt"]), w["vt"], "de lijsten zeggen iets anders")
        self.assertGreater(len(vormen), 140)


class TestPuntenEnRapport(unittest.TestCase):
    def test_tips_kosten_nooit_alles(self):
        for extra, minstens in (({}, punten.TIP_KOST_GEWOON), ({"vraagstuk": True}, 5)):
            for tips in (1, 5, 50):
                for fout in ({}, {"eerste_fout": "3"}):
                    for leerjaar in ("4", "5", "6"):
                        p, _ = punten.voor_antwoord(True, "5", leerjaar, "reeks", False, {**extra, **fout, "tips": tips})
                        self.assertGreaterEqual(p, minstens, (extra, fout, tips, leerjaar))

    def test_laatste_fouten_zijn_de_nieuwste(self):
        self.addCleanup(klok.zet, None)
        o = Opslag()
        self.addCleanup(o.sluit)
        kind = o.nieuw_kind("Mila", "5")
        begin = datetime(2026, 12, 1, 9).astimezone()
        klok.zet(begin)
        ses = Sessie(o, kind.id, "reeks", "wiskunde.hoofdrekenen.tafels", "5")
        for i in range(14):
            klok.zet(begin + timedelta(minutes=i))
            ses.antwoord(f"k{i}", f"vraag-{i:02d}", "1", False)
        klok.zet(begin + timedelta(minutes=20))
        tekst = "\n".join(t for t, _ in rapporten.regels(rapporten.maak_rapport(o, kind, rapporten.Periode(begin.date(), begin.date(), "vandaag"))))
        self.assertEqual(re.findall(r"vraag-(\d\d)", tekst.split("LAATSTE FOUTEN")[1]), [f"{i:02d}" for i in range(13, 3, -1)])


class TestKlikzones(unittest.TestCase):
    def test_precies_zo_groot_als_het_vak(self):
        z = Klikzones()
        z.voeg(5, 10, 2, 4, "a")
        raak = {(y, x) for y in range(12) for x in range(20) if z.zoek(y, x)}
        self.assertEqual(raak, {(y, x) for y in (5, 6) for x in (10, 11, 12, 13)})

    def test_een_knop_is_zo_breed_als_haar_tekst(self):
        from leeravontuur.terminal.nepscherm import NepScherm
        from leeravontuur.kern.instellingen import Instellingen
        from leeravontuur.terminal.scherm import Scherm
        s = Scherm(NepScherm(), Instellingen(), False)
        s.nieuw(["Proef"], [("Enter", "ok", "a"), ("Esc", "terug", "b"), ("F1", "", "c")])
        h, _ = s.maat()
        breedte = {actie: b for y, x, _, b, actie in s.zones.zones if y == h - 1}
        self.assertEqual({a: breedte[a] for a in "abc"}, {"a": len("[Enter] ok"), "b": len("[Esc] terug"), "c": len("[F1]")})


class TestKlad(unittest.TestCase):
    def test_uur_of_deling(self):
        for regel, juist in (("20:10=2", True), ("20:10 = 3", False), ("12:12=1", True), ("prijs = 20:10 = 2", True), ("5 x 20:10 = 10", True),
                             ("9:45 + 0:15 = 10:00", True), ("9:45 + 15 min = 10:00", True), ("10:30 - 9:45 = 45", True), ("10:30 - 9:45 = 40", False),
                             ("9:45 = 585", True), ("20:00 = 2", False)):
            self.assertIs(lees_regel(regel).juist, juist, regel)
        self.assertNotIn("60 minuten", lees_regel("20:10 = 3").melding)
        self.assertIn("60 minuten", lees_regel("10:30 - 9:45 = 40").melding)


class TestSchatten(unittest.TestCase):
    def test_de_schatting_ligt_dicht_bij(self):
        o = ONDERWERPEN["wiskunde.vraagstukken.schatten"]
        gezien = 0
        for leerjaar in ("3", "4", "5", "6"):
            for zaad in range(400):
                v = o.maak(leerjaar, rng=random.Random(zaad))
                self.assertNotRegex(v.tekst, r"hoeveel is (hoeveel|wat|hoe)\b")
                if v.data.get("soort") == "bewerking":
                    d, gezien = v.data, gezien + 1
                    precies = {"+": d["a"] + d["b"], "−": d["a"] - d["b"], "×": d["a"] * d["b"]}[d["op"]]
                    schatting = int("".join(re.findall(r"\d", v.verwacht)))
                    self.assertLessEqual(abs(schatting - precies), precies / 10, v.tekst)
        self.assertGreater(gezien, 50)


class TestBewaren(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.map = Path(tmp.name)
        self.o = Opslag.open(self.map / "leeravontuur.db")
        self.addCleanup(lambda: self.o.sluit())
        self.kind = self.o.nieuw_kind("Mila", "5")

    def test_kopen_is_alles_of_niets(self):
        self.o.punten_bij(self.kind.id, 1000, "proef")
        item = next(i for i in winkel.catalogus() if i.prijs)
        echt = self.o._schrijf
        with mock.patch.object(self.o, "_schrijf", lambda sql, w=(): echt("INSERT INTO bestaat_niet VALUES (1)" if "bezit" in sql else sql, w)):
            winkel.koop(self.o, self.kind.id, item, item.prijs, False, "kosten")
        self.assertTrue(self.o.net_mislukt)
        self.assertEqual(self.o.punten_saldo(self.kind.id), 1000)
        winkel.koop(self.o, self.kind.id, item, item.prijs, False, "kosten")
        self.assertEqual(self.o.punten_saldo(self.kind.id), 1000 - item.prijs - winkel.VERZENDKOSTEN)

    def test_2_vensters_betalen_een_pot_maar_1_keer(self):
        data = {"naam": "tafels", "modus": "reeks", "totaal": 10, "boekingen": [[30, "juist antwoord", None]]}
        lopend.Stand(self.o, self.kind.id, "abc", data).bewaar()
        ander = Opslag.open(self.map / "leeravontuur.db")
        for opslag in (self.o, ander):
            lopend.Stand(opslag, self.kind.id, "abc", data).betaal_uit()
        ander.sluit()
        self.assertEqual(self.o.punten_saldo(self.kind.id), 30)

    def test_een_herhaalvraag_van_toen_de_klok_voorliep(self):
        self.addCleanup(klok.zet, None)
        nu = datetime(2026, 12, 1, 9).astimezone()
        klok.zet(nu)
        for naam, dagen in (("vandaag", 0), ("morgen", 1), ("volgende week", 7), ("jaren ver", 366)):
            self.o.herhaal_zet(self.kind.id, "wiskunde.hoofdrekenen.tafels", naam, {}, 1, (nu + timedelta(days=dagen)).date())
        self.assertEqual({i["onderwerp"] for i in aan_de_beurt(self.o, self.kind.id)}, {"vandaag", "jaren ver"})

    def test_niet_kunnen_lezen_is_niet_leeg(self):
        self.assertIsNone(self.o.algemeen("bestaat niet"))
        self.assertTrue(self.o.leest)
        ander = sqlite3.connect(str(self.map / "leeravontuur.db"))
        self.addCleanup(ander.close)
        self.o.con.execute("PRAGMA journal_mode = DELETE")
        self.o.con.execute("PRAGMA busy_timeout = 10")
        ander.execute("BEGIN EXCLUSIVE")
        self.assertIsNone(self.o.algemeen("bestaat niet"))
        self.assertFalse(self.o.leest)
        ander.rollback()
        self.assertEqual(len(self.o.kinderen()), 1)
        self.assertTrue(self.o.leest)


class TestSlot(unittest.TestCase):
    """Een echt 2de programma: het besturingssysteem bewaakt het slot, dus geen enkel oud bestand kan het nog tegenhouden."""

    ANDER = ("import sys, pathlib; sys.path.insert(0, sys.argv[2]); from leeravontuur.kern import slot; m = pathlib.Path(sys.argv[1]);"
             "print(slot.neem(m), flush=True); slot.zet_toets('toets' in sys.argv, m); print('klaar', flush=True); sys.stdin.read()")

    def ander(self, map_, *extra):
        p = subprocess.Popen([sys.executable, "-c", self.ANDER, str(map_), str(HIER), *extra], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self.addCleanup(lambda: (p.kill(), p.communicate()))
        nam = p.stdout.readline().strip()
        self.assertEqual(p.stdout.readline().strip(), "klaar")
        return p, nam == "True"

    def test_2_programma_s(self):
        with tempfile.TemporaryDirectory() as map_:
            map_ = Path(map_)
            self.assertIsNone(slot.bezet(map_))
            p, nam = self.ander(map_, "toets")
            self.assertTrue(nam)
            self.assertRegex(slot.bezet(map_), r"^sinds \d\d:\d\d$")
            self.assertTrue(slot.met_toets(map_))
            self.assertFalse(slot.neem(map_))
            p.kill()   # zoals een stroompanne: niets opgeruimd
            p.communicate()
            self.assertTrue((map_ / slot.BESTAND).read_text().endswith(slot.TOETS))
            self.assertIsNone(slot.bezet(map_))
            self.assertFalse(slot.met_toets(map_))
            self.assertTrue(slot.neem(map_))
            self.addCleanup(slot.geef_vrij, map_)
            self.assertIsNone(slot.bezet(map_))   # van ons
            _, nam = self.ander(map_)
            self.assertFalse(nam)
            slot.geef_vrij(map_)
            p, nam = self.ander(map_)
            self.assertTrue(nam)
            p.kill()
            p.communicate()


if __name__ == "__main__":
    unittest.main()
