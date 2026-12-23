"""F6 · 0.71: Frans › Zinnen en vragen: de lijsten (één juiste keuze, een denkfout per foute keuze, één volgorde),
ne … pas (n', pas de, le blijft), vragen (vraagwoord, est-ce que, qu'est-ce que), antwoorden en gesprekjes,
zinnen verbinden (parce qu'), de leerlijnen, het menu en de schermen."""

import random
import unittest
from unittest import mock

from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
from leeravontuur.kern import leerlijnen
from leeravontuur.kern.frans import zinnen as Z
from leeravontuur.kern.kaartjes import juiste, opties, vorm
from leeravontuur.terminal import curriculum as CU

try:
    from .test_schermen import ESC, OK, Basis, naar
except ImportError:
    from test_schermen import ESC, OK, Basis, naar

JAREN = ("3", "4", "5", "6", "m1")


def kaartje(o, id_, seed=0):
    return o.vraag(o.kaartje(id_), random.Random(seed))


def code(o, v, antwoord):
    d = o.diagnose(v, antwoord)
    return d[0] if d else None


class TestLijsten(unittest.TestCase):
    def test_elk_kaartje_is_volledig(self):
        for o in Z.ONDERWERPEN:
            ids = [k["id"] for k in o.alle()]
            self.assertEqual(len(ids), len(set(ids)), o.id)
            self.assertGreaterEqual(len(ids), 20, o.id)
            for k in o.alle():
                with self.subTest(o=o.id, k=k["id"]):
                    self.assertIn(k["leerjaar"], (4, 5, 6))
                    self.assertIn(k["soort"], o.TIPS)
                    self.assertLessEqual(len(o.tekst(k)), 108, o.tekst(k))
                    for r in o.uitleg_auto(k):
                        self.assertLessEqual(len(r), 112, r)
                    self.assertGreaterEqual(len(o.uitleg_auto(k)), 2)
                    for r in k.get("tekst", []):
                        self.assertLessEqual(len(r), 60, r)
                    if vorm(k) == "orden":
                        self.assertEqual(len(k["juist"]), len(set(k["juist"])), k["juist"])
                        self.assertTrue(3 <= len(k["juist"]) <= 9)
                        self.assertTrue(k["juist"][0][0].isupper() and k["juist"][-1][-1] in ".?!")
                        continue
                    self.assertNotIn(k["juist"], k["fout"])
                    self.assertTrue(3 <= len(opties(k)) <= 4, opties(k))
                    self.assertEqual(len({x.lower() for x in opties(k)}), len(opties(k)))
                    for x in opties(k):
                        self.assertLessEqual(len(x), 50, x)
                    for c in k["fout"].values():
                        self.assertIn(c, o.DENKFOUT_TEKST)
                        self.assertIn(c, o.denkfouten)

    def test_teksten_zijn_kort_genoeg(self):
        for o in Z.ONDERWERPEN:
            self.assertTrue(all(len(t) <= 112 for t in o.DENKFOUT_TEKST.values()))
            for t, _ in o.spiekbrief():
                self.assertLessEqual(len(t), 56, t)
            for s, tips in o.TIPS.items():
                self.assertEqual(len(tips), 2, (o.id, s))
                self.assertIn(o.KOP[s], [t for t, rol in o.spiekbrief() if rol == "accent"], (o.id, s))

    def test_ne_pas_volgt_de_regel(self):
        """De juiste ontkenning: ne of n' (voor een klinker) vóór het werkwoord, pas erna; na pas geen un/une/des."""
        for k in Z.ONTKENNEN.alle():
            j = k["juist"].lower()
            with self.subTest(k=k["id"]):
                self.assertRegex(j, r"\b(ne |n')")
                for fout in (" pas un ", " pas une ", " pas des ", " pas du ", " pas de la "):
                    self.assertNotIn(fout, j)

    def test_elke_vraag_op_elk_niveau(self):
        for o in Z.ONDERWERPEN:
            for jaar in JAREN:
                self.assertIsNotNone(o.parameters(o.jaar_voor(jaar)), (o.id, jaar))
                rng = random.Random(jaar)
                for _ in range(80):
                    v = o.maak(jaar, rng=rng)
                    with self.subTest(o=o.id, jaar=jaar, v=v.tekst):
                        self.assertLessEqual(len(v.tekst), 108)
                        self.assertTrue(o.nakijken(v, o.lees_vraag(v, v.antwoord)))
                        if v.invoer == "meerkeuze":
                            self.assertEqual(sum(o.nakijken(v, x) for x in v.model.opties), 1)
                            for x in v.model.opties:
                                if not o.nakijken(v, x):
                                    self.assertIsNotNone(o.diagnose(v, x), x)
                        else:
                            self.assertEqual(v.invoer, "orden")
                            self.assertFalse(o.nakijken(v, " / ".join(v.model.items)))
                            self.assertIsNotNone(o.diagnose(v, " / ".join(v.model.items)))
                        self.assertTrue(o.uitleg(v))
                        self.assertTrue(o.tips(v))
                        self.assertIsNotNone(o.kop_op_spiekbrief(v))

    def test_leerlijnen(self):
        for o in Z.ONDERWERPEN:
            self.assertEqual(leerlijnen.valideer(leerlijnen.laad(o.id)), [], o.id)
        self.assertEqual(Z.ONTKENNEN.parameters("4")["soorten"], ["ne_pas"])
        self.assertIn("plus_jamais", Z.ONTKENNEN.parameters("m1")["soorten"])
        self.assertNotIn("plus_jamais", Z.ONTKENNEN.parameters("6")["soorten"])
        self.assertIn("gesprek", Z.ANTWOORDEN.parameters("6")["soorten"])
        self.assertEqual(Z.VERBINDEN.parameters("5"), Z.VERBINDEN.parameters("6"))   # pas in het 6de

    def test_in_het_menu(self):
        frans = next(v for v in CU.VAKKEN if v.id == "frans")
        d = next(d for d in frans.domeinen if d.id == "frans.zinnen")
        self.assertEqual([o.id for o in d.onderwerpen], [o.id for o in Z.ONDERWERPEN] + [f"{d.id}.gemengd"])  # F8


