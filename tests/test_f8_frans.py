"""F8 · 0.73: Frans › Cultuur (weetjes als meerkeuze, het weetje ook na een juist antwoord), Van buiten leren (een
tekst die stap voor stap woorden verliest, ook een eigen tekst van de ouder via Ouders › Eigen inhoud) en Door elkaar
(Gemengd onderaan de domeinen, Heel Frans, Alle woorden)."""

import copy
import curses
import random
from types import SimpleNamespace
import unittest
from unittest import mock

from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
from leeravontuur.kern import leerlijnen
from leeravontuur.kern.frans import cultuur as FC
from leeravontuur.kern.frans import uit_het_hoofd as UH
from leeravontuur.kern.instellingen import Instellingen
from leeravontuur.kern.kaartjes import opties
from leeravontuur.kern.modellen import LETTERS, Tekstje
from leeravontuur.kern.taal import spelling as SP
from leeravontuur.terminal import curriculum as CU

try:
    from .test_ouder import WW, OuderBasis
    from .test_gemengd import geoefend
    from .test_schermen import ESC, OK, Basis, hm, naar
except ImportError:
    from test_gemengd import geoefend
    from test_ouder import WW, OuderBasis
    from test_schermen import ESC, OK, Basis, hm, naar

JAREN = ("4", "5", "6", "m1", "m2")
JACQUES = next(o for o in UH.TEKSTEN if o.tekst_id() == "jacques")
FAMILLE = next(o for o in UH.TEKSTEN if o.tekst_id() == "famille")


def gat(o, woord, stap=1, bij=0):
    """De vraag met dit woord als gat (het bij-de keer dat het voorkomt)."""
    i = [j for j, w in enumerate(UH.woorden(tuple(o.regels()))) if w[3] == woord][bij]
    return o.maak_met({"stap": stap}, random.Random(0), {"onderwerp": o.groep(i)})


def check(o, v, antwoord):
    """(juist?, denkfout): de diagnose komt alleen na een fout antwoord."""
    getal = o.lees_vraag(v, antwoord)
    if o.nakijken(v, getal):
        return True, None
    d = o.diagnose(v, getal)
    return False, (d[0] if d else None)


def platte_tekst(model):
    return ["".join(t for t, _ in regel) for regel in model.regels]


class Schoon(unittest.TestCase):
    def tearDown(self):
        UH.zet_eigen("", [])


# ---- Cultuur ---------------------------------------------------------------------------------------------------------
class TestCultuur(unittest.TestCase):
    def test_de_lijst(self):
        ks = FC.WAAR.alle()
        self.assertGreaterEqual(len(ks), 36)
        self.assertEqual(len({k["id"] for k in ks}), len(ks))
        for k in ks:
            with self.subTest(k["id"]):
                self.assertIn(k["soort"], ("waar", "belgie", "weetje"))
                self.assertIn(k["leerjaar"], (4, 5, 6))
                self.assertLessEqual(len(k["vraag"]), 108)
                self.assertLessEqual(len(k["uitleg"]), 112)
                self.assertNotIn(k["juist"], k["fout"])
                self.assertIn(len(k["fout"]), (2, 3))
                self.assertEqual(len(set(opties(k))), len(opties(k)))
                for code in k["fout"].values():
                    self.assertTrue(code == "" or code in FC.TEKST, code)

    def test_elk_onderwerp_elk_niveau(self):
        for o in FC.ONDERWERPEN:
            for jaar in JAREN:
                with self.subTest(o.id, jaar=jaar):
                    p = o.parameters(jaar)
                    ks = o.kaartjes(p)
                    self.assertTrue(ks)
                    self.assertTrue(all(k["soort"] == o.soort and k["leerjaar"] <= p["max_leerjaar"] for k in ks))
                    for seed in range(20):
                        v = o.maak(jaar, rng=random.Random(seed))
                        self.assertEqual(v.invoer, "meerkeuze")
                        self.assertTrue(o.nakijken(v, o.lees_vraag(v, LETTERS[v.model.juist])))

    def test_het_weetje_ook_na_een_juist_antwoord(self):
        v = FC.BELGIE.vraag(FC.BELGIE.kaartje("septante"), random.Random(0))
        self.assertIn("soixante-dix", FC.BELGIE.bij_juist(v, v.antwoord)[0])
        self.assertEqual(FC.BELGIE.uitleg(v), FC.BELGIE.bij_juist(v, v.antwoord))
        self.assertEqual(FC.BELGIE.diagnose(v, "soixante-dix")[0], "cu_frankrijk")
        self.assertEqual(FC.BELGIE.diagnose(v, "sept cents")[0], "cu_honderd")

    def test_de_leerstof_verklapt_niets(self):
        for o in FC.ONDERWERPEN:
            self.assertFalse(o.leerstof_tijdens_vraag)

    def test_belgisch(self):
        """België eerst: septante en nonante zijn juist, de vorm van Frankrijk is het weetje."""
        ks = {k["id"]: k for k in FC.WAAR.alle()}
        self.assertEqual(ks["septante"]["juist"], "septante")
        self.assertEqual(ks["nonante_neuf"]["juist"], "nonante-neuf")
        self.assertIn("quatre-vingt-dix-neuf", ks["nonante_neuf"]["uitleg"])
        self.assertEqual(ks["drie_talen"]["fout"]["Nederlands, Frans en Vlaams"], "cu_vlaams")


