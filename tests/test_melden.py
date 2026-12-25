"""F12 overal: een opmerking met context (kern/feedback.py, Opslag.opmerkingen, Scherm._melden, App.melden).

De regels die dit bewaakt: een melding weet waar het kind was (het scherm, en in een oefening het onderwerp en de
vraag); wegklikken bewaart niets en de oefening loopt gewoon verder; een melding laat het programma nooit stoppen.
"""

import curses
import unittest
from unittest import mock

from leeravontuur import NAAM
from leeravontuur.kern import feedback
from leeravontuur.kern.opslag import MIGRATIES, Opslag
from leeravontuur.kern.wiskunde.hoofdrekenen import Tafels
from leeravontuur.terminal import curriculum as CU
from leeravontuur.terminal.nepscherm import NepScherm
from leeravontuur.terminal.scherm import Scherm

from tests.test_ouder import WW, OuderBasis
from tests.test_schermen import OK, hm, staat_in

ESC = "\x1b"
F12, F2 = curses.KEY_F12, curses.KEY_F2


class TestKern(unittest.TestCase):
    def setUp(self):
        self.o = Opslag()

    def test_context_kort_en_zonder_lege_regels(self):
        c = feedback.context([NAAM, "", "Breuken"], ["a" * 200, "b", "", ""], {"vraag": "1/2", "x": ""},
                             (30, 120))
        self.assertEqual(c["waar"], f"{NAAM} › Breuken")
        self.assertEqual(c["scherm"], ["a" * feedback.MAX_BREEDTE, "b"])
        self.assertEqual(c["vraag"], "1/2")
        self.assertNotIn("x", c)
        self.assertEqual(c["venster"], "120×30")

    def test_bewaren_en_lezen(self):
        kind = self.o.nieuw_kind("Lien", "5")
        self.assertTrue(feedback.bewaar_melding(self.o, "  het  werkt\nniet ", {"waar": "x"}, kind.id, "Lien"))
        m = self.o.opmerkingen()[0]
        self.assertEqual((m["tekst"], m["naam"], m["bron"], m["status"], m["context"]),
                         ("het werkt\nniet", "Lien", "kind", "nieuw", {"waar": "x"}))

    def test_leeg_of_zonder_opslag_bewaart_niets(self):
        self.assertFalse(feedback.bewaar_melding(self.o, "   ", {}))
        self.assertFalse(feedback.bewaar_melding(None, "tekst", {}))
        self.assertEqual(self.o.opmerkingen(), [])

    def test_te_lang_wordt_ingekort(self):
        feedback.bewaar_melding(self.o, "x" * 2000, {})
        self.assertEqual(len(self.o.opmerkingen()[0]["tekst"]), feedback.MAX_TEKST)

    def test_een_kapotte_opslag_geeft_false(self):
        class Kapot:
            def opmerking_toevoegen(self, *a):
                raise OSError("schijf vol")
        self.assertFalse(feedback.bewaar_melding(Kapot(), "tekst", {}))

    def test_het_beeld_met_zijn_kleuren(self):
        """F12 onthoudt elk teken met zijn kleur, in stukken met dezelfde stijl. Lukt dat niet, dan blijft de tekst over."""
        class Venster:
            getmaxyx = staticmethod(lambda: (1, 4))
            inch = staticmethod(lambda y, x: (3 << 8 if x < 2 else 0) | (curses.A_BOLD if x == 1 else 0))
        s = mock.Mock(win=Venster, kleuren=True)
        with mock.patch.multiple(curses, create=True, pair_number=lambda a: a >> 8 & 255, pair_content=lambda p: (208, 236)):
            self.assertEqual(Scherm.scherm_beeld(s, ["é▀ "]), [[["é", 208, 236, 0], ["▀", 208, 236, 1], ["  ", -1, -1, 0]]])
        self.assertEqual(Scherm.scherm_beeld(mock.Mock(win=NepScherm(), kleuren=True), ["a"]), [])
        self.assertEqual(feedback.context(beeld=[[["a", 1, 2, 0]]])["beeld"], [[["a", 1, 2, 0]]])
        self.assertNotIn("beeld", feedback.context())

    def test_status_en_notitie(self):
        feedback.bewaar_melding(self.o, "tekst", {})
        m = self.o.opmerkingen()[0]
        self.o.zet_opmerking(m["id"], status="verstuurd", notitie="doorgestuurd")
        m = self.o.opmerkingen("verstuurd")[0]
        self.assertEqual((m["status"], m["notitie"]), ("verstuurd", "doorgestuurd"))
        self.assertEqual(self.o.opmerkingen("nieuw"), [])

    def test_migratie_6_en_een_kind_wissen_wist_zijn_opmerkingen(self):
        self.assertEqual(self.o.versie, len(MIGRATIES))
        kind = self.o.nieuw_kind("Lien", "5")
        feedback.bewaar_melding(self.o, "tekst", {}, kind.id, "Lien")
        feedback.bewaar_melding(self.o, "van de ouder", {}, None, "ouder/leraar", "ouder")
        self.o.verwijder_kind(kind.id)
        self.assertEqual([m["tekst"] for m in self.o.opmerkingen()], ["van de ouder"])


