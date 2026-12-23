"""Taal T1 (0.55.0): Woordsoorten aanduiden. Elk woord heeft een woordsoort, de kern (stappen, nakijken, denkfouten,
tips), de leerlijn, de kleuren en het scherm (stap voor stap, de rest, vrij kleuren, Tab, de muis)."""

import curses
import random
import unittest
from unittest import mock

from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
from leeravontuur.kern import leerlijnen
from leeravontuur.kern.taal import nagekeken as N
from leeravontuur.kern.taal import woordsoorten as W
from leeravontuur.kern.taal import zinnenmachine as M
from leeravontuur.kern.taal.zinnen import WOORDSOORTEN, lees_haakjes
try:
    from .test_schermen import ESC, F1, OK, Basis, naar
except ImportError:
    from test_schermen import ESC, F1, OK, Basis, naar

ONDERWERP = "taal.woordsoorten.aanduiden"
L, R = curses.KEY_LEFT, curses.KEY_RIGHT
SP, TAB = " ", "\t"
OMA = "[bwb Morgen] [pv geeft] [o oma] [mv aan de kinderen] [lv twee appels]."
# Morgen0/bijw geeft1/ww oma2/zn aan3/vz de4/lidw kinderen5/zn twee6/telw appels7/zn
NORMAAL = list(W.SOORTEN[:-1])  # zonder vnw (5de leerjaar)
# Normaal, stap voor stap: zn, lidw, bn (geen), ww, de rest (7 bijw, 6 vz, 5 telw)
OMA_JUIST = [R, R, SP, R, R, R, SP, R, R, SP, OK,  # zn: oma, kinderen, appels
             R, R, R, SP, OK,                      # lidw: de
             OK,                                   # bn: geen
             R, SP, OK,                            # ww: geeft
             "7", "6", "5", OK]                    # de rest: Morgen bijw, aan vz, twee telw


def zin(haakjes):
    return lees_haakjes(haakjes, M.soort_van)


def alle_nagekeken():
    return [*N.zinnen("4"), *N.zinnen("5"), *N.zinnen("6"), *N.twee()]


class TestElkWoordEenSoort(unittest.TestCase):
    def test_de_nagekeken_zinnen(self):
        for z in alle_nagekeken():
            for w in z.woorden:
                if not w.leesteken:
                    self.assertIn(w.soort, WOORDSOORTEN, f"{w.tekst} in ‘{z.tekst}’ heeft geen woordsoort")

    def test_de_zinnenmachine(self):
        rng = random.Random(7)
        for zb in M.ZINSBOUW:
            for _ in range(40):
                z = M.maak(zb, rng, ["tt", "vt"], 12, False)
                for w in z.woorden:
                    if not w.leesteken:
                        self.assertIn(w.soort, WOORDSOORTEN, f"{w.tekst} in ‘{z.tekst}’")
        for zb in M.SAMENGESTELD:
            for _ in range(20):
                z = M.maak_samengesteld(zb, rng, ["tt", "vt"])
                self.assertTrue(all(w.soort in WOORDSOORTEN for w in z.woorden if not w.leesteken), z.tekst)

    def test_de_pv_is_altijd_een_werkwoord(self):
        """‘fietsen’ staat in de woordenlijst als zn (de fietsen), maar als pv is het een ww."""
        z = zin("[o Lotte en haar broer] [pv fietsen] [bwb naar school].")
        self.assertEqual(z.woorden[4].soort, "ww")

    def test_een_woord_met_een_andere_soort_in_deze_zin(self):
        z = next(z for z in alle_nagekeken() if z.tekst.startswith("De bakker staat vroeg op"))
        self.assertEqual(z.woorden[4].soort, "bijw")  # op: bij het werkwoord (opstaan)
        z = next(z for z in alle_nagekeken() if z.tekst.startswith("Dat boek"))
        self.assertEqual(z.woorden[0].soort, "vnw")


