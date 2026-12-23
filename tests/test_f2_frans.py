"""Frans F2 (0.67): Lidwoorden en naamwoorden (kern/frans/lidwoorden.py: le/la/un/une, du/de la, au/du, petit/petite,
à vélo/en été) en Woordenschat (2) (kern/frans/getallen.py: de getallen tot 100 zoals in België; kern/frans/woordveld.py:
wat hoort er niet bij?). De kaartjes staan in inhoud/frans/ en zijn gemaakt met de woorden van de woordenlijst."""

import curses
import random
import unittest
from unittest import mock

from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
from leeravontuur.kern.frans import getallen as G
from leeravontuur.kern.frans import lidwoorden as L
from leeravontuur.kern.frans import markeerders as M
from leeravontuur.kern.frans import woordenschat as W
from leeravontuur.kern.frans import woordveld as WV
from leeravontuur.kern.kaartjes import juiste, opties, vorm
from leeravontuur.kern.taal import spelling as SP
from leeravontuur.terminal import curriculum as CU
try:
    from .test_schermen import OK, Basis
except ImportError:
    from test_schermen import OK, Basis

MK = M.MARKEERDERS
SPATIE = ord(" ")
JAREN = ("3", "4", "5", "6", "m1")
KAARTJES = L.ONDERWERPEN + (WV.WOORDVELD,)
ALLE = KAARTJES + (G.GETALLEN,)
GESLACHT = {"le": "m", "un": "m", "la": "v", "une": "v"}


def kaartje(o, id_, seed=0):
    return o.vraag(o.kaartje(id_), random.Random(seed))


