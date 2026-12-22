"""T8 (0.62.0): Begrijpend lezen: de leestekst (TB5) en de teksten van het 5de (kern/taal/lezen.py,
terminal/leestekst.py)."""

import curses
import os
import random
import unittest
from datetime import datetime, timedelta
from unittest import mock

from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
from leeravontuur.kern import herhaling, klok
from leeravontuur.kern.modellen import LETTERS
from leeravontuur.kern.taal import lezen as LZ
from leeravontuur.terminal import leestekst as LT
try:
    from .test_schermen import ESC, OK, Basis, hm, naar
except ImportError:
    from test_schermen import ESC, OK, Basis, hm, naar

O = LZ.TEKSTEN_LEZEN
SOORTEN = set(LZ.TIPS) - {"waar"}
DOELEN = {"informeren", "instructie", "overtuigen", "genieten"}


class TestTeksten(unittest.TestCase):
    def test_tien_teksten_van_het_5de_in_de_vier_leesdoelen(self):
        t5 = [t for t in LZ.teksten() if t["leerjaar"] == "5"]
        self.assertEqual(len(t5), 10)
        self.assertEqual({t["doel"] for t in t5}, DOELEN)
        self.assertEqual(len({t["id"] for t in LZ.teksten()}), len(LZ.teksten()))

    def test_elke_vraag_is_volledig_en_eenduidig(self):
        for t in LZ.teksten():
            zinnen = [z for _, z in LZ.eenheden(t)]
            self.assertTrue(4 <= len(t["vragen"]) <= 8, t["id"])   # T9: verhalen tot 8 (literatuurvragen)
            self.assertEqual(len({q["id"] for q in t["vragen"]}), len(t["vragen"]), t["id"])
            for q in t["vragen"]:
                naam = f"{t['id']}/{q['id']}"
                self.assertIn(q["soort"], SOORTEN, naam)
                self.assertLessEqual(len(q["vraag"]), 108, naam)
                self.assertEqual(len(q["fout"]), 3, naam)
                self.assertNotIn(q["juist"], q["fout"], naam)
                self.assertTrue(set(q["fout"].values()) <= set(LZ.DENKFOUT_TEKST), naam)
                self.assertTrue(q.get("uitleg"), naam)
                for veld in ("bron", "licht"):
                    if q.get(veld):  # het stukje staat in precies één zin
                        self.assertEqual(sum(q[veld] in z for z in zinnen), 1, f"{naam} {veld}")
                if q.get("waar"):
                    self.assertTrue(q.get("bron"), naam)
                if q["soort"] in ("verwijs", "signaal"):
                    self.assertTrue(q.get("licht"), naam)   # "in de gekleurde zin": er moet een zin oplichten

    def test_de_denkfouten_zijn_kort_en_geregistreerd(self):
        from leeravontuur.kern import vaardigheden
        for code, tekst in LZ.DENKFOUT_TEKST.items():
            self.assertLessEqual(len(tekst), 112, code)
            self.assertIn(code, vaardigheden.DENKFOUTEN)

    def test_de_leerstof_is_smal(self):
        for regel, _ in LZ.SPIEKBRIEF:
            self.assertLessEqual(len(regel), 56, regel)
        for kop in LZ.KOP.values():
            self.assertIn((kop, "accent"), LZ.SPIEKBRIEF)


