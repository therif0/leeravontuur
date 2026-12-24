"""De tekeningen in Kijk en Probeer (werk/leerstof.md): kern/tekeningen.py, en hoe het scherm ze toont."""

import random
import re
import unittest
from fractions import Fraction
from unittest import mock

from leeravontuur.kern import catalogus, les as L, tekeningen as T
from leeravontuur.kern.leerjaren import LEERJAREN
from leeravontuur.terminal import tekening
from leeravontuur.terminal.scherm import NIETS, TAB
from leeravontuur.terminal.schermen import les as schermles
from test_schermen import OK, Basis, hm

GETEKEND = [(o, soort) for o in catalogus.ONDERWERPEN.values() for soort in o.les_getekend]
TOEGESTAAN = set("█▒░▀▄■□●○╲▶▼▲┄─│┌┐└┘├┤┬┴→← ")


def voorbeelden(n=25):
    """(onderwerp, Voorbeeld met een tekening) voor elke getekende les in elk leerjaar."""
    for o in {o.id: o for o, _ in GETEKEND}.values():
        for jaar in LEERJAREN:
            for soort, _, _ in L.soorten(o, jaar):
                if set(o.les_getekend) & set(soort if isinstance(soort, tuple) else (soort,)):
                    for i in range(n):
                        vb = L.voorbeeld(o, soort, jaar, rng=random.Random(i))
                        if vb.tekening:
                            yield o, vb


def alle_rasters(t, stappen):
    for stap in range(stappen):
        for beeld in range(t.beelden(stap)):
            yield t.raster(stap, beeld)
        yield t.raster(stap, zoek=True)


