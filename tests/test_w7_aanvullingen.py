"""W7 (0.52): wat in W6 vergeten werd. Hoeken vanaf L3 (vergelijken, ordenen, samenstellen), een route op de
Schatkaart, het aanzicht van een grondplan (de invultabel met meer rijen) en de structuur dichtheid bij Vraagstukken."""
import curses
import random
import unittest
from decimal import Decimal as D

from leeravontuur.kern import catalogus  # noqa: F401  (registreert alle onderwerpen)
from leeravontuur.kern.getal import fmt
from leeravontuur.kern.instellingen import Instellingen
from leeravontuur.kern.modellen import invul_waarden
from leeravontuur.kern.wiskunde import figuren as F
from leeravontuur.kern.wiskunde import vraagstukken as VS
from leeravontuur.kern.wiskunde.meetkunde import COORDINATEN, HOEKEN, lees_coord
from leeravontuur.terminal.balk import CoordInvoer
from leeravontuur.terminal.invultabel import InvultabelInvoer
from leeravontuur.terminal.keuzes import OrdenInvoer
from leeravontuur.terminal.nepscherm import NepScherm
from leeravontuur.terminal.scherm import ENTER_TOETS, Scherm

JAREN = ("3", "4", "5", "6", "m1")


def vragen(o, soort, jaren=JAREN, zaden=range(25), sleutel="soort"):
    for jaar in jaren:
        p = o.parameters(jaar)
        if p and soort in p.get("soorten", []):
            for zaad in zaden:
                yield jaar, o.maak(jaar, rng=random.Random(zaad), data={sleutel: soort})


class TestHoeken(unittest.TestCase):
    def test_vanaf_het_derde_leerjaar(self):
        p = HOEKEN.parameters("3")
        self.assertEqual(set(p["soorten"]), {"tekening", "vergelijk", "samenstellen"})
        self.assertNotIn("graden", p["soorten"])
        self.assertIn("ordenen", HOEKEN.parameters("4")["soorten"])

    def test_vergelijk_met_een_rechte_hoek(self):
        for jaar, v in vragen(HOEKEN, "vergelijk"):
            g = v.data["graden"]
            self.assertEqual(v.antwoord, "<" if g < 90 else "=" if g == 90 else ">")
            self.assertEqual(v.model.graden, g)
            self.assertTrue(HOEKEN.nakijken(v, HOEKEN.lees_vraag(v, v.antwoord)))
            if v.antwoord != "=":
                fout = ">" if v.antwoord == "<" else "<"
                self.assertEqual(HOEKEN.diagnose(v, HOEKEN.lees_vraag(v, fout))[0], "hoek_vergelijk_omgekeerd")
            if jaar == "3":
                self.assertNotIn("°", " ".join(HOEKEN.uitleg(v)))  # in het 3de leerjaar nog geen graden

    def test_ordenen(self):
        for jaar, v in vragen(HOEKEN, "ordenen"):
            juist = v.antwoord.split(" < ")
            graden = [int(t.rstrip("°")) for t in juist]
            self.assertEqual(graden, sorted(graden))
            self.assertEqual(len(set(graden)), 4)
            self.assertEqual(sorted(v.model.items), sorted(juist))
            if jaar == "4":
                self.assertTrue(all(g < 180 for g in graden))
            omgekeerd = " < ".join(reversed(juist))
            self.assertEqual(HOEKEN.diagnose(v, HOEKEN.lees_vraag(v, omgekeerd))[0], "omgekeerd_geordend")

    def test_ordenen_op_het_scherm(self):
        v = HOEKEN.maak("5", rng=random.Random(3), data={"soort": "ordenen"})
        obj = OrdenInvoer(v, HOEKEN)
        juist = v.antwoord.split(" < ")
        for plaats, item in enumerate(juist):  # met een klik oppakken en neerleggen
            obj.toets(("item", obj.items.index(item)))
            obj.toets(("item", plaats))
        tekst, gelezen = obj.toets(ENTER_TOETS)
        self.assertTrue(HOEKEN.nakijken(v, HOEKEN.lees_vraag(v, gelezen)))

    def test_samenstellen(self):
        for jaar, v in vragen(HOEKEN, "samenstellen"):
            if jaar == "3":  # zonder graden: wat voor hoek?
                self.assertEqual(v.invoer, "woord")
                self.assertIn(v.antwoord, HOEKEN.parameters("3")["hoeken"])
                self.assertTrue(HOEKEN.nakijken(v, HOEKEN.lees_vraag(v, v.antwoord + "e hoek")))
                continue
            a, b = v.data["a"], v.data["b"]
            self.assertEqual(v.antwoord, D(a + b))
            self.assertLessEqual(a + b, 360 if "vol" in HOEKEN.parameters(jaar)["hoeken"] else 180)
            if a != b:
                self.assertEqual(HOEKEN.diagnose(v, D(abs(a - b)))[0], "samenstellen_afgetrokken")

    def test_denkfouten_hebben_een_omschrijving(self):
        for code in ("hoek_vergelijk_omgekeerd", "omgekeerd_geordend", "samenstellen_afgetrokken"):
            self.assertIn(code, HOEKEN.denkfouten)


