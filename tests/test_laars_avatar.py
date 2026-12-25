"""De laars: de laatste badge, en alles uit de winkel past erop."""

import itertools
import unittest

from leeravontuur.kern import avatar as A
from leeravontuur.kern import badges as B
from leeravontuur.kern import laars, winkel
try:
    from .test_badges import BadgeBasis
except ImportError:
    from test_badges import BadgeBasis

BASIS = {"vorm": "laars", "kleur": "laarzengeel", "oren": "geen"}


class TestLaars(unittest.TestCase):
    def test_elk_item_is_te_zien_op_de_laars(self):
        kaal = {u: A.teken(BASIS, u) for u in A.onderdelen()["uitdrukkingen"]}
        self.assertEqual(len({str(b) for b in kaal.values()}), len(kaal))   # elke uitdrukking ziet er anders uit
        for laag in A.LAGEN[1:]:
            for sleutel in A.opties(laag):
                if (laag, sleutel) in (("kleur", "laarzengeel"), ("oren", "geen"), ("ogen", "gewoon")):
                    continue
                for u, zonder in kaal.items():
                    met = A.teken({**BASIS, laag: sleutel}, u)
                    if laag == "ogen" and A.onderdelen()["uitdrukkingen"][u].get("ogen"):
                        continue   # deze uitdrukking heeft haar eigen ogen
                    self.assertNotEqual(met, zonder, (laag, sleutel, u))

    def test_gele_sterren_vallen_op_en_andere_kleuren_veranderen_niet(self):
        plat = lambda b: {k for rij in b for k in rij}
        self.assertIn("#af5f00", plat(A.teken({**BASIS, "ogen": "ster"})))
        self.assertIn("#ffd23f", plat(A.teken({**BASIS, "kleur": "blauw", "ogen": "ster"})))

    def test_de_ogen_blijven_vrij(self):
        """Een hoed of haar bedekt nooit een heel oog. Op een andere vorm net zo hoog (ovaal) gebeurt hetzelfde."""
        d = A.onderdelen()
        for hoed, haar in itertools.product([None, *d["hoed"]], [None, *d["haar"]]):
            for vorm in ("laars", "ovaal"):
                beeld = A.teken({**BASIS, "vorm": vorm, "hoed": hoed, "haar": haar})
                for x in (4, 9):
                    self.assertIn("#101018", {beeld[y][x + i] for y in (7, 8) for i in range(3)}, (vorm, hoed, haar))


class TestZoalsHetLogo(unittest.TestCase):
    def test_de_kleuren_van_de_laars(self):
        """Dezelfde 2 gelen als het logo (kern/laars.py)."""
        kleur = A.onderdelen()["kleuren"]["laarzengeel"]
        self.assertEqual((kleur["rgb"], kleur["donker"]), (laars.GEEL, laars.BRUIN))


class TestLaatsteBadge(BadgeBasis):
    def test_pas_na_alle_andere_en_dan_meteen(self):
        anderen = [b for b in B.alle() if b.id != B.LAATSTE]
        laatste = next(b for b in B.alle() if b.id == B.LAATSTE)
        self.assertEqual((laatste.doel, laatste.item_naam), (len(anderen), "Laars + Laarzengeel"))
        for b in anderen[:-1]:
            self.o.zet_algemeen(f"{B.BADGE}:{self.kind.id}:{b.id}", "2026-12-25")
        self.assertEqual(self.verdien(), [])
        self.assertNotIn(("vorm", "laars"), winkel.in_kast(self.o, self.kind.id))
        for _ in range(anderen[-1].doel):
            B.tel(self.o, self.kind.id, B.UITDAGING)
        self.assertEqual(self.verdien(), [anderen[-1].id, B.LAATSTE])
        self.assertLessEqual({("vorm", "laars"), ("kleur", "laarzengeel")}, winkel.in_kast(self.o, self.kind.id))
        self.assertEqual(self.verdien(), [])


if __name__ == "__main__":
    unittest.main()