class TestNakijken(unittest.TestCase):
    def test_ne_pas(self):
        v = kaartje(Z.ONTKENNEN, "aime_chats")
        self.assertEqual(v.antwoord, "Je n'aime pas les chats.")
        self.assertEqual(code(Z.ONTKENNEN, v, "J'aime pas les chats."), "fr_ne_vergeten")
        self.assertEqual(code(Z.ONTKENNEN, v, "Je ne aime pas les chats."), "fr_ne_elisie")
        self.assertEqual(code(Z.ONTKENNEN, v, "Je n'aime les chats pas."), "fr_pas_plaats")

    def test_pas_de_en_le_blijft(self):
        v = kaartje(Z.ONTKENNEN, "ai_chien")
        self.assertEqual(v.antwoord, "Je n'ai pas de chien.")
        self.assertEqual(code(Z.ONTKENNEN, v, "Je n'ai pas un chien."), "fr_pas_de")
        self.assertIn("de", Z.ONTKENNEN.uitleg(v)[-1])
        v = kaartje(Z.ONTKENNEN, "aime_chocolat")
        self.assertEqual(code(Z.ONTKENNEN, v, "Je n'aime pas de chocolat."), "fr_pas_le")
        self.assertIn("blijven", Z.ONTKENNEN.uitleg(v)[-1])

    def test_vragen(self):
        v = kaartje(Z.VRAGEN, "w_habites")
        self.assertEqual(v.antwoord, "Où")
        self.assertEqual(code(Z.VRAGEN, v, "Quand"), "fr_vraagwoord")
        v = kaartje(Z.VRAGEN, "e_il_pleut")
        self.assertEqual(v.antwoord, "Est-ce qu'il pleut?")
        self.assertEqual(code(Z.VRAGEN, v, "Est-ce que il pleut?"), "fr_que_elisie")
        v = kaartje(Z.VRAGEN, "q_manges")
        self.assertEqual(code(Z.VRAGEN, v, "Est-ce que"), "fr_quest_ce_que")

    def test_antwoorden(self):
        v = kaartje(Z.ANTWOORDEN, "j_foot")
        self.assertEqual(code(Z.ANTWOORDEN, v, "j'aime le foot."), "fr_oui_non")
        self.assertEqual(code(Z.ANTWOORDEN, v, "tu n'aimes pas le foot."), "fr_antwoord_persoon")
        g = Z.ANTWOORDEN.kaartje("g_bakker2")
        self.assertTrue(any("Vous désirez?" in r or "Et avec ça?" in r for r in g["tekst"]))
        self.assertEqual(kaartje(Z.ANTWOORDEN, "g_bakker2").model.boven, [*g["tekst"], ""])

    def test_verbinden_parce_qu(self):
        v = kaartje(Z.VERBINDEN, "pleut")
        self.assertEqual(v.antwoord, "parce qu'")
        self.assertEqual(code(Z.VERBINDEN, v, "parce que"), "fr_que_elisie")
        self.assertEqual(code(Z.VERBINDEN, v, "mais"), "fr_vw_mais")
        self.assertIn("parce qu'il pleut", Z.VERBINDEN.uitleg(v)[0])

    def test_bouwen(self):
        k = Z.BOUWEN.kaartje("viande")
        v = Z.BOUWEN.vraag(k, random.Random(0))
        self.assertTrue(Z.BOUWEN.nakijken(v, " / ".join(k["juist"])))
        fout = ["Je", "ne", "pas", "mange", "de", "viande."]
        self.assertEqual(code(Z.BOUWEN, v, " / ".join(fout)), "fr_pas_plaats")
        self.assertEqual(code(Z.BOUWEN, v, " / ".join(["viande.", *k["juist"][:-1]])), "fr_zin_volgorde")
        self.assertIn("Je ne mange pas de viande.", Z.BOUWEN.uitleg(v)[0])

    def test_herhaling(self):
        v = Z.VRAGEN.maak("6", data={"onderwerp": "zv/q_manges"})
        self.assertEqual(v.data["id"], "q_manges")
        self.assertEqual(Z.VRAGEN.onderwerp_van_sleutel(v.sleutel), "zv/q_manges")
        Z.BOUWEN.maak_herhaling({"onderwerp": "zb/xyz"}, "6")   # oude of vreemde data: geen crash


