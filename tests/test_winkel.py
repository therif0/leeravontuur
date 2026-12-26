import curses
import random
import re
import unittest
from datetime import datetime, timedelta
from unittest import mock

from leeravontuur.kern import avatar as A
from leeravontuur.kern import klok
from leeravontuur.kern import winkel as W
from leeravontuur.kern.opslag import Opslag

try:
    from .test_schermen import ESC, OK, Basis, hm
except ImportError:
    from test_schermen import ESC, OK, Basis, hm


class TestCatalogus(unittest.TestCase):
    def test_alles_bestaat(self):
        items = W.catalogus()
        self.assertGreaterEqual(len([i for i in items if i.prijs]), 25)
        for i in items:
            self.assertIn(i.sleutel, A.opties(i.laag), i)
        self.assertEqual(W.zoek("hoed", "kroon").prijs, 300)
        self.assertEqual(W.zoek("hoed", "bloemenkrans").prijs, 333)
        self.assertEqual(W.zoek("hoed", "koptelefoon").prijs, 555)
        self.assertEqual(W.zoek("hoed", "tovenaar").prijs, 777)
        self.assertEqual(W.zoek("hoed", "ruimtehelm").prijs, 1111)
        self.assertEqual(W.zoek("gezicht", "sterrenbeeld").prijs, 2000)
        self.assertEqual(W.zoek("aura", "aurora").prijs, 3000)
        self.assertEqual(W.zoek("hoed", "komeetkroon").prijs, 5000)

    def test_de_winkel_is_groot_genoeg_voor_een_schooljaar(self):
        """Samen ongeveer 60 000 punten (werk/afgewerkt/motivatie.md); geen item kost meer dan de komeetkroon."""
        prijzen = [i.prijs for i in W.catalogus()]
        self.assertGreaterEqual(sum(prijzen), 60_000)
        self.assertEqual(max(prijzen), 5000)

    def test_elke_laag_staat_in_precies_een_categorie_en_in_een_menu_van_10(self):
        lagen = [laag for groep in W.CATEGORIEEN.values() for laag in groep]
        self.assertEqual(sorted(lagen), sorted(W.LAGEN))
        self.assertEqual(sorted(lagen), sorted(A.LAGEN))
        self.assertLessEqual(len(W.CATEGORIEEN), 10)
        self.assertTrue(all(i.prijs == 0 for i in W.catalogus("vorm") if i.sleutel == "vierkant"))


class TestPakje(unittest.TestCase):
    def setUp(self):
        self.addCleanup(klok.zet, None)
        self.nu = datetime(2026, 12, 4, 10, 0).astimezone()
        self.o = Opslag()
        self.kind = self.o.nieuw_kind("Test", "5").id
        self.item = next(i for i in W.catalogus() if i.prijs)

    def oefen(self, n):
        ses = self.o.start_sessie(self.kind, "reeks", "x", "5")
        for i in range(n):
            self.o.bewaar_antwoord(ses, self.kind, "x", "5", "reeks", str(i), "1 + 1", "2", True)

    def test_de_klok_liep_voor_bij_het_kopen(self):
        klok.zet(self.nu + timedelta(days=365))
        W.koop(self.o, self.kind, self.item, 1, False)
        klok.zet(self.nu)
        self.assertEqual(W.lever_pakjes(self.o, self.kind), [])      # vanaf nu telt het
        klok.zet(self.nu + timedelta(minutes=5))
        self.oefen(9)
        self.assertEqual(W.lever_pakjes(self.o, self.kind), [])
        self.oefen(1)
        self.assertEqual(W.lever_pakjes(self.o, self.kind), [self.item])

    def test_een_gewone_aankoop_houdt_haar_tijd(self):
        klok.zet(self.nu)
        W.koop(self.o, self.kind, self.item, 1, False)
        gekocht = self.o.bezit(self.kind)[0]["gekocht"]
        klok.zet(self.nu + timedelta(days=3))
        self.assertEqual(W.onderweg(self.o, self.kind)[0]["gekocht"], gekocht)


