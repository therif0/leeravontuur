"""F5 · 0.70: Frans › Voornaamwoorden: de lijsten (het geslacht uit de woordenlijst, één juiste keuze, een denkfout
per foute keuze), de valkuilen (sa maison, mon école, cet ami, Léa et Lucas = ils, je la mange), de leerlijnen, het
menu en de schermen."""

import random
import unittest
from unittest import mock

from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
from leeravontuur.kern import leerlijnen
from leeravontuur.kern.frans import voornaamwoorden as V
from leeravontuur.kern.frans import woordenschat as W
from leeravontuur.kern.kaartjes import juiste, opties
from leeravontuur.terminal import curriculum as CU

try:
    from .test_schermen import ESC, OK, Basis, naar
except ImportError:
    from test_schermen import ESC, OK, Basis, naar

JAREN = ("3", "4", "5", "6", "m1")


def kaartje(o, id_, seed=0):
    return o.vraag(o.kaartje(id_), random.Random(seed))


class TestLijsten(unittest.TestCase):
    def test_elk_kaartje_is_volledig(self):
        for o in V.ONDERWERPEN:
            ids = [k["id"] for k in o.alle()]
            self.assertEqual(len(ids), len(set(ids)), o.id)
            self.assertGreaterEqual(len(ids), 20, o.id)
            for k in o.alle():
                with self.subTest(o=o.id, k=k["id"]):
                    self.assertIn(k["leerjaar"], (4, 5, 6))
                    self.assertNotIn(k["juist"], k["fout"])
                    minst = 2 if o is V.VRAGEND and k["soort"] == "enkelvoud" else 3   # 5de: quel of quelle
                    self.assertTrue(minst <= len(opties(k)) <= 4, opties(k))
                    self.assertEqual(len({x.lower() for x in opties(k)}), len(opties(k)))
                    for code in k["fout"].values():
                        self.assertIn(code, o.DENKFOUT_TEKST)
                        self.assertIn(code, o.denkfouten)
                    self.assertLessEqual(len(o.tekst(k)), 108, o.tekst(k))
                    for r in o.uitleg_auto(k):
                        self.assertLessEqual(len(r), 112, r)

    def test_teksten_zijn_kort_genoeg(self):
        for code, t in V.TEKST.items():
            self.assertLessEqual(len(t), 112, code)
        self.assertEqual(set(V.TEKST), set(V.DENKFOUTEN))
        for o in V.ONDERWERPEN:
            for regel, _ in o.spiekbrief():
                self.assertLessEqual(len(regel), 56, (o.id, regel))
            for s, tips in o.TIPS.items():
                self.assertEqual(len(tips), 2, (o.id, s))
                self.assertIn(o.KOP[s], [t for t, rol in o.spiekbrief() if rol == "accent"], (o.id, s))

    def test_het_geslacht_komt_uit_de_woordenlijst(self):
        """Nooit raden: het lidwoord tussen haakjes is dat van de woordenlijst (bij l': un of une)."""
        per_fr = {}
        for w in W.lijst()["woorden"]:
            fr = w["fr"]
            kaal = fr[2:] if fr.startswith("l'") else fr.split(" ", 1)[-1] if fr.split(" ", 1)[0] in ("le", "la", "les") else None
            per_fr.setdefault(kaal if w["g"] != "-" else None, w)
        for o in (V.BEZITTELIJK, V.AANWIJZEND):
            for k in o.alle():
                lw, woord = k["lidwoord"].split(" ", 1)
                if lw == "les":
                    continue
                w = per_fr[woord]
                with self.subTest(o=o.id, k=k["id"]):
                    self.assertEqual(lw in ("le", "un"), w["g"] == "m")
                    self.assertGreaterEqual(k["leerjaar"], w["leerjaar"])

    def test_het_geslacht_staat_er_altijd(self):
        """Code-review F5: waar de keuze van het geslacht afhangt en het lidwoord het niet toont (l', les), staat het
        geslacht tussen haakjes."""
        for k in V.VRAGEND.alle():
            lw = k["lidwoord"]
            with self.subTest(k=k["id"]):
                self.assertFalse(lw.startswith("l'"), lw)
                if lw.startswith("les "):
                    self.assertTrue(lw.endswith((": mannelijk", ": vrouwelijk")), lw)
        for k in V.ONDERWERP.alle():
            if k["soort"] == "dingen" and k["deel"].startswith(("L'", "Les ")):
                with self.subTest(k=k["id"]):
                    self.assertIn(k["lidwoord"], V.ONDERWERP.tekst(k))

    def test_elke_uitleg_zegt_waarom(self):
        for o in V.ONDERWERPEN:
            for k in o.alle():
                with self.subTest(o=o.id, k=k["id"]):
                    self.assertGreaterEqual(len(o.uitleg_auto(k)), 2)

    def test_de_regels(self):
        for k in V.BEZITTELIJK.alle():
            lw = k["lidwoord"].split()[0]
            met_klinker = k["woord"][0] in "aeiouhéèâ"
            with self.subTest(k=k["id"]):
                if lw == "les":
                    self.assertIn(k["juist"], ("mes", "tes", "ses", "nos", "vos", "leurs"))
                elif lw in ("la", "une") and not met_klinker:
                    self.assertIn(k["juist"], ("ma", "ta", "sa", "notre", "votre", "leur"))
                else:
                    self.assertIn(k["juist"], ("mon", "ton", "son", "notre", "votre", "leur"))
        for k in V.AANWIJZEND.alle():
            lw = k["lidwoord"].split()[0]
            with self.subTest(k=k["id"]):
                if lw == "les":
                    self.assertEqual(k["juist"], "ces")
                elif lw in ("la", "une"):
                    self.assertEqual(k["juist"], "cette")
                elif k["woord"][0] in "aeiouéèâ" or k["woord"] in ("homme", "hiver", "hôpital", "hôtel"):
                    self.assertEqual(k["juist"], "cet")
                else:
                    self.assertEqual(k["juist"], "ce")

    def test_elke_vraag_op_elk_niveau(self):
        for o in V.ONDERWERPEN:
            for jaar in JAREN:
                p = o.parameters(o.jaar_voor(jaar))
                self.assertIsNotNone(p, (o.id, jaar))
                rng = random.Random(jaar)
                for _ in range(100):
                    v = o.maak(jaar, rng=rng)
                    with self.subTest(o=o.id, jaar=jaar, v=v.tekst):
                        self.assertLessEqual(len(v.tekst), 108)
                        self.assertEqual(sum(o.nakijken(v, x) for x in v.model.opties), 1)
                        for x in v.model.opties:
                            if not o.nakijken(v, x):
                                self.assertIsNotNone(o.diagnose(v, x), x)
                        self.assertTrue(o.uitleg(v))
                        self.assertTrue(o.tips(v))
                        self.assertIsNotNone(o.kop_op_spiekbrief(v))

    def test_leerlijnen(self):
        for o in V.ONDERWERPEN:
            self.assertEqual(leerlijnen.valideer(leerlijnen.laad(o.id)), [], o.id)
        begin = V.BEZITTELIJK.kaartjes(V.BEZITTELIJK.parameters("4"))
        self.assertTrue(begin and all(k["juist"] in ("mon", "ma", "mes") for k in begin))
        self.assertFalse(any(k["soort"] == "plaats" for k in V.LIJDEND.kaartjes(V.LIJDEND.parameters("6"))))
        self.assertTrue(any(k["soort"] == "plaats" for k in V.LIJDEND.kaartjes(V.LIJDEND.parameters("m1"))))
        self.assertEqual(V.LIJDEND.parameters("5"), V.LIJDEND.parameters("6"))   # le, la, les pas in het 6de

    def test_in_het_menu(self):
        frans = next(v for v in CU.VAKKEN if v.id == "frans")
        d = next(d for d in frans.domeinen if d.id == "frans.voornaamwoorden")
        self.assertEqual([o.id for o in d.onderwerpen], [o.id for o in V.ONDERWERPEN] + [f"{d.id}.gemengd"])  # F8
        self.assertLessEqual(len(d.onderwerpen), 10)