class TestReeks(unittest.TestCase):
    def test_een_reeks_is_een_tekst_met_waar_staat_het(self):
        vs = O.reeks_vragen("5", set(), random.Random(4))
        teksten = {v.data["tekst"] for v in vs}
        self.assertEqual(len(teksten), 1)
        t = LZ.tekst(teksten.pop())
        waar = [q for q in t["vragen"] if q.get("waar")]
        self.assertEqual(len(vs), len(t["vragen"]) + len(waar))
        for i, v in enumerate(vs):
            if v.invoer == "leestekst_zin":   # meteen na zijn vraag, die de zin nog niet toont
                self.assertEqual(vs[i - 1].data["vraag"], v.data["vraag"])
                self.assertTrue(vs[i - 1].data["waar_volgt"])
                self.assertIn(vs[i - 1].tekst, v.tekst)

    def test_eerst_een_tekst_die_je_nog_niet_las(self):
        gelezen = set()
        for _ in range(10):
            vs = O.reeks_vragen("5", gelezen, random.Random(len(gelezen)))
            nieuw = vs[0].data["tekst"]
            self.assertFalse(any(f"/{nieuw}/" in s for s in gelezen), nieuw)
            gelezen |= {v.sleutel for v in vs}
        self.assertEqual(len({s.split("/")[1] for s in gelezen}), 10)

    def test_elke_vraag_heeft_juist_een_juist_antwoord(self):
        for t in LZ.teksten():
            for q in t["vragen"]:
                v = O.vraag(t, q, random.Random(1))
                self.assertEqual(v.model.opties.count(q["juist"]), 1)
                self.assertTrue(O.nakijken(v, O.lees_vraag(v, LETTERS[v.model.juist])))
                for f, code in q["fout"].items():
                    self.assertFalse(O.nakijken(v, f))
                    self.assertEqual(O.diagnose(v, f)[0], code)
                if q.get("bron"):
                    w = O.vraag(t, q, random.Random(1), waar=True)
                    self.assertTrue(O.nakijken(w, O.lees_vraag(w, f"zin {w.antwoord + 1}")))
                    self.assertEqual(w.verwacht, f"‘{LZ.eenheden(t)[w.antwoord][1]}’")

    def test_waar_staat_het_herkent_een_woord_uit_de_vraag(self):
        t = LZ.tekst("l5_bever")
        q = next(x for x in t["vragen"] if x["id"] == "staart")
        w = O.vraag(t, q, random.Random(0), waar=True)
        zinnen = [z for _, z in LZ.eenheden(t)]
        ander = zinnen.index("Met zijn platte staart erbij kan hij meer dan een meter lang worden.")
        self.assertEqual(O.diagnose(w, ander)[0], "bl_zelfde_woord")   # 'staart' staat erin, het antwoord niet
        self.assertEqual(O.diagnose(w, zinnen.index("Achter de dam stijgt het water."))[0], "bl_terugzoeken")

    def test_herhaling_maakt_dezelfde_vraag(self):
        for groep in ("lt/l5_tent/het", "lt/l5_tent/tent/waar"):
            v = O.maak_herhaling({"onderwerp": groep}, "5")
            self.assertEqual(v.data["onderwerp"], groep)
            self.assertFalse(v.data.get("waar_volgt"))   # alleen: de uitleg toont dan wel waar het staat
        v = O.maak_herhaling({"onderwerp": "lt/bestaat_niet/x"}, "5")   # oude of kapotte data: een gewone vraag
        self.assertTrue(v.sleutel.startswith(O.id))
        self.assertEqual(O.onderwerp_van_sleutel(v.sleutel), v.data["onderwerp"])

    def test_tips_en_de_alinea(self):
        t = LZ.tekst("l5_bever")
        q = next(x for x in t["vragen"] if x["id"] == "ingang")
        v = O.vraag(t, q, random.Random(0))
        self.assertEqual(O.alinea(v), 2)
        self.assertIn("alinea 2", O.tips(v)[1])
        q = next(x for x in t["vragen"] if x["id"] == "hoofd")
        self.assertNotIn("Het staat in alinea", O.tips(O.vraag(t, q, random.Random(0)))[1])

    def test_een_tabel_of_lijstje_is_geen_alinea(self):
        for t_id, woord in (("l5_sportdag", "de tabel"), ("l5_pannenkoeken", "het lijstje")):
            t = LZ.tekst(t_id)
            tips = [O.tips(O.vraag(t, q, random.Random(0)))[1] for q in t["vragen"]]
            self.assertTrue(any(woord in x for x in tips), (t_id, tips))
        t = LZ.tekst("l5_sportdag")   # alinea 1, de tabel, dan alinea 2: de bus
        q = next(x for x in t["vragen"] if x["id"] == "bus")
        self.assertIn("alinea 2", O.tips(O.vraag(t, q, random.Random(0)))[1])

    def test_de_uitleg_verklapt_de_zin_niet_als_waar_staat_het_volgt(self):
        vs = O.reeks_vragen("5", set(), random.Random(2))
        for v in vs:
            if v.data.get("waar_volgt"):
                self.assertNotIn("‘", " ".join(O.uitleg(v)))


