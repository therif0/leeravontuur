"""Schermen 1.0, fase 6 (beta): Taal in vakken (terminal/beta_taal.py), alleen met LEERAVONTUUR_BETA=1. 6a = Zinsdelen,
6b = Werkwoordspelling. Vraag (de opdracht, het werk, de melding, de hint; Tab in de rand), Tip, de leerstof, het
maatje en Stappen. De gewone schermen blijven zoals ze waren (tests/test_taal_scherm.py, test_taal_werkwoorden.py)."""

import curses
import random
from unittest import mock

from leeravontuur.terminal import beta
from leeravontuur.kern.taal import werkwoorden as W
from leeravontuur.terminal.curriculum.taal import WERKWOORDSPELLING, ZINSONTLEDING
from leeravontuur.terminal.oefenaar import Oefenaar

from test_beta import MetBeta
from test_schermen import ESC, F1, OK, Basis, naar
from test_taal_scherm import EMMA, GROOT, GROOT_JUIST, JUF, OMA, OMA_JUIST, ONDERWERP, vaste_zin
import test_taal_werkwoorden as TW
from test_taal_werkwoorden import FIETS, FIETS_JUIST, GEFIETST, LIEP, NU, ONDERWERPEN, WORD

L, R = curses.KEY_LEFT, curses.KEY_RIGHT
SP, TAB = " ", "\t"


