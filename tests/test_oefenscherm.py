"""De nieuwe schermen (schermen 1.0, werk/afgewerkt/schermen.md): de oefeningen in vakken (sinds 0.39.0 altijd).
Fase 2: Cijferen (rooster en staartdeling). Fase 3: de vragen met een gewoon antwoordvak (Getallen, Hoofdrekenen,
Breuken en procenten, Meten, Tijd/geld/snelheid), met klad, tips, spiekbrief, tweede kans en Rustig (F3).
Fase 4a: een model, de getallenlijn (aanduiden, met zoom) en het digitale klokje in het vak Vraag.
Fase 4b: de invoer-objecten (breukbalk, honderdveld, schatkaart, wijzers) en Eenheden omzetten in het vak Vraag."""

import curses
import json
import os
import random
import unittest
from unittest import mock

from leeravontuur.kern.onderwerp import ONDERWERPEN
from leeravontuur.terminal import oefenscherm as OS
from leeravontuur.terminal import vraag_gewoon as VG
from leeravontuur.terminal import vraag_object as VO
from leeravontuur.terminal import curriculum as CU
from leeravontuur.terminal.nepscherm import NepKlokvenster
from leeravontuur.terminal.oefenaar import Oefenaar

from hulp import vraagbeeld
from test_getallen import aanduid_vraag
from test_schermen import ESC, F1, OK, Basis, naar

TAB = 9
F3 = curses.KEY_F3


VROEGER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vast", "bewaard_vroeger.json")


def zoals_vroeger(test, sleutel, bewaard):
    """De nieuwe schermen bewaren hetzelfde als de oude schermen vroeger: wat die bewaarden, is vastgelegd in 0.39.0,
    toen ze er nog waren (tests/vast/bewaard_vroeger.json, per test en geval). Zo blijft dat bewaakt zonder de oude
    code."""
    with open(VROEGER, encoding="utf-8") as f:
        verwacht = json.load(f)[sleutel]
    test.assertEqual(_zonder_leerstof(json.loads(json.dumps(bewaard))), verwacht)


def _zonder_leerstof(x):
    """Hoe ver de leerstof open stond (ls_…, sinds 1.39.0) komt er alleen bij: al de rest moet gelijk blijven."""
    if isinstance(x, list):
        return [_zonder_leerstof(y) for y in x]
    if not isinstance(x, dict) or not x.get("extra"):
        return x
    extra = {k: w for k, w in json.loads(x["extra"]).items() if not k.startswith("ls_")}
    return {**x, "extra": json.dumps(extra, ensure_ascii=False) if extra else None}


def met_blad(oid):
    """Dit onderwerp met het hele blad naast de vraag, zoals een onderwerp zonder les: om het vak Leerstof zelf te testen."""
    return mock.patch.object(type(ONDERWERPEN[oid]), "steun", {})


def zonder_nieuwe_soorten():
    """De onderwerpen zoals vóór 0.48 (zonder de vragen van rekenen met inzicht en schatten zonder verhaal, en zonder
    de nieuwe soorten van breuken en procenten van 0.49, van de klok, tijd en geld van 0.50, het assenstelsel in
    het 5de en 6de leerjaar van 0.51, de route van 0.52, de getallenrelaties en de foutenjager bij × en : van 0.53,
    de rasterveld-soorten van 0.54): voor de
    tests die met een vast zaad precies de vragen van vroeger verwachten."""
    from contextlib import ExitStack
    from leeravontuur.kern.wiskunde import hoofdrekenen as H, vraagstukken as VS
    stapel = ExitStack()
    from leeravontuur.kern.wiskunde import cijferen as C, inzicht as I
    from leeravontuur.kern.wiskunde import breuken as B, getallen as G, procenten as P
    from leeravontuur.kern.wiskunde import grootheden as TG, klok as KL, meetkunde as MK
    nieuw = set(I.SPLITS_SOORTEN)
    nieuw_50 = {"dagdeel", "anker", "weekdag", "kalender", "eeuw", "stukken", "winst"}
    nieuw_49 = {*B.HERKEN_NIEUW, "nat_deel"}
    for o, uit in ((VS.SCHATTEN, lambda p: {"zonder_verhaal": 0}), (H.PLUSMIN, lambda p: {"handig": []}),
                   (H.TAFELS, lambda p: {"soorten": ["tafel"]}), (C.OPTELLEN, lambda p: {"foutenjager": 0}),
                   (C.AFTREKKEN, lambda p: {"foutenjager": 0}),
                   (H.SPLITSEN, lambda p: {"soorten": [s for s in p["soorten"] if s not in nieuw]}),
                   # 0.49: breuken en procenten
                   (G.GETALLENLIJN, lambda p: {"door_elkaar": 0,  # 0.54: de figuurpatronen
                                               "soorten": [s for s in p["soorten"] if s != "figuur"]}),
                   *((o, lambda p: {"soorten": [s for s in p["soorten"] if s not in nieuw_49 | {"maal_raster"}]})
                     for o in (B.HERKENNEN, B.BREUK_VAN, P.PROCENT_VAN)),  # 0.54: breuk × breuk op het rooster
                   # 0.50: de klok (en in het 3de leerjaar weer per 5 minuten), tijd en geld
                   *((o, lambda p: {"soorten": [s for s in p["soorten"] if s not in nieuw_50],
                                    **({"stap": 5} if p.get("stap") == 1 and p.get("max_duur") == 60 else {})})
                     for o in (KL.KLOK, TG.TIJD, TG.GELD)),
                   # 0.51: het assenstelsel al vanaf het 5de leerjaar (vroeger alleen in het 1ste middelbaar);
                   # 0.52: de route
                   (MK.COORDINATEN, lambda p: {"soorten": [s for s in p["soorten"] if not s.endswith("route") and
                                                           (p["assen"] == 5 or not s.startswith("assen"))]}),
                   # 0.53: de getallenrelaties
                   (G.PLAATSWAARDE, lambda p: {"soorten": [s for s in p["soorten"] if s not in G.RELATIE_SOORTEN]}),
                   # 0.53: de foutenjager bij × en :
                   *((o, lambda p: {"foutenjager": 0}) for o in (C.VERMENIGVULDIGEN, C.DELEN))):
        stapel.enter_context(mock.patch.object(o, "parameters", lambda j, uit=uit, orig=o.parameters:
                                               None if orig(j) is None else {**orig(j), **uit(orig(j))}))
    return stapel


class TestKeuze(unittest.TestCase):
    def test_een_oefenaar(self):
        """0.40.0: één Oefenaar met de vakken (geen tweede klasse of keuze meer); Eenheden omzetten is er een."""
        from leeravontuur.terminal import taalvakken, vraagstukvakken
        from leeravontuur.terminal.schermen import eenheden as EH
        self.assertTrue(issubclass(Oefenaar, OS.OefenScherm))
        self.assertTrue(issubclass(Oefenaar, taalvakken.TaalVakken) and issubclass(Oefenaar, vraagstukvakken.VraagstukVakken))
        self.assertTrue(issubclass(EH.MatenOefenaar, Oefenaar))
        import leeravontuur.terminal as T
        namen = os.listdir(os.path.dirname(T.__file__))
        self.assertFalse([n for n in namen if n.startswith("beta")])

    def test_gewone_vraag(self):
        """Fase 3 en 4a: een gewoon antwoordvak, een model, de getallenlijn en het klokje; een invoer-object (rooster,
        breukbalk, wijzers …) volgt in fase 4b."""
        tafel = ONDERWERPEN["wiskunde.hoofdrekenen.tafels"].maak("5")
        self.assertTrue(VG.gewoon(tafel))
        self.assertTrue(VG.gewoon(aanduid_vraag()))
        self.assertFalse(VG.gewoon(ONDERWERPEN["wiskunde.cijferen.optellen"].maak("5")))
        self.assertFalse(VG.gewoon(klokvraag("zetten")))  # de wijzers zetten: een invoer-object

    def test_vraag_ruim_alleen_een_berekening(self):
        self.assertEqual(VG.vraag_ruim("7 × 8 ="), "7  ×  8  =")
        self.assertEqual(VG.vraag_ruim("35 : 7 = ?"), "35  :  7  =  ?")
        self.assertEqual(VG.vraag_ruim("Hoeveel is 3 + 4 ?"), "Hoeveel is 3 + 4 ?")  # een zin: niet
        self.assertEqual(VG.vraag_ruim("-5 + 3 ="), "-5  +  3  =")  # een min voor een getal blijft vast