class TestKern(unittest.TestCase):
    def setUp(self):
        self.z = zin(OMA)

    def test_stappen(self):
        self.assertEqual(W.stappen(self.z, NORMAAL), ["zn", "lidw", "bn", "ww", W.REST])
        self.assertEqual(W.stappen(zin("[o De oude man] [pv leest] [lv de krant]."), NORMAAL), ["zn", "lidw", "bn", "ww"])
        self.assertEqual(W.verwacht(self.z, W.REST, NORMAAL), {0: "bijw", 3: "vz", 6: "telw"})
        self.assertEqual(W.rest_soorten(NORMAAL), ["telw", "vz", "bijw", "vw"])

    def test_gegeven_als_de_soort_niet_gevraagd_wordt(self):
        vier = ["zn", "lidw", "bn", "ww", "telw", "vz", "vw"]
        self.assertEqual(W.gegeven(self.z, vier), {0: "bijw"})
        self.assertNotIn(0, W.gevraagd(self.z, vier))

    def test_nakijken_een_stap(self):
        self.assertTrue(W.nakijken(self.z, "zn", (2, 5, 7), NORMAAL))
        self.assertFalse(W.nakijken(self.z, "zn", (2, 5), NORMAAL))
        self.assertTrue(W.nakijken(self.z, "bn", (), NORMAAL))  # er is er geen
        self.assertTrue(W.nakijken(self.z, W.REST, {0: "bijw", 3: "vz", 6: "telw"}, NORMAAL))
        self.assertFalse(W.nakijken(self.z, W.REST, {0: "bijw", 3: "vz"}, NORMAAL))

    def test_de_denkfouten(self):
        luid = zin("[o De hond] [pv blafte] [bwb luid].")
        self.assertEqual(W.diagnose(luid, "bn", (3,), NORMAAL)[0], "ws_bn_bijw")
        self.assertEqual(W.diagnose(self.z, W.REST, {0: "bijw", 3: "bijw", 6: "telw"}, NORMAAL)[0], "ws_vz_bijw")
        self.assertEqual(W.diagnose(self.z, W.REST, {0: "bijw", 3: "vz", 6: "vw"}, NORMAAL)[0], "ws_ander")
        self.assertEqual(W.diagnose(self.z, W.REST, {0: "bijw", 3: "vz", 6: "lidw"}, NORMAAL)[0], "ws_telw_lidw")
        self.assertEqual(W.diagnose(self.z, "lidw", (4, 6), NORMAAL)[0], "ws_telw_lidw")
        self.assertEqual(W.diagnose(self.z, "zn", (1, 2, 5, 7), NORMAAL)[0], "ws_zn_ww")
        self.assertEqual(W.diagnose(self.z, "zn", (2, 5), NORMAAL)[0], "ws_vergeten")
        self.assertIn("je vond er 2", W.diagnose(self.z, "zn", (2, 5), NORMAAL)[1])
        hij = zin("[o Hij] [pv leest] [lv een boek].")
        self.assertEqual(W.diagnose(hij, "zn", (0, 4), W.SOORTEN)[0], "ws_vnw")
        self.assertEqual(W.diagnose(self.z, "zn", (0, 2, 5, 7), NORMAAL)[0], "ws_ander")  # Morgen
        for code in ("ws_bn_bijw", "ws_telw_lidw", "ws_vz_bijw", "ws_zn_ww", "ws_vnw", "ws_vergeten", "ws_ander"):
            self.assertIn(code, W.DENKFOUTEN)

    def test_vrij_kleuren(self):
        juist = {p: self.z.woorden[p].soort for p in W.woorden(self.z)}
        self.assertEqual(W.nakijken_vrij(self.z, NORMAAL, juist), ([], None))
        fout, d = W.nakijken_vrij(self.z, NORMAAL, {**juist, 0: "bn"})
        self.assertEqual((fout, d[0]), ([0], "ws_bn_bijw"))
        fout, d = W.nakijken_vrij(self.z, NORMAAL, {})
        self.assertEqual(len(fout), 8)
        self.assertEqual(d[0], "ws_vergeten")

    def test_tips_verraden_het_antwoord_niet(self):
        tips = W.tips(self.z, "zn", NORMAAL)
        self.assertEqual(len(tips), 2)
        self.assertIn("de of het", tips[0])
        self.assertIn("3 zelfstandige naamwoorden", tips[1])
        self.assertNotIn("oma", " ".join(tips))
        self.assertIn("geen", W.tips(self.z, "bn", NORMAAL)[1])

    def test_uitleg(self):
        self.assertEqual(W.uitleg(self.z, "zn", NORMAAL), "De zelfstandige naamwoorden: ‘oma’, ‘kinderen’ en ‘appels’.")
        self.assertEqual(W.uitleg(self.z, "bn", NORMAAL), "Deze zin heeft geen bijvoeglijk naamwoord.")
        self.assertEqual(W.uitleg(self.z, "ww", NORMAAL), "Het werkwoord: ‘geeft’.")
        self.assertEqual(W.uitleg(self.z, W.REST, NORMAAL), "De andere woorden: ‘Morgen’ bijw, ‘aan’ vz, ‘twee’ telw.")
        self.assertEqual(W.samenvatting(zin("[o Tom] [pv lacht].")), "Tom/zn lacht/ww .")

    def test_de_spiekbrief(self):
        from leeravontuur.terminal.thema import ROLLEN
        for tekst, rol in W.SPIEKBRIEF:
            self.assertLessEqual(len(tekst), 78, tekst)
            self.assertTrue(rol in ROLLEN or rol in ("", "accent", "dim"), rol)
        for s in W.SOORTEN:
            self.assertIn(W.SPIEK_KOP[s], [t for t, _ in W.SPIEKBRIEF])


