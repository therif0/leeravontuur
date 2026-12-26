"""De kiesrij (1.76, werk/afgewerkt/kiesrij.md): waar een vraag maar een paar antwoorden heeft, staan die onder het antwoordvak. Een
klik of ←→ zet er een in het vak, zoals typen; pas Enter kijkt na."""

import curses
import random
import unittest
from unittest import mock

from leeravontuur.kern.onderwerp import ONDERWERPEN, Vraag
from leeravontuur.kern.taal import spelling as SP
from leeravontuur.kern.wiskunde import getallen as G
from leeravontuur.kern.wiskunde import meetkunde as MK
from leeravontuur.terminal import kiesrij as KR
from leeravontuur.terminal.invoer import _Meetvlak

try:
    from .test_schermen import ESC, OK, Basis, naar, vaste_vraag
except ImportError:
    from test_schermen import ESC, OK, Basis, naar, vaste_vraag

LINKS, RECHTS, TAB, TERUG = curses.KEY_LEFT, curses.KEY_RIGHT, "\t", curses.KEY_BACKSPACE
GL, HOEKEN = G.GETALLENLIJN, ONDERWERPEN["wiskunde.meetkunde.hoeken"]
JAREN = ("3", "4", "5", "6", "m1")


def klik(i):
    return "klik_op", (KR.ACTIE, i)


def vergelijk(a="3", b="5", met_gelijk=False):
    return Vraag(GL.id, f"{GL.id}:vergelijk:{a}:{b}", f"{a}  …  {b}", "<", invoer="vergelijk",
                 data={"soort": "vergelijk", "a": a, "b": b, "met_gelijk": met_gelijk})


class TestKern(unittest.TestCase):
    def test_elk_antwoord_staat_in_de_rij(self):
        """Elke vraag met een kiesrij: het juiste antwoord staat erin, elk antwoord is te lezen en geen twee zijn hetzelfde."""
        soorten = {}
        for o in ONDERWERPEN.values():
            for jaar in JAREN:
                if not o.aangeboden(jaar):
                    continue
                for zaad in range(12):
                    v = o.maak(jaar, rng=random.Random(zaad))
                    keuzes = o.kleine_keuze(v)
                    if v.invoer in ("janee", "vergelijk", "woord"):
                        self.assertTrue(keuzes, v.sleutel)
                    if not keuzes:
                        continue
                    soorten.setdefault(v.invoer, set()).add(o.id)
                    gelezen = [o.lees_vraag(v, k) for k in keuzes]
                    self.assertNotIn(None, gelezen, v.sleutel)
                    self.assertEqual(len(set(gelezen)), len(keuzes), v.sleutel)
                    self.assertTrue(any(o.nakijken(v, g) for g in gelezen), v.sleutel)
                    self.assertEqual([o.gekozen_nr(v, k) for k in keuzes], list(range(len(keuzes))), v.sleutel)
                    self.assertIsNone(o.gekozen_nr(v, ""), v.sleutel)
        self.assertEqual(set(soorten), {"janee", "vergelijk", "woord", "spelling"})

    def test_de_stappen_van_spelling(self):
        o, gezien = SP.LETTERGREEP, 0
        for zaad in range(30):
            v = o.maak("4", rng=random.Random(zaad))
            if v.data["vorm"] != "gat":
                continue
            stap = o.stappen(v)[-1]
            self.assertEqual((stap.soort, stap.naam), ("typ", "vorm"))
            self.assertTrue(any(SP.nakijken_stap(stap, k) for k in stap.keuzes), v.sleutel)
            gezien += 1
        self.assertTrue(gezien)

    def test_kleiner_of_gelijk_alleen_waar_het_mag(self):
        self.assertEqual(GL.kleine_keuze(vergelijk()), ("<", "=", ">"))
        self.assertEqual(GL.kleine_keuze(vergelijk(met_gelijk=True)), ("<", "=", ">", "≤", "≥"))
        with mock.patch.object(SP, "ZONDER_TEKENS", True):   # in ASCII ziet ≤ eruit als <
            self.assertEqual(GL.kleine_keuze(vergelijk(met_gelijk=True)), ("<", "=", ">", "<=", ">="))

    def test_hoeken_van_dit_leerjaar(self):
        def rij(jaar, antwoord):
            return HOEKEN.kleine_keuze(Vraag(HOEKEN.id, "k", "", antwoord, invoer="woord", leerjaar=jaar, data={"soort": "tekening"}))
        self.assertEqual(rij("3", "recht"), ("scherp", "recht", "stomp"))
        self.assertEqual(rij("6", "recht"), tuple(MK.SOORTEN_HOEK))
        self.assertEqual(rij("3", "vol"), tuple(MK.SOORTEN_HOEK))   # een oude vraag van een ander jaar


