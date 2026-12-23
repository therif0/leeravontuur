"""F4 · 0.69: Frans › Werkwoorden (de nabije toekomst en de passé composé): de lijst (tijden, deelwoord, hulp),
nakijken en de denkfouten, Welke tijd? (de valkuilen), Omzetten, de schermen (stap voor stap, j' aan het gat)."""

import random
import unittest

from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
from leeravontuur.kern import leerlijnen
from leeravontuur.kern.frans import tijden as T
from leeravontuur.kern.frans import werkwoorden as F
from leeravontuur.terminal import curriculum as CU

try:
    from .test_schermen import OK, Basis
except ImportError:
    from test_schermen import OK, Basis

TAB = 9


def tz(o, persoon, vnw, inf, rest, tijd, **x):
    return T.TijdZin(o, persoon, vnw, inf, rest, tijd, **x)


def niveaus(o):
    return list(leerlijnen.laad(o.id)["leerlijn"])


class TestLijst(unittest.TestCase):
    def test_deelwoord_en_hulp(self):
        for w in F.lijst()["werkwoorden"]:
            if w["groep"] == "er":
                self.assertEqual(w["deelwoord"], w["inf"][:-2] + "é")
            self.assertEqual(w["hulp"], "être" if w["inf"] in ("aller", "arriver") else "avoir", w["inf"])
        self.assertEqual([T.deelwoord(i) for i in ("être", "avoir", "faire", "aller")], ["été", "eu", "fait", "allé"])

    def test_tijden(self):
        for z in F.lijst()["vrij"]:
            self.assertIn("p", T.tijden(z))
            self.assertTrue(set(T.tijden(z)) <= set("pfc"), z)
        aimer = [z for z in F.lijst()["vrij"] if z["ww"] == "aimer"]
        self.assertTrue(all(T.tijden(z) == "p" for z in aimer))   # Hier, j'ai aimé le chocolat: niet

    def test_akkoord(self):
        self.assertEqual(T.akkoord("aller", 2, "elle"), ("allée",))
        self.assertEqual(T.akkoord("aller", 5, "elles"), ("allées",))
        self.assertEqual(T.akkoord("aller", 5, "ils"), ("allés",))
        self.assertEqual(set(T.akkoord("aller", 0, "je")), {"allé", "allée"})
        self.assertEqual(set(T.akkoord("aller", 3, "nous")), {"allés", "allées"})
        self.assertEqual(len(T.akkoord("arriver", 4, "vous")), 4)
        self.assertEqual(T.akkoord("manger", 2, "elle"), ("mangé",))

    def test_elke_vraag_op_elk_niveau(self):
        for o in T.ONDERWERPEN:
            for jaar in niveaus(o):
                for k in range(150):
                    v = o.maak(jaar, rng=random.Random(k))
                    with self.subTest(o=o.id, jaar=jaar, k=k):
                        self.assertLessEqual(len(v.tekst), 108, v.tekst)
                        self.assertTrue(o.nakijken(v, v.antwoord))
                        if v.invoer == "meerkeuze":
                            self.assertEqual(len(set(v.model.opties)), len(v.model.opties))
                            for x in v.model.opties:
                                if x != v.antwoord:
                                    self.assertFalse(o.nakijken(v, x), (v.tekst, x))
                                    self.assertTrue(o.diagnose(v, x), (v.tekst, x))   # elke foute keuze: waarom
                        else:
                            st = T.stappen(v.model, v.data["stap_voor_stap"])
                            self.assertEqual(st[-1].naam, "vorm")
                        for hoofd in ("Hier, Le ", "Hier, Mes ", "Hier, Ma ", "Demain, Le ", "Demain, Mes ",
                                      "Demain, Ma ", "Demain, Mon ", "Hier, Mon ", "Demain, Les ", "Hier, Les "):
                            self.assertNotIn(hoofd, v.tekst)

    def test_welke_tijd_zonder_tijdwoord(self):
        for k in range(200):
            v = T.WELKE_TIJD.maak("6", rng=random.Random(k))
            self.assertNotIn("Demain", v.tekst)
            self.assertNotIn("Hier", v.tekst)
            self.assertNotEqual(v.data["inf"], "chercher")   # je vais chercher = ook 'ik ga halen'
            self.assertEqual(v.model.opties, [T.TIJD_NAAM[t] for t in "pfc"])
        self.assertEqual(T.WELKE_TIJD.maak("5", rng=random.Random(1)).model.opties,
                         [T.TIJD_NAAM["p"], T.TIJD_NAAM["f"]])

    def test_spiekbrief_en_teksten(self):
        for tekst, _ in T._brief():
            self.assertLessEqual(len(tekst), 56, tekst)
        for t in T.TEKST.values():
            self.assertLessEqual(len(t), 112, t)
        self.assertEqual(set(T.DENKFOUTEN) >= {"fr_futur_infinitief", "fr_pc_akkoord", "fr_tijd_aller_plaats"}, True)

    def test_leerlijnen_en_menu(self):
        ids = [o.id for v in CU.VAKKEN for d in v.domeinen if d.id == "frans.werkwoorden" for o in d.onderwerpen]
        self.assertEqual(ids, [o.id for o in F.ONDERWERPEN + T.ONDERWERPEN] + ["frans.werkwoorden.gemengd"])  # F8
        self.assertLessEqual(len(ids), 10)


