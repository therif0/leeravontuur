"""Welk stuk van de Leerstof oplicht naast een vraag (kern/licht.py, werk/leerstof.md fase 5a): het stuk dat over deze soort vraag gaat, en
bij Spelling de juiste regel pas als hij niets meer verklapt."""

import random
import unittest
from unittest import mock

from leeravontuur.kern import licht
from leeravontuur.kern.bladeren import stuk_van
from leeravontuur.kern.onderwerp import ONDERWERPEN
from leeravontuur.kern.taal import spelling as SP

from tests.test_schermen import ESC, F1, OK, Basis, naar

BLAD = [("Titel", "accent"), ("", ""), ("KOP", "accent"), ("  Eerste regel", ""), ("      een voorbeeld", "dim"), ("  Tweede regel", ""),
        ("      nog een", "dim"), ("", ""), ("ANDERS", "accent"), ("  Eerste regel", "")]


class Nep:
    kop, bij, vanaf = "KOP", (), licht.ALTIJD

    def kop_op_spiekbrief(self, v):
        return self.kop

    def regels_bij(self, v):
        return self.bij

    def regels_vanaf(self, v):
        return self.vanaf


class TestKern(unittest.TestCase):
    def test_het_stuk_of_de_eigen_regel_met_haar_voorbeeld(self):
        o = Nep()
        self.assertEqual(licht.nummers(o, None, BLAD, licht.ALTIJD), (2, {2, 3, 4, 5, 6}, False))
        o.bij = ("Tweede",)
        self.assertEqual(licht.nummers(o, None, BLAD, licht.ALTIJD), (2, {2, 5, 6}, True))
        o.vanaf = licht.NA_HULP
        self.assertEqual(licht.nummers(o, None, BLAD, licht.ALTIJD)[1], {2, 3, 4, 5, 6})
        self.assertEqual(licht.nummers(o, None, BLAD, licht.NAGEKEKEN)[1], {2, 5, 6})
        o.kop = None
        self.assertEqual(licht.nummers(o, None, BLAD, licht.ALTIJD), (None, set(range(len(BLAD))), False))

    def test_elke_regel_en_elk_kopje_bestaat(self):
        for o in ONDERWERPEN.values():
            blad = o.spiekbrief() or []
            koppen = [t for t, _ in blad]
            for jaar in "3456":
                if not o.aangeboden(jaar):
                    continue
                for z in range(40):
                    v = o.maak(jaar, rng=random.Random(z))
                    kop, bij = o.kop_op_spiekbrief(v), o.regels_bij(v)
                    if kop is None:
                        continue
                    with self.subTest(o=o.id, soort=v.data.get("soort"), regel=v.data.get("regel")):
                        self.assertEqual(koppen.count(kop), 1)
                        van, tot = stuk_van(blad, koppen.index(kop))
                        for begin in bij:
                            self.assertTrue(any(t.strip().startswith(begin) for t, _ in blad[van + 1:tot]), begin)

    def test_het_juiste_stuk_per_soort(self):
        """Issue 356: hier lichtte bij sommige soorten het stuk van een andere soort op."""
        wil = {"wiskunde.getallen.getallenlijn": {"orden": "VERGELIJKEN", "vergelijk": "VERGELIJKEN", "klopt": "VERGELIJKEN",
                                                "grootste": "VERGELIJKEN", "aflezen": "GETALLENLIJN"},
               "wiskunde.data.logica": {"redeneren": "REDENEREN", "venn": "SORTEREN"},
               "wiskunde.data.kans": {"breuk": "DE KANS ALS BREUK", "experiment": "EEN EXPERIMENT", "zeker": "KANS"},
               "wiskunde.breuken.herkennen": {"aflezen": "DE BREUKBALK", "geheel": "WAT EEN BREUK", "deling": "WAT EEN BREUK"},
               "wiskunde.procenten.omzetten": {"komma_naar_procent": "PROCENT = PER", "breuk_naar_procent": "HANDIG"}}
        for id_, soorten in wil.items():
            o, gezien = ONDERWERPEN[id_], set()
            for jaar in "3456":
                for z in range(150 if o.aangeboden(jaar) else 0):
                    v = o.maak(jaar, rng=random.Random(z))
                    if v.data["soort"] in soorten:
                        gezien.add(v.data["soort"])
                        self.assertTrue(o.kop_op_spiekbrief(v).startswith(soorten[v.data["soort"]]), (id_, v.data["soort"]))
            self.assertEqual(gezien, set(soorten), id_)


