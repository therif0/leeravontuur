"""T7 (0.61.0): Zinsontleding+: Soorten zinnen en Zin bouwen (kern/taal/zinnen_bouwen.py)."""

import curses
import random
import unittest
from unittest import mock

from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
from leeravontuur.kern import kaartjes as KA
from leeravontuur.kern import leerlijnen
from leeravontuur.kern.modellen import LETTERS, orden_tekst
from leeravontuur.kern.taal import zinnen_bouwen as ZB
try:
    from .test_schermen import ESC, OK, Basis, naar
    from .test_t5_woordenschat import vast_kaartje
except ImportError:
    from test_schermen import ESC, OK, Basis, naar
    from test_t5_woordenschat import vast_kaartje

JAREN = ("3", "4", "5", "6", "m1")
SZ, ZBO = ZB.SOORTEN_ZINNEN, ZB.ZIN_BOUWEN
OP, NEER = curses.KEY_UP, curses.KEY_DOWN


class TestSoortenZinnen(unittest.TestCase):
    def test_elk_kaartje_is_volledig_en_wordt_gekozen(self):
        ids = [k["id"] for k in SZ.alle()]
        self.assertEqual(len(ids), len(set(ids)))
        soorten = set(leerlijnen.parameters(SZ.id, "m1")["soorten"])
        for k in SZ.alle():
            self.assertIn(k["soort"], soorten, k)
            self.assertIn(k["leerjaar"], (3, 4, 5, 6), k)
            self.assertEqual(KA.vorm(k), "kies", k["id"])
            self.assertTrue(k["zin"] and k["uitleg"], k["id"])
            for code in k["fout"].values():
                self.assertTrue(code == "" or code in SZ.DENKFOUT_TEKST, (k["id"], code))
            opties = KA.opties(k)
            self.assertEqual(len(opties), len(set(opties)), k["id"])
            if k["soort"] == "soort":   # L3 zonder gebiedend, vanaf L4 alle vier
                self.assertEqual(len(opties), 3 if k["leerjaar"] == 3 else 4, k["id"])
            if k["soort"] == "ontkennend":
                self.assertEqual(k["zin"].count("▢"), 1, k["id"])
                self.assertEqual(set(opties), {"niet", "geen"}, k["id"])

    def test_een_bevel_is_de_ik_vorm_zonder_t(self):
        for k in SZ.alle():
            if k["soort"] == "gebiedend":
                self.assertTrue(k["zin"].startswith("Jij "), k["id"])
                self.assertTrue(k["juist"].endswith("!"), k["id"])
                for fout, code in k["fout"].items():
                    if code == "zs_gebied_t":
                        self.assertTrue(fout.split()[0].endswith("t"), k["id"])

    def test_genoeg_kaartjes_per_leerjaar(self):
        for lj in JAREN:
            p = leerlijnen.parameters(SZ.id, lj)
            ks = SZ.kaartjes(p)
            self.assertGreaterEqual(len(ks), 20, lj)
            for s in p["soorten"]:
                self.assertGreaterEqual(sum(k["soort"] == s for k in ks), 6, (lj, s))

    def test_vragen_per_leerjaar(self):
        for lj in JAREN:
            p = leerlijnen.parameters(SZ.id, lj)
            rng = random.Random(lj)
            for _ in range(200):
                v = SZ.maak_met(p, rng)
                self.assertLessEqual(len(v.tekst), 108, v.tekst)
                self.assertEqual(v.model.opties[v.model.juist], v.antwoord)
                self.assertTrue(SZ.nakijken(v, v.antwoord))
                for i, opt in enumerate(v.model.opties):
                    if i != v.model.juist:
                        self.assertEqual(SZ.nakijken(v, opt), opt in v.model.ook, v.tekst)
                self.assertTrue(SZ.uitleg(v) and all(SZ.uitleg(v)))
                self.assertIn(SZ.kop_op_spiekbrief(v), [t for t, _ in SZ.spiekbrief()])

    def test_misleid_geeft_de_juiste_denkfout(self):
        """zs_teken alleen bij een bevel (het teken misleidt); anders misleidt het eerste woord (wat, hoe, vraag)."""
        for k in SZ.alle():
            if k["soort"] != "soort":
                continue
            for code in k["fout"].values():
                if code:
                    self.assertEqual(code, "zs_teken" if k["juist"] == "een gebiedende zin" else "zs_eerste_woord",
                                     k["id"])
        k = SZ.kaartje("sz03")   # "Wat een mooie tekening!": wie "vragend" kiest, keek alleen naar 'wat'
        v = SZ.vraag(k, random.Random(0))
        self.assertEqual(SZ.diagnose(v, "een vragende zin")[0], "zs_eerste_woord")

    def test_het_hele_werkwoord_is_geen_bevel(self):
        k = next(k for k in SZ.alle() if k["soort"] == "gebiedend" and k["juist"] == "Loop naar de deur!")
        v = SZ.vraag(k, random.Random(0))
        self.assertEqual(SZ.diagnose(v, "Lopen naar de deur!")[0], "zs_gebied_inf")
        self.assertEqual(SZ.diagnose(v, "Loopt naar de deur!")[0], "zs_gebied_t")

    def test_de_tip_over_een_bevel_klopt_bij_elk_bevel(self):
        """Een bevel mag je bevatten (Ruim je kamer op!): de tip mag dus niet zeggen dat er geen je staat."""
        for t in SZ.TIPS["soort"]:
            self.assertNotIn("geen jij of je", t)

    def test_spiekbrief_verklapt_geen_kaartje(self):
        tekst = " ".join([t for t, _ in SZ.SPIEKBRIEF] + [t for ts in SZ.TIPS.values() for t in ts]).lower()
        for k in SZ.alle():
            self.assertNotIn(k["zin"].replace("▢", "").lower().strip(" .!?"), tekst, k["id"])
            if k["soort"] == "gebiedend":
                self.assertNotIn(k["juist"].lower().rstrip("!"), tekst, k["id"])
        for t, _ in SZ.SPIEKBRIEF:
            self.assertLessEqual(len(t), 56, t)


