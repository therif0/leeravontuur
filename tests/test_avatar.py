import itertools
import re
import unittest
from decimal import Decimal
from unittest import mock

from leeravontuur.kern import avatar as A
from leeravontuur.kern import punten as P
from leeravontuur.kern.opslag import Opslag
from leeravontuur.kern.sessie import Sessie
from leeravontuur.kern.wiskunde import eenheden as E

try:
    from .test_schermen import ESC, OK, Basis, hm, naar
except ImportError:
    from test_schermen import ESC, OK, Basis, hm, naar

KLEUR = re.compile(r"#[0-9a-f]{6}")


class TestAvatar(unittest.TestCase):
    def test_alle_onderdelen_en_laagcombinaties(self):
        d = A.onderdelen()
        configs = []
        lagen = {"vorm": "vormen", "kleur": "kleuren", "ogen": "ogen", "oren": "oren",
                 "haar": "haar", "hoed": "hoed", "accessoire": "accessoire"}
        for laag, groep in lagen.items():
            configs.extend({**A.STANDAARD, laag: sleutel} for sleutel in d[groep])
        configs.extend({**A.STANDAARD, "haar": haar, "hoed": hoed}
                       for haar, hoed in itertools.product([None, *d["haar"]], [None, *d["hoed"]]))
        configs.extend({**A.STANDAARD, "ogen": ogen, "oren": oren}
                       for ogen, oren in itertools.product(d["ogen"], d["oren"]))
        configs.extend({**A.STANDAARD, "vorm": vorm, "gezicht": gezicht, "kleding": kleding, "hand": hand,
                        "aura": aura}
                       for vorm, gezicht, kleding, hand, aura in itertools.product(
                           d["vormen"], [None, *d["gezicht"]], [None, *d["kleding"]], [None, *d["hand"]],
                           [None, *d["aura"]]))
        for config in configs:
            raster = A.teken(config)
            self.assertEqual(len(raster), 16)
            for rij in raster:
                self.assertEqual(len(rij), 16)
                for k in rij:
                    self.assertTrue(k is None or KLEUR.fullmatch(k), k)

    def test_nieuwe_patronen_vallen_binnen_het_raster(self):
        d = A.onderdelen()
        for groep in ("gezicht", "kleding", "hand", "aura"):
            for sleutel, item in d[groep].items():
                self.assertLessEqual(len(item["pixels"]), A.GROOTTE, f"{groep}.{sleutel}")
                for rij in item["pixels"]:
                    self.assertLessEqual(len(rij), A.GROOTTE, f"{groep}.{sleutel}: {rij}")

    def test_een_achtergrond_vult_alles_en_een_huisdier_past_in_de_hoek(self):
        d = A.onderdelen()
        for sleutel, item in d["achtergrond"].items():
            self.assertEqual([len(rij) for rij in item["pixels"]], [A.GROOTTE] * A.GROOTTE, sleutel)
            self.assertFalse(any(k is None for rij in A.teken({"achtergrond": sleutel}) for k in rij), sleutel)
        zonder = A.teken({})
        for sleutel, item in d["huisdier"].items():
            self.assertLessEqual(len(item["pixels"]), 6, sleutel)    # onder de ogen
            self.assertEqual({len(rij) for rij in item["pixels"]}, {5}, sleutel)    # naast de mond
            met = A.teken({"huisdier": sleutel})
            anders = {x for y in range(A.GROOTTE) for x in range(A.GROOTTE) if met[y][x] != zonder[y][x]}
            self.assertTrue(anders and max(anders) < 5, sleutel)
        for laag in ("achtergrond", "huisdier"):
            for sleutel, item in d[laag].items():
                self.assertEqual(set("".join(item["pixels"])) - {"."}, set(item["palet"]), sleutel)

    def test_zeldzame_en_combineerbare_lagen_samen(self):
        config = {**A.STANDAARD, "hoed": "komeetkroon", "accessoire": "bril", "gezicht": "sterrenbeeld",
                  "kleding": "sjaal", "hand": "boek", "aura": "aurora", "achtergrond": "ruimte", "huisdier": "draak"}
        for uitdrukking in A.onderdelen()["uitdrukkingen"]:
            raster = A.teken(config, uitdrukking)
            self.assertEqual((len(raster), {len(rij) for rij in raster}), (16, {16}))

    def test_haar_en_hoeden_vullen_de_breedte(self):
        d = A.onderdelen()
        for groep in ("haar", "hoed"):
            for sleutel, item in d[groep].items():
                for rij in item["pixels"]:
                    self.assertEqual(len(rij), A.GROOTTE, f"{groep}.{sleutel}: {rij}")

    def test_gezicht_op_het_lijf(self):
        """Ogen, neus en mond moeten bij elke vorm op het lijf staan (de ankers kloppen)."""
        d = A.onderdelen()
        for vorm, v in d["vormen"].items():
            lijf = {(y, x) for y, rij in enumerate(v["pixels"]) for x, ch in enumerate(rij) if ch != "."}
            a = v["ankers"]
            stukken = [(d["ogen"]["gewoon"]["pixels"], a["ogen"][0], a["ogen"][1]),
                       (d["ogen"]["gewoon"]["pixels"], a["ogen"][0], a["ogen"][2]),
                       (d["neus"], *a["neus"])]
            stukken += [(u["mond"], *a["mond"]) for u in d["uitdrukkingen"].values()]
            for patroon, y, x in stukken:
                for dy, rij in enumerate(patroon):
                    for dx, ch in enumerate(rij):
                        if ch != ".":
                            self.assertIn((y + dy, x + dx), lijf, f"{vorm}: pixel naast het lijf")

    def test_uitdrukkingen_verschillen(self):
        beelden = {u: A.teken({}, u) for u in A.onderdelen()["uitdrukkingen"]}
        self.assertNotEqual(beelden["blij"], beelden["oeps"])
        self.assertNotEqual(beelden["normaal"], beelden["trots"])
        for u in beelden:
            self.assertIn(u, A.TEKSTGEZICHT)

    def test_elk_ontwerp_heeft_een_klein_figuurtje(self):
        kaal = A.teken_klein({"vorm": "rond", "kleur": "groen"})
        self.assertEqual((len(kaal), {len(rij) for rij in kaal}), (A.KLEIN_H, {A.KLEIN_B}))
        for vorm in A.opties("vorm"):
            for laag in A.LAGEN:
                for sleutel in A.opties(laag):
                    beeld = A.teken_klein({"kleur": "groen", "vorm": vorm, laag: sleutel})
                    self.assertTrue(all(k is None or KLEUR.fullmatch(k) for rij in beeld for k in rij), (laag, sleutel))
        for laag in ("haar", "hoed", "accessoire", "gezicht", "kleding", "hand", "aura", "huisdier"):
            beelden = [A.teken_klein({"vorm": "rond", "kleur": "groen", laag: s}) for s in A.opties(laag)]
            for i, beeld in enumerate(beelden):
                self.assertNotEqual(beeld, kaal, laag)
                self.assertNotIn(beeld, beelden[:i], laag)

    def test_haar_onder_een_dichte_hoed(self):
        met = A.teken({"haar": "krullen", "hoed": "pet"})
        self.assertEqual(met[0], A.teken({"hoed": "pet"})[0])  # geen krullen boven de pet
        self.assertNotEqual(met, A.teken({"hoed": "pet"}))      # wel ernaast

    def test_geldig(self):
        c = A.geldig({"vorm": "bestaat-niet", "kleur": "rood", "hoed": "kroon"})
        self.assertEqual((c["vorm"], c["kleur"], c["hoed"]), ("vierkant", "rood", "kroon"))
        self.assertEqual(A.geldig(None), A.STANDAARD)

    def test_reactie(self):
        self.assertEqual(A.reactie(True, 5)[0], "trots")
        self.assertEqual(A.reactie(True, 2)[0], "blij")
        self.assertIn("kolommen", A.reactie(False, diagnose="factor_10")[1])
        self.assertEqual(A.reactie(False)[0], "aanmoedigend")


