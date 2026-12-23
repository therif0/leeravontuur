"""Kijk en Probeer in de Leerstof (1.35.0, werk/leerstof.md): kern/les.py en terminal/schermen/les.py."""

import curses
import random
import unittest
from types import SimpleNamespace
from unittest import mock

from leeravontuur.kern import catalogus, les as L
from leeravontuur.kern.getal import lees_getal
from leeravontuur.kern.klad import lees_regel
from leeravontuur.kern.leerjaren import LEERJAREN
from leeravontuur.kern.wiskunde.hoofdrekenen import SPLITSEN
from leeravontuur.terminal import curriculum as CU
from leeravontuur.terminal.navigatie import ALLES_OP_1_BLAD
from leeravontuur.terminal.scherm import HULP, TAB
from leeravontuur.terminal.schermen import les as schermles
from test_schermen import ESC, OK, Basis, hm

MET_LES = [o for o in catalogus.ONDERWERPEN.values() if o.les]


def voorbeelden(n=60):
    """(onderwerp, leerjaar, Voorbeeld) voor elke les in elk leerjaar."""
    for o in MET_LES:
        for jaar in LEERJAREN:
            for soort, _, _ in L.soorten(o, jaar):
                for i in range(n):
                    yield o, jaar, L.voorbeeld(o, soort, jaar, rng=random.Random(i))


class TestKern(unittest.TestCase):
    def test_er_is_een_les(self):
        self.assertIn(SPLITSEN, MET_LES)

    def test_elke_soort_bestaat_en_heeft_een_oplossing(self):
        for o in MET_LES:
            gezien = {s for jaar in LEERJAREN for s, _, _ in L.soorten(o, jaar)}
            self.assertEqual(gezien, set(o.les), o.id)

    def test_elk_voorbeeld_klopt(self):
        for o, jaar, vb in voorbeelden():
            with self.subTest(o=o.id, jaar=jaar, vraag=vb.vraag.tekst):
                regels = vb.regels
                self.assertGreater(len(regels), 1)
                self.assertIsNone(regels[0].gat)                       # de vraag zelf
                self.assertTrue(regels[1].uitleg)                      # hoe je begint
                for r in regels[1:]:
                    self.assertIsNotNone(lees_getal(r.getal), r.tekst)
                laatste = regels[-1]
                self.assertEqual(lees_getal(laatste.getal), vb.vraag.antwoord)
                for i, r in enumerate(regels[1:], 1):                   # elke regel is evenveel als wat ervoor staat
                    som = f"{regels[0].tekst} {r.tekst}" if r.tekst.startswith("=") else r.tekst
                    self.assertIsNot(lees_regel(som).juist, False, som)

    def test_het_gat_is_nieuw_in_zijn_regel(self):
        """91 : 7 = 70 : 7 + __ : 7: het gat is de 21, niet de 7 die er al stond."""
        regels = L._regels("91 : 7", [SimpleNamespace(reken="91 : 7 = 70 : 7 + 21 : 7 = 10 + 3 = 13", waarom="w")], "tip")
        self.assertEqual([r.getal for r in regels], ["", "21", "3", "13"])
        self.assertEqual([r.uitleg for r in regels], ["", "tip", "w", L.KLAAR])

    def test_andere_getallen(self):
        vb = L.voorbeeld(SPLITSEN, "deel_splitsen", "5", rng=random.Random(1))
        for i in range(50):
            nieuw = L.voorbeeld(SPLITSEN, "deel_splitsen", "5", vb, random.Random(i))
            self.assertNotEqual(nieuw.vraag.sleutel, vb.vraag.sleutel)
            vb = nieuw

    def test_invullen(self):
        inv = L.Invullen(L.voorbeeld(SPLITSEN, "deel_splitsen", "5", rng=random.Random(1)))
        a, b, c = inv.plaatsen
        self.assertEqual(inv.kijk_na(a)[1], "info")                      # leeg
        inv.getypt[a] = "1"
        self.assertEqual(inv.kijk_na(a), (L.KIJK_ERBOVEN, "fout"))
        inv.getypt[a] = inv.voorbeeld.regels[a].getal
        self.assertEqual(inv.kijk_na(a), ("", ""))
        self.assertEqual(inv.volgende(a), b)
        inv.getypt[c] = inv.voorbeeld.regels[c].getal                    # in een andere volgorde mag ook
        inv.kijk_na(c)
        self.assertEqual(inv.volgende(c), b)
        self.assertEqual(inv.toon(b), (L.ZO_KLOPT_HET, "info"))         # niet "Alles klopt!" als het programma hielp
        self.assertTrue(inv.klaar)