class TestOnderwerp(unittest.TestCase):
    o = W.WOORDSOORTEN_AANDUIDEN

    def test_de_leerlijn(self):
        p = {j: leerlijnen.parameters(ONDERWERP, j) for j in ("4", "5", "6", "m1")}
        self.assertEqual(p["4"]["soorten"], ["zn", "lidw", "bn", "ww", "telw", "vz", "vw"])  # vraag 2: met vz en vw
        self.assertIn("bijw", p["5"]["soorten"])
        self.assertNotIn("vnw", p["5"]["soorten"])
        self.assertEqual(set(p["6"]["soorten"]), set(W.SOORTEN))
        self.assertEqual(set(p["m1"]["soorten"]), set(W.SOORTEN))
        self.assertTrue(p["4"]["stap_voor_stap"] and p["5"]["stap_voor_stap"])
        self.assertFalse(p["6"]["stap_voor_stap"] or p["m1"]["stap_voor_stap"])

    def test_vragen_per_leerjaar(self):
        for jaar in ("3", "4", "5", "6", "m1"):
            p = leerlijnen.parameters(ONDERWERP, jaar)
            for zaad in range(25):
                v = self.o.maak(jaar, rng=random.Random(zaad))
                self.assertEqual(v.invoer, "woordsoorten")
                self.assertLessEqual(len(v.tekst), 108, v.tekst)
                self.assertTrue(all(w.soort in WOORDSOORTEN for w in v.model.woorden if not w.leesteken))
                if jaar in ("4", "5"):  # de machine vindt (bijna) altijd een zin met alleen gevraagde soorten
                    self.assertLessEqual(len(W.gegeven(v.model, p["soorten"])), 1, v.tekst)
                self.assertEqual(self.o.lees_vraag(v, v.verwacht_tekst), "juist")
                self.assertEqual(self.o.onderwerp_van_sleutel(v.sleutel), v.data["zinsbouw"])

    def test_in_het_menu(self):
        from leeravontuur.terminal import curriculum as CU
        ow = CU.zoek(ONDERWERP)
        self.assertEqual(ow.label, "Woordsoorten aanduiden")
        self.assertTrue(ow.spiek)


