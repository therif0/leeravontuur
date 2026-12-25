"""Schermtests voor het ouderdeel, de pincode en de timer."""

import curses
import os
from datetime import datetime
import tempfile
from pathlib import Path

from leeravontuur import NAAM
from leeravontuur.kern import klok, stopslot, wachtwoord
from leeravontuur.terminal.app import App
from leeravontuur.terminal.nepscherm import NepScherm, ToetsenOp
from leeravontuur.terminal.schermen import ouder
try:
    from .test_schermen import ESC, HOOFDMENU, OK, Basis, hm, naar
except ImportError:  # ook zo te starten: python -m unittest discover -s tests
    from test_schermen import ESC, HOOFDMENU, OK, Basis, hm, naar

WW = "geheim1"
ZELF = [OK, "3", *WW, OK, "1", "1", "6"]  # Ouders › Rapporten › Test › Zelf kiezen


class OuderBasis(Basis):
    def setUp(self):
        super().setUp()
        self.oude_iteraties = wachtwoord.ITERATIES
        wachtwoord.ITERATIES = 1000  # tests snel houden
        self.docs = tempfile.TemporaryDirectory()
        os.environ["LEERAVONTUUR_DOCUMENTEN"] = self.docs.name

    def tearDown(self):
        wachtwoord.ITERATIES = self.oude_iteraties
        os.environ.pop("LEERAVONTUUR_DOCUMENTEN", None)
        self.docs.cleanup()
        super().tearDown()

    def met_wachtwoord(self, *kinderen):
        o = self.opslag(*kinderen)
        o.zet_ouder_wachtwoord(wachtwoord.maak(WW))
        return o


