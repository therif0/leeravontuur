"""PDCA module 0 (de basis, 0.99.1): wat het nakijken van de basis vond en oploste."""

import ast
import json
import random
import re
import unittest
from pathlib import Path

from leeravontuur.kern import catalogus as C
from leeravontuur.kern import werkwijze as W
from leeravontuur.kern.rapporten import seconden
from leeravontuur.terminal.app import klein
import hulp  # noqa: F401 (zet de licenties uit)
import test_menu_architecture as TM

KERN = Path(__file__).resolve().parents[1] / "leeravontuur" / "kern"


class TestKleineLetter(unittest.TestCase):
    """▶ Verder toont de vorige oefening midden in een zin: alleen de eerste letter wordt klein (Frans blijft Frans)."""

    def test_klein(self):
        self.assertEqual(klein("Waar spreekt men Frans?"), "waar spreekt men Frans?")
        self.assertEqual(klein("Naar het Nederlands"), "naar het Nederlands")
        self.assertEqual(klein("Tafels"), "tafels")
        self.assertEqual(klein("Frère Jacques"), "Frère Jacques")
        self.assertEqual(klein("× en : met 10, 100, 1000"), "× en : met 10, 100, 1000")
        self.assertEqual(klein(""), "")


class TestVerderFrans(unittest.TestCase):
    """Het scherm: ▶ Verder na Cultuur › Waar spreekt men Frans? (de opstelling van test_menu_architecture)."""
    setUp = TM.TestModiStarten.setUp
    tearDown = TM.TestModiStarten.tearDown
    speel = TM.TestNavigatie.speel

    def test_verder_houdt_de_hoofdletter_van_frans(self):
        self.opslag.zet_algemeen(f"laatste_oefening:{self.kind.id}", json.dumps(
            {"onderwerp": "oefenaar", "vaardigheid": "frans.cultuur.waar", "vorm": "reeks", "niveau": 1,
             "domein": "Cultuur"}))
        beelden = self.speel([TM.OK, TM.OK])
        self.assertTrue(any(re.search(r"▶ Verder +waar spreekt men Frans\?", b) for b in beelden))


class TestSeconden(unittest.TestCase):
    def test_enkelvoud_en_meervoud(self):
        self.assertEqual(seconden(1), "1 seconde")
        self.assertEqual(seconden(0), "0 seconden")
        self.assertEqual(seconden(12), "12 seconden")


class TestHints(unittest.TestCase):
    def test_geen_dubbele_sleutels_in_de_teksten_van_de_werkwijze(self):
        """Een dubbele sleutel in een dict overschrijft stil de eerste (zo verloor Hoeken zijn hint in 0.68)."""
        for pad in KERN.rglob("*.py"):
            for knoop in ast.walk(ast.parse(pad.read_text(encoding="utf-8"))):
                if isinstance(knoop, ast.Dict):
                    sleutels = [k.value for k in knoop.keys if isinstance(k, ast.Constant)]
                    dubbel = {k for k in sleutels if sleutels.count(k) > 1}
                    with self.subTest(pad=pad.name, regel=knoop.lineno):
                        self.assertFalse(dubbel)

    def test_hoeken_noemt_de_woorden(self):
        o = C.ONDERWERPEN["wiskunde.meetkunde.hoeken"]
        for s in range(60):
            v = o.maak("5", rng=random.Random(s))
            if v.invoer == "woord":
                self.assertIn("scherp, recht, stomp", W.hint_voor(v))
                return
        self.fail("geen hoek met een woord als antwoord gevonden")


if __name__ == "__main__":
    unittest.main()
