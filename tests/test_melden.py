"""F12 overal: een opmerking met context (kern/feedback.py, Opslag.opmerkingen, Scherm._melden, App.melden).

De regels die dit bewaakt: een melding weet waar het kind was (het scherm, en in een oefening het onderwerp en de
vraag); wegklikken bewaart niets en de oefening loopt gewoon verder; een melding laat het programma nooit stoppen.
"""

import curses
import unittest

from leeravontuur.kern import feedback
from leeravontuur.kern.opslag import MIGRATIES, Opslag

from tests.test_ouder import WW, OuderBasis
from tests.test_schermen import OK, hm, staat_in

ESC = "\x1b"
F12 = curses.KEY_F12


class TestKern(unittest.TestCase):
    def setUp(self):
        self.o = Opslag()

    def test_context_kort_en_zonder_lege_regels(self):
        c = feedback.context(["Leeravontuur", "", "Breuken"], ["a" * 200, "b", "", ""], {"vraag": "1/2", "x": ""},
                             (24, 80))
        self.assertEqual(c["waar"], "Leeravontuur › Breuken")
        self.assertEqual(c["scherm"], ["a" * feedback.MAX_BREEDTE, "b"])
        self.assertEqual(c["vraag"], "1/2")
        self.assertNotIn("x", c)
        self.assertEqual(c["venster"], "80×24")

    def test_bewaren_en_lezen(self):
        kind = self.o.nieuw_kind("Lien", "5")
        self.assertTrue(feedback.bewaar_melding(self.o, "  het  werkt\nniet ", {"waar": "x"}, kind.id, "Lien"))
        m = self.o.opmerkingen()[0]
        self.assertEqual((m["tekst"], m["naam"], m["bron"], m["status"], m["context"]),
                         ("het werkt niet", "Lien", "kind", "nieuw", {"waar": "x"}))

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
        scherm, _ = self.speel([*self.tot_de_vraag(), F12, *"de som klopt niet", OK, OK], opslag=o)
        self.assertTrue(any(staat_in(b, "Wat loopt er mis") for b in scherm.beelden))
        self.assertTrue(any(staat_in(b, "Bedankt! Je melding is bewaard.") for b in scherm.beelden))
        m = o.opmerkingen()[0]
        c = m["context"]
        self.assertEqual((m["tekst"], m["naam"], m["bron"]), ("de som klopt niet", "Lien", "kind"))
        self.assertTrue(c["onderwerp"].startswith("wiskunde.hoofdrekenen"))
        self.assertTrue(c["vraag"])
        self.assertIn("Hoofdrekenen", c["waar"])
        self.assertTrue(any(c["vraag"].split("=")[0].strip()[:10] in r for r in c["scherm"]))
        # daarna staat de vraag er weer (na het bedankje komt de oefening terug, niet het menu)
        self.assertTrue(self.na(scherm, "Bedankt!", "Vraag 1 van 10"))

    def test_esc_bewaart_niets_en_de_vraag_loopt_verder(self):
        o = self.opslag(("Lien", "5"))
        scherm, _ = self.speel([*self.tot_de_vraag(), F12, *"toch niet", ESC], opslag=o)
        self.assertEqual(o.opmerkingen(), [])
        self.assertTrue(self.na(scherm, "Wat loopt er mis", "Vraag 1 van 10"))

    def test_f12_in_het_hoofdmenu(self):
        o = self.opslag(("Lien", "5"))
        self.speel([OK, OK, F12, *"leuk!", OK, OK], opslag=o)
        c = o.opmerkingen()[0]["context"]
        self.assertEqual(c["waar"], "Leeravontuur")
        self.assertNotIn("vraag", c)

    def test_f12_in_het_berichtvak_doet_niets(self):
        o = self.opslag(("Lien", "5"))
        self.speel([OK, OK, F12, F12, *"een", OK, OK], opslag=o)
        self.assertEqual([m["tekst"] for m in o.opmerkingen()], ["een"])

    def test_bij_ouder_leraar_zichtbaar_met_de_vraag(self):
        o = self.met_wachtwoord(("Lien", "5"))
        self.speel([*self.tot_de_vraag(), F12, *"raar", OK, OK], opslag=o)
        vraag = o.opmerkingen()[0]["context"]["vraag"]
        scherm, _ = self.speel([OK, "3", *WW, OK, "6", ESC, ESC], opslag=o)
        self.assertTrue(any(staat_in(b, "Opmerkingen (1)") for b in scherm.beelden))
        self.assertTrue(any(staat_in(b, "Bij de vraag: " + vraag[:30]) for b in scherm.beelden))


if __name__ == "__main__":
    unittest.main()
