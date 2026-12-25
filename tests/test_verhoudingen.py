"""Vraagstukken › Verhoudingen (W4, 0.49) en bouwsteen B4, de invultabel: de verhoudingstabel aanvullen, de regel van
drie, recht of omgekeerd evenredig, gelijke verhoudingen en verhoudingsgewijs vergelijken."""

import curses
import random
import unittest
from decimal import Decimal
from unittest import mock

from leeravontuur.kern import leerjaren
from leeravontuur.kern.modellen import Invultabel, invul_tekst, lees_invul
from leeravontuur.kern.onderwerp import Vraag
from leeravontuur.kern.werkwijze import HINTS
from leeravontuur.kern.wiskunde import verhoudingen as VH
from leeravontuur.terminal.invultabel import VUL_ALLES

try:
    from .test_schermen import ESC, OK, Basis, vaste_vraag
    from .test_schermen import naar as naar_onderwerp
except ImportError:
    from test_schermen import ESC, OK, Basis, vaste_vraag
    from test_schermen import naar as naar_onderwerp

D = Decimal
O = VH.VERHOUDINGEN
STOP = [ESC] * 7
TAB = 9


def tabel_vraag():
    """personen 9 12 ? 18 · g bloem 36 48 60 ? (× 4): leeg zijn 15 (boven) en 72 (onder)."""
    model = Invultabel(["personen", "g bloem"], [["9", "12", None, "18"], ["36", "48", "60", None]])
    d = {"soort": "tabel", "koppen": ["personen", "g bloem"], "boven": ["9", "12", "15", "18"],
         "onder": ["36", "48", "60", "72"], "r": "4", "leeg": [[0, 2], [1, 3]], "onderwerp": "tabel", "klad": "nee"}
    return Vraag(O.id, f"{O.id}:tabel:personen:9/12/15/18x4:02/13", "Vul de verhoudingstabel aan.", "15 en 72",
                 invoer="invultabel", model=model, data=d)


class TestKern(unittest.TestCase):
    def test_lees_invul(self):
        self.assertEqual([lees_invul(t) for t in ("6 en 9", "6;9", "6, 9 en 12", "1,50 en 3", "6 en x", "")],
                         ["6 en 9", "6 en 9", "6, 9 en 12", "1,5 en 3", None, None])
        self.assertIsNone(lees_invul("6", 2))
        self.assertEqual(invul_tekst(["6"]), "6")

    def test_alle_soorten_en_leerjaren(self):
        rng = random.Random(7)
        gezien = set()
        for jaar in leerjaren.LEERJAREN:
            if not O.aangeboden(jaar):
                continue
            for _ in range(250):
                v = O.maak(jaar, rng=rng)
                gezien.add(v.data["soort"])
                self.assertEqual(O.onderwerp_van_sleutel(v.sleutel), v.data["soort"])
                gegeven = O.lees_vraag(v, v.verwacht)
                self.assertTrue(O.nakijken(v, gegeven), (v.tekst, v.verwacht))
                self.assertIsNone(O.diagnose(v, gegeven))
                self.assertTrue(O.uitleg(v) and O.tip(v))
                if O.klad_voor(v):
                    self.assertIsNotNone(O.oplossing(v), v.tekst)
                self.assertIn((O.kop_op_spiekbrief(v), "accent"), O.spiekbrief())
                if v.invoer == "invultabel":
                    self.assertEqual(len(v.model.rijen[0]), len(v.model.rijen[1]))
                    self.assertTrue(all(c is not None for c in (v.model.rijen[0][0], v.model.rijen[1][0])))
        self.assertEqual(gezien, set(VH.SOORTEN))
        self.assertFalse(O.aangeboden("3"))
        self.assertEqual(O.parameters("4")["soorten"], ["tabel"])

    def test_denkfouten_tabel(self):
        v = tabel_vraag()
        self.assertEqual(O.diagnose(v, "15 en 45")[0], "vh_optellen")  # 36 + (18 − 9)
        self.assertEqual(O.diagnose(v, "15 en 4,5")[0], "vh_omgekeerd")  # 18 : 4
        self.assertIsNone(O.diagnose(v, "15 en 70"))
        self.assertFalse(O.nakijken(v, "15 en 70"))
        self.assertIsNone(O.diagnose(v, lees_invul("15 en -60")))  # een minteken (−) liet het vroeger crashen

    def test_bedrag_breekt_niet(self):
        from leeravontuur.terminal.tekst import regels
        self.assertEqual(regels("Voor 8 kg appels betaal je € 6. Hoeveel?", 30),
                         ["Voor 8 kg appels betaal je", "€ 6. Hoeveel?"])

    def test_denkfouten_regel_van_drie_en_gelijke_verhouding(self):
        rng = random.Random(2)
        v = O.maak_met({"soorten": ["regel_van_drie"]}, rng)
        a, b, x = v.data["a"], v.data["b"], D(v.data["x"])
        self.assertEqual(O.diagnose(v, x + b - a)[0], "vh_optellen")
        self.assertEqual(O.diagnose(v, x * a / b)[0], "vh_omgekeerd")
        for _ in range(30):
            v = O.maak_met({"soorten": ["gelijke_verhouding"]}, rng)
            g, gat = v.data["getallen"], v.data["gat"]
            self.assertEqual(O.diagnose(v, D(g[gat ^ 2] + g[gat ^ 1] - g[gat ^ 3]))[0], "vh_optellen")

    def test_recht_en_omgekeerd_verwisseld(self):
        v = O.maak_met({"soorten": ["soort_evenredig"]}, random.Random(1), {"soort": "soort_evenredig"})
        fout = VH.OMGEKEERD if v.antwoord == VH.RECHT else VH.RECHT
        if v.antwoord != VH.GEEN:
            self.assertEqual(O.diagnose(v, fout)[0], "vh_omgekeerd")
        self.assertIn(v.antwoord, v.model.opties)