class TestZinsdelenInVakken(Basis):

    def speel_zin(self, haakjes, toetsen, aan="1", niveau=OK, **opties):
        with MetBeta(aan), vaste_zin(haakjes):
            return self.speel([*naar(ONDERWERP, "Enter", niveau=niveau), *toetsen, *[ESC] * 6], **opties)

    def laatste(self, scherm, tekst):
        return next(b for b in reversed(scherm.beelden) if tekst in b)

    def test_keuze(self):
        self.assertIn(ZINSONTLEDING, beta.DOMEINEN)
        with MetBeta("1"):
            self.assertIs(beta.oefenaar_klasse(ZINSONTLEDING), beta.BetaOefenaar)
        with MetBeta(None):
            self.assertIs(beta.oefenaar_klasse(ZINSONTLEDING), Oefenaar)

    def test_bewaard_zoals_op_het_gewone_scherm(self):
        """Dezelfde toetsen geven met en zonder beta dezelfde bewaarde antwoorden: meteen juist, fout met een tip en
        een tweede kans, twee keer fout (de uitleg), Tab heen en terug, vrij kleuren."""
        toetsen = [*OMA_JUIST, OK,
                   OK, F1, F1, R, OK, *OMA_JUIST[2:], OK,
                   OK, OK, *OMA_JUIST[2:], OK,
                   R, OK, TAB, TAB, *OMA_JUIST[2:], OK,
                   TAB, R, "p", R, "o", R, SP, "l", R, SP, "m", OK, OK, OK]
        velden = ("vraag", "gegeven", "juist", "diagnose", "hulp", "extra", "verwacht", "vaardigheid", "modus")
        uit = []
        for aan in ("1", None):
            self.tearDown()
            self.setUp()
            scherm, app = self.speel_zin(OMA, toetsen, aan=aan)
            uit.append([{k: r[k] for k in velden} for r in app.opslag.antwoorden(app.kind.id)])
            self.assertEqual(self.ergens(scherm, "╭─┤ Stappen ├"), aan == "1")
        self.assertEqual([r["juist"] for r in uit[0]], [1, 1, 0, 1, 0])
        self.assertEqual(uit[0], uit[1])

    def test_vakken_stappen_en_de_spiekbrief_bij_de_stap(self):
        scherm, _ = self.speel_zin(OMA, [R, OK])
        begin = next(b for b in scherm.beelden if "╭─┤ Stappen ├" in b)
        for tekst in ("Stap 1 van 4: Zoek de persoonsvorm (pv).", "▸ 1  pv", "┤ Tab vrij ├", "╭─┤ Tip ├",
                      "F1 = tip 1 van 2, daarna de leerstof.", "▸ DE PERSOONSVORM (pv)", "┤ Maatje ├",
                      "Morgen  geeft  oma"):
            self.assertIn(tekst, begin)
        beeld = self.laatste(scherm, "Stap 2 van 4")
        for tekst in ("✔ 1  pv", "geeft", "▸ 2  o", "✔ pv: geeft.", "▸ HET ONDERWERP (o)"):
            self.assertIn(tekst, beeld)

    def test_tab_in_de_rand_klikbaar(self):
        scherm, _ = self.speel_zin(OMA, [("klik_op", 9)])
        beeld = self.laatste(scherm, "Kleur de zinsdelen.")
        for tekst in ("┤ Tab stappen ├", "vrij kleuren", "P  pv", "M  mv"):
            self.assertIn(tekst, beeld)

    def test_tips_in_het_vak_tip_dan_de_spiekbrief(self):
        scherm, _ = self.speel_zin(OMA, [F1, F1, F1])
        self.assertIn("Maak er een vraag van", self.laatste(scherm, "┤ Tip 1 van 2 ├"))
        tip2 = self.laatste(scherm, "┤ Tip 2 van 2 ├")
        self.assertIn("┤ F1 leerstof ├", tip2)
        self.assertIn("Nog eens F1: de", " ".join(tip2.split()))
        self.assertTrue(self.ergens(scherm, "› Leerstof"))  # F1 na de laatste tip: de hele spiekbrief

    def test_na_het_nakijken_de_ontleding_en_de_uitleg(self):
        scherm, _ = self.speel_zin(OMA, [OK, OK, *OMA_JUIST[2:]])
        beeld = self.laatste(scherm, "Zo ontleed je deze zin:")
        for tekst in ("✘ Niet juist.", "╭─┤ Wat ging er mis? ├", "Niet gevonden: pv.", "✘ 1  pv", "✔ 2  o",
                      "[Enter] volgende vraag"):
            self.assertIn(tekst, beeld)
        self.assertNotIn("Het juiste antwoord is", beeld)  # de ontleding staat er in kleur
        scherm, _ = self.speel_zin(OMA, OMA_JUIST)
        beeld = self.laatste(scherm, "Zo ontleed je deze zin:")
        self.assertIn("╭─┤ Goed! ├", beeld)
        self.assertIn("Elk zinsdeel juist, meteen!", beeld)

    def test_makkelijk_eerst_verdelen(self):
        scherm, _ = self.speel_zin(JUF, [R, SP, R, SP, OK], niveau="1")
        self.assertIn("▸ 1  verdelen", next(b for b in scherm.beelden if "Verdeel de zin" in b))
        beeld = self.laatste(scherm, "Stap 2 van 3")
        self.assertIn("✔ 1  verdelen", beeld)
        self.assertIn("✔ Zo is de zin goed verdeeld.", beeld)

    def test_twee_persoonsvormen(self):
        scherm, app = self.speel_zin(GROOT, GROOT_JUIST, niveau="3")
        self.assertTrue(self.ergens(scherm, "Stap 1 van 3: Zoek alle persoonsvormen (2)."))
        begin = next(b for b in scherm.beelden if "Stap 1 van 3" in b)
        self.assertIn("▸ ZINNEN MET TWEE PERSOONSVORMEN", begin)
        self.assertIn("bij ‘ligt’", begin)
        self.assertTrue(self.ergens(scherm, "Elk zinsdeel juist, meteen!"))
        self.assertTrue(app.opslag.recente_antwoorden(app.kind.id, "taal.zinsontleding", 5)[0]["juist"])
        scherm, _ = self.speel_zin(EMMA, [TAB], niveau="3")
        self.assertTrue(self.ergens(scherm, "Kleur alle persoonsvormen en hun onderwerp."))

    def test_examen_niets_verklappen(self):
        from leeravontuur.kern import reeks
        with mock.patch.object(reeks.Hulp, "ALLES", reeks.Hulp.EXAMEN):
            scherm, app = self.speel_zin(OMA, [OK, *OMA_JUIST[2:]])
        beeld = self.laatste(scherm, "Je antwoord is bewaard.")
        beeld = "\n".join(beeld.splitlines()[2:])  # de kop (de reeks) hoort niet bij de zin
        for tekst in ("✔", "✘", "Zo ontleed", "Wat ging er mis?", "[F1]", "┤ Leerstof ├"):
            self.assertNotIn(tekst, beeld)
        self.assertIn("· 1  pv", beeld)
        self.assertEqual(len(app.opslag.antwoorden(app.kind.id)), 1)

    def test_een_lange_zin_breekt_af(self):
        lang = ("[bwb Na de lange vakantie aan de zee] [pv brachten] [o de vrolijke kinderen van de klas] "
                "[mv hun juf] [lv een grote doos met schelpen]")
        scherm, _ = self.speel_zin(lang + ".", [*[R] * 7, OK])
        beeld = self.laatste(scherm, "Stap 2 van")
        rijen = beeld.splitlines()
        self.assertTrue(all(len(r) <= 80 for r in rijen))
        tekst = " ".join(" ".join(r.strip("│ ").split()) for r in rijen)
        self.assertIn("schelpen.", tekst)

    def test_past_op_elke_grootte_op_elk_niveau(self):
        """Willekeurige zinnen op elk niveau, met tips, fouten (de uitleg) en na het nakijken: geen tekst over de randen
        van links en de rechterkolom, en Tip heeft minstens één rij."""
        from leeravontuur.terminal import indeling as I
        rand = set("│╭╮╰╯├┤─ ")
        for niveau in ("1", OK, "3", "4"):
            for h, w in ((24, 80), (40, 120), (67, 240)):
                with self.subTest(niveau=niveau, maat=(h, w)):
                    self.tearDown()
                    self.setUp()
                    random.seed(7)
                    with MetBeta("1"):
                        scherm, app = self.speel([*naar(ONDERWERP, "Enter", niveau=niveau), *[F1, SP, OK, R, OK, OK] * 30,
                                                  *[ESC] * 6], hoogte=h, breedte=w)
                    self.assertGreaterEqual(len(app.opslag.antwoorden(app.kind.id)), 4)
                    ind = I.oefenscherm(h, w, maatje=True)
                    kolommen = {ind.links.x, ind.links.rechts - 1, ind.maatje.x, ind.maatje.rechts - 1}
                    beelden = [b for b in scherm.beelden if "╭─┤ Stappen ├" in b]
                    self.assertGreater(len(beelden), 40)
                    for b in beelden:
                        rijen = b.splitlines()
                        self.assertTrue(all(len(r) <= w for r in rijen))
                        for y in range(ind.blok.y + (3 if ind.groot else 1), ind.blok.onder):
                            for x in kolommen:
                                self.assertIn(rijen[y][x], rand, f"rij {y}, kolom {x}:\n{b}")
                        if "[F1]" in b:
                            tip = next(i for i, r in enumerate(rijen) if "╭─┤ Tip" in r)
                            self.assertNotIn("╰", rijen[tip + 1][ind.links.x:ind.links.x + 3])

    def test_zonder_beta_het_gewone_scherm(self):
        scherm, _ = self.speel_zin(OMA, OMA_JUIST, aan=None)
        self.assertFalse(self.ergens(scherm, "╭─┤ Stappen ├"))
        self.assertTrue(self.ergens(scherm, "Elk zinsdeel juist, meteen!"))


