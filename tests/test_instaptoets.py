"""De instaptoets (kern/instaptoets.py, terminal/schermen/instaptoets.py).

De regels die dit bewaakt: juist = een jaar hoger, fout = een jaar lager, binnen de grenzen; per domein een staat
zonder score; Nee = nooit meer gevraagd, Later of Esc = de volgende keer opnieuw; wat het kind al deed, blijft bewaard
ook als het halverwege stopt; Voor jou gebruikt de uitslag zolang er te weinig gewone antwoorden zijn.
"""

import curses
import random
import unittest
from unittest import mock

from leeravontuur.kern import foutlog, leerjaren
from leeravontuur.kern import instaptoets as IT
from leeravontuur.kern import voor_jou as VJ

from tests.test_ouder import OuderBasis
from tests.test_schermen import ESC, OK


class TestKern(unittest.TestCase):
    def test_volgend_jaar(self):
        self.assertEqual(IT.volgend_jaar("5", True), "6")
        self.assertEqual(IT.volgend_jaar("5", False), "4")
        eerste, laatste = leerjaren.LEERJAREN[0], leerjaren.LEERJAREN[-1]
        self.assertEqual(IT.volgend_jaar(eerste, False), eerste)
        self.assertEqual(IT.volgend_jaar(laatste, True), laatste)
        self.assertEqual(IT.volgend_jaar("onzin", True), "6")

    def test_staat(self):
        self.assertIsNone(IT.staat([]))
        self.assertEqual(IT.staat([True, True, True]), VJ.STAAT_BEHEERST)
        self.assertEqual(IT.staat([True, False, True]), VJ.STAAT_BIJNA)
        self.assertEqual(IT.staat([False, False, True]), VJ.OEFENEN)
        self.assertEqual(IT.staat([False]), VJ.OEFENEN)

    def test_toets_past_zich_aan(self):
        t = IT.Toets([("a", "A", ["a1"]), ("b", "B", ["b1"]), ("c", "C", [])], "5", random.Random(1))
        self.assertEqual(len(t), 2 * IT.VRAGEN)              # een domein zonder vaardigheden valt weg
        self.assertEqual(t.stap(0), ("a", "a1", "5"))
        t.antwoord("a", True)
        self.assertEqual(t.stap(1)[2], "6")
        t.antwoord("a", False)
        self.assertEqual(t.stap(2)[2], "5")
        t.antwoord("a", True)
        self.assertEqual(t.uitslag(), {"a": VJ.STAAT_BIJNA})

    def test_bewaren(self):
        uit = IT.bewaar({"x": {"staat": "oefenen", "dag": "2026-01-01"}}, {"a": "beheerst"}, "2026-12-21")
        self.assertEqual(uit["a"], {"staat": "beheerst", "dag": "2026-12-21"})
        self.assertIn("x", uit)

    def test_voor_jou_gebruikt_de_instaptoets(self):
        themas = [("a", "Getallen", ["a1"])]
        d = VJ.domeinen(themas, {}, [], {"a": {"staat": "oefenen"}})[0]
        self.assertEqual(d.staat, VJ.OEFENEN)
        self.assertEqual([x.label for x in VJ.voorstellen([d])], ["Getallen"])
        tekst = "\n".join(t for t, _ in VJ.rapport_regels([d], "Lien"))
        self.assertIn("oefenen (instaptoets)", tekst)
        # genoeg gewone antwoorden: die winnen
        d2 = VJ.domeinen(themas, {"a1": (10, 10)}, [], {"a": {"staat": "oefenen"}})[0]
        self.assertEqual(d2.staat, VJ.STAAT_BEHEERST)
        # vreemde waarden: niets
        d3 = VJ.domeinen(themas, {}, [], {"a": {"staat": "raar"}, "b": "x"})[0]
        self.assertEqual(d3.staat, VJ.ONBEKEND)


