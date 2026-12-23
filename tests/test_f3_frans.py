"""F3 · 0.68: Frans › Werkwoorden (de tegenwoordige tijd): de lijst, de stappen, nakijken, de denkfouten, de schermen
(stap voor stap, de tabel, wie doet het?)."""

import random
import unittest
from unittest import mock

from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
from leeravontuur.kern import leerlijnen
from leeravontuur.kern.frans import werkwoorden as F
from leeravontuur.kern.taal import spelling as SP
from leeravontuur.terminal import curriculum as CU

try:
    from .test_schermen import ESC, OK, Basis, naar
except ImportError:
    from test_schermen import ESC, OK, Basis, naar

TAB = 9
NIVEAUS = ("4", "5", "6", "m1")


def zin(o, persoon, vnw, inf, rest, **x):
    return F.FrZin(o, persoon, vnw, inf, rest, **x)


class TestLijst(unittest.TestCase):
    def test_vormen(self):
        uit = ("e", "es", "e", "ons", "ez", "ent")
        for w in F.lijst()["werkwoorden"]:
            self.assertEqual(len(w["vormen"]), 6, w["inf"])
            if w["groep"] == "er":
                s = F.stam(w["inf"])
                verwacht = [s + u for u in uit]
                if s.endswith("g"):
                    verwacht[3] = s + "eons"
                self.assertEqual(w["vormen"], verwacht, w["inf"])
        self.assertEqual(F.ww("faire")["vormen"][4], "faites")
        self.assertEqual(F.ww("aller")["vormen"][5], "vont")

    def test_zinnen_en_onderwerpen(self):
        d = F.lijst()
        infs = {w["inf"] for w in d["werkwoorden"]}
        for z in d["vrij"] + d["vast"]:
            self.assertIn(z["ww"], infs)
            self.assertTrue(z["rest"].rstrip().endswith((".", "?")), z)
        for z in d["vast"]:
            self.assertIn(z["persoon"], range(6))
            self.assertIn(z["vnw"], ("je", "tu", "il", "elle", "on", "nous", "vous", "ils", "elles"))
        for o in d["onderwerpen"]:
            self.assertIn(o["vnw"], F.PERSONEN[o["persoon"]].split(", "))

    def test_geen_eigen_naam_in_de_zin(self):
        p = F.ER.parameters("6")
        for inf in F.ER.werkwoorden(p) + ["être", "avoir", "aller", "faire"]:
            for z in F.ER.zinnen(inf, {**p, "max_leerjaar": 6}):
                for naam in ("Léa", "Emma", "Lucas", "Arthur"):
                    if naam in z.o:
                        self.assertNotIn(naam, z.rest, z)
                if z.o == "Le prof":
                    self.assertNotIn("prof", z.rest)

    def test_elke_vraag_op_elk_niveau(self):
        for o in F.ONDERWERPEN:
            for jaar in NIVEAUS:
                for k in range(150):
                    v = o.maak(jaar, rng=random.Random(k))
                    with self.subTest(o=o.id, jaar=jaar, k=k):
                        self.assertLessEqual(len(v.tekst), 108, v.tekst)
                        self.assertTrue(v.antwoord)
                        if v.invoer == "meerkeuze":
                            self.assertEqual(len(set(v.model.opties)), len(v.model.opties))
                            self.assertTrue(o.nakijken(v, v.antwoord))
                        elif v.invoer == "werkwoord":
                            self.assertTrue(o.nakijken(v, v.antwoord))
                            st = F.stappen(v.model, v.data["stap_voor_stap"])
                            self.assertEqual(st[-1].naam, "vorm")
                        else:
                            self.assertTrue(o.nakijken(v, o.lees_vraag(v, v.antwoord)))

    def test_wie_heeft_een_juiste_keuze(self):
        for k in range(300):
            v = F.WIE.maak("6", rng=random.Random(k))
            z = F.zin_van(v)
            for optie in v.model.opties:
                if optie == v.antwoord or optie == "J'":
                    continue
                o = next(x for x in F.lijst()["onderwerpen"] if F.hoofd(x["o"]) == optie)
                self.assertNotEqual(F.ww(z.inf)["vormen"][o["persoon"]], z.vorm, (v.tekst, optie))

    def test_spiekbrief_past(self):
        for tekst, _ in F._brief():
            self.assertLessEqual(len(tekst), 56, tekst)
        for t in F.TEKST.values():
            self.assertLessEqual(len(t), 112, t)

    def test_leerlijnen_en_menu(self):
        for o in F.ONDERWERPEN:
            self.assertEqual(leerlijnen.valideer(leerlijnen.laad(o.id)), [])
        ids = [o.id for v in CU.VAKKEN for d in v.domeinen if d.id == "frans.werkwoorden" for o in d.onderwerpen]
        self.assertEqual(ids[:len(F.ONDERWERPEN)], [o.id for o in F.ONDERWERPEN])   # F4 komt erachter