class TestPunten(unittest.TestCase):
    def test_regels(self):
        self.assertEqual(P.voor_antwoord(True, "5", "5", "reeks", False)[0], 10)
        self.assertEqual(P.voor_antwoord(True, "5", "4", "reeks", False)[0], 5)
        self.assertEqual(P.voor_antwoord(True, "5", "m1", "reeks", False)[0], 20)
        self.assertEqual(P.voor_antwoord(True, "5", "6", "fouten_opnieuw", False)[0], 7)
        self.assertEqual(P.voor_antwoord(True, "5", "5", "reeks", True)[0], 0)  # al eens juist
        self.assertEqual(P.voor_antwoord(False, "5", "5", "reeks", False)[0], 0)
        self.assertEqual(P.voor_antwoord(True, "5", "5", "tabel", False, {"cijfers_ok": True, "komma_ok": True})[0],
                         15)

    def test_sessie_en_op_rij(self):
        o = Opslag()
        kind = o.nieuw_kind("Test", "5")
        with Sessie(o, kind.id, "reeks", "x", "5", eigen_leerjaar="5") as ses:
            for i in range(5):
                ses.antwoord(f"k{i}", "v", "g", True)
            self.assertEqual(ses.laatste_punten, 20)  # 10 + bonus 5 op rij
            ses.antwoord("k0", "v", "g", True)       # al eens juist: niets
            self.assertEqual(ses.laatste_punten, 0)
        self.assertEqual(o.punten_saldo(kind.id), 60)
        self.assertIn("5 juist op rij", [p["reden"] for p in o.punten_log(kind.id)])


