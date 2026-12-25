"""W9 (0.54, #128): de extra's op het rasterveld (breuk × breuk, zelf een staafdiagram, figuurpatronen, verschuiven
bij Spiegelen) en de kans-simulatie als beeld (turven, zonder punten)."""
import random
import unittest
from unittest import mock

from leeravontuur.kern import catalogus  # noqa: F401  (registreert alle onderwerpen)
from leeravontuur.kern.instellingen import Instellingen
from leeravontuur.kern.modellen import Rasterveld, raster_tekst
from leeravontuur.kern.wiskunde import breuken as B
from leeravontuur.kern.wiskunde import data as DA
from leeravontuur.kern.wiskunde import figuurpatronen as FP
from leeravontuur.kern.wiskunde import getallen as G
from leeravontuur.kern.wiskunde import spiegelen as SP
from leeravontuur.terminal import modellen as TM
from leeravontuur.terminal.nepscherm import NepScherm
from leeravontuur.terminal.rasterveld import RasterInvoer, lees_juist
from leeravontuur.terminal.scherm import ENTER_TOETS, Scherm

try:
    from .test_schermen import ESC, OK, Basis, vaste_vraag
    from .test_schermen import naar as naar_onderwerp
except ImportError:
    from test_schermen import ESC, OK, Basis, vaste_vraag
    from test_schermen import naar as naar_onderwerp

JAREN = ("3", "4", "5", "6", "m1")
MAX_TEKST = 108  # zoals test_stabiliteit: een vraag past in het vak bij 80 × 24


def vragen(o, soort, zaden=range(60)):
    for jaar in JAREN:
        p = o.parameters(jaar)
        if p and soort in p["soorten"]:
            for zaad in zaden:
                yield jaar, o.maak(jaar, rng=random.Random(zaad), data={"soort": soort})


def kleur(v, o, vakjes):
    """Kleurt de vakjes (met een klik op elk) en drukt Enter: (tekst, gelezen)."""
    obj = RasterInvoer(v, o)
    for vak in vakjes:
        obj.toets(("vak", vak))
    return obj.toets(ENTER_TOETS)


class TestBreukRaster(unittest.TestCase):
    O = B.BREUK_VAN

    def test_alleen_5de_en_6de(self):
        self.assertEqual([j for j in JAREN if "maal_raster" in (self.O.parameters(j) or {}).get("soorten", [])],
                         ["5", "6"])

    def test_juist_en_uitleg(self):
        for jaar, v in vragen(self.O, "maal_raster"):
            x, y = map(__import__("fractions").Fraction, (v.data["x"], v.data["y"]))
            m = v.model
            self.assertEqual((m.rijen, m.kolommen, m.as_kolom), (x.denominator, y.denominator, y.numerator))
            self.assertLessEqual(len(v.tekst), MAX_TEKST)
            juist = lees_juist(v.antwoord)
            self.assertEqual(len(juist), x.numerator * y.numerator)  # het product: a·c van de n1·n2 vakjes
            _, gelezen = kleur(v, self.O, juist)
            self.assertTrue(self.O.nakijken(v, gelezen))
            uitleg = " ".join(self.O.uitleg(v))
            self.assertIn(f"{x.numerator * y.numerator} van de {x.denominator * y.denominator} vakjes", uitleg)
            self.assertIn(B._b(x * y), uitleg)
            self.assertTrue(self.O.tip(v))
            self.assertIsNone(self.O.oplossing(v))

    def test_denkfouten(self):
        for _, v in vragen(self.O, "maal_raster", range(20)):
            x, y = map(__import__("fractions").Fraction, (v.data["x"], v.data["y"]))
            a, n1, c, n2 = x.numerator, x.denominator, y.numerator, y.denominator
            hele_rij = raster_tekst({(r, k) for r in range(a) for k in range(n2)})
            self.assertEqual(self.O.diagnose(v, hele_rij)[0], "raster_hele_rij")
            onderaan = raster_tekst({(r, k) for r in range(n1 - a, n1) for k in range(c)})
            if onderaan != v.antwoord:
                self.assertEqual(self.O.diagnose(v, onderaan)[0], "raster_rest")
            self.assertIsNone(self.O.diagnose(v, v.antwoord))
            self.assertFalse(self.O.nakijken(v, hele_rij))
        for code in ("raster_hele_rij", "raster_rest"):
            self.assertIn(code, self.O.denkfouten)

    def test_scherm_met_klik(self):
        """Het hele scherm: de vakjes aanklikken (via de klikzone), Enter, juist bewaard."""
        v = self.O.maak("5", rng=random.Random(3), data={"soort": "maal_raster"})
        klikken = [("klik_op", ("vak", vak)) for vak in sorted(lees_juist(v.antwoord))]
        b = Basis()
        b.setUp()
        try:
            o = b.opslag(("Test", "5"))
            with mock.patch.object(self.O, "maak", vaste_vraag(self.O, [v, v])):
                scherm, app = b.speel([*naar_onderwerp(self.O), *klikken, OK, *[ESC] * 7], opslag=o)
            rij = o.antwoorden(app.kind.id)[0]
            self.assertTrue(rij["juist"])
        finally:
            b.tearDown()