class TestChallenge(unittest.TestCase):
    def test_aftrekken_in_het_4de(self):
        rng = random.Random(1)
        for _ in range(50):
            ch = W.challenge(200, 70, "4", rng)
            self.assertEqual((ch.antwoord, ch.betalen), (130, 70))
            self.assertIn("200 − 70", ch.lesje[0])

    def test_korting_vanaf_het_5de(self):
        rng = random.Random(2)
        gezien = set()
        for _ in range(100):
            ch = W.challenge(250, 120, "5", rng)
            self.assertEqual(ch.antwoord, 250 - ch.betalen)
            self.assertLessEqual(ch.betalen, 120)
            if "korting" in ch.vraag:
                gezien.add(ch.betalen)
                self.assertTrue(any("%" in r for r in ch.lesje))
        self.assertTrue(gezien)
        self.assertTrue(gezien <= {108, 96, 90, 60})  # 10, 20, 25 of 50 % van 120

    def test_onregelmatige_ruimtehelmprijs_blijft_hele_punten(self):
        ch = W.challenge(2500, W.zoek("hoed", "ruimtehelm").prijs, "5", random.Random(1))
        self.assertEqual((ch.betalen, ch.antwoord), (1111, 1389))
        self.assertNotIn("korting", ch.vraag)

    def test_zeldzame_prijzen_kunnen_korting_vragen(self):
        for prijs in (2000, 3000, 5000):
            ch = W.challenge(10000, prijs, "6", random.Random(1))
            self.assertEqual(ch.antwoord, 10000 - ch.betalen)
            self.assertLess(ch.betalen, prijs)
            self.assertIn("%", ch.vraag)

    def test_te_duur(self):
        item = W.zoek("hoed", "ruimtehelm")
        self.assertIn("Nog 111 punten sparen: dat is ongeveer 12 juiste antwoorden.", W.te_duur(item, 1000))
        self.assertIn("Nog 1 punt sparen: dat is ongeveer 1 juist antwoord.", W.te_duur(item, 1110))


class TestKopen(unittest.TestCase):
    def setUp(self):
        self.o = Opslag()
        self.kind = self.o.nieuw_kind("Test", "5")
        self.o.punten_bij(self.kind.id, 500, "test")
        self.kroon = W.zoek("hoed", "kroon")

    def juist_antwoorden(self, n, tijd_ms=0):
        s = self.o.start_sessie(self.kind.id, "reeks", "x", "5")
        for i in range(n):
            self.o.bewaar_antwoord(s, self.kind.id, "x", "5", "reeks", f"k{i}", "v", "g", True, tijd_ms=tijd_ms)

    def test_juist_meteen_in_de_kast(self):
        self.assertIsNone(W.koop(self.o, self.kind.id, self.kroon, 300, True))
        self.assertEqual(self.o.punten_saldo(self.kind.id), 200)
        self.assertIn(("hoed", "kroon"), W.in_kast(self.o, self.kind.id))
        self.assertTrue(W.draag(self.o, self.kind.id, "hoed", "kroon"))
        self.assertEqual(A.geldig(self.o.avatar(self.kind.id))["hoed"], "kroon")
        self.assertTrue(W.draag(self.o, self.kind.id, "hoed", None))  # hoed af

    def test_pakje_onderweg(self):
        lev = W.koop(self.o, self.kind.id, self.kroon, 300, False, "pakje")
        self.assertEqual(lev["soort"], "pakje")
        self.assertNotIn(("hoed", "kroon"), W.in_kast(self.o, self.kind.id))
        self.assertFalse(W.draag(self.o, self.kind.id, "hoed", "kroon"))
        self.juist_antwoorden(9)
        self.assertEqual(W.lever_pakjes(self.o, self.kind.id), [])
        self.juist_antwoorden(1)
        self.assertEqual(W.lever_pakjes(self.o, self.kind.id), [self.kroon])
        self.assertIn(("hoed", "kroon"), W.in_kast(self.o, self.kind.id))

    def test_pakje_na_oefentijd(self):
        W.koop(self.o, self.kind.id, self.kroon, 300, False, "tijd")
        self.juist_antwoorden(10, tijd_ms=60_000)  # 10 minuten
        self.assertEqual(W.lever_pakjes(self.o, self.kind.id), [])
        self.juist_antwoorden(5, tijd_ms=60_000)
        self.assertEqual(W.lever_pakjes(self.o, self.kind.id), [self.kroon])

    def test_verzendkosten(self):
        W.koop(self.o, self.kind.id, self.kroon, 300, False, "kosten")
        self.assertEqual(self.o.punten_saldo(self.kind.id), 500 - 300 - W.VERZENDKOSTEN)
        self.assertIn(("hoed", "kroon"), W.in_kast(self.o, self.kind.id))

    def test_combineerbare_lagen_bewaren_in_avatar_en_outfit(self):
        for laag, sleutel in (("gezicht", "sproeten"), ("kleding", "sjaal"), ("hand", "bloem"),
                              ("aura", "aurora")):
            item = W.zoek(laag, sleutel)
            W.koop(self.o, self.kind.id, item, item.prijs, True)
            self.assertTrue(W.draag(self.o, self.kind.id, laag, sleutel))
        config = A.geldig(self.o.avatar(self.kind.id))
        self.assertEqual((config["gezicht"], config["kleding"], config["hand"], config["aura"]),
                         ("sproeten", "sjaal", "bloem", "aurora"))
        self.o.bewaar_outfit(self.kind.id, "Samen", config)
        opgeslagen = self.o.outfits(self.kind.id)[0]["config"]
        self.assertEqual(A.geldig(opgeslagen), config)

    def test_oude_avatarconfig_krijgt_standaard_voor_nieuwe_lagen(self):
        oud = {"vorm": "vierkant", "kleur": "blauw", "ogen": "gewoon", "oren": "rond",
               "haar": None, "hoed": None, "accessoire": None}
        config = A.geldig(oud)
        self.assertEqual((config["gezicht"], config["kleding"], config["hand"], config["aura"]),
                         (None, None, None, None))

