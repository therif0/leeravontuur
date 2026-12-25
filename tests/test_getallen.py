import curses
import random
import unittest
from decimal import ROUND_HALF_UP, Decimal
from unittest import mock

from leeravontuur.kern import leerjaren
from leeravontuur.kern.modellen import Getallenlijn, lijn_rond
from leeravontuur.kern.onderwerp import Vraag
from leeravontuur.kern.wiskunde import getallen as G
from leeravontuur.terminal import modellen as M

try:
    from .test_schermen import ESC, OK, Basis, naar_spiekbrief, vaste_vraag
    from .test_schermen import naar as naar_onderwerp
except ImportError:
    from test_schermen import ESC, OK, Basis, naar_spiekbrief, vaste_vraag
    from test_schermen import naar as naar_onderwerp

D = Decimal
LINKS, RECHTS = curses.KEY_LEFT, curses.KEY_RIGHT


def bereikbaar(lijn, waarde, minste):
    """Kan je waarde aanduiden door (eventueel herhaald) in te zoomen?"""
    while True:
        if waarde in lijn.streepjes():
            return True
        if not lijn.kan_inzoomen(minste) or not lijn.van <= waarde <= lijn.tot:
            return False
        lijn = lijn.inzoomen(lijn.van + (waarde - lijn.van) // lijn.stap * lijn.stap)


class TestGeneratoren(unittest.TestCase):
    def test_alle_leerjaren(self):
        rng = random.Random(9)
        for o in G.ALLE:
            for jaar in leerjaren.LEERJAREN:
                if not o.aangeboden(jaar):
                    continue
                for _ in range(300):
                    v = o.maak(jaar, rng=rng)
                    self.assertTrue(v.sleutel.startswith(o.id + ":"))
                    self.assertTrue(o.uitleg(v))
                    o.tip(v)
                    o.diagnose(v, v.antwoord if isinstance(v.antwoord, str) else v.antwoord + 1)
                    self.assertIsNotNone(o.onderwerp_van_sleutel(v.sleutel), v.sleutel)
                    self.controleer(o, v)

    def test_plaatswaarde_de_bedoelde_cijfer_valt_op(self):
        """"Hoeveel is de 2 waard?": een cijfer mag er meer keren in staan (de ontwikkelaar, #75); de bedoelde valt op
        (Vraag.nadruk), en wat die waard is, is het antwoord."""
        o = next(o for o in G.ALLE if o.id == "wiskunde.getallen.plaatswaarde")
        dubbel = 0
        for jaar in leerjaren.LEERJAREN:
            if not o.aangeboden(jaar):
                continue
            for zaad in range(300):
                v = o.maak(jaar, rng=random.Random(zaad), data={"soort": "waarde"})
                with self.subTest(jaar=jaar, zaad=zaad, tekst=v.tekst):
                    self.assertEqual(len(v.nadruk), 1)
                    i = v.nadruk[0]
                    getal = v.tekst.split(" in ", 1)[1].rstrip("?")
                    begin = v.tekst.index(getal)
                    voor, _, na = getal.partition(",")
                    j = i - begin
                    plaats = (sum(ch.isdigit() for ch in voor[j + 1:]) if j < len(voor) else
                              -sum(ch.isdigit() for ch in na[:j - len(voor)]))
                    self.assertEqual(D(v.tekst[i]).scaleb(plaats), v.antwoord)
                    dubbel += getal.count(v.tekst[i]) > 1
        self.assertGreater(dubbel, 100)  # ook vragen met dezelfde cijfer meer keren (zoals 2 309 540,527)

    def controleer(self, o, v):
        d = v.data
        if o is G.PLAATSWAARDE and d["soort"] in G.LEES_SOORTEN:
            pass  # lezen en schrijven, miljoen, romeins: tests/test_getallen_c1.py
        elif o is G.PLAATSWAARDE and d["soort"] in G.RELATIE_SOORTEN:
            pass  # de getallenrelaties (0.53): tests/test_w8_aanvullingen.py
        elif o is G.PLAATSWAARDE:
            g = D(d["getal"])
            cijfer = int(abs(g).scaleb(-d["k"])) % 10
            if d["soort"] == "cijfer":
                self.assertEqual(v.antwoord, cijfer)
            elif d["soort"] == "waarde":
                self.assertEqual(v.antwoord, D(cijfer).scaleb(d["k"]))
            else:
                self.assertEqual(v.antwoord, sum(D(c).scaleb(k) for k, c in d["delen"]))
        elif o is G.AFRONDEN:
            g, k = D(d["getal"]), d["k"]
            self.assertEqual(v.antwoord, (g / D(10) ** k).quantize(D(1), rounding=ROUND_HALF_UP) * D(10) ** k)
        elif o is G.DEELBAARHEID and d["soort"] == "deelbaar":
            self.assertEqual(v.antwoord, "ja" if d["n"] % d["deler"] == 0 else "nee")
            self.assertEqual(v.invoer, "janee")
        elif o is G.GETALLENLIJN and (d["soort"] in G.VERGELIJK_SOORTEN or d["soort"] in G.TEL_SOORTEN):
            pass  # vergelijken en ordenen (tests/test_bouwstenen.py), tellen (tests/test_getallen_c1.py)
        elif o is G.GETALLENLIJN:
            lijn = v.model
            self.assertIsInstance(lijn, Getallenlijn)
            self.assertLessEqual(len(lijn.streepjes()), 31)
            if d["soort"] == "aflezen":
                self.assertEqual(lijn.pijl, v.antwoord)
                self.assertIn(v.antwoord, lijn.streepjes())
            elif d["soort"] == "aanduiden":
                self.assertEqual(v.invoer, "lijn")
                self.assertTrue(bereikbaar(lijn, v.antwoord, D(d["minste"])), v.tekst)
            elif d["soort"] == "sprong":
                self.assertEqual(v.antwoord, d["a"] + d["sprong"])
                self.assertTrue(lijn.van <= d["a"] <= lijn.tot and lijn.van <= v.antwoord <= lijn.tot)
            else:
                self.assertEqual(v.antwoord, d["nu"] + d["verschil"])

    def test_negatief_pas_vanaf_5(self):
        rng = random.Random(2)
        def kleinste(v):
            if v.data["soort"] == "figuur":  # een figuurpatroon (0.54): geen getallen
                return 0
            if v.data["soort"] in G.TEL_SOORTEN:
                return min([D(x) for x in v.data.get("rij", [])] + [D(v.data.get("a", 0)), D(v.data.get("g", 0)),
                                                                    v.antwoord])
            if v.data["soort"] in G.VERGELIJK_SOORTEN:
                return min(D(g) for g in v.data.get("getallen", [v.data.get("a"), v.data.get("b")]))
            return v.model.van

        for _ in range(200):
            v = G.GETALLENLIJN.maak("4", rng=rng)
            self.assertGreaterEqual(kleinste(v), 0)
            self.assertNotEqual(v.data["soort"], "temperatuur")
        self.assertTrue(any(kleinste(G.GETALLENLIJN.maak("5", rng=rng)) < 0 for _ in range(200)))

    def test_ggd_kgv_pas_vanaf_6(self):
        rng = random.Random(3)
        self.assertFalse({G.DEELBAARHEID.maak("5", rng=rng).data["soort"] for _ in range(200)} & {"ggd", "kgv", "priem"})
        self.assertTrue({G.DEELBAARHEID.maak("6", rng=rng).data["soort"] for _ in range(200)} >= {"ggd", "kgv", "priem"})

    def test_herhaling_behoudt_soort(self):
        v = G.DEELBAARHEID.maak("5", data={"soort": "deelbaar", "deler": 9})
        data = G.DEELBAARHEID.herhaal_data(v)
        self.assertEqual(data["onderwerp"], "deelbaar door 9")
        for _ in range(20):
            self.assertEqual(G.DEELBAARHEID.maak_herhaling(data, "5").data["deler"], 9)


class TestDiagnose(unittest.TestCase):
    def test_plaatswaarde(self):
        v = G.PLAATSWAARDE.maak("5", data={"soort": "waarde"})
        k, g = v.data["k"], D(v.data["getal"])
        cijfer = D(int(g.scaleb(-k)) % 10)
        if k != 0:
            self.assertEqual(G.PLAATSWAARDE.diagnose(v, cijfer)[0], "cijfer_ipv_waarde")

    def test_afronden(self):
        v = Vraag(G.AFRONDEN.id, "k", "Rond 3 467 af op honderdtallen:", D(3500), data={"getal": "3467", "k": 2})
        self.assertEqual(G.AFRONDEN.diagnose(v, D(3400))[0], "afgekapt")
        self.assertEqual(G.AFRONDEN.diagnose(v, D(3470))[0], "verkeerde_plaats_afronden")
        self.assertIn("6 is 5 of meer", " ".join(G.AFRONDEN.uitleg(v)))

    def test_deelbaarheid_uitleg(self):
        v = Vraag(G.DEELBAARHEID.id, "k", "Is 2 853 deelbaar door 9?", "ja", invoer="janee",
                  data={"soort": "deelbaar", "deler": 9, "n": 2853})
        self.assertIn("2 + 8 + 5 + 3 = 18", " ".join(G.DEELBAARHEID.uitleg(v)))
        self.assertEqual(G.DEELBAARHEID.diagnose(v, "nee")[0], "kenmerk")
        self.assertEqual(G.DEELBAARHEID.lees_vraag(v, " Neen "), "nee")
        self.assertEqual(G.DEELBAARHEID.lees_vraag(v, "j"), "ja")
        self.assertIsNone(G.DEELBAARHEID.lees_vraag(v, "misschien"))

    def test_getallenlijn(self):
        v = G.GETALLENLIJN.maak("5", data={"soort": "sprong"})
        self.assertEqual(G.GETALLENLIJN.diagnose(v, D(v.data["a"] - v.data["sprong"]))[0], "sprong_verkeerde_kant")
        w = Vraag(G.GETALLENLIJN.id, "k", "Duid 23,7 aan", D("23.7"), invoer="lijn", model=lijn_rond(20, 30, 1),
                  data={"soort": "aanduiden", "stap": "1", "fijn": "0.1", "minste": "0.1"})
        self.assertEqual(G.GETALLENLIJN.diagnose(w, D(24))[0], "niet_ingezoomd")
        self.assertEqual(G.GETALLENLIJN.diagnose(w, D("23.8"))[0], "streepje_ernaast")


class TestModel(unittest.TestCase):
    def test_inzoomen(self):
        lijn = lijn_rond(20, 30, 1, label_elke=5)
        self.assertEqual(len(lijn.streepjes()), 11)
        z = lijn.inzoomen(D(23))
        self.assertEqual((z.van, z.tot, z.stap), (23, 24, D("0.1")))
        self.assertIn(D("23.7"), z.streepjes())
        self.assertFalse(z.kan_inzoomen(D("0.1")))
        self.assertTrue(z.kan_inzoomen(D("0.01")))
        self.assertEqual(lijn.dichtst(D("23.4")), 23)

    def test_posities_passen_in_80(self):
        for lijn in (lijn_rond(20, 30, 1), lijn_rond(-15, 15, 1), lijn_rond(-5, 20, 1)):
            xs, _ = M.posities(lijn)
            self.assertLessEqual(xs[-1] + 4, 79)


def aanduid_vraag():
    return Vraag(G.GETALLENLIJN.id, f"{G.GETALLENLIJN.id}:aanduiden:23.7", "Duid 23,7 aan op de getallenlijn.",
                 D("23.7"), invoer="lijn", model=lijn_rond(20, 30, 1, label_elke=5),
                 data={"soort": "aanduiden", "stap": "1", "fijn": "0.1", "minste": "0.1", "onderwerp": "aanduiden"})


# Wiskunde (1) → Getallen (3) → Getallenlijn (4) → Vrij oefenen (1) → Normaal (Enter)
NAAR_LIJN = naar_onderwerp(G.GETALLENLIJN)


class TestNadruk(unittest.TestCase):
    """Een teken dat opvalt (tekens.markeer): even lang, en Scherm.put tekent het omgekeerd."""

    def test_markeer_en_stukken(self):
        from leeravontuur.terminal import tekens
        m = tekens.markeer("de 2 in 2 309", (8,))
        self.assertEqual(len(m), len("de 2 in 2 309"))
        self.assertEqual(tekens.stukken(m), [(0, "de 2 in ", False), (8, "2", True), (9, " 309", False)])
        self.assertEqual(tekens.stukken("gewoon"), [(0, "gewoon", False)])
        self.assertEqual(tekens.markeer("abc", ()), "abc")

    def test_scherm_tekent_omgekeerd(self):
        from leeravontuur.kern.instellingen import Instellingen
        from leeravontuur.terminal import tekens
        from leeravontuur.terminal.nepscherm import NepScherm
        from leeravontuur.terminal.scherm import Scherm
        for ascii_ in (False, True):
            inst = Instellingen()
            inst.ascii = ascii_
            s = Scherm(NepScherm(), inst, kleuren=False)
            gezet = []
            s.win.addstr = lambda y, x, t, attr=0: gezet.append((x, t, attr))
            s.put(1, 2, tekens.markeer("de 2 in 2 309", (8,)), "bold")
            (x1, t1, a1), (x2, t2, a2), (x3, t3, a3) = gezet
            self.assertEqual((x1, t1, x2, t2, x3, t3), (2, "de 2 in ", 10, "2", 11, " 309"))
            self.assertEqual((a2, a3), (a1 ^ curses.A_REVERSE, a1))


class TestSchermen(Basis):
    def test_plaatswaarde_de_bedoelde_cijfer_omgekeerd(self):
        """#75: in 4 586 606,62 staat de 6 vier keer; de bedoelde staat omgekeerd."""
        from leeravontuur.terminal.nepscherm import NepScherm
        o = next(o for o in G.ALLE if o.id == "wiskunde.getallen.plaatswaarde")
        vraag = o.maak("5", rng=random.Random(5), data={"soort": "waarde"})
        i = vraag.nadruk[0]
        for _ in range(1):  # vroeger: op het oude en het nieuwe scherm (sinds 0.39.0 alleen het nieuwe)
            with self.subTest():
                gezet, echt = [], NepScherm.addstr

                def addstr(win, y, x, t, attr=0):
                    gezet.append((y, x, t, attr))
                    return echt(win, y, x, t, attr)
                with mock.patch.object(NepScherm, "addstr", addstr), \
                        mock.patch.object(o, "maak", side_effect=lambda *a, **k: vraag):
                    scherm, _ = self.speel([*naar_onderwerp(o), "Enter", ESC, ESC, ESC, ESC, ESC, ESC])
                self.assertTrue(self.ergens(scherm, vraag.tekst[i - 10:i + 6]))  # gewoon leesbaar
                self.assertFalse(any(max(b) >= "\U000F0000" for b in scherm.beelden if b))
                paren = [(a, b) for a, b in zip(gezet, gezet[1:]) if b[2] == vraag.tekst[i] and a[0] == b[0]
                         and a[1] + len(a[2]) == b[1] and a[2].endswith(vraag.tekst[i - 1])]
                self.assertTrue(paren)
                self.assertTrue(all(b[3] == a[3] ^ curses.A_REVERSE for a, b in paren))

    def test_aanduiden_met_inzoomen(self):
        o = self.opslag(("Test", "5"))
        with mock.patch.object(G.GETALLENLIJN, "maak", vaste_vraag(G.GETALLENLIJN, [aanduid_vraag(), aanduid_vraag()])):
            scherm, app = self.speel([*NAAR_LIJN, RECHTS, RECHTS, RECHTS, "+", *[RECHTS] * 7, OK, ESC, ESC, ESC,
                                      ESC, ESC, ESC], opslag=o)
        rijen = o.antwoorden(app.kind.id)
        self.assertEqual(len(rijen), 1)
        self.assertTrue(rijen[0]["juist"])
        self.assertEqual(rijen[0]["gegeven"], "23,7")
        self.assertTrue(self.ergens(scherm, "Ingezoomd (1×): tussen 23 en 24"))
        self.assertTrue(self.ergens(scherm, "✔"))

    def test_klikken_en_niet_ingezoomd(self):
        o = self.opslag(("Test", "5"))
        with mock.patch.object(G.GETALLENLIJN, "maak", vaste_vraag(G.GETALLENLIJN, [aanduid_vraag(), aanduid_vraag()])):
            scherm, app = self.speel([*NAAR_LIJN, ("klik_op", ("lijn", 4)), OK, OK, ESC, ESC, ESC, ESC, ESC, ESC], opslag=o)
        rijen = o.antwoorden(app.kind.id)
        self.assertEqual(rijen[0]["gegeven"], "24")
        self.assertFalse(rijen[0]["juist"])
        self.assertEqual(rijen[0]["diagnose"], "niet_ingezoomd")
        self.assertTrue(self.ergens(scherm, "Zoom in met +"))

    def test_uitzoomen(self):
        o = self.opslag(("Test", "5"))
        with mock.patch.object(G.GETALLENLIJN, "maak", vaste_vraag(G.GETALLENLIJN, [aanduid_vraag(), aanduid_vraag()])):
            scherm, app = self.speel([*NAAR_LIJN, RECHTS, RECHTS, "+", "-", RECHTS, OK, OK, ESC, ESC, ESC, ESC, ESC, ESC],
                                     opslag=o)
        self.assertEqual(o.antwoorden(app.kind.id)[0]["gegeven"], "23")

    def test_ja_nee(self):
        o = self.opslag(("Test", "5"))
        vragen = [Vraag(G.DEELBAARHEID.id, f"{G.DEELBAARHEID.id}:deelbaar:9:{n}", f"Is {n} deelbaar door 9? (ja of nee)",
                        "ja" if n % 9 == 0 else "nee", invoer="janee",
                        data={"soort": "deelbaar", "deler": 9, "n": n, "onderwerp": "deelbaar door 9"})
                  for n in (2853, 2854, 18)]
        with mock.patch.object(G.DEELBAARHEID, "maak", vaste_vraag(G.DEELBAARHEID, vragen)):
            scherm, app = self.speel([*naar_onderwerp(G.DEELBAARHEID), *"misschien", OK,
                                      *"\b" * 9, *"ja", OK, OK, *"ja", OK, OK, ESC, ESC, ESC, ESC, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Typ ja of nee."))
        rijen = o.antwoorden(app.kind.id)
        self.assertEqual([r["juist"] for r in rijen], [1, 0])
        self.assertEqual(rijen[1]["diagnose"], "kenmerk")
        self.assertTrue(self.ergens(scherm, "Juist is: nee") or self.ergens(scherm, "juiste antwoord is nee"))

    def test_spiekbrief(self):
        scherm, _ = self.speel([*naar_spiekbrief("Getallen"), ESC, ESC, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "PLAATSWAARDE"))
        self.assertTrue(self.ergens(scherm, "vierduizend zeventig"))


if __name__ == "__main__":
    unittest.main()
