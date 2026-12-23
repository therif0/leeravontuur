"""1.4.0 (werk/afgewerkt/motivatie.md): het dagdoel, de week in het hoofdmenu, het rapport en de winkel (kern/regelmaat.py)."""

import curses
import unittest
from datetime import date, datetime, timedelta
from unittest import mock

from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
from leeravontuur.kern import klok, rapporten, wachtwoord
from leeravontuur.kern import regelmaat as R
from leeravontuur.kern.instellingen import Instellingen, zet_klas
from leeravontuur.kern.sessie import Sessie
try:
    from .test_schermen import ESC, OK, Basis, hm, naar
except ImportError:
    from test_schermen import ESC, OK, Basis, hm, naar

MA = datetime(2026, 11, 2, 16, 0).astimezone()   # een maandag
TAFELS = "wiskunde.hoofdrekenen.tafels"


class Dagen(Basis):
    def setUp(self):
        super().setUp()
        klok.zet(MA)
        self.addCleanup(klok.zet, None)
        self.o = self.opslag(("Test", "5"))
        self.kind = self.o.kinderen()[0]
        self.inst = self.o.instellingen_van(self.kind.id)
        self.nr = 0

    def dag(self, n):
        """n dagen na maandag 2 november."""
        klok.zet(MA + timedelta(days=n))

    def oefen(self, minuten, per_vraag=1.0):
        """Zoveel minuten antwoorden, één vraag per `per_vraag` minuten. Geeft de teksten over het dagdoel."""
        R.begin(self.o, self.kind.id, self.inst)
        with Sessie(self.o, self.kind.id, "vrij", TAFELS, "5") as ses:
            for _ in range(round(minuten / per_vraag)):
                self.nr += 1
                ses.vraag_getoond()
                ses._start -= per_vraag * 60
                ses.antwoord(f"{TAFELS}:{self.nr}", "2 x 3", "7", False)   # fout: geen gewone punten
        return ses.regelmaat

    def regel(self):
        return "".join(t for t, _ in R.regel(R.week(self.o, self.kind.id, self.inst)))


