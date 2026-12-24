"""Frans F1 (0.66): de basis (kern/frans/accenten.py: accenten, snelcodes, het lidwoord) en Woordenschat (1)
(kern/frans/woordenschat.py, inhoud/frans/woorden.json: 8 thema's, lezen en schrijven, in een zin). Ook het vak Frans
in het hoofdmenu, de rij letters met een accent onder het antwoordvak en de kleuren van le, la en l'."""

import random
import re
import unittest
from unittest import mock

from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
from leeravontuur.kern import leerlijnen
from leeravontuur.kern.frans import accenten as A
from leeravontuur.kern.frans import woordenschat as W
from leeravontuur.kern.taal import spelling as SP
from leeravontuur.terminal import curriculum as CU
from leeravontuur.terminal import thema
try:
    from .test_schermen import ESC, OK, Basis, naar
except ImportError:
    from test_schermen import ESC, OK, Basis, naar

JAREN = ("3", "4", "5", "6", "m1")
VORMEN = W.LEES + W.SCHRIJF
ALLE = W.lijst()["woorden"]


def vraag(id_, vorm, seed=0):
    w = W.woord(id_)
    return W.WOORDEN[w["thema"]].vraag(w, vorm, random.Random(seed))


def vast_woord(id_, vorm, seed=0):
    """Elke vraag van de reeks is dit woord in deze vorm."""
    w = W.woord(id_)
    o = W.WOORDEN[w["thema"]]
    return mock.patch.object(type(o), "maak_met", side_effect=lambda p, rng, data=None: o.vraag(w, vorm,
                                                                                                random.Random(seed)))


class TestAccenten(unittest.TestCase):
    def test_snelcodes(self):
        self.assertEqual(A.snelcode("e'"), "é")
        self.assertEqual(A.snelcode("l'e'"), "l'é")
        self.assertEqual(A.snelcode("E'"), "É")
        self.assertEqual(A.snelcode("fe`"), "fè")
        self.assertEqual(A.snelcode("fe^"), "fê")
        self.assertEqual(A.snelcode("c,"), "ç")
        self.assertEqual(A.snelcode("e’"), "é")       # een krul-apostrof ook
        self.assertEqual(A.snelcode("l'"), "l'")      # l' blijft l'
        self.assertEqual(A.snelcode("x"), "x")
        for code, letter in A.SNELCODES.items():
            self.assertIn(letter, A.ACCENTEN)
            self.assertIn(code[1], A.SNEL_TEKENS)

    def test_normaal_en_gelijk(self):
        self.assertEqual(A.normaal("  L’ école. "), "l'école")
        self.assertEqual(A.normaal("la sœur!"), "la soeur")
        self.assertTrue(A.gelijk("la soeur", "la sœur"))   # niemand kan œ typen: oe is gewoon juist
        self.assertFalse(A.gelijk("l'ecole", "l'école"))
        self.assertTrue(A.gelijk("l'ecole", "l'école", accenten=False))
        self.assertEqual(A.zonder_accent("ça été"), "ca ete")

    def test_lidwoord(self):
        self.assertEqual(A.lidwoord("le chien"), ("le", "chien"))
        self.assertEqual(A.lidwoord("l' école"), ("l'", "école"))
        self.assertEqual(A.lidwoord("l école"), ("l", "école"))
        self.assertEqual(A.lidwoord("une pomme"), ("une", "pomme"))
        self.assertEqual(A.lidwoord("chien"), (None, "chien"))
        self.assertEqual(A.lidwoord("la"), (None, "la"))
        self.assertEqual(A.kaal("les yeux"), "yeux")