class TestNakijken(unittest.TestCase):
    def d(self, z, getypt):
        r = F.diagnose_vorm(z, getypt)
        return r and r[0]

    def test_je_wordt_j(self):
        z = zin("je", 0, "je", "aimer", "le chocolat.")
        self.assertEqual(z.tekst, "___ le chocolat. (je + aimer)")
        self.assertTrue(F.nakijken(z, "j'aime"))
        self.assertTrue(F.nakijken(z, "J’aime"))
        self.assertEqual(self.d(z, "je aime"), "fr_je_elisie")
        self.assertEqual(self.d(z, "aime"), "fr_je_elisie")
        self.assertEqual([s.naam for s in F.stappen(z)], ["stam", "uitgang", "elisie", "vorm"])

    def test_denkfouten_er(self):
        z = zin("Léa et Emma", 5, "elles", "jouer", "au foot.")
        self.assertTrue(F.nakijken(z, "jouent"))
        self.assertTrue(F.nakijken(z, "Léa et Emma jouent"))
        self.assertEqual(self.d(z, "jouont"), "fr_ent_uitspraak")
        self.assertEqual(self.d(z, "joue"), "fr_ww_stil")
        self.assertEqual(self.d(z, "jouons"), "fr_ww_persoon")
        self.assertEqual(self.d(z, "jouet"), "fr_ww_nl_t")
        self.assertEqual(self.d(z, "jouer"), "fr_ww_infinitief")
        self.assertEqual(self.d(zin("on", 2, "on", "jouer", "au foot."), "jouons"), "fr_on")
        self.assertEqual(self.d(zin("nous", 3, "nous", "manger", "une pomme."), "mangons"), "fr_ww_geons")
        self.assertEqual(self.d(zin("nous", 3, "nous", "écouter", "la radio."), "ecoutons"), "fr_accent")

    def test_denkfouten_onregelmatig(self):
        self.assertEqual(self.d(zin("vous", 4, "vous", "faire", "du vélo."), "faisez"), "fr_ww_onregelmatig")
        self.assertEqual(self.d(zin("ils", 5, "ils", "aller", "au parc."), "allent"), "fr_ww_onregelmatig")
        self.assertEqual(self.d(zin("tu", 1, "tu", "être", "drôle."), "as"), "fr_etre_avoir")
        z = zin("je", 0, "je", "avoir", "onze ans.", nl="Ik ben elf jaar.", kies_ww=True)
        self.assertEqual(z.tekst, "___ onze ans. (je + être of avoir?)")
        self.assertEqual(self.d(z, "je suis"), "fr_avoir")
        self.assertEqual(self.d(z, "ai"), "fr_je_elisie")
        self.assertEqual([s.naam for s in F.stappen(z)], ["ww", "vorm"])
        z = zin("je", 0, "je", "être", "malade.", nl="Ik ben ziek.", kies_ww=True)
        self.assertEqual(self.d(z, "suis"), "fr_je_vergeten")

    def test_ascii_accent_telt_niet(self):
        z = zin("vous", 4, "vous", "être", "dans le jardin.")
        with mock.patch.object(SP, "ZONDER_TEKENS", True):
            self.assertTrue(F.nakijken(z, "etes"))
        self.assertFalse(F.nakijken(z, "etes"))

    def test_tabel(self):
        v = F.TABEL.maak("6", rng=random.Random(3))
        juist = v.antwoord
        self.assertTrue(F.TABEL.nakijken(v, F.TABEL.lees_vraag(v, juist)))
        fout = juist.split("; ")
        fout[5] = fout[5][:-1] + "x"
        self.assertFalse(F.TABEL.nakijken(v, "; ".join(fout)))

    def test_tabel_je_en_onderwerp(self):
        """code-review: je aime is fout (j'aime), elle aime en elles aiment zijn juist; een foute elle-vorm krijgt uitleg."""
        v = F.TABEL.maak("6", rng=random.Random(0), data={"onderwerp": "fwt/aimer"})
        self.assertEqual(v.data["gegeven"], [])
        for nr, tekst, juist in [(0, "je aime", False), (0, "j'aime", True), (0, "aime", True), (2, "elle aime", True),
                                 (2, "on aime", True), (5, "elles aiment", True), (2, "ils aime", False)]:
            self.assertEqual(F.TABEL.cel_juist(v, nr, tekst), juist, tekst)
        self.assertEqual(F.TABEL.diagnose(v, "je aime;aimes;aime;aimons;aimez;aiment")[0], "fr_je_elisie")
        w = F.TABEL.maak("6", rng=random.Random(0), data={"onderwerp": "fwt/parler"})
        self.assertFalse(F.TABEL.cel_juist(w, 0, "j'parle"))
        self.assertEqual(F.TABEL.diagnose(w, "parle;parles;elle parlet;parlons;parlez;parlent")[0], "fr_ww_nl_t")
        e = F.TABEL.maak("6", rng=random.Random(0), data={"onderwerp": "fwt/être"})
        self.assertEqual(F.TABEL.diagnose(e, "je suis; es; elle est; nous sommes; vous etes; elles sont")[0],
                         "fr_accent")

    def test_zijn_of_hebben_alleen_met_zijn_of_hebben(self):
        """code-review: "Wij zitten in het vijfde leerjaar" past niet bij de vraag zijn of hebben?"""
        p = F.ETRE_AVOIR.parameters("6")
        for i in range(300):
            v = F.ETRE_AVOIR.maak_met({**p, "vormen": ["zijn_of_hebben"]}, random.Random(i))
            self.assertTrue(set(v.model.nl.lower().strip("?.").split()) & F.ZIJN_HEBBEN, v.model.nl)

    def test_herhaling_houdt_werkwoord_en_persoon(self):
        v = F.ER.maak("5", rng=random.Random(2))
        groep = F.ER.onderwerp_van_sleutel(v.sleutel)
        self.assertEqual(groep, v.data["onderwerp"])
        w = F.ER.maak_herhaling({"onderwerp": groep}, "5")
        self.assertEqual((w.data["inf"], w.model.persoon), (v.data["inf"], v.model.persoon))
        F.ER.maak_herhaling({"onderwerp": "fw/xyz/9"}, "5")   # oude of vreemde data: geen crash