class TestRoute(unittest.TestCase):
    def test_route_komt_uit_op_de_kaart(self):
        for soort in ("route", "assen_route"):
            for jaar, v in vragen(COORDINATEN, soort):
                d, kaart = v.data, v.model
                self.assertEqual((d["x"], d["y"]), (d["sx"] + d["dx"], d["sy"] + d["dy"]))
                self.assertIn(d["x"], kaart.xs())
                self.assertIn(d["y"], kaart.ys())
                self.assertNotEqual((d["dx"], d["dy"]), (0, 0))
                self.assertEqual(kaart.punten, {(d["sx"], d["sy"]): ("S", "accent")})
                self.assertEqual(bool(kaart.assen), soort == "assen_route")
                self.assertTrue(COORDINATEN.nakijken(v, COORDINATEN.lees_vraag(v, v.antwoord)))
                self.assertLessEqual(len(v.tekst), 108)
        self.assertIn("route", COORDINATEN.parameters("4")["soorten"])
        self.assertNotIn("assen_route", COORDINATEN.parameters("4")["soorten"])

    def test_stappen_omgewisseld(self):
        gezien = 0
        for jaar, v in vragen(COORDINATEN, "route"):
            d, kaart = v.data, v.model
            x, y = d["sx"] + d["dy"], d["sy"] + d["dx"]
            if x in kaart.xs() and y in kaart.ys():
                self.assertEqual(COORDINATEN.diagnose(v, kaart.naam(x, y))[0], "route_verwisseld")
                gezien += 1
        self.assertGreater(gezien, 10)

    def test_met_een_klik(self):
        v = COORDINATEN.maak("4", rng=random.Random(2), data={"soort": "route"})
        obj = CoordInvoer(v, COORDINATEN)
        tekst, gelezen = obj.toets(("punt", v.data["x"], v.data["y"]))
        self.assertTrue(COORDINATEN.nakijken(v, COORDINATEN.lees_vraag(v, gelezen)))
        self.assertEqual(lees_coord(v.model, gelezen), (v.data["x"], v.data["y"]))