class TestLijst(unittest.TestCase):
    def test_elk_woord_is_volledig(self):
        ids = [w["id"] for w in ALLE]
        self.assertEqual(len(ids), len(set(ids)))
        alle = set(ids)
        for w in ALLE:
            with self.subTest(w=w["id"]):
                self.assertIn(w["thema"], W.THEMAS)
                self.assertIn(w["leerjaar"], (4, 5, 6))
                self.assertIn(w["g"], ("m", "v", "m+", "v+", "-"))
                self.assertTrue(w["nl"] and all(w["nl"]))
                if W.is_zn(w):
                    self.assertIn(W.lidw(w), A.BEPAALD)
                    self.assertEqual(W.lidw(w) == "les", w["g"].endswith("+"))
                    self.assertTrue(W.rol(w))
                self.assertIn(w["fz"].lower(), w["zin_fr"].lower())
                self.assertIn(w["nz"].lower(), w["zin_nl"].lower())
                self.assertLessEqual(max(len(w["zin_fr"]), len(w["zin_nl"])), 48)
                for a in w.get("apart", []):
                    self.assertIn(a, alle)
                for code in w.get("fout", {}).values():
                    self.assertIn(code, W.DENKFOUTEN)

    def test_genoeg_woorden(self):
        self.assertGreaterEqual(len(ALLE), 350)
        for t in W.THEMAS:
            per_jaar = [len([w for w in W.woorden(t) if w["leerjaar"] == lj]) for lj in (4, 5, 6)]
            self.assertTrue(all(n >= 8 for n in per_jaar), (t, per_jaar))

    def test_geen_zin_twee_keer(self):
        zinnen = [w["zin_fr"] for w in ALLE]
        dubbel = {z for z in zinnen if zinnen.count(z) > 1}
        self.assertFalse(dubbel)

    def test_elk_woord_heeft_drie_foute_keuzes_die_echt_fout_zijn(self):
        """Nooit twee juiste keuzes: een foute keuze heeft een andere betekenis, staat niet in "apart" en is ook
        zonder accenten een ander woord."""
        for w in ALLE:
            o = W.WOORDEN[w["thema"]]
            for seed in range(3):
                with self.subTest(w=w["id"], seed=seed):
                    andere = o.andere(w, random.Random(seed))
                    self.assertEqual(len(andere), 3)
                    for x in andere:
                        self.assertFalse(W.juiste_nl(w) & W.juiste_nl(x), x["id"])
                        self.assertNotIn(x["id"], w.get("apart", []))
                        self.assertNotIn(w["id"], x.get("apart", []))
                        self.assertFalse(any(A.gelijk(x["fr"], y, False) for y in W.juiste_frans(w)), x["id"])

    def test_samen_nooit_als_keuze(self):
        """la veste en le manteau zijn allebei "de jas"; le soleil en il y a du soleil … nooit samen."""
        o = W.WOORDEN["lichaam"]
        for seed in range(100):
            self.assertNotIn("manteau", {x["id"] for x in o.andere(W.woord("veste"), random.Random(seed))})
        o = W.WOORDEN["weer"]
        for seed in range(100):
            self.assertNotIn("soleil", {x["id"] for x in o.andere(W.woord("il_y_a_du_soleil"), random.Random(seed))})
            self.assertNotIn("il_pleut", {x["id"] for x in o.andere(W.woord("pluie"), random.Random(seed))})


