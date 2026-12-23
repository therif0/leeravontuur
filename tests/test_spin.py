"""1.37.0 · De spin (#295): het getal in het midden, elke poot is een zin met een vakje. Past ze, kijkt ze naar het juiste vakje, en
knippert ze alleen als het mag?"""

import curses
import json
import random
import unittest
from types import SimpleNamespace
from unittest import mock

try:
    from .test_schermen import OK, Basis, hm, naar
except ImportError:
    from test_schermen import OK, Basis, hm, naar

from leeravontuur.kern import bewaarvorm as BV
from leeravontuur.kern.catalogus import ONDERWERPEN
from leeravontuur.kern.modellen import invul_waarden
from leeravontuur.terminal import indeling as I
from leeravontuur.terminal import spin as SN
from leeravontuur.terminal.invultabel import InvultabelInvoer
from leeravontuur.terminal.nakijkoefenaar import RECHTS
from leeravontuur.terminal.scherm import TAB
from leeravontuur.terminal.werkwijze import INVOER

GK, PW = ONDERWERPEN["wiskunde.getallen.getallenkennis"], ONDERWERPEN["wiskunde.getallen.plaatswaarde"]
LINKS, RECHTS_T, OP, NEER = curses.KEY_LEFT, curses.KEY_RIGHT, curses.KEY_UP, curses.KEY_DOWN


def spinnen(zaden=100):
    for o in (GK, PW):
        for jaar in "3456":
            for zaad in range(zaden):
                v = o.maak(jaar, rng=random.Random(zaad))
                if v.data.get("vorm") == "spin":
                    yield o, v


def een_spin():
    return next(v for o, v in spinnen() if o is GK)


class Vel:
    """Onthoudt welk teken en welke rol op elke plaats komt; 2 tekens op dezelfde plaats = een fout."""

    def __init__(self, kleuren=False, ascii=False, thema="standaard", animaties=True):
        self.kleuren, self.ascii, self.cel, self.dubbel, self.zones = kleuren, ascii, {}, [], self
        self.inst = SimpleNamespace(thema=thema, animaties=animaties)
        self.klik = {}

    def put(self, y, x, tekst, rol=""):
        for k, c in enumerate(tekst):
            if (y, x + k) in self.cel:
                self.dubbel.append((y, x + k, self.cel[y, x + k][0], c))
            self.cel[y, x + k] = (c, rol)

    def voeg(self, y, x, h, b, actie):
        self.klik[actie] = (y, x, h, b)

    def regel(self, y):
        xs = [x for r, x in self.cel if r == y]
        return "".join(self.cel.get((y, x), " ")[0] for x in range(max(xs) + 1)) if xs else ""


def obj(v, breed=94):
    uit = INVOER[v.invoer](v, GK)
    uit.plaats(5, breed)
    return uit


def teken(ob, uitslag=None, **opties):
    vel = Vel(**opties)
    ob.teken(vel, 0, uitslag)
    return vel