class TestLijsten(unittest.TestCase):
    def test_elk_kaartje_is_volledig(self):
        for o in KAARTJES:
            ids = [k["id"] for k in o.alle()]
            self.assertEqual(len(ids), len(set(ids)), o.id)
            for k in o.alle():
                with self.subTest(o=o.id, k=k["id"]):
                    self.assertIn(k["leerjaar"], (4, 5, 6))
                    self.assertNotIn(juiste(k)[0], k["fout"])
                    if vorm(k) == "kies":
                        self.assertTrue(2 <= len(opties(k)) <= 4, opties(k))
                        self.assertEqual(len(set(opties(k))), len(opties(k)))
                    for code in k["fout"].values():
                        self.assertTrue(code == "" or code in o.DENKFOUT_TEKST, code)
                    self.assertLessEqual(len(o.tekst(k)), 108, o.tekst(k))

    def test_teksten_zijn_kort_genoeg(self):
        for code, t in {**L.TEKST, **G.TEKST}.items():
            self.assertLessEqual(len(t), 112, code)
        for o in ALLE:
            for regel, _ in o.spiekbrief():
                self.assertLessEqual(len(regel), 56, (o.id, regel))

    def test_het_geslacht_komt_uit_de_woordenlijst(self):
        """Nooit raden: le/un bij een mannelijk woord, la/une bij een vrouwelijk (zoals in woorden.json)."""
        per_id = {w["id"]: w for w in W.lijst()["woorden"]}
        for k in L.LIDWOORD.alle():
            w = per_id[k["id"].split("_", 1)[1]]
            with self.subTest(k=k["id"]):
                self.assertEqual(k["geslacht"].rstrip("+"), w["g"].rstrip("+"))
                if k["juist"] in GESLACHT:
                    self.assertEqual(GESLACHT[k["juist"]], w["g"])
                if k["id"].startswith("b_") and k["juist"] != "les":
                    self.assertEqual(k["juist"], A_lidwoord(w["fr"]))

    def test_de_woorden_bestaan(self):
        per_id = {w["id"]: w for w in W.lijst()["woorden"]}
        for o in (L.DEEL, L.SAMEN, L.BIJVOEGLIJK):
            for k in o.alle():
                self.assertIn(k["woord"], per_id, (o.id, k["id"]))
                self.assertGreaterEqual(k["leerjaar"], per_id[k["woord"]]["leerjaar"], (o.id, k["id"]))

    def test_woordveld_drie_samen_een_apart(self):
        for k in WV.WOORDVELD.alle():
            self.assertEqual(len(k["woorden"]), 3)
            self.assertNotIn(k["juist"], k["woorden"])
            self.assertNotEqual(k["groep"], k["andere_groep"])
            self.assertEqual(len(opties(k)), 4)

    def test_elke_markeerder_of_valkuil_is_gekend(self):
        """#179: elk woord dat op de letter eindigt, is een markeerder of een valkuil (en nooit allebei), en zonder
        de markeerder klopt de vorm ernaast (petite → petit)."""
        for k in MK.alle():
            letter = "e" if k["soort"] == "vrouwelijk" else "s"
            woorden = [t for t, lt in SP.stukken(k["zin"]) if not lt and t.lower().endswith(letter)]
            with self.subTest(k=k["id"]):
                self.assertEqual(sorted(woorden), sorted([*k["juist"], *k["valkuil"]]))
                self.assertEqual(list(M.zonder(k)), k["juist"])
                self.assertTrue(set(k["valkuil"].values()) <= {"woord", "ww"})
                for w, kaal in M.zonder(k).items():
                    if w.lower() not in ("les", "des", "mes", "tes", "ses"):
                        self.assertEqual(w.lower()[:-1], kaal)

    def test_elke_vraag_op_elk_niveau(self):
        for o in ALLE:
            for jaar in JAREN:
                p = o.parameters(o.jaar_voor(jaar))
                self.assertIsNotNone(p, (o.id, jaar))
                rng = random.Random(jaar)
                for _ in range(150):
                    v = o.maak(jaar, rng=rng)
                    with self.subTest(o=o.id, jaar=jaar, v=v.tekst):
                        self.assertTrue(v.tekst)
                        self.assertLessEqual(len(v.tekst), 108)
                        if v.invoer == "meerkeuze":
                            self.assertEqual(sum(o.nakijken(v, x) for x in v.model.opties), 1)
                        self.assertTrue(o.uitleg(v))
                        self.assertTrue(o.tips(v))

    def test_leerlijnen(self):
        self.assertEqual(L.LIDWOORD.jaar_naam("4"), "begin Frans, 5de leerjaar")
        # begin Frans: alleen le/la/un/une bij een woord met een medeklinker
        ks = L.LIDWOORD.kaartjes(L.LIDWOORD.parameters("4"))
        self.assertTrue(ks)
        self.assertTrue(all(k["juist"] in ("le", "la", "un", "une") for k in ks))
        # pas de en aimer pas in het 6de
        self.assertFalse(any(k["soort"] != "deel" for k in L.DEEL.kaartjes(L.DEEL.parameters("5"))))
        self.assertEqual(G.GETALLEN.getallen(G.GETALLEN.parameters("4")), list(range(21)))
        self.assertIn(90, G.GETALLEN.getallen(G.GETALLEN.parameters("5")))
        self.assertNotIn(75, G.GETALLEN.getallen(G.GETALLEN.parameters("5")))

    def test_in_het_menu(self):
        frans = next(v for v in CU.VAKKEN if v.id == "frans")
        ws, lw = frans.domeinen[0], frans.domeinen[1]
        self.assertEqual([o.id for o in lw.onderwerpen], [o.id for o in L.ONDERWERPEN] + ["frans.lidwoorden.gemengd"])  # F8
        self.assertIn(G.GETALLEN.id, [o.id for o in ws.onderwerpen])
        self.assertIn(WV.WOORDVELD.id, [o.id for o in ws.onderwerpen])
        self.assertLessEqual(len(ws.onderwerpen), 10)


def A_lidwoord(fr):
    from leeravontuur.kern.frans import accenten as A
    return A.lidwoord(fr)[0]