class TestSpelling(unittest.TestCase):
    ZONDER_PLAATS = {"tk": {"letterwoord"}, "el": {"ch"}, "lw": {"a_open", "er", "e_accent", "grieks"}}

    def test_elke_regel_heeft_zijn_plaats_op_het_blad(self):
        for soort, op_blad in SP.REGEL_OP_BLAD.items():
            with self.subTest(soort):
                self.assertEqual(set(SP.REGEL_UITLEG[soort]) - set(op_blad), self.ZONDER_PLAATS.get(soort, set()))

    def test_de_regel_verklapt_niets(self):
        """Zonder hulp staan alle regels even helder. Is de regel al het antwoord (ei of ij), dan blijft dat zo tot het nakijken."""
        for o in ONDERWERPEN.values():
            if not isinstance(o, SP.Spelling) or o.soort not in SP.REGEL_OP_BLAD:
                continue
            blad = o.spiekbrief()
            for z in range(40):
                v = o.maak(o.jaar_voor("5"), rng=random.Random(z))
                begin, hulp, klaar = (licht.nummers(o, v, blad, s)[1] for s in (licht.ALTIJD, licht.NA_HULP, licht.NAGEKEKEN))
                with self.subTest(o.id, regel=v.data["regel"]):
                    self.assertEqual(len(begin), stuk_van(blad, licht.nummers(o, v, blad, 0)[0])[1] - 2)
                    self.assertEqual(hulp == begin, o.soort not in SP.REGEL_IS_HULP or not o.regels_bij(v))
                    self.assertEqual(klaar == begin, not o.regels_bij(v))


class TestScherm(Basis):
    def standen(self, id_, *toetsen):
        gezien = []
        echt = licht.nummers

        def kijk(o, v, blad, stand):
            if not gezien or gezien[-1] != stand:
                gezien.append(stand)
            return echt(o, v, blad, stand)
        with mock.patch.object(licht, "nummers", kijk):
            self.speel([*naar(id_, "v", niveau=OK), *toetsen, *[ESC, "1"] * 4])
        return gezien

    @mock.patch.object(type(ONDERWERPEN["wiskunde.getallen.afronden"]), "steun", {})     # met een les staat er een voorbeeld, geen blad
    def test_een_tip_een_fout_en_het_nakijken(self):
        self.assertEqual(self.standen("wiskunde.getallen.afronden", F1)[:2], [licht.ALTIJD, licht.NA_HULP])
        self.assertEqual(self.standen("wiskunde.getallen.afronden", "7", "7", OK, "7", "7", OK, OK)[:4],
                         [licht.ALTIJD, licht.NA_HULP, licht.NAGEKEKEN, licht.ALTIJD])

    def test_een_vraag_in_stappen_begint_weer_donker(self):
        """De foutenjager en de verlengstap: na het nakijken licht de juiste regel op, en bij de volgende vraag weer niet."""
        o = SP.EINDLETTERS
        v = next(v for v in (o.maak("5", rng=random.Random(i)) for i in range(300)) if v.invoer == "spellingstappen" and v.data["vorm"] == "gat")
        with mock.patch.object(o, "maak", return_value=v):
            self.assertEqual(self.standen(o, "\t", *v.antwoord, OK, OK), [licht.ALTIJD, licht.NAGEKEKEN, licht.ALTIJD])
            self.assertEqual(self.standen(o, F1), [licht.ALTIJD, licht.NA_HULP])
            self.assertEqual(self.standen(o, "\t", "q", OK)[:2], [licht.ALTIJD, licht.NA_HULP])


if __name__ == "__main__":
    unittest.main()