class TestWinkelSchermen(Basis):
    def met_punten(self, punten, **opties):
        o = self.opslag(("Test", "5", opties))
        o.punten_bij(o.kinderen()[0].id, punten, "test")
        return o

    def naar_kleuren(self):
        # hoofdmenu → Mijn avatar → [W] winkel → 2 Kleuren → ↓ naar Groen
        return [OK, OK, hm("Mijn avatar"), "w", "2", curses.KEY_DOWN, OK]

    def test_versieringen_zijn_per_soort_te_bekijken(self):
        scherm, _ = self.speel([OK, OK, hm("Mijn avatar"), "w", "7", curses.KEY_DOWN, curses.KEY_DOWN, OK])
        self.assertTrue(self.ergens(scherm, "Sjaal"))

    def test_esc_keert_terug_naar_dezelfde_plaats(self):
        """Haar bekeken, Esc, ↓ en Enter: de hoeden (niet de kleuren). In Versieringen gaat Esc één stap terug."""
        winkel = [OK, OK, hm("Mijn avatar"), "w"]
        scherm, _ = self.speel([*winkel, "5", ESC, curses.KEY_DOWN, OK])
        self.assertTrue(self.ergens(scherm, "Winkel › Hoeden"))
        scherm, _ = self.speel([*winkel, "7", OK, ESC, curses.KEY_DOWN, OK, ESC, ESC, curses.KEY_DOWN, OK])
        paden = [p for p in ("Accessoires", "Gezicht", "Aura's") if self.ergens(scherm, "› " + p)]
        self.assertEqual(paden, ["Accessoires", "Gezicht", "Aura's"])

    def test_lange_namen_volledig_zichtbaar(self):
        """#175: geen naam in het rek wordt afgekapt (Vergrootglas (Speurneus) is de langste)."""
        from leeravontuur.terminal.schermen import winkel as WS
        namen = [it.naam for laag in W.LAGEN for it in W.catalogus(laag)]
        self.assertLessEqual(max(len(n) for n in namen), WS.NAAM)
        scherm, _ = self.speel([OK, OK, hm("Mijn avatar"), "w", "7", OK])   # Versieringen › Accessoires
        self.assertTrue(self.ergens(scherm, "Vergrootglas (Speurneus)"))
        self.assertTrue(self.ergens(scherm, "Potlood achter het oor"))

    def test_aura_heeft_eigen_winkelcategorie(self):
        scherm, _ = self.speel([OK, OK, hm("Mijn avatar"), "w", "8"])
        self.assertTrue(self.ergens(scherm, "Aurora-aura"))
        self.assertTrue(self.ergens(scherm, "3000"))
        self.assertTrue(self.ergens(scherm, "1 item"))       # PDCA 5: Aura's heeft één item
        self.assertFalse(any(re.search(r"\b1 items", b) for b in scherm.beelden))

    def test_kast_toont_alle_nieuwe_lagen(self):
        scherm, _ = self.speel([OK, OK, hm("Mijn avatar"), "k", *([curses.KEY_DOWN] * 10), ESC, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "Gezicht"))
        self.assertTrue(self.ergens(scherm, "Kleding"))
        self.assertTrue(self.ergens(scherm, "Aura"))
        self.assertTrue(self.ergens(scherm, "Achtergrond"))
        self.assertTrue(self.ergens(scherm, "Huisdier"))

    def test_een_huisdier_kopen_aantrekken_en_weer_thuislaten(self):
        o = self.met_punten(1000)
        ch = W.Challenge("Je hebt 1000 punten. Dit kost 800 punten. Hoeveel heb je over?", 200, 800, ["1000 − 800"])
        with mock.patch.object(W, "challenge", return_value=ch):
            scherm, app = self.speel([OK, OK, hm("Winkel"), "0", OK, *"200", OK, "1", ESC, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Huisdieren"))
        self.assertEqual(A.geldig(o.avatar(app.kind.id))["huisdier"], "slak")
        self.assertTrue(W.draag(o, app.kind.id, "huisdier", None))
        self.assertIsNone(A.geldig(o.avatar(app.kind.id))["huisdier"])

    def test_oude_outfit_trekt_nieuwe_lagen_uit(self):
        o = self.met_punten(200)
        kind = o.kinderen()[0]
        oud = {laag: waarde for laag, waarde in A.STANDAARD.items()
               if laag not in ("gezicht", "kleding", "hand", "aura", "achtergrond", "huisdier")}
        o.bewaar_outfit(kind.id, "Oud", oud)
        item = W.zoek("gezicht", "sproeten")
        W.koop(o, kind.id, item, item.prijs, True)
        W.draag(o, kind.id, "gezicht", "sproeten")
        self.speel([OK, OK, hm("Mijn avatar"), "k", "c", "1", ESC, ESC, ESC], opslag=o)
        self.assertIsNone(A.geldig(o.avatar(kind.id))["gezicht"])

    def test_kopen_met_juiste_som(self):
        o = self.met_punten(200)
        ch = W.Challenge("Je hebt 200 punten. Dit kost 30 punten. Hoeveel heb je over?", 170, 30, ["200 − 30"])
        with mock.patch.object(W, "challenge", return_value=ch):
            scherm, app = self.speel([*self.naar_kleuren(), *"170", OK, "1", ESC, ESC, ESC, ESC], opslag=o)
        self.assertEqual(o.punten_saldo(app.kind.id), 170)
        self.assertEqual(A.geldig(o.avatar(app.kind.id))["kleur"], "groen")
        self.assertTrue(self.ergens(scherm, "Goed gerekend!"))

    def test_ben_je_zeker_en_pakje(self):
        o = self.met_punten(200)
        ch = W.Challenge("Hoeveel heb je over?", 170, 30, ["200 − 30 = 170"])
        with mock.patch.object(W, "challenge", return_value=ch):
            scherm, app = self.speel([*self.naar_kleuren(), *"160", OK, *"180", OK, OK, ESC, ESC, ESC,
                                      ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Ben je zeker?"))
        self.assertTrue(self.ergens(scherm, "de koerier is verdwaald"))
        self.assertNotIn(("kleur", "groen"), W.in_kast(o, app.kind.id))
        self.assertEqual(len(W.onderweg(o, app.kind.id)), 1)
        self.assertEqual(o.punten_saldo(app.kind.id), 170)

    def test_te_weinig_punten(self):
        o = self.met_punten(10)
        scherm, app = self.speel(self.naar_kleuren(), opslag=o)       # geen rekenvraag: er valt niets te kopen
        self.assertIn("Dat is nog te duur", scherm.laatste)
        self.assertIn("Nog 20 punten sparen", scherm.laatste)
        self.assertNotIn("Antwoord:", scherm.laatste)
        scherm, app = self.speel([*self.naar_kleuren(), OK], opslag=o)
        self.assertIn("Kies iets om het te passen", scherm.laatste)   # terug in het rek
        self.assertEqual(o.punten_saldo(app.kind.id), 10)

    def test_kast_en_combinatie(self):
        o = self.met_punten(0)
        kind = o.kinderen()[0]
        W.koop(o, kind.id, W.zoek("kleur", "groen"), 0, True)
        # kast: ↓ naar Kleuren, → wisselt naar de volgende kleur in de kast
        scherm, app = self.speel([OK, OK, hm("Mijn avatar"), "k", curses.KEY_DOWN, curses.KEY_RIGHT, "b",
                                  *"School", OK, ESC, ESC, ESC], opslag=o)
        self.assertEqual(A.geldig(o.avatar(kind.id))["kleur"], "groen")
        self.assertEqual([x["naam"] for x in o.outfits(kind.id)], ["School"])


if __name__ == "__main__":
    unittest.main()