class TestScherm(Basis):
    def test_staartdeling_in_vakken_en_bewaard(self):
        o = ONDERWERPEN["wiskunde.cijferen.delen"]
        scherm, app = self.speel([*naar(o, "Enter"), *["0", OK] * 40])
        beeld = next(b for b in scherm.beelden if "Vraag 1 van 10" in b)
        self.assertIn("╭─┤ Vraag 1 van 10 ├", beeld)
        self.assertIn("┤ Tip ├", beeld)
        self.assertTrue(beeld.splitlines()[1].startswith("╭─┤ Reeks ├"))
        self.assertTrue(all(len(r) <= 120 for r in beeld.splitlines()))
        self.assertTrue(self.ergens(scherm, "┤ Wat ging er mis? ├") or self.ergens(scherm, "┤ Uitleg ├")
                        or self.ergens(scherm, "┤ Goed! ├"))
        rij = app.opslag.antwoorden(app.kind.id)[0]
        self.assertEqual(rij["vaardigheid"], o.id)

    def test_geen_klad_bij_cijferen_tab_is_volgende_rij(self):
        """De ontwikkelaar 22/11: Cijferen krijgt geen klad-kolom (het rooster is het rekenwerk); Tab houdt in het rooster zijn
        betekenis (volgende rij)."""
        o = ONDERWERPEN["wiskunde.cijferen.vermenigvuldigen"]
        scherm, _ = self.speel([*naar(o, "Enter"), TAB], hoogte=40, breedte=120)
        self.assertFalse(self.ergens(scherm, "┤ Klad ├"))
        self.assertFalse(self.ergens(scherm, "[Tab] klad"))
        self.assertTrue(self.ergens(scherm, "Tab = volgende rij"))

    def test_leerstof_over_de_hele_breedte_klad_stopt_erboven(self):
        """#127: met een klad-kolom staat de Leerstof onder de vraag én het klad; het klad eindigt bij de Tip."""
        o = ONDERWERPEN["wiskunde.meetkunde.formules"]
        v = o.maak("5", rng=random.Random(0), data={"soort": "rechthoek_omtrek"})
        for h, w in ((30, 120), (40, 120)):
            with mock.patch.object(Oefenaar, "nieuwe_vragen", lambda self, o_, jaar: [(o, v)]):
                scherm, _ = self.speel([*naar(o, "Enter")], hoogte=h, breedte=w)
            rijen = vraagbeeld(scherm, "┤ Vraag 1 van 1 ├").splitlines()
            with self.subTest(maat=(h, w)):
                k = next(i for i, r in enumerate(rijen) if "┤ Klad ├" in r)
                rechts = rijen[k].index("╮", rijen[k].index("┤ Klad ├"))  # de rechterrand van het klad
                ls = next(i for i, r in enumerate(rijen) if "┤ Leerstof ├" in r)
                self.assertEqual(rijen[ls][rechts], "╮")  # de Leerstof tot onder de rand van het klad
                self.assertTrue(rijen[ls].startswith("╭─┤ Leerstof ├"))
                self.assertIn("┤ Tab ├─╯", rijen[ls - 1])  # het klad eindigt net boven de Leerstof
                self.assertIn("┤ F1 ├─╯", rijen[ls - 1])  # samen met de Tip

    def test_spiekbrief_onderaan_op_een_groot_scherm_niet_in_een_examen(self):
        from leeravontuur.kern.reeks import Hulp
        o = ONDERWERPEN["wiskunde.cijferen.optellen"]
        with met_blad(o.id):
            scherm, _ = self.speel([*naar(o, "Enter")], hoogte=46, breedte=150)
        beeld = next(b for b in scherm.beelden if "Vraag 1 van 10" in b)
        self.assertIn("┤ Leerstof ├", beeld)
        self.assertIn("▸ OPTELLEN", beeld)
        self.assertFalse(Hulp.EXAMEN.spiekbrief)  # in een examen: geen spiekbrief (spiek = ... and hulp.spiekbrief)

    def test_bladeren_in_de_leerstof(self):
        """Past de spiekbrief niet: PgDn en het wieltje bladeren."""
        o = ONDERWERPEN["wiskunde.cijferen.vermenigvuldigen"]
        with met_blad(o.id), mock.patch.object(OS.I, "SPIEK_BLADEN", 99):   # de hele Leerstof, hoeveel pagina's het ook zijn
            scherm, _ = self.speel([*naar(o, "Enter"), curses.KEY_NPAGE, ("wiel", 1)], hoogte=34, breedte=120)
        beelden = [b for b in scherm.beelden if "┤ Leerstof ├" in b]
        self.assertRegex(beelden[0], r"pagina \d van \d+")
        self.assertIn("▸ VERMENIGVULDIGEN", beelden[0])
        self.assertNotIn("▸ VERMENIGVULDIGEN", beelden[-1])
        self.assertTrue(all("[Esc] stoppen" in b for b in beelden))

    def test_te_veel_paginas_dan_alleen_het_stuk_van_de_vraag(self):
        """1.4.3: past de hele Leerstof niet in SPIEK_BLADEN pagina's, dan staat alleen het stuk van de vraag er, en dat
        blijft zo als het kind bladert; past ze wel, dan staat ze er helemaal."""
        o = "wiskunde.hoofdrekenen.tafels"
        for bladen, heel in ((1, False), (99, True)):
            with met_blad(o), mock.patch.object(OS.I, "SPIEK_BLADEN", bladen), zonder_nieuwe_soorten():
                scherm, _ = self.speel([*naar(o, "Enter"), *[curses.KEY_PPAGE] * 20, *[curses.KEY_NPAGE] * 20])
            beelden = [b for b in scherm.beelden if "┤ Leerstof ├" in b]
            self.assertTrue(any("▸ TAFELS" in b for b in beelden))
            self.assertEqual(any("COMPENSEREN" in b for b in beelden), heel)

    def test_vrij_oefenen_cijferen(self):
        """Vrij oefenen heeft geen lijst met resultaten: de regel Reeks mag daar niet op vastlopen."""
        o = ONDERWERPEN["wiskunde.cijferen.optellen"]
        scherm, _ = self.speel([*naar(o, "v")])
        self.assertTrue(self.ergens(scherm, "╭─┤ Vraag 1 ├"))

    def test_spiekbrief_verliest_geen_letters(self):
        """Een lange regel in de spiekbrief wordt gebroken, nooit afgeknipt (ook met "▸ " ervoor)."""
        o = ONDERWERPEN["wiskunde.hoofdrekenen.tafels"]
        with met_blad(o.id), mock.patch.object(OS.I, "SPIEK_BLADEN", 99):
            scherm, _ = self.speel([*naar(o, "Enter"), *[curses.KEY_PPAGE] * 5, *[curses.KEY_NPAGE] * 9],
                                   hoogte=40, breedte=120)
        rijen = [r.split("│")[1] for beeld in scherm.beelden if "┤ Leerstof ├" in beeld
                 for r in beeld.splitlines() if "│" in r and "┤ Leerstof" not in r]
        brief = " ".join(w for r in rijen for w in r.split())
        self.assertIn("de tafel van 7 met een 0", brief)

    def test_altijd_de_nieuwe_schermen(self):
        """Sinds 0.39.0 is er geen schakelaar meer: ook een kind dat de oude schermen had (nieuwe_schermen uit in zijn
        bewaarde instellingen) oefent in vakken."""
        from leeravontuur.kern.instellingen import Instellingen
        o = ONDERWERPEN["wiskunde.cijferen.delen"]
        scherm, _ = self.speel([*naar(o, "Enter")], opslag=self.opslag(("Test", "5", {"nieuwe_schermen": False})))
        self.assertTrue(self.ergens(scherm, "╭─┤ Vraag 1 van 10 ├"))
        self.assertFalse(Instellingen(nieuwe_schermen=False).gecontroleerd().nieuwe_schermen)  # blijft wel bewaard



HINT_TE_KRAP = {  # (onderwerp, leerjaar): waar de hint op 80×24 echt niet past, en waarom dat mag
    ("wiskunde.meetkunde.coordinaten", "m1"): "het assenstelsel van 11×11 vult Vraag; de knoppenbalk toont [Enter] hier!",
}