class TestScherm(Basis):
    def speel_vast(self, o, maak, toetsen, **opties):
        with mock.patch.object(type(o), "maak_met", side_effect=lambda p, rng, data=None: maak()):
            scherm, app = self.speel([*naar(o.id, "Enter", niveau=OK), *toetsen, ESC, ESC, ESC], **opties)
        return scherm, app.opslag.recente_antwoorden(app.kind.id, o.id, 5)

    def test_kiezen_en_de_melding(self):
        v = kaartje(Z.ONTKENNEN, "ai_chien")
        fout = "abcd"[v.model.opties.index("Je n'ai pas un chien.")]
        scherm, a = self.speel_vast(Z.ONTKENNEN, lambda: kaartje(Z.ONTKENNEN, "ai_chien"), [fout])
        self.assertTrue(self.ergens(scherm, "Mets à la forme négative:"))
        self.assertTrue(self.ergens(scherm, "Na pas worden un, une, des"))
        self.assertTrue(a and not a[0]["juist"], a)

    def test_gesprek_met_de_muis(self):
        v = kaartje(Z.ANTWOORDEN, "g_bakker1")
        scherm, a = self.speel_vast(Z.ANTWOORDEN, lambda: kaartje(Z.ANTWOORDEN, "g_bakker1"),
                                    [("klik_op", ("optie", v.model.juist))])
        self.assertTrue(self.ergens(scherm, "Bonjour! Vous désirez?"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_ordenen_met_de_muis(self):
        k = Z.BOUWEN.kaartje("pomme")
        v = Z.BOUWEN.vraag(k, random.Random(0))
        items, klik = list(v.model.items), []
        for doel, t in enumerate(k["juist"]):
            van = items.index(t)
            if van != doel:
                klik += [("klik_op", ("item", van)), ("klik_op", ("item", doel))]
                items.insert(doel, items.pop(van))
        scherm, a = self.speel_vast(Z.BOUWEN, lambda: Z.BOUWEN.vraag(k, random.Random(0)), [*klik, OK])
        self.assertTrue(self.ergens(scherm, "Ik eet een appel."))
        self.assertTrue(a and a[0]["juist"], a)

    def test_past_op_elke_grootte(self):
        for o in Z.ONDERWERPEN:
            k = max(o.alle(), key=lambda k: len(o.tekst(k)) + len(k.get("tekst", [])) * 40)
            for h, b in ((30, 120), (40, 120)):
                with self.subTest(o=o.id, grootte=(h, b)):
                    scherm, _ = self.speel_vast(o, lambda: o.vraag(k, random.Random(0)), [OK], hoogte=h, breedte=b)
                    for beeld in scherm.beelden:
                        self.assertLessEqual(len(beeld.splitlines()), h)
                        for regel in beeld.splitlines():
                            self.assertLessEqual(len(regel), b, regel)




class TestMeldingPast(unittest.TestCase):
    """Een melding onder een keuze of ordenlijst krijgt 2 regels (80×24, met het Maatje: 54 breed). Een lange
    denkfout-uitleg mag nooit halverwege stoppen: dan valt " Probeer nog eens." weg (het Maatje zegt het ook)."""

    def test_probeer_nog_eens_valt_weg_als_het_niet_past(self):
        from leeravontuur.kern.werkwijze import NOG_EENS
        from leeravontuur.terminal.tekst import melding_regels
        lang = Z.TEKST["fr_zin_volgorde"] + NOG_EENS
        uit = melding_regels(lang, 54, 2)
        self.assertEqual(" ".join(uit), Z.TEKST["fr_zin_volgorde"])
        self.assertEqual(melding_regels("Kort." + NOG_EENS, 54, 2), ["Kort." + NOG_EENS])

    def test_elke_denkfout_past_in_twee_regels(self):
        from leeravontuur.kern.onderwerp import ONDERWERPEN as REGISTRY
        from leeravontuur.terminal.tekst import regels
        for o in REGISTRY.values():
            for code, tekst in (getattr(o, "DENKFOUT_TEKST", None) or {}).items():
                with self.subTest(o=o.id, code=code):
                    self.assertLessEqual(len(regels(tekst, 54)), 2)


if __name__ == "__main__":
    unittest.main()
