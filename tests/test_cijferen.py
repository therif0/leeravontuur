import curses
import random
import unittest
from decimal import Decimal
from unittest import mock

from leeravontuur.kern import leerjaren
from leeravontuur.kern.getal import lees_getal
from leeravontuur.kern.instellingen import Instellingen
from leeravontuur.kern.modellen import Rooster, Staartdeling
from leeravontuur.kern.onderwerp import Vraag
from leeravontuur.kern.wiskunde import cijferen as C
from leeravontuur.terminal.nepscherm import NepScherm
from leeravontuur.terminal.rooster import MAATJE_ONDER, MAATJE_X, RoosterInvoer, StaartInvoer
from leeravontuur.terminal.scherm import BACKSPACE, Scherm

try:
    from .hulp import staat_in
    from .test_schermen import ESC, F1, OK, Basis, naar_spiekbrief, vaste_vraag
    from .test_schermen import naar as naar_onderwerp
except ImportError:
    from hulp import staat_in
    from test_schermen import ESC, F1, OK, Basis, naar_spiekbrief, vaste_vraag
    from test_schermen import naar as naar_onderwerp

D = Decimal
TAB, RECHTS = "\t", curses.KEY_RIGHT


class TestGeneratoren(unittest.TestCase):
    def test_alle_leerjaren(self):
        rng = random.Random(5)
        for o in C.ALLE:
            for jaar in leerjaren.LEERJAREN:
                if not o.aangeboden(jaar):
                    continue
                for _ in range(250):
                    v = o.maak(jaar, rng=rng)
                    self.assertTrue(v.sleutel.startswith(o.id + ":"))
                    self.assertIsNotNone(o.onderwerp_van_sleutel(v.sleutel))
                    self.assertTrue(o.uitleg(v))
                    if v.invoer == "meerkeuze":  # de Foutenjager (0.48): test_inzicht.py
                        self.assertEqual(v.data["soort"], "foutenjager")
                        continue
                    o.diagnose(v, v.antwoord + 1)
                    if v.invoer == "rooster":
                        self.controleer_rooster(o, v)
                    else:
                        self.controleer_staart(v)

    def controleer_rooster(self, o, v):
        r = v.model
        self.assertEqual(lees_getal(r.verwacht[-1]), v.antwoord)
        self.assertLessEqual((RoosterInvoer.x0 + 3) + 2 * r.breedte + 30, 80, v.tekst)  # + ruimte voor "uitkomst"
        for tekst in r.gegeven + ([] if r.komma_zelf else [r.verwacht[-1]]):
            cellen, _ = r.plaats(tekst)
            self.assertTrue(all(0 <= c < r.breedte for c in cellen), (v.tekst, tekst))
        if r.komma_zelf:
            a, b = (D(x) for x in (v.data["a"], v.data["b"]))
            self.assertEqual(v.antwoord, a * b)
            for rij, tekst in zip(r.invul[:-1], r.verwacht[:-1]):
                self.assertLessEqual(len(tekst), r.breedte)
            self.assertEqual(sum(int(t) for t in r.verwacht[:-1]) if len(r.invul) > 1 else None,
                             int((a * b).scaleb(C._decimalen(a) + C._decimalen(b))) if len(r.invul) > 1 else None)
        for kol in range(r.breedte):
            for rij in range(-1, len(r.invul)):
                self.assertTrue(o.kolom_hulp(v, rij, kol))

    def controleer_staart(self, v):
        m = v.model
        d = v.data
        deeltal = D(d["deeltal"])
        self.assertEqual(v.antwoord * d["deler"] + d["rest"], deeltal, v.tekst)
        self.assertLess(d["rest"], d["deler"])
        for i in range(len(m.stappen) + 1):
            regels, _ = m.beeld(i)
            self.assertTrue(all(len(r) < 40 for r in regels))
        _, quotient = m.beeld(len(m.stappen))
        self.assertEqual(lees_getal(quotient), v.antwoord)
        for i, st in enumerate(m.stappen):  # #17: tijdens elke stap een plaats voor de cursor, de stippellijn leeg
            t = m.tekening(i, "1")
            self.assertIsNotNone(t["plek"], (v.tekst, i))
            for r, x in t["stippels"]:
                self.assertEqual(t["regels"][r][x:x + 1].strip(), "", (v.tekst, i))

    def test_herhaling(self):
        v = C.AFTREKKEN.maak("5", data={"soort": "komma"})
        self.assertIn(",", v.tekst)
        data = C.AFTREKKEN.herhaal_data(v)
        self.assertEqual(data["onderwerp"], "kommagetallen")
        self.assertFalse(C.DELEN.aangeboden("3"))


