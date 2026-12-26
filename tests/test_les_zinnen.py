"""Kijk, Probeer en vervagen bij zinnen en stappen (werk/leerstof.md, vorm D; kern/taal/zinnen_les.py): zinsdelen, woordsoorten, een zin
bouwen, het Taaldossier en hoofdletters. De kaartjes met een regel staan in tests/test_les_kaartjes.py."""

import random
import unittest
from types import SimpleNamespace
from unittest import mock

try:
    from .test_schermen import OK, Basis, hm, leerstof_vak, menu_onderwerp
except ImportError:
    from test_schermen import OK, Basis, hm, leerstof_vak, menu_onderwerp

from leeravontuur.kern import catalogus, les as L, licht
from leeravontuur.kern import vervagen as V
from leeravontuur.kern.kaart_les import bouw
from leeravontuur.kern.leerjaren import LEERJAREN
from leeravontuur.kern.taal import woordsoorten as WS, zinnen_les as ZL, zinsontleding as Z
from leeravontuur.terminal import curriculum as CU
from leeravontuur.terminal.schermen import les as schermles

IDS = ("taal.zinsontleding", "taal.woordsoorten.aanduiden", "taal.zinsontleding.bouwen", "taal.zinsontleding.taaldossier",
       "taal.spelling.hoofdletters")
ZINNEN = [catalogus.ONDERWERPEN[i] for i in IDS]
KEER = 40


def alle_voorbeelden():
    for o in ZINNEN:
        for jaar in LEERJAREN:
            for soort, _, _ in L.soorten(o, jaar):
                for i in range(KEER):
                    yield o, jaar, soort, L.voorbeeld(o, soort, jaar, None, random.Random(i))


