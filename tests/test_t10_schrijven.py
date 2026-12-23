"""Taal T10 (0.64): Zinnen verbinden (Zinsontleding) en Tekst ordenen en verbeteren (Begrijpend lezen), uit nagekeken
lijsten van kaartjes (kern/taal/schrijven.py, inhoud/taal/zinsontleding/zinnen_verbinden.json,
inhoud/taal/lezen/tekst_ordenen.json). Ook de nieuwe vorm "orden" in kern/kaartjes.py (Frans hergebruikt die)."""

import curses
import random
import re
import unittest
from unittest import mock

from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
from leeravontuur.kern import kaartjes as KA
from leeravontuur.kern import leerlijnen
from leeravontuur.kern.modellen import LETTERS
from leeravontuur.kern.taal import schrijven as SC
try:
    from .test_schermen import ESC, OK, Basis, naar
    from .test_t7_zinsontleding import zet_goed
except ImportError:
    from test_schermen import ESC, OK, Basis, naar
    from test_t7_zinsontleding import zet_goed

ZV, TO = SC.ZINNEN_VERBINDEN, SC.TEKST_ORDENEN
JAREN = ("3", "4", "5", "6", "m1")


def vast_kaartje(o, id_, seed=0):
    """Elke vraag van de reeks is dit kaartje (altijd dezelfde volgorde van de keuzes of de stukken)."""
    k = o.kaartje(id_)
    return mock.patch.object(type(o), "maak_met", side_effect=lambda p, rng, data=None: o.vraag(k, random.Random(seed)))


class TestLijsten(unittest.TestCase):
    def test_elk_kaartje_is_volledig(self):
        for o in (ZV, TO):
            ids = [k["id"] for k in o.alle()]
            self.assertEqual(len(ids), len(set(ids)), o.id)
            for k in o.alle():
                with self.subTest(k=k["id"]):
                    self.assertTrue(k["id"].startswith(o.prefix))
                    self.assertIn(k["leerjaar"], (3, 4, 5, 6))
                    self.assertTrue(k.get("uitleg"))
                    self.assertLessEqual(len(o.tekst(k)), 108)
                    if KA.vorm(k) == "orden":
                        self.assertTrue(4 <= len(k["juist"]) <= 5)
                        self.assertEqual(len(set(k["juist"])), len(k["juist"]))
                        for z in k["juist"]:
                            self.assertLessEqual(len(z), 56, z)
                            self.assertNotIn(KA.TEKEN, z)
                        continue
                    self.assertEqual(KA.vorm(k), "kies")
                    self.assertTrue(2 <= len(k["fout"]) <= 3)
                    self.assertNotIn(k["juist"], k["fout"])
                    for c in k["fout"].values():
                        self.assertTrue(c == "" or c in o.DENKFOUT_TEKST, c)
                    self.assertLessEqual(len(k.get("tekst", [])), 4)
                    for r in k.get("tekst", []):
                        self.assertLessEqual(len(r), 60, r)

    def test_het_gat_is_ook_in_ascii_te_zien(self):
        """Het gat is ___, zoals in Spelling en Werkwoordspelling ("Opa ___ gevallen"); ook in de ASCII-modus."""
        from leeravontuur.terminal.tekens import TABEL
        for k in ZV.alle():
            if k["soort"] in ("voegwoord", "signaal"):
                self.assertEqual(k["zin"].count("___"), 1, k["id"])
                self.assertIn("___", ZV.tekst(k).translate(TABEL))

    def test_denkfouten_en_spiekbrief(self):
        for o in (ZV, TO):
            self.assertEqual(set(o.denkfouten), set(o.DENKFOUT_TEKST))
            for t in o.DENKFOUT_TEKST.values():
                self.assertLessEqual(len(t), 112, t)
            for regel, _ in o.spiekbrief():
                self.assertLessEqual(len(regel), 56, regel)
            for s in {k["soort"] for k in o.alle()}:
                self.assertIn(o.KOP[s], [r for r, _ in o.spiekbrief()])
                self.assertEqual(len(o.TIPS[s]), 2)

    def test_genoeg_kaartjes_per_leerjaar(self):
        for o in (ZV, TO):
            for lj in JAREN:
                p = leerlijnen.parameters(o.id, lj)
                ks = o.kaartjes(p)
                self.assertGreaterEqual(len(ks), 12, (o.id, lj))
                for s in p["soorten"]:
                    self.assertGreaterEqual(sum(k["soort"] == s for k in ks), 5, (o.id, lj, s))

    def test_spiekbrief_verklapt_geen_signaalwoord_uit_de_vragen(self):
        """Bij "wat zegt het woord?" staat het woord van de vraag niet op de spiekbrief bij zijn verband."""
        stuk = [r for r, _ in ZV.spiekbrief()]
        stuk = re.sub(r"\s+", " ", " ".join(stuk[stuk.index("SIGNAALWOORDEN"):]).lower())
        for k in ZV.alle():
            if k["soort"] == "functie":
                self.assertNotIn(f": {k['woord']} ", stuk + " ", k["id"])

    def test_elk_kaartje_wordt_gekozen_en_nagekeken(self):
        for o in (ZV, TO):
            for k in o.alle():
                v = o.maak_met({"max_leerjaar": 6, "soorten": [k["soort"]]}, random.Random(1),
                               {"onderwerp": f"{o.prefix}/{k['id']}"})
                with self.subTest(k=k["id"]):
                    self.assertEqual(v.data["id"], k["id"])
                    self.assertEqual(o.onderwerp_van_sleutel(v.sleutel), f"{o.prefix}/{k['id']}")
                    self.assertTrue(o.nakijken(v, o.lees_vraag(v, v.antwoord)))
                    if v.invoer == "meerkeuze":
                        self.assertEqual(v.model.opties.count(k["juist"]), 1)
                        self.assertEqual(v.model.boven, [*k["tekst"], ""] if k.get("tekst") else [])
                        for f, c in k["fout"].items():
                            self.assertFalse(o.nakijken(v, f))
                            self.assertEqual((o.diagnose(v, f) or (c,))[0], c)
                    else:
                        self.assertEqual(v.invoer, "orden")
                        self.assertNotEqual(v.model.items, k["juist"])   # nooit al juist
                        self.assertTrue(v.model.kolom and v.model.toon_juist)
                        self.assertFalse(o.nakijken(v, " / ".join(v.model.items)))

    def test_diagnose_bij_ordenen(self):
        k = TO.kaartje("to09")
        v = TO.vraag(k, random.Random(0))
        j = k["juist"]
        code = lambda volgorde: (TO.diagnose(v, " / ".join(volgorde)) or (None,))[0]
        self.assertEqual(code([j[1], j[0], *j[2:]]), "to_begin")
        self.assertEqual(code([*j[:3], j[4], j[3]]), "to_slot")
        self.assertEqual(code([j[0], j[2], j[1], *j[3:]]), "to_signaal")
        self.assertIsNone(code(j))

    def test_leerlijn(self):
        self.assertEqual(leerlijnen.parameters(ZV.id, "3")["soorten"], ["voegwoord"])
        self.assertIn("plakken", leerlijnen.parameters(ZV.id, "5")["soorten"])
        self.assertIn("bms", leerlijnen.parameters(TO.id, "4")["soorten"])
        self.assertNotIn("bms", leerlijnen.parameters(TO.id, "5")["soorten"])
        self.assertIn("beter", leerlijnen.parameters(TO.id, "m1")["soorten"])

    def test_ascii_modus_houdt_genoeg_kaartjes(self):
        from leeravontuur.kern.taal import spelling as SP
        with mock.patch.object(SP, "ZONDER_TEKENS", True):
            for o in (ZV, TO):
                for lj in JAREN:
                    self.assertGreaterEqual(len(o.kaartjes(leerlijnen.parameters(o.id, lj))), 12)


