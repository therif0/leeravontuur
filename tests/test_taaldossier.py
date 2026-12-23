"""Taal › Zinsontleding › Taaldossier (1.18, #157): de verhalen, de reeksen, het nakijken en het scherm."""

import random
import re
import unittest

from leeravontuur.kern.taal import spelling as SP
from leeravontuur.kern.taal import taaldossier as TD
from leeravontuur.kern.taal.zinnen import LT

O = TD.TAALDOSSIER


def alle_vragen():
    for t in TD.verhalen():
        for q in t["vragen"] + t["vragen_b"]:
            yield O.vraag(t, q, random.Random(1))


class Verhalen(unittest.TestCase):

    def test_elk_verhaal_klopt(self):
        ids = [t["id"] for t in TD.verhalen()]
        self.assertEqual(len(ids), len(set(ids)))
        for t in TD.verhalen():
            self.assertEqual(len(t["zinnen"]), 5, t["id"])
            for z in t["zinnen"]:
                with self.subTest(zin=z["zin"]):
                    woorden = [w for w, lt in SP.stukken(z["zin"]) if not lt]
                    self.assertIn(z["o"], z["zin"])
                    self.assertEqual(woorden.count(z["pv"]), 1)
                    self.assertTrue(z["bn"])
                    for bn in z["bn"]:
                        self.assertEqual(woorden.count(bn), 1)
                    self.assertNotIn(z["pv"], z["o"].split())
                    self.assertNotEqual(z["pv"], z["vt"])
                    meervoud = z["vt"].endswith("en") and not z["vt"].endswith("een")   # verdween = enkelvoud
                    self.assertEqual(z["pv"].endswith("n"), meervoud)   # samen enkelvoud of meervoud

    def test_genoeg_verhalen_per_leerjaar(self):
        for jaar in "456":
            self.assertGreaterEqual(sum(t["leerjaar"] == jaar for t in TD.verhalen()), 8, jaar)


class Reeksen(unittest.TestCase):

    def test_een_reeks_is_een_verhaal_en_daarna_de_andere_vragen(self):
        t = O.zoek_tekst("t5_brand")
        eerste = O.reeks_vragen("5", tekst=t)
        self.assertEqual([v.data["soort"] for v in eerste], ["o", "vt", "bn", "vt", "pv", "vt", "o", "vt", "bn", "vt"])
        gezien = {v.sleutel: "2026-12-23" for v in eerste}
        tweede = O.reeks_vragen("5", gezien, tekst=t)
        self.assertFalse({v.sleutel for v in tweede} & set(gezien))
        for a, b in zip(eerste[::2], tweede[::2]):
            self.assertNotEqual(a.data["soort"], b.data["soort"])   # een ander ding aanduiden in dezelfde zin

    def test_herhalen_maakt_dezelfde_vraag(self):
        for v in alle_vragen():
            nieuw = O.maak_met(O.parameters("5"), random.Random(3), {"onderwerp": O.onderwerp_van_sleutel(v.sleutel)})
            self.assertEqual((nieuw.sleutel, nieuw.antwoord), (v.sleutel, v.antwoord))


class Nakijken(unittest.TestCase):

    def test_het_juiste_antwoord_is_juist_en_de_tips_verklappen_niets(self):
        for v in alle_vragen():
            with self.subTest(vraag=v.sleutel):
                self.assertTrue(O.nakijken(v, O.lees_vraag(v, v.verwacht)))
                self.assertIsNone(O.diagnose(v, v.antwoord))
                if v.data["soort"] == "vt":
                    self.assertNotIn(v.antwoord, re.findall(r"\w+", " ".join(O.tips(v)).lower()))

    def test_het_onderwerp_staat_aan_elkaar(self):
        """'de lamp de hele straat': de tweede 'de' hoort niet bij het onderwerp."""
        t = O.zoek_tekst("t6_uitvinder")
        v = O.vraag(t, {"id": "4o", "zin": 3, "soort": "o"}, random.Random(1))
        self.assertEqual(O.gegeven_tekst(v, v.antwoord), "de, lamp")
        self.assertEqual(v.verwacht_tekst, "de lamp")

    def test_denkfouten(self):
        t = O.zoek_tekst("t5_farao")   # De rijke farao woont aan de Nijl.

        def code(soort, antwoord, zin=0):
            q = next(q for q in t["vragen"] + t["vragen_b"] if (q["zin"], q["soort"]) == (zin, soort))
            d = O.diagnose(O.vraag(t, q, random.Random(1)), antwoord)
            return d and d[0]
        self.assertEqual(code("o", "2"), "td_stuk")
        self.assertEqual(code("o", "0 1 2 3"), "td_ander")
        self.assertEqual(code("pv", "2", zin=2), "td_ander")
        self.assertEqual(code("bn", "0", zin=4), "td_ander")
        self.assertEqual(code("bn", "1", zin=4), "td_bn_vergeten")   # Een stenen deur sluit de donkere kamer.
        self.assertEqual(code("vt", "woont"), "td_pv_nu")
        self.assertEqual(code("vt", "sluitte", zin=4), "td_pv_zwak")
        self.assertIsNone(code("vt", "woonte"))


class Scherm(unittest.TestCase):

    def test_aanduiden_met_de_zelfde_invoer(self):
        from leeravontuur.terminal.spellingstappen import SpellingInvoer
        v = O.vraag(O.zoek_tekst("t5_farao"), {"id": "1o", "zin": 0, "soort": "o"}, random.Random(1))
        inv = SpellingInvoer(v, O)
        self.assertEqual([i for i, w in enumerate(v.model.woorden) if w.soort != LT], inv.plekken)
        inv.toets(("woord", 2))
        self.assertIsNone(inv.toets(10))                     # eerste fout: een tweede kans
        self.assertIn("stuk van het onderwerp", inv.melding)
        inv.toets(("woord", 0))
        inv.toets(("woord", 1))
        gegeven, antwoord = inv.toets(10)
        self.assertEqual(gegeven, "De, rijke, farao")
        self.assertTrue(O.nakijken(v, antwoord))


    def test_een_lange_vraag_breekt_tussen_de_opdracht_en_de_zin(self):
        from leeravontuur.terminal.tekst import vraag_regels
        self.assertEqual(vraag_regels("Typ de pv:   De oude uil woont in de schuur.", 40),
                         ["Typ de pv:", "De oude uil woont in de schuur."])
        self.assertEqual(vraag_regels("Hoe laat is het: 3 uur of 4 uur?", 40), ["Hoe laat is het: 3 uur of 4 uur?"])


if __name__ == "__main__":
    unittest.main()