class TestPast(unittest.TestCase):
    def test_elke_spin(self):
        """Leeg, vol (8 cijfers) en nagekeken: binnen het vak, 7 rijen, en nergens 2 tekens op dezelfde plaats."""
        n = 0
        for o, v in spinnen(150):
            n += 1
            ob = obj(v)
            if not ob.past():
                ob.plaats(5, I.oefenscherm(30, 120, maatje=False).links.binnen.w)
            self.assertTrue(ob.past(), v.model.koppen)
            for bufs in ([""] * 4, invul_waarden(v.antwoord), ["12345678"] * 4):
                ob.bufs = list(bufs)
                for uitslag in (None, False):
                    vel = teken(ob, uitslag)
                    self.assertEqual(vel.dubbel, [], v.model.koppen)
                    self.assertGreaterEqual(min(x for _, x in vel.cel), 5, v.model.koppen)
                    self.assertLessEqual(max(x for _, x in vel.cel), 5 + ob.breed - 1, v.model.koppen)
                    self.assertLessEqual({y for y, _ in vel.cel}, set(range(SN.HOOGTE)))
        self.assertGreater(n, 100)

    def test_elk_antwoord_kan_je_typen(self):
        """Ook 8 cijfers (4 van de 1000 spinnen): anders kan het kind nooit juist antwoorden."""
        for o, v in spinnen(400):
            ob = obj(v)
            for i, juist in enumerate(invul_waarden(v.antwoord)):
                ob.cursor = i
                for c in str(juist).replace(".", ","):
                    ob.toets(ord(c))
            self.assertEqual([x.replace(",", ".") for x in ob.bufs], [str(x).replace(",", ".") for x in invul_waarden(v.antwoord)])
            self.assertTrue(all(ob.oordeel()), v.antwoord)

    def test_niets_verspringt_na_het_nakijken(self):
        for _, v in spinnen(60):
            ob = obj(v)
            ob.bufs = ["12345"] * 4
            voor, na = teken(ob), teken(ob, False)
            tekst = [{p: c for p, (c, _) in vel.cel.items() if c not in " ✔✘"} for vel in (voor, na)]
            self.assertEqual(*tekst)

    def test_smal_blijft_het_de_tabel(self):
        """De leraar kijkt een toets na, met de uitwerking ernaast: te smal voor de meeste spinnen."""
        breed = I.oefenscherm(30, 120 - RECHTS, maatje=False).links.binnen.w
        smal = 0
        for _, v in spinnen(60):
            ob, tabel = obj(v, breed), InvultabelInvoer(v, GK)
            tabel.plaats(5, breed)
            if not ob.past():
                smal += 1
                self.assertEqual(ob.hoogte(True), tabel.hoogte(True))
                self.assertEqual(teken(ob, False).cel, teken(tabel, False).cel)
        self.assertGreater(smal, 10)

    def test_elke_zin_staat_in_haar_hoek(self):
        v = een_spin()
        vel = teken(obj(v))
        for i, kop in enumerate(v.model.koppen):
            voor, na = kop.split("…")
            rij = vel.regel(1 if i < 2 else 6)
            midden = 5 + 94 // 2
            stuk = rij[:midden] if i in SN.LINKS else rij[midden:]
            self.assertIn(" ".join((voor + "·" * 7 + na).split()), " ".join(stuk.split()))

    def test_een_andere_invultabel(self):
        gezien = 0
        for o in [x for k, x in ONDERWERPEN.items() if k.startswith("wiskunde.")]:
            for zaad in range(12):
                v = o.maak("5", rng=random.Random(zaad))
                if v.invoer == "invultabel" and v.data.get("vorm") != "spin":
                    self.assertIs(type(INVOER[v.invoer](v, o)), InvultabelInvoer)
                    gezien += 1
        self.assertGreater(gezien, 0)


class TestToetsen(unittest.TestCase):
    def test_pijltjes(self):
        naar = {LINKS: (0, 0, 2, 2), RECHTS_T: (1, 1, 3, 3), OP: (0, 1, 0, 1), NEER: (2, 3, 2, 3)}
        ob = obj(een_spin())
        for k, doel in naar.items():
            for van in range(4):
                ob.cursor = van
                self.assertIsNone(ob.toets(k))
                self.assertEqual(ob.cursor, doel[van], (k, van))

    def test_tab_en_klik(self):
        ob = obj(een_spin())
        gezien = []
        for _ in range(4):
            gezien.append(ob.cursor)
            ob.toets(TAB)
        self.assertEqual((gezien, ob.cursor), ([0, 1, 2, 3], 0))
        vel = teken(ob)
        self.assertEqual(set(vel.klik), {("cel", i) for i in range(4)})
        for i in (2, 1, 3, 0):
            ob.toets(("cel", i))
            self.assertEqual(ob.cursor, i)