class TestScherm(Basis):
    def speel_kaartje(self, o, id_, toetsen, seed=0, **maat):
        with vast_kaartje(o, id_, seed):
            scherm, app = self.speel([*naar(o.id, "Enter", niveau=OK), *toetsen, ESC, curses.KEY_LEFT, OK,
                                      curses.KEY_NPAGE, ESC, ESC, ESC], **maat)  # PgDn: het hele resultaat
        return scherm, app.opslag.recente_antwoorden(app.kind.id, o.id, 5)

    def test_ordenen_met_toetsen(self):
        v = TO.vraag(TO.kaartje("to10"), random.Random(0))
        scherm, a = self.speel_kaartje(TO, "to10", [*zet_goed(v.model.items, v.model.items and
                                                                 TO.kaartje("to10")["juist"]), OK])
        self.assertTrue(self.ergens(scherm, "Zet de zinnen in de juiste volgorde: ‘De schoolreis’."))
        self.assertTrue(a and a[0]["juist"], a)

    def test_ordenen_fout_toont_de_juiste_volgorde(self):
        """Twee keer fout (de tweede kans met een denkfout); daarna staat de kolom in de juiste volgorde, met ✔ en ✘,
        en de kop herhaalt de hele tekst niet."""
        k = TO.kaartje("to09")
        scherm, a = self.speel_kaartje(TO, "to09", [OK, OK])
        v = TO.vraag(k, random.Random(0))
        self.assertTrue(self.ergens(scherm, "Probeer nog"))
        code = TO.diagnose(v, " / ".join(v.model.items))
        self.assertTrue(code and self.ergens(scherm, code[1][:40]), code)
        laatste = next(b for b in reversed(scherm.beelden) if "┤ Wat ging er mis? ├" in b
                       and "Wil je stoppen?" not in b)
        rijen = [r for r in laatste.splitlines() if "  [ " in r]
        self.assertEqual(len(rijen), len(k["juist"]), laatste)
        for rij, zin in zip(rijen, k["juist"]):
            self.assertIn(zin, rij)
            self.assertTrue("✔" in rij or "✘" in rij, rij)
        self.assertIn("✘ Niet juist.", laatste)
        self.assertNotIn("Het juiste antwoord is", laatste)
        self.assertIn("Zo staan de zinnen in de juiste volgorde.", laatste)
        self.assertTrue(a and not a[0]["juist"], a)
        self.assertEqual(a[0]["gegeven"], " / ".join(v.model.items))

    def test_ordenen_met_de_muis(self):
        k = TO.kaartje("to01")
        v = TO.vraag(k, random.Random(0))
        items, klik = list(v.model.items), []
        for doel, t in enumerate(k["juist"]):
            van = items.index(t)
            if van != doel:
                klik += [("klik_op", ("item", van)), ("klik_op", ("item", doel))]
                items.insert(doel, items.pop(van))
        scherm, a = self.speel_kaartje(TO, "to01", [*klik, OK])
        self.assertTrue(a and a[0]["juist"], a)

    def test_stukje_boven_de_keuzes_en_klik(self):
        k = TO.kaartje("to41")
        v = TO.vraag(k, random.Random(0))
        detail = v.model.opties.index("Een egel eet graag slakken.")
        scherm, a = self.speel_kaartje(TO, "to41", [("klik_op", ("optie", detail))])
        for r in k["tekst"]:
            self.assertTrue(self.ergens(scherm, r), r)
        self.assertTrue(self.ergens(scherm, TO.DENKFOUT_TEKST["to_detail"]))
        self.assertTrue(a and not a[0]["juist"], a)

    def test_voegwoord_kiezen_met_een_letter(self):
        v = ZV.vraag(ZV.kaartje("zv03"), random.Random(0))
        scherm, a = self.speel_kaartje(ZV, "zv03", [LETTERS[v.model.opties.index("omdat")]])
        self.assertTrue(self.ergens(scherm, "Ik neem mijn jas mee, ___ het is koud buiten."))
        self.assertTrue(self.ergens(scherm, ZV.DENKFOUT_TEKST["zv_volgorde"][:40]))
        self.assertTrue(a and not a[0]["juist"], a)

    def test_tip_en_spiekbrief(self):
        scherm, _ = self.speel_kaartje(ZV, "zv71", [curses.KEY_F1, curses.KEY_F1, curses.KEY_F1])
        self.assertTrue(self.ergens(scherm, ZV.TIPS["plakken"][0][:40]))
        self.assertTrue(self.ergens(scherm, "de pv schuift naar het einde."))

    def test_elk_kaartje_past_op_elke_grootte(self):
        """Elk kaartje, fout beantwoord (denkfout en uitleg), op 120×30 en 120×40: niets te breed of te hoog, het
        stukje en de keuzes helemaal in beeld."""
        for o in (ZV, TO):
            for k in o.alle():
                v = o.vraag(k, random.Random(0))
                if v.invoer == "orden":
                    fout = [OK, OK]
                else:
                    fout = [LETTERS[(v.model.juist + 1) % len(v.model.opties)]]
                for h, b in ((30, 120), (40, 120)):
                    with self.subTest(k=k["id"], grootte=(h, b)):
                        scherm, _ = self.speel_kaartje(o, k["id"], fout, hoogte=h, breedte=b)
                        for beeld in scherm.beelden:
                            self.assertLessEqual(len(beeld.splitlines()), h)
                            for regel in beeld.splitlines():
                                self.assertLessEqual(len(regel), b, regel)
                        for r in k.get("tekst", []):
                            self.assertTrue(self.ergens(scherm, r), r)
                        teksten = k["juist"] if v.invoer == "orden" else [o.tekst(k)[:40], *v.model.opties]
                        for t in teksten:
                            self.assertTrue(self.ergens(scherm, t[:50]), t)
                        if h == 40:   # groot genoeg: ook de hele uitleg in beeld
                            self.assertTrue(self.ergens(scherm, k["uitleg"][-25:]), k["uitleg"])

    def test_in_het_menu(self):
        scherm, _ = self.speel([*naar(ZV.id, "Enter", niveau=None), ESC, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "Zinnen verbinden"))
        scherm, _ = self.speel([*naar(TO.id, "Enter", niveau=None), ESC, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "Tekst ordenen en verbeteren"))

    def test_zinnen_verbinden_in_gemengd(self):
        from leeravontuur.terminal import curriculum as C
        ids = [i for _, _, ids in C.gemengd_themas() for i in ids]
        self.assertIn(ZV.id, ids)


if __name__ == "__main__":
    unittest.main()