class TestScherm(OuderBasis):
    def kind(self):
        o = self.opslag(("Lien", "5", {"instap_klaar": False}))
        return o, o.kinderen()[0]

    def test_nee_vraagt_het_nooit_meer(self):
        o, k = self.kind()
        scherm, _ = self.speel([OK, OK, "3", ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "wil je een korte instaptoets doen?"))
        self.assertTrue(o.instellingen_van(k.id).instap_klaar)
        scherm, _ = self.speel([OK, OK, ESC], opslag=o)
        self.assertFalse(self.ergens(scherm, "instaptoets doen?"))

    def test_later_vraagt_het_opnieuw(self):
        o, k = self.kind()
        self.speel([OK, OK, "2", ESC], opslag=o)
        self.assertFalse(o.instellingen_van(k.id).instap_klaar)
        scherm, _ = self.speel([OK, OK, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "instaptoets doen?"))

    def test_halverwege_stoppen_bewaart_wat_er_al_is(self):
        from leeravontuur.terminal.schermen import instaptoets as S
        o, k = self.kind()
        een = [("wiskunde.hoofdrekenen", "Hoofdrekenen", ["wiskunde.hoofdrekenen.tafels"])]  # altijd een getal typen
        patch = mock.patch.object(S, "domeinen", lambda app, vak: een)
        patch.start()
        self.addCleanup(patch.stop)
        # Ja, Wiskunde, één antwoord ("0"), dan Esc (← = "Ja, stoppen") en Klaar
        stoppen = [ESC, curses.KEY_LEFT, OK]
        scherm, _ = self.speel([OK, OK, "1", "1", *"0", OK, OK, *stoppen, OK, "4", ESC], opslag=o)  # OK = de uitslag
        self.assertTrue(self.ergens(scherm, "Instaptoets › Wiskunde"))
        inst = o.instellingen_van(k.id)
        self.assertEqual(len(inst.instap), 1)
        self.assertIn(next(iter(inst.instap.values()))["staat"], (VJ.OEFENEN, VJ.STAAT_BEHEERST))
        self.assertTrue(inst.instap_klaar)
        # de antwoorden zijn gewoon bewaard (modus instap)
        self.assertTrue(o.telling_per_vaardigheid(k.id, "2000-01-01"))

    def test_broodkruimel_voor_het_menu_sluit_het_programma_niet(self):
        """Een klik op de broodkruimel vóór het hoofdmenu ging niet terug maar sloot het programma (1.0.8)."""
        kruimel = ("klik_op", ("kruimel", 0))
        for toetsen in ([], ["1"]):                 # bij de vraag, en bij "Welk vak?"
            o, _ = self.kind()
            scherm, _ = self.speel([OK, OK, *toetsen, kruimel, ESC], opslag=o)
            self.assertTrue(self.ergens(scherm, "Wat wil je doen?"))
            o.verwijder_kind(o.kinderen()[0].id)
        o = self.opslag(("Lien", "5", {"moeilijk_klaar": False, "instap_klaar": False}))
        scherm, _ = self.speel([OK, OK, kruimel, ESC], opslag=o)   # bij "Wat vind je moeilijk?"
        self.assertTrue(self.ergens(scherm, "Wat wil je doen?"))
        self.assertFalse(o.instellingen_van(o.kinderen()[0].id).moeilijk_klaar)  # de volgende keer opnieuw

    def test_broodkruimel_in_de_toets_bewaart_wat_er_al_is(self):
        from leeravontuur.terminal.schermen import instaptoets as S
        een = [("wiskunde.hoofdrekenen", "Hoofdrekenen", ["wiskunde.hoofdrekenen.tafels"])]
        for niveau, daarna in ((0, "Wat wil je doen?"), (1, "Welk vak?")):
            o, k = self.kind()
            with mock.patch.object(S, "domeinen", lambda app, vak: een):
                scherm, _ = self.speel([OK, OK, "1", "1", *"0", OK, OK, ("klik_op", ("kruimel", niveau)),
                                        curses.KEY_LEFT, OK], opslag=o)
            laatste = max(i for i, b in enumerate(scherm.beelden) if "Wil je stoppen" in b)
            self.assertIn(daarna, scherm.beelden[laatste + 1])
            self.assertEqual(len(o.instellingen_van(k.id).instap), 1)
            o.verwijder_kind(k.id)

    def test_een_fout_voor_het_menu_geeft_oeps(self):
        from leeravontuur.terminal import app as A
        o, _ = self.kind()
        with mock.patch.object(A, "instap_aanbieden", side_effect=RuntimeError("expres")), mock.patch.object(foutlog, "streng", False):
            scherm, _ = self.speel([OK, OK, OK, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Oei, er ging iets mis"))
        self.assertTrue(self.ergens(scherm, "Wat wil je doen?"))


if __name__ == "__main__":
    unittest.main()
