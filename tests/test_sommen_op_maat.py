"""1.77.0: wat een kind uit het hoofd kan (de nakijkronde op 1.76.0): sommen op maat van het leerjaar, en uitleg die iets uitlegt."""

import random
import unittest
from collections import Counter
from decimal import Decimal as D

from hulp import *  # noqa: F401,F403 (het pad naar het programma)
from leeravontuur.kern import snelrekenen
from leeravontuur.kern.taal import zinnenmachine as Z
from leeravontuur.kern.wiskunde import breuken as B, data as DT, eenheden as E, meetkunde as M, verhoudingen as V
from leeravontuur.kern.wiskunde.hoofdrekenen import PLUSMIN

GEWOON = ("compenseren", "splitsen")


def cijfers_na_komma(v):
    return max(-min(0, D(v.data[k]).as_tuple().exponent) for k in "ab")


def cijfers(getal):
    """Hoeveel cijfers je moet onthouden: 2 400 en 0,24 zijn er 2."""
    return len(getal.replace(".", "").strip("-0"))


class TestSommen(unittest.TestCase):
    # leerjaar: (minstens dit deel gehele getallen, hoogstens zoveel cijfers na de komma, het grootste getal)
    GRENS = {"3": (1, 0, 1000), "4": (0.65, 2, 10000), "5": (0.55, 3, 10000), "6": (0.45, 3, 10000), "m1": (0.45, 3, 10000)}

    def sommen(self, jaar, n=1000):
        rng = random.Random(jaar)
        return [PLUSMIN.maak(jaar, rng=rng, data={"strategie": GEWOON[i % 2]}) for i in range(n)]

    def test_genoeg_gehele_getallen(self):
        for jaar, (geheel, decimalen, hoogste) in self.GRENS.items():
            with self.subTest(jaar=jaar):
                vragen = self.sommen(jaar)
                tel = Counter(map(cijfers_na_komma, vragen))
                self.assertGreaterEqual(tel[0] / len(vragen), geheel)
                self.assertLessEqual(max(tel), decimalen)
                self.assertLessEqual(max(abs(D(v.data[k])) for v in vragen for k in "ab"), hoogste)

    def test_nooit_te_veel_cijfers_tegelijk(self):
        for jaar in self.GRENS:
            for v in self.sommen(jaar):
                self.assertTrue(all(cijfers(v.data[k]) <= 3 or D(v.data[k]) < 2 for k in "ab"), v.tekst)   # 1,375 mag

    def test_duizendsten_alleen_in_makkelijke_sommen(self):
        for jaar in ("5", "6"):
            for v in self.sommen(jaar):
                if cijfers_na_komma(v) == 3:
                    self.assertTrue(all(D(v.data[k]) % D("0.025") == 0 for k in "ab"), v.tekst)

    def test_snelrekenen_hoogstens_een_cijfer_na_de_komma(self):
        for soort in ("plusmin", "gemengd"):
            for jaar in self.GRENS:
                rng = random.Random(jaar)
                for _ in range(300):
                    o, v = snelrekenen.vraag(soort, jaar, rng=rng)
                    if o is PLUSMIN:
                        self.assertLessEqual(cijfers_na_komma(v), 1, v.tekst)

    def test_probeer_met_elke_soort_som(self):
        """Elke stand van de draaiknoppen geeft een som van dezelfde soort, en de beginstand is de som zelf."""
        for jaar in self.GRENS:
            for v in self.sommen(jaar, 60):
                _, knoppen = PLUSMIN.les_speel(v, PLUSMIN.parameters(jaar))
                for knop in knoppen:
                    self.assertEqual(knop.vraag(knop.nu).tekst, v.tekst)
                    w = knop.vraag(knop.waarden[-1])
                    self.assertLessEqual(cijfers_na_komma(w), v.data["vorm_som"][2])

    def test_een_som_van_voor_1_77_blijft_werken(self):
        v = self.sommen("5", 1)[0]
        del v.data["vorm_som"]
        self.assertIsNone(PLUSMIN.les_speel(v, PLUSMIN.parameters("5")))
        self.assertTrue(PLUSMIN.uitleg(v) and PLUSMIN.oplossing(v))


class TestUitleg(unittest.TestCase):
    def test_volume_krijgt_een_tip_over_volume(self):
        rng, gezien = random.Random(1), set()
        for _ in range(3000):
            v = M.FORMULES.maak("6", rng=rng)
            if v.data["soort"].endswith("_volume"):
                gezien.add(v.data["soort"])
                self.assertIn("Volume", M.FORMULES.tip(v))
        self.assertIn("balk_volume", gezien)

    def test_even_grote_eenheden(self):
        v = E.Omzetting(E.OPPERVLAKTE, "m²", "ca", D("0.235"))
        self.assertIn("even groot", E.regel_uitleg(v)[0])
        self.assertNotIn("0 plaatsen", " ".join(E.regel_uitleg(v)))

    def test_vergelijken_draait_niet_in_een_cirkel(self):
        rng = random.Random(1)
        for _ in range(3000):
            v = B.VERGELIJKEN.maak("4", rng=rng)
            if v.data["a"] == v.data["c"] == 1 and v.data["b"] != v.data["d"]:
                tekst = f"1/{v.data['b']} {v.antwoord} 1/{v.data['d']}"
                self.assertEqual(" ".join(B.VERGELIJKEN.uitleg(v)).count(tekst), 1)

    def test_breuk_en_kommagetal_genoeg_voor_een_reeks(self):
        rng = random.Random(1)
        self.assertGreater(len({B.KOMMAGETAL.maak("4", rng=rng).sleutel for _ in range(2000)}), 40)

    def test_maar_een_getal_hoort_er_niet_bij(self):
        rng = random.Random(1)
        self.assertEqual(DT.LOGICA._alleen(lambda n: n % 7 == 0, [72, 84, 91, 168]), 72)
        for jaar in ("3", "4", "5", "6"):
            for _ in range(300):
                v = DT.LOGICA.maak(jaar, rng=rng, data={"soort": "buitenbeentje"})
                getallen = [int(x) for x in v.sleutel.split(":")[-1].split("_")]
                for k in range(2, 11):
                    alleen = DT.LOGICA._alleen(lambda n, k=k: n % k == 0, getallen)
                    self.assertIn(alleen, (None, int(v.antwoord)), v.sleutel)

    def test_een_prijs_in_een_tabel_is_een_bedrag(self):
        rng, gezien = random.Random(1), 0
        for _ in range(3000):
            v = V.VERHOUDINGEN.maak("6", rng=rng, data={"soort": "tabel"})
            if "€" in v.data["koppen"][1]:
                prijzen = [x for x in v.model.rijen[1] if x and "," in x]
                gezien += len(prijzen)
                self.assertTrue(all(len(x.split(",")[1]) == 2 for x in prijzen), prijzen)
                self.assertEqual(V.VERHOUDINGEN.lees_vraag(v, v.verwacht_tekst), v.antwoord)
        self.assertGreater(gezien, 50)

    def test_dezelfde_persoon_niet_twee_keer(self):
        rng = random.Random(1)
        for _ in range(4000):
            z = Z.maak(rng.choice(list(Z.ZINSBOUW)), rng)
            namen = [w.tekst.lower() for w in z.woorden if w.soort == "zn"]
            self.assertEqual(len(namen), len(set(namen)), z.tekst)


if __name__ == "__main__":
    unittest.main()