class TestDiagnose(unittest.TestCase):
    def rooster_vraag(self, o, **kw):
        return o.maak("5", data=kw)

    def test_onthouden_vergeten(self):
        v = Vraag(C.OPTELLEN.id, "k", "47 + 35 =", D(82), data={"termen": ["47", "35"]})
        self.assertEqual(C.OPTELLEN.diagnose(v, D(72))[0], "onthouden_vergeten")
        v = Vraag(C.OPTELLEN.id, "k", "", D(1110), data={"termen": ["555", "555"]})
        self.assertEqual(C.OPTELLEN.diagnose(v, D(1100))[0], "onthouden_vergeten")  # alleen de T vergeten

    def test_aftrekken(self):
        v = Vraag(C.AFTREKKEN.id, "k", "523 − 187 =", D(336), data={"a": "523", "b": "187"})
        self.assertEqual(C.AFTREKKEN.diagnose(v, D(464))[0], "kleinste_van_grootste")
        self.assertEqual(C.AFTREKKEN.diagnose(v, D(446))[0], "lenen_vergeten")
        v.model = Rooster("−", ["523", "187"], 3)
        self.assertIn("3 − 7 kan niet", C.AFTREKKEN.kolom_hulp(v, 0, 2))
        self.assertIn("de 2 werd 1", C.AFTREKKEN.kolom_hulp(v, 0, 1))

    def test_vermenigvuldigen(self):
        v = Vraag(C.VERMENIGVULDIGEN.id, "k", "23 × 45 =", D(1035), data={"a": "23", "b": "45"},
                  model=Rooster("×", ["23", "45"], 4, 0, ["rij 1", "rij 2", "uitkomst"], komma_zelf=True))
        self.assertEqual(C.VERMENIGVULDIGEN.diagnose(v, D(207))[0], "niet_opgeschoven")
        self.assertIn("Schrijf hier een 0", C.VERMENIGVULDIGEN.kolom_hulp(v, 1, 3))
        self.assertIn("3 × 5 = 15: schrijf 5, onthoud 1", C.VERMENIGVULDIGEN.kolom_hulp(v, 0, 3))
        w = Vraag(C.VERMENIGVULDIGEN.id, "k", "2,3 × 4,5 =", D("10.35"), data={"a": "2.3", "b": "4.5"})
        self.assertEqual(C.VERMENIGVULDIGEN.diagnose(w, D("103.5"))[0], "komma_product")

    def test_staart_fouten(self):
        g, st, q, r = C.staart_stappen(D(452), 7, 0)
        self.assertEqual((q, r), (64, 4))
        self.assertEqual(C.staart_fout(st[0], 7, 7)[0], "staart_te_veel")
        self.assertEqual(C.staart_fout(st[0], 5, 7)[0], "staart_te_weinig")
        g, st, q, r = C.staart_stappen(D("49.4"), 4, 2)
        self.assertEqual((g, q, r), ("49,40", D("12.35"), 0))
        self.assertTrue(any(s.komma_ervoor for s in st))
        g, st, q, r = C.staart_stappen(D(1236), 12, 0)
        self.assertEqual(q, 103)  # met een 0 in het quotiënt


class TestRooster(unittest.TestCase):
    def test_lees(self):
        r = Rooster("+", ["12,5", "3,25"], 4, 2)
        self.assertEqual(r.lees({0: "1", 1: "5", 2: "7", 3: "5"}), ("15,75", None))
        self.assertIsNone(r.lees({0: "1", 2: "7", 3: "5"})[0])        # gat
        self.assertIsNone(r.lees({0: "1"})[0])                        # eenheden ontbreken
        self.assertEqual(r.lees({1: "5"}), ("5", None))
        r = Rooster("×", ["2,5", "3"], 3, 0, komma_zelf=True)
        self.assertEqual(r.lees({1: "7", 2: "5"}, komma=1), ("7,5", None))
        self.assertEqual(r.plaats("2,5"), ({1: "2", 2: "5"}, 1))

    def test_onthouden_blijft_in_de_kolom(self):
        """#16: een cijfer in de onthouden-rij schuift niet op; ↓ gaat terug naar dezelfde kolom eronder."""
        ri = RoosterInvoer(optel_vraag(), C.OPTELLEN)
        for k in (ord("2"), curses.KEY_UP, ord("1"), curses.KEY_DOWN, ord("3")):
            ri.toets(k)
        self.assertEqual(ri.onth, {2: "1"})
        self.assertEqual(ri.cellen[0], {3: "2", 2: "3"})

    def test_onthouden_en_terug_naar_dezelfde_rij(self):
        """#16: in rij 2 van een vermenigvuldiging getypt, naar de onthouden-rij en met ↓ terug naar rij 2."""
        ri = RoosterInvoer(maal_vraag(), C.VERMENIGVULDIGEN)
        ri.rij, ri.kol = 1, 3
        for k in (ord("0"), curses.KEY_UP, curses.KEY_UP, ord("1"), curses.KEY_DOWN):
            ri.toets(k)
        self.assertEqual((ri.rij, ri.kol, ri.onth), (1, 2, {2: "1"}))