# ---- Van buiten leren --------------------------------------------------------------------------------------------------
class TestVanBuiten(Schoon):
    def test_de_teksten(self):
        self.assertEqual(len(UH.TEKSTEN), 6)
        for o in UH.TEKSTEN:
            with self.subTest(o.id):
                self.assertLessEqual(len(o.regels()), UH.MAX_REGELS)
                self.assertTrue(all(len(r) <= UH.MAX_LENGTE for r in o.regels()))
                self.assertGreaterEqual(len(UH.woorden(tuple(o.regels()))), 15)
                self.assertTrue(leerlijnen.laad(o.id))

    def test_woorden(self):
        ws = [w[3] for w in UH.woorden(("- Bonjour, madame!", "Je voudrais un pain, s'il vous plaît.",
                                        "dormez-vous? Dormez-vous?"))]
        self.assertEqual(ws, ["Bonjour", "madame", "Je", "voudrais", "un", "pain", "s'il", "vous", "plaît",
                              "dormez-vous", "Dormez-vous"])

    def test_stappen(self):
        """Stap 1–3: om de 5, 3, 2 woorden een gat (met het gevraagde erbij); 4: de eerste letters; 5: niets."""
        n = len(UH.woorden(tuple(JACQUES.regels())))
        for stap, elke in ((1, 5), (2, 3), (3, 2)):
            for i in range(n):
                weg = UH.gaten(n, i, stap)
                self.assertIn(i, weg)
                self.assertEqual(len(weg), len(range(i % elke, n, elke)))
        v = gat(JACQUES, "dormez-vous", stap=4)
        tekst = platte_tekst(v.model)
        self.assertEqual(tekst[0], "F____ J______, f____ J______,")
        self.assertEqual(tekst[1], "[d?]? D_____-____?")
        v = gat(JACQUES, "Sonnez", stap=5)
        self.assertEqual(platte_tekst(v.model)[2], "[?] ____ ____,")

    def test_na_het_nakijken_staat_het_woord_er(self):
        v = gat(JACQUES, "matines")
        self.assertIsInstance(v.model_na, Tekstje)
        self.assertIn("[?]", "".join(platte_tekst(v.model)))
        self.assertNotIn("[?]", "".join(platte_tekst(v.model_na)))
        self.assertIn(("matines", "vraag"), [s for r in v.model_na.regels for s in r])
        self.assertEqual(JACQUES.bij_juist(v, "matines"), ["‘Sonnez les matines’"])   # geen komma op het einde

    def test_elke_tekst_elk_niveau(self):
        for o in UH.ONDERWERPEN:
            for jaar in JAREN:
                for seed in range(15):
                    with self.subTest(o.id, jaar=jaar, seed=seed):
                        v = o.maak(jaar, rng=random.Random(seed))
                        self.assertTrue(o.nakijken(v, o.lees_vraag(v, v.antwoord)))
                        self.assertTrue(all(len(r) <= 50 for r in platte_tekst(v.model)))
                        self.assertEqual(sum(s == "vraag" for r in v.model.regels for _, s in r), 1)
                        self.assertTrue(v.data["zin_vraag"])

    def test_nakijken(self):
        v = gat(JACQUES, "dormez-vous")
        self.assertEqual(check(JACQUES, v, "Dormez-vous?"), (True, None))        # hoofdletter en ? mogen
        self.assertEqual(check(JACQUES, v, "sonnez"), (False, "uh_elders"))
        self.assertEqual(check(JACQUES, v, "dormez-vou"), (False, "uh_letter"))
        self.assertEqual(check(JACQUES, v, "xyz"), (False, None))
        v = gat(JACQUES, "Jacques")
        self.assertEqual(check(JACQUES, v, "frère"), (False, "uh_buur"))
        v = gat(FAMILLE, "sœur")
        self.assertEqual(check(FAMILLE, v, "soeur"), (True, None))   # œ staat niet op het klavier
        v = gat(FAMILLE, "très")
        self.assertEqual(check(FAMILLE, v, "tres"), (False, "fr_accent"))
        with mock.patch.object(SP, "ZONDER_TEKENS", True):
            self.assertEqual(check(FAMILLE, v, "tres"), (True, None))

    def test_een_juist_antwoord_heeft_geen_denkfout(self):
        """/code-review: elk juist antwoord werd bewaard met fr_accent (diagnose zonder nakijken)."""
        for woord in ("matines", "dormez-vous", "Jacques"):
            v = gat(JACQUES, woord)
            self.assertIsNone(JACQUES.diagnose(v, JACQUES.lees_vraag(v, woord)))
        v = gat(FAMILLE, "très")
        self.assertIsNone(FAMILLE.diagnose(v, "très"))

    def test_meldingen_op_een_regel(self):
        """Onder een tekst van 8 regels is er één regel voor de melding."""
        for code, tekst in UH.TEKST.items():
            self.assertLessEqual(len(tekst), 54, code)

    def test_herhaling(self):
        v = gat(JACQUES, "matines")
        w = JACQUES.maak_met({"stap": 3}, random.Random(5), JACQUES.herhaal_data(v))
        self.assertEqual(w.antwoord, "matines")
        self.assertEqual(JACQUES.onderwerp_van_sleutel(v.sleutel), v.data["onderwerp"])
        # een bewaard gat dat niet meer bestaat: een ander gat, nooit een fout
        w = JACQUES.maak_met({"stap": 1}, random.Random(5), {"onderwerp": "uh/jacques/999"})
        self.assertTrue(w.antwoord)

    def test_tips_en_spiekbrief(self):
        v = gat(JACQUES, "matines", stap=4)
        self.assertEqual(len(JACQUES.tips(v)), 3)
        self.assertEqual(len(JACQUES.tips(gat(JACQUES, "matines"))), 2)
        brief = [r for r, _ in JACQUES.spiekbrief()]
        self.assertIn("  Frère Jacques, frère Jacques,", brief)
        self.assertFalse(JACQUES.leerstof_tijdens_vraag)


