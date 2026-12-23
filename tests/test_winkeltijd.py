"""1.23.2 (een idee van het testkind): hoogstens zoveel minuten per dag in de winkel en de kast (kern/winkeltijd.py)."""

import curses
import json
from datetime import timedelta
from unittest import mock

from leeravontuur.kern import klok, wachtwoord, winkeltijd
from leeravontuur.kern import regelmaat as R
from leeravontuur.kern.instellingen import Instellingen
from leeravontuur.terminal import scherm as scherm_mod
try:
    from .test_regelmaat import MA, Dagen
    from .test_schermen import ESC, OK, hm
except ImportError:
    from test_regelmaat import MA, Dagen
    from test_schermen import ESC, OK, hm

DOWN = curses.KEY_DOWN


class Loper:
    """Een klok die bij elke blik `stap` seconden verder is."""

    def __init__(self, stap=0.0):
        self.nu, self.stap = 0.0, stap

    def __call__(self):
        self.nu += self.stap
        return self.nu


class TestKern(Dagen):
    def test_de_tijd_telt_per_dag_en_over_alle_bezoeken(self):
        loper = Loper()
        for seconden in (100, 80):
            bezoek = winkeltijd.Winkeltijd(self.o, self.kind.id, 5, loper)
            loper.nu += seconden
            bezoek.bewaar()
        self.assertEqual(winkeltijd.gebruikt(self.o, self.kind.id), 180)
        self.assertEqual(winkeltijd.Winkeltijd(self.o, self.kind.id, 5, loper).tekst(), "nog 2 min")
        self.assertFalse(winkeltijd.is_op(self.o, self.kind.id, self.inst))
        klok.zet(MA + timedelta(days=1))
        self.assertEqual(winkeltijd.gebruikt(self.o, self.kind.id), 0, "morgen begint de tijd opnieuw")

    def test_op_is_dicht_tot_morgen(self):
        loper = Loper()
        bezoek = winkeltijd.Winkeltijd(self.o, self.kind.id, 5, loper)
        loper.nu += 245
        self.assertEqual(bezoek.tekst(), "nog 1 minuut: maak je keuze")
        loper.nu += 500
        self.assertTrue(bezoek.op)
        bezoek.bewaar()
        self.assertEqual(R.winkel_dicht(self.o, self.kind.id, self.inst)[0], "morgen weer open")
        self.inst.winkeltijd = 10
        self.assertIsNone(R.winkel_dicht(self.o, self.kind.id, self.inst), "ouder/leraar geeft meer tijd: meteen open")
        self.inst.winkeltijd = 0
        self.assertIsNone(R.winkel_dicht(self.o, self.kind.id, self.inst))

    def test_wat_overgeslagen_wordt_telt_niet(self):
        loper = Loper()
        bezoek = winkeltijd.Winkeltijd(self.o, self.kind.id, 3, loper)
        loper.nu += 400
        bezoek.sla_over(390)
        self.assertEqual(round(bezoek.over), 170)

    def test_vreemde_waarden(self):
        self.assertEqual(Instellingen().winkeltijd, 5)
        for fout in (7, "5", True, None, -3):
            self.assertEqual(Instellingen(winkeltijd=fout).gecontroleerd().winkeltijd, 5)
        for fout in ("", "kapot", f"{klok.dag()} x", json.dumps({})):
            self.o.zet_algemeen(f"winkeltijd:{self.kind.id}:dag", fout)
            self.assertEqual(winkeltijd.gebruikt(self.o, self.kind.id), 0)

    def test_gewist_met_het_kind(self):
        self.o.zet_algemeen(f"winkeltijd:{self.kind.id}:dag", f"{klok.dag()} 20")
        self.o.verwijder_kind(self.kind.id)
        self.assertEqual(self.o.algemeen_met("winkeltijd:"), [])