class TestPlaatswaarden(unittest.TestCase):
    """#18: p zet E T H … boven de kolommen."""

    def teken(self, ri):
        s = Scherm(NepScherm(), Instellingen(), False)
        ri.teken(s, 8)
        return s, s.win.tekst().splitlines()

    def test_elke_kolom_heeft_een_naam(self):
        """Elk rooster (+, −, × zonder komma) in elk leerjaar: elke kolom heeft een plaatswaarde."""
        rng = random.Random(18)
        for o in (C.OPTELLEN, C.AFTREKKEN, C.VERMENIGVULDIGEN):
            for jaar in leerjaren.LEERJAREN:
                if not o.aangeboden(jaar):
                    continue
                for _ in range(60):
                    r = o.maak(jaar, rng=rng, data={"soort": "natuurlijk"} if o is not C.VERMENIGVULDIGEN else None).model
                    if not hasattr(r, "plaatswaarden_kloppen"):
                        continue  # de foutenjager bij × (0.53) heeft geen rooster
                    if r.plaatswaarden_kloppen():
                        with self.subTest(o=o.id, jaar=jaar, gegeven=r.gegeven):
                            self.assertTrue(all(r.plaats_naam(c) for c in range(r.breedte)))
                    else:
                        self.assertTrue(r.komma_zelf and any("," in g for g in r.gegeven))

    def test_namen(self):
        r = Rooster("+", ["12,5", "3,25"], 5, 2)
        self.assertEqual([r.plaats_naam(c)[0] for c in range(5)], ["H", "T", "E", "t", "h"])
        self.assertEqual(r.plaats_naam(1), ("T", "tientallen"))
        self.assertIsNone(Rooster("×", ["2,5", "3"], 3, 0, komma_zelf=True).plaats_naam(2))

    def test_aan_en_uit(self):
        ri = RoosterInvoer(optel_vraag(), C.OPTELLEN)
        _, regels = self.teken(ri)
        self.assertNotIn("H  T  E", regels[7])
        ri.toets(ord("p"))
        self.assertTrue(ri.plaatswaarden)
        s, regels = self.teken(ri)
        self.assertIn("D  H  T  E  ◂ je staat bij de E (eenheden)", regels[7])
        self.assertEqual(regels[8].index("·") + 3, regels[8].index("·", regels[8].index("·") + 1))  # breder
        ri.toets(ord("4"))  # een cijfer: je staat nu bij de T
        _, regels = self.teken(ri)
        self.assertIn("◂ je staat bij de T (tientallen)", regels[7])
        ri.toets(ord("P"))
        self.assertFalse(ri.plaatswaarden)
        self.assertIn("Plaatswaarden uit", ri.melding)

    def test_klik_met_plaatswaarden(self):
        """Met de bredere kolommen kiest een klik nog altijd het juiste vakje."""
        ri = RoosterInvoer(optel_vraag(), C.OPTELLEN)
        ri.plaatswaarden = True
        s, regels = self.teken(ri)
        y = 8 + 1 + 2 + 1  # onthouden, 2 getallen, de streep: de uitkomst
        self.assertEqual(s.zones.zoek(y, ri.x(1)), ("cel", 0, 1))
        self.assertEqual(ri.x(1) - ri.x(0), 3)

    def test_maal_met_komma(self):
        v = Vraag(C.VERMENIGVULDIGEN.id, "x", "2,5 × 3 =", D("7.5"), invoer="rooster",
                  model=Rooster("×", ["2,5", "3"], 3, 0, ["uitkomst"], ["7,5"], komma_zelf=True))
        ri = RoosterInvoer(v, C.VERMENIGVULDIGEN)
        self.assertNotIn("p", [k[0] for k in ri.knoppen()])
        ri.toets(ord("p"))
        self.assertIn("Bij × met een komma", ri.melding)
        ri.plaatswaarden = True  # ook als het kind ze aan heeft: hier geen letters
        _, regels = self.teken(ri)
        self.assertNotIn("E", regels[7])
        self.assertEqual(ri.x(1) - ri.x(0), 2)

    def test_past_overal(self):
        """Het breedste rooster in elk leerjaar, met plaatswaarden: binnen 80 tekens, niet over het maatje, en de
        voetregel past."""
        rng = random.Random(81)
        for o in (C.OPTELLEN, C.AFTREKKEN, C.VERMENIGVULDIGEN):
            for jaar in leerjaren.LEERJAREN:
                if not o.aangeboden(jaar):
                    continue
                v = max((o.maak(jaar, rng=rng) for _ in range(60)), key=lambda v: getattr(v.model, "breedte", 0))
                ri = RoosterInvoer(v, o)
                ri.plaatswaarden = True
                for kol in range(v.model.breedte):
                    ri.kol = kol
                    with self.subTest(o=o.id, jaar=jaar, kol=kol):
                        _, regels = self.teken(ri)
                        self.assertIn("uitkomst  (typrichting ←)", "\n".join(regels))  # niet afgeknipt
                        for y, regel in enumerate(regels[:MAATJE_ONDER + 1]):
                            self.assertLessEqual(len(regel), MAATJE_X, (y, regel))
                voet = "  ".join(f"[{t}] {u}" for t, u, _ in ri.knoppen())
                self.assertLessEqual(len(voet) + 1, 80, voet)


