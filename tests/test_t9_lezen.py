"""T9 (0.63.0): Begrijpend lezen (2): de teksten van het 4de en het 6de, literatuurvragen, tussentitels en strofen,
en het onderwerp Tekstsoorten (kern/taal/lezen.py, inhoud/taal/lezen/tekstsoorten.json)."""

import curses
import itertools
import os
import random
import unittest
from unittest import mock

from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
from leeravontuur.kern import vaardigheden
from leeravontuur.kern.modellen import LETTERS
from leeravontuur.kern.taal import lezen as LZ
from leeravontuur.terminal import leestekst as LT
try:
    from .test_schermen import ESC, OK, Basis, naar
    from .test_t8_lezen import vaste_reeks
except ImportError:
    from test_schermen import ESC, OK, Basis, naar
    from test_t8_lezen import vaste_reeks

O = LZ.TEKSTEN_LEZEN
TS = LZ.TEKSTSOORTEN
DOELEN = {"informeren", "instructie", "overtuigen", "genieten"}
LITERATUUR = {"personage", "plaats_tijd", "thema", "verteller", "rijm"}


def stukjes():
    return LZ.laad(LZ.PAD_SOORTEN)


def regels_van(t):
    return [z for _, z in LZ.eenheden(t)]


class TestTeksten(unittest.TestCase):
    def test_genoeg_teksten_per_leerjaar_in_de_vier_leesdoelen(self):
        for j in "456":
            tj = [t for t in LZ.teksten() if t["leerjaar"] == j]
            self.assertGreaterEqual(len(tj), {"4": 10}.get(j, 30), j)
            self.assertEqual({t["doel"] for t in tj}, DOELEN, j)

    def test_elk_leerjaar_leest_zijn_eigen_teksten(self):
        for j, verwacht in (("4", "4"), ("5", "5"), ("6", "6"), ("m1", "6")):
            p = O.parameters(j)
            self.assertEqual({t["leerjaar"] for t in O.teksten_voor(p)}, {verwacht}, j)

    def test_de_verhalen_hebben_literatuurvragen(self):
        for t in LZ.teksten():
            if t["doel"] == "genieten":
                self.assertTrue({q["soort"] for q in t["vragen"]} & LITERATUUR, t["id"])

    def test_het_6de_heeft_tussentitels_en_twee_schrijvers(self):
        t6 = [t for t in LZ.teksten() if t["leerjaar"] == "6"]
        soorten = {q["soort"] for t in t6 for q in t["vragen"]}
        self.assertLessEqual({"leesaanpak", "vergelijk", "betrouwbaar", "verteller", "thema"}, soorten)
        self.assertTrue(any(isinstance(a, dict) and "kop" in a for t in t6 for a in t["alineas"]))

    def test_een_regel_van_een_lijst_past_in_het_vak(self):
        """Een regel van een lijst, een strofe of een tussentitel wordt niet afgebroken, alleen afgeknipt: hoogstens 56
        tekens, zodat hij op 80 × 24 helemaal zichtbaar blijft."""
        for t in (*LZ.teksten(), *stukjes()):
            for a in t["alineas"]:
                if isinstance(a, dict):
                    for r in LZ.regels_van_blok(a):
                        self.assertLessEqual(len(r), 56, (t["id"], r))

    def test_elke_soort_heeft_een_tip_en_een_kop(self):
        for t in (*LZ.teksten(), *stukjes()):
            for q in t["vragen"]:
                self.assertIn(q["soort"], LZ.TIPS, q["soort"])
                self.assertIn(q["soort"], LZ.KOP, q["soort"])
        for kop in set(LZ.KOP.values()):
            self.assertIn((kop, "accent"), LZ.SPIEKBRIEF)

    def test_nieuwe_denkfouten_kort_en_geregistreerd(self):
        for code in ("lt_bijpersonage", "lt_thema_onderwerp", "lt_tijd_plaats", "lt_verteller", "lt_rijm_letters",
                     "bl_vergelijk", "bl_leesaanpak", "ts_onderwerp_doel", "ts_kenmerk", "ts_index_inhoud",
                     "ts_bladzijde", "ts_legende"):
            self.assertLessEqual(len(LZ.DENKFOUT_TEKST[code]), 112, code)
            self.assertIn(code, vaardigheden.DENKFOUTEN)