class TestKleuren(unittest.TestCase):
    def test_elk_thema_heeft_elke_woordsoort(self):
        from leeravontuur.terminal import thema as T
        for naam, palet in T.PALETTEN.items():
            for s in W.SOORTEN:
                self.assertIn(f"w_{s}", palet, naam)
            self.assertLess(len(palet), T._EERSTE, f"{naam}: de kleurparen van de pixels beginnen te vroeg")


class TestMeldingPast(unittest.TestCase):
    def test_elke_melding_past_in_twee_regels(self):
        """Na een fout staat de uitleg in het vak Vraag: hoogstens 2 regels (MELDING_KLEIN_MAX) van 56 tekens (de
        binnenkant van het vak bij 80×24), anders valt het einde weg."""
        import textwrap
        from leeravontuur.terminal import indeling as I
        o = WS_ONDERWERP()
        zinnen = alle_nagekeken() + [o.maak(j, rng=random.Random(z)).model
                                     for j in ("3", "4", "5", "6", "m1") for z in range(15)]
        teksten = set()
        for z in zinnen:
            ps = W.woorden(z)
            for p in ps:
                for als in W.SOORTEN:
                    if als != z.woorden[p].soort and W.denkfout(z, p, als):
                        teksten.add(W.denkfout(z, p, als)[1])
            for stap in W.STAP_SOORTEN:
                v = set(W.verwacht(z, stap, W.SOORTEN))
                for p in ps:
                    d = W.diagnose(z, stap, tuple(sorted(v ^ {p})), W.SOORTEN)
                    if d:
                        teksten.add(d[1])
        for t in teksten:
            self.assertLessEqual(len(textwrap.wrap("✘ " + t, 56)), I.MELDING_KLEIN_MAX, t)


def WS_ONDERWERP():
    return W.WOORDSOORTEN_AANDUIDEN


def vaste_zin(haakjes):
    return mock.patch.object(W.Woordsoorten, "maak_zin", side_effect=lambda *a, **k: zin(haakjes))