class TestMaalHulp(unittest.TestCase):
    """#19: Cijferen × op Makkelijk (vanzelf opschuiven, de aanpak, de onthouden-rij nagekeken) en Normaal (F1 zegt
    het als een afgewerkte rij een redeneringsfout heeft). 23 × 45: rij 1 = 115, rij 2 = 920, uitkomst 1035."""

    def rooster(self, niveau):
        ri = RoosterInvoer(maal_vraag(), C.VERMENIGVULDIGEN)
        ri.zet_niveau(niveau)
        return ri

    def typ(self, ri, *toetsen):
        for k in toetsen:
            ri.toets(ord(k) if isinstance(k, str) and len(k) == 1 and k != TAB else (9 if k == TAB else k))

    def test_kern(self):
        v, M = maal_vraag(), C.VERMENIGVULDIGEN
        self.assertEqual(M.onthouden_fout(v, {2: "1", 1: "1", 0: "1", 3: "0"}), set())  # rij 1, rij 2 en de som
        self.assertEqual(M.onthouden_fout(v, {2: "2", 3: "5"}), {2, 3})
        self.assertTrue(M.rij_klopt(v, 0, {1: "1", 2: "1", 3: "5"}))
        self.assertTrue(M.rij_klopt(v, 1, {1: "9", 2: "2"}))  # opgeschoven zonder 0: geen fout
        self.assertFalse(M.rij_klopt(v, 1, {2: "9", 3: "2"}))  # niet opgeschoven
        self.assertIn("redeneringsfout in rij 2 (23 × 4 tientallen)", M.redeneringsfout(v, 1))
        self.assertTrue(M.aanpak(v).startswith("Onthoud: eerst × de eenheden"))

    def test_makkelijk_schuift_rij_2_vanzelf_op(self):
        ri = self.rooster(0)
        self.assertTrue(ri.hint.startswith("Onthoud: eerst × de eenheden"))
        self.typ(ri, *"511", TAB)
        self.assertEqual((ri.rij, ri.kol, ri.cellen[1]), (1, 2, {3: "0"}))
        self.assertIn("schuift 1 plaats op", ri.melding)
        self.typ(ri, curses.KEY_UP, curses.KEY_UP, curses.KEY_DOWN)  # ↓ uit de onthouden-rij: terug naar rij 2
        self.assertEqual((ri.rij, ri.kol), (1, 2))
        self.typ(ri, TAB, TAB, TAB)  # rij 1, rij 2 nog eens (alleen de 0): weer bij de tientallen
        self.assertEqual((ri.rij, ri.kol), (1, 2))
        self.typ(ri, *"29")
        self.assertEqual(ri.rijen()[1], "920")

    def test_normaal_en_moeilijk_schuiven_niet_op(self):
        for niveau in (1, 2):
            ri = self.rooster(niveau)
            self.assertFalse(ri.hint.startswith("Onthoud"))
            self.typ(ri, *"511", TAB)
            self.assertEqual((ri.kol, ri.cellen[1]), (3, {}))

    def test_makkelijk_kijkt_de_onthouden_rij_na(self):
        ri = self.rooster(0)
        ri.onth = {2: "2"}  # fout: 3 × 5 = 15, dus onthoud 1
        self.typ(ri, *"511", TAB, *"29", TAB)
        self.assertEqual((ri.rij, ri.onth_fout), (2, {2}))
        self.assertIn("Redeneringsfout", ri.melding)
        self.typ(ri, *"5301")
        self.assertEqual(ri.onth_fout, {2})  # al in het rood getoond: Enter blokkeert daarvoor niet opnieuw
        ri.onth[3] = "5"  # een nieuwe fout na het tonen
        self.assertIsNone(ri.toets(10))  # Enter: eerst de onthouden-rij nog eens
        self.assertIn("Enter = toch nakijken", ri.melding)
        self.assertEqual(ri.toets(10), ("1035", D(1035)))  # nog eens Enter: toch nakijken
        ri.rij, ri.kol = -1, 2
        self.typ(ri, "1")  # verbeterd: niet meer in het rood
        self.assertEqual(ri.onth_fout, {3})

    def test_normaal_onthouden_niet_nagekeken(self):
        ri = self.rooster(1)
        ri.onth = {2: "2"}
        self.typ(ri, *"511", TAB, *"029", TAB, *"5301")
        self.assertEqual(ri.onth_fout, set())
        self.assertEqual(ri.toets(10), ("1035", D(1035)))

    def test_f1_zegt_de_redeneringsfout_op_makkelijk_en_normaal(self):
        for niveau, verwacht in ((0, True), (1, True), (2, False), (3, False)):
            ri = self.rooster(niveau)
            self.typ(ri, *"411", TAB)  # rij 1 fout (114)
            self.assertEqual("redeneringsfout in rij 1" in ri.hulp(C.VERMENIGVULDIGEN), verwacht, niveau)
        ri = self.rooster(1)
        self.typ(ri, *"411")
        self.assertNotIn("redeneringsfout", ri.hulp(C.VERMENIGVULDIGEN))  # nog in rij 1: pas na de rijwissel
        ri = self.rooster(1)
        self.typ(ri, *"511", TAB)
        self.assertNotIn("redeneringsfout", ri.hulp(C.VERMENIGVULDIGEN))  # rij 1 klopt

    def test_optellen_krijgt_niets(self):
        ri = RoosterInvoer(optel_vraag(), C.OPTELLEN)
        ri.zet_niveau(0)
        self.assertFalse(ri.hint.startswith("Onthoud"))
        ri.onth = {0: "7"}
        self.typ(ri, *"234")
        self.assertEqual(ri.toets(10), ("432", D(432)))


def papier_van(m):
    """Het volledig juiste papier van een staartdeling: (regels, quotiënt, komma), zoals het kind het zou schrijven."""
    rijen, q, komma = {}, {}, None
    for c in m.controles():
        if c["soort"] == "q":
            q[c["plaats"]] = str(c["waarde"])
        elif c["soort"] in ("maal", "min"):
            cel = rijen.setdefault(c["rij"], {})
            for j, d in enumerate(reversed(str(c["waarde"]))):
                cel[c["plaats"] - j] = d
        else:
            rijen.setdefault(c["rij"], {})[c["index"]] = c["cijfer"]
    deel = [st for st in m.stappen if st.soort == "deel"]
    for k, st in enumerate(deel):
        if st.komma_ervoor:
            komma = k - 1
    return rijen, q, komma