class TestZinBouwen(unittest.TestCase):
    def test_vragen_per_leerjaar(self):
        for lj in JAREN:
            p = leerlijnen.parameters(ZBO.id, lj)
            rng = random.Random(lj)
            gezien = set()
            for _ in range(200):
                v = ZBO.maak_met(p, rng)
                gezien.add(v.data["soort"])
                self.assertLessEqual(len(v.tekst), 108, v.tekst)
                self.assertTrue(ZBO.nakijken(v, v.antwoord))
                self.assertTrue(ZBO.uitleg(v) and ZBO.tip(v))
                if v.invoer == "orden":
                    juist = v.antwoord.split(" / ")
                    self.assertNotEqual(v.model.items, juist)
                    self.assertEqual(sorted(v.model.items), sorted(juist))
                    self.assertEqual(len(juist), len(set(juist)), v.antwoord)
                    self.assertTrue(v.model.kolom)
                    self.assertIn(f"Begin met ‘{juist[0]}’", v.tekst)
                    self.assertEqual(v.data["labels"][:2], ["o", "pv"], v.antwoord)
                    self.assertEqual(" ".join(juist) + ".", v.verwacht_tekst)
                    if "mv" in v.data["labels"]:   # anders kan "de bal de kinderen" ook
                        lv = juist[v.data["labels"].index("lv")]
                        self.assertIn(lv.split()[0], ("een", "twee", "drie", "vier", "vijf"), v.antwoord)
                    self.assertFalse(ZBO.nakijken(v, orden_tekst(v.model.items, "/")))
                else:
                    self.assertEqual(v.model.opties[v.model.juist], v.antwoord)
                    self.assertEqual(len(v.model.opties), len(set(v.model.opties)))
                    self.assertGreaterEqual(len(v.model.opties), 3)
                    for i, opt in enumerate(v.model.opties):
                        if i != v.model.juist:
                            self.assertFalse(ZBO.nakijken(v, opt))
                            self.assertIn(ZBO.diagnose(v, opt)[0], ZBO.DENKFOUT_TEKST)
                    self.assertEqual(len(v.model.opties), 3)
                    self.assertLessEqual(len(v.data["zin"].rstrip(".").split()), p["max_woorden"] + 3, v.data["zin"])
                    self.assertEqual(ZBO.kop_op_spiekbrief(v), "DE VERPLAATSPROEF")
                    # de pv meteen na het verplaatste zinsdeel
                    deel = v.data["deel"]
                    self.assertTrue(v.antwoord.lower().startswith(deel.lower() + " "), v.antwoord)
            self.assertEqual(gezien, set(p["soorten"]), lj)

    def test_alleen_zinnen_die_met_het_onderwerp_beginnen(self):
        """Een zin die met een ander zinsdeel begint, kan soms op twee juiste manieren: die komt er niet in."""
        for lj in JAREN:
            for zb in leerlijnen.parameters(ZBO.id, lj)["ordenen"]:
                self.assertIn(zb, ZB.ORDENEN, (lj, zb))
                self.assertTrue(zb.startswith("o_pv"), zb)

    def test_diagnose_bij_ordenen(self):
        p = leerlijnen.parameters(ZBO.id, "6")
        rng = random.Random(4)
        v = next(v for v in (ZBO.ordenen("o_pv_mv_lv_vd", p, rng) for _ in range(50)))
        juist = v.antwoord.split(" / ")
        lab = dict(zip(v.data["labels"], juist))
        o, pv, mv, lv, vd = lab["o"], lab["pv"], lab["mv"], lab["lv"], lab["wwg"]
        verwacht = {
            (pv, o, mv, lv, vd): "zb_begin",
            (o, mv, pv, lv, vd): "zb_pv_tweede",
            (o, pv, mv, vd, lv): "zb_ww_achteraan",
            (o, pv, lv, mv, vd): "zb_mv_lv",
        }
        for volgorde, code in verwacht.items():
            self.assertEqual(ZBO.diagnose(v, orden_tekst(list(volgorde), "/"))[0], code, volgorde)
        self.assertTrue(ZBO.nakijken(v, orden_tekst([t.upper() for t in juist], "/")))   # hoofdletters tellen niet
        self.assertTrue(ZBO.nakijken(v, v.verwacht_tekst))   # de zin zelf is ook juist

    def test_herhaalbak_brengt_dezelfde_soort(self):
        p = leerlijnen.parameters(ZBO.id, "5")
        v = ZBO.maak_met(p, random.Random(1))
        w = ZBO.maak_met(p, random.Random(2), data={"onderwerp": ZBO.onderwerp_van_sleutel(v.sleutel)})
        self.assertEqual(v.data["onderwerp"], w.data["onderwerp"])

    def test_spiekbrief_past(self):
        for t, _ in ZBO.spiekbrief():
            self.assertLessEqual(len(t), 56, t)
        self.assertIn("ZIN BOUWEN", [t for t, _ in ZBO.spiekbrief()])