class TestRij(unittest.TestCase):
    def test_kiezen_met_de_pijlen(self):
        k = ("<", "=", ">")
        self.assertEqual([KR.gekozen(RECHTS, k), KR.gekozen(LINKS, k)], ["<", ">"])
        self.assertEqual([KR.gekozen(RECHTS, k, 0), KR.gekozen(RECHTS, k, 2), KR.gekozen(LINKS, k, 0)], ["=", "<", ">"])
        self.assertEqual(KR.gekozen((KR.ACTIE, 2), k), ">")
        for toets in (ord("a"), (KR.ACTIE, 9), ("focus", 1), curses.KEY_UP):
            self.assertIsNone(KR.gekozen(toets, k))
        self.assertIsNone(KR.gekozen(RECHTS, ()))   # geen rij: de pijl blijft van de vraag zelf

    def test_smal_breekt_af(self):
        """De 5 soorten hoeken naast een tekening: op meer rijen, nooit buiten het vak; meten geeft hetzelfde als tekenen."""
        for breed in (24, 36, 80):
            vlak = _Meetvlak()
            eind = KR.kiesrij(vlak, 0, 0, breed, MK.SOORTEN_HOEK)
            self.assertLessEqual(vlak.rechts, breed)
            self.assertEqual((vlak.onder, KR.kiesrij(None, 0, 0, breed, MK.SOORTEN_HOEK)), (eind, eind))


class TestScherm(Basis):
    def speel_vraag(self, o, v, toetsen, **maat):
        opslag = self.opslag(("Test", v.leerjaar))
        with mock.patch.object(o, "maak", vaste_vraag(o, [v] * 3)):
            scherm, app = self.speel([*naar(o), *toetsen, *[ESC] * 7], opslag=opslag, **maat)
        return scherm, opslag.antwoorden(app.kind.id)

    def test_klik_kijkt_nog_niet_na(self):
        scherm, rijen = self.speel_vraag(GL, vergelijk(), [klik(2)])
        self.assertEqual(rijen, [])
        self.assertTrue(self.ergens(scherm, "Kies:  <   =   > "))

    def test_een_klik_vervangt_en_enter_kijkt_na(self):
        _, rijen = self.speel_vraag(GL, vergelijk(), [klik(2), klik(0), OK])
        self.assertEqual([(r["gegeven"], r["juist"]) for r in rijen], [("<", True)])

    def test_pijlen_en_typen(self):
        for toetsen, gegeven in (([RECHTS, OK], "<"), ([LINKS, OK], ">"), ([">", LINKS, LINKS, OK], "<"), (["<", OK], "<"),
                                 ([klik(1), TERUG, "<", OK], "<")):
            with self.subTest(gegeven=gegeven, toetsen=toetsen):
                self.assertEqual(self.speel_vraag(GL, vergelijk(), toetsen)[1][-1]["gegeven"], gegeven)

    def test_kleiner_of_gelijk_met_een_klik(self):
        _, rijen = self.speel_vraag(GL, vergelijk(met_gelijk=True), [klik(3), OK])
        self.assertEqual((rijen[0]["gegeven"], rijen[0]["juist"]), ("≤", True))

    def test_ja_en_nee(self):
        o = G.DEELBAARHEID
        v = next(v for v in (o.maak("5", rng=random.Random(z)) for z in range(200)) if v.invoer == "janee" and v.antwoord == "ja")
        scherm, rijen = self.speel_vraag(o, v, [klik(1), klik(0), OK])
        self.assertTrue(self.ergens(scherm, "Kies:  ja   nee "))
        self.assertEqual((rijen[0]["gegeven"], rijen[0]["juist"]), ("ja", True))

    def test_hoeken_op_elk_formaat(self):
        for jaar in ("3", "6"):
            v = HOEKEN.maak_met(HOEKEN.parameters(jaar), random.Random(2), {"soort": "tekening"})
            v.leerjaar = jaar
            i = HOEKEN.kleine_keuze(v).index(v.antwoord)
            for h, w in ((30, 120), (40, 120)):
                with self.subTest(jaar=jaar, h=h):
                    scherm, rijen = self.speel_vraag(HOEKEN, v, [klik(i), OK], hoogte=h, breedte=w)
                    self.assertEqual((rijen[-1]["gegeven"], rijen[-1]["juist"]), (v.antwoord, True))
                    for keuze in HOEKEN.kleine_keuze(v):
                        self.assertTrue(self.ergens(scherm, f" {keuze} "))

    def test_spelling_in_stappen_en_meteen(self):
        o = SP.EINDLETTERS
        v = next(v for v in (o.maak("4", rng=random.Random(z)) for z in range(200)) if v.invoer == "spellingstappen" and v.data["vorm"] == "gat")
        stap = o.stappen(v)[-1]
        goed = next(i for i, k in enumerate(stap.keuzes) if SP.nakijken_stap(stap, k))
        scherm, rijen = self.speel_vraag(o, v, [TAB, klik(1 - goed), klik(goed), OK])   # Tab = meteen typen
        self.assertTrue(rijen[0]["juist"])
        self.assertTrue(self.ergens(scherm, f"Kies:  {stap.keuzes[0]}   {stap.keuzes[1]} "))


if __name__ == "__main__":
    unittest.main()
