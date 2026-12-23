"""T6 (0.60.0): Woordenschat (2): Uitdrukkingen en spreekwoorden, Taal en mensen, Gemengd (kern/taal/woordenschat.py)."""

import random
import re
import unittest
from collections import Counter

from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
from leeravontuur.kern import kaartjes as KA
from leeravontuur.kern import leerlijnen
from leeravontuur.kern.modellen import LETTERS
from leeravontuur.kern.taal import woordenschat as W
from leeravontuur.terminal import curriculum as CU
try:
    from .test_schermen import ESC, OK, Basis, naar
    from .test_t5_woordenschat import vast_kaartje
except ImportError:
    from test_schermen import ESC, OK, Basis, naar
    from test_t5_woordenschat import vast_kaartje

ONDERWERPEN = (W.UITDRUKKINGEN, W.TAAL_EN_MENSEN)
JAREN = ("3", "4", "5", "6", "m1")
VELDEN = {"betekenis": ("zin", "deel", "uitdrukking"), "letterlijk": ("zin", "uitleg"), "vergelijking": ("begin",),
          "kies": ("situatie", "betekent"), "spreekwoord": ("spreekwoord",), "aanvullen": ("begin",),
          "formeel": ("vraag", "uitleg"), "beleefd": ("vraag", "uitleg"), "communicatie": ("vraag", "uitleg"),
          "taalsoort": ("vraag", "uitleg"), "lichaamstaal": ("vraag", "uitleg"), "taalfamilie": ("vraag", "uitleg"),
          "taalwereld": ("vraag", "uitleg")}


class TestKaartjes(unittest.TestCase):
    def test_elk_kaartje_is_volledig_en_wordt_gekozen(self):
        for o in ONDERWERPEN:
            ids = [k["id"] for k in o.alle()]
            self.assertEqual(len(ids), len(set(ids)), o.id)
            soorten = set(leerlijnen.parameters(o.id, "m1")["soorten"])
            for k in o.alle():
                self.assertIn(k["soort"], soorten, k)
                self.assertIn(k["leerjaar"], (3, 4, 5, 6), k)
                self.assertEqual(KA.vorm(k), "kies", k["id"])          # T6: altijd kiezen
                for veld in VELDEN[k["soort"]]:
                    self.assertTrue(k.get(veld), (k["id"], veld))
                for code in k["fout"].values():
                    self.assertTrue(code == "" or code in o.DENKFOUT_TEKST, (k["id"], code))
                opties = KA.opties(k)
                self.assertIn(len(opties), (2, 3), k["id"])
                self.assertEqual(len(opties), len(set(opties)), k["id"])

    def test_de_uitdrukking_staat_in_de_zin(self):
        for k in W.UITDRUKKINGEN.alle():
            if k["soort"] == "betekenis":
                self.assertIn(k["deel"], k["zin"], k["id"])
            if k["soort"] == "letterlijk":
                self.assertIn(k["juist"], ("letterlijk", "figuurlijk"), k["id"])
            if k["soort"] in ("aanvullen",):
                self.assertEqual(k["begin"].count("___"), 1, k["id"])
            if k["soort"] == "kies":
                self.assertTrue(k["situatie"].endswith("…"), k["id"])

    def test_letterlijk_en_figuurlijk_in_evenwicht(self):
        c = Counter(k["juist"] for k in W.UITDRUKKINGEN.alle() if k["soort"] == "letterlijk")
        self.assertLessEqual(abs(c["letterlijk"] - c["figuurlijk"]), 2, c)

    def test_tussentaal_is_nooit_de_juiste_zin(self):
        """Tussentaal en dialect alleen herkennen: een zin met ge/gij/da/ni is nooit het juiste antwoord."""
        for k in W.TAAL_EN_MENSEN.alle():
            self.assertIsNone(re.search(r"\b(ge|gij|gulder|da|ni|efkes|ede)\b", k["juist"]), k["id"])

    def test_genoeg_kaartjes_per_leerjaar(self):
        for o in ONDERWERPEN:
            for lj in JAREN:
                p = leerlijnen.parameters(o.id, lj)
                ks = o.kaartjes(p)
                self.assertGreaterEqual(len(ks), 17, (o.id, lj))
                for s in p["soorten"]:
                    self.assertGreaterEqual(sum(k["soort"] == s for k in ks), 4, (o.id, lj, s))