class TestNakijken(unittest.TestCase):
    def d(self, z, g):
        r = T.diagnose_vorm(z, g)
        return r and r[0]

    def test_futur(self):
        z = tz("nous", 3, "nous", "manger", "une pomme.", "f")
        self.assertEqual(z.tekst, "Demain, nous ___ une pomme. (manger)")
        self.assertTrue(T.nakijken(z, "allons manger"))
        self.assertTrue(T.nakijken(z, "nous allons manger"))
        self.assertEqual(self.d(z, "allons mange"), "fr_futur_infinitief")
        self.assertEqual(self.d(z, "allons mangé"), "fr_futur_infinitief")
        self.assertEqual(self.d(z, "allons"), "fr_futur_infinitief")
        self.assertEqual(self.d(z, "mangeons"), "fr_futur_zonder_aller")
        self.assertEqual(self.d(z, "vont manger"), "fr_ww_persoon")
        self.assertEqual(self.d(z, "avons mangé"), "fr_tijd_kijk")

    def test_pc_avoir(self):
        z = tz("je", 0, "je", "jouer", "au foot.", "c")
        # code-review: j' of je in de zin verklapt avoir of être, dus het gat neemt je mee (zoals j'aime in F3)
        self.assertEqual(z.tekst, "Hier, ___ au foot. (je + jouer)")
        self.assertTrue(T.nakijken(z, "j'ai joué"))
        self.assertFalse(T.nakijken(z, "ai joué"))
        self.assertEqual(self.d(z, "ai joué"), "fr_je_vergeten")
        self.assertEqual(self.d(z, "je ai joué"), "fr_je_elisie")
        self.assertEqual(self.d(z, "j'ai joue"), "fr_accent")
        self.assertEqual(self.d(z, "j'joué"), "fr_pc_hulpww")
        self.assertEqual(self.d(z, "j'ai jouer"), "fr_pc_deelwoord")
        self.assertEqual(self.d(z, "je suis joué"), "fr_pc_avoir_etre")
        self.assertEqual(self.d(z, "j'ai jouée"), "fr_pc_akkoord")
        self.assertEqual(self.d(z, "je vais jouer"), "fr_tijd_kijk")
        self.assertIn("elisie", [s.naam for s in T.stappen(z)])
        etre = tz("je", 0, "je", "aller", "à Namur.", "c")
        self.assertEqual(etre.zin, "Hier, ___ à Namur.")
        self.assertTrue(T.nakijken(etre, "je suis allée"))
        self.assertEqual(T.diagnose_vorm(etre, "j'suis allé")[1], T.TEKST["fr_je_geen_elisie"])
        self.assertNotIn("elisie", [s.naam for s in T.stappen(etre)])

    def test_stap_met_onderwerp(self):
        """code-review: het onderwerp mee typen in de stap van het eerste woord is ook juist (zoals in de laatste stap)."""
        z = tz("je", 0, "je", "jouer", "au foot.", "f")
        stap = next(s for s in T.stappen(z) if s.naam == "eerste")
        for g in ("vais", "je vais"):
            self.assertTrue(T.nakijken_stap(stap, g), g)
        self.assertEqual(T.diagnose_stap(z, stap, "je va")[0], "fr_ww_persoon")
        n = tz("Léa et Emma", 5, "elles", "aller", "à Bruxelles.", "f")
        stap = next(s for s in T.stappen(n) if s.naam == "eerste")
        self.assertTrue(T.nakijken_stap(stap, "elles vont") and T.nakijken_stap(stap, "léa et emma vont"))

    def test_keuze_na_aller_niet_altijd_de_eerste(self):
        """code-review: bij 'Wat komt er na aller?' staat de infinitief niet altijd op 1 (maar vast per zin)."""
        plaatsen = set()
        for inf in ("jouer", "manger", "parler", "regarder", "chercher", "aimer", "aider", "habiter", "travailler"):
            for persoon, vnw in enumerate(("je", "tu", "il", "nous", "vous", "ils")):
                z = tz(vnw, persoon, vnw, inf, "le chat.", "f")
                stap = next(s for s in T.stappen(z) if s.naam == "tweede")
                self.assertEqual(stap.opties[stap.juist], inf)
                self.assertEqual(stap, next(s for s in T.stappen(z) if s.naam == "tweede"))   # vast
                plaatsen.add(stap.juist)
        self.assertEqual(plaatsen, {0, 1, 2})

    def test_welke_tijd_herhaalt_de_tijd(self):
        """code-review: de sleutel van Welke tijd? geeft de tijd terug (herhalen en de gewichten)."""
        for jaar in ("5", "6"):
            v = T.WELKE_TIJD.maak(jaar, rng=random.Random(3))
            self.assertEqual(T.WELKE_TIJD.onderwerp_van_sleutel(v.sleutel), f"fwk/{v.data['tijd']}")

    def test_pc_etre_akkoord(self):
        streng = tz("Léa", 2, "elle", "aller", "à Namur.", "c", streng=True)
        self.assertEqual(streng.tekst, "Hier, Léa ___ à Namur. (aller)")
        self.assertTrue(T.nakijken(streng, "est allée"))
        self.assertEqual(self.d(streng, "est allé"), "fr_pc_akkoord")
        self.assertEqual(self.d(streng, "a allé"), "fr_pc_avoir_etre")
        zacht = tz("Léa", 2, "elle", "aller", "à Namur.", "c")   # 6de: juist, de uitleg zegt het
        self.assertTrue(T.nakijken(zacht, "est allé"))
        self.assertTrue(any("allée" in r for r in T.uitleg(zacht)))
        je = tz("je", 0, "je", "arriver", "en retard.", "c", streng=True)
        self.assertEqual(je.zin, "Hier, ___ en retard.")
        self.assertTrue(T.nakijken(je, "je suis arrivé") and T.nakijken(je, "je suis arrivée"))

    def test_stap_deelwoord_accent(self):
        """tmux: cherche bij de stap van het deelwoord is een vergeten accent ("Bijna!"), niet de regel van -er."""
        z = tz("je", 0, "je", "chercher", "le chat.", "c")
        stap = next(s for s in T.stappen(z) if s.naam == "tweede")
        self.assertEqual(T.diagnose_stap(z, stap, "cherche")[0], "fr_accent")
        self.assertEqual(T.diagnose_stap(z, stap, "chercher")[0], "fr_pc_deelwoord")

    def test_pc_onregelmatig(self):
        z = tz("tu", 1, "tu", "faire", "du vélo.", "c")
        self.assertTrue(T.nakijken(z, "as fait"))
        self.assertEqual(self.d(z, "as faisé"), "fr_pc_onregelmatig")
        self.assertEqual(self.d(z, "as faire"), "fr_pc_deelwoord")
        self.assertNotIn("-é", T.diagnose_vorm(z, "as faire")[1])   # bij faire geen regel van -er

    def test_spelling_1990(self):
        z = tz("il", 2, "il", "diner", "à midi.", "c")
        nu = F.FrZin("il", 2, "il", "diner", "à midi.")
        for d in ("din", "dîn"):
            self.assertTrue(T.nakijken(z, f"a {d}é"))
            self.assertTrue(F.nakijken(nu, f"{d}e"))

    def test_wat_bewaard_is_heet_nog_diner_met_een_dakje(self):
        """De groep in de herhaalbak en de antwoorden: fw/dîner/2 (een id verandert nooit), het kind ziet diner."""
        for o, groep in ((F.ER, "fw/dîner/2"), (F.TABEL, "fwt/dîner"), (T.PASSE_COMPOSE, "fpc/dîner/2")):
            groep = f"{o.prefix}/" + groep.split("/", 1)[1]
            for seed in range(5):
                v = o.maak("6", rng=random.Random(seed), data={"onderwerp": groep})
                self.assertEqual(v.data["onderwerp"], groep)
                self.assertEqual(v.data["inf"], "diner")
        oud = F.FrZin("il", 2, "il", "dîner", "à midi.")   # een lopende reeks van vóór 1.36.0
        self.assertTrue(F.nakijken(oud, "dine"))

    def test_hoofdletter_na_het_tijdwoord(self):
        self.assertEqual(tz("Mes parents", 5, "ils", "jouer", "aux cartes.", "f").zin,
                         "Demain, mes parents ___ aux cartes.")
        self.assertEqual(tz("Lucas", 2, "il", "jouer", "aux cartes.", "f").zin, "Demain, Lucas ___ aux cartes.")

    def test_welke_tijd_valkuilen(self):
        for k in range(300):
            v = T.WELKE_TIJD.maak("6", rng=random.Random(k))
            if v.data["tijd"] == "p" and v.data["inf"] == "aller":
                self.assertEqual(T.WELKE_TIJD.diagnose(v, T.TIJD_NAAM["f"])[0], "fr_tijd_aller_plaats")
            if v.data["tijd"] == "p" and v.data["inf"] == "avoir":
                self.assertEqual(T.WELKE_TIJD.diagnose(v, T.TIJD_NAAM["c"])[0], "fr_tijd_geen_deelwoord")

    def test_omzetten(self):
        v = T.OMZETTEN.maak("5", rng=random.Random(3))
        z = T.zin_van(v)
        self.assertTrue(z.boven.startswith("Zet om: "))
        self.assertEqual(z.tijd, "f")
        self.assertNotIn("Demain", z.boven)   # de bronzin staat in de tegenwoordige tijd
        w = tz("je", 0, "je", "aider", "le prof.", "f", van="p")
        self.assertEqual(w.boven, "Zet om: J'aide le prof.")
        self.assertEqual(w.zin, "Demain, je ___ le prof.")

    def test_herhaling(self):
        v = T.PASSE_COMPOSE.maak("6", rng=random.Random(2))
        g = T.PASSE_COMPOSE.onderwerp_van_sleutel(v.sleutel)
        self.assertEqual(g, v.data["onderwerp"])
        w = T.PASSE_COMPOSE.maak_herhaling({"onderwerp": g}, "6")
        self.assertEqual((w.data["inf"], T.zin_van(w).persoon), (v.data["inf"], T.zin_van(v).persoon))
        T.PASSE_COMPOSE.maak_herhaling({"onderwerp": "fwc/xyz/9"}, "6")   # oude of vreemde data: geen crash
        T.WELKE_TIJD.maak_herhaling({"onderwerp": "fwk/x"}, "6")


