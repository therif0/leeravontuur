"""De tekeningen in Kijk en Probeer (werk/leerstof.md): kern/tekeningen/, en hoe het scherm ze toont en laat oplichten."""

import curses
import random
import unittest
from fractions import Fraction
from functools import cache
from unittest import mock

from leeravontuur.kern import catalogus, les as L
from leeravontuur.kern.getal import fmt
from leeravontuur.kern.leerjaren import LEERJAREN
from leeravontuur.kern.tekeningen import basis, delen, getallen, meten, vormen
from leeravontuur.terminal import tekening
from leeravontuur.terminal.scherm import NIETS, TAB
from leeravontuur.terminal.schermen import les as schermles
from test_schermen import OK, Basis, hm

GETEKEND = [(o, soort) for o in catalogus.ONDERWERPEN.values() for soort in o.les_getekend]
TOEGESTAAN = set("█▒░▀▄■□●○╱╲◀▶▼▲┄─│┌┐└┘├┤┬┴→←↑ ")


def voorbeelden(n=25):
    """(onderwerp, soort, Voorbeeld met een tekening) voor elke getekende soort in elk leerjaar. Eén keer gemaakt voor alle tests."""
    for o, soort in GETEKEND:
        for jaar in LEERJAREN:
            if any(soort in (les if isinstance(les, tuple) else (les,)) for les, _, _ in L.soorten(o, jaar)):
                yield from ((o, soort, vb) for vb in _voorbeelden(o, soort, jaar, n) if vb.tekening)


@cache
def _voorbeelden(o, soort, jaar, n):
    uit = []
    for i in range(n):
        v = o.maak(jaar, rng=random.Random(i), data=o.les_data(soort))
        t = o.les_tekening(v)
        uit.append(L.Voorbeeld(v, L._regels(o, v, t), t))
    return uit


def alle_rasters(t, stappen):
    for stap in range(stappen):
        for beeld in range(t.beelden(stap)):
            yield t.raster(stap, beeld)
        yield t.raster(stap, zoek=True)
    for stap in t.denkfouten:
        yield t.fout_raster(stap)