class TestNakijken(unittest.TestCase):
    def test_denkfout_per_keuze(self):
        v = kaartje(L.LIDWOORD, "b_ecole")
        self.assertTrue(L.LIDWOORD.nakijken(v, "l'"))
        self.assertEqual(L.LIDWOORD.diagnose(v, "la")[0], "fr_lidwoord_l")
        self.assertEqual(L.LIDWOORD.diagnose(v, "une")[0], "fr_onbepaald")
        v = kaartje(L.LIDWOORD, "o_chien")
        self.assertEqual(L.LIDWOORD.diagnose(v, "le")[0], "fr_bepaald")
        self.assertEqual(L.LIDWOORD.diagnose(v, "une")[0], "fr_lidwoord")
        v = kaartje(L.LIDWOORD, "b_hamster")
        self.assertEqual(L.LIDWOORD.diagnose(v, "l'")[0], "fr_h_aspire")
        self.assertIn("medeklinker", " ".join(L.LIDWOORD.uitleg(v)))

    def test_geen_tweede_juiste_onbepaald(self):
        """une élève en une enfant zijn ook juist (een meisje): die vragen bestaan niet (de reviewer)."""
        ids = {k["id"] for k in L.LIDWOORD.alle()}
        for i in ("o_eleve", "o_enfant", "o_medecin", "o_lait", "o_eau"):
            self.assertNotIn(i, ids)
        self.assertIn("b_eleve", ids)

    def test_samentrekking(self):
        k = next(k for k in L.SAMEN.alle() if k["juist"] == "au")
        v = L.SAMEN.vraag(k, random.Random(0))
        self.assertEqual(L.SAMEN.diagnose(v, "à le"), ("fr_a_le", L.TEKST["fr_a_le"]))
        self.assertIn("à + le = au", L.SAMEN.uitleg(v))

    def test_deel_pas_de_en_aimer(self):
        k = next(k for k in L.DEEL.alle() if k["zin"].startswith("Je ne bois pas"))
        v = L.DEEL.vraag(k, random.Random(0))
        self.assertEqual(L.DEEL.diagnose(v, "de")[0], "fr_pas_d")
        self.assertEqual(L.DEEL.uitleg(v)[0], "Je ne bois pas d'eau. = Ik drink geen water.")
        k = next(k for k in L.DEEL.alle() if k["zin"] == "J'aime ___ chocolat.")
        self.assertEqual(L.DEEL.diagnose(L.DEEL.vraag(k, random.Random(0)), "du")[0], "fr_aimer")

    def test_bijvoeglijk_typen(self):
        k = next(k for k in L.BIJVOEGLIJK.alle() if k["soort"] == "typ" and k["bn"] == "fatigué")
        v = L.BIJVOEGLIJK.vraag(k, random.Random(0))
        self.assertEqual(v.invoer, "frans")
        self.assertTrue(L.BIJVOEGLIJK.nakijken(v, L.BIJVOEGLIJK.lees_vraag(v, juiste(k)[0])))
        self.assertEqual(L.BIJVOEGLIJK.diagnose(v, juiste(k)[0].replace("é", "e"))[0], "fr_accent")
        self.assertEqual(L.BIJVOEGLIJK.diagnose(v, "fatigué")[0],
                         "fr_bn_meervoud" if juiste(k)[0].endswith("s") else "fr_bn_vrouwelijk")
        with mock.patch.object(SP, "ZONDER_TEKENS", True):
            self.assertTrue(L.BIJVOEGLIJK.nakijken(v, juiste(k)[0].replace("é", "e")))
        k = next(k for k in L.BIJVOEGLIJK.alle() if k["soort"] == "kies" and k["zin"] == "une ___ maison")
        v = L.BIJVOEGLIJK.vraag(k, random.Random(0))
        self.assertEqual(L.BIJVOEGLIJK.diagnose(v, "petit")[0], "fr_bn_vrouwelijk")
        self.assertEqual(L.BIJVOEGLIJK.diagnose(v, "petits")[0], "fr_bn_beide")

    def test_markeerders(self):
        v = kaartje(MK, "v05")                       # Léa porte une jupe noire.
        self.assertEqual(v.antwoord, "2 4")
        self.assertTrue(MK.nakijken(v, MK.lees_vraag(v, v.verwacht_tekst)))
        self.assertIsNone(MK.diagnose(v, "4 2"))
        for posities, code in (("4", "fr_mark_vergeten"), ("2 3 4", "fr_mark_eigen"), ("1 2 4", "fr_mark_ww"),
                               ("0 2 4", "fr_mark_letter"), ("", "fr_mark_vergeten")):
            self.assertFalse(MK.nakijken(v, posities))
            self.assertEqual(MK.diagnose(v, posities)[0], code, posities)
        self.assertIn("une (un), noire (noir)", MK.uitleg(v)[0])

    def test_ascii_geen_keuzes_die_gelijk_lijken(self):
        from leeravontuur.kern.frans import accenten as A
        with mock.patch.object(SP, "ZONDER_TEKENS", True):
            for o in KAARTJES:
                for k in o.kaartjes(o.parameters("6")):
                    if vorm(k) != "kies":
                        continue
                    z = [A.zonder_accent(x).lower() for x in opties(k)]
                    self.assertEqual(len(z), len(set(z)), (o.id, k["id"]))