class TestF12(OuderBasis):
    @staticmethod
    def na(scherm, eerst, dan):
        """Komt er na een beeld met `eerst` nog een beeld met `dan`?"""
        i = next((i for i, b in enumerate(scherm.beelden) if staat_in(b, eerst)), None)
        return i is not None and any(staat_in(b, dan) for b in scherm.beelden[i + 1:])

    def tot_de_vraag(self):
        return [OK, OK, hm("Wiskunde"), "2", "1", OK]   # Hoofdrekenen › het eerste onderwerp › een reeks

    def test_f12_in_een_vraag_bewaart_de_context(self):
        o = self.opslag(("Lien", "5"))
        scherm, _ = self.speel([*self.tot_de_vraag(), F12, "4", *"de som klopt niet", F2, OK], opslag=o)
        self.assertTrue(any(staat_in(b, "Wat wil je zeggen?") for b in scherm.beelden))
        self.assertTrue(any(staat_in(b, "Bedankt! Je melding is bewaard.") for b in scherm.beelden))
        m = o.opmerkingen()[0]
        c = m["context"]
        self.assertEqual((m["tekst"], m["naam"], m["bron"]), ("de som klopt niet", "Lien", "kind"))
        self.assertTrue(c["onderwerp"].startswith("wiskunde.hoofdrekenen"))
        self.assertTrue(c["vraag"])
        self.assertIn("Hoofdrekenen", c["waar"])
        kort = c["vraag"].split("=")[0].replace(" ", "")[:10]   # (op het scherm staan er meer spaties in een som)
        self.assertTrue(any(kort in r.replace(" ", "") for r in c["scherm"]), (kort, c["scherm"]))
        self.assertTrue(c["scherm"][1].endswith("╮"), "de rij is afgeknipt")
        # daarna staat de vraag er weer (na het bedankje komt de oefening terug, niet het menu)
        self.assertTrue(self.na(scherm, "Bedankt!", "Vraag 1 van 10"))

    def test_esc_bewaart_niets_en_de_vraag_loopt_verder(self):
        o = self.opslag(("Lien", "5"))
        scherm, _ = self.speel([*self.tot_de_vraag(), F12, "2", *"toch niet", ESC], opslag=o)
        self.assertEqual(o.opmerkingen(), [])
        self.assertTrue(self.na(scherm, "Wat wil je zeggen?", "Vraag 1 van 10"))

    def test_f12_in_het_hoofdmenu(self):
        o = self.opslag(("Lien", "5"))
        self.speel([OK, OK, F12, "1", *"leuk!", F2, OK], opslag=o)
        c = o.opmerkingen()[0]["context"]
        self.assertEqual(c["waar"], NAAM)
        self.assertNotIn("vraag", c)

    def test_f12_in_het_berichtvak_doet_niets(self):
        o = self.opslag(("Lien", "5"))
        self.speel([OK, OK, F12, F12, "6", F12, *"een", F2, OK], opslag=o)
        self.assertEqual([m["tekst"] for m in o.opmerkingen()], ["een"])

    def test_een_tekst_van_een_paar_regels(self):
        """Enter = een nieuwe regel. De regels blijven, ook bij ouder/leraar; de eerste met de soort ervoor."""
        o = self.met_wachtwoord(("Lien", "5"))
        self.speel([OK, OK, F12, "4", *"- de klok", OK, OK, *"- de  kleur", F2, OK], opslag=o)
        self.assertEqual(o.opmerkingen()[0]["tekst"], "- de klok\n- de kleur")
        scherm, _ = self.speel([OK, "3", *WW, OK, "6", ESC, ESC], opslag=o)
        rijen = [r.strip("│| ") for b in scherm.beelden for r in b.split("\n")]
        self.assertIn("Er klopt iets niet: - de klok", rijen)
        self.assertIn("- de kleur", rijen)

    def test_het_vak_is_nooit_groter_dan_wat_bewaard_wordt(self):
        self.assertLess(feedback.TEKSTREGELS * (feedback.TEKSTBREEDTE + 1), feedback.MAX_TEKST)

    def test_een_soort_zonder_tekst(self):
        o = self.met_wachtwoord(("Lien", "5"))
        self.speel([OK, OK, F12, "2", F2, OK], opslag=o)
        (m,) = o.opmerkingen()
        self.assertEqual((m["tekst"], m["context"]["melding"]), ("Te moeilijk", "moeilijk"))
        self.assertNotIn("Soort:", feedback.mail([m])[1])   # niet twee keer hetzelfde

    ZO = "Zo komt het programma aan zijn antwoord"

    def test_de_stappen_pas_na_het_nakijken(self):
        """Er klopt iets niet: vóór het nakijken verklappen de stappen het antwoord (ook tussen fout en de tweede
        kans). Ze gaan wel altijd mee met de melding."""
        maak = Tafels.maak
        som = lambda o, leerjaar, *a, **k: maak(o, leerjaar, data={"soort": "tafel", "tafel": 7})  # noqa: E731
        o = self.opslag(("Lien", "5"))
        with mock.patch.object(Tafels, "maak", som):
            scherm, _ = self.speel([OK, OK, hm("Wiskunde"), "2", "3", "2", F12, "4", *"voor", F2, OK,
                                    *"98765", OK, F12, "4", *"tussen", F2, OK], opslag=o)
            self.assertFalse(self.ergens(scherm, self.ZO))
            self.assertTrue(self.ergens(scherm, "weer op F12: dan zie je hoe het programma rekent."))
            self.assertEqual([m["tekst"] for m in o.opmerkingen()], ["tussen", "voor"])
            self.assertTrue(all(m["context"]["stappen"] for m in o.opmerkingen()))
            scherm, _ = self.speel([OK, OK, hm("Wiskunde"), "2", "3", "2", *"98765", OK, *"98765", OK, F12, "4", OK,
                                    *"na", F2, OK], opslag=o)
        self.assertTrue(self.ergens(scherm, self.ZO))
        self.assertEqual(o.opmerkingen()[0]["tekst"], "na")

    def test_de_stappen_nooit_bij_een_open_vraag(self):
        """In elk domein, met elk soort vraag: staan de stappen er, dan was de vraag nagekeken."""
        gezien = 0
        for vi, vak in enumerate(CU.VAKKEN):
            for di, d in enumerate(vak.domeinen):
                for proef in (["9"], [*"zzz", OK], [" ", OK], [OK, OK, OK]):
                    toetsen = [OK, OK, hm(vak.label), str((di + 1) % 10), "1", "2", F12, "4", F2, OK]
                    for _ in range(3):
                        toetsen += [*proef, F12, "4", OK, F2, OK]
                    scherm, _ = self.speel(toetsen, opslag=self.opslag(("Lien", "5")))
                    vorige = ""
                    for b in scherm.beelden:
                        if self.ZO in b:
                            gezien += 1
                            self.assertIn("volgende", vorige.split("\n")[-1], f"{d.id} {proef}\n{vorige}")
                        elif "Melden" not in b.split("\n")[0]:
                            vorige = b
        self.assertGreater(gezien, 5)

    def test_geen_stappen_in_de_instaptoets(self):
        o = self.opslag(("Lien", "5", {"instap_klaar": False}))
        scherm, _ = self.speel([OK, OK, "1", "1", *"1", OK, F12, "4", *"x", F2, OK], opslag=o)
        self.assertFalse(self.ergens(scherm, self.ZO))

    def test_bij_ouder_leraar_zichtbaar_met_de_vraag(self):
        o = self.met_wachtwoord(("Lien", "5"))
        self.speel([*self.tot_de_vraag(), F12, "4", *"raar", F2, OK], opslag=o)
        vraag = o.opmerkingen()[0]["context"]["vraag"]
        scherm, _ = self.speel([OK, "3", *WW, OK, "6", ESC, ESC], opslag=o)
        self.assertTrue(any(staat_in(b, "Opmerkingen (1)") for b in scherm.beelden))
        self.assertTrue(any(staat_in(b, "Bij de vraag: " + vraag[:30]) for b in scherm.beelden))
        self.assertTrue(any(staat_in(b, "Er klopt iets niet: raar") for b in scherm.beelden))
        self.assertTrue(any(staat_in(b, "Zo rekent het programma:") for b in scherm.beelden))


if __name__ == "__main__":
    unittest.main()