class TestKern(unittest.TestCase):
    def test_vijf_lessen_met_een_tekening(self):
        self.assertEqual({s for _, s in GETEKEND}, {"deel_splitsen", "ongelijknamig", "duur", "driehoek_opp", "parallellogram_opp"})

    def test_bijna_elk_voorbeeld_heeft_een_tekening(self):
        for o, soort in GETEKEND:
            jaar = "6" if soort == "parallellogram_opp" else "5"
            zonder = sum(L.voorbeeld(o, soort, jaar, rng=random.Random(i)).tekening is None for i in range(200))
            self.assertLessEqual(zonder, 4, soort)

    def test_elke_tekening_past_en_gebruikt_bekende_tekens(self):
        for o, vb in voorbeelden():
            t = vb.tekening
            rasters = [*alle_rasters(t, len(vb.regels)), *([t.fout_raster()] if not isinstance(t, T.Parallellogram) else [])]
            for g in rasters:
                self.assertTrue(g.tekst().strip(), vb.vraag.tekst)
                kleuren = {k for rij in g.vakjes for _, voor, achter in rij for k in (voor, achter) if k}
                self.assertLessEqual(kleuren, set(T.KLEUREN))
                vreemd = {c for c in g.tekst().replace("\n", "") if not c.isalnum() and c not in ".,?+=×/()"} - TOEGESTAAN
                self.assertEqual(vreemd, set(), vb.vraag.tekst)

    def test_niets_valt_van_het_raster(self):
        """Wat er niet op past, knipt het raster af. Dat mag nooit gebeuren."""
        echt = T.Raster.zet

        def streng(g, x, y, tekst, kleur="wit", achter=None):
            tekst = str(tekst)
            assert not tekst.strip() or 0 <= y < T.H and 0 <= x and x + len(tekst.rstrip()) <= T.B, (x, y, tekst)
            echt(g, x, y, tekst, kleur, achter)
        with mock.patch.object(T.Raster, "zet", streng):
            for _, vb in voorbeelden():
                with self.subTest(vraag=vb.vraag.tekst):
                    list(alle_rasters(vb.tekening, len(vb.regels)))

    def test_zoek_verklapt_het_getal_niet(self):
        """Twee vragen met een ander gat in een regel, maar verder gelijk: de tekening is dan ook gelijk."""
        self.assertEqual(T.Meeuwen(84, 7).raster(1, zoek=True).tekst().split("\n")[4:], T.Meeuwen(91, 7).raster(1, zoek=True).tekst().split("\n")[4:])
        self.assertEqual(T.Meeuwen(84, 7).raster(3, zoek=True).tekst(), T.Meeuwen(91, 7).raster(3, zoek=True).tekst())
        for _, vb in voorbeelden():
            for i, r in enumerate(vb.regels):
                if r.gat and not r.getal.isdigit():
                    continue
                if r.gat and len(r.getal) > 1:
                    woorden = re.sub(r"\d+ u", "", vb.tekening.raster(i, zoek=True).tekst()).split()   # "15 u" is geen antwoord
                    ervoor = " ".join(x.tekst for x in vb.regels[:i]) + r.tekst[:r.gat[0]]
                    if r.getal not in ervoor:
                        self.assertNotIn(r.getal, woorden, f"{vb.vraag.tekst} regel {i}")
                    self.assertFalse(r.getal in L._GETAL.findall(r.hint) and r.getal not in L._GETAL.findall(ervoor), r.hint)

    def test_de_tekening_kiest_het_gat(self):
        """376 : 4 = 90 + 4: de 4 stond er al, maar de tekening toont de 90. Het gat is dus toch de 4."""
        for _, vb in voorbeelden():
            t, g = vb.tekening, [r.getal for r in vb.regels]
            if isinstance(t, T.Meeuwen):
                self.assertEqual(g[1:], [str(t.e * t.d), str(t.e), str(t.q)])
            elif isinstance(t, T.Trein):
                self.assertEqual(g[1:], [str(t.m1), str(t.m2), str(t.t)])
            elif isinstance(t, T.Reep):
                self.assertEqual(g[1:3], [f"{(t.m, t.n)[t.gaten[1]]}/{t.noemer}", f"{t.m + t.n}/{t.noemer}"])
            elif isinstance(t, T.Driehoek):
                self.assertEqual(g[1:], ["2", str(t.s), str(t.s // 2)])
            else:
                self.assertEqual(g[1:], [str(t.h), str(t.b * t.h)])

    def test_de_stukken_kloppen(self):
        t = T.Meeuwen.voor(91, 7)
        self.assertEqual(t.raster(3).tekst().count("■") + t.raster(3).tekst().count("□"), 91)
        t = T.Trein.voor(9 * 60 + 45, 85)
        self.assertEqual((t.m1, t.m2), (15, 70))
        tekst = t.raster(3).tekst()                                         # 1 plaats = 1 minuut
        self.assertEqual((tekst.count("█"), tekst.count("▒")), (15, 70))
        t = T.Reep.voor(Fraction(1, 2), Fraction(1, 3))
        self.assertEqual((t.noemer, t.m, t.n), (6, 3, 2))

    def test_wat_niet_kan_heeft_geen_tekening(self):
        self.assertIsNone(T.Meeuwen.voor(80, 4))                            # 20: geen losse eenheden
        self.assertIsNone(T.Reep.voor(Fraction(1, 7), Fraction(1, 9)))      # 9 kolommen, 7 rijen
        self.assertIsNone(T.Reep.voor(Fraction(1, 4), Fraction(3, 4)))
        self.assertIsNone(T.Trein.voor(600, 90))                            # begint op een vol uur
        self.assertIsNone(T.Trein.voor(605, 20))                            # springt over geen vol uur
        self.assertIsNone(T.Driehoek.voor(6, 5))                            # een oneven hoogte
        self.assertIsNone(T.Driehoek.voor(Fraction(5, 2), 4))
        self.assertIsNone(T.Parallellogram.voor(20, 4))

    def test_de_denkfout(self):
        for t, stap, getypt in ((T.Meeuwen.voor(91, 7), 3, "10"), (T.Reep.voor(Fraction(1, 2), Fraction(1, 3)), 2, "2/5"),
                                (T.Trein.voor(585, 85), 3, "165"), (T.Driehoek.voor(6, 4), 3, "24")):
            self.assertTrue(t.is_denkfout(stap, L._lees(getypt)[0]), getypt)
            self.assertFalse(t.is_denkfout(stap, L._lees("7")[0]))
            self.assertTrue(t.fout_uitleg())
            self.assertTrue(t.fout_raster().tekst().strip())


class TestScherm(Basis):
    def les(self, toetsen, vb):
        with mock.patch.object(schermles.L, "voorbeeld", return_value=vb):
            return self.speel([OK, OK, hm("Leerstof"), "1", "2", "3", "2", *toetsen], opslag=self.opslag(("Test", "5")))[0]

    def voorbeeld(self, soort="deel_splitsen", vraag=lambda v: True, jaar="5"):
        o = next(o for o, s in GETEKEND if s == soort)
        return next(vb for vb in (L.voorbeeld(o, soort, jaar, rng=random.Random(i)) for i in range(300)) if vraag(vb))

    def test_kijk_met_twee_beelden(self):
        """De tweede ronde komt vanzelf na een ogenblik; een toets wacht niet."""
        vb = self.voorbeeld()
        scherm = self.les([OK, OK, NIETS], vb)
        beelden = [b for b in scherm.beelden if "┤ Kijk ├" in b]
        self.assertIn("╲○▶", beelden[2])
        self.assertIn("╲●▶", beelden[3])
        self.assertIn("┤ Probeer ├", self.les([OK, OK, OK, OK], vb).laatste)

    def test_probeer_toont_de_uitleg_pas_na_het_getal(self):
        vb = self.voorbeeld()
        eerste = vb.regels[1]
        scherm = self.les(["p"], vb)
        self.assertIn("onder het doek", scherm.laatste)
        self.assertNotIn(f" en {eerste.getal}.", scherm.laatste)
        scherm = self.les(["p", *eerste.getal, OK], vb)
        self.assertIn(f" en {eerste.getal}.", " ".join(scherm.laatste.replace("│", " ").split()))
        self.assertIn("[Enter] verder", scherm.laatste)
        self.assertIn("[Esc] terug", scherm.laatste)
        scherm = self.les(["p", *eerste.getal, OK, OK], vb)
        self.assertIn("Eerste ronde", scherm.laatste)
        self.assertIn("[Enter] nakijken", scherm.laatste)

    def test_de_tekening_wacht_bij_het_eerste_open_gat(self):
        """Met Tab naar de laatste regel: de tekening van die regel zou het eerste getal tonen."""
        vb = self.voorbeeld()
        self.assertIn("onder het doek", self.les(["p", TAB, TAB], vb).laatste)

    def test_na_een_juist_getal_meteen_verder_typen(self):
        vb = self.voorbeeld()
        a, b = vb.regels[1].getal, vb.regels[2].getal
        beeld = " ".join(self.les(["p", *a, OK, *b], vb).laatste.split())
        self.assertIn(f"{vb.regels[2].tekst[:vb.regels[2].gat[0]]}{b} ", beeld)

    def test_de_denkfout_op_het_scherm(self):
        vb = self.voorbeeld()
        t = vb.tekening
        toetsen = ["p", *vb.regels[1].getal, OK, *vb.regels[2].getal, OK, *str(t.t), OK]
        scherm = self.les(toetsen, vb)
        self.assertIn("alleen de eerste ronde", scherm.laatste)
        self.assertNotIn("alleen de eerste ronde", self.les([*toetsen, "1"], vb).laatste)

    def test_elke_tekening_past_naast_de_regels(self):
        for _, vb in voorbeelden():
            for r in vb.regels[1:]:
                breed = len(r.tekst) - len(r.getal) + max(len(r.getal), L.Invullen(vb).breedte + 2)
                self.assertLess(7 + breed, schermles.TEKENING_X - 1, r.tekst)
            for r in vb.regels:
                for tekst in (r.uitleg, r.hint):
                    self.assertLessEqual(len(schermles.breek(tekst, T.B)) if tekst else 0, 2, tekst)
            self.assertLessEqual(len(schermles.breek(vb.regels[0].tekst, 110)), 2)

    def test_in_gewone_tekens(self):
        """Met --ascii: een vrije plaats in de trein (o) ziet er anders uit dan een lege (.)."""
        vb = self.voorbeeld("duur")
        with mock.patch.object(schermles.L, "voorbeeld", return_value=vb):
            beeld = self.speel([OK, OK, hm("Leerstof"), "1", "2", "3", "2"], opslag=self.opslag(("Test", "5")), voorrang={"ascii": True})[0].laatste
        self.assertRegex(beeld, r"\|\.+o+\|")
        self.assertIn("plaatsen (o)", beeld)

    def test_elke_kleur_bestaat(self):
        self.assertEqual(set(tekening.KLEUREN), set(T.KLEUREN))


if __name__ == "__main__":
    unittest.main()