class TestEigenTekst(Schoon):
    def test_zonder_tekst_nooit_een_fout(self):
        UH.zet_eigen("", [])
        v = UH.EIGEN_TEKST.maak("5", rng=random.Random(0))
        self.assertTrue(v.antwoord)

    def test_met_tekst(self):
        UH.zet_eigen("Mon école", ["Mon école est grande.", "", "  Il y a une cour.  "])
        self.assertEqual(UH.EIGEN["regels"], ["Mon école est grande.", "Il y a une cour."])
        v = UH.EIGEN_TEKST.maak("5", rng=random.Random(0))
        self.assertEqual(v.model.titel, "Mon école")
        self.assertTrue(v.data["onderwerp"].startswith("uh/eigen-"))

    def test_een_andere_tekst_een_ander_gat(self):
        UH.zet_eigen("A", ["Un deux trois quatre cinq."])
        v = UH.EIGEN_TEKST.maak("5", rng=random.Random(0))
        UH.zet_eigen("A", ["Lundi mardi mercredi."])
        w = UH.EIGEN_TEKST.maak_met({"stap": 1}, random.Random(0), UH.EIGEN_TEKST.herhaal_data(v))
        self.assertIn(w.antwoord, ("Lundi", "mardi", "mercredi"))

    def test_instellingen_bewaren_wat_kan(self):
        i = Instellingen(eigen_titel=["x"], eigen_tekst="geen lijst").gecontroleerd()
        self.assertEqual((i.eigen_titel, i.eigen_tekst), ("", []))
        i = Instellingen(eigen_titel="T" * 50, eigen_tekst=["a" * 60, 5, "b"] + ["c"] * 10).gecontroleerd()
        self.assertEqual(len(i.eigen_titel), 30)
        self.assertEqual(i.eigen_tekst[0], "a" * 40)
        self.assertEqual(len(i.eigen_tekst), UH.MAX_REGELS)