class TestGetallen(unittest.TestCase):
    def v(self, n, soort):
        return G.GETALLEN.vraag(n, soort, random.Random(0), G.GETALLEN.parameters("6"))

    def check(self, n, tekst):
        v = self.v(n, "schrijf_typ")
        t = G.GETALLEN.lees_vraag(v, tekst)
        return G.GETALLEN.nakijken(v, t), G.GETALLEN.diagnose(v, t), G.GETALLEN.bij_juist(v, t)

    def test_belgisch(self):
        self.assertEqual([G.belgisch(n) for n in (0, 17, 21, 47, 70, 71, 80, 81, 90, 99, 100)],
                         ["zéro", "dix-sept", "vingt et un", "quarante-sept", "septante", "septante et un",
                          "quatre-vingts", "quatre-vingt-un", "nonante", "nonante-neuf", "cent"])
        for n in range(101):
            self.assertEqual(G.lees_getal(G.belgisch(n)), n)

    def test_frankrijk_is_ook_juist_met_een_opmerking(self):
        goed, d, opm = self.check(70, "soixante-dix")
        self.assertTrue(goed)
        self.assertIn("Frankrijk", opm[0])
        self.assertIn("septante", opm[0])
        goed, _, opm = self.check(99, "quatre vingt dix neuf")
        self.assertTrue(goed)
        self.assertTrue(self.check(70, "septante")[0])
        self.assertEqual(self.check(70, "septante")[2], [])

    def test_spatie_of_streepje(self):
        goed, _, opm = self.check(17, "dix sept")
        self.assertTrue(goed)
        self.assertIn("dix-sept", opm[0])
        self.assertTrue(self.check(21, "vingt-et-un")[0])
        self.assertEqual(self.check(21, "vingt-et-un")[2], [])

    def test_denkfouten(self):
        self.assertEqual(self.check(21, "vingt-un")[1][0], "fr_getal_et")
        self.assertEqual(self.check(32, "trente et deux")[1][0], "fr_getal_et")
        self.assertEqual(self.check(80, "quatre-vingt")[1][0], "fr_getal_80")
        self.assertEqual(self.check(83, "quatre-vingts-trois")[1][0], "fr_getal_80")
        self.assertEqual(self.check(0, "zero")[1][0], "fr_accent")
        self.assertEqual(self.check(47, "septante-quatre")[1][0], "fr_getal_omgedraaid")
        self.assertEqual(self.check(14, "quarante")[1][0], "fr_getal_tien")
        self.assertEqual(self.check(46, "quarante-sept")[1], ("fr_getal_ander", "‘quarante-sept’ is 47."))
        v = self.v(47, "lees_typ")
        self.assertEqual(G.GETALLEN.diagnose(v, G.GETALLEN.lees_vraag(v, "74"))[0], "fr_getal_omgedraaid")
        self.assertTrue(G.GETALLEN.nakijken(v, G.GETALLEN.lees_vraag(v, "47")))

    def test_code_review(self):
        """Een getal buiten 0–100 typen crasht niet; soixante-onze = et vergeten; een half streepje krijgt de opmerking."""
        v = self.v(47, "lees_typ")
        for typ in ("470", "99999999", "-5"):
            self.assertIsNone(G.GETALLEN.diagnose(v, G.GETALLEN.lees_vraag(v, typ)), typ)
        self.assertEqual(self.check(71, "soixante-onze")[1][0], "fr_getal_et")
        goed, _, opm = self.check(82, "quatre-vingt deux")
        self.assertTrue(goed)
        self.assertIn("quatre-vingt-deux", opm[0])
        self.assertEqual(WV.WOORDVELD.denkfouten, {})
        self.assertEqual(L.DENKFOUTEN["fr_onbepaald"], W.DENKFOUTEN["fr_onbepaald"])

    def test_kiezen_heeft_drie_foute_keuzes(self):
        for jaar in ("4", "5", "6"):
            p = G.GETALLEN.parameters(jaar)
            for n in G.GETALLEN.getallen(p):
                for soort in ("lees_kies", "schrijf_kies"):
                    v = G.GETALLEN.vraag(n, soort, random.Random(n), p)
                    self.assertEqual(len(set(v.model.opties)), 4, (jaar, n, soort))

    def test_herhaling_houdt_het_getal(self):
        v = G.GETALLEN.maak("6", data={"onderwerp": "fg/47"})
        self.assertEqual(v.data["getal"], 47)
        self.assertEqual(G.GETALLEN.onderwerp_van_sleutel(v.sleutel), "fg/47")
        v = G.GETALLEN.maak_herhaling({"onderwerp": "fg/xyz"}, "6")
        self.assertIn(v.data["getal"], range(101))