class TestSchermen(Basis):
    def test_perfecte_reeks_met_punten(self):
        o = self.opslag(("Test", "5"))
        vragen = [E.Omzetting(E.LENGTE, "m", "cm", Decimal(i)) for i in range(1, 11)]
        antwoorden = []
        for i in range(1, 11):
            antwoorden += [*str(i * 100), OK, OK]
        with mock.patch.object(E, "maak_vraag", side_effect=vragen):
            scherm, app = self.speel([*naar("wiskunde.meten.lengte", "Enter"), *antwoorden,
                                      ESC, ESC, ESC, ESC, ESC], opslag=o)
        # 10 x 10 + 2 x 10 (5 en 10 op rij) + 20 (geen fout)
        self.assertEqual(o.punten_saldo(app.kind.id), 145)  # 10 × 10, 2 × 10, 20 en 5 in één keer
        self.assertTrue(self.ergens(scherm, "Je verdiende 145 punten"))
        self.assertTrue(self.ergens(scherm, "+10 · in de pot: 10"))
        self.assertTrue(self.ergens(scherm, "[^o^]"))  # trots na 5 op rij (tekstgezicht zonder kleuren)

    def test_mijn_avatar(self):
        scherm, _ = self.speel([OK, OK, hm("Mijn avatar"), curses_rechts(), ESC, ESC])
        self.assertTrue(self.ergens(scherm, "[W] naar de winkel"))
        self.assertTrue(self.ergens(scherm, "punten"))
        self.assertTrue(self.ergens(scherm, "Gezichtje: blij"))
        self.assertTrue(self.ergens(scherm, "Gezichtje: trots"))

    def test_avatar_uit(self):
        o = self.opslag(("Test", "5", {"avatar": False}))
        scherm, _ = self.speel([OK, OK, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Wat wil je doen?"))
        self.assertFalse(self.ergens(scherm, "★ 0 punten"))


def curses_rechts():
    import curses
    return curses.KEY_RIGHT


if __name__ == "__main__":
    unittest.main()