class TestEenAfbreking(unittest.TestCase):
    """E1 (0.43.1): elk scherm met vakken breekt een melding, hint en uitleg met dezelfde functies (terminal/tekst.py)."""

    def test_een_plaats(self):
        from leeravontuur.terminal import taalvakken, tekst, vraagstukvakken
        for mod in (VG, VO, taalvakken, vraagstukvakken):
            self.assertIs(mod.regels, tekst.regels, mod.__name__)
            self.assertIs(mod.hint_regels, tekst.hint_regels, mod.__name__)
        for mod in (OS, VG):
            self.assertIs(mod.uitleg_regels, tekst.uitleg_regels)
        self.assertEqual(tekst.regels("", 10), [""])
        self.assertEqual(tekst.hint_regels("Typ een getal · Enter", 14), ["Typ een getal", "Enter"])
        # een groot getal breekt nooit midden in (9 971 683 113,6 op één regel), andere spaties wel
        self.assertEqual(tekst.regels("de honderdtallen in 9 971 683 113,6?", 30),
                         ["de honderdtallen in", "9 971 683 113,6?"])
        self.assertEqual(tekst.regels("van 12 345 tot 999", 10), ["van 12 345", "tot 999"])
        # een rekenteken blijft bij zijn getal: "× 9" breekt niet (#123)
        self.assertEqual(tekst.regels("Het juiste antwoord is c) 50 × 9 − 1 × 9.", 38),
                         ["Het juiste antwoord is c) 50 × 9 − 1", "× 9."])
        self.assertEqual(tekst.regels("dus 12 : 4 = 3", 9), ["dus 12", ": 4 = 3"])


class TestHeleHint(Basis):
    """#86: de hint onder (of naast) het object staat er helemaal, voor elke soort vraag van elk onderwerp."""

    def test_elke_hint_helemaal_in_beeld(self):
        from leeravontuur.kern import leerjaren
        from leeravontuur.terminal import taalvakken, vraagstukvakken
        gezien, echt = [], VG.hint_regels

        def onthoud(tekst, breed):
            gezien.append((tekst, breed))
            return echt(tekst, breed)

        for oid, o in ONDERWERPEN.items():
            soorten = {}
            for jaar in leerjaren.LEERJAREN:
                if not o.aangeboden(jaar):
                    continue
                for z in range(25):
                    random.seed(z)
                    v = o.maak(jaar)
                    soort = v.data.get("soort") if isinstance(v.data, dict) else None
                    soorten.setdefault((v.invoer, type(v.model).__name__, str(soort)), (jaar, v))
            for (jaar, v) in soorten.values():
                gezien.clear()
                with mock.patch.object(VG, "hint_regels", onthoud), mock.patch.object(VO, "hint_regels", onthoud), \
                        mock.patch.object(taalvakken, "hint_regels", onthoud), \
                        mock.patch.object(vraagstukvakken, "hint_regels", onthoud), \
                        mock.patch.object(Oefenaar, "nieuwe_vragen", lambda self, o_, j, o=o, v=v: [(o, v)]):
                    scherm, _ = self.speel(naar(o, "Enter"), opslag=self.opslag(("T", jaar)))
                if (oid, jaar) in HINT_TE_KRAP:
                    continue
                for tekst, breed in set(gezien):
                    for regel in echt(tekst, breed):
                        with self.subTest(oid=oid, jaar=jaar, invoer=v.invoer):
                            self.assertTrue(self.ergens(scherm, regel.strip()), regel)


class TestGewoneVraag(Basis):
    """Fase 3: een vraag met een gewoon antwoordvak in vakken."""

    def speel_vakken(self, o, toetsen, vorm="Enter", **opties):
        return self.speel([*naar(ONDERWERPEN[o], vorm), *toetsen], **opties)

    def test_in_vakken_en_bewaard_zoals_altijd(self):
        o = "wiskunde.hoofdrekenen.tafels"
        scherm, app = self.speel_vakken(o, ["0", OK, "0", OK, OK] * 10)  # fout, nog eens fout, verder
        beeld = vraagbeeld(scherm)
        self.assertIn("╭─┤ Vraag 1 van 10 ├", beeld)
        self.assertIn("┤ Tip ├", beeld)
        self.assertIn("F1 = tip 1 van", beeld)  # vóór F1 alleen welke tip er komt
        self.assertIn("┤ F3 rustig ├", beeld)
        self.assertTrue(beeld.splitlines()[1].startswith("╭─┤ Reeks ├"))
        self.assertTrue(all(len(r) <= 120 for r in beeld.splitlines()))
        self.assertTrue(self.ergens(scherm, "┤ Wat ging er mis? ├"))
        rijen = app.opslag.antwoorden(app.kind.id)
        self.assertEqual(len(rijen), 10)
        self.assertTrue(all(r["vaardigheid"] == ONDERWERPEN[o].id for r in rijen))
        self.assertTrue(self.ergens(scherm, "Je score:"))

    def test_tweede_kans(self):
        """Fout = één tweede kans: de vraag blijft open, en pas het tweede antwoord wordt bewaard (met het eerste)."""
        with zonder_nieuwe_soorten():  # (een meerkeuzevraag heeft geen tweede kans)
            scherm, app = self.speel_vakken("wiskunde.hoofdrekenen.plusmin", ["1", OK, "2", OK])
        self.assertTrue(self.ergens(scherm, "Nog niet juist") or self.ergens(scherm, "Probeer nog"))
        rijen = app.opslag.antwoorden(app.kind.id)
        self.assertEqual(len(rijen), 1)
        self.assertEqual(rijen[0]["gegeven"], "2")
        self.assertEqual(json.loads(rijen[0]["extra"])["eerste_fout"], "1")

    def test_klad_kolom_en_na_een_fout_jouw_klad_en_zo_kan_het(self):
        with zonder_nieuwe_soorten():  # een vraag met klad (geen meerkeuze van handig rekenen)
            scherm, app = self.speel_vakken("wiskunde.hoofdrekenen.plusmin",
                                          [TAB, *"100-1=99", OK, *"5+5=11", OK, TAB, "1", OK, "2", OK], hoogte=40,
                                          breedte=120)
        self.assertTrue(self.ergens(scherm, "┤ Klad ├"))
        self.assertTrue(self.ergens(scherm, "100 − 1 = 99"))
        na = next(b for b in scherm.beelden if "┤ Jouw klad ├" in b)
        self.assertIn("┤ Zo kan het ├", na)
        self.assertIn("┤ Wat ging er mis? ├", na)
        self.assertIn("✘ Niet juist", na)
        self.assertIn("✘", next(r for r in na.splitlines() if "5 + 5 = 11" in r))  # ✔ ✘ ! achter elke regel
        rij = app.opslag.antwoorden(app.kind.id)[0]
        self.assertEqual(json.loads(rij["extra"])["klad"], ["100-1=99", "5+5=11"])

    def test_geen_klad_kolom_waar_geen_klad_is(self):
        scherm, _ = self.speel_vakken("wiskunde.getallen.afronden", [])
        self.assertTrue(self.ergens(scherm, "┤ Vraag 1 van 10 ├"))
        self.assertFalse(self.ergens(scherm, "┤ Klad ├"))
        self.assertFalse(self.ergens(scherm, "[Tab]"))

    def test_tips_in_het_vak_tip_dan_de_spiekbrief(self):
        """F1 = tip 1 van n (met ●○ in de rand), … dan de spiekbrief: open waar er plaats is, anders over het hele
        scherm (zoals altijd)."""
        o = ONDERWERPEN["wiskunde.hoofdrekenen.plusmin"]
        with zonder_nieuwe_soorten():
            scherm, app = self.speel_vakken("wiskunde.hoofdrekenen.plusmin", [F1, F1, F1, F1])
        self.assertTrue(self.ergens(scherm, "┤ Tip 1 van 3  ●○○ ├"))
        self.assertTrue(self.ergens(scherm, "┤ Tip 2 van 3  ●●○ ├"))
        self.assertTrue(self.ergens(scherm, "┤ F1 leerstof ├"))
        self.assertTrue(self.ergens(scherm, "Kijk in de leerstof"))  # de spiekbrief staat open: naar het stuk
        self.assertFalse(self.ergens(scherm, "terug naar je vraag"))
        self.assertGreater(len(o.tips(o.maak("5"))), 0)
        with mock.patch.object(OS.I, "SPIEK_MIN", 99), zonder_nieuwe_soorten():  # geen plaats: over het hele scherm
            scherm, _ = self.speel_vakken("wiskunde.hoofdrekenen.plusmin", [F1, F1, F1, F1])
        self.assertTrue(self.ergens(scherm, "terug naar je vraag"))

    def test_rustig_f3_alleen_vraag_en_klad_en_onthouden(self):
        with zonder_nieuwe_soorten():
            scherm, app = self.speel_vakken("wiskunde.hoofdrekenen.plusmin", [F3, F1])
        rustig = [b for b in scherm.beelden if "┤ F3 alles ├" in b]
        self.assertTrue(rustig)
        self.assertNotIn("┤ Tip ├", rustig[0])
        self.assertNotIn("┤ Leerstof ├", rustig[0])
        self.assertNotIn("┤ Maatje ├", rustig[0])
        self.assertEqual(rustig[0].splitlines()[1].strip(), "")  # geen reeks
        self.assertIn("┤ Klad ├", rustig[0])
        self.assertIn("┤ Tip", rustig[-1])  # F1 geeft toch een tip
        self.assertTrue(app.inst.rustig)
        self.assertTrue(app.opslag.instellingen_van(app.kind.id).rustig)  # onthouden voor dit kind
        with zonder_nieuwe_soorten():
            scherm, app = self.speel_vakken("wiskunde.hoofdrekenen.plusmin", [F3], opslag=app.opslag)
        self.assertFalse(app.inst.rustig)  # nog eens F3: alles tonen

    def test_vrij_oefenen(self):
        scherm, app = self.speel_vakken("wiskunde.hoofdrekenen.tafels", ["0", OK, "0", OK], vorm="v")
        self.assertTrue(self.ergens(scherm, "╭─┤ Vraag 1 ├"))
        self.assertEqual(len(app.opslag.antwoorden(app.kind.id)), 1)

    def test_examen_geen_tips_geen_tweede_kans_niets_verklappen(self):
        from leeravontuur.kern import reeks
        with mock.patch.object(reeks.Hulp, "ALLES", reeks.Hulp.EXAMEN):
            scherm, app = self.speel_vakken("wiskunde.hoofdrekenen.plusmin", [F1, "1", OK])
        beeld = vraagbeeld(scherm)
        self.assertNotIn("┤ Tip", beeld)
        self.assertNotIn("┤ Leerstof ├", beeld)
        self.assertNotIn("[F1]", beeld)
        self.assertTrue(self.ergens(scherm, "Je antwoord is bewaard."))
        self.assertFalse(self.ergens(scherm, "Niet juist"))
        self.assertFalse(self.ergens(scherm, "Wat ging er mis?"))
        self.assertEqual(len(app.opslag.antwoorden(app.kind.id)), 1)  # geen tweede kans

    def test_een_model_staat_in_het_vak_vraag(self):
        random.seed(1)  # een vraag met een strook (niet elke soort heeft er een)
        scherm, _ = self.speel_vakken("wiskunde.procenten.van", [])
        beeld = vraagbeeld(scherm)
        self.assertIn("100 %", beeld)  # de procentstrook
        vraag = beeld.splitlines()
        boven = next(i for i, r in enumerate(vraag) if "┤ Vraag 1 van 10 ├" in r)
        onder = next(i for i, r in enumerate(vraag) if "┤ F3 rustig ├" in r)
        self.assertTrue(any("100 %" in r for r in vraag[boven:onder]))

    def test_past_op_elke_grootte_in_elk_domein(self):
        """Elk onderwerp met gewone vragen: de vraag staat in het vak Vraag en niets valt buiten het scherm."""
        ids = {m.opslag[0] for d in CU.VAKKEN[0].domeinen for m in d.onderwerpen
               if m.opslag and m.opslag[0] in ONDERWERPEN}
        for oid in sorted(ids):
            if not any(VG.gewoon(ONDERWERPEN[oid].maak("5")) for _ in range(30)):
                continue
            for h, w in ((30, 120), (40, 120), (67, 240)):
                with self.subTest(oid=oid, maat=(h, w)):
                    niet = []  # elke indeling die niet paste (een model, het klokje … te groot voor de vakken)
                    echt = Oefenaar.kies_indeling

                    def kies(zelf, v, t, bezig):
                        uit = echt(zelf, v, t, bezig)
                        if not zelf.past:
                            niet.append((v.tekst, bezig))
                        return uit
                    with mock.patch.object(Oefenaar, "kies_indeling", kies):
                        scherm, _ = self.speel_vakken(oid, [*"12", OK, *"12", OK, OK] * 4, hoogte=h, breedte=w)
                    self.assertEqual(niet, [])
                    for b in scherm.beelden:
                        self.assertTrue(all(len(r) <= w for r in b.splitlines()))
                        self.assertLessEqual(len(b.splitlines()), h)
                        if "╭─┤ Vraag " in b and "[F1]" in b and "F3 alles" not in b:  # ook bij een invoer-object:
                            self.assertIn("╭─┤ Tip", b)  # de vraag laat altijd plaats voor het vak Tip
                            rijen = b.splitlines()
                            tip = next(i for i, r in enumerate(rijen) if "╭─┤ Tip" in r)
                            self.assertNotIn("╰", rijen[tip + 1][:3])  # met minstens één rij tekst