class TestPunt(unittest.TestCase):
    def test_geen_dubbele_punt_na_een_zin(self):
        from leeravontuur.kern.werkwijze import kop_fout
        self.assertEqual(kop_fout("a) Kom hier!", ""), "✘ Niet juist. Het juiste antwoord is a) Kom hier!")
        self.assertEqual(kop_fout("b) Tom bakt een taart.", ""), "✘ Niet juist. Het juiste antwoord is b) Tom bakt een taart.")
        self.assertEqual(kop_fout("12", " (3 s)"), "✘ Niet juist. Het juiste antwoord is 12. (3 s)")


def vaste_vraag(o, v):
    return mock.patch.object(type(o), "maak_met", side_effect=lambda p, rng, data=None: v)


def zet_goed(items, juist):
    """De toetsen die de kolom in de juiste volgorde zetten (oppakken met spatie, schuiven met ↑↓)."""
    items, toetsen, cursor = list(items), [], 0
    for doel, t in enumerate(juist):
        van = items.index(t)
        toetsen += [NEER if van > cursor else OP] * abs(van - cursor) + [" "] + [OP] * (van - doel) + [" "]
        items.insert(doel, items.pop(van))
        cursor = doel
    return toetsen


class TestScherm(Basis):
    def speel_vraag(self, o, v, toetsen):
        with vaste_vraag(o, v):
            scherm, app = self.speel([*naar(o.id, "Enter", niveau=OK), *toetsen, ESC, ESC])
        for b in scherm.beelden:
            for regel in b.splitlines():
                self.assertLessEqual(len(regel), 120, regel)
        return scherm, app.opslag.recente_antwoorden(app.kind.id, o.id, 5)

    def bouwvraag(self, seed=3):
        return ZBO.ordenen("o_pv_mv_lv", leerlijnen.parameters(ZBO.id, "5"), random.Random(seed))

    def test_zin_bouwen_met_toetsen(self):
        v = self.bouwvraag()
        juist = v.antwoord.split(" / ")
        scherm, a = self.speel_vraag(ZBO, v, [*zet_goed(v.model.items, juist), OK])
        self.assertTrue(self.ergens(scherm, "Bouw de zin"))
        self.assertTrue(self.ergens(scherm, f"▸ 1  [ {v.model.items[0]}"))
        self.assertTrue(self.ergens(scherm, "✔"))
        self.assertTrue(a and a[0]["juist"], a)
        self.assertEqual(a[0]["gegeven"], v.antwoord)

    def test_zin_bouwen_met_de_muis_en_tweede_kans(self):
        v = self.bouwvraag()
        juist = v.antwoord.split(" / ")
        items, klik = list(v.model.items), []
        for doel, t in enumerate(juist):
            van = items.index(t)
            if van != doel:
                klik += [("klik_op", ("item", van)), ("klik_op", ("item", doel))]
                items.insert(doel, items.pop(van))
        scherm, a = self.speel_vraag(ZBO, v, [OK, *klik, OK])   # eerst zomaar Enter: fout, dan een tweede kans
        self.assertTrue(self.ergens(scherm, "Lees de opdracht nog eens"))   # zb_begin: met welk stuk begint de zin?
        self.assertTrue(a and a[0]["juist"], a)

    def test_verplaatsproef_kiezen(self):
        v = ZBO.verplaatsen("o_pv_lv_bwb", leerlijnen.parameters(ZBO.id, "5"), random.Random(2))
        scherm, a = self.speel_vraag(ZBO, v, [LETTERS[v.model.juist]])
        self.assertTrue(self.ergens(scherm, "vooraan"))
        self.assertTrue(self.ergens(scherm, v.data["zin"]))   # de zin zelf, boven de keuzes
        self.assertTrue(a and a[0]["juist"], a)

    def test_soort_zin_met_de_muis(self):
        o = SZ
        k = o.kaartje("sz03")
        v = o.vraag(k, random.Random(0))
        fout = next(f for f, c in k["fout"].items() if c == "zs_eerste_woord")
        with vast_kaartje(o, "sz03"):
            scherm, app = self.speel([*naar(o.id, "Enter", niveau=OK),
                                      ("klik_op", ("optie", v.model.opties.index(fout))), ESC, ESC])
        self.assertTrue(self.ergens(scherm, "Lees de hele zin, niet alleen het eerste woord"))
        a = app.opslag.recente_antwoorden(app.kind.id, o.id, 5)
        self.assertTrue(a and not a[0]["juist"], a)

    def test_in_het_menu(self):
        scherm, _ = self.speel([*naar(SZ.id, "Enter", niveau=None), ESC, ESC, ESC])
        for label in ("Zinsdelen", "Soorten zinnen", "Zin bouwen", "Gemengd"):
            self.assertTrue(self.ergens(scherm, label), label)


if __name__ == "__main__":
    unittest.main()