class TestAanzicht(unittest.TestCase):
    def test_het_hoogste_per_kolom(self):
        self.assertNotIn("aanzicht", F.FIGUREN.parameters("4")["soorten"])
        for jaar, v in vragen(F.FIGUREN, "aanzicht", ("5", "6", "m1")):
            getallen = v.data["getallen"]
            hoog = [max(k) for k in zip(*getallen)]
            self.assertEqual(invul_waarden(v.antwoord), [str(h) for h in hoog])
            self.assertEqual(len(v.model.rijen), len(getallen) + 1)  # het grondplan + de rij om in te vullen
            self.assertEqual(v.model.lege(), [(len(getallen), k) for k in range(len(hoog))])
            self.assertTrue(F.FIGUREN.nakijken(v, F.FIGUREN.lees_vraag(v, v.antwoord)))
            som = " en ".join(str(sum(k)) for k in zip(*getallen))
            self.assertEqual(F.FIGUREN.diagnose(v, F.FIGUREN.lees_vraag(v, som))[0], "aanzicht_opgeteld")
            self.assertLessEqual(len(v.tekst), 108)
            uitleg = F.FIGUREN.uitleg(v)   # #133: één regel, past ook onder een grondplan van 3 rijen
            self.assertEqual(len(uitleg), 1)
            self.assertLessEqual(len(uitleg[0]), 52)   # één regel in het vak "Wat ging er mis?" (80×24)
            self.assertIn(", ".join(str(h) for h in hoog[:-1]) + f" en {hoog[-1]}.", uitleg[0])

    def test_invultabel_met_meer_rijen(self):
        v = F.FIGUREN.maak("6", rng=random.Random(1), data={"soort": "aanzicht"})
        obj = InvultabelInvoer(v, F.FIGUREN)
        n = len(v.model.rijen)
        self.assertEqual(obj.hoogte(), 2 * n + 2)
        s = Scherm(NepScherm(), Instellingen(), False)
        obj.x0 = 4
        obj.teken(s, 2)
        rijen = s.win.tekst().splitlines()
        self.assertTrue(rijen[2].lstrip().startswith("┌"))
        self.assertIn("└", rijen[2 + 2 * n])
        self.assertIn("van voren", rijen[1 + 2 * n])
        for w in invul_waarden(v.antwoord):  # invullen met toetsen
            for c in w:
                obj.toets(ord(c))
            obj.toets(curses.KEY_RIGHT)
        tekst, gelezen = obj.toets(ENTER_TOETS)
        self.assertTrue(F.FIGUREN.nakijken(v, F.FIGUREN.lees_vraag(v, gelezen)))
        obj.teken(s, 2, uitslag=True)  # na het nakijken: ✔ onder de tabel
        self.assertIn("✔", s.win.tekst().splitlines()[2 + 2 * n + 1])


class TestDichtheid(unittest.TestCase):
    def maak(self, jaar, variant, zaad):
        return VS.VRAAGSTUKKEN.maak_met(VS.VRAAGSTUKKEN.parameters(jaar), random.Random(zaad),
                                         {"structuur": "dichtheid", "variant": variant})

    def test_in_de_leerlijn(self):
        self.assertIn("dichtheid/massa", VS.VRAAGSTUKKEN.parameters("6")["structuren"])
        self.assertIn("dichtheid/balk", VS.VRAAGSTUKKEN.parameters("m1")["structuren"])
        self.assertFalse(any(s.startswith("dichtheid") for s in VS.VRAAGSTUKKEN.parameters("5")["structuren"]))

    def test_de_uitkomst_klopt(self):
        for zaad in range(30):
            m = self.maak("6", "massa", zaad).model
            g = m.gegevens
            self.assertEqual(m.stappen[-1].uitkomst, g["V"].waarde * g["d"].waarde)
            m = self.maak("6", "volume", zaad).model
            g = m.gegevens
            self.assertEqual(m.stappen[-1].uitkomst * g["d"].waarde, g["m"].waarde)
            self.assertEqual(m.stappen[-1].uitkomst % 1, 0)  # een heel aantal cm³
            m = self.maak("m1", "balk", zaad).model
            g = m.gegevens
            self.assertEqual(m.stappen[-1].uitkomst, g["l"].waarde * g["b"].waarde * g["h"].waarde * g["d"].waarde)

    def test_het_klad_volgt_de_stappen(self):
        for zaad in range(10):
            m = self.maak("m1", "balk", zaad).model
            regels = [st.reken.replace("×", "x") for st in m.stappen]
            uit = VS.analyseer_klad(m, regels)
            self.assertIsNone(uit["eerste"], (regels, uit))
            self.assertTrue(uit["compleet"])

    def test_de_stoffen(self):
        for stof, per in VS.STOFFEN:
            self.assertGreater(D(per), 0)
            self.assertEqual(fmt(D(per)).count(","), 1)  # één cijfer na de komma


if __name__ == "__main__":
    unittest.main()