def klokvraag(soort, t=None):
    from decimal import Decimal
    from leeravontuur.kern.modellen import Wijzerklok
    from leeravontuur.kern.wiskunde import klok as K
    v = K.KLOK.maak_met(K.KLOK.parameters("5"), random.Random(1), {"soort": soort, "t": t})
    if t is not None and v.data.get("t") != t:  # zoals TestKlok.vaste_vraag: de tijd vast
        v.data["t"], v.antwoord = t, Decimal(t)
        v.verwacht_tekst = K.klok12(t)
        if isinstance(v.model, Wijzerklok) and soort != "zetten":
            v.model = Wijzerklok(t)
    return v


def eerste(oid, past, jaar="5"):
    """De eerste vraag van een onderwerp (vaste seed) waarvoor past(v)."""
    o = ONDERWERPEN[oid]
    for n in range(500):
        random.seed(n)
        v = o.maak(jaar)
        if past(v):
            return v
    raise AssertionError(f"geen vraag gevonden in {oid}")


class TestModellen(Basis):
    """Fase 4a: een model, de getallenlijn (aanduiden, met zoom) en het digitale klokje in het vak Vraag."""

    def speel_vast(self, oid, vragen, toetsen, **opties):
        """Speelt een reeks met vaste vragen (de reeks is zo lang als de lijst)."""
        o = ONDERWERPEN[oid]
        with mock.patch.object(Oefenaar, "nieuwe_vragen", lambda self, o_, jaar: [(o, v) for v in vragen]):
            return self.speel([*naar(o, "Enter"), *toetsen], **opties)

    def test_aanduiden_met_inzoomen(self):
        R = curses.KEY_RIGHT
        scherm, app = self.speel_vast("wiskunde.getallen.getallenlijn", [aanduid_vraag()],
                                      [R, R, R, "+", *[R] * 7, OK])
        beeld = vraagbeeld(scherm, "┤ Vraag 1 van 1 ├")
        self.assertIn("[+] zoom in", beeld)
        self.assertIn("┤ F3 rustig ├", beeld)  # onderaan past F3 niet meer naast de knoppen van de lijn
        self.assertTrue(self.ergens(scherm, "Ingezoomd (1×): tussen 23 en 24"))
        rij = app.opslag.antwoorden(app.kind.id)[0]
        self.assertEqual((rij["gegeven"], rij["juist"]), ("23,7", 1))
        self.assertTrue(self.ergens(scherm, "✔"))

    def test_aanduiden_klik_tweede_kans_en_het_wiel(self):
        """Een klik op een streepje; fout = een tweede kans (de pijl blijft staan); het wiel zoomt."""
        scherm, app = self.speel_vast("wiskunde.getallen.getallenlijn", [aanduid_vraag()],
                                      [("klik_op", ("lijn", 4)), OK, ("wiel", -1), ("wiel", 1), OK])
        self.assertTrue(self.ergens(scherm, "Zoom in met +"))
        self.assertTrue(self.ergens(scherm, "Ingezoomd (1×)"))  # het wiel omhoog: inzoomen
        rij = app.opslag.antwoorden(app.kind.id)[0]
        self.assertEqual((rij["gegeven"], rij["juist"], rij["diagnose"]), ("24", 0, "niet_ingezoomd"))
        self.assertEqual(json.loads(rij["extra"])["eerste_fout"], "24")
        na = next(b for b in scherm.beelden if "✘ Niet juist" in b)
        self.assertIn("juist", na.split("✘ Niet juist")[0])  # ▼ juist boven het goede streepje

    def test_digitaal_klokje_in_het_vak_vraag(self):
        v = klokvraag("woorden_naar", 605)
        self.assertIsNone(v.model)
        scherm, app = self.speel_vast("wiskunde.eenheden.klok", [v], [*"10x0", "5", OK])
        beeld = vraagbeeld(scherm, "┤ Vraag 1 van 1 ├")
        self.assertIn("┌" + "─" * 31 + "┐", beeld)  # het klokje met kader (er is plaats)
        rij = app.opslag.antwoorden(app.kind.id)[0]
        self.assertEqual(rij["gegeven"], "1005")  # de x telt niet: het klokje neemt alleen een tijdstip
        self.assertTrue(rij["juist"])

    def test_klokje_naast_de_wijzerklok_en_het_klokvenster(self):
        v = klokvraag("later")
        scherm, _ = self.speel_vast("wiskunde.eenheden.klok", [v], [])
        beeld = vraagbeeld(scherm, "┤ Vraag 1 van 1 ├")
        self.assertTrue(any(" 12 " in r and "░" in r for r in beeld.splitlines()))  # compact, naast de klok
        kv = NepKlokvenster()
        scherm, _ = self.speel_vast("wiskunde.eenheden.klok", [v], [], klokvenster=kv)
        beeld = vraagbeeld(scherm, "┤ Vraag 1 van 1 ├")
        self.assertIn("De klok staat in een eigen venster", beeld)
        self.assertNotIn("┤ Maatje ├", beeld)  # daar staat het venster
        self.assertTrue(any(b.get("doe") == "toon" for b in kv.gekregen))

    def test_bewaard_zoals_op_het_gewone_scherm(self):
        """Dezelfde vragen en toetsen: dezelfde bewaarde antwoorden als vroeger op de oude schermen."""
        with zonder_nieuwe_soorten():
            self._bewaard_zoals_op_het_gewone_scherm()

    def _bewaard_zoals_op_het_gewone_scherm(self):
        gevallen = [
            ("wiskunde.getallen.getallenlijn", [aanduid_vraag()], [curses.KEY_RIGHT, OK, OK]),
            ("wiskunde.procenten.van", [eerste("wiskunde.procenten.van", lambda v: v.model is not None)],
             ["1", OK, "2", OK]),
            ("wiskunde.eenheden.klok", [klokvraag("later")], [*"1201", OK]),
            ("wiskunde.procenten.honderdveld", [eerste("wiskunde.procenten.honderdveld", VG.gewoon)], ["7", OK, "8", OK]),
            # fase 4b: de invoer-objecten (fout = een tweede kans, zoals op het gewone scherm)
            ("wiskunde.procenten.honderdveld", [eerste("wiskunde.procenten.honderdveld", lambda v: v.invoer == "veld")],
             [" ", OK, "r", OK]),
            ("wiskunde.breuken.herkennen", [eerste("wiskunde.breuken.herkennen", lambda v: v.invoer == "balk")],
             [" ", curses.KEY_RIGHT, " ", OK, " ", OK]),
            ("wiskunde.meetkunde.coordinaten", [eerste("wiskunde.meetkunde.coordinaten", lambda v: v.invoer == "coord")],
             [OK, curses.KEY_LEFT, OK]),
            ("wiskunde.eenheden.klok", [klokvraag("zetten")], [OK, "+", OK]),
        ]
        velden = ("vraag", "gegeven", "juist", "diagnose", "hulp", "extra", "verwacht", "vaardigheid")
        for i, (oid, vragen, toetsen) in enumerate(gevallen):
            with self.subTest(oid=oid):
                self.tearDown()  # elke keer een lege databank
                self.setUp()
                _, app = self.speel_vast(oid, vragen, toetsen)
                uit = [{k: r[k] for k in velden if k in r.keys()} for r in app.opslag.antwoorden(app.kind.id)]
                self.assertTrue(uit)
                for rij in uit:   # wat er sindsdien bij kwam voor de leerstof die vervaagt (kern/vervagen.py), telt niet mee
                    if '"ls_' in (rij["extra"] or ""):
                        oud = {k: w for k, w in json.loads(rij["extra"]).items() if not k.startswith("ls_")}
                        rij["extra"] = json.dumps(oud, ensure_ascii=False) if oud else None
                zoals_vroeger(self, f"TestModellen.test_bewaard_zoals_op_het_gewone_scherm:{i}:{oid}", uit)

    def test_invoer_objecten_in_het_vak_vraag(self):
        """Fase 4b: het honderdveld, de breukbalk, de schatkaart en de wijzers in het vak Vraag; fout = een tweede
        kans met een hulpje; de wijzers in het klokvenster: de kolom van het maatje blijft vrij."""
        v = eerste("wiskunde.procenten.honderdveld", lambda v: v.invoer == "veld")
        scherm, app = self.speel_vast("wiskunde.procenten.honderdveld", [v], [" ", OK])
        beeld = vraagbeeld(scherm, "┤ Vraag 1 van 1 ├")
        self.assertIn("▶ □", beeld)
        self.assertIn("╭─┤ Tip", beeld)
        self.assertTrue(self.ergens(scherm, "Probeer nog eens."))
        self.assertEqual(app.opslag.antwoorden(app.kind.id), [])  # nog niet bewaard: de tweede kans
        kv = NepKlokvenster()
        scherm, _ = self.speel_vast("wiskunde.eenheden.klok", [klokvraag("zetten")], [], klokvenster=kv)
        beeld = vraagbeeld(scherm, "┤ Vraag 1 van 1 ├")
        self.assertIn("De klok staat in een eigen venster", beeld)
        self.assertNotIn("┤ Maatje ├", beeld)
        scherm, _ = self.speel_vast("wiskunde.eenheden.klok", [klokvraag("zetten")], [])
        beeld = vraagbeeld(scherm, "┤ Vraag 1 van 1 ├").splitlines()
        rij_6 = next(i for i, r in enumerate(beeld) if r.strip("│ ").startswith("6"))  # de klok heel (ook de 6)
        self.assertLess(rij_6, next(i for i, r in enumerate(beeld) if i > 4 and r.startswith("╰")))

    def test_een_breed_model_naast_het_klad(self):
        v = eerste("wiskunde.procenten.van", lambda v: v.model is not None and len(v.tekst) < 25)
        scherm, _ = self.speel_vast("wiskunde.procenten.van", [v], [])
        beeld = vraagbeeld(scherm, "┤ Vraag 1 van 1 ├").splitlines()
        self.assertTrue(all(len(r) <= 120 for r in beeld))
        rij = next(r for r in beeld if "┤ Klad ├" in r)
        self.assertIn("┤ Vraag 1 van 1 ├", rij)
        self.assertTrue(any("┤ Maatje ├" in r for r in beeld))