class TestScherm(Basis):
    def test_lidwoord_kiezen(self):
        v = kaartje(L.LIDWOORD, "b_ecole")
        scherm, a = self.speel_vast(L.LIDWOORD, lambda: kaartje(L.LIDWOORD, "b_ecole"),
                                    ["abcd"[v.model.juist]])
        self.assertTrue(self.ergens(scherm, "Choisis le bon article."))
        self.assertTrue(a and a[0]["juist"], a)

    def test_getal_frankrijk_juist_met_opmerking(self):
        scherm, a = self.speel_vast(G.GETALLEN, lambda: G.GETALLEN.vraag(70, "schrijf_typ", random.Random(0),
                                                                        G.GETALLEN.parameters("6")),
                                    [*"soixante-dix", OK])
        self.assertTrue(a and a[0]["juist"], a)
        self.assertTrue(self.ergens(scherm, "Zo zeggen ze het in Frankrijk"))

    def test_bijvoeglijk_typen_met_accent(self):
        k = next(k for k in L.BIJVOEGLIJK.alle() if k["soort"] == "typ" and k["bn"] == "fatigué")
        tekst = juiste(k)[0].replace("é", "e'")
        scherm, a = self.speel_vast(L.BIJVOEGLIJK, lambda: L.BIJVOEGLIJK.vraag(k, random.Random(0)), [*tekst, OK])
        self.assertTrue(self.ergens(scherm, "Klik:"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_markeerders_met_de_muis_en_de_toetsen(self):
        """Een klik en ←→ + Spatie doen hetzelfde; een fout geeft een tweede kans."""
        maak = lambda: kaartje(MK, "v05")            # noqa: E731
        klik = [("klik_op", ("woord", 2)), ("klik_op", ("woord", 4)), OK]
        scherm, a = self.speel_vast(MK, maak, klik)
        self.assertTrue(a and a[0]["juist"], a)
        self.assertTrue(self.ergens(scherm, "Quels mots ont le -e du féminin?"))
        rechts = curses.KEY_RIGHT
        scherm, a = self.speel_vast(MK, maak, [rechts, rechts, SPATIE, OK, rechts, rechts, SPATIE, OK])
        self.assertTrue(self.ergens(scherm, "Je mist er nog een"))
        self.assertTrue(a and a[0]["juist"], a)
        scherm, a = self.speel_vast(MK, maak, [rechts, SPATIE, OK, OK])
        self.assertTrue(a and not a[0]["juist"], a)
        self.assertTrue(self.ergens(scherm, "Geen markeerder"))
        self.assertEqual(a[0]["gegeven"], "porte")   # leesbaar in het rapport, geen posities

    def test_woordveld_geen_leerstof_naast_de_vraag(self):
        k = WV.WOORDVELD.alle()[0]
        scherm, _ = self.speel_vast(WV.WOORDVELD, lambda: WV.WOORDVELD.vraag(k, random.Random(0)), [])
        beelden = [b for b in scherm.beelden if "Quel mot ne va pas avec les autres?" in b]
        self.assertTrue(beelden)
        self.assertFalse(any("ZO PAK JE HET AAN" in b for b in beelden))

    def test_past_op_elke_grootte(self):
        gevallen = [(L.STRUCTUREN, lambda: L.STRUCTUREN.vraag(max(L.STRUCTUREN.alle(), key=lambda k: len(
                        L.STRUCTUREN.tekst(k))), random.Random(0))),
                    (L.SAMEN, lambda: L.SAMEN.vraag(max(L.SAMEN.alle(), key=lambda k: len(L.SAMEN.tekst(k))),
                                                    random.Random(0))),
                    (G.GETALLEN, lambda: G.GETALLEN.vraag(97, "schrijf_kies", random.Random(0),
                                                          G.GETALLEN.parameters("6")))]
        for o, maak in gevallen:
            for h, b in ((30, 120), (40, 120)):
                with self.subTest(o=o.id, grootte=(h, b)):
                    scherm, _ = self.speel_vast(o, maak, ["a"], hoogte=h, breedte=b)
                    for beeld in scherm.beelden:
                        self.assertLessEqual(len(beeld.splitlines()), h)
                        for regel in beeld.splitlines():
                            self.assertLessEqual(len(regel), b, regel)


if __name__ == "__main__":
    unittest.main()
