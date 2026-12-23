"""W8 (0.53): getallenrelaties (relatie, spin) bij Plaatswaarde, een getal in woorden typen op Moeilijk, de
Foutenjager bij × en :, grootteorde en aantal schatten (een stippenveld dat verdwijnt) bij Schatten."""
import curses
import random
import unittest
from datetime import timedelta
from decimal import Decimal as D

from leeravontuur.kern import catalogus  # noqa: F401  (registreert alle onderwerpen)
from leeravontuur.kern import klok
from leeravontuur.kern.getalwoorden import in_woorden
from leeravontuur.kern.instellingen import Instellingen
from leeravontuur.kern.modellen import invul_tekst, invul_waarden as invul_tekst_waarden
from leeravontuur.kern.wiskunde import cijferen as C
from leeravontuur.kern.wiskunde import figuren as F
from leeravontuur.kern.wiskunde import getallen as G
from leeravontuur.kern.wiskunde import vraagstukken as VS
from leeravontuur.terminal.invultabel import InvultabelInvoer
from leeravontuur.terminal.keuzes import MeerkeuzeInvoer
from leeravontuur.terminal.nepscherm import NepScherm
from leeravontuur.terminal.scherm import ENTER_TOETS, Scherm, TAB

JAREN = ("3", "4", "5", "6", "m1")
PW = G.PLAATSWAARDE


def vragen(o, soort, jaren=JAREN, zaden=range(40), kaal=False):
    for jaar in jaren:
        p = o.parameters(jaar)
        if p and soort in p.get("kaal" if kaal else "soorten", []):
            for zaad in zaden:
                yield jaar, o.maak(jaar, rng=random.Random(zaad), data={"soort": soort})


class TestRelatie(unittest.TestCase):
    def test_in_elk_leerjaar(self):
        for jaar in JAREN:
            self.assertTrue({"relatie", "spin"} <= set(PW.parameters(jaar)["soorten"]), jaar)

    def test_juist_is_juist_met_uitleg_en_tip(self):
        vormen = set()
        for jaar, v in vragen(PW, "relatie"):
            vormen.add(v.data["vorm"])
            self.assertIn("…", v.tekst)
            self.assertTrue(PW.nakijken(v, v.antwoord), v.tekst)
            self.assertTrue(PW.uitleg(v), v.tekst)
            self.assertTrue(PW.tip(v))
        self.assertEqual(vormen, set(G.relaties.VORMEN))

    def test_de_fout_van_het_werkblad(self):
        """"7 500 is 5 H minder dan …": 7 000 is meer en minder omgedraaid (juist is 8 000)."""
        gezien = 0
        for jaar, v in vragen(PW, "relatie", zaden=range(300)):
            d = v.data
            if d["vorm"] != "plaats_terug":
                continue
            gezien += 1
            t, x = D(d["t"]), D(d["x"])
            self.assertEqual(v.antwoord, x)
            fout = t - (x - t)
            self.assertEqual(PW.diagnose(v, fout)[0], "relatie_omgedraaid", v.tekst)
            self.assertEqual(PW.diagnose(v, x), None)
        self.assertGreater(gezien, 10)

    def test_keer_en_breuk(self):
        for jaar, v in vragen(PW, "relatie", zaden=range(200)):
            d = v.data
            if d["vorm"] == "keer":
                self.assertEqual(PW.diagnose(v, D(d["fout"][0]))[0], "relatie_keer_plus")
            if d["vorm"] == "breuk":
                self.assertEqual(v.invoer, "breuk")
                self.assertEqual(PW.diagnose(v, d["m"])[0], "relatie_breuk_omgekeerd")


