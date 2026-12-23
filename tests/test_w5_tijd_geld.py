"""W5 (0.50), Tijd, geld en snelheid: de klok (dagdeel, de ankerstap, tot op 1 minuut in het 3de), Tijd (de weekdag,
de kalender, de eeuw), Geld (zo weinig mogelijk stukken met de invultabel, winst en verlies), Snelheid vanaf het 5de."""

import random
import unittest
from decimal import Decimal

from leeravontuur.kern import catalogus  # noqa: F401
from leeravontuur.kern import leerjaren
from leeravontuur.kern.getal import rang
from leeravontuur.kern.wiskunde import grootheden as T
from leeravontuur.kern.wiskunde import klok as K

D = Decimal
NIEUW = {K.KLOK: ("dagdeel", "anker"), T.TIJD: ("weekdag", "kalender", "eeuw"), T.GELD: ("stukken", "winst")}


def vraag(o, soort, jaar="5", zaad=1):
    return o.maak_met(o.parameters(jaar), random.Random(zaad), {"soort": soort})


class TestAlleSoorten(unittest.TestCase):
    def test_lezen_nakijken_uitleg(self):
        for o, soorten in NIEUW.items():
            for soort in soorten:
                for jaar in leerjaren.LEERJAREN:
                    p = o.parameters(jaar)
                    if not p or soort not in p["soorten"]:
                        continue
                    for zaad in range(40):
                        v = vraag(o, soort, jaar, zaad)
                        with self.subTest(o=o.id, soort=soort, jaar=jaar, tekst=v.tekst):
                            self.assertEqual(v.data["soort"], soort)
                            g = o.lees_vraag(v, v.verwacht)
                            self.assertTrue(o.nakijken(v, g))
                            self.assertIsNone(o.diagnose(v, g))
                            self.assertTrue(o.uitleg(v) and o.tip(v))
                            self.assertLessEqual(len(v.tekst), 108)
                            if o.klad_voor(v):
                                self.assertIsNotNone(o.oplossing(v))
                            kop = o.kop_op_spiekbrief(v)
                            self.assertIn((kop, "accent"), o.spiekbrief())

    def test_leerlijnen(self):
        self.assertEqual(K.KLOK.parameters("3")["stap"], 1)  # tot op 1 minuut in het 3de
        self.assertNotIn("eeuw", T.TIJD.parameters("4")["soorten"])
        self.assertIn("eeuw", T.TIJD.parameters("5")["soorten"])
        self.assertNotIn("winst", T.GELD.parameters("4")["soorten"])
        self.assertTrue(T.SNELHEID.aangeboden("5"))
        for _ in range(50):  # ronde tijden in het 5de
            self.assertIn(T.SNELHEID.maak("5").data.get("soort"), ("afstand", "tijd", "snelheid"))


class TestKlok(unittest.TestCase):
    def test_dagdeel(self):
        v = vraag(K.KLOK, "dagdeel")
        self.assertEqual(v.model.opties, ["'s nachts", "'s morgens", "'s middags", "'s avonds"])
        self.assertEqual(v.antwoord, K.dagdeel(v.data["t"]))
        self.assertNotIn(v.data["t"] // 60, (0, 6, 12, 18))  # nooit op de grens

    def test_ankerstap(self):
        for zaad in range(30):
            v = vraag(K.KLOK, "anker", zaad=zaad)
            t, a = v.data["t"], v.data["anker"]
            self.assertLessEqual(abs((t - a + 360) % 720 - 360), 25)  # het vaste punt ligt dichtbij
            self.assertEqual(len(set(v.model.opties)), 4)
            if a % 60 == 30:  # vijf over half vier → 4.30 gekozen: half vier gelezen als 4.30
                fout = K.klok12(a + 60)
                self.assertEqual(K.KLOK.diagnose(v, fout)[0], "klok_half")


class TestTijd(unittest.TestCase):
    def test_eeuw(self):
        self.assertEqual([T.eeuw(j) for j in (1302, 1300, 1301, 100, 101, 2025)], [14, 13, 14, 1, 2, 21])
        self.assertEqual([rang(n) for n in (1, 2, 8, 14, 20, 21)], ["1ste", "2de", "8ste", "14de", "20ste", "21ste"])
        v = vraag(T.TIJD, "eeuw")
        v.data["jaar"], v.antwoord = 1302, D(14)
        self.assertEqual([T.TIJD.lees_vraag(v, t) for t in ("14", "14de", "de 14de eeuw", "x")], [14, 14, 14, None])
        self.assertEqual(T.TIJD.diagnose(v, D(13))[0], "tijd_eeuw")
        v.data["jaar"], v.antwoord = 1300, D(13)
        self.assertEqual(T.TIJD.diagnose(v, D(14))[0], "tijd_eeuw")

    def test_kalender_en_weekdag(self):
        v = vraag(T.TIJD, "kalender")
        naam, lengte = T.MAANDEN[v.data["m"]]
        self.assertEqual(v.antwoord, lengte - v.data["dag1"] + v.data["dag2"])
        if lengte != 30:
            self.assertEqual(T.TIJD.diagnose(v, D(30 - v.data["dag1"] + v.data["dag2"]))[0], "tijd_maand_30")
        w = vraag(T.TIJD, "weekdag")
        self.assertEqual(w.antwoord, T.DAGEN[(w.data["start"] + w.data["n"]) % 7])
        self.assertEqual(len(set(w.model.opties)), 4)


class TestGeld(unittest.TestCase):
    def test_zo_weinig_mogelijk_stukken(self):
        v = vraag(T.GELD, "stukken")
        d = v.data
        self.assertEqual(sum(a * m for a, m in zip(d["aantallen"], d["munten"])), d["cent"])
        self.assertEqual(v.invoer, "invultabel")
        self.assertEqual(len(v.model.lege()), len(d["munten"]))
        # het juiste bedrag met meer stukken: een briefje van 20 als 2 × 10
        meer = list(d["aantallen"])
        if meer[0]:
            meer[0] -= 1
            meer[1] += 2
            from leeravontuur.kern.modellen import invul_tekst
            self.assertEqual(T.GELD.diagnose(v, invul_tekst(str(a) for a in meer))[0], "geld_niet_minst")

    def test_winst(self):
        v = vraag(T.GELD, "winst")
        d = v.data
        per = abs(d["verkoop"] - d["inkoop"])
        self.assertEqual(v.antwoord, per * d["n"])
        self.assertEqual(T.GELD.diagnose(v, D(per))[0], "geld_per_stuk")
        self.assertEqual(T.GELD.diagnose(v, D(d["n"] * d["verkoop"]))[0], "geld_omzet")


if __name__ == "__main__":
    unittest.main()