class TestKern(Dagen):
    def test_het_dagdoel_geeft_een_keer_punten(self):
        self.assertEqual(self.oefen(19), [])
        self.assertEqual(self.o.punten_saldo(self.kind.id), 0)
        self.assertEqual(len(self.oefen(1)), 1)
        self.assertEqual(self.oefen(30), [])
        self.assertEqual(self.o.punten_saldo(self.kind.id), R.PUNTEN_DAG)

    def test_een_vraag_telt_hoogstens_drie_minuten(self):
        self.oefen(60, per_vraag=60)   # het programma een uur open laten staan
        self.assertEqual(R.week(self.o, self.kind.id, self.inst).minuten, 3)

    def test_vijf_dagen_is_het_weekdoel_ook_met_vrije_dagen(self):
        for n in (0, 1, 3, 4):
            self.dag(n)
            self.assertEqual(len(self.oefen(20)), 1)
        self.dag(6)
        self.assertEqual(len(self.oefen(20)), 2)
        self.assertEqual(self.o.punten_saldo(self.kind.id), 5 * R.PUNTEN_DAG + R.PUNTEN_WEEK)
        self.dag(7)   # een nieuwe week begint opnieuw
        self.assertEqual(len(self.oefen(20)), 1)
        self.assertEqual(self.o.punten_saldo(self.kind.id), 6 * R.PUNTEN_DAG + R.PUNTEN_WEEK)

    def test_zes_en_zeven_dagen_geven_geen_tweede_weekdoel(self):
        for n in range(7):
            self.dag(n)
            self.oefen(20)
        self.assertEqual(self.o.punten_saldo(self.kind.id), 7 * R.PUNTEN_DAG + R.PUNTEN_WEEK)

    def test_wegblijven_kost_niets(self):
        self.oefen(20)
        self.dag(30)
        R.week(self.o, self.kind.id, self.inst)
        self.assertEqual(self.o.punten_saldo(self.kind.id), R.PUNTEN_DAG)

    def test_een_hoger_doel_neemt_geen_dag_af(self):
        self.oefen(20)
        R.zet_doel(self.inst, 40)
        self.o.bewaar_instellingen(self.kind.id, self.inst)
        self.assertTrue(R.week(self.o, self.kind.id, self.inst).gehaald)
        self.oefen(30)
        self.assertEqual(self.o.punten_saldo(self.kind.id), R.PUNTEN_DAG)

    def test_uit_geeft_niets(self):
        R.zet_doel(self.inst, 0)
        self.o.bewaar_instellingen(self.kind.id, self.inst)
        self.assertEqual(self.oefen(60), [])
        self.assertIsNone(R.week(self.o, self.kind.id, self.inst))
        self.assertEqual(self.o.punten_saldo(self.kind.id), 0)

    def test_dagen_voor_het_begin_zijn_niet_gemist(self):
        """Een nieuw kind (of de eerste keer met 1.4.0) op donderdag: maandag tot woensdag blijven leeg."""
        self.dag(3)
        R.begin(self.o, self.kind.id, self.inst)
        standen = [s for _, s in R.week(self.o, self.kind.id, self.inst).dagen]
        self.assertEqual(standen, [R.LEEG] * 3 + [R.VANDAAG] + [R.LEEG] * 3)
        R.zet_doel(self.inst, 0)
        self.dag(8)
        R.zet_doel(self.inst, 10)   # terug aan op dinsdag: de maandag telt niet als gemist
        R.begin(self.o, self.kind.id, self.inst)
        self.assertNotIn(R.GEMIST, [s for _, s in R.week(self.o, self.kind.id, self.inst).dagen])

    def test_startargumenten_worden_niet_mee_bewaard(self):
        self.inst.ascii, self.inst.thema = True, "contrast"   # zoals met --ascii --contrast
        R.begin(self.o, self.kind.id, self.inst)
        bewaard = self.o.instellingen_van(self.kind.id)
        self.assertEqual((bewaard.ascii, bewaard.thema), (None, "standaard"))
        self.assertEqual(bewaard.dagdoel_sinds, klok.dag())

    def test_kapotte_instellingen(self):
        for fout in (True, "20", 7, None):
            self.assertEqual(Instellingen(dagdoel=fout).gecontroleerd().dagdoel, R.STANDAARD)
        for goed in R.KEUZES:
            self.assertEqual(Instellingen(dagdoel=goed).gecontroleerd().dagdoel, goed)

    def test_de_regel_in_het_hoofdmenu(self):
        for n in (0, 1):
            self.dag(n)
            self.oefen(20)
        self.dag(3)
        self.oefen(20)
        self.assertIn("do ✔ +20 punten", self.regel())
        self.dag(4)
        self.oefen(12)
        self.assertEqual(self.regel().rstrip(), "Deze week  ma ✔  di ✔  wo ·  do ✔  vr 12 van 20 min  za    zo")
        self.oefen(8)
        self.dag(5)
        self.oefen(20)
        self.assertIn("za ✔ weekdoel! +50 punten", self.regel())
        self.dag(6)
        self.assertNotIn("punten", self.regel())
        self.dag(14)
        self.assertEqual(self.regel(), "Fijn dat je er weer bent!  ma 0 van 20 min")

    def test_de_regel_past_altijd_op_80_breed(self):
        for doel in R.KEUZES[1:]:
            for vandaag in range(7):
                self.dag(vandaag)
                for week_vandaag in (False, True):
                    for stand in (R.VANDAAG, R.GEHAALD):
                        dagen = [(d, R.GEHAALD if i < vandaag else stand if i == vandaag else R.LEEG)
                                 for i, d in enumerate(R.DAGEN)]
                        tekst = "".join(t for t, _ in R.regel(R.Week(doel, doel - 1, dagen, week_vandaag)))
                        self.assertLessEqual(len(tekst.rstrip()), 76, tekst)

    def test_het_rapport_toont_minuten_en_weken(self):
        for n in (0, 1, 2, 3, 4, 7):
            self.dag(n)
            self.oefen(20)
        r = rapporten.maak_rapport(self.o, self.kind, rapporten.Periode(date(2026, 11, 1), date(2026, 11, 30), "test"))
        tekst = "\n".join(t for t, _ in rapporten.regels(r))
        self.assertIn("20 min", tekst)
        self.assertIn("week van 02/11  5 dagen gehaald  ✔ weekdoel", tekst)
        self.assertIn("week van 09/11  1 dag  gehaald", tekst)


