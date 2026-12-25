"""Kijk, Probeer en vervagen bij een beeld en bij een vraagstuk (1.70.0, werk/leerstof.md, vorm C en D): kern/beeld_les.py en
kern/wiskunde/les_data.py, les_klok.py, les_beeld.py en les_vraagstukken.py."""

import curses
import random
import unittest
from unittest import mock

try:
    from .test_schermen import OK, Basis, hm, leerstof_vak, menu_onderwerp
except ImportError:
    from test_schermen import OK, Basis, hm, leerstof_vak, menu_onderwerp

from leeravontuur.kern import catalogus, les as L
from leeravontuur.kern import vervagen as V
from leeravontuur.kern.leerjaren import LEERJAREN
from leeravontuur.kern.instellingen import Instellingen
from leeravontuur.terminal import curriculum as CU
from leeravontuur.terminal.modellen import teken_model
from leeravontuur.terminal.nepscherm import NepScherm
from leeravontuur.terminal.scherm import Scherm
from leeravontuur.terminal.schermen import les as schermles
from leeravontuur.terminal.tekst import regels as breek

BEELDEN = [o for o in catalogus.ONDERWERPEN.values() if o.les and o.les_met_regels and o.id.startswith("wiskunde.")]
PER_SOORT = 15


def voorbeelden():
    for o in BEELDEN:
        for jaar in LEERJAREN:
            for soort, _, _ in L.soorten(o, jaar):
                for i in range(PER_SOORT):
                    yield o, jaar, soort, L.voorbeeld(o, soort, jaar, None, random.Random(i))


class TestVoorbeelden(unittest.TestCase):
    def test_de_15_onderwerpen(self):
        self.assertEqual({o.id.removeprefix("wiskunde.") for o in BEELDEN}, {
            "breuken.zien", "procenten.honderdveld", "eenheden.klok", "meten.echt", "data.grafieken", "data.kans", "data.logica",
            "meetkunde.rooster", "meetkunde.hoeken", "meetkunde.coordinaten", "meetkunde.figuren", "meetkunde.spiegelen",
            "vraagstukken.oplossen", "vraagstukken.speurneus", "vraagstukken.schatten"})

    def test_elke_soort_heeft_een_geheugensteuntje(self):
        for o in BEELDEN:
            for jaar in LEERJAREN:
                for i in range(60):
                    v = o.maak(jaar, rng=random.Random(i))
                    self.assertTrue(o.steun.get(o.les_soort(v)), (o.id, jaar, o.les_soort(v)))
                    kort = V.Leerstof(o, v, V.GATEN).blad(o.spiekbrief())
                    self.assertFalse([t for t, rol in kort if rol == "dim"], o.id)

    def test_elk_voorbeeld_past_en_het_juiste_antwoord_is_juist(self):
        for o, jaar, soort, vb in voorbeelden():
            waar = (o.id, jaar, soort, vb.vraag.tekst)
            gaten = [r for r in vb.regels if r.gat]
            self.assertTrue(gaten, waar)
            self.assertLessEqual(schermles.TEKENING_Y + schermles.RIJ_H * len(vb.regels) + max(len(r.keuzes) for r in vb.regels) + 1, 28, waar)
            self.assertLessEqual(len(breek(vb.regels[0].tekst, 107)), 2, waar)
            invullen = L.Invullen(vb)
            for i, r in enumerate(vb.regels[1:], 1):
                self.assertTrue(r.uitleg, waar)
                if r.gat:
                    self.assertFalse(r.kijk_na(r.getal), (*waar, r.tekst))
                if r.keuzes:
                    self.assertIn(r.getal, r.keuzes, waar)
                    self.assertEqual(len(set(r.keuzes)), len(r.keuzes), waar)
                if vb.beeld:   # links van het beeld, en de uitleg op 2 regels eronder
                    self.assertLessEqual(8 + len(r.tekst) - len(r.getal) + (invullen.breedte(i) + 2 if r.gat else 0), schermles.TEKENING_X, (*waar, r.tekst))
                    self.assertLessEqual(max((len(k) for k in r.keuzes), default=0) + 10, schermles.TEKENING_X, waar)
                    for uitleg in (r.uitleg, r.hint):
                        self.assertLessEqual(len(breek(uitleg, 66)), 2, (*waar, uitleg))

    def test_het_beeld_past_naast_de_regels(self):
        s = Scherm(NepScherm(), Instellingen(), False)
        for o, jaar, soort, vb in voorbeelden():
            for model in vb.beeld or ():
                h, b = teken_model(s, 0, model, 0, eigen_venster=True)
                self.assertTrue(0 < h <= 15 and b <= 66, (o.id, jaar, soort, type(model).__name__, h, b))

    def test_vraagstuk_met_een_duur_krijgt_een_ander_voorbeeld(self):
        """'2 u 30 min' is geen getal dat het kind in een gat kan typen."""
        for i in range(60):
            vb = L.voorbeeld(catalogus.ONDERWERPEN["wiskunde.vraagstukken.oplossen"], "stappen", "5", None, random.Random(i))
            self.assertFalse([r.tekst for r in vb.regels if "min" in r.getal.split()])


class TestVervagen(unittest.TestCase):
    def test_het_korte_blad_heeft_nog_regels(self):
        for o in BEELDEN:
            kort = o.blad_kort or L.zonder_voorbeelden(o.spiekbrief())
            self.assertGreaterEqual(sum(1 for tekst, rol in kort if tekst.strip() and rol != "accent"), 1, o.id)
            self.assertLessEqual(len(kort), len(o.spiekbrief()), o.id)


class TestScherm(Basis):
    def pad(self, o):
        d = CU.domein_van(menu_onderwerp(o))
        vak = CU.vak_van(d)
        plaats = [x for x in vak.domeinen if any(m.spiek for m in x.onderwerpen)].index(d)
        pad = [OK, OK, hm("Leerstof"), *leerstof_vak(vak), *[curses.KEY_DOWN] * plaats, OK]
        label = next((x.label for x in d.lessen_erbij if o.id in x.opslag), menu_onderwerp(o).label)
        menu = self.speel(pad, opslag=self.opslag(("Test", "5")))[0].laatste
        return [*pad, next(r.split(".")[0].strip("│▸► ") for r in menu.splitlines() if f". {label}" in r)]

    def test_probeer_tot_het_einde(self):
        """Bij elk onderwerp: kiezen en typen tot alles klopt, met het beeld erbij. Er wordt niets bewaard, en er komt geen klokvenster."""
        for o in BEELDEN:
            v = L.voorbeeld(o, L.soorten(o, "5")[0][0], "5", None, random.Random(3))
            toetsen = []
            for r in (r for r in v.regels if r.gat):
                toetsen += [schermles.LETTERS[r.keuzes.index(r.getal)], OK] if r.keuzes else [*r.getal, OK]
            with mock.patch.object(schermles.L, "voorbeeld", return_value=v):
                scherm, app = self.speel([*self.pad(o), "1", "p", *toetsen], opslag=self.opslag(("Test", "5")))
            self.assertIn("✔ " + L.ALLES_JUIST, scherm.laatste, o.id)
            self.assertEqual(app.opslag.recente_antwoorden(app.kind.id, o.id, 5), [])


if __name__ == "__main__":
    unittest.main()