class TestRegels(unittest.TestCase):
    def test_de_tekst_breekt_af_en_houdt_de_zinnen(self):
        t = LZ.tekst("l5_sportdag")
        m = LZ.model_van(t)
        lijnen = LT.regels_van(m, 40)
        for stukken, _ in lijnen:
            self.assertLessEqual(sum(len(x) for x, _ in stukken), 40)
        alle = " ".join("".join(x for x, n in st) for st, _ in lijnen)
        for _, z in LZ.eenheden(t):
            self.assertIn(z.split()[0], alle)
        nummers = [n for st, _ in lijnen for _, n in st]
        self.assertEqual(sorted(set(nummers)), list(range(len(LZ.eenheden(t)))))
        self.assertIn(([], 1), lijnen)   # een lege regel tussen de alinea's


def vaste_reeks(t_id):
    t = LZ.tekst(t_id)

    def reeks(self, leerjaar, vermijd=(), rng=None):
        uit = []
        for q in t["vragen"]:
            uit.append(self.vraag(t, q, random.Random(0), leerjaar="5"))
            if q.get("waar"):
                uit[-1].data["waar_volgt"] = True
                uit.append(self.vraag(t, q, random.Random(0), waar=True, leerjaar="5"))
        return uit
    return mock.patch.object(type(O), "reeks_vragen", reeks)


