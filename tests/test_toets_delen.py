"""Een toets delen (E6, werk/toetsen.md): kern/toetsen/deel.py, terminal/klembord.py en terminal/schermen/toetsdelen.py.

"Klaar als": een toets van Linux opent op Windows met hetzelfde ID. tests/oude_deelcodes.json is op Linux gemaakt; de CI opent elke
code en elk bestand ook op Windows, in elke latere versie."""

import base64
import json
import random
import subprocess
import tempfile
import unittest
import zlib
from pathlib import Path
from unittest import mock

from leeravontuur.kern import klok
from leeravontuur.kern.opslag import Opslag
from leeravontuur.kern.toetsen import deel as DL
from leeravontuur.kern.toetsen import publicatie as PB
from leeravontuur.kern.toetsen import recept as RC
from leeravontuur.terminal import klembord
from leeravontuur.terminal.scherm import ESC
from tests.test_toets_afname import OPTELLEN, SOORTEN, TAFELS, toets_van
from tests.test_toets_bouwer import ENTER, Schermen, typ

OUDE = Path(__file__).resolve().parent / "oude_deelcodes.json"
GOED = (RC.ReceptFout, RC.AndereVragen)


def publicatie(*ids, **velden):
    return PB.Publicatie(toets_van(*(ids or (TAFELS, OPTELLEN))), **velden)