class TestScherm(Basis):
    def speel_vast(self, o, maak, toetsen, **opties):
        with mock.patch.object(type(o), "maak_met", side_effect=lambda p, rng, data=None: maak()):
            scherm, app = self.speel([*naar(o.id, "Enter", niveau=OK), *toetsen, ESC, ESC, ESC], **opties)
        return scherm, app.opslag.recente_antwoorden(app.kind.id, o.id, 5)

    def stel(self, o, z, vorm="typ", jaar="5"):
        return lambda: o.stel(z, o.parameters(jaar), random.Random(0), vorm)

    def test_stap_voor_stap(self):
        z = zin("nous", 3, "nous", "jouer", "au foot.")
        scherm, a = self.speel_vast(F.ER, self.stel(F.ER, z), ["4", *"jou", OK, "3", *"jouons", OK])
        self.assertTrue(self.ergens(scherm, "Qui fait l'action?"))
        self.assertTrue(self.ergens(scherm, "Quelle terminaison va avec nous?"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_geen_leerstof_tijdens_de_vraag(self):
        z = zin("tu", 1, "tu", "être", "au parc.")
        scherm, _ = self.speel_vast(F.ETRE_AVOIR, self.stel(F.ETRE_AVOIR, z), ["2"])
        beelden = [b for b in scherm.beelden if "Étape " in b and "au parc." in b]
        self.assertTrue(beelden)
        for b in beelden:
            self.assertNotIn("Leerstof", b)
            self.assertNotIn("nous sommes", b)

    def test_j_met_snelcode(self):
        z = zin("je", 0, "je", "écouter", "la radio.")
        scherm, a = self.speel_vast(F.ER, self.stel(F.ER, z), [*"e'cout", OK, "1", "2", *"j'e'coute", OK])
        self.assertTrue(self.ergens(scherm, "Klik:"))
        self.assertTrue(self.ergens(scherm, "(je + écouter)"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_zijn_of_hebben(self):
        z = zin("je", 0, "je", "avoir", "onze ans.", nl="Ik ben elf jaar.", kies_ww=True)
        scherm, a = self.speel_vast(F.ETRE_AVOIR, self.stel(F.ETRE_AVOIR, z, jaar="6"), ["1", "2", *"j'ai", OK],)
        self.assertTrue(self.ergens(scherm, "‘Ik ben elf jaar.’"))
        self.assertTrue(self.ergens(scherm, "héb je een leeftijd"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_tabel_typen(self):
        v = F.TABEL.maak("6", rng=random.Random(0), data={"onderwerp": "fwt/être"})
        maak = lambda: v  # noqa: E731
        toetsen = []
        for vorm in ("suis", "es", "est", "sommes", "e^tes", "sont"):
            toetsen += [*vorm, TAB]
        scherm, a = self.speel_vast(F.TABEL, maak, [*toetsen, OK])
        self.assertTrue(self.ergens(scherm, "Conjugue ‘être’"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_tabel_met_onderwerp_typen(self):
        """code-review: het vakje is breed genoeg voor het onderwerp + de vorm (elles parlent, nous parlons)."""
        v = F.TABEL.maak("6", rng=random.Random(0), data={"onderwerp": "fwt/parler"})
        toetsen = []
        for vorm in ("je parle", "tu parles", "elle parle", "nous parlons", "vous parlez", "elles parlent"):
            toetsen += [*vorm, TAB]
        scherm, a = self.speel_vast(F.TABEL, lambda: v, [*toetsen, OK])
        self.assertTrue(a and a[0]["juist"], a)

    def test_wie_kiezen(self):
        v = F.WIE.maak("5", rng=random.Random(4))
        maak = lambda: v  # noqa: E731
        scherm, a = self.speel_vast(F.WIE, maak, ["abcd"[v.model.juist]])
        self.assertTrue(self.ergens(scherm, "Choisis le bon sujet."))
        self.assertTrue(a and a[0]["juist"], a)

    def test_past_op_elke_grootte(self):
        lang = zin("Ma sœur et moi", 3, "nous", "préparer", "des crêpes.")
        tabel = F.TABEL.maak("6", rng=random.Random(0), data={"onderwerp": "fwt/travailler"})
        gevallen = [(F.ER, self.stel(F.ER, lang), [], "6"),
                    (F.ETRE_AVOIR, self.stel(F.ETRE_AVOIR, zin("Mon grand-père", 2, "il", "avoir", "septante ans.",
                                                               nl="Mijn opa is zeventig jaar.", kies_ww=True)),
                     ["2"], "6"),
                    (F.TABEL, lambda: tabel, [], "6")]
        for o, maak, toetsen, _ in gevallen:
            for h, b in ((30, 120), (40, 120)):
                with self.subTest(o=o.id, grootte=(h, b)):
                    scherm, _ = self.speel_vast(o, maak, toetsen, hoogte=h, breedte=b)
                    for beeld in scherm.beelden:
                        self.assertLessEqual(len(beeld.splitlines()), h)
                        for regel in beeld.splitlines():
                            self.assertLessEqual(len(regel), b, regel)


if __name__ == "__main__":
    unittest.main()
