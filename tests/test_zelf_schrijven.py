"""Zelf schrijven (Taal › Begrijpend lezen, 1.23): opdrachten, het blad, bewaren, inleveren en lezen door ouder/leraar."""
import curses
import random
import unittest

from leeravontuur.kern.punten import BONUS_TEKST
from leeravontuur.kern.taal import zelf_schrijven as ZS

try:
    from .test_schermen import ESC, OK, Basis, naar as naar_onderwerp
except ImportError:
    from test_schermen import ESC, OK, Basis, naar as naar_onderwerp

F2, TERUG = curses.KEY_F2, ("kruimel", 0)


class TestOpdrachten(unittest.TestCase):
    def test_elke_opdracht_is_volledig(self):
        alle = ZS.opdrachten()
        self.assertEqual(len({o["id"] for o in alle}), len(alle))
        for o in alle:
            self.assertRegex(o["id"], r"^[a-z]+$")
            self.assertTrue(o["titel"] and o["soort"] and 20 <= o["woorden"] <= 200, o["id"])
            self.assertEqual(len(o["denk_aan"]), 3, o["id"])
            self.assertLess(len(o["titel"]), 40, o["id"])
            for zin in (o["opdracht"], *o["denk_aan"]):
                self.assertRegex(zin, r"^[A-Z\"].*[.?!…)]$", o["id"])
            self.assertTrue(all(len(d) <= 90 for d in o["denk_aan"]), o["id"])

    def test_acht_per_leerjaar_en_niemand_zonder(self):
        for jaar in ("3", "4", "5", "6", "m1", "m2"):
            self.assertEqual(len(ZS.voor(jaar)), 8, jaar)
        self.assertEqual(ZS.voor("3"), ZS.voor("4"))
        self.assertEqual(ZS.voor("m2"), ZS.voor("6"))


class TestSchrijfveld(unittest.TestCase):
    def test_regels_breken_op_een_spatie_en_verliezen_niets(self):
        v = ZS.Schrijfveld("een twee drie vier\n\nvijf")
        stukken = [v.tekst[b:e] for b, e in v.regels(10)]
        self.assertEqual(stukken, ["een twee ", "drie vier", "", "vijf"])
        self.assertEqual([len(v.tekst[b:e]) <= 10 for b, e in ZS.Schrijfveld("x" * 25).regels(10)], [True] * 3)

    def test_typen_wissen_en_bewegen(self):
        v = ZS.Schrijfveld("abc")
        v.opzij(-1)
        v.typ("X")
        self.assertEqual((v.tekst, v.plek), ("abXc", 3))
        v.wis()
        v.wis_na()
        self.assertEqual(v.tekst, "ab")
        v.opzij(99)
        self.assertEqual(v.plek, 2)
        v = ZS.Schrijfveld("lange regel\nab\nlange regel")
        v.verticaal(-1, 40)
        self.assertEqual(v.waar(40), (1, 2))
        v.verticaal(-1, 40)
        self.assertEqual(v.waar(40), (0, 11), "na een korte regel terug in dezelfde kolom")
        v.naar_rand(40, False)
        self.assertEqual(v.waar(40), (0, 0))

    def test_door_elkaar_blijft_de_cursor_altijd_in_de_tekst(self):
        for zaad in range(30):
            rng, v = random.Random(zaad), ZS.Schrijfveld(langst=300)
            for _ in range(400):
                breed = rng.choice((7, 12, 30))
                rng.choice((lambda: v.typ(rng.choice("ab  \n")), lambda: v.typ("woord"), v.wis, v.wis_na,
                            lambda: v.opzij(rng.choice((-1, 1))), lambda: v.verticaal(rng.choice((-3, -1, 1, 3)), breed),
                            lambda: v.klik(rng.randrange(20), breed), lambda: v.naar_rand(breed, rng.random() < 0.5)))()
                rij, kolom = v.waar(breed)
                regels = v.regels(breed)
                self.assertTrue(0 <= v.plek <= len(v.tekst) <= 300)
                self.assertTrue(0 <= rij < len(regels) and 0 <= kolom <= breed + 1, (zaad, rij, kolom))
                self.assertEqual("".join(v.tekst[b:e] for b, e in regels), v.tekst.replace("\n", ""))
                self.assertTrue(all(len(v.tekst[b:e].rstrip(" ")) <= breed for b, e in regels))

    def test_langste_tekst(self):
        v = ZS.Schrijfveld("a" * 10, langst=10)
        v.typ("b")
        self.assertEqual(v.tekst, "a" * 10)


