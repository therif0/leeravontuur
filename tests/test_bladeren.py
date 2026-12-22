"""Bladeren (1.4.2, werk/afgewerkt/bladeren.md): wat het kind leest, staat op pagina's met hele stukken, overal met
dezelfde toetsen en dezelfde aanduiding."""

import random
import unittest
from collections import Counter

from leeravontuur.kern import bladeren as BL
from leeravontuur.kern.frans import lezen as FL
from leeravontuur.kern.taal import lezen as LZ
from leeravontuur.terminal import leestekst as LT
from leeravontuur.terminal import vak


class TestPaginas(unittest.TestCase):
    def test_alles_staat_er_een_keer_op_en_niets_is_te_lang(self):
        rng = random.Random(1)
        for _ in range(300):
            regels = [("" if rng.random() < 0.25 else "x", "") for _ in range(rng.randint(1, 60))]
            leeg = [BL.is_leeg(r) for r in regels]
            plaats = rng.randint(1, 12)
            bladen = BL.paginas(leeg, plaats, BL.knippen(regels))
            staat_er = Counter(i for van, tot in bladen for i in range(van, tot))
            if not all(leeg):
                self.assertEqual([i for i, x in enumerate(leeg) if not x], sorted(i for i in staat_er if not leeg[i]))
                self.assertTrue(all(0 < tot - van <= plaats and not leeg[van] and not leeg[tot - 1]
                                    for van, tot in bladen))
            self.assertLessEqual(max(staat_er.values(), default=1), 1)

    def test_hele_stukken_en_geen_kopje_alleen(self):
        regels = [("KOP", "accent"), ("  a", ""), ("  b", ""), ("", ""), ("KOP 2", "accent"), ("  c", ""), ("  d", "")]
        self.assertEqual(BL.paginas([BL.is_leeg(r) for r in regels], 5, BL.knippen(regels)), [(0, 3), (4, 7)])
        for plaats in (2, 3, 4):
            for van, tot in BL.paginas([BL.is_leeg(r) for r in regels], plaats, BL.knippen(regels)):
                self.assertFalse(BL.is_kopje(regels[tot - 1]), plaats)

    def test_ongeveer_even_vol(self):
        leeg = [False] * 11
        self.assertEqual(BL.paginas(leeg, 10, [0] * 11), [(0, 6), (6, 11)])

    def test_geen_bijna_lege_pagina(self):
        """Eén regel en dan een groot stuk (Leerstof › Spelling): het stuk wordt geknipt, geen pagina met één regel."""
        regels = [("uitleg", ""), ("", ""), ("KOP", "accent"), *[("  regel", "")] * 18]
        bladen = BL.paginas([BL.is_leeg(r) for r in regels], 20, BL.knippen(regels))
        self.assertEqual(len(bladen), 2)
        self.assertTrue(all(tot - van > 2 for van, tot in bladen), bladen)

    def test_het_stuk_van_de_vraag(self):
        regels = [("A", "accent"), ("  a", ""), ("", ""), ("B", "accent"), ("  b", ""), ("  c", ""), ("", ""), ("C", "")]
        self.assertEqual(BL.stuk_van(regels, 3), (3, 6))
        self.assertEqual(BL.stuk_van(regels, 7), (7, 8))

    def test_past_alles_dan_een_pagina(self):
        self.assertEqual(BL.paginas([False, True, False, True], 5), [(0, 3)])
        self.assertEqual(len(BL.paginas([], 5)), 1)
        self.assertEqual(len(BL.paginas([True, True], 5)), 1)

    def test_pagina_van(self):
        self.assertEqual([BL.pagina_van([(0, 3), (4, 7)], i) for i in (0, 2, 3, 4, 6, 99)], [0, 0, 1, 1, 1, 1])


class TestLeesteksten(unittest.TestCase):
    def test_elke_tekst_heeft_alleen_hele_alineas_op_een_pagina(self):
        """Ook een nieuwe tekst: geen alinea is langer dan een pagina (PAGINA_H), anders moet ze korter."""
        for t in [*LZ.teksten(), *LZ.laad(FL.KORTE_TEKSTEN.pad)]:
            with self.subTest(tekst=t["id"]):
                lijnen, bladen = LT.paginas_van(LZ.model_van(t))
                per_alinea = Counter(a for stukken, a in lijnen if stukken)
                self.assertLessEqual(max(per_alinea.values()), LT.PAGINA_H)
                for van, tot in bladen[1:]:
                    self.assertFalse(lijnen[van - 1][0], "een pagina begint na een lege regel")


class TestAanduiding(unittest.TestCase):
    def test_overal_even_breed_en_alleen_pijlen_die_iets_doen(self):
        self.assertEqual(vak.blad_tekst(0, 3), ("      ", "pagina 1 van 3", "PgDn ▶"))
        self.assertEqual(vak.blad_tekst(1, 3), ("◀ PgUp", "pagina 2 van 3", "PgDn ▶"))
        self.assertEqual(vak.blad_tekst(2, 3), ("◀ PgUp", "pagina 3 van 3", "      "))
        self.assertEqual(vak.blad_tekst(1, 3, toetsen=False), ("◀", "pagina 2 van 3", "▶"))


if __name__ == "__main__":
    unittest.main()