class TestVragen(unittest.TestCase):
    def test_vragen_per_leerjaar(self):
        for o in ONDERWERPEN:
            for lj in JAREN:
                p = leerlijnen.parameters(o.id, lj)
                rng = random.Random(lj)
                for _ in range(200):
                    v = o.maak_met(p, rng)
                    self.assertEqual(v.invoer, "meerkeuze")
                    self.assertEqual(v.model.opties[v.model.juist], v.antwoord)
                    self.assertTrue(o.nakijken(v, v.antwoord))
                    for i, opt in enumerate(v.model.opties):
                        if i != v.model.juist:
                            self.assertFalse(o.nakijken(v, opt))
                    self.assertTrue(o.uitleg(v) and all(o.uitleg(v)))
                    self.assertTrue(o.tip(v))
                    self.assertIn(o.kop_op_spiekbrief(v), [t for t, _ in o.spiekbrief()])

    def test_herhaalbak_brengt_hetzelfde_kaartje(self):
        for o in ONDERWERPEN:
            p = leerlijnen.parameters(o.id, "6")
            v = o.maak_met(p, random.Random(1))
            w = o.maak_met(p, random.Random(2), data={"onderwerp": o.onderwerp_van_sleutel(v.sleutel)})
            self.assertEqual(v.sleutel, w.sleutel)

    def test_letterlijk_gekozen_geeft_de_denkfout(self):
        o = W.UITDRUKKINGEN
        k = next(k for k in o.alle() if k["soort"] == "betekenis")
        v = o.vraag(k, random.Random(0))
        lt = next(f for f, c in k["fout"].items() if c == "fg_letterlijk")
        self.assertEqual(o.diagnose(v, lt)[0], "fg_letterlijk")

    def test_kies_geeft_ook_de_betekenis(self):
        o = W.UITDRUKKINGEN
        k = next(k for k in o.alle() if k["soort"] == "kies" and k["juist"] == "klapt uit de school")
        self.assertEqual(o.uitleg(o.vraag(k, random.Random(0)))[1], "‘klapt uit de school’: een geheim verklappen.")

    def test_aanvullen_geeft_ook_de_betekenis(self):
        o = W.UITDRUKKINGEN
        k = next(k for k in o.alle() if k["soort"] == "aanvullen" and k["begin"].startswith("Al doende"))
        uitleg = o.uitleg(o.vraag(k, random.Random(0)))
        self.assertEqual(uitleg[0], "Al doende leert men.")
        self.assertIn("door iets te doen", uitleg[1])

    def test_tips_en_spiekbrief_verklappen_geen_kaartje(self):
        """De Leerstof staat naast de vraag: geen uitdrukking, spreekwoord of antwoordzin van een kaartje erin.
        Bij Taal en mensen zijn de namen (dialect, Duits …) de leerstof zelf: alleen antwoorden van 3+ woorden."""
        for o in ONDERWERPEN:
            tekst = " ".join([t for t, _ in o.SPIEKBRIEF] + [t for ts in o.TIPS.values() for t in ts]).lower()
            for k in o.alle():
                woorden = [k.get("uitdrukking"), k.get("spreekwoord"), k.get("begin", "").replace("___", "").strip(" ,"),
                           KA.juiste(k)[0]]
                for w in filter(None, woorden):
                    if o is W.TAAL_EN_MENSEN and len(w.split()) < 3:
                        continue
                    if k["soort"] in ("vergelijking", "letterlijk") and w == KA.juiste(k)[0]:
                        continue   # één dier of "letterlijk": dat zijn geen verklappers
                    self.assertNotIn(w.lower(), tekst, (k["id"], w))

    def test_spiekbrief_past_in_het_vak(self):
        for o in ONDERWERPEN:
            for t, _ in o.SPIEKBRIEF:
                self.assertLessEqual(len(t), 56, t)
            for kop in o.KOP.values():
                self.assertIn(kop, [t for t, _ in o.SPIEKBRIEF])


class TestScherm(Basis):
    def speel_kaartje(self, o, id_, toetsen):
        with vast_kaartje(o, id_):
            scherm, app = self.speel([*naar(o.id, "Enter", niveau=OK), *toetsen, ESC, ESC])
        for b in scherm.beelden:
            for regel in b.splitlines():
                self.assertLessEqual(len(regel), 120, regel)
        return scherm, app.opslag.recente_antwoorden(app.kind.id, o.id, 5)

    def test_uitdrukking_kiezen_met_een_toets(self):
        o = W.UITDRUKKINGEN
        k = o.kaartje("ub15")
        v = o.vraag(k, random.Random(0))
        scherm, a = self.speel_kaartje(o, "ub15", [LETTERS[v.model.juist]])
        self.assertTrue(self.ergens(scherm, "Wat betekent"))
        self.assertTrue(self.ergens(scherm, "✔"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_letterlijk_met_de_muis_en_fout(self):
        o = W.UITDRUKKINGEN
        k = next(k for k in o.alle() if k["soort"] == "betekenis")
        v = o.vraag(k, random.Random(0))
        lt = next(f for f, c in k["fout"].items() if c == "fg_letterlijk")
        scherm, a = self.speel_kaartje(o, k["id"], [("klik_op", ("optie", v.model.opties.index(lt)))])
        self.assertTrue(self.ergens(scherm, "Gebeurt dat echt?"))
        self.assertTrue(a and not a[0]["juist"], a)

    def test_taal_en_mensen(self):
        o = W.TAAL_EN_MENSEN
        v = o.vraag(o.kaartje("co01"), random.Random(0))
        scherm, a = self.speel_kaartje(o, "co01", [LETTERS[v.model.juist]])
        self.assertTrue(self.ergens(scherm, "Oma stuurt een kaartje naar Noor."))
        self.assertTrue(a and a[0]["juist"], a)

    def test_in_het_menu(self):
        scherm, _ = self.speel([*naar(W.UITDRUKKINGEN.id, "Enter", niveau=None), ESC, ESC, ESC])
        for label in ("Synoniemen en tegenstellingen", "Woorden maken", "Uitdrukkingen en spreekwoorden",
                      "Taal en mensen", "Gemengd"):
            self.assertTrue(self.ergens(scherm, label), label)


if __name__ == "__main__":
    unittest.main()