class Delen(unittest.TestCase):
    def test_heen_en_terug(self):
        """Dezelfde titel, hetzelfde ID, dezelfde vragen; nooit het uur of het wachtwoord van de ander."""
        p = publicatie(van=klok.iso(), tot=klok.iso(), wachtwoord="hash", variant_van="K7M4P")
        for terug in (DL.van_code(DL.code(p)), DL.van_bestand(DL.bestand(p))):
            self.assertEqual((terug.id, terug.toets.vingerafdruk(), terug.variant_van), (p.id, p.toets.vingerafdruk(), "K7M4P"))
            self.assertEqual((terug.van, terug.tot, terug.wachtwoord), ("", "", ""))
        self.assertNotIn("hash", str(DL._open(DL.bestand(p)[len(DL.BESTAND):].strip(), "")))

    def test_elke_soort_vraag_in_een_bestand(self):
        for sleutel, (stuk, regel, jaar) in SOORTEN.items():
            with self.subTest(sleutel):
                t = RC.Toets(RC.M.Matrijs("Proef", "toets", jaar, (RC.dataclasses.replace(regel, aantal=((1, 1),)),)), (stuk,))
                self.assertEqual(DL.van_bestand(DL.bestand(PB.Publicatie(t))).toets, t)

    def test_oude_codes_en_bestanden(self):
        """Rood? Deze versie leest een oude code niet meer: zet dat in de CHANGELOG, en zet "anders_vanaf" met die versie. Een
        bestand moet altijd blijven werken."""
        for oud in json.loads(OUDE.read_text(encoding="utf-8")):
            with self.subTest(oud["id"]):
                p = DL.van_bestand(oud["bestand"])
                self.assertEqual((p.id, p.toets.id, p.variant_van), (oud["id"], oud["id"], oud["variant_van"]))
                if oud["anders_vanaf"]:
                    self.assertRaises(RC.AndereVragen, DL.van_code, oud["code"])
                else:
                    self.assertEqual(DL.van_code(oud["code"]).id, oud["id"])

    def test_een_code_uit_een_mail(self):
        """Regels afgebroken, spaties en tabs erbij: dat telt niet."""
        code = DL.code(publicatie())
        rommel = "  " + "\r\n> ".join(code[i:i + 60] for i in range(0, len(code), 60)).replace("> ", "\t") + "\n"
        self.assertTrue(DL.is_code(rommel))
        self.assertEqual(DL.van_code(rommel).id, publicatie().id)

    def test_onzin_is_altijd_een_nette_fout(self):
        """Een stuk weg, een letter anders, vreemde gegevens: nooit een andere fout, nooit een andere toets."""
        p, rng = publicatie(), random.Random(1)
        code, bestand = DL.code(p), DL.bestand(p)
        vreemd = [[], {}, 5, "x", None, [1, 2], [{}, ""], {"id": p.id}, {"id": p.id, "toets": {"#": "c", "k": "opslag:Kind", "v": {}}, "versie": "1"},
                  {"id": p.id, "versie": "1.0.0", "variant_van": "", "toets": {"#": "t", "v": []}}]
        gevallen = [(DL.van_code, t) for t in ("", "LT1-", "LT1-!!!", "LA1-ABC", code[:-9], *(DL.CODE + DL._dicht(x) for x in vreemd))]
        gevallen += [(DL.van_bestand, t) for t in ("", DL.BESTAND, bestand[:-20], *(DL.BESTAND + DL._dicht(x) for x in vreemd))]
        for lees, tekst in gevallen:
            with self.subTest(tekst=tekst[:40]):
                self.assertRaises(RC.ReceptFout, lees, tekst)
        for _ in range(300):
            lees, heel = rng.choice([(DL.van_code, code), (DL.van_bestand, bestand)])
            i = rng.randrange(len(heel))
            try:
                self.assertEqual(lees(heel[:i] + rng.choice("ABCxyz019-_") + heel[i + rng.randint(0, 2):]).id, p.id)
            except GOED:
                pass

    def test_een_ander_id_is_beschadigd(self):
        d = DL._open(DL.bestand(publicatie())[len(DL.BESTAND):].strip(), "")
        for anders in ({"id": "K7M4P"}, {"toets": json.loads(json.dumps(d["toets"]).replace("Proef", "Pr\\u001bf"))}):
            self.assertRaises(RC.ReceptFout, DL.van_bestand, DL.BESTAND + DL._dicht({**d, **anders}))

    def test_een_nieuwere_versie(self):
        """Een bestand met iets dat deze versie niet kent: zeg dat hij moet bijwerken."""
        d = DL._open(DL.bestand(publicatie())[len(DL.BESTAND):].strip(), "")
        nieuw = {**d, "versie": "99.0.0", "toets": json.loads(json.dumps(d["toets"]).replace(TAFELS, "wiskunde.nieuw.onderwerp"))}
        with self.assertRaisesRegex(RC.ReceptFout, "gemaakt met 99.0.0. .*Werk eerst bij"):
            DL.van_bestand(DL.BESTAND + DL._dicht(nieuw))

    def test_een_reusachtig_bestand(self):
        """Een kleine code die uitpakt tot gigabytes, maakt de computer niet vast."""
        bom = DL.CODE + base64.urlsafe_b64encode(zlib.compress(b" " * (DL.GROOTST + 1), 9)).decode().rstrip("=")
        self.assertRaises(RC.ReceptFout, DL.van_code, bom)

    def test_bestanden(self):
        p = PB.Publicatie(toets_van(TAFELS), variant_van="K7M4P")
        with tempfile.TemporaryDirectory() as map_, mock.patch.dict("os.environ", LEERAVONTUUR_DOCUMENTEN=map_):
            pad = DL.bewaar_bestand(p)
            self.assertEqual(pad.name, f"Proef B ({p.id}).toets")
            self.assertEqual([x.name for x in DL.bestanden()], [pad.name])
            self.assertEqual(DL.lees_bestand(pad).id, p.id)
            self.assertRaises(RC.ReceptFout, DL.lees_bestand, Path(map_) / "weg.toets")
            pad.write_bytes(b"\xff\xfe\x00")
            self.assertRaises(RC.ReceptFout, DL.lees_bestand, pad)

    def test_wat_er_al_staat_blijft(self):
        """Een toets die hier al staat, houdt haar uur."""
        o = Opslag()
        self.addCleanup(o.sluit)
        p = publicatie(van=klok.iso(), tot=klok.iso())
        PB.bewaar(o, p)
        self.assertEqual(DL.voeg_toe(o, DL.van_code(DL.code(p))).van, p.van)
        self.assertEqual(PB.laad(o, p.id).van, p.van)