class TestVragen(unittest.TestCase):
    def test_elke_vraag_van_elk_woord(self):
        """Elk woord in elke vorm: de vraag past (≤ 108 tekens), het juiste antwoord is juist, de nadruk staat op het
        woord, een fout antwoord krijgt geen crash."""
        for w in ALLE:
            for vorm in VORMEN:
                with self.subTest(w=w["id"], vorm=vorm):
                    o = W.WOORDEN[w["thema"]]
                    v = o.vraag(w, vorm, random.Random(1))
                    self.assertLessEqual(len(v.tekst), 108, v.tekst)
                    self.assertTrue(v.nadruk)
                    if v.invoer == "meerkeuze":
                        self.assertEqual(len(v.model.opties), 4)
                        self.assertEqual(len(set(v.model.opties)), 4)
                        self.assertTrue(o.nakijken(v, o.lees_vraag(v, "abcd"[v.model.juist])))
                    else:
                        self.assertTrue(o.nakijken(v, o.lees_vraag(v, v.antwoord)), v.antwoord)
                        self.assertFalse(o.nakijken(v, o.lees_vraag(v, "xyz")))
                        o.diagnose(v, "xyz")
                    self.assertEqual(o.onderwerp_van_sleutel(v.sleutel), f"fr/{w['id']}")
                    self.assertTrue(all(len(r) <= 112 for r in o.uitleg(v)))

    def test_de_nadruk_staat_op_een_heel_woord(self):
        """Het woord valt op als een heel woord: ‘uur’ in "De film duurt een uur.", niet het stuk van ‘duurt’."""
        v = vraag("heure", "schrijf_typ")
        zin = W.woord("heure")["zin_nl"]
        self.assertEqual("".join(zin[i] for i in v.nadruk), "uur")
        self.assertEqual(min(v.nadruk), zin.rindex("uur"))
        for w in ALLE:
            for vorm, zin in (("lees_typ", w["zin_fr"]), ("schrijf_typ", w["zin_nl"])):
                v = W.WOORDEN[w["thema"]].vraag(w, vorm, random.Random(0))
                a, b = min(v.nadruk), max(v.nadruk)
                with self.subTest(w=w["id"], vorm=vorm):
                    self.assertFalse(a > 0 and zin[a - 1].isalpha())
                    self.assertFalse(b + 1 < len(zin) and zin[b + 1].isalpha())

    def test_foute_keuzes_niet_boven_het_niveau(self):
        """Op Makkelijk geen foute keuze van later (die zou je wegstrepen), tenzij het thema er te weinig heeft."""
        for w in [x for x in ALLE if x["leerjaar"] == 4]:
            kan = [x for x in W.woorden(w["thema"]) if x["leerjaar"] <= 4 and x["id"] != w["id"]
                   and W.is_zn(x) == W.is_zn(w) and not W.juiste_nl(w) & W.juiste_nl(x)
                   and x["id"] not in w.get("apart", []) and w["id"] not in x.get("apart", [])]
            if len(kan) < 3:
                continue
            for vorm, veld in (("lees_kies", "nl"), ("schrijf_kies", "fr")):
                v = W.WOORDEN[w["thema"]].vraag(w, vorm, random.Random(3), max_leerjaar=4)
                for optie in v.model.opties:
                    x = next(y for y in W.woorden(w["thema"]) if optie == (y["nl"][0] if veld == "nl" else y["fr"]))
                    self.assertLessEqual(x["leerjaar"], 4, (w["id"], optie))

    def test_per_leerjaar(self):
        for t, o in W.WOORDEN.items():
            for lj in JAREN:
                p = leerlijnen.parameters(o.id, lj)
                rng = random.Random(lj)
                for _ in range(60):
                    v = o.maak_met(p, rng)
                    w = W.woord(v.data["id"])
                    self.assertLessEqual(w["leerjaar"], p["max_leerjaar"])
                    self.assertIn(v.data["soort"], p["vormen"])

    def test_leerlijn(self):
        o = W.WOORDEN["familie"]
        p4 = leerlijnen.parameters(o.id, "4")
        self.assertEqual(p4["max_leerjaar"], 4)
        self.assertNotIn("schrijf_typ", p4["vormen"])     # in het begin: vooral lezen en kiezen
        self.assertIn("schrijf_typ", leerlijnen.parameters(o.id, "5")["vormen"])
        self.assertEqual(leerlijnen.parameters(o.id, "6")["max_leerjaar"], 6)
        self.assertEqual(o.jaar_naam("4"), "begin Frans, 5de leerjaar")
        self.assertEqual(o.jaar_naam("6"), "6de leerjaar")

    def test_herhaling_houdt_het_woord(self):
        o = W.WOORDEN["thuis"]
        p = leerlijnen.parameters(o.id, "6")
        for seed in range(20):
            v = o.maak_met(p, random.Random(seed), {"onderwerp": "fr/chien"})
            self.assertEqual(v.data["id"], "chien")
        for vreemd in ({"onderwerp": "fr/bestaat_niet"}, {"onderwerp": "fr/ecole"}, {"onderwerp": 5}, None, {}):
            v = o.maak_met(p, random.Random(0), vreemd)
            self.assertEqual(W.woord(v.data["id"])["thema"], "thuis")