# ---- de schermen ---------------------------------------------------------------------------------------------------
class TestScherm(Basis, Schoon):
    def speel_vast(self, o, maak, toetsen, **opties):
        v = maak()   # vooraf: maak() gebruikt zelf maak_met
        with mock.patch.object(type(o), "maak_met", side_effect=lambda p, rng, data=None: copy.deepcopy(v)):
            scherm, app = self.speel([*naar(o.id, "Enter", niveau=OK), *toetsen, ESC, ESC, ESC], **opties)
        for b in scherm.beelden:
            for regel in b.splitlines():
                self.assertLessEqual(len(regel), opties.get("breedte", 120), regel)
        return scherm, app.opslag.recente_antwoorden(app.kind.id, o.id, 5)

    def test_cultuur_juist_met_weetje(self):
        o = FC.BELGIE
        maak = lambda: o.vraag(o.kaartje("septante"), random.Random(0))  # noqa: E731
        v = maak()
        scherm, a = self.speel_vast(o, maak, [LETTERS[v.model.juist]])
        self.assertTrue(a[0]["juist"])
        self.assertTrue(self.ergens(scherm, "In Frankrijk zeggen ze"))
        # de Leerstof zou het antwoord verklappen: niet naast de vraag, wel na het antwoord
        self.assertFalse(any("Typ de letter" in b and "Leerstof ├" in b for b in scherm.beelden))
        self.assertTrue(self.ergens(scherm, "Leerstof ├"))

    def test_cultuur_fout_met_denkfout_en_klik(self):
        o = FC.BELGIE
        maak = lambda: o.vraag(o.kaartje("drie_talen"), random.Random(0))  # noqa: E731
        v = maak()
        fout = v.model.opties.index("Nederlands, Frans en Vlaams")
        scherm, a = self.speel_vast(o, maak, [("klik_op", ("optie", fout))])
        self.assertFalse(a[0]["juist"])
        self.assertEqual(a[0]["diagnose"], "cu_vlaams")
        self.assertTrue(self.ergens(scherm, "Vlaams is geen aparte landstaal"))

    def test_van_buiten_tweede_kans(self):
        maak = lambda: gat(JACQUES, "matines")  # noqa: E731
        scherm, a = self.speel_vast(JACQUES, maak, [*"matine", OK, *"matines", OK])
        self.assertTrue(self.ergens(scherm, "Bijna! Eén letter klopt niet."))
        self.assertTrue(self.ergens(scherm, "Sonnez les [?],"))
        self.assertTrue(self.ergens(scherm, "‘Sonnez les matines’"))
        self.assertTrue(a[0]["juist"])
        self.assertIsNone(a[0]["diagnose"])   # het juiste antwoord (de tweede kans) zonder denkfout

    def test_van_buiten_past_op_elke_maat(self):
        maak = lambda: gat(FAMILLE, "chien", stap=4)  # noqa: E731
        for h, w in ((30, 120), (40, 120)):
            with self.subTest(maat=(w, h)):
                scherm, a = self.speel_vast(FAMILLE, maak, [*"chien", OK], hoogte=h, breedte=w)
                self.assertTrue(self.ergens(scherm, "I_ e__ p____ e_ t___ g_____."))
                self.assertTrue(a[0]["juist"])

    def test_van_buiten_in_ascii(self):
        maak = lambda: gat(FAMILLE, "très")  # noqa: E731
        with mock.patch.object(SP, "ZONDER_TEKENS", True):   # zoals scherm.py doet in ASCII
            scherm, a = self.speel_vast(FAMILLE, maak, [*"tres", OK], voorrang={"ascii": True})
        self.assertFalse(self.ergens(scherm, "Klik:"))
        self.assertTrue(a and a[0]["juist"], a)
        self.assertFalse(any(not c.isascii() for b in scherm.beelden[-3:] for c in b))

    def test_eigen_tekst_zonder_tekst(self):
        scherm, _ = self.speel([*naar(UH.EIGEN_TEKST.id, "Enter", niveau=None), ESC, ESC])
        self.assertTrue(self.ergens(scherm, "Er staat nog geen eigen tekst klaar."))

    def test_door_elkaar(self):
        o = self.opslag(("Test", "5"))
        scherm, _ = self.speel([OK, OK, hm("Frans"), "9", "1", OK, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "In Frans heb je nog niets geoefend."))
        kind = o.kinderen()[0]
        geoefend(o, kind.id, FC.WEETJES.id)
        scherm, app = self.speel([OK, OK, hm("Frans"), "9", "1", ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Door elkaar › Heel Frans"))
        self.assertTrue(self.ergens(scherm, "Cultuur · Wist je dat?"))
        self.assertTrue(self.ergens(scherm, "Vraag 1 van 20"))

    def test_heel_frans_in_de_demo(self):
        """/code-review: in de demo alleen de domeinen die open zijn."""
        from leeravontuur.terminal.schermen.gemengd import Gemengd
        gevraagd = []
        for demo in (False, True):
            app = SimpleNamespace(demo=demo, s=None)
            with mock.patch.object(Gemengd, "speel", lambda self, themas_, *a, **k: gevraagd.append(set(themas_))):
                Gemengd(app, []).vak("frans")
        frans = next(v for v in CU.VAKKEN if v.id == "frans")
        self.assertEqual(gevraagd[1], {d.id for d in frans.domeinen if d.demo} & gevraagd[0])
        self.assertLess(len(gevraagd[1]), len(gevraagd[0]))

    def test_alle_woorden_komt_terug_via_verder(self):
        """/code-review: Door elkaar › Alle woorden onthoudt zijn eigen menu-item (niet Woordenschat › Gemengd)."""
        o = self.opslag(("Test", "5"))
        from leeravontuur.kern.frans import woordenschat as W
        geoefend(o, o.kinderen()[0].id, W.WOORDEN[W.THEMAS[0]].id)
        scherm, _ = self.speel([OK, OK, hm("Frans"), "9", "2", ESC, curses.KEY_LEFT, OK, ESC, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Door elkaar › Alle woorden"))
        self.assertTrue(self.ergens(scherm, "alle woorden · 10 vragen"))
        self.assertFalse(self.ergens(scherm, "woordenschat gemengd"))

    def test_gemengd_onderaan_de_domeinen(self):
        frans = next(v for v in CU.VAKKEN if v.id == "frans")
        met = [d.id for d in frans.domeinen if d.onderwerpen[-1].label == "Gemengd"]
        self.assertEqual(met, ["frans.lidwoorden", "frans.werkwoorden", "frans.voornaamwoorden", "frans.zinnen",
                               "frans.lezen", "frans.cultuur"])
        thema = {d.id for v, d, _ in CU.gemengd_themas()}
        self.assertNotIn("frans.uit_het_hoofd", thema)   # een tekst van buiten leren: niet door elkaar
        self.assertNotIn("frans.door_elkaar", thema)


class TestOuder(OuderBasis, Schoon):
    def test_een_tekst_klaarzetten_en_oefenen(self):
        o = self.met_wachtwoord(("Lotte", "5"))
        kind = o.kinderen()[0]
        # Ouders › Eigen inhoud (7) › Lotte › titel › de tekst (geplakt: Enter = een nieuwe regel; een te lange regel
        # loopt door) › F2
        lang = "Ma maîtresse s'appelle madame Dubois et elle est gentille."
        toetsen = [OK, "3", *WW, OK, "7", "1", *"Mon école", OK, *"Mon école est grande.", OK, *lang, OK,
                   curses.KEY_F2, OK, ESC, ESC]
        scherm, _ = self.speel(toetsen, opslag=o)
        inst = o.instellingen_van(kind.id)
        self.assertEqual(inst.eigen_titel, "Mon école")
        self.assertEqual(inst.eigen_tekst, ["Mon école est grande.", "Ma maîtresse s'appelle madame Dubois et",
                                            "elle est gentille."])
        self.assertTrue(self.ergens(scherm, "✔ Bewaard. Lotte vindt de tekst in"))
        # het kind oefent ze
        scherm, app = self.speel([*naar(UH.EIGEN_TEKST.id, "Enter", niveau=OK), ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Van buiten leren › Mijn eigen tekst"))   # de titel: alleen vanaf 30 rijen
        self.assertTrue(self.ergens(scherm, "[?]"))   # de tekst staat er, met het gat dat aan de beurt is
        self.assertTrue(self.ergens(scherm, "Écris le mot qui manque à la place de [?]."))

    def test_backspace_leegmaken_en_terug(self):
        o = self.met_wachtwoord(("Lotte", "5", {"eigen_titel": "Oud", "eigen_tekst": ["Une ligne."]}))
        kind = o.kinderen()[0]
        # Esc in de tekst: niets veranderd
        self.speel([OK, "3", *WW, OK, "7", "1", OK, *"x", ESC, OK, ESC, ESC], opslag=o)
        self.assertEqual(o.instellingen_van(kind.id).eigen_tekst, ["Une ligne."])
        # Backspace in een lege regel gaat terug naar de vorige
        self.speel([OK, "3", *WW, OK, "7", "1", OK, OK, curses.KEY_BACKSPACE, *" deux", curses.KEY_F2, OK, ESC,
                    ESC], opslag=o)
        self.assertEqual(o.instellingen_van(kind.id).eigen_tekst, ["Une ligne. deux"])
        # F3 = leegmaken: dan is er geen eigen tekst meer
        scherm, _ = self.speel([OK, "3", *WW, OK, "7", "1", OK, curses.KEY_F3, curses.KEY_F2, OK, ESC, ESC], opslag=o)
        self.assertEqual(o.instellingen_van(kind.id).eigen_tekst, [])
        self.assertTrue(self.ergens(scherm, "Er staat geen eigen tekst meer klaar voor Lotte."))

    def test_enter_tussen_twee_regels_en_te_veel_regels(self):
        """/code-review: Enter tussen twee regels maakt een nieuwe regel; na de laatste regel valt de rest weg (nooit
        aan een andere regel geplakt)."""
        o = self.met_wachtwoord(("Lotte", "5", {"eigen_titel": "T", "eigen_tekst": ["Un.", "Trois."]}))
        kind = o.kinderen()[0]
        self.speel([OK, "3", *WW, OK, "7", "1", OK, curses.KEY_UP, OK, *"Deux.", curses.KEY_F2, OK, ESC, ESC], opslag=o)
        self.assertEqual(o.instellingen_van(kind.id).eigen_tekst, ["Un.", "Deux.", "Trois."])
        plak = [t for i in range(UH.MAX_REGELS + 2) for t in (*f"r{i}", OK)]
        scherm, _ = self.speel([OK, "3", *WW, OK, "7", "1", OK, curses.KEY_F3, *plak, curses.KEY_F2, OK, ESC, ESC],
                               opslag=o)
        self.assertEqual(o.instellingen_van(kind.id).eigen_tekst, [f"r{i}" for i in range(UH.MAX_REGELS)])
        self.assertTrue(self.ergens(scherm, f"Hoogstens {UH.MAX_REGELS} regels: de rest valt weg."))

    def test_klik_op_een_regel(self):
        o = self.met_wachtwoord(("Lotte", "5", {"eigen_titel": "T", "eigen_tekst": ["Un.", "Deux."]}))
        kind = o.kinderen()[0]
        self.speel([OK, "3", *WW, OK, "7", "1", OK, ("klik_op", ("regel", 0)), *" bis", curses.KEY_F2, OK, ESC,
                    ESC], opslag=o)
        self.assertEqual(o.instellingen_van(kind.id).eigen_tekst, ["Un. bis", "Deux."])


if __name__ == "__main__":
    unittest.main()