class TestScherm(Basis):
    def speel_tekst(self, t_id, toetsen, **opties):
        with vaste_reeks(t_id):
            scherm, app = self.speel([*naar(O.id, "Enter", niveau=OK), *toetsen, ESC, ESC], **opties)
        for b in scherm.beelden:
            for regel in b.splitlines():
                self.assertLessEqual(len(regel), opties.get("breedte", 80), regel)
        return scherm, app.opslag.recente_antwoorden(app.kind.id, O.id, 20)

    def eerste(self, t_id):
        t = LZ.tekst(t_id)
        return O.vraag(t, t["vragen"][0], random.Random(0)), O.vraag(t, t["vragen"][0], random.Random(0), waar=True)

    def test_vraag_en_waar_staat_het_met_toetsen(self):
        v, w = self.eerste("l5_tent")   # Waar stond de tent? Daarna: waar staat het?
        zin = w.antwoord
        scherm, a = self.speel_tekst("l5_tent", [LETTERS[v.model.juist], OK, *[curses.KEY_DOWN] * zin, OK])
        self.assertTrue(self.ergens(scherm, "Kamperen in de tuin"))
        self.assertTrue(self.ergens(scherm, "Waar stond de tent?"))
        self.assertTrue(self.ergens(scherm, "Waar staat het antwoord?"))
        self.assertTrue(self.ergens(scherm, "Een tekst"))   # de broodkruimel: geen reeks van 10
        self.assertEqual([x["juist"] for x in a[:2]], [True, True], a)
        self.assertEqual(a[0]["gegeven"], f"zin {zin + 1}")

    def test_waar_staat_het_met_de_muis_en_een_tweede_kans(self):
        v, w = self.eerste("l5_tent")
        scherm, a = self.speel_tekst("l5_tent", [LETTERS[v.model.juist], OK, ("klik_op", ("zin", 0)),
                                                  ("klik_op", ("zin", w.antwoord))])
        self.assertTrue(self.ergens(scherm, LZ.DENKFOUT_TEKST["bl_terugzoeken"][:40]))
        self.assertTrue(a[0]["juist"], a)

    def test_een_foute_keuze_geeft_de_denkfout_en_de_tip_scrolt(self):
        t = LZ.tekst("l5_sleutel")
        v = O.vraag(t, t["vragen"][0], random.Random(0))
        fout = next(f for f, c in t["vragen"][0]["fout"].items() if c == "bl_eigen_kennis")
        scherm, a = self.speel_tekst("l5_sleutel", [curses.KEY_F1, curses.KEY_F1,
                                                     ("klik_op", ("optie", v.model.opties.index(fout)))])
        self.assertTrue(self.ergens(scherm, "Tip 2 van 2"))
        self.assertTrue(self.ergens(scherm, "alinea 2"))
        self.assertTrue(self.ergens(scherm, "Nog eens F1: de leerstof."))   # de hele tip past, ook op 80 × 24
        self.assertTrue(self.ergens(scherm, LZ.DENKFOUT_TEKST["bl_eigen_kennis"][:40]))
        self.assertFalse(a[0]["juist"], a)

    def test_naast_het_einde_van_een_zin_klikken_kiest_die_zin(self):
        """De klikzone van het laatste stuk van een regel loopt tot aan de rand van het vak (80 breed: kolom 76, de binnenkant van het vak)."""
        v, w = self.eerste("l5_tent")
        with vaste_reeks("l5_tent"):
            scherm, app = self.speel([*naar(O.id, "Enter", niveau=OK), LETTERS[v.model.juist], OK,
                                      ("klik_rand", ("zin", w.antwoord)), ESC, ESC])
        self.assertEqual(scherm.laatste_klik[1], 76)
        a = app.opslag.recente_antwoorden(app.kind.id, O.id, 2)
        self.assertTrue(a[0]["juist"], a)

    def test_de_tekst_scrolt_en_de_gekleurde_zin_staat_in_beeld(self):
        scherm, _ = self.speel_tekst("l5_bever", [curses.KEY_NPAGE, curses.KEY_NPAGE, ("wiel", 1), ("wiel", -1)])
        self.assertTrue(self.ergens(scherm, "PgUp PgDn"))
        self.assertTrue(self.ergens(scherm, "natuur rijker."))   # de laatste zin: gescrold
        self.assertTrue(self.ergens(scherm, "▼ PgUp PgDn"))

    def test_elke_tekst_past_op_elke_grootte(self):
        """De hele tekst juist en fout doorlopen (vraag, waar staat het, uitleg) op 80×24, 100×30 en 120×40: geen regel
        te breed of te hoog (speel_tekst kijkt de breedte na)."""
        for t in LZ.teksten():
            toetsen, n = [], 0
            for q in t["vragen"]:
                v = O.vraag(t, q, random.Random(0))
                toetsen += [LETTERS[(v.model.juist + 1) % len(v.model.opties)], OK]   # fout: de denkfout en de uitleg
                n += 1
                if q.get("waar"):
                    w = O.vraag(t, q, random.Random(0), waar=True)
                    toetsen += [*[curses.KEY_DOWN] * w.antwoord, OK, OK]   # juist, dan Enter = volgende vraag
                    n += 1
            for h, b in ((24, 80), (30, 100), (40, 120)):
                with self.subTest(tekst=t["id"], grootte=(h, b)):
                    scherm, a = self.speel_tekst(t["id"], toetsen, hoogte=h, breedte=b)
                    for beeld in scherm.beelden:
                        self.assertLessEqual(len(beeld.splitlines()), h)
                    self.assertTrue(self.ergens(scherm, t["titel"]))
                    self.assertTrue(self.ergens(scherm, f"Je score: {n - len(t['vragen'])} / {n}"),
                                    "elke vraag beantwoord: de vragen fout, waar staat het juist")

    def test_na_de_reeks_de_echte_uitleg_en_de_zin(self):
        """Na de reeks volgt 'Waar staat het?' niet meer: het resultaat geeft de echte uitleg (geen 'volgende vraag'),
        en bij Fouten opnieuw licht de zin met het antwoord op."""
        t = LZ.tekst("l5_bever")
        v = O.vraag(t, t["vragen"][0], random.Random(0))
        w = O.vraag(t, t["vragen"][0], random.Random(0), waar=True)
        fout = LETTERS[(v.model.juist + 1) % 4]
        scherm, _ = self.speel_tekst("l5_bever", [fout, OK, *[curses.KEY_DOWN] * w.antwoord, OK, OK,
                                                   ESC, curses.KEY_LEFT, OK])   # dan stoppen
        resultaat = next(b for b in scherm.beelden if "Je score" in b)
        self.assertNotIn("volgende vraag", resultaat)
        self.assertIn(O.uitleg(v)[0][:30], resultaat)
        self.assertTrue(LT.LeestekstInvoer(v, O).toon_bron())   # zo stelt Fouten opnieuw de vraag opnieuw

    def test_in_het_resultaat_geen_vraagteken_achter_de_vraag(self):
        from leeravontuur.terminal.werkwijze import vraagtekst
        _, w = self.eerste("l5_tent")
        self.assertTrue(vraagtekst(w).endswith("?)"), vraagtekst(w))

    def test_de_cursor_volgt_het_scrollen(self):
        """Eerst scrollen (PgDn), dan ↓: de cursor begint bij de eerste zin die in beeld staat; de tekst springt niet
        terug naar boven."""
        _, w = self.eerste("l5_sleutel")
        obj = LT.WaarInvoer(w, O)
        obj.zichtbaar = {7, 8, 9}
        obj.toets(curses.KEY_DOWN)
        self.assertEqual(obj.zin, 7)
        obj.zichtbaar, obj.zin = {7, 8, 9}, 0
        obj.toets(curses.KEY_UP)
        self.assertEqual(obj.zin, 9)
        scherm, _ = self.speel_tekst("l5_sleutel", [LETTERS[0], OK, curses.KEY_NPAGE, curses.KEY_NPAGE,
                                                     curses.KEY_DOWN])
        na = [b for b in scherm.beelden if "Waar staat het antwoord" in b and "│▸" in b]
        self.assertTrue(na and "▲" in na[-1], "de cursor staat in beeld en de tekst is nog gescrold")

    @mock.patch.dict(os.environ, {"LEERAVONTUUR_DEBUG": "1"})   # een echte fout faalt de test (geen "Oei")
    def test_herhalen_toont_de_hele_tekst(self):
        """Een foute vraag van gisteren komt terug bij Herhalen, met de hele tekst (ook de stap Waar staat het?)."""
        o = self.opslag(("Test", "5"))
        kind = o.kinderen()[0]
        klok.zet(datetime.now().astimezone() - timedelta(days=1))
        herhaling.fout(o, kind.id, O.id, "lt/l5_tent/tent/waar", {"onderwerp": "lt/l5_tent/tent/waar"})
        klok.zet(None)
        scherm, _ = self.speel([OK, OK, hm("Herhalen"), "1", OK, OK, ESC, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Herhalen (1)"))
        self.assertTrue(self.ergens(scherm, "Kamperen in de tuin"))
        self.assertTrue(self.ergens(scherm, "Waar staat het antwoord?"))

    @mock.patch.dict(os.environ, {"LEERAVONTUUR_DEBUG": "1"})
    def test_na_de_tekst_fouten_opnieuw_en_gelijkaardig(self):
        """Na een gestopte tekst: F (de foute vragen opnieuw) en G (gelijkaardig) tonen weer de hele tekst."""
        t = LZ.tekst("l5_tent")
        v = O.vraag(t, t["vragen"][0], random.Random(0))
        fout = LETTERS[(v.model.juist + 1) % 4]
        for toets in ("f", "g"):
            with self.subTest(toets=toets), vaste_reeks("l5_tent"):
                scherm, _ = self.speel([*naar(O.id, "Enter", niveau=OK), fout, OK, ESC, toets, OK, OK, ESC,
                                        ESC, ESC, ESC])
                self.assertGreaterEqual(len([x for x in scherm.beelden if "Kamperen in de tuin" in x]), 2, toets)

    def test_in_het_menu_en_niet_in_gemengd(self):
        from leeravontuur.terminal import curriculum as C
        self.assertNotIn(O.id, [i for _, _, ids in C.gemengd_themas() for i in ids])
        scherm, _ = self.speel([*naar(O.id, "Enter", niveau=None), ESC, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "Teksten lezen"))


if __name__ == "__main__":
    unittest.main()