class TestBlokken(unittest.TestCase):
    def test_strofe_tussentitel_en_stappen_in_de_tweede_tip(self):
        t = LZ.tekst("l4_regen")
        q = next(x for x in t["vragen"] if x["id"] == "zij")   # bron in de tweede strofe
        self.assertIn("strofe 2", O.tips(O.vraag(t, q, random.Random(0)))[1])
        t = LZ.tekst("l6_plastic")
        q = next(x for x in t["vragen"] if x["id"] == "kwal")
        self.assertIn("onder de tussentitel ‘Gevaar voor dieren’", O.tips(O.vraag(t, q, random.Random(0)))[1])
        t = LZ.tekst("l6_band")
        q = next(x for x in t["vragen"] if x["id"] == "voor")   # genummerde stappen = een lijstje, geen tabel
        self.assertIn("het lijstje", O.tips(O.vraag(t, q, random.Random(0)))[1])
        t = LZ.tekst("l5_sportdag")   # een tabel met uren blijft een tabel
        self.assertTrue(any("de tabel" in O.tips(O.vraag(t, x, random.Random(0)))[1] for x in t["vragen"]))

    def test_regels_onder_elkaar_zijn_geen_tabel(self):
        t = LZ.tekst("ts_email", LZ.PAD_SOORTEN)   # de kop van een e-mail: geen tabel en geen lijstje
        q = next(x for x in t["vragen"] if x["id"] == "aan")
        self.assertIn("de regels onder elkaar", TS.tips(TS.vraag(t, q, random.Random(0)))[1])

    def test_een_tussentitel_staat_direct_boven_zijn_alinea(self):
        t = LZ.tekst("l6_plastic")
        m = LZ.model_van(t)
        self.assertEqual(len(m.koppen), 3)
        lijnen = LT.regels_van(m, 60)
        for i, (stukken, _) in enumerate(lijnen):
            if stukken and stukken[0][1] in m.koppen:
                self.assertEqual(lijnen[i - 1][0], [], "een lege regel boven de tussentitel")
                self.assertTrue(lijnen[i + 1][0], "geen lege regel eronder")

    def test_een_gedicht_toont_elke_versregel_apart(self):
        t = LZ.tekst("l4_regen")
        lijnen = [st for st, _ in LT.regels_van(LZ.model_van(t), 60)]
        self.assertIn([("Tik, tik, tik op het raam,", 0)], lijnen)
        self.assertIn([], lijnen)   # een lege regel tussen de strofen


class TestTekstsoorten(unittest.TestCase):
    def test_stukjes_per_leerjaar_en_vragen(self):
        for j in "456":
            self.assertGreaterEqual(sum(t["leerjaar"] == j for t in stukjes()), 6, j)
        ids = [t["id"] for t in stukjes()] + [t["id"] for t in LZ.teksten()]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(sum(len(t["vragen"]) for t in stukjes()), 50)

    def test_elke_vraag_heeft_juist_een_juist_antwoord(self):
        for t in stukjes():
            zinnen = regels_van(t)
            self.assertNotIn("waar", {k for q in t["vragen"] for k in q if q.get("waar")})
            for q in t["vragen"]:
                naam = f"{t['id']}/{q['id']}"
                self.assertLessEqual(len(q["vraag"]), 108, naam)
                self.assertEqual(len(q["fout"]), 3, naam)
                self.assertNotIn(q["juist"], q["fout"], naam)
                self.assertTrue(q.get("uitleg"), naam)
                for veld in ("bron", "licht"):
                    if q.get(veld):
                        self.assertEqual(sum(q[veld] in z for z in zinnen), 1, f"{naam} {veld}")
                v = TS.vraag(t, q, random.Random(1))
                self.assertEqual(v.model.opties.count(q["juist"]), 1)
                self.assertTrue(TS.nakijken(v, TS.lees_vraag(v, LETTERS[v.model.juist])))
                for f, code in q["fout"].items():
                    self.assertFalse(TS.nakijken(v, f))
                    self.assertEqual(TS.diagnose(v, f)[0], code, naam)

    def test_de_titel_verklapt_de_soort_niet(self):
        for t in stukjes():
            for q in t["vragen"]:
                if q["soort"] == "kenmerk" and q["vraag"].startswith("Wat"):
                    soort = q["juist"].split()[-1].lower()
                    self.assertNotIn(soort, t["titel"].lower(), t["id"])

    def test_elk_leerjaar_en_herhalen(self):
        for j, jaren in (("4", {"4"}), ("5", {"4", "5"}), ("6", {"5", "6"})):
            p = TS.parameters(j)
            self.assertEqual({t["leerjaar"] for t in TS.teksten_voor(p)}, jaren, j)
            for i in range(20):
                v = TS.maak(j)
                self.assertTrue(v.sleutel.startswith("taal.lezen.tekstsoorten:ts/"), v.sleutel)
                self.assertEqual(v.invoer, "leestekst")
        v = TS.maak_herhaling({"onderwerp": "ts/ts_bus/aan"}, "5")
        self.assertEqual(v.data["onderwerp"], "ts/ts_bus/aan")
        self.assertEqual(TS.onderwerp_van_sleutel(v.sleutel), "ts/ts_bus/aan")
        self.assertIsNone(O.onderwerp_van_sleutel(v.sleutel))   # de twee onderwerpen houden hun sleutels apart

    def test_de_leerstof_heeft_elke_kop(self):
        for regel, _ in LZ.SPIEKBRIEF_SOORTEN:
            self.assertLessEqual(len(regel), 56, regel)
        for t in stukjes():
            for q in t["vragen"]:
                self.assertIsNotNone(TS.kop_op_spiekbrief(TS.vraag(t, q, random.Random(0))), q["soort"])

    def test_de_kaart_is_ascii(self):
        t = next(x for x in stukjes() if x["id"] == "ts_kaart")
        for r in regels_van(t):
            self.assertTrue(r.isascii(), r)