class TestSpin(unittest.TestCase):
    def test_elke_rij_geeft_het_getal(self):
        for jaar, v in vragen(PW, "spin"):
            d = v.data
            self.assertEqual(v.invoer, "invultabel")
            self.assertEqual(len(d["rijen"]), 4)
            self.assertTrue(PW.nakijken(v, PW.lees_vraag(v, v.antwoord)), v.tekst)

    def scherm(self, v):
        obj = InvultabelInvoer(v, PW)
        s = Scherm(NepScherm(), Instellingen(), False)
        obj.x0 = 4
        obj.teken(s, 2)
        return obj, s

    def test_met_toetsen_en_klikken(self):
        jaar, v = next(vragen(PW, "spin", jaren=("4",)))
        antwoorden = [str(D(a)).replace(".", ",") for a in v.data["antwoorden"]]
        # toetsen: typen, Tab naar het volgende vakje, Enter
        obj, _ = self.scherm(v)
        uit = None
        for i, a in enumerate(antwoorden):
            for ch in a:
                obj.toets(ord(ch))
            uit = obj.toets(TAB if i < len(antwoorden) - 1 else ENTER_TOETS)
        self.assertIsNotNone(uit)
        self.assertTrue(PW.nakijken(v, uit[1]))
        # ↓ en ↑: rij per rij langs elk vakje, en na het laatste weer naar het eerste (1.34.1)
        obj, _ = self.scherm(v)
        n = len(antwoorden)
        self.assertGreater(n, 2)
        for toets, verwacht in ((curses.KEY_DOWN, [*range(1, n), 0]), (curses.KEY_UP, [*reversed(range(n))])):
            langs = []
            for _ in range(n):
                obj.toets(toets)
                langs.append(obj.cursor)
            self.assertEqual(langs, verwacht)
        # klikken: elk vakje aanklikken (de zone van de cel), dan typen
        obj, _ = self.scherm(v)
        for i in reversed(range(len(antwoorden))):
            obj.toets(("cel", i))
            for ch in antwoorden[i]:
                obj.toets(ord(ch))
        uit = obj.toets(ENTER_TOETS)
        self.assertTrue(PW.nakijken(v, uit[1]))

    def test_omgedraaid_benoemd(self):
        for jaar, v in vragen(PW, "spin", zaden=range(80)):
            d = v.data
            for i, o in enumerate(d["omgedraaid"]):
                if o is None:
                    continue
                cellen = [str(D(a)).replace(".", ",") for a in d["antwoorden"]]
                cellen[i] = str(D(o)).replace(".", ",")
                fout = PW.lees_vraag(v, invul_tekst(cellen))
                if fout is None:
                    continue
                self.assertEqual(PW.diagnose(v, fout)[0], "relatie_omgedraaid", v.tekst)
                return
        self.fail("geen spin met een omgedraaide rij")


class TestGetalwoordTypen(unittest.TestCase):
    def test_alleen_op_moeilijk(self):
        self.assertFalse(PW.parameters("5").get("lezen_typen"))
        self.assertTrue(PW.parameters("6")["lezen_typen"])

    def test_vergevingsgezind(self):
        for jaar, v in vragen(PW, "lezen", jaren=("6", "m1")):
            if v.invoer != "getalwoord":
                continue
            juist = v.antwoord
            self.assertEqual(juist, in_woorden(v.data["n"]) if "n" in v.data else juist)
            for variant in (juist, juist.upper(), juist.replace(" ", "-"), "  " + juist + " "):
                self.assertTrue(PW.nakijken(v, PW.lees_vraag(v, variant)), variant)
            cijfers = str(v.data.get("n", ""))
            if cijfers:
                self.assertEqual(PW.diagnose(v, PW.lees_vraag(v, cijfers))[0], "getalwoord_cijfers")
            return
        self.fail("geen getalwoord-vraag")


class TestFoutenjagerMaalDeel(unittest.TestCase):
    def test_een_regel_is_fout(self):
        for o in (C.VERMENIGVULDIGEN, C.DELEN):
            for jaar in JAREN:
                p = o.parameters(jaar)
                if not p or not p.get("foutenjager"):
                    continue
                for zaad in range(60):
                    v = o.maak_met({**p, "foutenjager": 1}, random.Random(zaad))
                    with self.subTest(o=o.id, jaar=jaar, zaad=zaad):
                        d = v.data
                        self.assertEqual(d["soort"], "foutenjager")
                        self.assertLessEqual(len(d["regels"]), 4)
                        self.assertEqual(v.antwoord, d["regels"][d["k"]])
                        self.assertTrue(o.nakijken(v, o.lees_vraag(v, v.verwacht.split(")")[0])))
                        anders = [r for r in d["regels"] if r != v.antwoord]
                        self.assertEqual(o.diagnose(v, anders[0])[0], "foutenjager_stap")
                        self.assertTrue(o.uitleg(v))
                        self.assertIn("negenproef", o.tip(v).lower())

    def test_niet_in_het_derde_leerjaar(self):
        self.assertFalse((C.VERMENIGVULDIGEN.parameters("3") or {}).get("foutenjager"))


