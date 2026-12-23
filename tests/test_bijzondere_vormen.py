"""Bijzondere vormen (1.16, #157): scheidbare werkwoorden en het voltooid deelwoord vóór een naamwoord."""

import random
import re
import unittest

from leeravontuur.kern.kaartjes import juiste, vorm
from leeravontuur.kern.taal import werkwoorden as WW
from leeravontuur.kern.taal.bijzondere_vormen import BIJZONDERE_VORMEN as O

STUKKEN = ("terug", "voor", "rond", "weg", "aan", "uit", "mee", "toe", "op", "af", "in", "na")


class TestKaartjes(unittest.TestCase):
    def van(self, *soorten):
        return [k for k in O.alle() if k["soort"] in soorten]

    def test_elke_zin_heeft_een_gat_en_past(self):
        for k in O.alle():
            with self.subTest(k["id"]):
                self.assertEqual(k["zin"].count(WW.GAT), 1)
                self.assertLessEqual(len(O.tekst(k)), WW.BREED)
                self.assertTrue(k["fout"])
                self.assertFalse(set(juiste(k)) & set(k["fout"]))
                self.assertLessEqual(set(k["fout"].values()), set(O.DENKFOUT_TEKST))

    def test_scheidbaar_volgt_de_regel(self):
        """In de zin staat het eerste stuk achteraan, in het deelwoord staat ge erachter, met te: drie woorden."""
        for k in self.van("pv", "vt", "vd", "te"):
            with self.subTest(k["id"]):
                stuk = next(s for s in STUKKEN if k["ww"].startswith(s))
                basis, j = k["ww"][len(stuk):], juiste(k)[0]
                if k["soort"] in ("pv", "vt"):
                    self.assertTrue(k["zin"].endswith(f" {stuk}."))
                    self.assertFalse(j.startswith(stuk))
                elif k["soort"] == "vd":
                    self.assertTrue(j.startswith(stuk + "ge"))
                else:
                    self.assertEqual(j, f"{stuk} te {basis}")
                w = WW.ww(basis)
                if w and k["soort"] != "te":  # dezelfde vormen als in de grote werkwoordenlijst
                    self.assertEqual(j, {"pv": w["tt"][2], "vt": w["vt"][0], "vd": stuk + w["vd"]}[k["soort"]])

    def test_het_deelwoord_voor_een_naamwoord(self):
        """Nooit een dubbele d of t te veel, en een e alleen na de/het (of een de-woord)."""
        for k in self.van("bijv"):
            with self.subTest(k["id"]):
                j = juiste(k)[0]
                self.assertIsNone(re.search(r"([bcdfgklmnprst])(dd|tt)e$", j))
                if not j.endswith("en"):
                    self.assertEqual(j.endswith("e"), not k["zin"].startswith("een "))
                w = WW.ww(k["ww"])
                if w and w["vd"].endswith("en"):
                    self.assertEqual(j, w["vd"])

    def test_genoeg_en_elke_soort_komt_voor(self):
        self.assertGreaterEqual(len(O.alle()), 120)
        rng, gezien = random.Random(3), set()
        for _ in range(200):
            v = O.maak("6", rng=rng)
            gezien.add(v.data["soort"])
            self.assertTrue(O.nakijken(v, v.antwoord))
        self.assertEqual(gezien, {"pv", "vt", "vd", "te", "bijv"})

    def test_denkfout_en_tips_verklappen_niets(self):
        voorbeeld = " ".join(t for t, _ in O.SPIEKBRIEF)
        for k in O.alle():
            for antwoord in set(juiste(k)) - {"komt", "staat"}:  # gewone woorden in een tip
                for t in [*O.TIPS[k["soort"]], *(O.DENKFOUT_TEKST[c] for c in k["fout"].values()), voorbeeld]:
                    self.assertNotRegex(t, rf"\b{re.escape(antwoord)}\b", k["id"])
        k = next(k for k in O.alle() if k["id"] == "vd_opruimen")
        v = O.vraag(k, random.Random(1))
        self.assertEqual(vorm(k), "typ")
        self.assertEqual(O.diagnose(v, "geopruimd")[0], "sch_ge")
        self.assertEqual(O.diagnose(v, "op  geruimd")[0], "sch_los")


if __name__ == "__main__":
    unittest.main()