class TestNakijken(unittest.TestCase):
    def check(self, v, tekst):
        o = W.WOORDEN[W.woord(v.data["id"])["thema"]]
        t = o.lees_vraag(v, tekst)
        return o.nakijken(v, t), o.diagnose(v, t)

    def test_lezen_typen(self):
        v = vraag("chien", "lees_typ")
        self.assertIn("‘chien’", v.tekst)
        for juist in ("hond", "de hond", "De hond."):
            self.assertTrue(self.check(v, juist)[0], juist)
        ok, d = self.check(v, "kat")
        self.assertFalse(ok)
        self.assertEqual(d[0], "fr_verwisseld")
        self.assertIn("le chat", d[1])

    def test_spelling_1990(self):
        """Een kind dat op school août of dîner leerde: ook juist."""
        for id_, oud in (("aout", "août"), ("diner", "le dîner"), ("s_il_te_plait", "s'il te plaît"), ("ile", "l'île")):
            for getypt in (oud, W.woord(id_)["fr"]):
                self.assertEqual(self.check(vraag(id_, "schrijf_typ"), getypt), (True, None), getypt)

    def test_de_vorm_uit_de_zin_is_ook_juist(self):
        """mange = eet, oreilles = oren (en les oreilles), verte = groen: zo staat het in de zin."""
        self.assertTrue(self.check(vraag("manger", "lees_typ"), "eet")[0])
        self.assertTrue(self.check(vraag("manger", "lees_typ"), "eten")[0])
        self.assertTrue(self.check(vraag("oreille", "lees_typ"), "oren")[0])
        self.assertTrue(self.check(vraag("manger", "schrijf_typ"), "mange")[0])
        self.assertTrue(self.check(vraag("oreille", "schrijf_typ"), "les oreilles")[0])
        self.assertTrue(self.check(vraag("oreille", "schrijf_typ"), "l'oreille")[0])
        self.assertEqual(self.check(vraag("oreille", "schrijf_typ"), "oreilles")[1][0], "fr_lidwoord_vergeten")
        self.assertTrue(self.check(vraag("blanc", "schrijf_typ"), "blanche")[0])
        self.assertTrue(self.check(vraag("mercredi", "schrijf_typ"), "le mercredi")[0])
        self.assertFalse(self.check(vraag("janvier", "schrijf_typ"), "le janvier")[0])
        self.assertTrue(self.check(vraag("stylo", "schrijf_typ"), "le bic")[0])     # Belgisch Frans
        self.assertTrue(self.check(vraag("soeur", "schrijf_typ"), "la soeur")[0])

    def test_accent_is_bijna(self):
        v = vraag("ecole", "schrijf_typ")
        self.assertTrue(self.check(v, "l'école")[0])
        self.assertTrue(self.check(v, "L’ école.")[0])
        ok, d = self.check(v, "l'ecole")
        self.assertFalse(ok)
        self.assertEqual(d, ("fr_accent", W.TEKST["fr_accent"]))

    def test_het_lidwoord(self):
        v = vraag("chien", "schrijf_typ")
        self.assertEqual(self.check(v, "chien")[1][0], "fr_lidwoord_vergeten")
        self.assertEqual(self.check(v, "la chien")[1][0], "fr_lidwoord")
        self.assertEqual(self.check(v, "un chien")[1][0], "fr_onbepaald")
        v = vraag("ecole", "schrijf_typ")
        self.assertEqual(self.check(v, "la école")[1][0], "fr_lidwoord_l")
        self.assertEqual(self.check(v, "l école")[1], ("fr_lidwoord_l", "Bijna! Na l komt een apostrof: l'."))
        code, tekst = self.check(v, "la ecole")[1]
        self.assertEqual(code, "fr_lidwoord_l")
        self.assertTrue(tekst.endswith("Kijk ook naar de accenten."))
        v = vraag("oreille", "schrijf_typ")
        self.assertIn("meervoud", self.check(v, "le oreilles")[1][1])

    def test_valse_vriend_en_verwisseld(self):
        self.assertEqual(self.check(vraag("tante", "lees_typ"), "taart")[1][0], "fr_valse_vriend")
        self.assertEqual(self.check(vraag("glace", "lees_typ"), "glas")[1][0], "fr_valse_vriend")
        ok, d = self.check(vraag("chien", "schrijf_typ"), "le chat")
        self.assertEqual(d[0], "fr_verwisseld")
        self.assertIn("‘de kat’", d[1])
        ok, d = self.check(vraag("oreille", "schrijf_typ"), "les doigts")
        self.assertEqual(d[0], "fr_verwisseld")

    def test_de_schrijfvraag_verklapt_niets(self):
        """De Franse zin staat niet bij een schrijfvraag; een denkfout is kort en noemt het juiste woord niet."""
        for code, tekst in W.TEKST.items():
            self.assertLessEqual(len(tekst), 112)
        for w in ALLE:
            v = W.WOORDEN[w["thema"]].vraag(w, "schrijf_typ", random.Random(0))
            self.assertNotIn(w["zin_fr"], v.tekst)

    def test_ascii_modus_telt_de_accenten_niet(self):
        with mock.patch.object(SP, "ZONDER_TEKENS", True):
            self.assertTrue(self.check(vraag("ecole", "schrijf_typ"), "l'ecole")[0])
            self.assertEqual(self.check(vraag("ecole", "schrijf_typ"), "ecole")[1][0], "fr_lidwoord_vergeten")