class TestGrootteorde(unittest.TestCase):
    def test_de_lijst(self):
        for g in VS.GROOTTEORDE:
            self.assertEqual(len(g["opties"]), 3, g["vraag"])
            self.assertEqual(len(set(g["opties"])), 3, g["vraag"])
            self.assertIn(g["juist"], (0, 1, 2))
            self.assertTrue(g["vraag"].endswith("?") and g["uitleg"])

    def test_per_leerjaar(self):
        for jaar, v in vragen(VS.SCHATTEN, "grootte", kaal=True):
            g = VS.GROOTTEORDE[int(v.sleutel.rsplit(":", 1)[1])]
            self.assertLessEqual(g["vanaf"], VS.SCHATTEN.parameters(jaar)["grootte_jaar"])
            self.assertTrue(VS.SCHATTEN.nakijken(v, v.antwoord))
            fout = next(o for o in v.model.opties if o != v.antwoord)
            self.assertEqual(VS.SCHATTEN.diagnose(v, fout)[0], "vs_grootte")
            self.assertEqual(VS.SCHATTEN.uitleg(v), [g["uitleg"]])


class TestAantalSchatten(unittest.TestCase):
    def tearDown(self):
        klok.zet(None)

    def test_de_opties(self):
        for jaar, v in vragen(VS.SCHATTEN, "aantal", kaal=True):
            n = v.data["n"]
            self.assertEqual(len(v.model.stippen), n)
            self.assertEqual(len(set(v.model.stippen)), n)
            waarden = [int(o.split()[-1]) for o in v.model.opties]
            self.assertEqual(waarden, sorted(waarden))
            self.assertEqual(len(set(waarden)), 3)
            self.assertEqual(v.antwoord, v.model.opties[1])
            self.assertLessEqual(abs(waarden[1] - n), 5)  # de juiste is de dichtste ronde schatting
            self.assertEqual(VS.SCHATTEN.diagnose(v, v.model.opties[2])[0], "vs_aantal")
        self.assertNotIn("aantal", VS.SCHATTEN.parameters("m1")["kaal"])

    def test_de_stippen_verdwijnen(self):
        jaar, v = next(vragen(VS.SCHATTEN, "aantal", jaren=("5",), kaal=True))
        begin = klok.nu()
        klok.zet(begin)
        obj = MeerkeuzeInvoer(v, VS.SCHATTEN)
        s = Scherm(NepScherm(), Instellingen(), False)
        obj.teken(s, 2)
        self.assertIn("•", s.win.tekst())
        self.assertEqual(obj.wacht_ms(), 250)  # opnieuw tekenen zolang de stippen er zijn
        hoog = obj.hoogte()
        klok.zet(begin + timedelta(seconds=VS.STIP_ZICHTBAAR))
        s = Scherm(NepScherm(), Instellingen(), False)
        obj.teken(s, 2)
        self.assertNotIn("•", s.win.tekst())
        self.assertIn("de stippen zijn weg", s.win.tekst())
        self.assertEqual(obj.hoogte(), hoog)  # de opties verspringen niet
        self.assertIsNone(obj.wacht_ms())
        # na het nakijken zijn ze weer te zien
        self.assertTrue(any("•" in r[0] for r in obj.regels(uitslag=True)))

    def test_in_het_oefenscherm_verdwijnen_ze_zonder_toets(self):
        """De vraag-lus wacht kort en tekent opnieuw: zonder een toets verdwijnen de stippen."""
        from unittest import mock
        import test_oefenscherm as T
        from test_schermen import naar
        from leeravontuur.terminal.oefenaar import Oefenaar
        jaar, v = next(vragen(VS.SCHATTEN, "aantal", jaren=("5",), kaal=True))
        begin = klok.nu()
        klok.zet(begin)
        t = T.TestScherm("test_leerstof_over_de_hele_breedte_klad_stopt_erboven")
        t.setUp()
        self.addCleanup(t.tearDown)
        echt = Scherm.toets

        def toets(self_, wacht_ms=None):
            if wacht_ms:  # de tijd loopt door terwijl het kind kijkt
                klok.zet(klok.nu() + timedelta(seconds=1))
            return echt(self_, wacht_ms)
        with mock.patch.object(Oefenaar, "nieuwe_vragen", lambda self, o_, j: [(VS.SCHATTEN, v)]), \
                mock.patch.object(Scherm, "toets", toets):
            sc, _ = t.speel([*naar(VS.SCHATTEN, "Enter"), ("wacht",), ("wacht",), ("wacht",), ("wacht",), "b"])
        vraag = [b for b in sc.beelden if "Vraag 1 van 1" in b]
        self.assertIn("•", vraag[0])
        self.assertTrue(any("de stippen zijn weg" in b for b in vraag))


