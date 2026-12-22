"""Taal T1 (0.55.0): Werkwoordspelling › Alle tijden. De werkwoordenlijst (hebben of zijn), de vier soorten vragen,
het nakijken, de denkfouten, de uitleg en het scherm."""

import random
import unittest
from unittest import mock

from leeravontuur.kern import catalogus  # noqa: F401
from leeravontuur.kern import leerlijnen
from leeravontuur.kern.taal import alle_tijden as A
from leeravontuur.kern.taal import werkwoorden as WW
try:
    from .test_schermen import ESC, OK, Basis, naar
except ImportError:
    from test_schermen import ESC, OK, Basis, naar

ONDERWERP = "taal.werkwoordspelling.alle_tijden"
O = A.ALLE_TIJDEN


def data(soort="zet", tijd="vtt", inf="fietsen", persoon="hij", o="Noor", rest="in het park"):
    return {"soort": soort, "tijd": tijd, "inf": inf, "o": o, "persoon": persoon, "rest": rest}


class TestLijst(unittest.TestCase):
    def test_elk_werkwoord_heeft_een_hulpwerkwoord(self):
        for w in WW.lijst():
            self.assertIn(w["hulp"], ("hebben", "zijn"), w["inf"])
            for k in ("hulp_beide", "geen_bevel"):
                self.assertIn(w.get(k, False), (True, False), w["inf"])
        zijn = {w["inf"] for w in WW.lijst() if w["hulp"] == "zijn"}
        self.assertTrue({"vallen", "komen", "gaan", "worden", "blijven", "verhuizen"} <= zijn)


class TestVragen(unittest.TestCase):
    def test_per_leerjaar(self):
        for jaar in ("4", "5", "6", "m1"):
            p = leerlijnen.parameters(ONDERWERP, jaar)
            for zaad in range(60):
                v = O.maak(jaar, rng=random.Random(zaad))
                self.assertLessEqual(len(v.tekst), 108, v.tekst)
                self.assertIn(v.data["soort"], p["soorten"])
                juist = v.antwoord if v.invoer == "tekst" else "a" if v.antwoord == v.model.opties[0] else "b" \
                    if v.antwoord == v.model.opties[1] else v.antwoord
                self.assertTrue(O.nakijken(v, O.lees_vraag(v, juist)), v.tekst)
                self.assertEqual(O.onderwerp_van_sleutel(v.sleutel), v.data["onderwerp"])
                self.assertTrue(O.uitleg(v))
                self.assertEqual(len(O.tips(v)), 2)

    def test_welke_tijd(self):
        v = O.maak_met(leerlijnen.parameters(ONDERWERP, "4"), random.Random(1), {"onderwerp": "welke_tijd/vtt"})
        self.assertEqual(len(v.model.opties), 3)  # het 4de leerjaar: nog geen vvt
        self.assertTrue(v.antwoord.startswith("vtt"))
        v = O.maak_met(leerlijnen.parameters(ONDERWERP, "5"), random.Random(1), {"onderwerp": "welke_tijd/vvt"})
        self.assertEqual(v.model.opties, list(A.OPTIES[:4]))  # altijd in de volgorde ott, ovt, vtt, vvt
        self.assertTrue(v.antwoord.startswith("vvt"))
        self.assertEqual(O.diagnose(v, A.OPTIES[1])[0], "ws_voltooid")
        self.assertEqual(O.diagnose(v, A.OPTIES[2])[0], "ws_tt_vt_hulp")

    def test_hebben_of_zijn(self):
        p = leerlijnen.parameters(ONDERWERP, "6")
        hulpen = []
        for zaad in range(80):
            v = O.maak_met(p, random.Random(zaad), {"onderwerp": "hulp/vtt"})
            w = WW.ww(v.data["inf"])
            self.assertFalse(w.get("hulp_beide"), w["inf"])
            hulpen.append(w["hulp"])
        self.assertGreater(hulpen.count("zijn"), 20)  # zijn even vaak als hebben
        v = O.maak_met(p, random.Random(3), {"onderwerp": "hulp/vtt"})
        fout = next(o for o in v.model.opties if o != v.antwoord)
        self.assertEqual(O.diagnose(v, fout)[0], "ws_hulpww")

    def test_gebiedende_wijs(self):
        p = leerlijnen.parameters(ONDERWERP, "6")
        for zaad in range(60):
            v = O.maak_met(p, random.Random(zaad), {"onderwerp": "bevel/bevel"})
            w = WW.ww(v.data["inf"])
            self.assertFalse(w.get("geen_bevel") or w.get("o"), w["inf"])
            self.assertEqual(v.antwoord, w["stam"])
            self.assertTrue(v.tekst.startswith("___ "))
        d = data("bevel", "bevel", "werken")
        self.assertEqual(A.diagnose(d, "werkt")[0], "ws_bevel_t")
        self.assertEqual(A.diagnose(d, "werken")[0], "ws_bevel_t")

    def test_zet_nakijken(self):
        d = data()
        self.assertTrue(A.nakijken_zet(d, "heeft gefietst"))
        self.assertTrue(A.nakijken_zet(d, "Heeft  gefietst."))
        self.assertTrue(A.nakijken_zet(d, "gefietst heeft"))  # de volgorde mag ook omgekeerd
        self.assertFalse(A.nakijken_zet(d, "is gefietst"))

    def test_zet_denkfouten(self):
        self.assertEqual(A.diagnose(data(), "had gefietst")[0], "ws_tt_vt_hulp")
        self.assertEqual(A.diagnose(data(), "fietste")[0], "ws_voltooid")
        self.assertEqual(A.diagnose(data(), "heeft gefiets")[0], "ws_vd_vorm")
        self.assertEqual(A.diagnose(data(tijd="vtt", inf="vallen", rest="van de fiets"), "heeft gevallen")[0],
                         "ws_hulpww")
        self.assertEqual(A.diagnose(data(tijd="ovt"), "fietst")[0], "ws_tijd")
        self.assertEqual(A.diagnose(data(tijd="ovt"), "heeft gefietst")[0], "ws_voltooid")
        self.assertEqual(A.diagnose(data(inf="werken"), "heeft gewerkd")[0], "ws_vd_dt")

    def test_uitleg_en_spiekbrief(self):
        self.assertEqual(A.uitleg(data()), ["In de vtt (voltooid tegenwoordige tijd): Noor heeft in het park gefietst."])
        self.assertIn("zijn", A.uitleg(data("hulp", inf="vallen", rest="van de fiets"))[0])
        for tekst, _ in A.SPIEKBRIEF:
            self.assertLessEqual(len(tekst), 78, tekst)
        for code in ("ws_hulpww", "ws_voltooid", "ws_tt_vt_hulp", "ws_bevel_t", "ws_vd_vorm"):
            self.assertIn(code, A.DENKFOUTEN)

    def test_in_het_menu(self):
        from leeravontuur.terminal import curriculum as CU
        self.assertEqual(CU.zoek(ONDERWERP).label, "Alle tijden")