class TestOgen(unittest.TestCase):
    def ogen(self, ob, **opties):
        """De 2 ogen: per oog de 2 tekens met hun rol."""
        vel, x = teken(ob, **opties), ob.lijf_x()
        return [[vel.cel[2, x + dx + k] for k in range(2)] for dx in (2, 7)]

    def test_de_pupil_kijkt_naar_het_vakje(self):
        ob = obj(een_spin())
        with mock.patch.object(SN.thema, "pixel", side_effect=lambda voor, achter: (voor, achter)), \
                mock.patch.object(SN, "kan_pixels", return_value=True):
            for i in range(4):
                ob.cursor = i
                for oog in self.ogen(ob):
                    pixels = [[oog[k][1][r] for k in range(2)] for r in range(2)]   # [boven, onder][links, rechts]
                    pupillen = [(r, k) for r in range(2) for k in range(2) if pixels[r][k] == SN.PUPIL]
                    self.assertEqual(pupillen, [(i // 2, i % 2)])

    def test_zonder_pixels(self):
        ob = obj(een_spin())
        for opties in ({"ascii": True}, {"thema": "contrast", "kleuren": True}, {"thema": "geen-kleur"}):
            for i, oog in enumerate(("● ", " ●", "● ", " ●")):
                ob.cursor = i
                self.assertEqual(["".join(c for c, _ in o) for o in self.ogen(ob, **opties)], [oog, oog])

    def test_knipperen(self):
        ob = obj(een_spin())
        ob.begin = 0
        for tijd, dicht in ((0, False), (11.7, False), (11.9, True), (12.1, False), (23.9, True)):
            with mock.patch.object(SN.time, "monotonic", return_value=tijd):
                ogen = ["".join(c for c, _ in oog) for oog in self.ogen(ob)]
                self.assertEqual([o == "──" for o in ogen], [dicht] * 2, tijd)
                ob.teken(Vel(), 0)
                with mock.patch.object(SN.time, "monotonic", return_value=tijd + ob.wacht_ms() / 1000):   # precies tot ze veranderen
                    self.assertEqual(ob.ogen_dicht(), not dicht, tijd)

    def test_wanneer_niet(self):
        for wat in ("animaties uit", "in een toets", "na het nakijken", "smal"):
            ob = obj(een_spin(), 40 if wat == "smal" else 94)
            ob.begin = 0
            if wat == "in een toets":
                ob.zet_stil()
            with mock.patch.object(SN.time, "monotonic", return_value=11.9):
                vel = teken(ob, True if wat == "na het nakijken" else None, animaties=wat != "animaties uit")
                self.assertFalse(ob.ogen_dicht(), wat)
                self.assertIsNone(ob.wacht_ms(), wat)
                if wat != "smal":
                    self.assertEqual(vel.cel[2, ob.lijf_x() + 2][0], "●")


class TestScherm(Basis):
    def speel_spin(self, toetsen, **opties):
        v = een_spin()
        return v, *self.speel_vast(GK, lambda: BV.pak_uit(json.loads(json.dumps(BV.pak(v)))), toetsen, **opties)

    def test_een_juiste_spin(self):
        v = een_spin()
        juist = [k for w in invul_waarden(v.antwoord) for k in [*str(w).replace(".", ","), TAB]]
        for h in (30, 40):
            _, scherm, a = self.speel_spin([*juist, OK], hoogte=h)
            self.assertTrue(a and a[0]["juist"], a)
            self.assertTrue(any("┤ ●" in b or "┤ ▀" in b for b in scherm.beelden))

    def test_een_halve_spin_gaat_weer_open(self):
        """Een halve spin die later weer opengaat: dezelfde cijfers in dezelfde vakjes."""
        v = een_spin()
        o = self.opslag(("Test", "5"))
        maak = lambda p, rng, data=None: BV.pak_uit(json.loads(json.dumps(BV.pak(v))))  # noqa: E731
        with mock.patch.object(type(GK), "maak_met", side_effect=maak):
            self.speel([*naar(GK, "Enter"), "7", RECHTS_T, "8", NEER, "9", TAB], opslag=o)   # het programma valt weg
            scherm, _ = self.speel([OK, OK, hm("▶ Verder")], opslag=o)
        beeld = next(b for b in reversed(scherm.beelden) if "Vul de spin aan" in b)
        rijen = [r for r in beeld.splitlines() if "─╯" in r or "╰─" in r]
        self.assertTrue(any(" 7 " in r and " 8 " in r for r in rijen), beeld)
        self.assertTrue(any(" 9 " in r and " 7 " not in r for r in rijen), beeld)


if __name__ == "__main__":
    unittest.main()