class TestStaartPapier(unittest.TestCase):
    """#17 S2: Moeilijk en Heel moeilijk = de staartdeling helemaal zelf, zoals op papier (de kern kijkt na)."""

    def vragen(self):
        for lj in leerjaren.LEERJAREN:
            p = C.DELEN.parameters(lj)
            for s in range(60 if p else 0):
                yield C.DELEN.maak_met({**p, "foutenjager": 0}, random.Random(s))  # zonder de foutenjager (0.53)

    def test_juist_papier_is_juist(self):
        for v in self.vragen():
            m = v.model
            self.assertEqual(m.controles()[1]["soort"], "maal", v.tekst)  # altijd eerst een maalregel
            rijen, q, komma = papier_van(m)
            nk = m.nakijken_papier(rijen, q, komma)
            self.assertIsNone(nk["fout"], v.tekst)
            tekst, getal, d = C.DELEN.papier_nakijken(v, rijen, q, komma)
            self.assertEqual((getal, d), (v.antwoord, None), v.tekst)
            self.assertTrue(C.DELEN.nakijken(v, getal))
            self.assertEqual(tekst, v.verwacht.replace(".", ","), v.tekst)

    def test_elke_fout_is_de_eerste_fout(self):
        """Eén cijfer fout op papier: de kern wijst precies die plaats aan, en bij neerhalen ook de stippellijn."""
        for v in list(self.vragen())[::7]:
            m = v.model
            for j, c in enumerate(m.controles()):
                rijen, q, komma = papier_van(m)
                rijen = {r: dict(cel) for r, cel in rijen.items()}
                if c["soort"] == "q":
                    q[c["plaats"]] = str((c["waarde"] + 1) % 10)
                elif c["soort"] == "neer":
                    rijen[c["rij"]][c["index"]] = str((int(c["cijfer"]) + 1) % 10)
                else:
                    cel = rijen[c["rij"]]
                    cel[c["plaats"]] = str((int(cel[c["plaats"]]) + 1) % 10)
                f = m.nakijken_papier(rijen, q, komma)["fout"]
                self.assertIsNotNone(f, (v.tekst, c))
                self.assertEqual((f["soort"], f["rij"]), (c["soort"], c["rij"]), (v.tekst, c))
                if c["soort"] == "neer":
                    self.assertEqual(f["stippel"], c["index"])

    def test_verkeerde_kolom_neergehaald(self):
        m = staart_vraag().model  # 452 : 7
        rijen = {1: {0: "4", 1: "2"}, 2: {1: "3"}, 3: {1: "2", 2: "8"}}
        t = m.papier(rijen | {2: {1: "3", 2: "2"}})
        self.assertIn((1, m.kolom(2)), t["stippels"])  # de stippellijn: de 2 kwam naar beneden
        f = m.nakijken_papier(rijen | {2: {0: "3", 1: "2"}}, {0: "6", 1: "4"}, None)["fout"]
        self.assertEqual(f["soort"], "min")  # 32 onder de 4 en de 5: de aftrekking klopt niet meer

    def test_meldingen(self):
        v = staart_vraag()
        juist = {1: {0: "4", 1: "2"}, 2: {1: "3", 2: "2"}, 3: {1: "2", 2: "8"}, 4: {2: "4"}}
        self.assertEqual(C.DELEN.papier_nakijken(v, juist, {}, None), (None, "Schrijf eerst het quotiënt: rechts, onder de deler."))
        self.assertEqual(C.DELEN.papier_nakijken(v, juist, {0: "6", 2: "4"}, None)[0], None)  # een gat
        # juist quotiënt, de rest ontbreekt: fout
        tekst, getal, d = C.DELEN.papier_nakijken(v, {}, {0: "6", 1: "4"}, None)
        self.assertEqual((tekst, getal, d[1]), ("64", None, "Schrijf de rest onderaan: wat blijft er over?"))
        # geen tussenregels en fout: gewoon fout (de gewone diagnose)
        self.assertIsNone(C.DELEN.papier_nakijken(v, {}, {0: "6", 1: "5"}, None)[2])
        # de tussenregels kloppen maar stoppen te vroeg
        d = C.DELEN.papier_nakijken(v, {1: {0: "4", 1: "2"}, 2: {1: "3"}}, {0: "6"}, None)[2]
        self.assertIn("stoppen te vroeg", d[1])
        # … maar een fout cijfer verder in het quotiënt wordt wel aangewezen
        d = C.DELEN.papier_nakijken(v, {1: {0: "4", 1: "2"}, 2: {1: "3"}}, {0: "6", 1: "5"}, None)[2]
        self.assertEqual(d, ("staart_te_veel", "Je eerste fout zit in het quotiënt: hoeveel keer gaat 7 in 32?"))
        # te veel geschat in het quotiënt
        d = C.DELEN.papier_nakijken(v, {1: {0: "4", 1: "9"}}, {0: "7"}, None)[2]
        self.assertEqual(d[0], "staart_te_veel")
        d = C.DELEN.papier_nakijken(v, juist | {2: {1: "2", 2: "2"}}, {0: "6", 1: "3"}, None)[2]
        self.assertEqual(d, ("staart_min", "Je eerste fout zit bij 45 − 42 (regel 2)."))
        # tussenfouten bij een juiste uitkomst tellen niet (beslissing 3)
        self.assertIsNone(C.DELEN.papier_nakijken(v, juist | {3: {1: "2", 2: "9"}}, {0: "6", 1: "4"}, None)[2])

    def test_f1_zegt_alleen_het_blok(self):
        v = staart_vraag()
        rijen = {1: {0: "4", 1: "2"}, 2: {1: "3", 2: "2"}, 3: {1: "2", 2: "1"}}
        self.assertEqual(C.DELEN.papier_hulp(v, rijen, {0: "6", 1: "3"}, None),
                         "Hé, je hebt een redeneringsfout in blok 2 (regel 3 en 4).")
        self.assertEqual(C.DELEN.papier_hulp(v, rijen | {3: {1: "2", 2: "8"}}, {0: "6", 1: "4"}, None), C.DELEN.tip(v))

    def test_komma_in_het_quotient(self):
        for v in self.vragen():
            if v.data["soort"] != "komma":
                continue
            rijen, q, komma = papier_van(v.model)
            self.assertIsNotNone(komma, v.tekst)
            self.assertEqual(C.DELEN.papier_nakijken(v, rijen, q, None)[1] == v.antwoord, False, v.tekst)
            self.assertIn("komma", C.DELEN.papier_nakijken(v, rijen, q, None)[2][1])
            break