class TestSchermen(Dagen):
    def met_stap(self, stap, toetsen):
        """Spelen met een winkelklok die bij elke blik `stap` seconden verder is."""
        echt = winkeltijd.Winkeltijd
        with mock.patch.object(winkeltijd, "Winkeltijd", lambda o, k, m: echt(o, k, m, Loper(stap))):
            return self.speel(toetsen, opslag=self.o)[0]

    def test_de_titelbalk_toont_wat_er_nog_is(self):
        scherm = self.met_stap(0, [OK, OK, hm("Winkel"), ESC, hm("Mijn avatar"), "k", ESC, ESC, ESC])
        self.assertGreaterEqual(sum("nog 5 min" in b.splitlines()[0] for b in map(self.tekst, scherm.beelden)), 2)

    @staticmethod
    def tekst(beeld):
        return beeld if isinstance(beeld, str) else "\n".join(beeld)

    def test_na_de_tijd_sluit_de_winkel_en_gaat_het_kind_naar_het_hoofdmenu(self):
        scherm = self.met_stap(20, [OK, OK, hm("Winkel"), *[DOWN] * 6, *[OK] * 3, ESC, ESC, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "nog 1 minuut: maak je keuze"))
        self.assertTrue(self.ergens(scherm, "De winkel en de kast sluiten voor vandaag."))
        self.assertTrue(self.ergens(scherm, "morgen weer open"))
        self.assertTrue(winkeltijd.is_op(self.o, self.kind.id, self.inst))

    def test_ook_zonder_toets_sluit_de_kast(self):
        scherm = self.met_stap(20, [OK, OK, hm("Mijn avatar"), "k", *[("wacht",)] * 30, OK, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "De winkel en de kast sluiten voor vandaag."))

    def test_daarna_zijn_de_winkel_en_de_kast_dicht(self):
        self.o.zet_algemeen(f"winkeltijd:{self.kind.id}:dag", f"{klok.dag()} 300")
        scherm, _ = self.speel([OK, OK, hm("Winkel"), OK, hm("Mijn avatar"), "k", OK, ESC, ESC], opslag=self.o)
        for tekst in ("De winkel is nu dicht.", "De kast is nu dicht.", "Morgen gaan ze weer open."):
            self.assertTrue(self.ergens(scherm, tekst), tekst)

    def test_een_aankoop_mag_af_en_telt_niet_mee(self):
        s = scherm_mod.Scherm.__new__(scherm_mod.Scherm)
        bezoek = winkeltijd.Winkeltijd(self.o, self.kind.id, 3, loopt := Loper())
        with mock.patch.object(scherm_mod.time, "monotonic", loopt):
            with s.met_wekker(bezoek):
                with s.wekker_stil():
                    self.assertIsNone(s.wekker, "tijdens een aankoop loopt er niets af")
                    loopt.nu += 1000
                self.assertIs(s.wekker, bezoek)
                self.assertFalse(bezoek.op)
        self.assertEqual(winkeltijd.gebruikt(self.o, self.kind.id), 0)

    def test_kopen_gebeurt_met_een_stille_wekker(self):
        from leeravontuur.terminal.schermen.winkel import AvatarSchermen
        gezien = []
        with mock.patch.object(AvatarSchermen, "_koop", lambda zelf, kr, item: gezien.append(zelf.s.wekker)):
            self.speel([OK, OK, hm("Winkel"), OK, OK, ESC, ESC, ESC], opslag=self.o)
        self.assertEqual(gezien, [None])

    def test_zonder_grens(self):
        self.inst.winkeltijd = 0
        self.o.bewaar_instellingen(self.kind.id, self.inst)
        scherm = self.met_stap(1000, [OK, OK, hm("Winkel"), DOWN, DOWN, ESC, ESC])
        self.assertFalse(self.ergens(scherm, "sluiten voor vandaag"))
        self.assertIsNone(self.o.algemeen(f"winkeltijd:{self.kind.id}:dag"))

    def test_ouder_leraar_kiest_de_tijd(self):
        with mock.patch.object(wachtwoord, "ITERATIES", 1000):
            self.o.zet_ouder_wachtwoord(wachtwoord.maak("geheim"))
            scherm, _ = self.speel([OK, "3", *"geheim", OK, "3", "1", *[DOWN] * 7, OK, DOWN, DOWN, OK, "4",
                                    ESC, ESC, ESC, ESC, ESC], opslag=self.o)
        self.assertTrue(self.ergens(scherm, "Hoelang mag je kind in de winkel en de kast blijven?"))
        self.assertEqual(self.o.instellingen_van(self.kind.id).winkeltijd, 10)