BS = "\b"


class TestWerkwoordInVakken(Basis):
    """6b: Werkwoordspelling in vakken (werk/werkwoord-scherm.md, de 7 aanbevelingen, de vader 5/12)."""

    def speel_zin(self, z, toetsen, aan="1", niveau=OK, **opties):
        with MetBeta(aan):
            return TW.TestHetScherm.speel_zin(self, z, [*toetsen, *[ESC] * 6], niveau=niveau, **opties)

    def laatste(self, scherm, tekst):
        return next(b for b in reversed(scherm.beelden) if tekst in b)

    def test_keuze(self):
        self.assertIn(WERKWOORDSPELLING, beta.DOMEINEN)
        with MetBeta("1"):
            self.assertIs(beta.oefenaar_klasse(WERKWOORDSPELLING), beta.BetaOefenaar)

    def test_bewaard_zoals_op_het_gewone_scherm(self):
        """Dezelfde toetsen geven met en zonder beta dezelfde bewaarde antwoorden, in elk onderwerp: meteen juist, een
        fout in de vorm (tweede kans), twee keer fout, een fout in een stap, Tab (meteen typen)."""
        reeksen = [
            (FIETS, [*FIETS_JUIST, OK,
                     "1", *"fiets", OK, "j", *"fietsde", OK, BS, BS, *"te", OK, OK,
                     "1", *"fiets", OK, "j", *"fietsde", OK, OK, OK,
                     "1", *"fietsen", OK, BS, BS, "s", OK, "j", *"fietste", OK, OK,
                     TAB, *"fietste", OK, OK]),
            (NU, [OK, curses.KEY_RIGHT, OK, "2", "1", *"fietst", OK, *"e", OK, OK,
                  ("klik_op", ("woord", 1)), "1", *"fietste", OK, OK]),
            (GEFIETST, [*"fiets", OK, "j", *"gefietst", OK, OK, *"fiets", OK, "n", *"gefietsd", OK, OK, OK]),
            (LIEP, ["1", *"loopte", OK, F1, F1, *[BS] * 6, *"liep", OK, OK]),
            (WORD, ["2", *"word", OK, "2", "1", *"word", OK, OK]),
        ]
        velden = ("vraag", "gegeven", "juist", "diagnose", "hulp", "extra", "verwacht", "vaardigheid", "modus")
        for z, toetsen in reeksen:
            with self.subTest(z.inf):
                uit = []
                for aan in ("1", None):
                    self.tearDown()
                    self.setUp()
                    scherm, app = self.speel_zin(z, toetsen, aan=aan)
                    uit.append([{k: r[k] for k in velden} for r in app.opslag.antwoorden(app.kind.id)])
                    self.assertEqual(self.ergens(scherm, "╭─┤ Stappen ├"), aan == "1")
                self.assertTrue(uit[0])
                self.assertEqual(uit[0], uit[1])

    def test_stappen_kofschip_en_de_leerstof_bij_de_stap(self):
        scherm, _ = self.speel_zin(FIETS, ["1", *"fiets", OK])
        begin = next(b for b in scherm.beelden if "╭─┤ Stappen ├" in b)
        for tekst in ("Stap 1 van 4: Is het onderwerp één, of meer dan één?", "Gisteren ___ Noor in het park.",
                      "1  één", "▸ 1  één of meer", "  4  vorm", "┤ Tab meteen typen ├", "'t  k o f s c h i p",
                      "F1 = tip 1 van", "┤ Maatje ├"):
            self.assertIn(tekst, begin)
        beeld = self.laatste(scherm, "Stap 3 van 4")
        for tekst in ("✔ 1  één of meer", "✔ 2  stam", "fiets", "▸ 3  't kofschip", "Zonder -en: ‘fiets’.",
                      "1  ja: -te of -ten", "▸ 'T KOFSCHIP"):
            self.assertIn(tekst, beeld)
        self.assertFalse(self.ergens(scherm, "✔ één · stam"))  # de regel "gevonden" staat nu in Stappen

    def test_zet_in_de_verleden_tijd_nu_en_toen(self):
        scherm, _ = self.speel_zin(NU, [curses.KEY_RIGHT, OK, "1"])
        zoek = next(b for b in scherm.beelden if "Stap 1 van 3" in b)
        self.assertIn("Nu:    Daarna  fietst  Noor", zoek)
        self.assertIn("▀▀▀▀", zoek)
        beeld = self.laatste(scherm, "Stap 3 van 3")
        self.assertIn("Toen:  Daarna", beeld)
        for tekst in ("✔ 1  pv", "fietst", "✔ 2  zwak/sterk", "▸ 3  vorm"):
            self.assertIn(tekst, beeld)
        self.assertNotIn("Verleden tijd:", beeld)

    def test_tab_in_de_rand_klikbaar_en_meteen_typen_zonder_stappen(self):
        scherm, _ = self.speel_zin(FIETS, [("klik_op", 9)])
        beeld = self.laatste(scherm, "Typ de juiste vorm van ‘fietsen’.")
        self.assertIn("┤ Tab stappen ├", beeld)
        self.assertNotIn("╭─┤ Stappen ├", beeld)  # meteen typen: het maatje krijgt de hele kolom
        self.assertNotIn("k o f s c h i p", beeld)
        scherm, _ = self.speel_zin(FIETS, [*"fietste", OK], niveau="3")  # Moeilijk: altijd meteen, geen Tab
        self.assertFalse(self.ergens(scherm, "╭─┤ Stappen ├"))
        self.assertFalse(self.ergens(scherm, "Tab "))
        self.assertTrue(self.ergens(scherm, "Meteen juist!"))

    def test_na_een_fout_jij_schreef_de_zin_en_de_uitleg(self):
        scherm, _ = self.speel_zin(FIETS, ["1", *"fiets", OK, "j", *"fietsde", OK, OK])
        beeld = self.laatste(scherm, "Wat ging er mis? ├")
        for tekst in ("✘ Niet juist.", "Jij schreef: ‘fietsde’", "De zin met de juiste vorm:",
                      "Gisteren fietste Noor in het park.", "╭─┤ Wat ging er mis? ├", "Zo vind je de vorm:",
                      "✘ 4  vorm", "fietste", "[Enter] volgende vraag"):
            self.assertIn(tekst, beeld)
        self.assertNotIn("Het juiste antwoord is", beeld)
        scherm, _ = self.speel_zin(FIETS, FIETS_JUIST)
        beeld = self.laatste(scherm, "De zin met de juiste vorm:")
        self.assertIn("Meteen juist!", beeld)
        self.assertIn("✔ 4  vorm", beeld)
        self.assertNotIn("Jij schreef", beeld)

    def test_examen_niets_verklappen(self):
        from leeravontuur.kern import reeks
        with mock.patch.object(reeks.Hulp, "ALLES", reeks.Hulp.EXAMEN):
            scherm, app = self.speel_zin(FIETS, ["1", *"fiets", OK, "j", *"fietsde", OK])
        beeld = self.laatste(scherm, "Je antwoord is bewaard.")
        beeld = "\n".join(beeld.splitlines()[2:])  # de kop (de reeks) hoort niet bij de vraag
        for tekst in ("✔", "✘", "fietste", "De zin met", "Wat ging er mis?", "[F1]", "┤ Leerstof ├"):
            self.assertNotIn(tekst, beeld)
        self.assertIn("Jij schreef: ‘fietsde’", beeld)
        self.assertEqual(len(app.opslag.antwoorden(app.kind.id)), 1)

    def test_een_lange_zin_breekt_af(self):
        lang = W.WwZin("Gisteren na school", "Noor met haar fiets in het park.", "fietsen", "vt", "hij", "Noor",
                       "fietste", "inversie")  # 65 tekens (W.BREED = 66): breder dan Vraag op 80×24
        scherm, _ = self.speel_zin(lang, ["1", *"fiets", OK, "j", *"fiets"])
        beeld = self.laatste(scherm, "Stap 4 van 4")
        rijen = beeld.splitlines()
        self.assertTrue(all(len(r) <= 80 for r in rijen))
        self.assertTrue(all(r[59] in "│╮╯" for r in rijen[2:12]), beeld)  # niets over de rand van Vraag
        links = [r[:60] for r in rijen]
        tekst = " ".join(" ".join(r.strip("│ ").split()) for r in links)
        self.assertIn("park. (fietsen)", tekst)

    def test_past_op_elke_grootte_op_elk_niveau(self):
        """Willekeurige vragen in elk onderwerp, op elk niveau, met tips, keuzes, typen, Tab en na het nakijken: geen
        tekst over de randen van links en de rechterkolom, en Tip heeft minstens één rij."""
        from leeravontuur.terminal import indeling as I
        rand = set("│╭╮╰╯├┤─ ")
        pool = [F1, "1", "2", "j", "n", OK, OK, TAB, curses.KEY_RIGHT, curses.KEY_DOWN, *"kookte", BS]
        for o in ONDERWERPEN:
            for niveau in ("1", OK, "3"):
                for h, w in ((24, 80), (40, 120), (67, 240)):
                    with self.subTest(o=o.id, niveau=niveau, maat=(h, w)):
                        self.tearDown()
                        self.setUp()
                        rng = random.Random(len(o.id) + h)
                        random.seed(h)
                        toetsen = [rng.choice(pool) for _ in range(120)]
                        with MetBeta("1"):
                            scherm, app = self.speel([*naar(o.id, "Enter", niveau=niveau), *toetsen, *[ESC] * 6],
                                                     hoogte=h, breedte=w)
                        ind = I.oefenscherm(h, w, maatje=True)
                        kolommen = {ind.links.x, ind.links.rechts - 1, ind.maatje.x, ind.maatje.rechts - 1}
                        beelden = [b for b in scherm.beelden if "╭─┤ Vraag" in b]
                        self.assertGreater(len(beelden), 20)
                        for b in beelden:
                            rijen = b.splitlines()
                            self.assertTrue(all(len(r) <= w for r in rijen))
                            for y in range(ind.blok.y + (3 if ind.groot else 1), ind.blok.onder):
                                for x in kolommen:
                                    self.assertIn(rijen[y][x], rand, f"rij {y}, kolom {x}:\n{b}")
                            if "[F1]" in b:
                                tip = next(i for i, r in enumerate(rijen) if "╭─┤ Tip" in r)
                                self.assertNotIn("╰", rijen[tip + 1][ind.links.x:ind.links.x + 3])