class TestEenheden(Basis):
    """Fase 4b: Eenheden omzetten (het antwoordvak en de eenhedentabel) in het vak Vraag."""

    def speel_maat(self, menu, vorm, toetsen, seed=3, **opties):
        random.seed(seed)
        return self.speel([*naar(menu, vorm), *toetsen, ESC, ESC, ESC, ESC, ESC, ESC], **opties)

    def test_keuze(self):
        from leeravontuur.terminal.schermen import eenheden as EH
        self.assertTrue(issubclass(EH.MatenOefenaar, Oefenaar))

    def test_in_vakken_en_bewaard_zoals_op_het_gewone_scherm(self):
        gevallen = [("wiskunde.meten.lengte", "Enter", ["3", OK, "5", OK]),
                    ("wiskunde.meten.massa", "v", [F1, "7", OK, OK, "2", ",", "5", OK]),
                    ("wiskunde.meten.oppervlakte", "h", ["2", ",", curses.KEY_DOWN, "4", OK, OK, "1", OK])]
        velden = ("vraag", "gegeven", "juist", "diagnose", "hulp", "extra", "verwacht", "vaardigheid", "modus")
        for menu, vorm, toetsen in gevallen:
            with self.subTest(menu=menu, vorm=vorm):
                self.tearDown()  # elke keer een lege databank
                self.setUp()
                scherm, app = self.speel_maat(menu, vorm, toetsen)
                uit = [{k: r[k] for k in velden} for r in app.opslag.antwoorden(app.kind.id)]
                self.assertTrue(self.ergens(scherm, "╭─┤ Vraag 1 "))
                self.assertTrue(uit)
                zoals_vroeger(self, f"TestEenheden.test_in_vakken_en_bewaard_zoals_op_het_gewone_scherm:{menu}", uit)

    def test_de_tabel_past_op_het_minimum(self):
        """Elke tabel (ook die van oppervlakte met de kopregel ha a ca) en de hele uitleg na een fout: binnen 80×24,
        niets afgekapt (…); een smalle tabel laat het maatje staan."""
        for menu in ("lengte", "massa", "inhoud", "oppervlakte", "volume"):
            with self.subTest(menu=menu):
                scherm, _ = self.speel_maat(f"wiskunde.meten.{menu}", "h", ["2", ",", curses.KEY_DOWN, "7", "7", OK])
                beeld = next(b for b in reversed(scherm.beelden) if "Het juiste antwoord is" in b)
                rijen = beeld.splitlines()
                self.assertTrue(all(len(r) <= 120 for r in rijen))
                self.assertIn("De komma springt van", beeld)
                self.assertFalse(any(r.strip("│ ") == "…" for r in rijen))
                if menu in ("lengte", "inhoud"):
                    self.assertIn("┤ Maatje ├", beeld)

    def test_typrichting_in_de_rand_klikbaar(self):
        scherm, app = self.speel_maat("wiskunde.meten.lengte", "h", [("klik_op", ("richting",))])
        self.assertTrue(self.ergens(scherm, "┤ typrichting → ├"))
        self.assertTrue(self.ergens(scherm, "┤ typrichting ← ├"))