class TestNakijken(unittest.TestCase):
    def d(self, o, id_, keuze):
        return o.diagnose(kaartje(o, id_), keuze)[0]

    def test_sa_son(self):
        """De grote valkuil: son en sa kijken naar het woord, niet naar de bezitter."""
        self.assertEqual(self.d(V.BEZITTELIJK, "zijn_maison", "son"), "fr_sa_son")
        self.assertEqual(self.d(V.BEZITTELIJK, "haar_velo", "sa"), "fr_sa_son")
        self.assertEqual(kaartje(V.BEZITTELIJK, "zijn_maison").antwoord, "sa")

    def test_mon_voor_een_klinker(self):
        v = kaartje(V.BEZITTELIJK, "mijn_amie")
        self.assertTrue(V.BEZITTELIJK.nakijken(v, "mon"))
        self.assertEqual(V.BEZITTELIJK.diagnose(v, "ma")[0], "fr_bez_klinker")
        self.assertIn("klinker", " ".join(V.BEZITTELIJK.uitleg(v)))

    def test_cet(self):
        self.assertEqual(kaartje(V.AANWIJZEND, "arbre").antwoord, "cet")
        self.assertEqual(self.d(V.AANWIJZEND, "arbre", "ce"), "fr_cet")
        self.assertEqual(self.d(V.AANWIJZEND, "ecole", "cet"), "fr_cet_vrouwelijk")
        self.assertEqual(kaartje(V.AANWIJZEND, "hamster").antwoord, "ce")
        self.assertEqual(self.d(V.AANWIJZEND, "hamster", "cet"), "fr_h_aspire")

    def test_onderwerp(self):
        self.assertEqual(kaartje(V.ONDERWERP, "lea_lucas").antwoord, "Ils")
        self.assertEqual(self.d(V.ONDERWERP, "lea_lucas", "Elles"), "fr_vnw_gemengd")
        self.assertEqual(self.d(V.ONDERWERP, "voiture", "Il"), "fr_vnw_ding")
        self.assertEqual(self.d(V.ONDERWERP, "soeur_moi", "Vous"), "fr_vnw_nous_vous")

    def test_beklemtoond(self):
        self.assertEqual(self.d(V.BEKLEMTOOND, "avec_lui", "il"), "fr_vnw_moi")
        self.assertEqual(self.d(V.BEKLEMTOOND, "avec_eux", "ils"), "fr_vnw_eux")

    def test_quel_per_niveau(self):
        """5de: quel of quelle; vanaf het 6de ook quels en quelles bij een woord in het enkelvoud."""
        o = V.VRAGEND
        vijf = o.maak_met(o.parameters("5"), random.Random(1), {"onderwerp": "vq/w_ecole"})
        zes = o.maak_met(o.parameters("6"), random.Random(1), {"onderwerp": "vq/w_ecole"})
        self.assertEqual(sorted(x.lower() for x in vijf.model.opties), ["quel", "quelle"])
        self.assertEqual(sorted(x.lower() for x in zes.model.opties), ["quel", "quelle", "quelles", "quels"])
        self.assertEqual(o.diagnose(zes, "Quelles")[0], "fr_quel_getal")
        self.assertTrue(o.nakijken(zes, zes.antwoord))

    def test_lijdend(self):
        v = kaartje(V.LIJDEND, "aimer_musique")
        self.assertEqual(v.antwoord, "l'")
        self.assertEqual(V.LIJDEND.diagnose(v, "la")[0], "fr_lv_klinker")
        self.assertIn("je l'aime", " ".join(V.LIJDEND.uitleg(v)))
        plaats = next(k for k in V.LIJDEND.alle() if k["soort"] == "plaats")
        fout = next(f for f, c in plaats["fout"].items() if c == "fr_lv_plaats")
        self.assertEqual(V.LIJDEND.diagnose(V.LIJDEND.vraag(plaats, random.Random(0)), fout)[0], "fr_lv_plaats")

    def test_herhaling(self):
        v = V.BEZITTELIJK.maak("6", data={"onderwerp": "vz/zijn_maison"})
        self.assertEqual(v.data["id"], "zijn_maison")
        self.assertEqual(V.BEZITTELIJK.onderwerp_van_sleutel(v.sleutel), "vz/zijn_maison")
        V.VRAGEND.maak_herhaling({"onderwerp": "vq/xyz"}, "6")   # oude of vreemde data: geen crash