class TestScherm(Basis):
    NAAR = [OK, OK, hm("Leerstof"), "1", "2"]   # Wiskunde › Hoofdrekenen

    def les(self, toetsen, jaar="5"):
        """Speelt toetsen in Splitsen bij :, met telkens hetzelfde eerste voorbeeld (594 : 9). Geeft (scherm, app)."""
        random.seed(5)
        return self.speel([*self.NAAR, "1", "2", *toetsen], opslag=self.opslag(("Test", jaar)))


    def test_het_menu(self):
        scherm, _ = self.speel(self.NAAR)
        self.assertIn("1. Slim × en : (splitsen)", scherm.laatste)
        self.assertIn("2. " + ALLES_OP_1_BLAD, scherm.laatste)
        scherm, _ = self.speel([*self.NAAR, "2"])
        self.assertIn("HANDIG REKENEN", scherm.laatste)
        self.assertIn("› " + ALLES_OP_1_BLAD, scherm.laatste.splitlines()[0])

    def test_kijk_regel_per_regel(self):
        scherm, _ = self.les([OK, OK, OK])
        aantal = [b.count("  = ") for b in scherm.beelden if "┤ Kijk ├" in b]
        self.assertEqual(aantal, [0, 1, 2, 3])
        self.assertIn("zelf proberen", scherm.laatste)

    def test_probeer_met_toetsen_en_klik(self):
        o = self.opslag(("Test", "5"))
        vast = L.voorbeeld(SPLITSEN, "deel_splitsen", "5", rng=random.Random(1))
        getallen = [r.getal for r in vast.regels if r.gat]
        with mock.patch.object(schermles.L, "voorbeeld", return_value=vast):
            scherm, app = self.speel([*self.NAAR, "1", "2", OK, OK, OK, OK, *getallen[0], OK, ("klik_op", ("gat", 3)), *getallen[2], OK,
                                      *getallen[1], OK], opslag=o)
        self.assertIn("✔ " + L.ALLES_JUIST, scherm.laatste)
        self.assertEqual(app.opslag.recente_antwoorden(app.kind.id, SPLITSEN.id, 5), [])   # er wordt niets bewaard

    def test_fout_en_het_getal_vragen(self):
        scherm, app = self.les(["p", OK, "1", OK])
        self.assertIn("✘ " + L.KIJK_ERBOVEN, scherm.laatste)
        scherm, app = self.les(["p", HULP, TAB, curses.KEY_UP, HULP, HULP])
        self.assertIn("! " + L.ZO_KLOPT_HET, scherm.laatste)
        self.assertNotIn("✔", scherm.laatste)
        self.assertEqual(app.opslag.recente_antwoorden(app.kind.id, SPLITSEN.id, 5), [])

    def test_probeer_verklapt_niets(self):
        """Het waarom van een regel (360 : 9 = 40 …) staat er bij Probeer pas na het juiste getal."""
        scherm, _ = self.les([OK, OK, OK])
        self.assertIn("want", scherm.laatste)
        scherm, _ = self.les(["p"])
        self.assertNotIn("want", scherm.laatste)

    def test_andere_getallen_en_oefenen(self):
        scherm, _ = self.les(["n"])
        a, b = [x.splitlines()[3] for x in scherm.beelden if "┤ Kijk ├" in x][:2]
        self.assertNotEqual(a, b)
        scherm, _ = self.les(["o"])
        self.assertIn("Hoe moeilijk?", scherm.laatste)
        self.assertIn("Slim × en : (splitsen) › Reeks van 10", scherm.laatste.splitlines()[0])

    def test_esc_en_de_broodkruimel(self):
        scherm, _ = self.les([ESC])
        self.assertIn("Wat wil je bekijken?", scherm.laatste)
        scherm, _ = self.les([("klik_op", ("kruimel", 4))])                # het onderwerp
        self.assertIn("Wat wil je bekijken?", scherm.laatste)
        scherm, _ = self.les([("klik_op", ("kruimel", 3))])                # het domein
        self.assertIn("Welke leerstof?", scherm.laatste)

    def test_ook_met_s_op_het_onderwerp(self):
        d = next(d for d in CU.VAKKEN[0].domeinen if d.label == "Hoofdrekenen")
        plek = [o.id for o in d.onderwerpen].index("wiskunde.hoofdrekenen.slim_splitsen")
        scherm, _ = self.speel([OK, OK, hm("Wiskunde"), "2", *[curses.KEY_DOWN] * plek, "s"])
        self.assertIn("Wat wil je bekijken?", scherm.laatste)
        self.assertIn("6. " + ALLES_OP_1_BLAD, scherm.laatste)

    def test_elke_les_past_op_het_kleinste_scherm(self):
        """Een regel met zijn gat komt nooit tegen de uitleg, en de uitleg is hoogstens 2 regels."""
        for o, jaar, vb in voorbeelden():
            for r in vb.regels:
                self.assertLessEqual(5 + 2 + len(r.tekst) + schermles.GAT_B + 3, schermles.UITLEG_X, r.tekst)
                self.assertLessEqual(len(schermles.breek(r.uitleg, 120 - 4 - schermles.UITLEG_X)), 2, r.uitleg)
                self.assertLessEqual(len(r.getal), schermles.GAT_B - 2)
            self.assertLessEqual(4 + schermles.RIJ_H * len(vb.regels), 28)


if __name__ == "__main__":
    unittest.main()
