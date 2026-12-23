"""Getallenkennis (0.99.12, de ontwikkelaar 16/12): een eigen onderwerp in Wiskunde › Getallen, net na Plaatswaarde, met alleen
de getallenrelaties ("75 000 is … keer 25 000", "… minder dan 100 000") en de spin. Plaatswaarde blijft zoals het was."""
import random
import re
import unittest

from leeravontuur.kern import catalogus  # noqa: F401  (registreert alle onderwerpen)
from leeravontuur.kern.onderwerp import ONDERWERPEN
from leeravontuur.kern.wiskunde import getallen as G
from leeravontuur.terminal import curriculum as CU

try:
    from .test_schermen import Basis, naar
except ImportError:
    from test_schermen import Basis, naar

JAREN = ("3", "4", "5", "6", "m1")
GK = G.GETALLENKENNIS


class TestKern(unittest.TestCase):
    def test_geregistreerd_met_eigen_id(self):
        self.assertIs(ONDERWERPEN["wiskunde.getallen.getallenkennis"], GK)
        self.assertEqual(GK.naam, "Getallenkennis")

    def test_alleen_relatie_en_spin_in_elk_leerjaar(self):
        for jaar in JAREN:
            self.assertEqual(GK.parameters(jaar)["soorten"], ["relatie", "spin", "stap"], jaar)
            self.assertEqual(GK.parameters(jaar)["relaties"], G.PLAATSWAARDE.parameters(jaar)["relaties"], jaar)
            soorten = {GK.maak(jaar, rng=random.Random(z)).data["soort"] for z in range(40)}
            self.assertEqual(soorten, {"relatie", "spin", "stap"}, jaar)

    def test_plaatswaarde_blijft_zoals_het_was(self):
        self.assertIn("cijfer", G.PLAATSWAARDE.parameters("5")["soorten"])
        self.assertIn("relatie", G.PLAATSWAARDE.parameters("5")["soorten"])

    def test_5de_leerjaar_met_100_000(self):
        """De vraag van de ontwikkelaar: "75 000 is … minder dan 100 000" hoort bij het 5de leerjaar."""
        teksten = " ".join(GK.maak("5", rng=random.Random(z)).tekst for z in range(200))
        self.assertIn("100 000", teksten)
        self.assertIn("minder dan", teksten)

    def test_nakijken_uitleg_tip_en_denkfout(self):
        fouten = 0
        for jaar in JAREN:
            for z in range(40):
                v = GK.maak(jaar, rng=random.Random(z), data={"soort": "relatie"})
                self.assertTrue(GK.nakijken(v, v.antwoord), v.tekst)
                self.assertTrue(GK.uitleg(v) and GK.tip(v), v.tekst)
                self.assertIsNone(GK.diagnose(v, v.antwoord))
                if v.data["vorm"] == "plaats_terug":
                    t, x = v.data["t"], v.data["x"]
                    from decimal import Decimal as D
                    fouten += GK.diagnose(v, D(t) - (D(x) - D(t)))[0] == "relatie_omgedraaid"
        self.assertGreater(fouten, 0)

    def test_eigen_kopje_op_de_spiekbrief(self):
        koppen = [t for t, rol in GK.spiekbrief() if rol == "accent"]
        self.assertIn("GETALLENKENNIS", koppen)
        self.assertLess(koppen.index("PLAATSWAARDE"), koppen.index("GETALLENKENNIS"))

    def test_leerstof_met_een_voorbeeld_per_soort_vraag(self):
        """De uitgebreide leerstof: voor elke vorm van relaties.py (en elke poot van de spin) een voorbeeld."""
        from leeravontuur.kern.wiskunde import relaties
        brief = [t for t, _ in GK.spiekbrief()]
        begin = brief.index("GETALLENKENNIS")
        einde = brief.index("AFRONDEN", begin)
        tekst = " ".join(brief[begin:einde])
        voorbeeld = {"keer": "is … keer", "dubbel": "het dubbel van …", "helft": "de helft van …",
                     "breuk": "is … van", "plaats_uit": "minder dan 100 000 is …",
                     "plaats_terug": "minder dan …", "hoeveel_plaats": "is … TD meer dan",
                     "samen": "is samen …", "meer_dan_keer": "is … meer dan 3 keer",
                     "min_top": "minder dan 100 000", "meer_dan": "meer dan …", "plaats_minder": "5 D minder dan",
                     "en_en": "en 20 000 en", "minder_dan_keer": "minder dan 3 keer", "spin": "De spin"}
        for vorm in (*relaties.VORMEN, *relaties.SPIN_VORMEN, "spin"):
            self.assertIn(voorbeeld[vorm], tekst, vorm)
        self.assertGreaterEqual(einde - begin, 30)

    def test_elke_soort_vraag_heeft_haar_eigen_stuk(self):
        """Het vak Leerstof toont het stuk dat bij de vraag hoort (1.4.3): het kopje bestaat, en het stuk is kort."""
        from leeravontuur.kern import bladeren
        brief, gezien = GK.spiekbrief(), set()
        for _ in range(400):
            for onderwerp in (GK, G.PLAATSWAARDE):
                v = onderwerp.maak("5")
                kop = onderwerp.kop_op_spiekbrief(v)
                van, tot = bladeren.stuk_van(brief, [t for t, _ in brief].index(kop))
                if v.data["soort"] in ("relatie", "spin", "stap"):
                    self.assertLess(tot - van, 12)
                    gezien.add(kop)
                else:
                    self.assertEqual(kop, "PLAATSWAARDE")
        self.assertEqual(len(gezien), 4)

    def test_leerstof_breekt_een_getal_nooit(self):
        """In het smalle vak Leerstof blijft 10 000 heel: niet "10" op de ene regel en "000" op de volgende."""
        from leeravontuur.terminal.tekst import regels
        for tekst, _ in GK.spiekbrief():
            for breed in (40, 52, 70):
                stukken = regels(tekst, breed, "    ")
                for voor, na in zip(stukken, stukken[1:]):
                    gesplitst = re.search(r"\d$", voor.rstrip()) and re.match(r"\d{3}(?!\d)", na.lstrip())
                    self.assertFalse(gesplitst, (voor, na, breed))


class TestMenu(Basis):
    def test_net_na_plaatswaarde(self):
        d = next(d for d in CU.VAKKEN[0].domeinen if d.id == "wiskunde.getallen")
        ids = [o.id for o in d.onderwerpen]
        self.assertEqual(ids[:2], ["wiskunde.getallen.plaatswaarde", "wiskunde.getallen.getallenkennis"])
        self.assertLessEqual(len(ids), 10)

    def test_een_reeks_start(self):
        scherm, _ = self.speel([*naar(GK, "Enter")])
        beeld = next(b for b in scherm.beelden if "Vraag 1 van" in b)
        self.assertIn("Getallenkennis", beeld)
        self.assertTrue("…" in beeld or "spin" in beeld, beeld)


if __name__ == "__main__":
    unittest.main()