class Klembord(unittest.TestCase):
    def test_zonder_klembord(self):
        with mock.patch("shutil.which", return_value=None):
            self.assertEqual((klembord.kopieer("x"), klembord.lees()), (False, ""))

    def test_een_opdracht_die_mislukt(self):
        for fout in (OSError(), subprocess.TimeoutExpired("x", 1), subprocess.CalledProcessError(1, "x")):
            with mock.patch("shutil.which", return_value="x"), mock.patch("subprocess.run", side_effect=fout):
                self.assertEqual((klembord.kopieer("x"), klembord.lees()), (False, ""))


class DeSchermen(Schermen):
    """De tests van Schermen lopen hier niet opnieuw (load_tests)."""

    def deel(self, *toetsen, klembord_="", kan=True):
        self.gekopieerd = []
        with mock.patch.object(klembord, "lees", return_value=klembord_), mock.patch.object(
                klembord, "kopieer", side_effect=lambda t: self.gekopieerd.append(t) or kan):
            return self.speel([*self.NAAR_LERAAR, *toetsen])

    def test_kopieren(self):
        p = publicatie()
        PB.bewaar(self.opslag, p)
        naar = [ord("2"), ord("1"), ord("5"), ord("1")]
        self.assertIn("staat op het klembord", self.deel(*naar)[-1])
        self.assertEqual(DL.van_code(self.gekopieerd[0]).id, p.id)
        self.assertIn("Maak een toetsbestand", self.deel(*naar, kan=False)[-1])

    def test_openen_van_het_klembord(self):
        p = publicatie()
        beelden = self.deel(ord("3"), ord("1"), 260, ENTER, klembord_=DL.code(p))
        self.assertTrue(any("Precies dezelfde vragen" in b for b in beelden))
        self.assertIn(f"ID {p.id}", beelden[-1])
        self.assertEqual(PB.laad(self.opslag, p.id).toets, p.toets)
        self.assertIn("staat al bij je toetsen", self.deel(ord("3"), ord("1"), klembord_=DL.code(p))[-1])

    def test_een_code_plakken(self):
        """Ook in stukken: een regeleinde uit de mail opent niets half."""
        p = publicatie()
        code = DL.code(p)
        self.deel(ord("3"), ord("1"), *typ(code[:150]), ENTER, *typ(code[150:]), 266, 260, ENTER)
        self.assertIsNotNone(PB.laad(self.opslag, p.id))
        self.assertIn("Dit is geen deelcode", self.deel(ord("3"), ord("1"), *typ("Hallo collega"), 266)[-1])

    def test_een_bestand(self):
        p = publicatie()
        PB.bewaar(self.opslag, p)
        with tempfile.TemporaryDirectory() as map_, mock.patch.dict("os.environ", LEERAVONTUUR_DOCUMENTEN=map_):
            self.assertIn("Geen toetsbestand gevonden", self.deel(ord("3"), ord("2"))[-1])
            self.assertIn("Het toetsbestand is opgeslagen", self.deel(ord("2"), ord("1"), ord("5"), ord("2"))[-1])
            PB.wis(self.opslag, p.id)
            self.deel(ord("3"), ord("2"), ord("1"), 260, ENTER)
            self.assertIsNotNone(PB.laad(self.opslag, p.id))
            PB.wis(self.opslag, p.id)
            pad, = DL.bestanden()
            self.deel(ord("3"), ord("2"), ord("2"), *typ(f'"{pad}"'), ENTER, 260, ENTER)
            self.assertIsNotNone(PB.laad(self.opslag, p.id))
            self.assertIn("Dit is geen toetsbestand", self.deel(ord("3"), ord("2"), ord("2"), *typ("/nergens/x.toets"), ENTER)[-1])

    def test_niet_nodig(self):
        self.deel(ord("3"), ord("1"), ENTER, ESC, klembord_=DL.code(publicatie()))
        self.assertEqual(PB.alle(self.opslag), [])


def load_tests(loader, _, __):
    """Zonder de geërfde tests van Schermen."""
    uit = unittest.TestSuite(loader.loadTestsFromTestCase(k) for k in (Delen, Klembord))
    uit.addTests(DeSchermen(n) for n in vars(DeSchermen) if n.startswith("test_"))
    return uit


if __name__ == "__main__":
    unittest.main()