class TestSpelling1990(unittest.TestCase):
    """De officiële woordenlijst (Bijlage 1) schrijft aout, diner, s'il te plait. Zo tonen wij het ook (1.36.0), en overal in Frans zijn
    de oude en de nieuwe spelling allebei juist (1.35.1)."""

    def test_gelijk(self):
        for een, ander in (("aout", "août"), ("le diner", "le dîner"), ("s'il te plait", "s'il te plaît"), ("L'ile", "l'île"),
                           ("le weekend", "le week-end"), ("le petit déjeuner", "le petit-déjeuner"), ("connaitre", "connaître")):
            self.assertTrue(A.gelijk(een, ander), een)
            self.assertTrue(A.gelijk(ander, een), ander)
        for getypt, juist in (("ecole", "école"), ("vîlle", "ville"), ("sur", "sûr"), ("fete", "fête"), ("fenetre", "fenêtre")):
            self.assertFalse(A.gelijk(getypt, juist), getypt)

    def test_wij_tonen_de_nieuwe_spelling(self):
        """Een nieuw woord met î of û? Zet het in accenten._OUD_NAAR_NIEUW en schrijf het in de lijst zonder dakje."""
        for bestand in sorted((W.PAD / "frans").glob("*.json")):
            tekst = bestand.read_text(encoding="utf-8").replace('"bewaard": "dîner"', "")
            for woord in re.findall(r"[\w'’-]*[îû]\w*", tekst):
                self.assertIn(woord.lower(), ("sûr", "sûre"), bestand.name)
            self.assertNotIn("week-end", tekst.lower(), bestand.name)


class TestOfficieleLijst(unittest.TestCase):
    """De woorden van de officiële lijst komen eerst, onze eigen woorden ("extra") pas als die goed gaan (1.36.0)."""
    P = {"max_leerjaar": 5, "vormen": ["lees_kies"]}

    def setUp(self):
        self.o = W.WOORDEN["thuis"]
        self.lijst = [f"fr/{w['id']}" for w in W.woorden("thuis") if w["leerjaar"] <= 5 and not w.get("extra")]

    def kan(self, gewichten):
        return {w["id"] for w in self.o.woorden(self.P, gewichten) if w.get("extra")}

    def test_in_het_begin_alleen_de_lijst(self):
        self.assertFalse(self.kan(None))
        self.assertFalse(self.kan({k: 1.0 for k in self.lijst[:W.EXTRA_VANAF - 1]}))   # nog te weinig
        for seed in range(60):
            v = self.o.maak("5", rng=random.Random(seed))
            self.assertFalse(W.woord(v.data["id"]).get("extra"), v.data["id"])

    def test_als_de_lijst_goed_gaat_komen_onze_woorden(self):
        goed = {k: 1.0 for k in self.lijst[:W.EXTRA_VANAF]}
        self.assertIn("frigo", self.kan(goed))
        self.assertFalse(self.kan({**goed, **{k: 4.0 for k in self.lijst[W.EXTRA_VANAF:W.EXTRA_VANAF + 5]}}))   # te veel fout
        self.assertNotIn("tortue", self.kan(goed))   # 6de leerjaar

    def test_een_eigen_woord_in_de_herhaalbak_komt_terug(self):
        v = self.o.maak("5", rng=random.Random(1), data={"onderwerp": "fr/frigo"})
        self.assertEqual(v.data["id"], "frigo")

    def test_genoeg_om_te_kiezen(self):
        for t in W.THEMAS:
            for jaar in (4, 5, 6):
                self.assertGreaterEqual(len(W.WOORDEN[t].woorden({"max_leerjaar": jaar})), 11, (t, jaar))

    def test_de_ontbrekende_woorden_zijn_er(self):
        """Een steekproef uit elk deel van werk/afgewerkt/frans/woordenlijst.md (A en B)."""
        er = {A.kaal(w["fr"]) for w in ALLE if not w.get("extra")}
        for woord in ("fils", "copine", "numéro de téléphone", "avoir envie de", "étage", "s'habiller", "enfin", "assez", "deux-cents",
                      "vouloir", "attendre", "connaitre", "ballon de foot", "carrefour", "caisse", "charcuterie", "bonne chance",
                      "ne ... personne", "minute", "portable", "hôpital", "court", "il faut", "à côté de", "jusqu'à", "peut-être"):
            self.assertIn(A.normaal(woord), er)

    def test_op_het_leerstofblad_staan_ze_apart(self):
        regels = [t for t, _ in self.o.spiekbrief()]
        extra = regels.index("Extra: als de andere goed gaan")
        self.assertGreater(next(i for i, t in enumerate(regels) if "le frigo" in t), extra)
        self.assertLess(next(i for i, t in enumerate(regels) if "le fauteuil" in t), extra)