class TestKern(unittest.TestCase):
    def test_welke_lessen_een_tekening_hebben(self):
        self.assertEqual(sorted(s for _, s in GETEKEND), [
            "afstand", "btw", "compenseren", "deel_splitsen", "driehoek_opp", "dubbel", "duur", "helft", "korting", "naar_echt",
            "ongelijknamig", "parallellogram_opp", "samen", "van", "van"])

    def test_bijna_elk_voorbeeld_heeft_een_tekening(self):
        for o, soort in GETEKEND:
            jaar = "6" if soort == "parallellogram_opp" else "5"
            les = next(x for x, _, _ in L.soorten(o, jaar) if soort in (x if isinstance(x, tuple) else (x,)))
            zonder = sum(L.voorbeeld(o, les, jaar, rng=random.Random(i)).tekening is None for i in range(60))
            self.assertLessEqual(zonder, 2, soort)

    def test_elke_tekening_past_en_gebruikt_bekende_tekens(self):
        for _, _, vb in voorbeelden():
            for g in alle_rasters(vb.tekening, len(vb.regels)):
                self.assertTrue(g.tekst().strip(), vb.vraag.tekst)
                kleuren = {k for rij in g.vakjes for _, voor, achter in rij for k in (voor, achter) if k}
                self.assertLessEqual(kleuren, set(basis.KLEUREN))
                vreemd = {c for c in g.tekst().replace("\n", "") if not c.isalnum() and c not in ".,:?+−=×/()%€'"} - TOEGESTAAN
                self.assertEqual(vreemd, set(), vb.vraag.tekst)

    def test_niets_valt_van_het_raster(self):
        """Wat er niet op past, knipt het raster af. Dat mag nooit gebeuren."""
        echt = basis.Raster.zet

        def streng(g, x, y, tekst, kleur="wit", achter=None):
            tekst = str(tekst)
            assert not tekst.strip() or 0 <= y < basis.H and 0 <= x and x + len(tekst.rstrip()) <= basis.B, (x, y, tekst)
            echt(g, x, y, tekst, kleur, achter)
        with mock.patch.object(basis.Raster, "zet", streng):
            for _, _, vb in voorbeelden():
                with self.subTest(vraag=vb.vraag.tekst):
                    list(alle_rasters(vb.tekening, len(vb.regels)))

    def test_zoek_verklapt_het_getal_niet(self):
        """Twee vragen met een ander gat in een regel, maar verder gelijk: de tekening is dan ook gelijk."""
        self.assertEqual(getallen.Meeuwen(84, 7).raster(1, zoek=True).tekst().split("\n")[4:], getallen.Meeuwen(91, 7).raster(1, zoek=True).tekst().split("\n")[4:])
        self.assertEqual(getallen.Meeuwen(84, 7).raster(3, zoek=True).tekst(), getallen.Meeuwen(91, 7).raster(3, zoek=True).tekst())
        for o, soort in GETEKEND:
            for jaar in LEERJAREN:
                for les, _, _ in L.soorten(o, jaar):
                    if soort in (les if isinstance(les, tuple) else (les,)):
                        for i in range(8):
                            vb = L.voorbeeld(o, les, jaar, rng=random.Random(i))
                            self.assertFalse(vb.verklapt(), vb.vraag.tekst)

    def test_een_toeval_dat_verklapt_wordt_geweerd(self):
        """Van 15.45 u tot 17.10 u: tot het volle uur zijn het 15 minuten, en boven de trein staat ook 15 u."""
        o = next(o for o, s in GETEKEND if s == "duur")
        for begin, weg in ((15 * 60 + 45, True), (16 * 60 + 45, False)):
            v = o.maak("5", rng=random.Random(1), data=o.les_data("duur"))
            v.data.update(begin=begin, duur=85)
            v.tekst = f"Van {begin // 60}.45 u tot {(begin + 85) // 60}.10 u: hoeveel minuten is dat?"
            t = o.les_tekening(v)
            regels = [L.Regel(v.tekst), L.Regel("tot het volle uur: 15", gat=(19, 21))]
            self.assertEqual(L.Voorbeeld(v, regels, t).verklapt(), weg)

    def test_de_tekening_kiest_het_gat(self):
        """376 : 4 = 90 + 4: de 4 stond er al, maar de tekening toont de 90. Het gat is dus toch de 4."""
        klopt = {getallen.Meeuwen: lambda t: [t.e * t.d, t.e, t.q], meten.Trein: lambda t: [t.m1, t.m2, t.t], vormen.Driehoek: lambda t: [2, t.s, t.s // 2],
                 vormen.Parallellogram: lambda t: [t.h, t.b * t.h], getallen.Kikker: lambda t: [t.neer, t.juist], getallen.Dubbel: lambda t: [2, t.e, t.e * 2, t.a * 2],
                 getallen.Helft: lambda t: [2, t.rest, t._half(t.rest), t._half(t.a)], meten.Harmonica: lambda t: [t.echt, t.meter],
                 delen.Balk: lambda t: [t.n if t.k == 1 else t.stuk, t.k * t.stuk], delen.Batterij: lambda t: [t.n if t.een else t.stuk, t.deel_],
                 delen.Prijskaartje: lambda t: [*([] if t.een else [t.stuk]), t.verschil, t.betaal], meten.Linialen: lambda t: [t.tijd, t.km],
                 meten.Muur: lambda t: [t._euro(c) for c in (*t.cent, t.samen)],
                 delen.Reep: lambda t: [f"{(t.m, t.n)[t.gaten[1]]}/{t.noemer}", f"{t.m + t.n}/{t.noemer}"]}
        for _, _, vb in voorbeelden():
            verwacht = [x if isinstance(x, str) else fmt(x) for x in klopt[type(vb.tekening)](vb.tekening)]
            self.assertEqual([r.getal for r in vb.regels[1:]][:len(verwacht)], verwacht, vb.vraag.tekst)

    def test_elk_getal_licht_op_met_zijn_deel(self):
        """Elk getal dat het recept noemt, staat in de regel, in die volgorde, en er is iets in de tekening dat oplicht."""
        for _, _, vb in voorbeelden():
            for i, r in enumerate(vb.regels):
                getallen_, lichten = vb.tekening.delen(i), vb.lichten(i)
                self.assertEqual([r.getal if t is None else str(t) for t, _ in getallen_], [r.tekst[z.van:z.tot] for z in lichten], r.tekst)
                self.assertLessEqual(len(lichten), 4)
                self.assertEqual(sorted(lichten, key=lambda z: z.van), lichten)
                self.assertFalse(any(z.gat for z in vb.lichten(i, zoek=True)))
                for zoek in (False, True):       # zonder kleuren keert alleen een letter of een lijn om: er moet er dus één bij zijn
                    g = vb.tekening.raster(i, zoek=zoek)
                    for z in vb.lichten(i, zoek):
                        self.assertTrue(any(g.vakjes[y][x][0] not in tekening.VLAK for y, x in g.cellen(z.deel)), (r.tekst, z))

    def test_een_getal_is_het_hele_getal(self):
        """De 5 licht niet op in 25 of in 5,5."""
        class Een(getallen.Meeuwen):
            def delen(self, stap):
                return [(5, "d")]
        vb = L.Voorbeeld(None, [L.Regel("25 + 5,5 + 0,5 + 5")], Een(91, 7))
        self.assertEqual([(z.van, z.tot) for z in vb.lichten(0)], [(17, 18)])

    def test_de_stukken_kloppen(self):
        t = getallen.Meeuwen.voor(91, 7)
        self.assertEqual(t.raster(3).tekst().count("■") + t.raster(3).tekst().count("□"), 91)
        t = meten.Trein.voor(9 * 60 + 45, 85)
        self.assertEqual((t.m1, t.m2), (15, 70))
        tekst = t.raster(3).tekst()                                         # 1 plaats = 1 minuut
        self.assertEqual((tekst.count("█"), tekst.count("▒")), (15, 70))
        t = delen.Reep.voor(Fraction(1, 2), Fraction(1, 3))
        self.assertEqual((t.noemer, t.m, t.n), (6, 3, 2))

    def test_wat_niet_kan_heeft_geen_tekening(self):
        self.assertIsNone(getallen.Meeuwen.voor(80, 4))                            # 20: geen losse eenheden
        self.assertIsNone(delen.Reep.voor(Fraction(1, 7), Fraction(1, 9)))      # 9 kolommen, 7 rijen
        self.assertIsNone(delen.Reep.voor(Fraction(1, 4), Fraction(3, 4)))
        self.assertIsNone(meten.Trein.voor(600, 90))                            # begint op een vol uur
        self.assertIsNone(meten.Trein.voor(605, 20))                            # springt over geen vol uur
        self.assertIsNone(vormen.Driehoek.voor(6, 5))                            # een oneven hoogte
        self.assertIsNone(vormen.Driehoek.voor(Fraction(5, 2), 4))
        self.assertIsNone(vormen.Parallellogram.voor(20, 4))
        self.assertIsNone(vormen.Parallellogram.voor(6, 5))                      # de schuine kant is dan geen heel getal
        self.assertIsNone(getallen.Kikker.voor("300", "299", "300", False))
        self.assertIsNone(getallen.Kikker.voor("300", "102", "100", True))         # niet te ver, maar te kort
        self.assertIsNone(getallen.Helft.voor(40))                                 # niets te breken
        self.assertIsNone(getallen.Dubbel.voor(50))
        self.assertIsNone(delen.Balk.voor(1, 12, 24))
        self.assertIsNone(delen.Batterij.voor(1, 50))
        self.assertIsNone(delen.Prijskaartje.voor(80, 5, False))
        self.assertIsNone(meten.Linialen.voor(60, 45, "Een auto"))
        self.assertIsNone(meten.Harmonica.voor(250, 4))

    def test_de_denkfout(self):
        for t, stap, getypt in ((getallen.Meeuwen.voor(91, 7), 3, "10"), (delen.Reep.voor(Fraction(1, 2), Fraction(1, 3)), 2, "2/5"),
                                (meten.Trein.voor(585, 85), 3, "165"), (vormen.Driehoek.voor(6, 4), 3, "24"), (vormen.Parallellogram.voor(6, 4), 2, "30"),
                                (getallen.Kikker.voor("347", "99", "100", True), 2, "448"), (getallen.Helft.voor(76), 4, "33"), (delen.Balk.voor(2, 7, 56), 2, "8"),
                                (delen.Batterij.voor(20, 135), 2, "6,75"), (delen.Prijskaartje.voor(270, 20, False), 3, "54"),
                                (meten.Muur.voor((3, 65, "appel", "appels"), (4, 80, "peer", "peren")), 1, "0,195"),
                                (meten.Linialen.voor(16, 90, "Een fietser"), 2, "1440"), (meten.Harmonica.voor(200, 11), 2, "2200")):
            self.assertTrue(t.is_denkfout(stap, L._lees(getypt)[0]), getypt)
            self.assertFalse(t.is_denkfout(stap, L._lees("7")[0]))
            self.assertFalse(t.is_denkfout(stap - 1, L._lees(getypt)[0]))

    def test_de_denkfout_is_nooit_het_juiste_getal(self):
        for _, _, vb in voorbeelden():
            for stap, waarde in vb.tekening.denkfouten.items():
                self.assertNotEqual(L._lees(vb.regels[stap].getal)[0], waarde, vb.vraag.tekst)
                self.assertLessEqual(len(schermles.breek(vb.tekening.fout_uitleg(stap), basis.B)), 2)


class TestScherm(Basis):
    def les(self, toetsen, vb, **opties):
        with mock.patch.object(schermles.L, "voorbeeld", return_value=vb):
            return self.speel([OK, OK, hm("Leerstof"), "1", "2", "3", "2", *toetsen], opslag=self.opslag(("Test", "5")), **opties)[0]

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
        self.assertIn("╲●▶", self.les([OK, OK, *[NIETS] * 9], vb).laatste)      # na het laatste beeld staat ze stil
        self.assertIn("┤ Probeer ├", self.les([OK, OK, OK, OK], vb).laatste)

    def lichten(self, toetsen, vb, **inst):
        """[(deel, licht het op in de tekening?)] van elk beeld van de tekening, in volgorde."""
        uit, echt = [], schermles.Les.teken_tekening

        def kijk(les, b):
            z = les.film[0][1] if les.film else None
            uit.append((les.film[0][0] if les.film else None, z and les.voorbeeld.regels[les.stap()].tekst[z.van:z.tot]))
            echt(les, b)
        with mock.patch.object(schermles.Les, "teken_tekening", kijk):
            self.les(toetsen, vb, **inst)
        return uit

    def test_eerst_de_beelden_dan_lichten_de_getallen_op(self):
        vb = next(vb for _, _, vb in voorbeelden() if isinstance(vb.tekening, getallen.Kikker))
        a, b = vb.tekening.a, vb.tekening.b
        film = self.lichten([*[NIETS] * 3, OK, *[NIETS] * 7], vb)
        self.assertEqual(film[:4], [(0, fmt(a)), (0, fmt(b)), (None, None), (None, None)])
        self.assertEqual([x[0] for x in film[4:7]], [0, 1, 2])
        self.assertEqual([x[1] for x in film[7:11]], [fmt(a), fmt(vb.tekening.rond), fmt(vb.tekening.neer), None])

    def test_bij_probeer_licht_het_getal_pas_op_als_het_juist_is(self):
        vb = self.voorbeeld()
        t, r = vb.tekening, vb.regels[1]
        film = [x[1] for x in self.lichten(["p", *[NIETS] * 3, *r.getal, OK, NIETS, NIETS], vb)]
        self.assertEqual([x for x in film[1:4]], [str(t.t * t.d), str(t.d), None])
        self.assertEqual(film[-3:], [r.getal, None, None])

    def test_een_toets_wacht_niet_op_de_tekening(self):
        vb = self.voorbeeld()
        self.assertEqual(self.lichten(["p", vb.regels[1].getal[0]], vb)[-1], (None, None))

    def test_zonder_animaties_staat_de_tekening_stil(self):
        vb = self.voorbeeld()
        film = self.lichten([OK, OK, "p", *vb.regels[1].getal, OK], vb, voorrang={"animaties": False})
        self.assertEqual(set(film), {(None, None)})
        self.assertIn("╲●▶", self.les([OK, OK], vb, voorrang={"animaties": False}).laatste)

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
        for _, _, vb in voorbeelden():
            for i, r in enumerate(vb.regels[1:], 1):
                breed = len(r.tekst) - len(r.getal) + max(len(r.getal), L.Invullen(vb).breedte(i) + 2)
                self.assertLess(7 + breed, schermles.TEKENING_X - 1, r.tekst)
            for r in vb.regels:
                for tekst in (r.uitleg, r.hint):
                    self.assertLessEqual(len(schermles.breek(tekst, basis.B)) if tekst else 0, 2, tekst)
            self.assertLessEqual(len(schermles.breek(vb.regels[0].tekst, 110)), 2)

    def test_in_gewone_tekens(self):
        """Met --ascii: een vrije plaats in de trein (o) ziet er anders uit dan een lege (.)."""
        vb = self.voorbeeld("duur")
        with mock.patch.object(schermles.L, "voorbeeld", return_value=vb):
            beeld = self.speel([OK, OK, hm("Leerstof"), "1", "2", "3", "2"], opslag=self.opslag(("Test", "5")), voorrang={"ascii": True})[0].laatste
        self.assertRegex(beeld, r"\|\.+o+\|")
        self.assertIn("plaatsen (o)", beeld)

    def test_een_vol_blokje_verdwijnt_nooit(self):
        """Een blokje dat oplicht, wordt nooit omgekeerd: dan zou het leeg lijken."""
        g = delen.Prijskaartje(284, 25, False).raster(0)
        for kleuren in (False, True):
            gezet = []
            s = mock.Mock(kleuren=kleuren, ascii=False, put=lambda y, x, t, rol: gezet.append((t, rol)))
            with mock.patch.object(tekening.thema, "pixels_mogelijk", return_value=True), mock.patch.object(tekening.thema, "pixel", return_value=0):
                tekening.teken(s, 0, 0, g, g.cellen("N"))
            om = [t for t, rol in gezet if isinstance(rol, int) and rol & curses.A_REVERSE]
            self.assertTrue(om)
            self.assertFalse([t for t in om if set(t) & set(tekening.VLAK)])

    def test_elke_kleur_bestaat(self):
        self.assertEqual(set(tekening.KLEUREN), set(basis.KLEUREN))


if __name__ == "__main__":
    unittest.main()