class TestScherm(Basis):
    def stel(self, o, z, vorm="typ", jaar="6"):
        return lambda: o.stel(z, o.parameters(jaar), random.Random(0), vorm)

    def test_futur_stap_voor_stap(self):
        z = tz("nous", 3, "nous", "jouer", "au foot.", "f")
        nr = next(s for s in T.stappen(z) if s.naam == "tweede").opties.index("jouer") + 1
        # wie: nous (4) · aller: allons · na aller: jouer · alles
        scherm, a = self.speel_vast(T.FUTUR, self.stel(T.FUTUR, z),
                                    ["4", *"allons", OK, str(nr), *"allons jouer", OK])
        self.assertTrue(self.ergens(scherm, "Demain, nous ___ au foot."))
        self.assertTrue(self.ergens(scherm, "Qu'est-ce qui vient après aller?"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_pc_met_j(self):
        z = tz("je", 0, "je", "manger", "une pomme.", "c")
        scherm, a = self.speel_vast(T.PASSE_COMPOSE, self.stel(T.PASSE_COMPOSE, z),
                                    ["1", "1", *"ai", OK, *"mange'", OK, "2", *"j'ai mange'", OK])
        self.assertTrue(self.ergens(scherm, "Hier, ___ une pomme.  (je + manger)"))
        self.assertTrue(self.ergens(scherm, "JE OF J'?") or self.ergens(scherm, "commence par une voyelle"))
        self.assertTrue(self.ergens(scherm, "Avoir ou être"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_omzetten_toont_de_bronzin(self):
        z = tz("Léa", 2, "elle", "aller", "à la mer.", "c", van="p")
        scherm, a = self.speel_vast(T.OMZETTEN, self.stel(T.OMZETTEN, z), [TAB, *"est alle'e", OK])
        self.assertTrue(self.ergens(scherm, "Transforme: Léa va à la mer."))
        self.assertTrue(a and a[0]["juist"], a)

    def test_welke_tijd(self):
        v = T.WELKE_TIJD.maak("6", rng=random.Random(5))
        scherm, a = self.speel_vast(T.WELKE_TIJD, lambda: v, ["abc"[v.model.opties.index(v.antwoord)]])
        self.assertTrue(self.ergens(scherm, "Welke tijd?"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_past_op_elke_grootte(self):
        lang = tz("Ma sœur et moi", 3, "nous", "arriver", "à huit heures.", "c", van="f")
        for h, b in ((30, 120), (40, 120)):
            with self.subTest(grootte=(h, b)):
                scherm, _ = self.speel_vast(T.OMZETTEN, self.stel(T.OMZETTEN, lang), ["4"], hoogte=h, breedte=b)
                for beeld in scherm.beelden:
                    self.assertLessEqual(len(beeld.splitlines()), h)
                    for regel in beeld.splitlines():
                        self.assertLessEqual(len(regel), b, regel)


if __name__ == "__main__":
    unittest.main()