class TestKern(unittest.TestCase):
    def test_elke_vraag_heeft_een_geheugensteuntje(self):
        for o in ZINNEN:
            for jaar in LEERJAREN:
                for i in range(KEER):
                    v = o.maak(jaar, rng=random.Random(i))
                    self.assertIn(o.les_soort(v), o.steun, o.id)
                    ls = V.Leerstof(o, v, V.GATEN)
                    kort = ls.blad(o.spiekbrief())
                    self.assertFalse([t for t, rol in kort if rol == "dim"])
                    self.assertIsNotNone(licht.nummers(o, v, kort, licht.ALTIJD)[0], (o.id, o.les_soort(v)))

    def test_elk_voorbeeld_klopt_en_past(self):
        for o, jaar, soort, vb in alle_voorbeelden():
            with self.subTest(o=o.id, jaar=jaar, soort=soort, vraag=vb.vraag.tekst):
                self.assertIn(o.les_soort(vb.vraag), soort if isinstance(soort, tuple) else (soort,))
                self.assertGreater(len(vb.regels), 1)
                ux = schermles.Les.uitleg_x(SimpleNamespace(voorbeeld=vb, invullen=L.Invullen(vb)))
                for r in vb.regels[1:]:
                    self.assertTrue(r.uitleg)
                    if r.gat:
                        self.assertTrue(r.hint)
                        self.assertEqual(r.kijk_na(r.getal), "")
                        if r.keuzes:
                            self.assertIn(r.getal, r.keuzes)
                            self.assertEqual(len(set(r.keuzes)), len(r.keuzes))
                            self.assertLessEqual(len(r.keuzes), len(schermles.LETTERS))
                    self.assertLess(5 + 2 + len(r.tekst), ux, r.tekst)
                    for uitleg in (r.uitleg, r.hint):
                        self.assertLessEqual(len(schermles.breek(uitleg, 120 - 4 - ux)), 2, uitleg)
                self.assertLessEqual(5 + schermles.RIJ_H * len(vb.regels) + max(len(r.keuzes) for r in vb.regels) + 1, 28)

    def test_de_stappen_geven_het_antwoord_van_de_oefening(self):
        for o, jaar, soort, vb in alle_voorbeelden():
            v, laatste = vb.vraag, vb.regels[-1]
            with self.subTest(o=o.id, vraag=v.tekst):
                if o.id == "taal.zinsontleding":
                    for r in vb.regels[1:]:
                        lab = next(lab for lab, (voor, _) in ZL.ZINSDEEL.items() if r.tekst.startswith(voor))
                        self.assertEqual(r.getal, Z._tekst(v.model, lab) if v.model.deel(lab) else ZL.GEEN)
                elif o.id == "taal.woordsoorten.aanduiden":
                    soort_van = {}
                    for w in v.model.woorden:
                        soort_van.setdefault(w.tekst, set()).add(WS.NAAM.get(w.soort))
                    for r in vb.regels[1:]:
                        self.assertIn(r.getal, soort_van[r.tekst.split(":")[0]])
                elif v.invoer == "meerkeuze":
                    self.assertEqual(laatste.getal, v.antwoord)

    def test_een_les_zinsdelen_heeft_een_persoonsvorm(self):
        o = catalogus.ONDERWERPEN["taal.zinsontleding"]
        self.assertFalse(any(L.voorbeeld(o, "zin", "6", None, random.Random(i)).vraag.model.samengesteld for i in range(150)))
        self.assertTrue(any(o.les_soort(o.maak("6", rng=random.Random(i))) == "twee" for i in range(150)))

    def test_bouwen_stuk_voor_stuk(self):
        """Het kind kiest uit wat er nog over is; een stuk dat 2 keer voorkomt, staat één keer in de lijst."""
        regels = bouw(["la", "robe", "de", "la", "fille"], [("u", "h")] * 5)
        self.assertEqual([r.getal for r in regels], ["la", "robe", "de", "la"])
        self.assertEqual(regels[0].keuzes, ("de", "fille", "la", "robe"))
        self.assertEqual(regels[-1].tekst, "la robe de la fille")

    def test_zonder_voorbeelden(self):
        """Grijze regels vallen weg, een sleutel met een eigen kleur blijft heel, en geen zin eindigt op een dubbele punt naar niets."""
        blad = [("KOP", "accent"), ("  De regel:", ""), ("    een voorbeeld", "dim"), ("  Nog een:     zo", ""), (" pv  persoonsvorm    geel", "z_pv")]
        self.assertEqual(L.zonder_voorbeelden(blad), [("KOP", "accent"), ("  De regel.", ""), ("  Nog een:", ""), blad[-1]])


class TestScherm(Basis):
    def test_probeer_tot_het_einde(self):
        """In het menu Leerstof, bij elk onderwerp: kiezen en typen tot alles klopt. Er wordt niets bewaard."""
        for o in ZINNEN:
            v = L.voorbeeld(o, next(iter(o.les)), "6", None, random.Random(3))
            toetsen = []
            for r in (r for r in v.regels if r.gat):
                toetsen += [schermles.LETTERS[r.keuzes.index(r.getal)], OK] if r.keuzes else [*r.getal, OK]
            d = CU.domein_van(menu_onderwerp(o))
            vak = CU.vak_van(d)
            pad = [OK, OK, hm("Leerstof"), *leerstof_vak(vak), str([x for x in vak.domeinen if any(m.spiek for m in x.onderwerpen)].index(d) + 1)]
            menu = self.speel(pad, opslag=self.opslag(("Test", "6")))[0].laatste
            plek = next(r.split(".")[0].strip("│▸► ") for r in menu.splitlines() if f". {menu_onderwerp(o).label}" in r)
            with mock.patch.object(schermles.L, "voorbeeld", return_value=v):
                scherm, app = self.speel([*pad, plek, "1", "p", *toetsen], opslag=self.opslag(("Test", "6")))
            self.assertIn("✔ " + L.ALLES_JUIST, scherm.laatste, o.id)
            self.assertEqual(app.opslag.recente_antwoorden(app.kind.id, o.id, 5), [])


if __name__ == "__main__":
    unittest.main()