class TestStaafdiagramMaken(unittest.TestCase):
    O = DA.GRAFIEKEN

    def test_leerjaren(self):
        self.assertEqual([j for j in JAREN if "maken" in self.O.parameters(j)["soorten"]], ["4", "5", "6"])

    def test_juist_en_labels(self):
        for jaar, v in vragen(self.O, "maken"):
            self.assertLessEqual(len(v.tekst), MAX_TEKST)
            m = v.model
            self.assertEqual(m.onder, v.data["labels"])
            self.assertTrue(all(len(lab) <= 2 for lab in m.onder))
            juist = lees_juist(v.antwoord)
            for k, w in enumerate(v.data["waarden"]):  # elke staaf van onderaan, w : stap vakjes hoog
                kolom = {r for r, kk in juist if kk == k}
                h = w // v.data["stap"]
                self.assertEqual(kolom, set(range(DA.MAKEN_RIJEN - h, DA.MAKEN_RIJEN)))
            _, gelezen = kleur(v, self.O, juist)
            self.assertTrue(self.O.nakijken(v, gelezen))
            self.assertTrue(self.O.uitleg(v) and self.O.tip(v))

    def test_denkfouten(self):
        gezien = set()
        for _, v in vragen(self.O, "maken", range(30)):
            st, w = v.data["stap"], v.data["waarden"]
            hoog = [x // st for x in w]
            boven = raster_tekst({(DA.MAKEN_RIJEN - 1 - r, k) for r, k in DA._staven(hoog)})
            self.assertEqual(self.O.diagnose(v, boven)[0], "maken_boven")
            gezien.add("maken_boven")
            if st > 1:
                fout = raster_tekst(DA._staven([min(x, DA.MAKEN_RIJEN) for x in w]))
                if fout != v.antwoord:
                    self.assertEqual(self.O.diagnose(v, fout)[0], "maken_stap")
                    gezien.add("maken_stap")
        self.assertEqual(gezien, {"maken_boven", "maken_stap"})

    def test_tekenen_met_labels(self):
        """Labels van 2 tekens: 3 tekens per vakje, de labels op een rij onder het rooster."""
        m = Rasterveld(8, 5, onder=["ma", "di", "wo", "do", "vr"])
        s = Scherm(NepScherm(), Instellingen(), False)
        h, b = TM.teken_model(s, 1, m, x0=2)
        self.assertEqual((h, b), (9, 13))
        self.assertIn("ma di wo do vr", s.win.tekst())


class TestFiguurpatronen(unittest.TestCase):
    O = G.GETALLENLIJN

    def test_waar(self):
        for jaar in JAREN:
            p = self.O.parameters(jaar)
            self.assertEqual("figuur" in p["soorten"], "patroon" in p["soorten"], jaar)

    def test_elke_vorm(self):
        vormen = set()
        for jaar, v in vragen(self.O, "figuur"):
            vormen.add(v.data["vorm"])
            self.assertIn(v.data["vorm"], self.O.parameters(jaar)["figuren"])
            m = v.model
            self.assertLessEqual(m.kolommen, 13)
            juist = lees_juist(v.antwoord)
            self.assertTrue(all(k >= m.as_kolom for _, k in juist))  # rechts van de stippellijn
            self.assertFalse(juist & m.vast)
            self.assertEqual(len(juist), v.data["aantallen"][3])
            _, gelezen = kleur(v, self.O, juist)
            self.assertTrue(self.O.nakijken(v, gelezen))
            self.assertIn(f"Figuur 4 heeft {len(juist)} vakjes", " ".join(self.O.uitleg(v)))
            self.assertTrue(self.O.tip(v))
        self.assertEqual(vormen, set(FP.VORMEN))

    def test_denkfouten(self):
        v = self.O.maak("6", rng=random.Random(0), data={"soort": "figuur"})
        for zaad in range(50):
            v = self.O.maak("6", rng=random.Random(zaad), data={"soort": "figuur"})
            if v.data["vorm"] == "vierkant":
                break
        b = v.data["begin"][3]
        drie = raster_tekst({(FP.HOOG - 1 - y, b + x) for x in range(3) for y in range(3)})
        self.assertEqual(self.O.diagnose(v, drie)[0], "figuur_herhaald")
        veertien = raster_tekst(sorted(lees_juist(v.antwoord))[:14])  # 9 + 5: alsof er weer 5 bij komen
        self.assertEqual(self.O.diagnose(v, veertien)[0], "figuur_vaste_groei")
        self.assertIsNone(self.O.diagnose(v, v.antwoord))

    def test_tekenen_cijfers_onder_de_figuren(self):
        v = self.O.maak("6", rng=random.Random(2), data={"soort": "figuur"})
        s = Scherm(NepScherm(), Instellingen(), False)
        h, _ = TM.teken_model(s, 1, v.model, x0=2)
        self.assertEqual(h, FP.HOOG + 1)
        rij = s.win.tekst().splitlines()[1 + FP.HOOG]
        self.assertEqual([c for c in rij if c.strip()], ["1", "2", "3", "4"])


class TestVerschuiven(unittest.TestCase):
    O = SP.SPIEGELEN

    def test_juist_geen_overlap(self):
        twee = False
        for jaar, v in vragen(self.O, "verschuiven"):
            vast = lees_juist(v.data["vast"])
            juist = lees_juist(v.antwoord)
            dr, dk = v.data["dr"], v.data["dk"]
            self.assertTrue(dr or dk)
            twee |= bool(dr and dk)
            self.assertEqual(juist, {(r + dr, k + dk) for r, k in vast})
            self.assertFalse(juist & vast)
            self.assertTrue(all(0 <= r < SP.RIJEN and 0 <= k < SP.KOLOMMEN for r, k in juist))
            self.assertNotIn(tuple(v.data["start"]), juist)  # de cursor verklapt niets
            self.assertLessEqual(len(v.tekst), MAX_TEKST)
            _, gelezen = kleur(v, self.O, juist)
            self.assertTrue(self.O.nakijken(v, gelezen))
            self.assertTrue(self.O.uitleg(v) and self.O.tip(v))
        self.assertTrue(twee)  # vanaf het 5de soms naar rechts én naar onder

    def test_denkfouten(self):
        """Gespiegeld in plaats van verschoven, of de juiste figuur op een verkeerde plaats (geen crash)."""
        for _, v in vragen(self.O, "verschuiven", range(20)):
            vast = lees_juist(v.data["vast"])
            juist = lees_juist(v.antwoord)
            spiegel = SP.spiegel(juist, as_kolom=SP.KOLOMMEN // 2)
            d = self.O.diagnose(v, raster_tekst(spiegel))
            if SP.vorm(spiegel) != SP.vorm(vast):
                self.assertEqual(d[0], "schuif_gespiegeld")
            if v.data["dk"]:
                eentje = {(r, k - 1) for r, k in juist}
                if not eentje & vast:
                    self.assertEqual(self.O.diagnose(v, raster_tekst(eentje))[0], "schuif_afstand")
            self.assertIsNone(self.O.diagnose(v, "0,0"))

    def test_leerjaren(self):
        self.assertEqual([j for j in JAREN if "verschuiven" in (self.O.parameters(j) or {}).get("soorten", [])],
                         ["4", "5", "6", "m1"])


class TestKansExperiment(unittest.TestCase):
    O = DA.KANS

    def test_turven(self):
        self.assertEqual(DA.turven(0), "-")  # geen enkele: een streepje
        self.assertEqual(DA.turven(7).replace(" ", ""), "||||╱||")

    def test_juist_is_de_waarschijnlijkste_zak(self):
        for jaar, v in vragen(self.O, "experiment"):
            self.assertEqual(v.invoer, "meerkeuze")
            self.assertLessEqual(len(v.tekst), MAX_TEKST)
            rood, k = v.data["rood"], v.data["kandidaten"]
            boven = "\n".join(v.model.boven)
            self.assertEqual(boven.count("|") + boven.count("╱"), DA.TREKKEN)  # 20 turven: rode en blauwe samen
            kans = {c: (c / 5) ** rood * (1 - c / 5) ** (DA.TREKKEN - rood) for c in k}
            self.assertEqual(v.antwoord, DA._vijf(max(kans, key=kans.get)))
            self.assertEqual(len(v.model.opties), 3)
            self.assertTrue(self.O.nakijken(v, v.antwoord))
            fout = next(o for o in v.model.opties if o != v.antwoord)
            self.assertFalse(self.O.nakijken(v, fout))
            self.assertTrue(self.O.uitleg(v) and self.O.tip(v))

    def test_leerjaren(self):
        self.assertEqual([j for j in JAREN if "experiment" in (self.O.parameters(j) or {}).get("soorten", [])],
                         ["5", "6", "m1"])