class TestScherm(Basis):
    def speel_zin(self, haakjes, toetsen, niveau=OK, **opties):
        with vaste_zin(haakjes):
            return self.speel([*naar(ONDERWERP, "Enter", niveau=niveau), *toetsen], **opties)

    def test_stap_voor_stap_alles_juist(self):
        scherm, app = self.speel_zin(OMA, [*OMA_JUIST, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "Stap 1 van 5: Duid alle zelfstandige naamwoorden aan."))
        self.assertTrue(self.ergens(scherm, "✔ zn: oma, kinderen, appels."))
        self.assertTrue(self.ergens(scherm, "✔ Er is geen bijvoeglijk naamwoord."))
        self.assertTrue(self.ergens(scherm, "Stap 5 van 5: Geef de andere woorden hun woordsoort."))
        self.assertTrue(self.ergens(scherm, "Elk woord juist, meteen!"))
        a = app.opslag.recente_antwoorden(app.kind.id, ONDERWERP, 5)
        self.assertEqual(len(a), 1)
        self.assertTrue(a[0]["juist"])
        for b in scherm.beelden:
            for regel in b.splitlines():
                self.assertLessEqual(len(regel), 120, regel)

    def test_fout_dan_tweede_kans(self):
        # zn: eerst Morgen erbij (fout), dan Morgen weg en de drie zn
        toetsen = [SP, OK, SP, *OMA_JUIST[:10], OK, *OMA_JUIST[11:], ESC, ESC]
        scherm, app = self.speel_zin(OMA, toetsen)
        self.assertTrue(self.ergens(scherm, "‘Morgen’ is hier geen zelfstandig naamwoord."))
        self.assertTrue(self.ergens(scherm, "Juist, met een tweede kans bij: zn."))
        a = app.opslag.recente_antwoorden(app.kind.id, ONDERWERP, 5)[0]
        self.assertIn('"eerste_fout": "zn"', a["extra"])

    def test_twee_keer_fout_dan_de_uitleg(self):
        scherm, _ = self.speel_zin(OMA, [OK, OK, ESC, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "Deze zin heeft 3 zelfstandige naamwoorden"))
        self.assertTrue(self.ergens(scherm, "✘ De zelfstandige naamwoorden: ‘oma’, ‘kinderen’ en ‘appels’."))
        self.assertTrue(self.ergens(scherm, "Stap 2 van 5"))

    def test_tips_en_de_leerstof(self):
        scherm, _ = self.speel_zin(OMA, [F1, F1, F1, ESC, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "Tip 1 van 2"))
        self.assertTrue(self.ergens(scherm, "Kan er de of het voor?"))
        self.assertTrue(self.ergens(scherm, "Deze zin heeft 3 zelfstandige naamwoorden."))
        brief = next(b for b in scherm.beelden if "› Leerstof" in b)
        self.assertIn("ZELFSTANDIG NAAMWOORD (zn)", brief)

    def test_vrij_kleuren_met_tab(self):
        scherm, _ = self.speel_zin(OMA, [TAB, *"74162151", OK, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "Geef elk woord zijn woordsoort."))
        self.assertTrue(self.ergens(scherm, "Elk woord juist, meteen!"))

    def test_vrij_kleuren_fout_dan_tweede_kans(self):
        scherm, _ = self.speel_zin(OMA, [TAB, *"34162151", OK, ESC, ESC])  # Morgen als bn
        self.assertTrue(self.ergens(scherm, "‘Morgen’ zegt hier hoe iets gebeurt, niet hoe een zn is"))
        self.assertTrue(self.ergens(scherm, "dan is het een bijwoord."))  # het einde valt niet weg

    def test_tab_terug_naar_de_stappen(self):
        scherm, _ = self.speel_zin(OMA, [*OMA_JUIST[:11], TAB, TAB, ESC, ESC, ESC])
        vrij = next(i for i, b in enumerate(scherm.beelden) if "Geef elk woord zijn woordsoort." in b)
        self.assertTrue(any("Stap 2 van 5" in b for b in scherm.beelden[vrij:]))

    def test_moeilijk_meteen_vrij_kleuren(self):
        scherm, _ = self.speel_zin(OMA, [ESC, ESC], niveau="3")
        self.assertTrue(self.ergens(scherm, "Geef elk woord zijn woordsoort."))
        self.assertTrue(self.ergens(scherm, "9 vnw"))
        self.assertFalse(self.ergens(scherm, "Stap 1 van"))

    def test_met_de_muis(self):
        klik = [("klik_op", ("woord", p)) for p in (2, 5, 7)]
        scherm, _ = self.speel_zin(OMA, [*klik, OK, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "✔ zn: oma, kinderen, appels."))

    def test_de_rest_met_de_muis(self):
        """In de stap ‘de rest’: een klik op een woordsoort in Stappen = het cijfer; een tweede klik op het woord
        van nu = de volgende soort."""
        toetsen = [*OMA_JUIST[:20], ("klik_op", ("kleur", "bijw")), ("klik_op", ("kleur", "vz")),
                   ("klik_op", ("woord", 6)), OK, ESC, ESC]  # twee: één klik op het woord van nu = telw (de eerste)
        scherm, _ = self.speel_zin(OMA, toetsen)
        self.assertTrue(self.ergens(scherm, "Elk woord juist, meteen!"))

    def test_zonder_kleur_en_eenvoudige_tekens(self):
        scherm, _ = self.speel_zin(OMA, [*OMA_JUIST[:11], ESC, ESC], voorrang={"ascii": True, "thema": "geen-kleur"})
        self.assertTrue(self.ergens(scherm, "zn"))


if __name__ == "__main__":
    unittest.main()