class TestSchermen(Dagen):
    def test_de_week_staat_onder_hallo(self):
        self.oefen(12)
        for h, b in ((30, 120), (40, 120)):
            scherm, _ = self.speel([OK, OK, ESC], opslag=self.o, hoogte=h, breedte=b)
            beeld = next(x for x in scherm.beelden if "Wat wil je doen?" in x).splitlines()
            i = next(i for i, r in enumerate(beeld) if "Wat wil je doen?" in r)
            self.assertIn("ma 12 van 20 min", beeld[i + 1])
            self.assertTrue(any("0. Stoppen" in r for r in beeld))

    def test_de_winkel_wacht_op_het_dagdoel(self):
        self.oefen(12)
        self.inst.winkel = "doel"
        self.o.bewaar_instellingen(self.kind.id, self.inst)
        scherm, _ = self.speel([OK, OK, hm("Winkel"), OK, ESC, ESC], opslag=self.o)
        self.assertTrue(self.ergens(scherm, "open na je dagdoel: nog 8 min"))
        self.assertTrue(self.ergens(scherm, "De winkel is nu dicht."))
        self.oefen(8)
        scherm, _ = self.speel([OK, OK, hm("Winkel"), ESC, ESC], opslag=self.o)
        self.assertFalse(self.ergens(scherm, "De winkel is nu dicht."))
        self.assertTrue(self.ergens(scherm, "Wat wil je bekijken?"))

    def test_zonder_dagdoel_is_de_winkel_open(self):
        self.inst.winkel, self.inst.dagdoel = "doel", 0
        self.assertIsNone(R.winkel_dicht(self.o, self.kind.id, self.inst))

    def test_het_resultaat_zegt_dat_het_dagdoel_gehaald_is(self):
        with mock.patch.object(R, "na_antwoord", side_effect=[[(20, "Dagdoel gehaald: 20 punten extra.")]] + [[]] * 30):
            scherm, _ = self.speel([*naar(TAFELS, "Enter"), *"999", OK, *"998", OK, OK, ESC, curses.KEY_LEFT, OK, ESC, ESC,
                                    ESC],
                                   opslag=self.o)
        self.assertTrue(self.ergens(scherm, "★ Dagdoel gehaald: 20 punten extra."))

    def test_ouder_leraar_kiest_het_doel_en_de_winkel(self):
        with mock.patch.object(wachtwoord, "ITERATIES", 1000):
            self.o.zet_ouder_wachtwoord(wachtwoord.maak("geheim"))
            menu = [OK, "3", *"geheim", OK, "3", "1"]   # Ouder/leraar › Kinderen › Test
            neer = [curses.KEY_DOWN]
            scherm, _ = self.speel([*menu, *neer * 7, OK, OK, "5", *neer, OK, ESC, ESC, ESC, ESC, ESC], opslag=self.o)
        self.assertTrue(self.ergens(scherm, "Hoeveel minuten per dag?"))
        self.assertTrue(any("De winkel  " in b for b in scherm.beelden))   # los van de waarde ernaast
        self.assertTrue(self.ergens(scherm, "40 minuten per dag · winkel daarna open"))
        inst = self.o.instellingen_van(self.kind.id)
        self.assertEqual((inst.dagdoel, inst.winkel), (40, "doel"))

    def test_de_winkel_en_de_kast_dicht(self):
        self.inst.winkel = "dicht"
        self.o.bewaar_instellingen(self.kind.id, self.inst)
        self.o.punten_bij(self.kind.id, 500, "test")
        scherm, _ = self.speel([OK, OK, hm("Winkel"), OK, hm("Mijn avatar"), "k", OK, "l", ESC, ESC, ESC], opslag=self.o)
        for tekst in ("nu dicht, je punten blijven staan", "De winkel is nu dicht.", "De kast is nu dicht.",
                      "Welke kleuren wil je op het scherm?"):   # de kleuren blijven: soms heeft een kind ze nodig
            self.assertTrue(self.ergens(scherm, tekst), tekst)
        self.assertFalse(self.ergens(scherm, "Wat wil je bekijken?"))
        self.assertEqual(self.o.punten_saldo(self.kind.id), 500)

    def test_de_klasstand_voor_alle_kinderen(self):
        ander = self.o.nieuw_kind("Noor", "4")
        with mock.patch.object(wachtwoord, "ITERATIES", 1000):
            self.o.zet_ouder_wachtwoord(wachtwoord.maak("geheim"))
            scherm, _ = self.speel([OK, "4", *"geheim", OK, "3", "3", "1", OK, ESC, ESC, ESC], opslag=self.o)
        self.assertTrue(self.ergens(scherm, "Klasstand aan voor 2 kinderen."))
        for kid in (self.kind.id, getattr(ander, "id", ander)):
            inst = self.o.instellingen_van(kid)
            self.assertEqual((inst.winkel, inst.animaties, inst.avatar), ("dicht", False, True))
            zet_klas(inst, False)
            self.assertEqual((inst.winkel, inst.animaties), ("open", True))

    def test_een_oude_keuze_blijft(self):
        """1.4–1.18 bewaarde winkel_na_doel."""
        self.assertEqual(Instellingen(winkel_na_doel=True).gecontroleerd().winkel, "doel")
        self.assertEqual(Instellingen().gecontroleerd().winkel, "open")
        self.assertEqual(Instellingen(winkel="open", winkel_na_doel=True).gecontroleerd().winkel, "open")


if __name__ == "__main__":
    unittest.main()