def vaste_vraag(groep):
    echt = O.maak_met

    def maak(p, rng, data=None):
        return echt(p, random.Random(5), {"onderwerp": groep})
    return mock.patch.object(A.AlleTijden, "maak_met", side_effect=maak)


class TestScherm(Basis):
    def test_gebiedende_wijs_typen(self):
        with vaste_vraag("bevel/bevel"):
            v = O.maak_met(leerlijnen.parameters(ONDERWERP, "5"), random.Random(5), {"onderwerp": "bevel/bevel"})
            scherm, app = self.speel([*naar(ONDERWERP, "Enter"), *v.antwoord, OK, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "Typ het werkwoord of de werkwoorden"))
        a = app.opslag.recente_antwoorden(app.kind.id, ONDERWERP, 5)
        self.assertTrue(a and a[0]["juist"])

    def test_een_lang_antwoord_typen(self):
        """De vvt heeft twee werkwoorden (hadden gesprongen): het antwoordvak is breed genoeg (VAK["tekst"])."""
        with vaste_vraag("zet/vvt"):
            v = O.maak_met(leerlijnen.parameters(ONDERWERP, "5"), random.Random(5), {"onderwerp": "zet/vvt"})
            scherm, app = self.speel([*naar(ONDERWERP, "Enter"), *v.antwoord, OK, ESC, ESC])
        self.assertIn(" ", v.antwoord)
        a = app.opslag.recente_antwoorden(app.kind.id, ONDERWERP, 5)
        self.assertTrue(a and a[0]["juist"], v.antwoord)

    def test_elk_antwoord_past_in_het_vak(self):
        from leeravontuur.terminal.werkwijze import VAK
        for jaar in ("4", "5", "6", "m1"):
            for zaad in range(150):
                v = O.maak(jaar, rng=random.Random(zaad))
                if v.invoer == "tekst":
                    self.assertLessEqual(len(v.antwoord), VAK["tekst"], v.antwoord)

    def test_zet_fout_dan_uitleg(self):
        with vaste_vraag("zet/vtt"):
            scherm, _ = self.speel([*naar(ONDERWERP, "Enter"), *"liep", OK, *"liep", OK, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "De vtt heeft twee werkwoorden"))
        self.assertTrue(self.ergens(scherm, "In de vtt"))

    def test_welke_tijd_kiezen(self):
        with vaste_vraag("welke_tijd/ovt"):
            scherm, app = self.speel([*naar(ONDERWERP, "Enter"), "b", OK, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "Welke tijd?"))
        a = app.opslag.recente_antwoorden(app.kind.id, ONDERWERP, 5)
        self.assertTrue(a and a[0]["juist"])
        for b in scherm.beelden:
            for regel in b.splitlines():
                self.assertLessEqual(len(regel), 120, regel)


if __name__ == "__main__":
    unittest.main()
