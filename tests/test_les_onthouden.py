"""Kijk en Probeer bij leerstof zonder regel (1.71.0, werk/leerstof.md, vorm E): kern/onthouden_les.py."""

import curses
import random
import unittest
from unittest import mock

try:
    from .test_schermen import OK, Basis, hm, leerstof_vak, menu_onderwerp
except ImportError:
    from test_schermen import OK, Basis, hm, leerstof_vak, menu_onderwerp

from leeravontuur.kern import catalogus, les as L, onthouden_les as OL
from leeravontuur.kern import vervagen as V
from leeravontuur.kern.leerjaren import LEERJAREN
from leeravontuur.terminal import curriculum as CU
from leeravontuur.terminal.schermen import les as schermles
from leeravontuur.terminal.tekst import regels as breek

ONTHOUDEN = [catalogus.ONDERWERPEN[i] for i in ("taal.spelling.ei_au", "taal.werkwoordspelling.vt_sterk", "taal.woordenschat.synoniemen",
                                                "taal.woordenschat.uitdrukkingen")]
KEER = 80


def voorbeelden():
    for o in ONTHOUDEN:
        for jaar in LEERJAREN:
            for soort, _, _ in L.soorten(o, jaar):
                for i in range(KEER):
                    yield o, jaar, soort, L.voorbeeld(o, soort, jaar, None, random.Random(i))


class TestKern(unittest.TestCase):
    def test_elk_rijtje_past_en_klopt(self):
        for o, jaar, soort, vb in voorbeelden():
            waar = (o.id, jaar, soort, [r.tekst for r in vb.regels])
            regels, invullen = vb.regels[1:], L.Invullen(vb)
            self.assertEqual(vb.regels[0].tekst, OL.KOP, waar)
            self.assertEqual(len(regels), OL.AANTAL, waar)
            self.assertEqual(len({r.tekst for r in regels}), OL.AANTAL, waar)
            self.assertLessEqual(schermles.TEKENING_Y + schermles.RIJ_H * len(vb.regels) + max(len(r.keuzes) for r in regels) + 1, 28, waar)
            for i, r in enumerate(regels, 1):
                self.assertTrue(r.gat and r.uitleg and r.hint, waar)
                self.assertFalse(r.kijk_na(r.getal), waar)
                self.assertNotIn(r.getal, r.hint.split(), waar)    # de tip verklapt het gat niet
                breed = max(len(x.tekst) - len(x.getal) + invullen.breedte(j) for j, x in enumerate(regels, 1))
                for tekst in (r.uitleg, r.hint):
                    self.assertLessEqual(len(breek(tekst, 116 - breed - 10)), 2, (*waar, tekst))
                if r.keuzes:   # elk ding heeft zijn eigen antwoord in de lijst
                    self.assertEqual(len(set(r.keuzes)), OL.AANTAL, waar)
                    self.assertEqual(sorted(r.keuzes), sorted(x.getal for x in regels), waar)

    def test_geen_twee_woorden_die_op_elkaar_lijken(self):
        """Twee juiste keuzes voor één woord: dat mag niet."""
        o = catalogus.ONDERWERPEN["taal.woordenschat.synoniemen"]
        a = {"soort": "synoniem", "woord": "vuil", "juist": "vies"}
        self.assertFalse(o.les_past(a, {"soort": "synoniem", "woord": "smerig", "juist": "vies"}))
        self.assertTrue(o.les_past(a, {"soort": "synoniem", "woord": "grappig", "juist": "lollig"}))

    def test_sterke_werkwoorden_met_dezelfde_klank_samen(self):
        o = catalogus.ONDERWERPEN["taal.werkwoordspelling.vt_sterk"]
        rijtjes = [{r.getal for r in L.voorbeeld(o, "rijtje", "6", None, random.Random(i)).regels[1:]} for i in range(KEER)]
        self.assertTrue(any({"bleef", "schreef"} <= r for r in rijtjes))

    def test_deze_leerstof_vervaagt_niet(self):
        for o in ONTHOUDEN:
            self.assertEqual(o.steun, {}, o.id)
            self.assertIsNone(V.bij_vraag(None, None, o, o.maak("5", rng=random.Random(1))), o.id)


class TestScherm(Basis):
    def test_probeer_tot_het_einde(self):
        for o in ONTHOUDEN:
            d = CU.domein_van(menu_onderwerp(o))
            vak = CU.vak_van(d)
            plaats = [x for x in vak.domeinen if any(m.spiek for m in x.onderwerpen)].index(d)
            pad = [OK, OK, hm("Leerstof"), *leerstof_vak(vak), *[curses.KEY_DOWN] * plaats, OK]
            menu = self.speel(pad, opslag=self.opslag(("Test", "5")))[0].laatste
            nr = next(r.split(".")[0].strip("│▸► ") for r in menu.splitlines() if f". {menu_onderwerp(o).label}" in r)
            v = L.voorbeeld(o, L.soorten(o, "5")[0][0], "5", None, random.Random(3))
            toetsen = []
            for r in v.regels[1:]:
                toetsen += [schermles.LETTERS[r.keuzes.index(r.getal)], OK] if r.keuzes else [*r.getal, OK]
            with mock.patch.object(schermles.L, "voorbeeld", return_value=v):
                scherm, app = self.speel([*pad, nr, "1", "p", *toetsen], opslag=self.opslag(("Test", "5")))
            self.assertIn("✔ " + L.ALLES_JUIST, scherm.laatste, o.id)
            self.assertEqual(app.opslag.recente_antwoorden(app.kind.id, o.id, 5), [])


if __name__ == "__main__":
    unittest.main()