def staart_vraag():
    g, st, q, r = C.staart_stappen(D(452), 7, 0)
    return Vraag(C.DELEN.id, f"{C.DELEN.id}:452:7", "452 : 7 =", q, invoer="staart", model=Staartdeling(g, 7, st, r),
                 data={"deeltal": "452", "deler": 7, "dec": 0, "rest": r, "soort": "rest", "onderwerp": "met rest"},
                 verwacht_tekst="64 rest 4")


def optel_vraag():
    return Vraag(C.OPTELLEN.id, f"{C.OPTELLEN.id}:347+85", "347 + 85 =", D(432), invoer="rooster",
                 model=Rooster("+", ["347", "85"], 4, 0, verwacht=["432"]),
                 data={"op": "+", "termen": ["347", "85"], "soort": "natuurlijk", "onderwerp": "natuurlijke getallen"})


def maal_vraag():
    return Vraag(C.VERMENIGVULDIGEN.id, f"{C.VERMENIGVULDIGEN.id}:23x45", "23 × 45 =", D(1035), invoer="rooster",
                 model=Rooster("×", ["23", "45"], 4, 0, ["rij 1", "rij 2", "uitkomst"], ["115", "920", "1035"],
                               komma_zelf=True),
                 data={"op": "×", "a": "23", "b": "45", "soort": "natuurlijk", "onderwerp": "× 2 cijfers"})


def naar(onderwerp):
    """Wiskunde › domein › het onderwerp met dit nummer in C.ALLE › V (vrij oefenen) › Normaal."""
    return naar_onderwerp(C.ALLE[onderwerp - 1])


STOP = [ESC] * 7