class TestScherm(Basis):
    def setUp(self):
        super().setUp()
        self.o = self.opslag(("Test", "5"))
        self.kind = self.o.kinderen()[0].id
        self.eerste = ZS.voor("5")[0]

    def naar(self, *toetsen):
        return [*naar_onderwerp("taal.lezen.schrijven", "Enter", niveau=None), *toetsen]

    def laad(self):
        return ZS.laad(self.o, self.kind, self.eerste["id"])

    def test_schrijven_stoppen_en_verder(self):
        self.speel(self.naar(OK, *"Het was nacht", OK, "é", ESC), opslag=self.o)
        self.assertEqual(self.laad().tekst, "Het was nacht\né")
        scherm, _ = self.speel(self.naar(OK, "!", ESC), opslag=self.o)
        self.assertEqual(self.laad().tekst, "Het was nacht\né!")
        self.assertTrue(self.ergens(scherm, "4 woorden, nog bezig"))

    def test_de_broodkruimel_en_een_afgesloten_venster_verliezen_niets(self):
        self.speel(self.naar(OK, *"abc", TERUG), opslag=self.o)
        self.assertEqual(self.laad().tekst, "abc")
        self.speel(self.naar(OK, *"def"), opslag=self.o)   # het venster gaat dicht terwijl het kind schrijft
        self.assertEqual(self.laad().tekst, "abcdef")

    def test_een_leeg_blad_kan_niet_ingeleverd_worden(self):
        scherm, _ = self.speel(self.naar(OK, F2, OK, ESC), opslag=self.o)
        self.assertTrue(self.ergens(scherm, "Er staat nog niets op je blad."))
        self.assertEqual(self.laad().stand, ZS.BEZIG)

    def test_inleveren_lezen_en_verbeteren(self):
        punten = self.o.punten_saldo(self.kind)
        self.speel(self.naar(OK, *"Een tekst.", F2, " ", OK, OK), opslag=self.o)
        t = self.laad()
        self.assertEqual((t.stand, len(t.gevinkt)), (ZS.INGELEVERD, 1))
        self.assertEqual(self.o.punten_saldo(self.kind), punten, "nog geen punten: eerst lezen")
        self.assertEqual(ZS.nieuw(self.o, [self.kind]), 1)
        self.assertEqual(ZS.lees_na(self.o, self.kind, t, ["Mooi begin!"]), BONUS_TEKST)
        self.assertEqual(self.o.punten_saldo(self.kind), punten + BONUS_TEKST)
        scherm, _ = self.speel(self.naar(OK, "t", "x", ESC), opslag=self.o)
        self.assertTrue(self.ergens(scherm, "kijk wat er bij je tekst staat"))
        self.assertTrue(self.ergens(scherm, "Mooi begin!"))
        t = self.laad()
        self.assertEqual((t.tekst, t.stand, t.gezien), ("Een tekst.x", ZS.BEZIG, True))
        self.assertEqual(ZS.lees_na(self.o, self.kind, t, []), 0, "de punten komen maar één keer")

    def test_alleen_kijken_verandert_niets(self):
        ZS.lees_na(self.o, self.kind, ZS.Tekst(self.eerste["id"], "Tekst."), ["Goed."])
        self.speel(self.naar(OK, "t", ESC), opslag=self.o)
        self.assertEqual(self.laad().stand, ZS.GELEZEN)

    def test_ouder_leest_en_schrijft_iets_bij(self):
        from leeravontuur.terminal.schermen.ouder import Ouderdeel
        from leeravontuur.terminal.app import App
        from leeravontuur.terminal.nepscherm import NepScherm
        ZS.lever_in(self.o, self.kind, ZS.Tekst(self.eerste["id"], "Er was eens."), [])
        scherm = NepScherm(["1", "1", "g", *"Knap", F2, ESC, ESC])
        app = App(scherm, self.o, None, kleuren=False)
        Ouderdeel(app).teksten()
        t = self.laad()
        self.assertEqual((t.stand, t.nota, t.gezien), (ZS.GELEZEN, ["Knap"], False))
        self.assertTrue(self.ergens(scherm, "Er was eens."))

    def ouder(self, *toetsen):
        from leeravontuur.terminal.app import App
        from leeravontuur.terminal.nepscherm import NepScherm
        from leeravontuur.terminal.schermen.ouder import Ouderdeel
        scherm = NepScherm([*toetsen, ESC, ESC])
        Ouderdeel(App(scherm, self.o, None, kleuren=False)).teksten()
        return scherm

    def menu_van_het_kind(self):
        """Het menu Begrijpend lezen, en de leerstof van Taal, zoals het kind ze ziet."""
        start = naar_onderwerp("taal.lezen.teksten", "Enter", niveau=None)[:-1]
        return self.speel([*start, ESC, ESC, ESC], opslag=self.o)[0]

    def test_ouder_zet_het_uit_en_weer_aan(self):
        ZS.lever_in(self.o, self.kind, ZS.Tekst(self.eerste["id"], "Er was eens."), [])
        self.assertTrue(self.ergens(self.menu_van_het_kind(), "Zelf schrijven"))
        self.assertTrue(self.ergens(self.ouder("1", "2"), "uit: je kind ziet het niet"))
        weg = self.menu_van_het_kind()
        self.assertTrue(self.ergens(weg, "Tekst ordenen en verbeteren"))
        self.assertFalse(self.ergens(weg, "Zelf schrijven"))
        self.assertEqual(self.laad().tekst, "Er was eens.", "de tekst zelf blijft bewaard")
        self.ouder("1", "2")
        self.assertTrue(self.ergens(self.menu_van_het_kind(), "Zelf schrijven"))

    def test_uit_voor_alle_kinderen(self):
        tweede = self.o.nieuw_kind("Tweede", "4").id
        self.ouder("3", "2", OK)
        for k in (self.kind, tweede):
            self.assertEqual(self.o.instellingen_van(k).verborgen, [ZS.MENU_ID])
        self.ouder("3", "1", OK)
        self.assertEqual(self.o.instellingen_van(tweede).verborgen, [])

    def test_uit_is_ook_uit_de_leerstof(self):
        from types import SimpleNamespace
        from leeravontuur.kern.instellingen import Instellingen
        from leeravontuur.terminal import curriculum as CU, navigatie
        d = CU.domein_van(CU.zoek(ZS.MENU_ID))
        titels = lambda uit: [b.titel for b in navigatie.brieven_van(SimpleNamespace(basis=Instellingen(verborgen=uit)), d)]
        self.assertIn("Zelf schrijven", titels([]))
        self.assertNotIn("Zelf schrijven", titels([ZS.MENU_ID]))
        self.assertEqual(Instellingen(verborgen="kapot").gecontroleerd().verborgen, [])

    def test_de_lezer_toont_elk_woord_zonder_inspringen(self):
        from leeravontuur.terminal.schermen.schrijven import LEESBREED, tekst_regels
        tekst = "Een lange zin over de zee. " * 30 + "\n\nSlot."
        regels = [r for r, _ in tekst_regels(tekst)]
        self.assertEqual(" ".join(regels).split(), tekst.split())
        self.assertTrue(all(len(r) <= LEESBREED and r == r.strip() for r in regels))
        self.assertIn("", regels, "een alinea blijft een alinea")

    def test_wissen_van_een_kind_wist_de_teksten(self):
        ZS.lever_in(self.o, self.kind, ZS.Tekst("boek", "x"), [])
        self.o.verwijder_kind(self.kind)
        self.assertEqual(self.o.algemeen_met("schrijven:"), [])

    def test_kapotte_gegevens_geven_een_leeg_blad(self):
        for kapot in ("{", "[]", "null", '{"vreemd": 1, "tekst": "ja"}'):
            self.o.zet_algemeen(f"schrijven:{self.kind}:boek", kapot)
            self.assertEqual(ZS.laad(self.o, self.kind, "boek").opdracht, "boek")
        self.assertEqual(ZS.laad(self.o, self.kind, "boek").tekst, "ja")


if __name__ == "__main__":
    unittest.main()