class TestInvultabel(Basis):
    def speel_vraag(self, v, toetsen):
        o = self.opslag(("Test", "5"))
        with mock.patch.object(O, "maak", vaste_vraag(O, [v, v])):
            scherm, app = self.speel([*naar_onderwerp(O), *toetsen, *STOP], opslag=o)
        return scherm, o.antwoorden(app.kind.id)

    def test_invullen_met_toetsen(self):
        scherm, rijen = self.speel_vraag(tabel_vraag(), ["1", "5", TAB, "7", "2", OK])
        self.assertEqual((rijen[0]["gegeven"], rijen[0]["juist"]), ("15 en 72", True))
        self.assertTrue(self.ergens(scherm, "personen"))
        self.assertTrue(self.ergens(scherm, HINTS["invultabel"].split(" · ")[0]))

    def test_klik_en_pijltjes(self):
        toetsen = [("klik_op", ("cel", 1)), "7", "2", curses.KEY_UP, "1", "5", OK]
        _, rijen = self.speel_vraag(tabel_vraag(), toetsen)
        self.assertEqual((rijen[0]["gegeven"], rijen[0]["juist"]), ("15 en 72", True))

    def test_eerst_alles_invullen(self):
        scherm, rijen = self.speel_vraag(tabel_vraag(), ["1", "5", OK])
        self.assertEqual(rijen, [])  # niets nagekeken, niets bewaard
        self.assertTrue(self.ergens(scherm, VUL_ALLES))

    def test_tweede_kans_en_fout(self):
        toetsen = ["1", "5", TAB, "7", "0", OK, curses.KEY_BACKSPACE, curses.KEY_BACKSPACE, "4", "5", OK]
        scherm, rijen = self.speel_vraag(tabel_vraag(), toetsen)
        self.assertEqual(len(rijen), 1)
        self.assertEqual((rijen[0]["gegeven"], rijen[0]["juist"], rijen[0]["diagnose"]),
                         ("15 en 45", False, "vh_optellen"))
        self.assertTrue(self.ergens(scherm, "Probeer nog eens"))
        self.assertTrue(self.ergens(scherm, "Het juiste antwoord is 15 en 72"))
        self.assertTrue(self.ergens(scherm, "✘"))


if __name__ == "__main__":
    unittest.main()