class TestSchermen(Basis):
    def test_maal_makkelijk_en_normaal(self):
        """#19 op het scherm: het niveau komt tot bij het rooster."""
        o = self.opslag(("Test", "5"))
        with mock.patch.object(C.VERMENIGVULDIGEN, "maak", vaste_vraag(C.VERMENIGVULDIGEN, [maal_vraag(), maal_vraag()])):
            scherm, _ = self.speel([*naar_onderwerp(C.ALLE[2], niveau="1"), *"511", TAB, *STOP], opslag=o)
        self.assertTrue(self.ergens(scherm, "Onthoud: eerst × de eenheden, dan × de tientallen"))
        self.assertTrue(self.ergens(scherm, "Rij 2: je rekent nu × de tientallen"))
        with mock.patch.object(C.VERMENIGVULDIGEN, "maak", vaste_vraag(C.VERMENIGVULDIGEN, [maal_vraag(), maal_vraag()])):
            scherm, _ = self.speel([*naar(3), *"411", TAB, F1, *STOP], opslag=o)
        self.assertTrue(self.ergens(scherm, "Hé, je hebt een redeneringsfout in rij 1 (23 × 5)."))
        self.assertFalse(self.ergens(scherm, "Rij 2: je rekent nu"))

    def test_optellen_in_rooster(self):
        o = self.opslag(("Test", "5"))
        with mock.patch.object(C.OPTELLEN, "maak", vaste_vraag(C.OPTELLEN, [optel_vraag(), optel_vraag()])):
            scherm, app = self.speel([*naar(1), F1, *"234", OK, *STOP], opslag=o)
        rij = o.antwoorden(app.kind.id)[0]
        self.assertTrue(rij["juist"])
        self.assertEqual(rij["gegeven"], "432")
        self.assertTrue(rij["hulp"])
        self.assertTrue(self.ergens(scherm, "Kolom E: 7 + 5 = 12: schrijf 2"))

    def test_onthouden_vergeten_en_onthoudrij(self):
        o = self.opslag(("Test", "5"))
        # eerst een 1 in de onthouden-rij (↑, ←, 1), dan terug naar de uitkomst en 422 typen
        with mock.patch.object(C.OPTELLEN, "maak", vaste_vraag(C.OPTELLEN, [optel_vraag(), optel_vraag()])):
            scherm, app = self.speel([*naar(1), curses.KEY_UP, curses.KEY_LEFT, "1", curses.KEY_DOWN, RECHTS, RECHTS,
                                      *"224", OK, *STOP], opslag=o)
        rij = o.antwoorden(app.kind.id)[0]
        self.assertFalse(rij["juist"])
        self.assertEqual(rij["diagnose"], "onthouden_vergeten")

    def test_leeg_vakje(self):
        o = self.opslag(("Test", "5"))
        with mock.patch.object(C.OPTELLEN, "maak", vaste_vraag(C.OPTELLEN, [optel_vraag(), optel_vraag()])):
            scherm, app = self.speel([*naar(1), "2", " ", "4", OK, *STOP], opslag=o)
        self.assertTrue(self.ergens(scherm, "leeg vakje"))
        self.assertEqual(o.antwoorden(app.kind.id), [])

    def test_vermenigvuldigen_met_rijen_en_klik(self):
        o = self.opslag(("Test", "5"))
        # rij 1 = 115, Tab, rij 2 = 920, Tab, uitkomst 1035 (de laatste via een klik op het vakje rechts)
        with mock.patch.object(C.VERMENIGVULDIGEN, "maak", vaste_vraag(C.VERMENIGVULDIGEN, [maal_vraag(), maal_vraag()])):
            scherm, app = self.speel([*naar(3), *"511", TAB, *"029", ("klik_op", ("cel", 2, 3)), *"5301", OK, *STOP],
                                     opslag=o)
        rij = o.antwoorden(app.kind.id)[0]
        self.assertEqual(rij["gegeven"], "1035")
        self.assertTrue(rij["juist"])

    def test_komma_zelf_zetten(self):
        o = self.opslag(("Test", "5"))
        v = Vraag(C.VERMENIGVULDIGEN.id, f"{C.VERMENIGVULDIGEN.id}:2,5x3", "2,5 × 3 =", D("7.5"), invoer="rooster",
                  model=Rooster("×", ["2,5", "3"], 3, 0, ["uitkomst"], ["7,5"], komma_zelf=True),
                  data={"op": "×", "a": "2.5", "b": "3", "soort": "komma", "onderwerp": "kommagetallen"})
        with mock.patch.object(C.VERMENIGVULDIGEN, "maak", vaste_vraag(C.VERMENIGVULDIGEN, [v, v])):
            scherm, app = self.speel([*naar(3), *"57", RECHTS, ",", OK, *STOP], opslag=o)
        self.assertEqual(o.antwoorden(app.kind.id)[0]["gegeven"], "7,5")

    def test_staartdeling_makkelijk_het_stappenplan(self):
        o = self.opslag(("Test", "5"))
        stappen = ["6", "42", "3", "32", "4", "28", "4"]
        toetsen = [t for st in stappen for t in (*st, OK)]
        with mock.patch.object(C.DELEN, "maak", vaste_vraag(C.DELEN, [staart_vraag(), staart_vraag()])):
            scherm, app = self.speel([*naar_onderwerp(C.DELEN, niveau="1"), *toetsen, *STOP], opslag=o)
        rij = o.antwoorden(app.kind.id)[0]
        self.assertTrue(rij["juist"])
        self.assertEqual(rij["gegeven"], "64 rest 4")
        self.assertTrue(self.ergens(scherm, "Hoeveel keer gaat 7 in 45?"))
        neer = next(b for b in scherm.beelden if "Haal de 2 neer" in b)
        self.assertIn("− 4 2 ┆", neer)  # de stippellijn ook op Makkelijk (#17)

    def test_staartdeling_normaal_zelf_in_de_deling(self):
        """#17: Normaal = alleen de soort stap, typen in de staartdeling zelf, neer = spatie (met de stippellijn)."""
        o = self.opslag(("Test", "5"))
        toetsen = [*"6", OK, *"42", OK, *"3", OK, " ", *"4", OK, *"28", OK, *"4", OK]
        with mock.patch.object(C.DELEN, "maak", vaste_vraag(C.DELEN, [staart_vraag(), staart_vraag()])):
            scherm, app = self.speel([*naar(4), *toetsen, *STOP], opslag=o)
        rij = o.antwoorden(app.kind.id)[0]
        self.assertEqual((rij["juist"], rij["gegeven"]), (1, "64 rest 4"))
        self.assertTrue(self.ergens(scherm, "Stap 1: deel"))
        self.assertFalse(self.ergens(scherm, "Hoeveel keer gaat 7 in 45?"))  # geen getallen in de stap
        neer = next(b for b in scherm.beelden if "Stap 4: neer" in b)
        self.assertIn("− 4 2 ┆", neer)
        self.assertIn("─── ┆", neer)
        self.assertTrue(self.ergens(scherm, "✔ De 2 komt naar beneden → 32"))
        self.assertTrue(any("− 4" in b and "Stap 2: maal" in b for b in scherm.beelden))  # getypt in de deling

    def test_staartdeling_normaal_neer_met_een_cijfer(self):
        si = StaartInvoer(staart_vraag(), C.DELEN)
        si.zet_niveau(1)
        for st in ("6", "42", "3"):
            for k in (*st, "\n"):
                si.toets(10 if k == "\n" else ord(k))
        self.assertEqual(si.i, 3)
        si.toets(ord("3"))  # neer: typen helpt niet
        self.assertEqual((si.i, si.melding_rol), (3, "info"))
        si.toets(ord(" "))
        self.assertEqual(si.i, 4)

    def test_staartdeling_normaal_niet_buiten_de_deling(self):
        """Normaal: te veel cijfers typen kan niet (een getal komt nooit links van het deeltal), en de tekening van de
        kern laat een te lang getal nooit buiten de rand vallen (#17)."""
        si = StaartInvoer(staart_vraag(), C.DELEN)
        si.zet_niveau(1)
        for k in "6666":
            si.toets(ord(k))
        self.assertEqual(si.buf, "6")  # deel: één cijfer van het quotiënt
        si.toets(10)
        for k in "4242424242":
            si.toets(ord(k))
        self.assertLessEqual(len(si.buf), si.m.stappen[1].plaats + 1)
        t = si.m.tekening(1, "9" * 9)
        self.assertTrue(all(0 <= x < len(t["regels"][r]) for r, x in t["getypt"]))
        scherm = Scherm(NepScherm(), Instellingen(), False)
        si.buf = "9" * 9
        si.teken(scherm, 0)

    def test_staartdeling_moeilijk_op_papier(self):
        """#17 S2: Moeilijk = alles zelf; Tab = volgende regel, ↑ boven regel 1 = het quotiënt; juist = bewaard."""
        o = self.opslag(("Test", "5"))
        toetsen = ["r", *"42", TAB, curses.KEY_RIGHT, *"32", TAB, *"28", TAB, curses.KEY_RIGHT, "4",
                   *[curses.KEY_UP] * 4, *"64", OK]
        with mock.patch.object(C.DELEN, "maak", vaste_vraag(C.DELEN, [staart_vraag(), staart_vraag()])):
            scherm, app = self.speel([*naar_onderwerp(C.DELEN, niveau="3"), *toetsen, *STOP], opslag=o)
        rij = o.antwoorden(app.kind.id)[0]
        self.assertEqual((rij["juist"], rij["gegeven"]), (1, "64 rest 4"))
        bezig = next(b for b in scherm.beelden if "Tab = volgende regel" in b and "  4  │" in b)
        self.assertIn("− 4 2 ┆", bezig)  # de stippellijn: de 2 kwam naar beneden
        self.assertIn("[,] komma", bezig)

    def test_staartdeling_moeilijk_eerste_fout(self):
        """Fout: de eerste fout op papier staat met ✘ en in de uitleg; bewaard met de diagnose."""
        o = self.opslag(("Test", "5"))
        toetsen = ["r", *"42", TAB, curses.KEY_RIGHT, *"31", TAB, *"21", TAB, *"10", *[curses.KEY_UP] * 4, *"63", OK]
        with mock.patch.object(C.DELEN, "maak", vaste_vraag(C.DELEN, [staart_vraag(), staart_vraag()])):
            scherm, app = self.speel([*naar_onderwerp(C.DELEN, niveau="4"), *toetsen, *STOP], opslag=o)
        rij = o.antwoorden(app.kind.id)[0]
        self.assertEqual((rij["juist"], rij["diagnose"], rij["gegeven"]), (0, "staart_neer", "63 rest 10"))
        fout = next(b for b in scherm.beelden if "Je eerste fout zit bij het neerhalen van de 2" in b)
        self.assertIn("✘     3 1", fout)

    def test_staartdeling_moeilijk_klikken_en_komma(self):
        """Klikken op een vakje = daar schrijven; de komma zet je met , in het quotiënt; nooit een crash."""
        v = staart_vraag()
        si = StaartInvoer(v, C.DELEN)
        si.zet_niveau(2)
        scherm = Scherm(NepScherm(), Instellingen(), False)
        si.teken(scherm, 0)
        si.toets(("q", 0))
        for k in "6,4":
            si.toets(ord(k))
        self.assertEqual((si.q, si.komma), ({0: "6", 1: "4"}, 0))
        si.toets(curses.KEY_LEFT)
        si.toets(curses.KEY_LEFT)
        si.toets(ord(","))  # op de 6: nog eens = weg
        self.assertIsNone(si.komma)
        si.toets(ord(","))
        self.assertEqual(si.komma, 0)
        si.toets(("cel", 1, 1))
        self.assertEqual(si.pos, (1, 1))
        rng = random.Random(3)
        toetsen = [*b"0123456789 ,rR", TAB, OK, *BACKSPACE, curses.KEY_LEFT, curses.KEY_RIGHT, curses.KEY_UP,
                   curses.KEY_DOWN, curses.KEY_DC, ("cel", 9, 9), ("q", 5)]
        for _ in range(3000):  # aapjes: elke toets, telkens tekenen
            si.toets(rng.choice(toetsen))
            si.teken(Scherm(NepScherm(), Instellingen(), False), 0)
            si.teken(Scherm(NepScherm(), Instellingen(), False), 0, False)
            si.hulp(C.DELEN)

    def test_staartdeling_met_fout(self):
        o = self.opslag(("Test", "5"))
        stappen = ["7", "6", "42", "3", "32", "4", "28", "4"]  # eerst 7 (te veel), daarna juist
        toetsen = [t for st in stappen for t in (*st, OK)]
        with mock.patch.object(C.DELEN, "maak", vaste_vraag(C.DELEN, [staart_vraag(), staart_vraag()])):
            scherm, app = self.speel([*naar_onderwerp(C.DELEN, niveau="1"), *toetsen, *STOP], opslag=o)
        rij = o.antwoorden(app.kind.id)[0]
        self.assertFalse(rij["juist"])
        self.assertEqual(rij["diagnose"], "staart_te_veel")
        self.assertTrue(self.ergens(scherm, "7 × 7 = 49, dat is meer dan 45"))

    def test_plaatswaarden_onthouden(self):
        """#18: p bij de eerste vraag; de volgende vraag en een nieuwe start hebben ze ook (per kind bewaard)."""
        o = self.opslag(("Test", "5"))
        with mock.patch.object(C.OPTELLEN, "maak", vaste_vraag(C.OPTELLEN, [optel_vraag()] * 3)):
            scherm, app = self.speel([*naar(1), "p", *"234", OK, OK, ESC], opslag=o)
        self.assertTrue(o.instellingen_van(app.kind.id).plaatswaarden)
        vragen = [b for b in scherm.beelden if staat_in(b, "347 + 85") and "Plaatswaarden aan" not in b]
        self.assertIn("◂ je staat bij de E (eenheden)", vragen[-1])  # de tweede vraag: meteen aan
        with mock.patch.object(C.OPTELLEN, "maak", vaste_vraag(C.OPTELLEN, [optel_vraag()] * 2)):
            scherm, _ = self.speel([*naar(1), ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "D  H  T  E  ◂ je staat bij de E"))

    def test_spiekbrief(self):
        scherm, _ = self.speel([*naar_spiekbrief("Cijferen"), *[curses.KEY_NPAGE] * 4, ESC, ESC, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "STAARTDELING"))


if __name__ == "__main__":
    unittest.main()