class TestTekeningTip(unittest.TestCase):
    """De heuristiek als tip bij Vraagstukken (0.53): "Een tekening helpt hier" bij de structuren waar dat klopt."""

    def test_bij_de_juiste_structuren(self):
        o = VS.VRAAGSTUKKEN
        gezien = set()
        for jaar in JAREN:
            for zaad in range(60):
                v = o.maak(jaar, rng=random.Random(zaad))
                s, tip = v.data["structuur"], VS.tip(v.model, 2, [], set())
                if s in VS.ZINNEN["tekening"]:
                    gezien.add(s)
                    self.assertIn("Een tekening helpt hier: teken", tip)
                else:
                    self.assertNotIn("tekening", tip)
                self.assertNotIn("(in klok)", tip)
                self.assertNotIn("(in duur)", tip)
        self.assertGreaterEqual(len(gezien), 6)
        self.assertLessEqual(set(VS.ZINNEN["tekening"]), set(VS.STRUCTUREN))


class TestAanzichtVanRechts(unittest.TestCase):
    def test_vanaf_het_vijfde_leerjaar(self):
        self.assertNotIn("aanzicht_rechts", F.FIGUREN.parameters("4")["soorten"])
        self.assertIn("aanzicht_rechts", F.FIGUREN.parameters("5")["soorten"])

    def test_de_hoogste_per_rij(self):
        for jaar, v in vragen(F.FIGUREN, "aanzicht_rechts", jaren=("5", "6", "m1")):
            g = v.data["getallen"]
            self.assertEqual(v.model.lege(), [(r, len(g[0])) for r in range(len(g))])  # de kolom rechts
            self.assertEqual(v.antwoord, invul_tekst(str(max(rij)) for rij in g))
            self.assertTrue(F.FIGUREN.nakijken(v, F.FIGUREN.lees_vraag(v, v.antwoord)))
            opgeteld = F.FIGUREN.lees_vraag(v, invul_tekst(str(sum(rij)) for rij in g))
            self.assertEqual(F.FIGUREN.diagnose(v, opgeteld)[0], "aanzicht_opgeteld")
            rechts = F.FIGUREN.lees_vraag(v, invul_tekst(str(rij[-1]) for rij in g))
            self.assertEqual(F.FIGUREN.diagnose(v, rechts)[0], "aanzicht_voorste_rij")
            self.assertEqual(len(F.FIGUREN.uitleg(v)), 1)
            self.assertLessEqual(len(F.FIGUREN.uitleg(v)[0]), 52)   # #133: één regel in "Wat ging er mis?" (80×24)

    def test_vinkjes_naast_elk_vakje(self):
        jaar, v = next(vragen(F.FIGUREN, "aanzicht_rechts", jaren=("5",)))
        obj = InvultabelInvoer(v, F.FIGUREN)
        self.assertTrue(obj.naast())
        for i, a in enumerate(invul_tekst_waarden(v.antwoord)):
            obj.toets(("cel", i))
            for ch in a:
                obj.toets(ord(ch))
        s = Scherm(NepScherm(), Instellingen(), False)
        obj.x0 = 4
        obj.teken(s, 2, uitslag=True)
        rijen = s.win.tekst().splitlines()
        n = len(v.data["getallen"])
        for r in range(n):
            self.assertIn("✔", rijen[3 + 2 * r])
        self.assertNotIn("✔", rijen[3 + 2 * n])


if __name__ == "__main__":
    unittest.main()