def vaste_stukjes(t_ids):
    """Tekstsoorten: de vragen van deze stukjes na elkaar (in een reeks of vrij oefenen)."""
    paren = itertools.cycle([(LZ.tekst(i, LZ.PAD_SOORTEN), q) for i in t_ids for q in LZ.tekst(i, LZ.PAD_SOORTEN)["vragen"]])

    def maak_met(self, p, rng, data=None):
        if (data or {}).get("onderwerp"):
            return LZ.TekstenLezen.maak_met(self, p, rng, data)
        t, q = next(paren)
        return self.vraag(t, q, rng)
    return mock.patch.object(type(TS), "maak_met", maak_met)


class TestScherm(Basis):
    @mock.patch.dict(os.environ, {"LEERAVONTUUR_DEBUG": "1"})
    def test_tekstsoorten_in_het_menu_met_toetsen_en_muis(self):
        t = LZ.tekst("ts_bus", LZ.PAD_SOORTEN)
        v = TS.vraag(t, t["vragen"][0], random.Random(0))
        with vaste_stukjes(["ts_bus"]):
            scherm, app = self.speel([*naar(TS.id, "Enter", niveau=OK), ("klik_op", ("optie", 0)), OK,
                                      LETTERS[0], OK, ESC, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "Bus 7 naar het zwembad"))
        self.assertTrue(self.ergens(scherm, "Zwembad     8.20"))
        self.assertTrue(self.ergens(scherm, "Tekstsoorten"))
        a = app.opslag.recente_antwoorden(app.kind.id, TS.id, 5)
        self.assertTrue(a, "de antwoorden zijn bewaard")
        self.assertTrue(v.tekst)

    def test_elk_stukje_past_op_elke_grootte(self):
        """Elk stukje, elke vraag fout beantwoord (denkfout en uitleg) op 120×30 en 120×40: niets te breed of te hoog."""
        for t in stukjes():
            toetsen = []
            for q in t["vragen"]:
                v = TS.vraag(t, q, random.Random(0))
                toetsen += [curses.KEY_NPAGE, LETTERS[(v.model.juist + 1) % len(v.model.opties)], OK]
            for h, b in ((30, 120), (40, 120)):
                with self.subTest(stukje=t["id"], grootte=(h, b)), vaste_stukjes([t["id"]]):
                    scherm, _ = self.speel([*naar(TS.id, "Enter", niveau=OK), *toetsen, ESC, ESC, ESC],
                                           hoogte=h, breedte=b)
                    for beeld in scherm.beelden:
                        self.assertLessEqual(len(beeld.splitlines()), h)
                        for regel in beeld.splitlines():
                            self.assertLessEqual(len(regel), b, regel)
                    self.assertTrue(self.ergens(scherm, t["titel"][:30]))
                    for r in regels_van(t):   # met één keer bladeren is alles te zien
                        self.assertTrue(self.ergens(scherm, r.strip()[:20]), (t["id"], r))

    def test_tip_2_toont_de_tussentitel_die_ze_noemt(self):
        """Tip 2 noemt de tussentitel; de pagina met die titel gaat open (80 × 24)."""
        t = LZ.tekst("l6_plastic")
        q = next(x for x in t["vragen"] if x["id"] == "kwal")

        def reeks(self, leerjaar, gezien=None, rng=None, tekst=None):
            return [self.vraag(t, q, random.Random(0), leerjaar="6")]
        with mock.patch.multiple(type(O), reeks_vragen=reeks, zelf_kiezen=False):
            scherm, _ = self.speel([*naar(O.id, "Enter", niveau=OK), curses.KEY_F1, curses.KEY_F1, ESC, ESC, ESC])
        beeld = next(b for b in scherm.beelden if "Tip 2 van 2" in b)
        self.assertIn("onder de tussentitel ‘Gevaar voor dieren’", beeld.replace("\n", " ").replace("│", " ") or beeld)
        tekstvak = beeld.split("Vraag 1")[0]
        self.assertIn("Gevaar voor dieren", tekstvak)
        self.assertIn("Zeeschildpadden", tekstvak)

    def test_tekstsoorten_in_gemengd_en_teksten_niet(self):
        from leeravontuur.terminal import curriculum as C
        ids = [i for _, _, ids in C.gemengd_themas() for i in ids]
        self.assertIn(TS.id, ids)
        self.assertNotIn(O.id, ids)

    def test_een_tekst_van_het_4de_met_een_gedicht(self):
        t = LZ.tekst("l4_regen")
        v = O.vraag(t, t["vragen"][0], random.Random(0))
        with vaste_reeks("l4_regen"):
            scherm, _ = self.speel([*naar(O.id, "Enter", niveau=OK), curses.KEY_NPAGE, curses.KEY_NPAGE,
                                     curses.KEY_NPAGE, LETTERS[v.model.juist], OK, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "Tik, tik, tik op het raam,"))
        self.assertTrue(self.ergens(scherm, "de eenden zwemmen er zo blij."))


if __name__ == "__main__":
    unittest.main()