class TestScherm(Basis):
    def speel_vast(self, o, maak, toetsen, **opties):
        with mock.patch.object(type(o), "maak_met", side_effect=lambda p, rng, data=None: maak()):
            scherm, app = self.speel([*naar(o.id, "Enter", niveau=OK), *toetsen, ESC, ESC, ESC], **opties)
        return scherm, app.opslag.recente_antwoorden(app.kind.id, o.id, 5)

    def test_kiezen_en_de_valkuil(self):
        v = kaartje(V.BEZITTELIJK, "zijn_maison")
        fout = "abcd"[v.model.opties.index("son")]
        scherm, a = self.speel_vast(V.BEZITTELIJK, lambda: kaartje(V.BEZITTELIJK, "zijn_maison"), [fout])
        self.assertTrue(self.ergens(scherm, "___ maison"))
        self.assertTrue(self.ergens(scherm, "zijn huis"))
        self.assertTrue(self.ergens(scherm, "Son en sa kijken naar het woord"))
        self.assertTrue(a and not a[0]["juist"], a)

    def test_juist(self):
        v = kaartje(V.LIJDEND, "manger_pomme")
        scherm, a = self.speel_vast(V.LIJDEND, lambda: kaartje(V.LIJDEND, "manger_pomme"),
                                    ["abcd"[v.model.juist]])
        self.assertTrue(self.ergens(scherm, "Oui, je ___ mange."))
        self.assertTrue(a and a[0]["juist"], a)

    def test_past_op_elke_grootte(self):
        for o in V.ONDERWERPEN:
            k = max(o.alle(), key=lambda k: len(o.tekst(k)))
            for h, b in ((30, 120), (40, 120)):
                with self.subTest(o=o.id, grootte=(h, b)):
                    scherm, _ = self.speel_vast(o, lambda: o.vraag(k, random.Random(0)), ["a"], hoogte=h, breedte=b)
                    for beeld in scherm.beelden:
                        self.assertLessEqual(len(beeld.splitlines()), h)
                        for regel in beeld.splitlines():
                            self.assertLessEqual(len(regel), b, regel)


if __name__ == "__main__":
    unittest.main()