class TestKladblad(unittest.TestCase):
    def test_een_lange_regel_eindigt_op_puntjes(self):
        from leeravontuur.terminal.kladblad import kort
        self.assertEqual(kort("12345", 5), "12345")
        self.assertEqual(kort("123456", 5), "1234…")

    def test_rustig_is_een_gewone_instelling(self):
        from leeravontuur.kern.instellingen import Instellingen
        self.assertFalse(Instellingen().rustig)
        self.assertFalse(Instellingen(rustig="ja").gecontroleerd().rustig)


if __name__ == "__main__":
    unittest.main()


def vraagstukken(jaar, zaden=(0,)):
    """Een vraagstuk van elke structuur van een leerjaar (en per structuur het met het langste verhaal)."""
    from leeravontuur.kern import verhaal as V
    from leeravontuur.kern.wiskunde import vraagstukken as VS
    o = VS.VRAAGSTUKKEN
    uit = []
    for keuze in o.parameters(jaar)["structuren"]:
        s, var = keuze.split("/")
        kandidaten = [o.maak_met(o.parameters(jaar), random.Random(z), {"structuur": s, "variant": var}) for z in zaden]
        uit.append(max(kandidaten, key=lambda v: (len(V.regels(v.model.zinnen, 54)), max(map(len, v.model.opties)))))
    return uit


def fout_getal(v):
    """Een fout antwoord dat het programma kan lezen (ook een tijdstip of een duur)."""
    from leeravontuur.kern.wiskunde import vraagstukken as VS
    from leeravontuur.kern.wiskunde.grootheden import klok_cijfers
    o = VS.VRAAGSTUKKEN
    for tekst in ("7777", "8888", "0101", "0202", "77", "88"):
        if getattr(v.model, "soort", "getal") == "klok" and klok_cijfers(tekst) is None:
            continue
        g = o.lees_vraag(v, tekst)
        if g is not None and not o.nakijken(v, g):
            return tekst
    raise AssertionError(v.tekst)