class TestToegang(OuderBasis):
    def test_eerste_keer_wachtwoord_kiezen(self):
        o = self.opslag(("Test", "5"))
        # Wie ben jij?: 1 Test, 2 Nieuw kind, 3 Ouders
        scherm, _ = self.speel([OK, "3", *WW, OK, *WW, OK, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Ouder/leraar"))
        self.assertTrue(wachtwoord.controleer(WW, o.ouder_wachtwoord()))

    def test_verschillende_wachtwoorden(self):
        o = self.opslag(("Test", "5"))
        scherm, _ = self.speel([OK, "3", *WW, OK, *"ander1", OK, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "niet gelijk"))
        self.assertIsNone(o.ouder_wachtwoord())

    def test_drie_keer_fout(self):
        o = self.met_wachtwoord(("Test", "5"))
        fout = [*"fout", OK]
        scherm, _ = self.speel([OK, "3", *fout, *fout, *fout, OK, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Drie keer een verkeerd wachtwoord"))
        self.assertFalse(self.ergens(scherm, "Rapporten"))

    def test_vergrendelen_na_inactiviteit(self):
        o = self.met_wachtwoord(("Test", "5"))
        oud = ouder.SLOT_SECONDEN
        ouder.SLOT_SECONDEN = 1e-9
        try:
            scherm, _ = self.speel([OK, "3", *WW, OK, ("wacht",), OK, ESC], opslag=o)
        finally:
            ouder.SLOT_SECONDEN = oud
        self.assertTrue(self.ergens(scherm, "vergrendeld"))

    def test_meteen_ouderdeel_met_argument(self):
        o = self.met_wachtwoord(("Test", "5"))
        scherm = NepScherm([OK, *WW, OK, ESC])
        app = App(scherm, o, kleuren=False)
        app.start(ouder=True)  # komt terug zonder ToetsenOp: na Esc stopt het programma
        self.assertTrue(any("Ouder/leraar" in b for b in scherm.beelden))


class TestRapportenScherm(OuderBasis):
    def test_rapport_export_en_kalender(self):
        o = self.met_wachtwoord(("Test", "5"))
        # eerst als kind 3 vragen vrij oefenen
        self.speel([*naar("wiskunde.meten.massa"), "1", OK, OK, "1", OK, OK, "1", OK, OK, ESC, ESC, ESC, ESC,
                    ESC, ESC], opslag=o)
        toetsen = [OK, "3", *WW, OK, "1", "1", "1", "e", OK, "k", ESC, ESC, ESC, ESC, ESC, ESC]
        scherm, _ = self.speel(toetsen, opslag=o)
        self.assertTrue(self.ergens(scherm, "SAMENVATTING"))
        self.assertTrue(self.ergens(scherm, "Vragen: 3"))
        self.assertTrue(self.ergens(scherm, "Het rapport is opgeslagen"))
        bestanden = sorted(p.suffix for p in Path(self.docs.name).iterdir())
        self.assertEqual(bestanden, [".csv", ".txt"])
        self.assertTrue(self.ergens(scherm, "Gekleurde dagen"))


class TestKinderenBeheren(OuderBasis):
    def beheer(self, o, *toetsen):
        """Ouderdeel → Kinderen → eerste kind, dan de gegeven toetsen."""
        return self.speel([OK, "3", *WW, OK, "3", "1", *toetsen, ESC, ESC, ESC, ESC, ESC], opslag=o)

    def test_leerjaar_wijzigen(self):
        o = self.met_wachtwoord(("Test", "5"))
        # Leerjaar en niveau is de 2de keuze, daarin Leerjaar (alle vakken) de 1ste; "4" = 6de leerjaar
        self.beheer(o, ("klik_op", ("kies", 1)), ("klik_op", ("kies", 0)), "4", ESC)
        self.assertEqual(o.kinderen()[0].leerjaar, "6")

    def test_timer_verbergen(self):
        o = self.met_wachtwoord(("Test", "5"))
        self.beheer(o, ("klik_op", ("kies", 2)), ("klik_op", ("kies", 7)), ESC)
        self.assertFalse(o.instellingen_van(o.kinderen()[0].id).timer_zichtbaar)

    def test_aanpassingen_bij_een_toets(self):
        o = self.met_wachtwoord(("Test", "5"))
        self.beheer(o, ("klik_op", ("kies", 3)), "1", "2", "3", ESC)
        self.assertEqual(o.instellingen_van(o.kinderen()[0].id).aanpassing, {"tijd": 25, "spelfout": True})

    def test_pincode_instellen_en_gebruiken(self):
        o = self.met_wachtwoord(("Test", "5"))
        self.beheer(o, ("klik_op", ("kies", 4)), *"1234", OK, *"1234", OK)
        self.assertTrue(o.pincode(o.kinderen()[0].id))
        scherm, app = self.speel([OK, OK, *"9999", OK, *"1234", OK, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Typ je pincode"))
        self.assertTrue(self.ergens(scherm, "Niet juist"))
        self.assertEqual(app.kind.naam, "Test")

    def test_wissen_vraagt_de_naam(self):
        o = self.met_wachtwoord(("Test", "5"), ("Ander", "4"))
        # Wie ben jij?: 1 Ander, 2 Test, 3 Nieuw kind, 4 Ouders; wissen is de 10de keuze
        self.speel([OK, "4", *WW, OK, "3", "1", ("klik_op", ("kies", 9)), *"Fout", OK, OK, ("klik_op", ("kies", 9)),
                    *"Ander", OK, OK, ESC, ESC, ESC, ESC], opslag=o)
        self.assertEqual([k.naam for k in o.kinderen()], ["Test"])

    def test_export_alles(self):
        o = self.met_wachtwoord(("Test", "5"))
        self.beheer(o, ("klik_op", ("kies", 8)), OK)
        self.assertEqual(sorted(p.suffix for p in Path(self.docs.name).iterdir()), [".csv", ".json", ".txt"])


class TestWeergave(OuderBasis):
    """Ouders › Kinderen › kind › Weergave (de 3de keuze): de instellingen die vroeger in Opties stonden.
    In de lijst: 0 Eenvoudige tekens, 1 Muis, 2 Typrichting, 3 Avatar, 4 Animaties, 5 Klokvenster, 6 Plaatswaarden,
    7 Timer, 8 Leerstof
    ("Nieuwe schermen" is weg sinds 0.39.0: altijd de nieuwe schermen)."""

    def weergave(self, o, *klikken, start=(OK, "3"), voorrang=None):
        toetsen = [*start, *WW, OK, "3", "1", ("klik_op", ("kies", 2)), *[("klik_op", ("kies", i)) for i in klikken],
                   ESC, ESC, ESC, ESC, ESC, ESC]
        return self.speel(toetsen, opslag=o, voorrang=voorrang)

    def test_avatar_en_animaties_uitzetten(self):
        o = self.met_wachtwoord(("Test", "5"))
        scherm, _ = self.weergave(o, 3, 4)
        inst = o.instellingen_van(o.kinderen()[0].id)
        self.assertEqual((inst.avatar, inst.animaties), (False, False))
        self.assertTrue(self.ergens(scherm, "Weergave voor Test"))
        self.assertTrue(self.ergens(scherm, "Klok in een eigen venster"))

    def test_plaatswaarden_aanzetten(self):
        """#18: de ouder zet de plaatswaarden bij cijferen aan (standaard uit)."""
        o = self.met_wachtwoord(("Test", "5"))
        self.assertFalse(o.instellingen_van(o.kinderen()[0].id).plaatswaarden)
        scherm, _ = self.weergave(o, 6)
        self.assertTrue(o.instellingen_van(o.kinderen()[0].id).plaatswaarden)
        self.assertTrue(self.ergens(scherm, "Plaatswaarden bij cijferen"))
        self.assertTrue(self.ergens(scherm, "aan (E T H … boven de kolommen)"))

    def test_leerstof_altijd_open(self):
        o = self.met_wachtwoord(("Test", "5"))
        self.assertFalse(o.instellingen_van(o.kinderen()[0].id).leerstof_open)
        scherm, _ = self.weergave(o, 8)
        self.assertTrue(o.instellingen_van(o.kinderen()[0].id).leerstof_open)
        self.assertTrue(self.ergens(scherm, "gaat stap voor stap dicht als het goed gaat"))
        self.assertTrue(self.ergens(scherm, "altijd helemaal open"))

    def test_alleen_voor_dat_kind(self):
        o = self.met_wachtwoord(("Ander", "4"), ("Test", "5"))
        self.weergave(o, 1, 2, 5, start=(OK, "4"))  # Wie ben jij?: 1 Ander, 2 Test, 3 Nieuw kind, 4 Ouders
        ander, test = (o.instellingen_van(k.id) for k in o.kinderen())
        self.assertEqual((ander.muis, ander.typrichting, ander.klokvenster), (False, -1, False))
        self.assertEqual((test.muis, test.typrichting, test.klokvenster), (True, 1, True))

    def test_startargument_wordt_niet_bewaard(self):
        """Gestart met --contrast; in Weergave de muis uitzetten: de muis wordt bewaard, het contrast niet."""
        o = self.met_wachtwoord(("Test", "5"))
        scherm, app = self.weergave(o, 1, voorrang={"thema": "contrast"})
        bewaard = o.instellingen_van(o.kinderen()[0].id)
        self.assertEqual(bewaard.thema, "standaard")
        self.assertFalse(bewaard.muis)
        self.assertEqual(app.inst.thema, "contrast")

    def test_ascii_startargument_blijft_voorgaan(self):
        """Met --ascii gestart, het actieve kind krijgt in Weergave 'Eenvoudige tekens uit': het scherm blijft ASCII."""
        o = self.met_wachtwoord(("Test", "5"))
        scherm, app = self.weergave(o, 0, 0, start=(OK, OK, hm("Stoppen"), OK, "3"), voorrang={"ascii": True})
        self.assertIs(o.instellingen_van(app.kind.id).ascii, False)
        self.assertTrue(app.inst.ascii)
        for beeld in scherm.beelden:
            self.assertTrue(all(ord(c) < 128 for c in beeld), beeld)


class TestTimer(OuderBasis):
    def vrije_vraag(self, zichtbaar):
        o = self.opslag(("Test", "5", {"timer_zichtbaar": zichtbaar}))
        scherm, _ = self.speel([*naar("wiskunde.meten.massa"), "1", OK, ESC, ESC, ESC, ESC, ESC, ESC],
                               opslag=o)
        return any(" s)" in b for b in scherm.beelden)

    def test_timer_zichtbaar(self):
        self.assertTrue(self.vrije_vraag(True))

    def test_timer_verborgen(self):
        self.assertFalse(self.vrije_vraag(False))


class TestOpmerkingen(OuderBasis):
    def test_opmerking_bewaren_en_lezen(self):
        from leeravontuur.kern import feedback
        o = self.met_wachtwoord(("Mila", "5"))
        tekst = "De breuken zijn leuk, maar 7/8 vs. 5/6 is moeilijk!"
        scherm, _ = self.speel([OK, OK, curses.KEY_F12, "6", *tekst, curses.KEY_F2, OK, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Bedankt!"))
        lijst = feedback.alle(o)
        self.assertEqual([(m["naam"], m["tekst"]) for m in lijst], [("Mila", tekst)])
        self.assertEqual(lijst[0]["context"]["waar"], NAAM)
        # in het ouderdeel: Wie ben jij? → 3 Ouders, wachtwoord, 6 Opmerkingen
        scherm, _ = self.speel([OK, "3", *WW, OK, "6", ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Opmerkingen (1)"))
        self.assertTrue(self.ergens(scherm, "7/8 vs. 5/6"))

    def test_esc_bewaart_niets_en_stoppen_met_een_cijfer(self):
        from leeravontuur.kern import feedback
        o = self.opslag(("Test", "5"))
        scherm, app = self.speel([OK, OK, curses.KEY_F12, ESC, hm("Stoppen"), ESC, "x"], opslag=o)
        self.assertEqual(feedback.alle(o), [])
        self.assertEqual(hm("Stoppen"), str(len(HOOFDMENU) % 10))  # de laatste keuze
        self.assertEqual(scherm.toetsen, ["x"])  # Stoppen → titelscherm, Esc: gestopt (x niet meer gelezen)


class TestAntwoorden(OuderBasis):
    """#24: Ouders › Antwoorden › kind: elke vraag met het antwoord; Enter = details, H = in de herhaalbak."""

    def met_antwoorden(self):
        from leeravontuur.kern.sessie import Sessie
        o = self.met_wachtwoord(("Test", "5"))
        kind = o.kinderen()[0]
        with Sessie(o, kind.id, "reeks", "wiskunde.hoofdrekenen.tafels", "5") as ses:
            for i, (gegeven, juist) in enumerate([("56", True), ("54", False)]):
                ses.vraag_getoond()
                ses.antwoord(f"wiskunde.hoofdrekenen.tafels:t7:{i}", "7 × 8 = ?", gegeven, juist,
                             None if juist else "tafel_te_weinig", verwacht="56")
        return o, kind

    def test_lijst_details_en_herhaalbak(self):
        o, kind = self.met_antwoorden()
        scherm, _ = self.speel([OK, "3", *WW, OK, "2", "1", "h", OK, "h", ESC, ESC, ESC, ESC, ESC], opslag=o)
        lijst = next(b for b in scherm.beelden if "Laatste antwoorden van Test" in b)
        self.assertIn("✘  Maal- en deeltafels · 7 × 8 = 54  (juist: 56)", lijst)
        self.assertIn("✔  Maal- en deeltafels · 7 × 8 = 56", lijst)
        self.assertTrue(self.ergens(scherm, "✔ Deze vraag komt morgen terug bij Herhalen (met nieuwe getallen)."))
        details = next(b for b in scherm.beelden if "Vraag:     7 × 8 = ?" in b)
        self.assertIn("✘  (juist: 56)", details)
        self.assertIn("In de herhaalbak: ja", details)
        self.assertTrue(self.ergens(scherm, "Deze soort vraag staat al in de herhaalbak."))
        self.assertEqual([i["vaardigheid"] for i in o.herhaalbak(kind.id)], ["wiskunde.hoofdrekenen.tafels"])

    def test_punten_tonen_de_vraag(self):
        o, _ = self.met_antwoorden()
        scherm, _ = self.speel([OK, "3", *WW, OK, "4", "1", ESC, ESC, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "juist antwoord · 7 × 8 = 56"))

    def test_zonder_antwoorden(self):
        o = self.met_wachtwoord(("Test", "5"))
        scherm, _ = self.speel([OK, "3", *WW, OK, "2", "1", "h", OK, ESC, ESC, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Nog geen antwoorden."))


class TestStoppenOpSlot(OuderBasis):
    """Het slot op Stoppen (0.23.2): de ouderpin en "Stoppen op slot" per kind (kern/stopslot.py)."""

    def test_geen_slot_zonder_ouderpin(self):
        o = self.met_wachtwoord(("Test", "5", {"stoppen_slot": True}))
        kind = o.kinderen()[0]
        self.assertFalse(stopslot.heeft_slot(o, kind.id))  # anders zit iemand vast
        self.assertIsNone(stopslot.vergrendeld_kind(o))
        stopslot.zet_pin(o, "4321")
        self.assertTrue(stopslot.heeft_slot(o, kind.id))
        self.assertEqual(stopslot.vergrendeld_kind(o).id, kind.id)
        self.assertTrue(stopslot.pin_ok(o, "4321"))
        self.assertFalse(stopslot.pin_ok(o, "1234"))
        self.assertFalse(stopslot.pin_ok(o, ""))

    def test_het_laatst_gekozen_kind_met_slot(self):
        o = self.met_wachtwoord(("Ander", "4", {"stoppen_slot": True}), ("Test", "5", {"stoppen_slot": True}),
                                ("Vrij", "5"))
        stopslot.zet_pin(o, "4321")
        ander, test, vrij = o.kinderen()
        o.zet_algemeen("laatste_kind", test.id)
        self.assertEqual(stopslot.vergrendeld_kind(o).id, test.id)
        o.zet_algemeen("laatste_kind", vrij.id)  # het laatste kind heeft geen slot: het eerste met een slot
        self.assertEqual(stopslot.vergrendeld_kind(o).id, ander.id)
        stopslot.zet_alle_sloten_af(o)
        self.assertIsNone(stopslot.vergrendeld_kind(o))

    def als_ouder(self, o, *toetsen):
        """Starten met --ouder (titelscherm, dan meteen het wachtwoord)."""
        scherm = NepScherm(list(toetsen))
        try:
            App(scherm, o, kleuren=False).start(ouder=True)
        except (ToetsenOp, SystemExit):
            pass
        return scherm

    def test_aanzetten_vraagt_eerst_een_ouderpin(self):
        o = self.met_wachtwoord(("Test", "5"))
        # Kinderen › Test › "Stoppen op slot" (rij 4 + 5) → uitleg (Enter) → de pin twee keer
        scherm, _ = self.beheer_slot(o, ("klik_op", ("kies", 5)), OK, *"4321", OK, *"4321", OK)
        kind = o.kinderen()[0]
        self.assertTrue(stopslot.pin_ok(o, "4321"))
        self.assertTrue(stopslot.heeft_slot(o, kind.id))
        self.assertTrue(self.ergens(scherm, "kies je eerst een pin voor ouder/leraar"))
        self.assertTrue(self.ergens(scherm, f"opent {NAAM} meteen bij Test"))
        self.assertTrue(self.ergens(scherm, "ja: start meteen bij dit kind"))
        # in de lijst van de kinderen staat "op slot" (met een slot start het bij het kind: de ouder via --ouder)
        scherm = self.als_ouder(o, OK, *WW, OK, "3", ESC, ESC, ESC)
        self.assertTrue(self.ergens(scherm, "5de leerjaar · op slot"))

    def test_zonder_pin_verandert_er_niets(self):
        o = self.met_wachtwoord(("Test", "5"))
        scherm, _ = self.beheer_slot(o, ("klik_op", ("kies", 5)), OK, ESC)
        self.assertIsNone(o.ouder_pin())
        self.assertFalse(o.instellingen_van(o.kinderen()[0].id).stoppen_slot)
        self.assertTrue(self.ergens(scherm, "Er is niets veranderd: er is geen pin voor ouder/leraar."))

    def test_uitzetten_en_pin_weghalen(self):
        o = self.met_wachtwoord(("Test", "5"), ("Ander", "4"))
        stopslot.zet_pin(o, "4321")
        for k in o.kinderen():
            stopslot.zet_slot(o, k.id, True)
        ander, test = o.kinderen()
        # Kinderen › Ander › Stoppen op slot: uit
        self.als_ouder(o, OK, *WW, OK, "3", "1", ("klik_op", ("kies", 5)), ESC, ESC, ESC, ESC)
        self.assertFalse(stopslot.heeft_slot(o, ander.id))
        self.assertTrue(stopslot.heeft_slot(o, test.id))
        # Wachtwoord en ouderpin › Ouderpin weghalen: ook elk slot af
        scherm = self.als_ouder(o, OK, *WW, OK, "5", "3", OK, ESC, ESC, ESC)
        self.assertIsNone(o.ouder_pin())
        self.assertFalse(o.instellingen_van(test.id).stoppen_slot)
        self.assertTrue(self.ergens(scherm, "Geen enkel kind staat nog op slot"))

    def test_ouderpin_kiezen_en_wijzigen(self):
        o = self.met_wachtwoord(("Test", "5"))
        scherm, _ = self.speel([OK, "3", *WW, OK, "5", "2", *"12", OK, *"1111", OK, *"2222", OK,
                                *"1111", OK, *"1111", OK, OK, ESC, ESC, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "precies 4 cijfers"))
        self.assertTrue(self.ergens(scherm, "niet gelijk"))
        self.assertTrue(stopslot.pin_ok(o, "1111"))

    def beheer_slot(self, o, *toetsen):
        """Ouderdeel → Kinderen → het eerste kind, dan de gegeven toetsen."""
        return self.speel([OK, "3", *WW, OK, "3", "1", *toetsen, ESC, ESC, ESC, ESC, ESC], opslag=o)




class TestWachtwoordEnDatum(OuderBasis):
    """E3 (0.43.3): Ouderdeel › Wachtwoord wijzigen; een zelfgekozen periode (0.45.0: patroon en kalender)."""

    def setUp(self):
        super().setUp()
        klok.zet(datetime(2026, 12, 8, 12, 0).astimezone())  # vandaag = 8/12/2026 (een dinsdag)
        self.addCleanup(klok.zet, None)

    def test_wachtwoord_wijzigen(self):
        o = self.met_wachtwoord(("Test", "5"))
        # eerst een fout huidig wachtwoord: niets veranderd; dan het juiste en twee keer het nieuwe
        scherm, _ = self.speel([OK, "3", *WW, OK, "5", "1", *"fout99", OK, OK,
                                "1", *WW, OK, *"nieuw22", OK, *"nieuw22", OK, OK, ESC, ESC, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Dat was niet het huidige wachtwoord. Er is niets veranderd."))
        self.assertTrue(self.ergens(scherm, "✔ Het nieuwe wachtwoord is bewaard."))
        self.assertTrue(wachtwoord.controleer("nieuw22", o.ouder_wachtwoord()))
        self.assertFalse(wachtwoord.controleer(WW, o.ouder_wachtwoord()))

    def test_zelf_een_periode_kiezen(self):
        """0.45.0 (#105): het vak ../../.... (alleen cijfers, de / staan er al), een onmogelijke datum, dan Tot en met
        (al ingevuld met vandaag)."""
        o = self.met_wachtwoord(("Test", "5"))
        scherm, _ = self.speel([*ZELF, *"31022026", OK, *"0a1/10-2026", OK, OK, ESC, ESC, ESC, ESC, ESC, ESC],
                               opslag=o)
        self.assertTrue(self.ergens(scherm, "../../...."))
        self.assertTrue(self.ergens(scherm, "✘ Dat is geen geldige datum."))
        self.assertTrue(self.ergens(scherm, "01/10/2026"))
        self.assertTrue(self.ergens(scherm, "08/12/2026"))  # Tot en met: vandaag staat er al
        self.assertTrue(self.ergens(scherm, "Periode: 01/10/2026 – 08/12/2026"))
        self.assertTrue(self.ergens(scherm, "(zelf gekozen)"))

    def test_kiezen_in_de_kalender(self):
        """Pijltjes, PgUp en een klik op een dag; de gekozen dag tussen haakjes; Enter zonder datum zegt het."""
        o = self.met_wachtwoord(("Test", "5"))
        scherm, _ = self.speel([*ZELF, OK, curses.KEY_RIGHT, curses.KEY_UP, curses.KEY_PPAGE, OK,
                                curses.KEY_PPAGE, ("klik_op", ("dag", 20)), OK, ESC, ESC, ESC, ESC, ESC, ESC],
                               opslag=o)
        self.assertTrue(self.ergens(scherm, "✘ Typ een datum of kies een dag."))
        self.assertTrue(self.ergens(scherm, "[ 2]"))  # 8/12 → 9/12 → 2/12, gekozen
        self.assertTrue(self.ergens(scherm, "November 2026"))
        self.assertTrue(self.ergens(scherm, "Periode: 02/11/2026 – 20/11/2026"))

    def test_geoefende_dagen_esc_en_ascii(self):
        o = self.met_wachtwoord(("Test", "5"))
        scherm, _ = self.speel([*ZELF, ESC, ESC, ESC, ESC, ESC, ESC], opslag=o, voorrang={"ascii": True})
        beeld = next(b for b in scherm.beelden if "../../...." in b)
        self.assertIn("Gekleurde dagen: er werd geoefend.", beeld)
        self.assertTrue(all(ord(c) < 128 for c in beeld), beeld)
        self.assertTrue(self.ergens(scherm, "Welke periode?"))  # Esc = terug naar de periodes

    def test_willekeurige_toetsen_nooit_een_crash(self):
        import random
        rnd = random.Random(5)
        o = self.met_wachtwoord(("Test", "5"))
        keuze = [*"0123456789a/", OK, curses.KEY_BACKSPACE, curses.KEY_LEFT, curses.KEY_RIGHT, curses.KEY_UP,
                 curses.KEY_DOWN, curses.KEY_PPAGE, curses.KEY_NPAGE, ("klik", 9, 15), ("grootte", 40, 120)]
        for _ in range(10):
            self.speel([*ZELF, *(rnd.choice(keuze) for _ in range(60))], opslag=o)