class TestHulp(unittest.TestCase):
    def test_spiekbrief(self):
        for t, o in W.WOORDEN.items():
            regels = o.spiekbrief()
            teksten = [r for r, _ in regels]
            self.assertIn(o.kop(), teksten)
            for r, rol in regels:
                self.assertLessEqual(len(r), 56, r)
                self.assertTrue(rol in ("", "accent", "dim", "bold") or rol in thema.FRANS_ROLLEN, rol)
            for w in W.woorden(t):
                self.assertTrue(any(r.strip().startswith(W.met_geslacht(w)) for r in teksten), w["id"])

    def test_met_geslacht(self):
        self.assertEqual(W.met_geslacht(W.woord("chien")), "le chien")
        self.assertEqual(W.met_geslacht(W.woord("ecole")), "l'école (v)")
        self.assertEqual(W.met_geslacht(W.woord("yeux")), "les yeux (m mv)")

    def test_tips(self):
        o = W.WOORDEN["school"]
        self.assertEqual(o.tips(vraag("ecole", "lees_kies")), W.TIPS["lees"])
        self.assertIn("le, la, l' of les", o.tips(vraag("ecole", "schrijf_typ"))[1])
        self.assertNotIn("le, la", o.tips(vraag("ecrire", "schrijf_typ"))[1])
        for id_ in ("ecole", "ecrire"):   # kiezen: niets over typen of het lidwoord schrijven
            for tip in o.tips(vraag(id_, "schrijf_kies")):
                self.assertNotIn("typ", tip)
                self.assertNotIn("le, la", tip)

    def test_kleuren_voor_het_lidwoord(self):
        for rol in thema.FRANS_ROLLEN:
            self.assertIn(rol, thema.ROLLEN)
        for naam, palet in thema.PALETTEN.items():   # nooit de kleur van goed of fout (la ≠ een fout)
            for rol in thema.FRANS_ROLLEN:
                with self.subTest(palet=naam, rol=rol):
                    self.assertIn(rol, palet)
                    if naam != "contrast":
                        self.assertNotIn(palet[rol][0], (palet["goed"][0], palet["fout"][0]))
        self.assertEqual({W.rol(W.woord(i)) for i in ("chien", "maison", "ecole", "yeux", "manger")},
                         {"fr_le", "fr_la", "fr_l", ""})