class TestVraagstuk(Basis):
    """Fase 5a: Oplossen in vakken (terminal/vraagstukvakken.py): Vraag, Klad, Tip, Spiekbrief, Maatje en Stappen."""

    OID = "wiskunde.vraagstukken.oplossen"

    def speel_vs(self, vragen, toetsen, vorm="Enter", **opties):
        o = ONDERWERPEN[self.OID]
        with mock.patch.object(Oefenaar, "nieuwe_vragen", lambda self, o_, jaar: [(o, v) for v in vragen]):
            return self.speel([*naar(o, vorm), *toetsen, ESC, ESC, ESC, ESC, ESC, ESC], **opties)

    def test_keuze(self):
        o = ONDERWERPEN[self.OID]
        self.assertEqual(o.maak("5").invoer, "vraagstuk")

    def test_bewaard_zoals_op_het_gewone_scherm(self):
        """Dezelfde toetsen (met dezelfde betekenis op beide schermen: Enter, getallen, een lege kladregel, F1) geven
        dezelfde bewaarde antwoorden: juist, fout met een tweede kans, meteen antwoorden."""
        R, D = curses.KEY_RIGHT, curses.KEY_DOWN
        vragen = [v for v in vraagstukken("5") if getattr(v.model, "soort", "getal") == "getal"][:3]
        juist = [str(v.antwoord).replace(".", ",") for v in vragen]
        toetsen = [R, " ", R, " ", D, " ", D, "+", OK, *"3x4=12", OK, OK, *fout_getal(vragen[0]), OK, OK, *juist[0], OK,
                   OK,
                   F1, F1, "a", *fout_getal(vragen[1]), OK, "a", *fout_getal(vragen[1]), OK, OK,
                   "a", *juist[2], OK, OK]
        velden = ("vraag", "gegeven", "juist", "diagnose", "hulp", "extra", "verwacht", "vaardigheid", "modus")
        scherm, app = self.speel_vs(vragen, toetsen)
        uit = [{k: r[k] for k in velden} for r in app.opslag.antwoorden(app.kind.id)]
        self.assertTrue(self.ergens(scherm, "╭─┤ Stappen ├"))
        self.assertEqual([r["juist"] for r in uit], [1, 0, 1])
        zoals_vroeger(self, "TestVraagstuk.test_bewaard_zoals_op_het_gewone_scherm", uit)

    def test_vakken_stappen_en_klikken(self):
        v = vraagstukken("5")[0]
        scherm, app = self.speel_vs([v], [("klik_op", ("fase", 1)), "+", ("klik_op", ("fase", 2)), *"3x4=12", OK])
        beeld = next(b for b in reversed(scherm.beelden) if "╭─┤ Stappen ├" in b)
        self.assertIn("╭─┤ Klad ├", beeld)
        self.assertIn("╭─┤ Tip ├", beeld)
        self.assertIn("▸ 3 Reken", beeld)
        self.assertIn("✔ 2 Plan", beeld)
        self.assertIn("1 regel", beeld)           # kort wat er al is
        self.assertIn("Plan:     eerst +", beeld)
        self.assertIn("[Tab] uit het klad", beeld)
        self.assertIn("┤ Maatje ├", beeld)

    def test_na_een_fout_jouw_klad_zo_kan_het_en_de_uitleg(self):
        v = vraagstukken("5")[0]
        fout = fout_getal(v)
        scherm, _ = self.speel_vs([v], [*"3x4=12", OK, OK, *fout, OK, curses.KEY_DOWN, *fout, OK])
        beeld = next(b for b in scherm.beelden if "Het juiste antwoord is" in b)
        for tekst in ("╭─┤ Jouw klad ├", "╭─┤ Zo kan het ├", "╭─┤ Wat ging er mis? ├", "✘ 4 Controle",
                      v.model.stappen[0].reken, "Antwoord: "):
            self.assertIn(tekst, beeld)

    def test_breed_scherm_een_klad_kolom(self):
        v = vraagstukken("5")[0]
        scherm, _ = self.speel_vs([v], [], hoogte=40, breedte=120)
        beeld = next(b for b in reversed(scherm.beelden) if "╭─┤ Stappen ├" in b).splitlines()
        rij = next(r for r in beeld if "┤ Vrij oefenen" in r or "┤ Vraag 1 van 1 ├" in r)
        self.assertIn("╭─┤ Klad ├", rij)          # naast Vraag
        self.assertTrue(any("╭─┤ Leerstof ├" in r for r in beeld))

    def test_zonder_maatje_stappen_in_de_hele_kolom(self):
        v = vraagstukken("5")[0]
        scherm, _ = self.speel_vs([v], [], opslag=self.opslag(("Test", "5", {"avatar": False})))
        beeld = next(b for b in reversed(scherm.beelden) if "╭─┤ Stappen ├" in b)
        self.assertNotIn("┤ Maatje ├", beeld)
        self.assertIn("╭─┤ Stappen ├", beeld.splitlines()[1])  # bovenaan de kolom

    def test_examen_niets_verklappen(self):
        from leeravontuur.kern import reeks
        v = vraagstukken("5")[0]
        with mock.patch.object(reeks.Hulp, "ALLES", reeks.Hulp.EXAMEN):
            scherm, app = self.speel_vs([v], [*"3x4=12", OK, OK, *fout_getal(v), OK])
        beeld = next(b for b in scherm.beelden if "Je antwoord is bewaard." in b)
        for tekst in ("Zo kan het", "Wat ging er mis?", "Niet juist", "✘ 4 Controle", "[F1]", "┤ Leerstof ├",
                      v.model.stappen[0].reken):
            self.assertNotIn(tekst, beeld)
        self.assertIn("╭─┤ Jouw klad ├", beeld)
        self.assertIn("Jouw antwoord: ", beeld)
        self.assertEqual(len(app.opslag.antwoorden(app.kind.id)), 1)

    def test_elke_hint_past_helemaal(self):
        """0.45.1: elke hint van Oplossen (kern/werkwijze.VRAAGSTUK_HINTS, met "↑↓ = andere stap" of "↑ = Reken") past
        in HINT_KLEIN_MAX regels, ook in het smalste vak Vraag (80×24): er valt niets weg."""
        from leeravontuur.kern import werkwijze as W
        from leeravontuur.terminal import indeling as I
        from leeravontuur.terminal.tekst import hint_regels
        from leeravontuur.terminal.vraagstukvakken import VRAAG_B
        breed = min(I.oefenscherm(h, w, maatje=True, klad=True, vraag_b=VRAAG_B).links.binnen.w
                    for h, w in ((30, 120), (40, 120)))
        for sleutel, hint in W.VRAAGSTUK_HINTS.items():
            for erbij in ("", W.VRAAGSTUK_ANDERE_STAP, W.VRAAGSTUK_NAAR_REKEN):
                with self.subTest(sleutel=sleutel, erbij=erbij):
                    self.assertLessEqual(len(hint_regels(hint + erbij, breed)), I.HINT_KLEIN_MAX)

    def test_past_op_elke_grootte_in_elk_leerjaar(self):
        """Elk vraagstuk (elke structuur, het langste verhaal van 3) in elk leerjaar, in elke stap en na het nakijken:
        geen tekst over een rand van een vak (de randen van Vraag, het klad en de rechterkolom blijven heel), het
        hele verhaal staat er (tot het vraagteken) en Tip heeft minstens één rij."""
        from leeravontuur.terminal import indeling as I
        from leeravontuur.terminal.vraagstukvakken import VRAAG_B
        R, D = curses.KEY_RIGHT, curses.KEY_DOWN
        rand = set("│╭╮╰╯├┤─ ")  # een rand, of leeg (onder de vakken na het nakijken)
        for jaar in ("3", "4", "5", "6", "m1"):
            vragen = vraagstukken(jaar, zaden=(0, 1, 2))
            toetsen = []
            for v in vragen:
                fout = fout_getal(v)
                toetsen += [R, " ", R, " ", D, R, R, " ", D, "+", ":", D, *"12+3=15", OK, F1, F1, F1, F1, D,
                            *fout, OK, TAB, *fout, OK, OK]
            for h, w in ((30, 120), (40, 120), (67, 240)):
                with self.subTest(jaar=jaar, maat=(h, w)):
                    self.tearDown()
                    self.setUp()
                    scherm, app = self.speel_vs(vragen, toetsen, hoogte=h, breedte=w)
                    self.assertEqual(len(app.opslag.antwoorden(app.kind.id)), len(vragen))
                    ind = I.oefenscherm(h, w, maatje=True, klad=True, vraag_b=VRAAG_B)
                    # de linkerrand, de rechterrand van links en het klad samen (daar eindigen ook de spiekbrief en de
                    # vakken na het nakijken) en de randen van de rechterkolom
                    kolommen = {ind.links.x, ind.maatje.x, ind.maatje.rechts - 1,
                                (ind.klad.rechts if ind.klad else ind.links.rechts) - 1}
                    beelden = [b for b in scherm.beelden if "╭─┤ Stappen ├" in b]
                    self.assertGreater(len(beelden), 10 * len(vragen) // 2)
                    for b in beelden:
                        rijen = b.splitlines()
                        for y in range(ind.blok.y + 3, ind.blok.onder):
                            for x in kolommen:
                                self.assertIn(rijen[y][x], rand, f"rij {y}, kolom {x}:\n{b}")
                        self.assertIn("?", b)
                        if "[F1]" in b:
                            tip = next(i for i, r in enumerate(rijen) if "╭─┤ Tip" in r)
                            self.assertNotIn("╰", rijen[tip + 1][ind.links.x:ind.links.x + 3])


class TestSpeurneusSchatten(Basis):
    """Fase 5b: de Speurneus (met Stappen: Welke regel? Waarom fout?) en Schatten en controleren (zonder Stappen) in
    vakken: het verhaal en de keuzes in Vraag, de tip in Tip, de spiekbrief, het maatje."""

    def vragen(self, oid, jaar, n=6):
        """n vragen met een verhaal (Schatten heeft sinds 0.48 ook vragen zonder verhaal: die test test_inzicht.py)."""
        o = ONDERWERPEN[oid]
        with zonder_nieuwe_soorten():
            return o, [o.maak(jaar, rng=random.Random(z)) for z in range(n)]

    def speel_vast(self, oid, jaar, toetsen, n=6, **opties):
        o, vragen = self.vragen(oid, jaar, n)
        with mock.patch.object(Oefenaar, "nieuwe_vragen", lambda self, o_, j: [(o, v) for v in vragen]):
            scherm, app = self.speel([*naar(o, "Enter"), *toetsen, ESC, ESC, ESC, ESC, ESC, ESC], **opties)
        return scherm, app, vragen

    def test_bewaard_zoals_op_het_gewone_scherm(self):
        D = curses.KEY_DOWN
        gevallen = [("wiskunde.vraagstukken.speurneus", [F1, "1", "b", OK, D, OK, D, OK, OK, "2", "a", OK, "0"]),
                    ("wiskunde.vraagstukken.schatten", [F1, "b", OK, D, OK, OK, "a", OK])]
        velden = ("vraag", "gegeven", "juist", "diagnose", "hulp", "extra", "verwacht", "vaardigheid", "modus")
        for oid, toetsen in gevallen:
            with self.subTest(oid=oid):
                self.tearDown()
                self.setUp()
                scherm, app, _ = self.speel_vast(oid, "5", toetsen)
                uit = [{k: r[k] for k in velden} for r in app.opslag.antwoorden(app.kind.id)]
                self.assertTrue(self.ergens(scherm, "╭─┤ Vraag 1 van 6 ├"))
                self.assertGreaterEqual(len(uit), 3)
                zoals_vroeger(self, f"TestSpeurneusSchatten.test_bewaard_zoals_op_het_gewone_scherm:{oid}", uit)

    def test_speurneus_stappen_en_klikken(self):
        scherm, _, vragen = self.speel_vast("wiskunde.vraagstukken.speurneus", "5", ["1"])
        beeld = next(b for b in reversed(scherm.beelden) if "╭─┤ Stappen ├" in b)
        for tekst in ("✔ 1 Welke regel?", "regel 1", "▸ 2 Waarom fout?", "Wat ging er mis in regel 1?", "▸ a)",
                      "┤ Maatje ├", "╭─┤ Tip ├"):
            self.assertIn(tekst, beeld)
        scherm, _, _ = self.speel_vast("wiskunde.vraagstukken.speurneus", "5", ["1", ("klik_op", ("terug",))])
        self.assertIn("▸ 1 Welke regel?", next(b for b in reversed(scherm.beelden) if "╭─┤ Stappen ├" in b))

    def test_schatten_zonder_stappen_de_tip_in_tip(self):
        scherm, _, vragen = self.speel_vast("wiskunde.vraagstukken.schatten", "5", [F1])
        beeld = next(b for b in reversed(scherm.beelden) if "┤ Vraag 1 van 6 ├" in b)
        self.assertNotIn("Stappen", beeld)
        self.assertIn("┤ Maatje ├", beeld)
        self.assertIn("Rond de getallen af", beeld)
        self.assertIn("┤ F1 leerstof ├", beeld)

    def test_examen_niets_verklappen(self):
        from leeravontuur.kern import reeks
        for oid, toetsen in (("wiskunde.vraagstukken.speurneus", ["1", "b"]), ("wiskunde.vraagstukken.schatten", ["b"])):
            with self.subTest(oid=oid), mock.patch.object(reeks.Hulp, "ALLES", reeks.Hulp.EXAMEN):
                scherm, app, _ = self.speel_vast(oid, "5", toetsen)
                beeld = next(b for b in scherm.beelden if "Je antwoord is bewaard." in b)
                beeld = "\n".join(beeld.splitlines()[4:])  # de kop (de reeks) hoort niet bij het vraagstuk
                for tekst in ("✔", "✘", "Wat ging er mis?", "[F1]", "┤ Leerstof ├"):
                    self.assertNotIn(tekst, beeld)
                self.assertIn("•", beeld)

    def test_past_op_elke_grootte_in_elk_leerjaar(self):
        """Elke Speurneus en elke keuzevraag (12 per leerjaar): geen tekst over een rand, het hele verhaal staat er en
        Tip heeft minstens één rij; ook als de redenen er staan en na het nakijken."""
        from leeravontuur.terminal import indeling as I
        rand = set("│╭╮╰╯├┤─ ")
        gevallen = [("wiskunde.vraagstukken.speurneus", [F1, "1", "b", OK], ("4", "5", "6", "m1")),
                    ("wiskunde.vraagstukken.schatten", [F1, "b", OK], ("3", "4", "5", "6", "m1"))]
        for oid, per_vraag, jaren in gevallen:
            for jaar in jaren:
                for h, w in ((30, 120), (40, 120), (67, 240)):
                    with self.subTest(oid=oid, jaar=jaar, maat=(h, w)):
                        self.tearDown()
                        self.setUp()
                        scherm, app, vragen = self.speel_vast(oid, jaar, per_vraag * 12, n=12, hoogte=h, breedte=w)
                        self.assertEqual(len(app.opslag.antwoorden(app.kind.id)), 12)
                        ind = I.oefenscherm(h, w, maatje=True)
                        kolommen = {ind.links.x, ind.links.rechts - 1, ind.maatje.x, ind.maatje.rechts - 1}
                        beelden = [b for b in scherm.beelden if "╭─┤ Vraag " in b]
                        self.assertGreater(len(beelden), 24)
                        for b in beelden:
                            rijen = b.splitlines()
                            for y in range(ind.blok.y + 3, ind.blok.onder):
                                for x in kolommen:
                                    self.assertIn(rijen[y][x], rand, f"rij {y}, kolom {x}:\n{b}")
                            self.assertIn("?", b)
                            if "[F1]" in b:
                                tip = next(i for i, r in enumerate(rijen) if "╭─┤ Tip" in r)
                                self.assertNotIn("╰", rijen[tip + 1][ind.links.x:ind.links.x + 3])


class TestMaatjeBallon(unittest.TestCase):
    """De ballon van het maatje staat er heel of niet: nooit afgebroken midden in een zin (een kort vak boven
    Stappen)."""

    def ballon(self, h, tekst):
        from types import SimpleNamespace
        from leeravontuur.terminal import indeling as I
        gezet = []
        s = SimpleNamespace(put=lambda y, x, t, rol=None: gezet.append((y, t)))
        zelf = SimpleNamespace(s=s, app=None)
        with mock.patch.object(OS.AV, "kan_pixels", lambda s: False), mock.patch.object(OS.vak, "teken", lambda *a, **k: None):
            Oefenaar.teken_maatje(zelf, I.Rechthoek(1, 60, h, 20), False, False, "normaal", tekst, False)
        return [t for y, t in gezet if y >= 1 + I.MAATJE_H - 2]

    def test_heel_of_niet(self):
        from leeravontuur.terminal import indeling as I
        self.assertEqual(self.ballon(I.MAATJE_H, "Niet erg, volgende lukt!"), [])  # 2 regels, plaats voor 1
        self.assertEqual(self.ballon(I.MAATJE_H, "Goed zo!"), ["Goed zo!"])
        self.assertEqual(self.ballon(22, "Niet erg, volgende lukt!"), ["Niet erg,", "volgende lukt!"])


class TestGestapeld(unittest.TestCase):
    """0.49: breuken zoals op papier (terminal/breuk.py, werk/afgewerkt/wiskunde/breuken.md)."""

    def test_stapel(self):
        from leeravontuur.terminal import breuk as BR
        self.assertEqual(BR.stapel("7 × 8 ="), ["7 × 8 ="])
        boven, midden, onder = BR.stapel("1/3 + 11/12 =")
        self.assertEqual(midden, "─── + ──── =")
        self.assertEqual((boven, onder), (" 1     11", " 3     12"))
        self.assertEqual(BR.stapel("2/3 = ?/12")[0], " 2     ?")
        self.assertEqual(BR.stapel("0,5 en 3,4"), ["0,5 en 3,4"])  # geen breuk
        for tekst in ("Maak eerst gelijknamig (noemer 9): 1/3 = 3/9.", "125/1000 = 1/8"):
            self.assertTrue(all(len(r) <= len(tekst) for r in BR.stapel(tekst)))

    def test_ontleed_en_pijltjes(self):
        import curses
        from leeravontuur.terminal import breuk as BR
        self.assertEqual(BR.ontleed("1 3/4"), ("1", "3", "4"))
        self.assertEqual(BR.ontleed("3/"), ("", "3", ""))
        self.assertEqual(BR.ontleed("2 "), ("2", "", None))
        self.assertEqual(BR.ontleed("-5/9"), ("", "-5", "9"))
        self.assertEqual(BR.breuk_toets("3", curses.KEY_DOWN), "3/")
        self.assertEqual(BR.breuk_toets("", curses.KEY_DOWN), "")
        self.assertEqual(BR.breuk_toets("3/", curses.KEY_UP), "3")
        self.assertIsNone(BR.breuk_toets("3", ord("4")))


class _Vlak:
    """Een vlak dat alleen put kent (genoeg voor vak.teken en vak.lijst)."""

    def __init__(self, h, w):
        self.raster, self.zones = [[" "] * w for _ in range(h)], None

    def put(self, y, x, tekst, rol=None):
        for i, c in enumerate(tekst):
            if 0 <= y < len(self.raster) and 0 <= x + i < len(self.raster[0]):
                self.raster[y][x + i] = c

    def rijen(self):
        return ["".join(r).rstrip() for r in self.raster]


class TestUitlegGestapeld(unittest.TestCase):
    def test_stapelen_zoveel_als_past_van_onderaan(self):
        """#124: past de hele gestapelde uitleg niet, dan staat de laatste regel (de som) toch gestapeld."""
        from types import SimpleNamespace
        from leeravontuur.terminal.indeling import Rechthoek
        uitleg = [("1/3 = 3/9", "accent"), ("1/9 = 1/9", "accent"), ("3/9 + 1/9 = 4/9", "accent")]
        for h, gestapeld in ((11, 3), (9, 2), (7, 1), (5, 0)):
            s = _Vlak(h, 40)
            scherm = SimpleNamespace(s=s, blad={}, blad_zicht={})
            scherm.pagina = lambda *a: OS.OefenScherm.pagina(scherm, *a)
            OS.OefenScherm.teken_uitleg(scherm, Rechthoek(0, 0, h, 40), "fout", uitleg, True)
            binnen = "\n".join(s.rijen()[1:-1])
            with self.subTest(h=h):
                self.assertEqual(sum("───" in r for r in s.rijen()[1:-1]), gestapeld)
                self.assertNotIn("…", binnen)
                if gestapeld:
                    self.assertNotIn("4/9", binnen)  # de som gestapeld
                    self.assertTrue(s.rijen()[-2].strip().startswith("│"))


class TestGestapeldScherm(Basis):
    def test_vraag_en_antwoord_gestapeld(self):
        """Een breuk staat gestapeld in de vraag; het antwoord in twee vakjes (↓ = naar de noemer); bewaard als 5/4."""
        from leeravontuur.kern.wiskunde import breuken as B
        v = B.OPTELLEN.maak("5", rng=random.Random(3), data={"soort": "ongelijknamig"})
        self.assertTrue(v.gestapeld)
        x = v.data["x"]
        juist = f"{v.antwoord.numerator}/{v.antwoord.denominator}"
        t, n = juist.split("/")
        o = ONDERWERPEN[B.OPTELLEN.id]
        with mock.patch.object(Oefenaar, "nieuwe_vragen", lambda self, o_, jaar: [(o, v)]):
            scherm, app = self.speel([*naar(o, "Enter"), *t, curses.KEY_DOWN, *n, OK, OK])
        beeld = vraagbeeld(scherm, "┤ Vraag 1 van 1 ├")
        rijen = beeld.splitlines()
        streep = next(i for i, r in enumerate(rijen) if r.startswith("│") and "───" in r and "=" in r)
        self.assertIn(x.split("/")[1], rijen[streep + 1])  # de noemer onder de streep
        self.assertNotIn(x, beeld.split("╭─┤ Tip")[0])  # niet op één regel in het vak Vraag
        self.assertIn("Typ de teller, dan / (of ↓)", beeld)
        rij = app.opslag.antwoorden(app.kind.id)[0]
        self.assertEqual(rij["gegeven"], juist)
        self.assertTrue(rij["juist"])