class TestScherm(Basis):
    def speel_woord(self, id_, vorm, toetsen, seed=0, **opties):
        o = W.WOORDEN[W.woord(id_)["thema"]]
        with vast_woord(id_, vorm, seed):
            scherm, app = self.speel([*naar(o.id, "Enter", niveau=OK), *toetsen, ESC, ESC, ESC], **opties)
        return scherm, app.opslag.recente_antwoorden(app.kind.id, o.id, 5)

    def test_frans_in_het_hoofdmenu(self):
        self.assertIn("Frans", [v.label for v in CU.VAKKEN])
        scherm, _ = self.speel([*naar(W.WOORDEN["familie"].id, "Enter", niveau=None), ESC, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "Ik en mijn familie"))
        self.assertTrue(self.ergens(scherm, "begin Frans, 5de leerjaar") or self.ergens(scherm, "5de leerjaar"))

    def test_typen_met_snelcode(self):
        scherm, a = self.speel_woord("ecole", "schrijf_typ", [*"l'e'cole", OK])
        self.assertTrue(self.ergens(scherm, "Comment dit-on ‘de school’ en français?"))
        self.assertTrue(self.ergens(scherm, "l'école"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_klikken_op_een_accent(self):
        scherm, a = self.speel_woord("ecole", "schrijf_typ", [*"l'", ("klik_op", ("teken", "é")), *"cole", OK])
        self.assertTrue(self.ergens(scherm, "Klik:"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_vergeten_accent_is_een_tweede_kans(self):
        scherm, a = self.speel_woord("ecole", "schrijf_typ", [*"l'ecole", OK, *[ "\x7f"] * 7, *"l'e'cole", OK])
        self.assertTrue(self.ergens(scherm, W.TEKST["fr_accent"][:40]))
        self.assertTrue(a and a[0]["juist"], a)

    def test_snelcode_op_de_laatste_plaats(self):
        from leeravontuur.terminal.werkwijze import VAK
        tekst = "l" * (VAK["frans"] - 1) + "e"
        scherm, _ = self.speel_woord("ecole", "schrijf_typ", [*tekst, "'", *"xyz"])
        self.assertTrue(self.ergens(scherm, "l" * (VAK["frans"] - 1) + "é"))

    def test_kiezen(self):
        v = vraag("chien", "lees_kies")
        scherm, a = self.speel_woord("chien", "lees_kies", ["abcd"[v.model.juist]])
        self.assertTrue(self.ergens(scherm, "Que veut dire ‘chien’?"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_frans_en_nederlands_staan_los_van_elkaar(self):
        """Ook na het langste woord (les vacances de Pâques) staat er plaats tussen de 2 kolommen."""
        for thema_, o in W.WOORDEN.items():
            tekst = "\n".join(t for t, _ in o.spiekbrief())
            for w in W.woorden(thema_):
                self.assertRegex(tekst, rf"(?m)^  {re.escape(W.met_geslacht(w))} {{2,}}{re.escape(w['nl'][0])}$")

    def test_woordenlijst_pas_na_de_tips(self):
        """De Leerstof (de woordenlijst) verklapt het antwoord: niet open naast de vraag, wel na de tips (F1)."""
        import curses
        scherm, _ = self.speel_woord("ecole", "schrijf_typ", [])
        vraagbeelden = [b for b in scherm.beelden if "Ik ga met de fiets naar school" in b]
        self.assertTrue(vraagbeelden)
        self.assertFalse(any("WOORDEN: OP SCHOOL" in b for b in vraagbeelden))
        scherm, _ = self.speel_woord("ecole", "schrijf_kies", [])   # ook bij kiezen (het object Meerkeuze)
        vraagbeelden = [b for b in scherm.beelden if "Ik ga met de fiets naar school" in b]
        self.assertTrue(vraagbeelden)
        self.assertFalse(any("WOORDEN: OP SCHOOL" in b for b in vraagbeelden))
        scherm, _ = self.speel_woord("ecole", "schrijf_kies", [curses.KEY_F1] * 3)
        self.assertTrue(self.ergens(scherm, "WOORDEN: OP SCHOOL"))
        scherm, _ = self.speel_woord("ecole", "schrijf_typ", [curses.KEY_F1] * 3 + [curses.KEY_NPAGE] * 4)
        self.assertTrue(self.ergens(scherm, W.TIPS["schrijf"][0]))
        self.assertTrue(self.ergens(scherm, "WOORDEN: OP SCHOOL"))
        self.assertTrue(self.ergens(scherm, "l'école (v)"))

    def test_ascii_zonder_accentenrij(self):
        with mock.patch.object(SP, "ZONDER_TEKENS", True):
            scherm, a = self.speel_woord("ecole", "schrijf_typ", [*"l'ecole", OK], voorrang={"ascii": True})
        self.assertFalse(self.ergens(scherm, "Klik:"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_past_op_elke_grootte(self):
        for id_ in ("petit_dejeuner", "il_y_a_du_soleil", "boite_a_tartines", "ecole"):
            for vorm in VORMEN:
                for h, b in ((30, 120), (40, 120)):
                    with self.subTest(id_=id_, vorm=vorm, grootte=(h, b)):
                        scherm, _ = self.speel_woord(id_, vorm, [*"xx", OK], hoogte=h, breedte=b)
                        for beeld in scherm.beelden:
                            self.assertLessEqual(len(beeld.splitlines()), h)
                            for regel in beeld.splitlines():
                                self.assertLessEqual(len(regel), b, regel)

    def test_in_gemengd(self):
        ids = [i for _, _, ids in CU.gemengd_themas() for i in ids]
        self.assertIn(W.WOORDEN["eten"].id, ids)


if __name__ == "__main__":
    unittest.main()
