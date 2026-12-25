"""Schermtests zonder echte terminal: toetsen, muisklikken en het scrollwiel via NepScherm."""

import curses
import os
import tempfile
import unittest
from unittest import mock


from leeravontuur import NAAM
from leeravontuur.kern import lopend
from leeravontuur.kern.instellingen import Instellingen
from leeravontuur.kern.opslag import Opslag
from leeravontuur.terminal import curriculum as CU
from leeravontuur.terminal.app import App
from leeravontuur.terminal.nepscherm import NepKlokvenster, NepScherm, ToetsenOp
from leeravontuur.terminal.scherm import Scherm
try:
    from .hulp import plek, staat_in
except ImportError:  # ook zo te starten: python -m unittest discover -s tests
    from hulp import plek, staat_in

ESC = "\x1b"
OK = "\n"
F1 = curses.KEY_F1  # de hulp-toets (tip, hulp, spiekbrief); ? typt gewoon een vraagteken (0.21.7)

# keuzes in het hoofdmenu (als toets), in groepen (1.2.0): OEFENEN · VAKKEN · JIJ · Stoppen
HOOFDMENU = ["▶ Verder", "★ Voor jou", "Herhalen", *[v.label for v in CU.VAKKEN], *[label for label, _ in CU.BINNENKORT],
             "Leerstof", "Mijn avatar", "Winkel", "Stoppen"]
# de rijen op het scherm (met de kopjes OEFENEN, VAKKEN, JIJ en de lege regels ertussen)


def hm(keuze):
    """De toets voor een keuze in het hoofdmenu (de 10de keuze heeft toets 0)."""
    return str((HOOFDMENU.index(keuze) + 1) % 10)


def hm_klik(keuze):
    """Een muisklik op een keuze in het hoofdmenu (op de zone van die keuze, niet op een vaste rij)."""
    return ("klik_op", ("kies", HOOFDMENU.index(keuze)))


def menu_onderwerp(o):
    """Het onderwerp in het leerplan: een menu-id, of een onderwerp uit de kern (gevonden via opslag)."""
    return CU.zoek(o) if isinstance(o, str) else CU.van_opslag(o.id)[0]


def naar(o, toets="v", niveau=OK, start=(OK, OK)):
    """Van het startscherm tot de oefening: Vak › Domein › Onderwerp + toets (v vrij, Enter reeks …),
    dan Normaal in "Hoe moeilijk?" (niveau=None: geen niveaukeuze, bv. snelrekenen of zelf kiezen)."""
    m = menu_onderwerp(o)
    d = CU.domein_van(m)
    v = CU.vak_van(d)
    i = d.onderwerpen.index(m)
    keuze = [str((i + 1) % 10)] if toets == "Enter" else [*[curses.KEY_DOWN] * i, toets]
    return [*start, hm(v.label), str((v.domeinen.index(d) + 1) % 10), *keuze, *([niveau] if niveau else [])]


def na_het_kader(scherm):
    """Het eerste beeld na het (laatste) kader "Wil je stoppen?" (#33)."""
    i = max(i for i, b in enumerate(scherm.beelden) if "Wil je stoppen" in b)
    return next(b for b in scherm.beelden[i + 1:] if "Wil je stoppen" not in b)


def naar_spiekbrief(domein, nr=1):
    """Hoofdmenu › Leerstof › domein (label): heeft het domein één spiekbrief, dan staat die meteen open;
    anders de nr-de (#20: "Welk vak?" valt weg zolang er één vak is). Lessen (Kijk en Probeer) staan boven de bladen."""
    v = CU.VAKKEN[0]
    d = next(x for x in v.domeinen if x.label == domein)
    i = [x for x in v.domeinen if any(o.spiek for o in x.onderwerpen)].index(d) + 1
    titels = {o.spiek.titel for o in d.onderwerpen if o.spiek}
    lessen = sum(1 for o in d.onderwerpen if o.les) + len(d.lessen_erbij)
    return [OK, OK, hm("Leerstof"), *leerstof_vak(v), str(i)] + ([str(lessen + nr)] if lessen or len(titels) > 1 else [])


def leerstof_vak(vak):
    """Leerstof vraagt eerst "Welk vak?" als meer vakken spiekbrieven hebben (sinds Taal, 0.25)."""
    vakken = [v for v in CU.VAKKEN if any(o.spiek for d in v.domeinen for o in d.onderwerpen)]
    return [str(vakken.index(vak) + 1)] if len(vakken) > 1 else []


def vaste_vraag(o, vragen):
    """`maak` die om de beurt deze vragen geeft, behalve voor het voorbeeld in de Leerstof (dat vraagt een soort)."""
    echt, rij = o.maak, iter(vragen)
    return lambda *a, **k: echt(*a, **k) if k.get("data") else next(rij)


class Basis(unittest.TestCase):
    vangnet = False  # na 3 eerste fouten vraagt het programma "al geleerd?" (terminal/nog_niet.py); hier uit, zodat een test
    # die met opzet fout antwoordt, over haar eigen onderwerp gaat. tests/test_niet_geleerd.py zet het aan.

    def setUp(self):
        if not self.vangnet:
            stil = mock.patch("leeravontuur.kern.niet_geleerd.is_nieuw_en_fout", return_value=False)
            stil.start()
            self.addCleanup(stil.stop)
        self.tmp = tempfile.TemporaryDirectory()
        self.oud = os.environ.get("LEERAVONTUUR_DATA")
        os.environ["LEERAVONTUUR_DATA"] = self.tmp.name
        self.open = []

    def tearDown(self):
        for o in self.open:
            o.sluit()
        if self.oud is None:
            os.environ.pop("LEERAVONTUUR_DATA", None)
        else:
            os.environ["LEERAVONTUUR_DATA"] = self.oud
        self.tmp.cleanup()

    def opslag(self, *kinderen, onboarding=True):
        """Databank in de tijdelijke map met de gevraagde kinderen: (naam, leerjaar[, {opties}]). Standaard is de eerste
        start al gedaan en kreeg elk kind de vraag "Wat vind je moeilijk?" al (test_onboarding test die zelf);
        onboarding=False = een installatie die ze nog niet deed. Een tweede keer in dezelfde test: dezelfde databank,
        maar zonder de reeksen die nog wachten (hoogstens 5 per kind; wie Verder test, houdt dezelfde opslag)."""
        o = Opslag.open()
        self.open.append(o)
        for kind in o.kinderen():
            for reeks in lopend.open_reeksen(o, kind.id):
                reeks.wis()
        if onboarding:
            o.zet_algemeen("onboarding", "klaar")
        for naam, jaar, *opties in kinderen:
            kind = o.nieuw_kind(naam, jaar, Instellingen(**{"moeilijk_klaar": True, "instap_klaar": True, **(opties[0] if opties else {})}))
            if o.algemeen("laatste_kind") is None:
                o.zet_algemeen("laatste_kind", kind.id)
        return o

    def speel_vast(self, o, maak, toetsen, **opties):
        """Een reeks van onderwerp o waarin elke vraag `maak()` is. Geeft (nepscherm, de laatste antwoorden)."""
        with mock.patch.object(type(o), "maak_met", side_effect=lambda p, rng, data=None: maak()):
            scherm, app = self.speel([*naar(o.id, "Enter", niveau=OK), *toetsen, ESC, ESC, ESC], **opties)
        return scherm, app.opslag.recente_antwoorden(app.kind.id, o.id, 5)

    def speel(self, toetsen, opslag=None, voorrang=None, klokvenster=None, **scherm_opties):
        """Speelt de toetsen af. Geeft (nepscherm, app). Stopt netjes als de toetsen op zijn.
        klokvenster: een NepKlokvenster (anders tekent de terminal de klok, zoals zonder beeldscherm)."""
        scherm = NepScherm(toetsen, **scherm_opties)
        app = App(scherm, opslag or self.opslag(("Test", "5")), voorrang, kleuren=False)
        app.s.klokvenster = klokvenster
        try:
            app.start()
        except (ToetsenOp, SystemExit):  # SystemExit: Esc op het titelscherm sluit het programma
            pass
        return scherm, app

    def ergens(self, scherm, tekst):
        return any(staat_in(b, tekst) for b in scherm.beelden)


class TestStart(Basis):
    def test_eerste_start_maakt_kind(self):
        o = self.opslag(onboarding=False)
        scherm, app = self.speel([OK, ESC, *"Mila", OK, OK, ESC, ESC], opslag=o)  # Esc = de eerste start overslaan
        self.assertTrue(self.ergens(scherm, "Solve It Now"))
        self.assertTrue(self.ergens(scherm, "Hallo Mila!"))
        kinderen = o.kinderen()
        self.assertEqual([(k.naam, k.leerjaar) for k in kinderen], [("Mila", "5")])
        self.assertEqual(o.algemeen("laatste_kind"), kinderen[0].id)

    def test_tweede_start_kiest_laatste_kind(self):
        o = self.opslag(("Amira", "3"), ("Mila", "5"))
        o.zet_algemeen("laatste_kind", next(k.id for k in o.kinderen() if k.naam == "Mila"))
        scherm, app = self.speel([OK, OK, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Wie ben jij?"))
        self.assertEqual(app.kind.naam, "Mila")

    def test_dubbele_naam(self):
        o = self.opslag(("Mila", "5"))
        scherm, _ = self.speel([OK, "2", *"mila", OK, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Er is al iemand die mila heet"))

    def test_wissel_van_kind_met_eigen_instellingen(self):
        """Wisselen gaat via Stoppen → het titelscherm → Wie ben jij? (0.23: geen "Wissel van kind" meer)."""
        o = self.opslag(("Amira", "3", {"thema": "rood-groen"}), ("Mila", "5"))
        scherm, app = self.speel([OK, "1", hm("Stoppen"), OK, "2"], opslag=o)  # Amira, dan Mila
        self.assertTrue(self.ergens(scherm, "Hallo Amira!"))
        self.assertEqual(app.kind.naam, "Mila")
        self.assertEqual(app.inst.thema, "standaard")
        self.assertEqual(app.inst.leerjaar, "5")

    def test_ascii(self):
        scherm, _ = self.speel([OK, OK, ESC], voorrang={"ascii": True})
        for beeld in scherm.beelden:
            self.assertTrue(all(ord(c) < 128 for c in beeld), beeld)

    def test_schermkleuren_kiezen_bewaart_ze(self):
        """Gestart met --contrast; in Mijn avatar › Schermkleuren zelf iets kiezen: dat wordt wel bewaard."""
        o = self.opslag(("Test", "5"))
        scherm, app = self.speel([OK, OK, hm("Mijn avatar"), "L", "2", ESC, ESC], opslag=o,
                                 voorrang={"thema": "contrast"})
        self.assertTrue(self.ergens(scherm, "Welke kleuren wil je op het scherm?"))
        self.assertEqual(o.instellingen_van(app.kind.id).thema, "rood-groen")
        self.assertEqual(app.inst.thema, "rood-groen")
        self.assertNotIn("thema", app.voorrang)


class TestVenster(Basis):
    """Het scherm Venster (0.44.0, werk/afgewerkt/schermgrootte.md): bij het opstarten, alleen onder 120×40. Onder 120×30 kan je
    niet verder (1.4.3, werk/afgewerkt/venstergrootte.md)."""
    TITEL = "Druk op een toets om te beginnen"

    def speel_maat(self, toetsen, h=30, w=120, **opties):
        return self.speel(toetsen, hoogte=h, breedte=w, schermmaat=True, **opties)

    def eerste(self, scherm, tekst):
        return next((i for i, b in enumerate(scherm.beelden) if tekst in b), None)

    def test_onder_de_beste_maat_eerst_venster_dan_titelscherm(self):
        scherm, _ = self.speel_maat([OK])
        self.assertIn(f"{NAAM} › Venster", scherm.beelden[0])
        self.assertIn("Je venster is nu 120 × 30.  Het best is 120 × 40.", scherm.beelden[0])
        self.assertIn("[Enter] toch verder", scherm.beelden[0].splitlines()[-1])
        self.assertNotIn(self.TITEL, scherm.beelden[0])
        self.assertIsNotNone(self.eerste(scherm, self.TITEL))

    def test_per_maat_een_vinkje_of_een_kruisje(self):
        for h, w, tekens in ((24, 80, "✘✘"), (30, 120, "✔✘"), (40, 119, "✘✘")):
            b = self.speel_maat([ESC], h=h, w=w)[0].beelden[0]
            self.assertIn(f"{tekens[0]} 120 × 30   Het minimum.", b)
            self.assertIn(f"{tekens[1]} 120 × 40   Optimale grootte. Beste ervaring.", b)

    def test_groter_slepen_tot_120x40_dan_zo_is_het_goed_en_enter(self):
        scherm, _ = self.speel_maat([("grootte", 32, 120), ("grootte", 40, 120), OK])
        self.assertTrue(any("Je venster is nu 120 × 32." in b for b in scherm.beelden))  # live
        goed = self.eerste(scherm, "✔ Zo is het goed!")
        self.assertIsNotNone(goed)
        self.assertIn("[Enter] verder", scherm.beelden[goed].splitlines()[-1])
        self.assertGreater(self.eerste(scherm, self.TITEL), goed)  # niet vanzelf: pas na Enter

    def test_esc_stopt(self):
        scherm, _ = self.speel_maat([ESC])
        self.assertIsNone(self.eerste(scherm, self.TITEL))

    def test_klikken_op_de_knoppen(self):
        scherm, _ = self.speel_maat([("klik_op", 10)])  # de acties van de knoppen: Enter en Esc
        self.assertIsNotNone(self.eerste(scherm, self.TITEL))
        scherm, _ = self.speel_maat([("klik_op", 27)])
        self.assertIsNone(self.eerste(scherm, self.TITEL))

    def test_op_de_beste_maat_of_groter_geen_venster(self):
        for h, w in ((40, 120), (67, 240)):
            scherm, _ = self.speel_maat([OK, OK, ESC], h=h, w=w)
            self.assertFalse(self.ergens(scherm, "› Venster"))
            self.assertIn(self.TITEL, scherm.beelden[0])

    def test_onder_het_minimum_kan_je_niet_verder_en_dan_vanzelf(self):
        """80×24: geen knop "toch verder", Enter doet niets; op 120×30 gaat het vanzelf verder."""
        scherm, _ = self.speel_maat([OK, OK, ("grootte", 30, 110), OK, ("grootte", 30, 120)], h=24, w=80)
        b = scherm.beelden[0]
        self.assertIn("Je venster is nu 80 × 24.  Het moet minstens 120 × 30 zijn.", b)
        self.assertIn("Ctrl en -", b)
        self.assertNotIn("[Enter]", b)
        self.assertIn("[Esc] stoppen", b)
        titel = self.eerste(scherm, self.TITEL)
        self.assertGreater(titel, self.eerste(scherm, "Je venster is nu 110 × 30."))
        self.assertEqual(titel, len(scherm.beelden) - 1)

    def test_te_klein_tijdens_het_werken_en_terug(self):
        """Het venster wordt kleiner tijdens een oefening: een duidelijke melding, en daarna staat het antwoord er nog."""
        scherm, _ = self.speel([*naar("wiskunde.meten.lengte", "Enter"), "4", "2", ("grootte", 24, 80), OK, "7",
                                ("grootte", 30, 120)])
        klein = self.eerste(scherm, "Het venster is te klein.")
        self.assertIn("Maak het minstens 120 × 30 (nu 80 × 24).", scherm.beelden[klein])
        self.assertIn("Alles is bewaard.", scherm.beelden[klein])
        self.assertRegex(scherm.beelden[klein + 1], r"= +42 ")   # de 7 in het te kleine venster telt niet

    def test_alleen_bij_het_opstarten(self):
        """Stoppen → het titelscherm: daar komt het scherm Venster niet meer."""
        o = self.opslag(("Amira", "3"), ("Mila", "5"))
        scherm, _ = self.speel_maat([OK, OK, "1", hm("Stoppen"), OK, "2"], opslag=o)
        self.assertTrue(self.ergens(scherm, "Hallo Amira!"))
        titel = self.eerste(scherm, self.TITEL)
        self.assertFalse(any("› Venster" in b for b in scherm.beelden[titel:]))

    def test_past_in_een_klein_venster_en_ascii(self):
        scherm, _ = self.speel_maat([ESC], h=24, w=80, voorrang={"ascii": True})
        b = scherm.beelden[0]
        self.assertTrue(all(ord(c) < 128 for c in b), b)
        self.assertIn("120 x 30", b)
        from leeravontuur.kern import schermmaat
        for w, h in ((80, 24), (119, 39), (120, 30), (120, 39), (120, 40)):
            for tekst, _ in schermmaat.regels(w, h) + schermmaat.te_klein(w, h):
                self.assertLessEqual(len(tekst) + 4, 80, tekst)

    def test_willekeurige_toetsen_nooit_een_crash(self):
        import random
        rnd = random.Random(7)
        keuze = [OK, ESC, "a", " ", 9, curses.KEY_DOWN, curses.KEY_UP, ("grootte", 20, 70), ("grootte", 24, 80),
                 ("grootte", 30, 120), ("grootte", 40, 120), ("klik", 5, 5), ("wiel", 1)]
        for _ in range(20):
            self.speel_maat([rnd.choice(keuze) for _ in range(40)])  # ToetsenOp of SystemExit: netjes


class TestReeks(Basis):
    def test_reeks_van_tien_wordt_bewaard(self):
        o = self.opslag(("Test", "5"))
        antwoorden = ["1", OK, OK] * 10
        toetsen = [*naar("wiskunde.meten.lengte", "Enter"), *antwoorden, ESC, ESC, ESC, ESC, ESC]
        scherm, app = self.speel(toetsen, opslag=o)
        self.assertTrue(self.ergens(scherm, "Je score:"))
        self.assertTrue(self.ergens(scherm, f"{NAAM} › Wiskunde › Meten › Lengte (m)"))
        rijen = o.antwoorden(app.kind.id)
        self.assertEqual(len(rijen), 10)
        self.assertTrue(all(r["tijd_ms"] >= 0 and r["modus"] == "reeks" and r["gegeven"] == "1" for r in rijen))
        self.assertTrue(all(r["vaardigheid"] == "wiskunde.eenheden.omzetten" for r in rijen))
        sessies = o.sessies(app.kind.id)
        self.assertEqual(len(sessies), 1)
        self.assertIsNotNone(sessies[0]["einde"])
        self.assertEqual(app.vandaag()[0], 10)
        # na een herstart staat de telling van vandaag er nog
        scherm2, _ = self.speel([OK, OK], opslag=o)
        juist = sum(1 for r in rijen if r["juist"])  # meestal 0, maar soms is "1" echt juist (10 hm = 1 km)
        self.assertTrue(self.ergens(scherm2, f"Vandaag: {juist}/10 juist"))  # in de titelbalk

    def test_zelf_kiezen_met_het_toetsenbord(self):
        # Meten → Maten zelf kiezen (V): met → naar de 5de kolom (volume), m³ en dm³ aanvinken
        toetsen = [*naar("wiskunde.meten.maten_zelf_kiezen", niveau=None), *[curses.KEY_RIGHT] * 4, " ", curses.KEY_DOWN, " ", OK, "3",
                   ESC, ESC, ESC, ESC, ESC, ESC]
        scherm, _ = self.speel(toetsen)
        self.assertTrue(self.ergens(scherm, "[x] m³"))
        self.assertTrue(self.ergens(scherm, "[x] dm³"))
        self.assertTrue(self.ergens(scherm, "dm³  =") or self.ergens(scherm, "m³  ="))

    def test_vrij_oefenen_tip(self):
        o = self.opslag(("Test", "5"))
        toetsen = [*naar("wiskunde.meten.massa"), F1, "5", OK, ESC, ESC, ESC, ESC, ESC]
        scherm, app = self.speel(toetsen, opslag=o)
        self.assertTrue(self.ergens(scherm, "Tip:"))
        rijen = o.antwoorden(app.kind.id)
        self.assertEqual((len(rijen), rijen[0]["hulp"], rijen[0]["modus"]), (1, 1, "vrij"))

    def test_niveau_dat_nog_niet_bestaat(self):
        """#27: Korting en btw bestaat pas vanaf het 6de (Snelheid sinds 0.50 al in het 5de). Voor een kind van het 5de
        staat "Hoe moeilijk?" op Moeilijk (Enter werkt meteen); Makkelijk kiezen zegt waarom het niet gaat en zet de
        keuze op Moeilijk."""
        from leeravontuur.kern.onderwerp import ONDERWERPEN
        snel = ONDERWERPEN["wiskunde.procenten.korting"]
        o = self.opslag(("Test", "5"))
        scherm, app = self.speel([*naar(snel, toets="Enter", niveau=None), OK,
                                  ESC, ESC, ESC, ESC, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "┤ Moeilijk (6de leerjaar) ├"))  # het niveau in de rand van Vraag
        self.assertTrue(self.ergens(scherm, "pas vanaf het 6de leerjaar"))
        scherm, app = self.speel([*naar(snel, toets="Enter", niveau=None), "1", OK,
                                  ESC, ESC, ESC, ESC, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Dit oefen je pas vanaf het 6de leerjaar. Kies Moeilijk."))
        self.assertTrue(self.ergens(scherm, "┤ Moeilijk (6de leerjaar) ├"))

    def test_esc_bij_maten_vraagt_eerst(self):
        """#33: ook bij Maten (vrij en de tabel-oefening)."""
        o = self.opslag(("Test", "5"))
        scherm, app = self.speel([*naar("wiskunde.meten.massa"), ESC, OK, ESC, curses.KEY_LEFT, OK], opslag=o)
        self.assertTrue(self.ergens(scherm, "Wil je stoppen met deze vraag?"))
        self.assertEqual(o.antwoorden(app.kind.id), [])
        scherm, _ = self.speel([*naar("wiskunde.meten.lengte", "h"), "4", ESC, OK])
        self.assertTrue(self.ergens(scherm, "Wil je stoppen met deze vraag?"))
        self.assertNotIn("Wil je stoppen", scherm.beelden[-1])  # Nee: de tabel staat er weer
        # en ook de broodkruimel (#33 opnieuw), vrij en in de tabel
        for stappen in ([*naar("wiskunde.meten.massa"), "5"], [*naar("wiskunde.meten.lengte", "h"), "4"]):
            scherm, app = self.speel([*stappen, ("klik_op", ("kruimel", 1)), OK], opslag=o)
            self.assertTrue(self.ergens(scherm, "Wil je stoppen met deze vraag?"))
            self.assertNotIn("Welk onderwerp?", na_het_kader(scherm))

    def test_f1_is_ook_een_tip(self):
        """#14: F1 geeft een tip (eigen scherm van de maten); ? doet niets meer (0.21.7)."""
        o = self.opslag(("Test", "5"))
        scherm, app = self.speel([*naar("wiskunde.meten.massa"), curses.KEY_F1, "5", OK, ESC, ESC, ESC, ESC, ESC],
                                 opslag=o)
        self.assertTrue(self.ergens(scherm, "Tip:"))
        self.assertTrue(self.ergens(scherm, "[F1] tip"))
        self.assertEqual(o.antwoorden(app.kind.id)[0]["hulp"], 1)


class TestMuis(Basis):
    def test_tabel_klikken_en_komma(self):
        toetsen = [*naar("wiskunde.meten.lengte", "h"),  # het vakje van m (4de kolom), dan de rand erachter = komma
                   ("klik_op", ("cel", 3)), "4", ("klik_op", ("komma", 3)),
                   ESC, ESC, ESC, ESC, ESC]
        scherm, _ = self.speel(toetsen)
        self.assertTrue(self.ergens(scherm, "Aflezen met de komma achter m: 4 m"))

    def test_schermkleuren_met_de_muis(self):
        """Hoofdmenu › Mijn avatar (klik) › klik op Schermkleuren › klik op het 2de thema."""
        o = self.opslag(("Test", "5"))
        toetsen = [OK, OK, hm_klik("Mijn avatar"), ("klik_op", ("kies", 3)), ("klik_op", ("kies", 1)), ESC, ESC]
        scherm, app = self.speel(toetsen, opslag=o)
        self.assertEqual(app.inst.thema, "rood-groen")
        self.assertEqual(o.instellingen_van(app.kind.id).thema, "rood-groen")
        self.assertTrue(self.ergens(scherm, f"{NAAM} › Mijn avatar › Schermkleuren"))
        self.assertTrue(self.ergens(scherm, "✔ nu"))

    def test_voetbalk_van_mijn_avatar(self):
        scherm, _ = self.speel([OK, OK, hm("Mijn avatar")])
        y, _ = plek(scherm, "[←→] gezichtje  [Esc] terug")
        self.assertEqual(y, 29)  # in de voetregel
        for toets in ("4", "l", "L", ("klik_op", ("kies", 3))):   # het cijfer, de letter van vroeger en een klik: hetzelfde
            with self.subTest(toets=toets):
                scherm, _ = self.speel([OK, OK, hm("Mijn avatar"), toets, ESC, ESC])
                self.assertTrue(self.ergens(scherm, "Welke kleuren wil je op het scherm?"))

    def test_knop_in_voetbalk(self):
        scherm2, _ = self.speel([OK, OK, hm("Wiskunde"), ("klik_op", 27)])
        # na de klik op [Esc] staan we terug in het hoofdmenu
        self.assertIn("Wat wil je doen?", scherm2.beelden[-1])

    def verder_klaar(self, af):
        """Een kind met een vorige oefening (af of niet) en een herhaalvraag die vandaag aan de beurt is."""
        import json
        from leeravontuur.kern.wiskunde import hoofdrekenen as H
        o = self.opslag(("Test", "5"))
        kind = o.kinderen()[0]
        o.zet_algemeen(f"laatste_oefening:{kind.id}", json.dumps(
            {"onderwerp": "oefenaar", "vaardigheid": H.TAFELS.id, "vorm": "reeks", "niveau": 1,
             "domein": "Hoofdrekenen", "af": af}))
        o.herhaal_zet(kind.id, H.TAFELS.id, "tafel 7", {"onderwerp": "tafel 7", "tafel": 7}, 1, "2000-01-01")
        return o

    def test_verder_na_een_afgewerkte_oefening(self):
        """0.23: was de vorige oefening af en staan er herhaalvragen klaar, dan vraagt Verder eerst, met Verder
        gekozen (Enter = verder met de oefening, ← Enter = eerst herhalen)."""
        o = self.verder_klaar(af=True)
        scherm, _ = self.speel([OK, OK, hm("▶ Verder"), OK], opslag=o)
        self.assertTrue(self.ergens(scherm, "Je vorige oefening is af. Goed zo!"))
        self.assertTrue(self.ergens(scherm, "[ Eerst herhalen ]   [ Verder ]"))
        def erna(scherm):
            i = max(i for i, b in enumerate(scherm.beelden) if "Je vorige oefening is af" in b)
            return next(b for b in scherm.beelden[i + 1:] if "Je vorige oefening is af" not in b).split("\n")[0]
        self.assertIn("Reeks van 10", erna(scherm))
        self.open[-1].sluit()
        self.open.pop()
        self.tearDown()
        self.setUp()  # nieuwe gegevens: de reeks hierboven is opnieuw begonnen (dus niet meer af)
        scherm, _ = self.speel([OK, OK, hm("▶ Verder"), curses.KEY_LEFT, OK], opslag=self.verder_klaar(af=True))
        self.assertIn("Herhalen", erna(scherm))

    def test_verder_zonder_kader_als_de_oefening_niet_af_was(self):
        o = self.verder_klaar(af=False)
        scherm, _ = self.speel([OK, OK, hm("▶ Verder")], opslag=o)
        self.assertFalse(self.ergens(scherm, "Je vorige oefening is af"))
        self.assertTrue(self.ergens(scherm, "Reeks van 10"))

    def test_een_volle_reeks_is_af(self):
        """Een reeks tot het resultaat = af; vrij oefenen nooit (dat bepaalt of Verder eerst herhalen voorstelt)."""
        o = self.verder_klaar(af=False)
        scherm, app = self.speel([*naar("wiskunde.meten.massa", "Enter"), *[k for _ in range(10) for k in ("1", OK, OK)]],
                                 opslag=o)
        self.assertTrue(app.laatste_oefening().get("af"))
        scherm, app = self.speel([*naar("wiskunde.meten.massa"), "1", OK, OK], opslag=o)
        self.assertFalse(app.laatste_oefening().get("af"))

    def test_stoppen_en_esc_naar_het_titelscherm(self):
        """0.23: Stoppen en Esc in het hoofdmenu brengen je naar het titelscherm (zonder kader). Daar is Enter =
        "Wie ben jij?" en Esc = het programma sluiten."""
        for stoppen in (hm("Stoppen"), ESC):
            with self.subTest(stoppen=stoppen):
                scherm, _ = self.speel([OK, OK, stoppen, OK, ESC, ESC, "x"])
                self.assertFalse(self.ergens(scherm, "Wil je stoppen"))
                titel = [i for i, b in enumerate(scherm.beelden) if "Druk op een toets om te beginnen" in b]
                self.assertGreaterEqual(len(titel), 3)  # bij de start, na Stoppen, na Esc in "Wie ben jij?"
                self.assertIn("Wie ben jij?", scherm.beelden[titel[1] + 1])
                self.assertEqual(scherm.toetsen, ["x"])  # Esc op het titelscherm: het programma stopte

    def test_hoofdmenu_in_groepen(self):
        """1.2.0: kopjes OEFENEN, VAKKEN, JIJ; Voor jou is een keuze; F12 staat er als uitleg. Winkel en Leerstof rechtstreeks. Taal is er sinds 0.25 (de
        domeinen die nog niet gebouwd zijn, staan grijs in het menu van Taal), Frans sinds 0.66 (Stoppen = 0)."""
        scherm, _ = self.speel([OK, OK])
        menu = next(b for b in scherm.beelden if "Wat wil je doen?" in b).split("\n")
        for kop, rij in (("OEFENEN", 6), ("VAKKEN", 11), ("JIJ", 17)):  # een lege rij onder de week, zoals boven elk kopje (1.59)
            self.assertEqual(menu[rij][:40].strip(" │"), kop)  # (rechts staan de avatar en de punten)
        self.assertEqual(len(menu), 30)
        self.assertTrue(menu[21].strip(" │").startswith("0. Stoppen"))
        self.assertTrue(menu[27].strip(" │").startswith("F12 (of Fn + F12) = zeg het ons, overal"))
        groot, _ = self.speel([OK, OK], hoogte=40, breedte=120)   # veel plaats: om de andere rij
        rijen = next(b for b in groot.beelden if "Wat wil je doen?" in b).split("\n")
        nrs = [i for i, r in enumerate(rijen) if any(f" {n}. " in r[:14] for n in range(10))]
        self.assertEqual(len(nrs), 10)
        self.assertTrue(all(b - a >= 2 for a, b in zip(nrs, nrs[1:])))
        scherm, _ = self.speel([OK, OK, hm("Taal"), "6"])
        self.assertTrue(self.ergens(scherm, f"{NAAM} › Taal"))
        self.assertTrue(self.ergens(scherm, "Begrijpend lezen"))  # sinds 0.62 zijn alle domeinen van Taal gebouwd
        self.assertFalse(self.ergens(scherm, "komt binnenkort"))
        scherm, app = self.speel([OK, OK, *[curses.KEY_DOWN] * 6, OK])  # Verder, Voor jou, Herhalen, Wiskunde, Taal, Frans, Leerstof
        self.assertTrue(self.ergens(scherm, f"{NAAM} › Leerstof"))
        scherm, _ = self.speel([OK, OK, hm("Winkel")])
        self.assertTrue(self.ergens(scherm, f"{NAAM} › Winkel"))

    def test_broodkruimel_terug_naar_hoofdmenu(self):
        scherm, _ = self.speel([OK, OK, hm("Wiskunde"), "1", ("klik_op", ("kruimel", 0))])
        self.assertIn("Wat wil je doen?", scherm.beelden[-1])

    def test_scrollwiel_in_spiekbrief(self):
        scherm, _ = self.speel([*naar_spiekbrief("Meten"), *[("wiel", 1)] * 8, ESC, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "VOORBEELD"))


class TestVraagstuk(Basis):
    """Wiskunde › Vraagstukken › Oplossen › V (vrij oefenen), met een vast vraagstuk."""

    def setUp(self):
        super().setUp()
        import random
        from leeravontuur.kern.wiskunde import vraagstukken as VS
        o = VS.VRAAGSTUKKEN
        self.v = o.maak_met(o.parameters("5"), random.Random(8), {"structuur": "wisselgeld", "variant": "meer"})
        patch = mock.patch.object(o, "maak", return_value=self.v)
        patch.start()
        self.addCleanup(patch.stop)

    def start(self):
        return naar("wiskunde.vraagstukken.oplossen")

    def antwoord(self, x):
        return list(str(x).replace(".", ","))

    def test_meteen_juist(self):
        o = self.opslag(("Test", "5"))
        scherm, app = self.speel([*self.start(), "a", *self.antwoord(self.v.antwoord), OK, ESC, ESC, ESC, ESC, ESC],
                                 opslag=o)
        self.assertTrue(self.ergens(scherm, "┤ Stappen ├"))  # het verhaal staat in Vraag, de stappen ernaast
        self.assertTrue(self.ergens(scherm, "┤ Zo kan het ├"))
        rij = o.antwoorden(app.kind.id)[-1]
        self.assertEqual((rij["juist"], rij["vaardigheid"]), (1, "wiskunde.vraagstukken.oplossen"))
        self.assertIn('"tips": 0', rij["extra"])
        self.assertEqual(o.punten_saldo(app.kind.id), 25)  # 2 × 10 + 5 zonder tip

    def test_tweede_kans_en_tips(self):
        o = self.opslag(("Test", "5"))
        fout = self.v.model.stappen[0].uitkomst  # de tussenuitkomst
        toetsen = [*self.start(), F1, F1, "a", *self.antwoord(fout), OK]
        scherm, _ = self.speel(toetsen + [ESC, ESC, ESC, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "nog niet klaar"))
        self.assertTrue(self.ergens(scherm, "Tip 2 van 4"))
        self.assertTrue(self.ergens(scherm, "Gevraagd is het wisselgeld"))
        toetsen += [("klik_op", ("fase", 3)), *self.antwoord(self.v.antwoord), OK]  # stap 4 Controle (vak Stappen)
        scherm, app = self.speel(toetsen + [ESC, ESC, ESC, ESC, ESC], opslag=o)
        rij = o.antwoorden(app.kind.id)[-1]
        self.assertEqual(rij["juist"], 1)
        self.assertIn('"tips": 2', rij["extra"])
        self.assertEqual(rij["hulp"], 1)
        self.assertEqual(o.punten_saldo(app.kind.id), 5)  # (2 × 10) : 2 − 2 × 3 = 4 → minstens 5
        self.assertEqual(len(o.herhaalbak(app.kind.id)), 1)  # pas na een tweede kans: herhalen

    def test_melding_helemaal_in_het_klad(self):
        """#102 (0.44.1): de melding van Oplossen staat helemaal in het vak Klad (onder Vraag of als kolom), niet in
        Vraag; ook op 80×24 en ook in stap 1 (na een fout antwoord zonder klad)."""
        fout = self.v.model.stappen[0].uitkomst
        toetsen = [*self.start(), "a", *self.antwoord(fout), OK, ESC, ESC, ESC, ESC, ESC]
        for h, w in ((30, 120), (40, 120)):
            scherm, _ = self.speel(toetsen, hoogte=h, breedte=w)
            beeld = next(b for b in scherm.beelden if "! Dat is" in b).split("\n")
            kop = next(i for i, r in enumerate(beeld) if "┤ Klad ├" in r)
            kx = beeld[kop].index("┤ Klad ├") - 2  # de linkerrand van het vak Klad
            mel = [i for i, r in enumerate(beeld) if "! Dat is" in r]
            self.assertEqual(len(mel), 1, (h, w))
            self.assertGreater(mel[0], kop, (h, w))
            self.assertGreater(beeld[mel[0]].index("! Dat is"), kx, (h, w))  # binnen Klad, niet in Vraag
            self.assertTrue(any("stap voor stap." in r[kx:] for r in beeld[mel[0]:]), (h, w))  # helemaal

    def test_aanduiden_met_de_muis_en_ascii(self):
        scherm, _ = self.speel([*self.start()], voorrang={"ascii": True})
        beeld = next(b for b in scherm.beelden if "koopt" in b).split("\n")
        y = next(i for i, regel in enumerate(beeld) if "koopt" in regel)
        x = beeld[y].index("koopt") + len("koopt ")
        scherm, _ = self.speel([*self.start(), ("klik", y, x), ESC, ESC, ESC, ESC], voorrang={"ascii": True})
        self.assertTrue(self.ergens(scherm, "het aantal"))
        for beeld in scherm.beelden:
            self.assertTrue(all(ord(c) < 128 for c in beeld), beeld)


class TestSpeurneusEnSchatten(Basis):
    def test_speurneus(self):
        o = self.opslag(("Test", "5"))
        scherm, app = self.speel([*naar("wiskunde.vraagstukken.speurneus"), "0", OK, ESC, ESC, ESC, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "loste het zo op"))
        self.assertTrue(self.ergens(scherm, "Alles is juist!"))
        rij = o.antwoorden(app.kind.id)[-1]
        self.assertEqual((rij["vaardigheid"], rij["gegeven"]), ("wiskunde.vraagstukken.speurneus", "alles is juist"))

    def test_schatten_met_de_muis(self):
        import random
        from leeravontuur.kern.wiskunde import vraagstukken as VS
        v = VS.SCHATTEN.maak("5", rng=random.Random(3))
        patch = mock.patch.object(VS.SCHATTEN, "maak", return_value=v)
        patch.start()
        self.addCleanup(patch.stop)
        o = self.opslag(("Test", "5"))
        scherm, app = self.speel([*naar("wiskunde.vraagstukken.schatten_controleren"), ("klik_op", ("optie", 0)),
                                  ESC, ESC, ESC, ESC, ESC], opslag=o)
        rij = o.antwoorden(app.kind.id)[-1]
        self.assertEqual(rij["vaardigheid"], "wiskunde.vraagstukken.schatten")
        self.assertTrue(rij["gegeven"].startswith("a)"))


class TestKlok(Basis):
    """Wiskunde › Tijd, geld en snelheid › De klok › V (vrij oefenen), met een vaste vraag."""
    START = naar("wiskunde.tijd_geld_snelheid.klok")

    def vaste_vraag(self, soort, t):
        import random
        from decimal import Decimal
        from leeravontuur.kern.modellen import Wijzerklok
        from leeravontuur.kern.wiskunde import klok as K
        v = K.KLOK.maak_met(K.KLOK.parameters("5"), random.Random(1), {"soort": soort, "t": t})
        if v.data.get("t") != t:  # de soort kiest zelf een tijd: zet ze vast
            v.data["t"], v.antwoord = t, Decimal(t)
            v.verwacht_tekst = K.woorden(t) if soort == "naar_woorden" else K.klok12(t)
            if isinstance(v.model, Wijzerklok) and soort != "zetten":
                v.model = Wijzerklok(t)
        patch = mock.patch.object(K.KLOK, "maak", return_value=v)
        patch.start()
        self.addCleanup(patch.stop)
        return v

    def test_lezen_ook_in_ascii(self):
        self.vaste_vraag("lezen", 3 * 60 + 25)
        o = self.opslag(("Test", "5"))
        scherm, app = self.speel([*self.START, *"3.25", OK, ESC, ESC, ESC, ESC, ESC], opslag=o,
                                 voorrang={"ascii": True})
        self.assertTrue(self.ergens(scherm, "Hoe laat"))
        rij = o.antwoorden(app.kind.id)[-1]
        self.assertEqual((rij["vaardigheid"], rij["juist"]), ("wiskunde.eenheden.klok", 1))
        for beeld in scherm.beelden:
            self.assertTrue(all(ord(c) < 128 for c in beeld), beeld)

    def test_half_vier_is_geen_half_vijf(self):
        v = self.vaste_vraag("woorden_naar", 3 * 60 + 30)
        o = self.opslag(("Test", "5"))
        scherm, app = self.speel([*self.START, *"4.30", OK, *"4.30", OK, ESC, ESC, ESC, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Half vier is een half uur"))  # het hulpje bij de tweede kans
        rij = o.antwoorden(app.kind.id)[-1]
        self.assertEqual((rij["juist"], rij["diagnose"], rij["gegeven"]), (0, "klok_half", "4.30"), v.tekst)
        self.assertIn('"eerste_fout": "4.30"', rij["extra"])

    def test_in_woorden(self):
        self.vaste_vraag("naar_woorden", 3 * 60 + 25)
        o = self.opslag(("Test", "5"))
        scherm, app = self.speel([*self.START, *"vijf voor half vier", OK, ESC, ESC, ESC, ESC, ESC], opslag=o)
        self.assertEqual(o.antwoorden(app.kind.id)[-1]["juist"], 1)

    def test_wijzers_zetten(self):
        v = self.vaste_vraag("zetten", 7 * 60 + 40)
        stappen = (int(v.antwoord) - int(v.model.minuten)) % 720
        toetsen = [ord("+")] * (stappen // 60) + [curses.KEY_RIGHT] * (stappen % 60)
        o = self.opslag(("Test", "5"))
        scherm, app = self.speel([*self.START, *toetsen, OK, ESC, ESC, ESC, ESC, ESC], opslag=o)
        self.assertEqual(o.antwoorden(app.kind.id)[-1]["juist"], 1)
        beeld = next(b for b in scherm.beelden if "Zet de klok" in b).split("\n")
        self.assertIn("[Enter]", beeld[-1])  # de hint staat niet over de knoppen


class TestKlokvenster(TestKlok):
    """De klok in een eigen venster (zonder echt proces): de terminal verwijst ernaar, klikken en toetsen uit het
    venster komen in de oefening, en zonder klok in beeld verdwijnt het venster."""

    def test_lezen_in_het_venster(self):
        self.vaste_vraag("lezen", 3 * 60 + 25)
        o = self.opslag(("Test", "5"))
        kv = NepKlokvenster([{"toets": "3"}, {"toets": "."}, {"toets": "2"}, {"toets": "5"}, {"toets": "Enter"}])
        scherm, app = self.speel([*self.START, ("wacht",), ("wacht",), ("wacht",), ("wacht",), ("wacht",),
                                  ("wacht",), ("wacht",), ESC, ESC, ESC, ESC, ESC], opslag=o, klokvenster=kv)
        self.assertTrue(self.ergens(scherm, "De klok staat in een eigen venster"))
        rij = o.antwoorden(app.kind.id)[-1]
        self.assertEqual((rij["gegeven"], rij["juist"]), ("3.25", 1))
        getoond = [b for b in kv.gekregen if b.get("doe") == "toon"]
        self.assertEqual(getoond[0]["minuten"], 205)
        self.assertEqual(getoond[0]["tekst"], "Hoe laat is het op de klok?")
        self.assertEqual(getoond[-1]["uitslag"], "goed")
        self.assertEqual(kv.gekregen[-1], {"doe": "verberg"})  # terug in het menu: het venster weg

    def test_wijzers_zetten_met_een_klik_in_het_venster(self):
        v = self.vaste_vraag("zetten", 7 * 60)
        o = self.opslag(("Test", "5"))
        # de lange wijzer recht naar boven, Enter (fout? dan een tweede kans: nog eens Enter)
        kv = NepKlokvenster([{"klik": [0, -80]}, {"toets": "Enter"}, {"toets": "Enter"}])
        scherm, app = self.speel([*self.START, ("wacht",), ("wacht",), ("wacht",), ("wacht",), ESC, ESC, ESC, ESC, ESC],
                                 opslag=o, klokvenster=kv)
        rij = o.antwoorden(app.kind.id)[-1]
        self.assertTrue(rij["gegeven"].endswith(".00 u") or rij["gegeven"].endswith(".00"), rij["gegeven"])
        toon = [b for b in kv.gekregen if b.get("doe") == "toon"]
        self.assertTrue(toon[0]["klikbaar"])
        if not rij["juist"]:  # het uur stond anders: dan tonen groene wijzers hoe het moest
            self.assertEqual(toon[-1]["juist"], int(v.antwoord) % 720)

    def test_venster_gesloten_dan_klok_in_de_terminal(self):
        self.vaste_vraag("lezen", 3 * 60 + 25)
        kv = NepKlokvenster([{"dicht": True}])
        scherm, _ = self.speel([*self.START, ("wacht",), ("wacht",), ESC, ESC, ESC, ESC], klokvenster=kv)
        laatste = next(b for b in reversed(scherm.beelden) if "Hoe laat is het" in b)
        self.assertNotIn("klokvenster", laatste)
        self.assertIn("12", laatste)  # de wijzerplaat in de terminal

    def test_f2_klok_in_de_terminal_en_terug(self):
        self.vaste_vraag("lezen", 3 * 60 + 25)
        kv = NepKlokvenster()
        scherm, _ = self.speel([*self.START, curses.KEY_F2, ESC, ESC, ESC, ESC], klokvenster=kv)
        vragen = [b for b in scherm.beelden if "Hoe laat is het" in b]
        self.assertIn("Zie je hem niet? Druk F2", vragen[0])
        self.assertNotIn("eigen venster", vragen[-1])  # nu de klok in de terminal
        self.assertIn({"doe": "verberg"}, kv.gekregen)
        self.assertTrue(kv.in_terminal)  # en dat blijft zo, ook bij de volgende vraag
        kv = NepKlokvenster()
        scherm, _ = self.speel([*self.START, curses.KEY_F2, curses.KEY_F2, ESC, ESC, ESC, ESC], klokvenster=kv)
        self.assertIn("eigen venster", [b for b in scherm.beelden if "Hoe laat is het" in b][-1])  # terug

    def test_tekst_blijft_links_van_het_venster(self):
        self.vaste_vraag("later", 8 * 60 + 50)
        kv = NepKlokvenster()
        scherm, _ = self.speel([*self.START, *"1.00", OK, *"1.00", OK, ESC, ESC, ESC, ESC], klokvenster=kv)
        nagekeken = next(b for b in scherm.beelden if "Niet juist" in b)
        beeld = nagekeken.split("\n")
        for regel in beeld[4:29]:  # onder het oefenmaatje: de feedback en de uitleg
            self.assertLessEqual(len(regel.rstrip()), 100, regel)

    def test_versleepte_plek_onthouden(self):
        o = self.opslag(("Test", "5"))
        bewaard = []
        kv = NepKlokvenster([{"plek": [10, 20, 300, 390]}])
        kv.bij_plek = bewaard.append
        self.vaste_vraag("lezen", 3 * 60 + 25)
        self.speel([*self.START, ("wacht",), ("wacht",), ESC, ESC, ESC, ESC], opslag=o, klokvenster=kv)
        self.assertEqual(bewaard, [[10, 20, 300, 390]])


class TestWerkwijze(Basis):
    """De vaste werkwijze in elke oefening: klad met Tab, getrapte tips, een tweede kans en "Zo kan het:"."""

    def vast(self, o, v):
        patch = mock.patch.object(o, "maak", return_value=v)
        patch.start()
        self.addCleanup(patch.stop)
        return naar(o)

    def plusmin(self):
        from decimal import Decimal
        from leeravontuur.kern.onderwerp import Vraag
        from leeravontuur.kern.wiskunde import hoofdrekenen as H
        v = Vraag(H.PLUSMIN.id, f"{H.PLUSMIN.id}:plus compenseren:47+99", "47 + 99 =", Decimal(146),
                  data={"a": "47", "b": "99", "op": "+", "strategie": "compenseren", "rond": 100, "verschil": 1,
                        "schaal": 1, "onderwerp": "plus compenseren"})
        return self.vast(H.PLUSMIN, v)

    def test_klad_met_tab_en_dan_antwoorden(self):
        o = self.opslag(("Test", "5"))
        toetsen = [*self.plusmin(), TAB, *"47 + 100 = 147", OK, *"147 - 1 = 146", OK, TAB, *"146", OK]
        scherm, app = self.speel(toetsen + [ESC] * 5, opslag=o)
        self.assertTrue(self.ergens(scherm, "[Tab] antwoord  [Enter] regel nakijken"))  # de focus in het klad
        self.assertTrue(self.ergens(scherm, "147 − 1 = 146"))  # netjes, met ✔
        rij = o.antwoorden(app.kind.id)[-1]
        self.assertEqual(rij["juist"], 1)
        self.assertIn('"klad_ok": true', rij["extra"])
        self.assertEqual(o.punten_saldo(app.kind.id), 12)  # 10 + 2 voor een juist klad

    def test_tab_zonder_enter_houdt_de_regel(self):
        """#22: een klad-regel getypt zonder Enter en dan Tab: de regel blijft staan (nagekeken), niet weg."""
        o = self.opslag(("Test", "5"))
        toetsen = [*self.plusmin(), TAB, *"47 + 100 = 147", TAB]
        scherm, app = self.speel(toetsen, opslag=o)
        laatste = next(b for b in reversed(scherm.beelden) if staat_in(b, "47 + 99 ="))
        self.assertIn("47 + 100 = 147", laatste)
        self.assertIn("[Tab] klad  [Enter] controleren", laatste)  # de focus staat weer op het antwoord
        self.assertFalse(staat_in(laatste, "typ hier je rekenregels"))
        scherm, app = self.speel(toetsen + [*"146", OK, ESC, ESC, ESC, ESC, ESC], opslag=o)
        self.assertIn('"klad": ["47 + 100 = 147"]', o.antwoorden(app.kind.id)[-1]["extra"])

    def test_na_de_tips_de_spiekbrief(self):
        """#20: na de laatste tip opent nog eens ? de spiekbrief (bij het juiste kopje); Esc = terug naar dezelfde vraag
        (niets kwijt); daarna begint ? weer bij tip 1. De spiekbrief telt als een tip. Over het hele scherm in Rustig;
        anders staat de leerstof al in een vak (test_tips_draaien_rond)."""
        import random
        from leeravontuur.kern.wiskunde import hoofdrekenen as H
        v = next(v for v in (H.TAFELS.maak_met(H.TAFELS.parameters("5"), random.Random(z), {"soort": "tafel"})
                             for z in range(50))
                 if v.antwoord >= 10 and v.tekst.count("×") == 1 and not v.tekst.startswith("-"))
        antwoord = str(v.antwoord)
        o = self.opslag(("Test", "5", {"rustig": True}))
        aantal = max(1, len(H.TAFELS.tips(v)) + bool(H.TAFELS.klad_voor(v)))
        toetsen = [*self.vast(H.TAFELS, v), antwoord[0], *[F1] * aantal]
        scherm, _ = self.speel(toetsen, opslag=o)
        self.assertIn("[F1] leerstof", next(b for b in reversed(scherm.beelden) if staat_in(b, v.tekst)))
        scherm, app = self.speel([*toetsen, F1, ESC, F1, *antwoord[1:], OK], opslag=o)
        brief = next(b for b in scherm.beelden if "› Leerstof" in b)
        self.assertIn("▸ TAFELS", [r.strip(" │") for r in brief.split("\n")], brief)  # de pagina met het kopje
        self.assertIn("[Esc] terug naar je vraag", brief)
        terug = scherm.beelden[scherm.beelden.index(brief) + 1]
        self.assertTrue(staat_in(terug, v.tekst))
        self.assertTrue(self.ergens(scherm, "Tip 1 van"))
        rij = o.antwoorden(app.kind.id)[-1]
        self.assertEqual((rij["gegeven"], rij["juist"]), (antwoord, 1))  # het eerste cijfer bleef staan
        self.assertIn(f'"tips": {aantal + 2}', rij["extra"])            # de spiekbrief telt als een tip

    def test_spiekbrief_na_de_tips_overal(self):
        """#20: rooster (? twee keer op hetzelfde vakje), vraagstuk (na de 4 tips) en Maten (na de tip)."""
        from leeravontuur.kern.onderwerp import ONDERWERPEN
        for o, n, kop in ((ONDERWERPEN["wiskunde.cijferen.optellen"], 2, "OPTELLEN"),
                          (ONDERWERPEN["wiskunde.vraagstukken.oplossen"], 5, "EEN VRAAGSTUK IN 4 STAPPEN")):
            with self.subTest(o.id):
                scherm, _ = self.speel([*naar(o), *[F1] * n, ESC])
                brief = next(b for b in scherm.beelden if "› Leerstof" in b)
                self.assertIn("▸ " + kop, [r.strip(" │") for r in brief.split("\n")])
                self.assertFalse(any("› Leerstof" in b for b in scherm.beelden[:scherm.beelden.index(brief)]))
        scherm, _ = self.speel([*naar("wiskunde.meten.massa"), F1, F1, ESC])
        self.assertTrue(self.ergens(scherm, "Nog hulp nodig? Druk nog eens F1: de leerstof."))
        brief = next(b for b in scherm.beelden if "› Leerstof" in b)
        self.assertIn("[Esc] terug naar je vraag", brief)

    def test_elk_spiekkopje_bestaat(self):
        """Het kopje waar de spiekbrief opent (Onderwerp.kop_op_spiekbrief) staat echt op de spiekbrief."""
        import random
        from leeravontuur.kern.onderwerp import ONDERWERPEN
        for o in ONDERWERPEN.values():
            koppen = [t for t, _ in (o.spiekbrief() or [])]
            for z in range(15):
                v = o.maak(o.jaar_voor("5"), rng=random.Random(z))
                kop = o.kop_op_spiekbrief(v)
                if kop is not None:
                    with self.subTest(o=o.id, kop=kop):
                        self.assertIn(kop, koppen)

    def test_esc_vraagt_eerst_en_nee_houdt_alles(self):
        """#33: Esc midden in een vraag vraagt eerst "Wil je stoppen?"; Nee (gekozen) houdt antwoord en klad."""
        o = self.opslag(("Test", "5"))
        scherm, app = self.speel([*self.plusmin(), TAB, *"47 + 100 = 147", OK, TAB, *"14", ESC, OK, *"6", OK],
                                 opslag=o)
        self.assertTrue(self.ergens(scherm, "Wil je stoppen met deze vraag?"))
        self.assertTrue(self.ergens(scherm, "[ Nee, verder ]"))
        rij = o.antwoorden(app.kind.id)[-1]
        self.assertEqual((rij["gegeven"], rij["juist"]), ("146", 1))
        self.assertIn('"klad": ["47 + 100 = 147"]', rij["extra"])

    def test_esc_esc_blijft_en_links_enter_stopt(self):
        o = self.opslag(("Test", "5"))
        scherm, app = self.speel([*self.plusmin(), *"14", ESC, ESC, "6", OK], opslag=o)
        na = na_het_kader(scherm)
        self.assertTrue(staat_in(na, "47 + 99 ="))
        self.assertEqual(o.antwoorden(app.kind.id)[-1]["gegeven"], "146")  # verder getypt: 14 + 6
        scherm, app = self.speel([*self.plusmin(), *"14", ESC, curses.KEY_LEFT, OK], opslag=o)
        self.assertEqual(len(o.antwoorden(app.kind.id)), 1)  # niets bijgekomen
        self.assertIn("Hoofdrekenen: wat wil je oefenen?", na_het_kader(scherm))

    def test_esc_klik_op_ja(self):
        scherm, _ = self.speel([*self.plusmin(), ESC, ("klik_op", ("bevestig", True))])
        self.assertIn("Hoofdrekenen: wat wil je oefenen?", na_het_kader(scherm))

    KRUIMEL_WISKUNDE = ("klik_op", ("kruimel", 1))  # " Zevenmijl › Wiskunde › …"

    def test_kruimel_vraagt_eerst_en_nee_houdt_alles(self):
        """#33 (opnieuw): een klik op de broodkruimel midden in een vraag vraagt ook eerst "Wil je stoppen?"."""
        o = self.opslag(("Test", "5"))
        scherm, app = self.speel([*self.plusmin(), TAB, *"47 + 100 = 147", OK, TAB, *"14", self.KRUIMEL_WISKUNDE,
                                  OK, *"6", OK], opslag=o)
        self.assertTrue(self.ergens(scherm, "Wil je stoppen met deze vraag?"))
        self.assertTrue(staat_in(na_het_kader(scherm), "47 + 99 ="))
        rij = o.antwoorden(app.kind.id)[-1]
        self.assertEqual((rij["gegeven"], rij["juist"]), ("146", 1))
        self.assertIn('"klad": ["47 + 100 = 147"]', rij["extra"])

    def test_kruimel_ja_gaat_naar_dat_menu(self):
        o = self.opslag(("Test", "5"))
        scherm, app = self.speel([*self.plusmin(), *"14", self.KRUIMEL_WISKUNDE, curses.KEY_LEFT, OK], opslag=o)
        self.assertIn("Welk onderwerp?", na_het_kader(scherm))
        self.assertEqual(o.antwoorden(app.kind.id), [])

    def test_kruimel_vanuit_de_spiekbrief_in_een_vraag(self):
        """In de spiekbrief vanuit een vraag: de broodkruimel vraagt eerst; Esc gaat gewoon terug naar de vraag.
        De spiekbrief over het hele scherm: in Rustig (F3), anders staat de leerstof al in een vak."""
        o = self.opslag(("Test", "5", {"rustig": True}))
        scherm, _ = self.speel([*self.plusmin(), *"14", *[F1] * 4, self.KRUIMEL_WISKUNDE, OK], opslag=o)
        self.assertTrue(self.ergens(scherm, "Wil je stoppen met deze vraag?"))
        self.assertIn("› Leerstof", na_het_kader(scherm))  # Nee: terug in de spiekbrief
        scherm, _ = self.speel([*self.plusmin(), *"14", *[F1] * 4, ESC], opslag=o)
        self.assertFalse(self.ergens(scherm, "Wil je stoppen"))
        brief = max(i for i, b in enumerate(scherm.beelden) if "› Leerstof" in b)
        self.assertTrue(staat_in(scherm.beelden[brief + 1], "47 + 99 ="))  # Esc: meteen terug naar de vraag

    def test_kruimel_na_het_nakijken_meteen(self):
        scherm, _ = self.speel([*self.plusmin(), *"146", OK, self.KRUIMEL_WISKUNDE])
        self.assertFalse(self.ergens(scherm, "Wil je stoppen"))
        self.assertTrue(self.ergens(scherm, "Welk onderwerp?"))

    def test_gestopte_reeks_toont_het_resultaat(self):
        """Werkwijzen fase 2: een reeks die je halverwege stopt, toont het resultaat van wat al gedaan is."""
        from leeravontuur.kern.wiskunde import hoofdrekenen as H
        self.plusmin()  # zet de vraag vast
        reeks = naar(H.PLUSMIN, toets="Enter")
        o = self.opslag(("Test", "5"))
        scherm, app = self.speel([*reeks, *"146", OK, OK, *"140", OK, *"140", OK, OK,
                                  ESC, curses.KEY_LEFT, OK], opslag=o)
        resultaat = next(b for b in scherm.beelden if "› Resultaat" in b)
        self.assertIn("Je stopte na 2 van de 10 vragen.", resultaat)
        self.assertIn("Je score: 1 / 2", resultaat)
        self.assertIn("[F] fouten opnieuw", resultaat)
        self.assertIn("★ Je reeks wacht op je, met 10 punten in de pot.", resultaat)
        self.assertIn("[Enter] verder", resultaat)
        # meteen gestopt (nog niets beantwoord): gewoon terug naar het menu
        scherm, _ = self.speel([*reeks, ESC, curses.KEY_LEFT, OK], opslag=o)
        self.assertFalse(self.ergens(scherm, "› Resultaat"))
        self.assertIn("Hoofdrekenen: wat wil je oefenen?", na_het_kader(scherm))

    def test_gestopte_reeks_bij_maten(self):
        scherm, _ = self.speel([*naar("wiskunde.meten.massa", toets="Enter"), "1", OK, OK,
                                ESC, curses.KEY_LEFT, OK])
        resultaat = next(b for b in scherm.beelden if "› Resultaat" in b)
        self.assertIn("Je stopte na 1 van de 10 vragen.", resultaat)
        self.assertIn("Je score: 0 / 1", resultaat)

    def test_esc_na_het_nakijken_stopt_meteen(self):
        scherm, _ = self.speel([*self.plusmin(), *"146", OK, ESC])
        self.assertFalse(self.ergens(scherm, "Wil je stoppen"))
        self.assertTrue(self.ergens(scherm, "Hoofdrekenen: wat wil je oefenen?"))

    def test_klad_blijft_staan_na_het_nakijken(self):
        """#22: na het nakijken staat je klad in een kader "Jouw klad", met ! op de regel waar het misging."""
        scherm, _ = self.speel([*self.plusmin(), TAB, *"47 + 100 = 147", OK, *"147 + 1 = 148", OK, TAB,
                                *"148", OK, *"148", OK])
        beeld = next(b for b in reversed(scherm.beelden) if "Zo kan het" in b)
        self.assertIn("Jouw klad", beeld)
        regel = next(r for r in beeld.split("\n") if "147 + 1 = 148" in r)
        self.assertIn("!", regel)
        self.assertTrue(staat_in(beeld, "Dat zie je in je klad, regel 2 (!)."), beeld)

    def test_klad_kader_ook_bij_juist_en_niet_zonder_klad(self):
        scherm, _ = self.speel([*self.plusmin(), TAB, *"47 + 100 = 147", OK, *"147 - 1 = 146", OK, TAB, *"146", OK])
        beeld = next(b for b in reversed(scherm.beelden) if "Jouw klad" in b)
        self.assertIn("✔", next(r for r in beeld.split("\n") if "2 147 − 1 = 146" in r))
        scherm, _ = self.speel([*self.plusmin(), *"146", OK])  # zonder klad: de kolom zegt het
        self.assertTrue(self.ergens(scherm, "Je maakte geen klad."))

    def test_klad_kader_past_overal(self):
        """Na twee foute antwoorden met 6 klad-regels: het kader staat heel (niets schrijft erover), binnen 80 × 24."""
        import random
        from leeravontuur.kern.leerjaren import LEERJAREN
        from leeravontuur.kern.onderwerp import ONDERWERPEN
        for oid, o in ONDERWERPEN.items():
            if not o.klad:
                continue
            for jaar in LEERJAREN[:-1]:
                if not o.aangeboden(jaar):
                    continue
                v = next((v for v in (o.maak(jaar, rng=random.Random(z)) for z in range(40)) if o.klad_voor(v)), None)
                if v is None or v.invoer in INVOER_OBJECTEN or v.invoer == "janee":
                    continue
                with self.subTest(oid=oid, jaar=jaar, vraag=v.tekst):
                    from leeravontuur.kern.wiskunde.echt import MatenMetEcht
                    # Meten in het echt staat in Maten gemengd: daar is dan elke vraag een vraag in het echt
                    with mock.patch.object(o, "maak", return_value=v), mock.patch.object(MatenMetEcht, "KANS", 1):
                        regels = [k for _ in range(6) for k in [*"12 + 3 = 15", OK]]
                        fout = "1" if v.invoer != "breuk" else "1/7"
                        toetsen = [*naar(o)] + ([] if o.klad_voor(v) == "verplicht" else [TAB])
                        scherm, _ = self.speel([*toetsen, *regels, TAB, *fout, OK, *fout, OK])
                    beeld = next((b for b in reversed(scherm.beelden) if "Niet juist" in b), None)
                    if beeld is None:  # bv. "verplicht" klad dat dit klad niet aanvaardt: geen nakijken
                        continue
                    rijen = beeld.split("\n")
                    self.assertEqual(len(rijen), 30)
                    self.assertTrue(rijen[-1].startswith(" [Enter]"), rijen[-1])
                    boven = [i for i, r in enumerate(rijen) if "┌ Jouw klad" in r]
                    if not boven:
                        continue  # geen plaats (bv. naast de wijzerklok): dan geen kader
                    y, x = boven[0], rijen[boven[0]].index("┌")
                    breed = rijen[y].index("┐") - x + 1
                    for r in rijen[y + 1:y + 4]:
                        self.assertEqual((r[x], r[x + breed - 1]), ("│", "│"), r)
                    self.assertEqual(rijen[y + 4][x:x + breed], "└" + "─" * (breed - 2) + "┘")

    def test_hoofdmenu_uitleg_stopt_voor_de_avatar(self):
        """De uitleg in het hoofdmenu liep onder de avatar door ("vraagst▄"); nu stopt ze ervoor (met … als het moet)."""
        from leeravontuur.terminal import avatar as AV
        o = self.opslag(("Test", "5"))
        scherm, app = self.speel([*self.plusmin(), *"146", OK, ESC, ESC, ESC, ESC], opslag=o)
        menu = next(b for b in reversed(scherm.beelden) if "▶ Verder" in b).split("\n")
        tot = 120 - AV.BREEDTE - 3
        for regel in menu[6:14]:   # de avatar begint op rij 5, onder de week (1.4.0)
            self.assertEqual(regel[tot:tot + 2].strip(), "", regel)
        self.assertTrue(any("rekenen, meten en meetkunde" in r for r in menu))
        self.assertTrue(any("kast, badges en schermkleuren" in r for r in menu))

    def test_lege_regel_in_het_klad_gaat_terug_naar_het_antwoord(self):
        o = self.opslag(("Test", "5"))
        scherm, app = self.speel([*self.plusmin(), TAB, OK, *"146", OK, ESC, ESC, ESC, ESC, ESC], opslag=o)
        self.assertEqual(o.antwoorden(app.kind.id)[-1]["gegeven"], "146")

    def test_tweede_kans_halve_punten_en_herhaalbak(self):
        o = self.opslag(("Test", "5"))
        scherm, app = self.speel([*self.plusmin(), *"148", OK, *"146", OK, ESC, ESC, ESC, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Bij compenseren moest je 1 aftrekken"))  # het hulpje
        self.assertTrue(self.ergens(scherm, "Maak eens"))  # … klad (Tab): de regel loopt door
        rij = o.antwoorden(app.kind.id)[-1]
        self.assertEqual((rij["juist"], len(o.antwoorden(app.kind.id))), (1, 1))  # één antwoord, juist
        self.assertIn('"eerste_fout": "148"', rij["extra"])
        self.assertEqual(o.punten_saldo(app.kind.id), 5)  # de helft
        self.assertEqual(len(o.herhaalbak(app.kind.id)), 1)

    def test_twee_keer_fout_zo_kan_het(self):
        scherm, _ = self.speel([*self.plusmin(), *"148", OK, *"148", OK, ESC, ESC, ESC, ESC, ESC])
        beeld = next(b for b in scherm.beelden if "┤ Zo kan het ├" in b)
        self.assertIn("47 + 100 = 147", beeld)
        self.assertIn("147 − 1 = 146", beeld)

    def test_tips_getrapt(self):
        scherm, _ = self.speel([*self.plusmin(), F1, F1, F1, ESC, ESC, ESC, ESC, ESC])
        for n, tekst in ((1, "Maak er eerst een rond getal van"), (2, "Begin je klad zo: 47 + 100 = …"),
                         (3, "schrijf je eerste stap in het klad")):
            self.assertTrue(any(f"┤ Tip {n} van 3 " in b and staat_in(b, tekst) for b in scherm.beelden), n)

    def test_tips_draaien_rond(self):
        """#15: na de laatste tip (en de spiekbrief, #20) begint ? opnieuw bij de eerste."""
        scherm, _ = self.speel([*self.plusmin(), F1, F1, F1, F1, F1])  # 3 tips, de leerstof (hieronder), tip 1
        self.assertTrue(self.ergens(scherm, "Kijk in de leerstof hieronder"))
        tips = [b for b in scherm.beelden if "┤ Tip " in b]
        self.assertIn("┤ Tip 1 van 3 ", tips[-1])
        self.assertTrue(staat_in(tips[-1], "Maak er eerst een rond getal van"))

    def test_f1_geeft_de_volgende_tip(self):
        """#14: F1 geeft de volgende tip, ook in het klad (en typt daar niets)."""
        scherm, _ = self.speel([*self.plusmin(), curses.KEY_F1, TAB, curses.KEY_F1, ESC, ESC, ESC, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "Tip 2 van 3"))
        self.assertTrue(self.ergens(scherm, "[F1] tip"))

    def test_vraagteken_in_het_klad_is_gewoon_een_teken(self):
        """0.21.7: het kind schrijft ? in zijn klad als vraag aan zichzelf: geen tip, geen ✘ of !."""
        scherm, _ = self.speel([*self.plusmin(), TAB, *"47 + 99 = ?", OK, ESC, ESC, ESC, ESC, ESC])
        self.assertFalse(self.ergens(scherm, "Tip 1 van 3"))
        laatste = next(b for b in reversed(scherm.beelden) if "47 + 99 = ?" in b and "Wil je stoppen" not in b)
        self.assertTrue(staat_in(laatste, "Een vraag voor jezelf. Reken ze uit op een volgende regel."), laatste)
        self.assertFalse(staat_in(laatste, "Dit kan ik niet lezen"))
        scherm, _ = self.speel([*self.plusmin(), *"14?", ESC, ESC, ESC])  # in het antwoordvak: niets
        self.assertFalse(self.ergens(scherm, "Tip 1 van 3"))

    def test_tip_terwijl_je_in_het_klad_typt(self):
        """#15: F1 midden in een klad-regel geeft een tip, en de regel blijft staan."""
        scherm, _ = self.speel([*self.plusmin(), TAB, *"47 + 1", F1, ESC, ESC, ESC, ESC, ESC])
        laatste = next(b for b in reversed(scherm.beelden) if "47 + 1" in b)
        self.assertIn("Tip 1 van 3", laatste)

    def test_klik_op_het_klad(self):
        toetsen = self.plusmin()
        scherm, _ = self.speel([*toetsen, ("klik_op", ("focus", "klad")), *"1 + 1 = 2", OK])
        self.assertTrue(self.ergens(scherm, "✔ Deze regel klopt."))

    def test_ja_nee_zonder_tweede_kans(self):
        from leeravontuur.kern.onderwerp import Vraag
        from leeravontuur.kern.wiskunde import getallen as G
        v = Vraag(G.DEELBAARHEID.id, f"{G.DEELBAARHEID.id}:deelbaar:4677:3", "Is 4 677 deelbaar door 3? (ja of nee)",
                  "ja", data={"soort": "deelbaar", "onderwerp": "deelbaar door 3", "deler": 3, "n": 4677},
                  invoer="janee")
        o = self.opslag(("Test", "5"))
        scherm, app = self.speel([*self.vast(G.DEELBAARHEID, v), *"nee", OK, ESC, ESC, ESC, ESC, ESC], opslag=o)
        rij = o.antwoorden(app.kind.id)[-1]
        self.assertEqual(rij["juist"], 0)  # meteen nagekeken: bij ja of nee is een tweede kans raden
        self.assertTrue(self.ergens(scherm, "Niet juist"))

    def test_splitsen_eerst_het_klad(self):
        from decimal import Decimal
        from leeravontuur.kern.onderwerp import Vraag
        from leeravontuur.kern.wiskunde import hoofdrekenen as H
        v = Vraag(H.SPLITSEN.id, f"{H.SPLITSEN.id}:deel_splitsen:91:7", "91 : 7 =", Decimal(13),
                  data={"soort": "deel_splitsen", "a": "91", "f": "7", "op": ":", "delen": ["70", "21"],
                        "onderwerp": "deel_splitsen"})
        o = self.opslag(("Test", "5"))
        toetsen = [*self.vast(H.SPLITSEN, v), TAB, *"13", OK]  # het klad staat open: Tab = naar het antwoord
        scherm, app = self.speel(toetsen + [ESC] * 5, opslag=o)
        self.assertTrue(self.ergens(scherm, "Laat in je klad zien hoe je splitst"))
        self.assertEqual(o.antwoorden(app.kind.id), [])  # telt niet als poging
        toetsen += [*"70 : 7 = 10", OK, *"21 : 7 = 3", OK, TAB, OK]
        scherm, app = self.speel(toetsen + [ESC] * 5, opslag=o)
        self.assertEqual(o.antwoorden(app.kind.id)[-1]["juist"], 1)

    def test_elk_rekenonderwerp_past_met_het_klad_open(self):
        """In elk leerjaar: 6 klad-regels en 3 tips, en alles blijft binnen 80 × 24 (de knoppen blijven zichtbaar)."""
        import random
        from leeravontuur.kern.leerjaren import LEERJAREN
        from leeravontuur.kern.onderwerp import ONDERWERPEN
        for oid, o in ONDERWERPEN.items():
            if not o.klad:
                continue
            for jaar in LEERJAREN[:-1]:
                if not o.aangeboden(jaar):
                    continue
                v = next((v for v in (o.maak(jaar, rng=random.Random(z)) for z in range(40)) if o.klad_voor(v)), None)
                if v is None or v.invoer in INVOER_OBJECTEN:
                    continue
                with self.subTest(oid=oid, jaar=jaar, vraag=v.tekst):
                    from leeravontuur.kern.wiskunde.echt import MatenMetEcht
                    # Meten in het echt staat in Maten gemengd: daar is dan elke vraag een vraag in het echt
                    with mock.patch.object(o, "maak", return_value=v), mock.patch.object(MatenMetEcht, "KANS", 1):
                        regels = [k for _ in range(6) for k in [*"12 + 3 = 15", OK]]
                        toetsen = [*naar(o)] + ([] if o.klad_voor(v) == "verplicht" else [TAB])
                        scherm, _ = self.speel([*toetsen, *regels, F1, F1, F1])
                    beeld = next(b for b in reversed(scherm.beelden) if "Klad" in b).split("\n")
                    self.assertEqual(len(beeld), 30)
                    self.assertTrue(beeld[-1].startswith(" [Tab]"), beeld[-1])
                    tip = next(i for i, r in enumerate(beeld) if "Tip 3" in r)
                    self.assertLess(tip, 29)


TAB = 9
INVOER_OBJECTEN = {"rooster", "staart", "vraagstuk", "speur", "keuze", "balk", "veld", "coord", "wijzers", "lijn"}


class TestTypen(Basis):
    def test_broodkruimel_bij_een_nieuw_kind(self):
        """Een klik op "Wie ben jij?" terwijl je je naam typt: terug naar de keuze, nooit een fout."""
        scherm, app = self.speel([OK, ESC, ("klik_op", ("kruimel", 1)), ("klik_op", ("kruimel", 0)), *"Zoë", OK, OK,
                                  ESC, ESC],
                                 opslag=self.opslag(onboarding=False))
        self.assertTrue(self.ergens(scherm, "Hallo! Hoe heet je?"))
        self.assertEqual(app.kind.naam, "Zoë")

    def test_accenten_typen(self):
        scherm, app = self.speel([OK, ESC, *"Zoë", OK, OK, ESC, ESC], opslag=self.opslag(onboarding=False))
        self.assertEqual(app.kind.naam, "Zoë")

    def test_te_klein_venster(self):
        scherm, _ = self.speel([OK], hoogte=20, breedte=60)
        self.assertTrue(self.ergens(scherm, "te klein"))


PAD = {"/": 458, "Enter": 459, "Ctrl+Enter": 460, "Alt+Enter": 461, ".": 462, "*": 463, "-": 464, "+": 465}


class TestNumeriekKlavier(Basis):
    """Het numeriek klavier op Windows (#11): PDCurses geeft eigen codes voor / * - + . en Enter."""
    vast, plusmin = TestWerkwijze.vast, TestWerkwijze.plusmin

    def setUp(self):
        super().setUp()
        from leeravontuur.terminal import scherm
        patch = mock.patch.object(scherm, "KLAVIER", scherm.KLAVIER_PDCURSES)  # zoals op Windows
        patch.start()
        self.addCleanup(patch.stop)

    def toetsen(self, codes):
        s = Scherm(NepScherm(codes), Instellingen(), kleuren=False)
        return [s.toets() for _ in codes]

    def test_tekens_en_enter(self):
        from leeravontuur.terminal.scherm import ENTER, teken_van
        uit = self.toetsen([PAD[t] for t in "/*-+."])
        self.assertEqual([teken_van(k) for k in uit], list("/*-+."))
        for k in self.toetsen([PAD["Enter"], PAD["Ctrl+Enter"], PAD["Alt+Enter"]]):
            self.assertIn(k, ENTER)

    def test_menu_en_klad_met_het_numeriek_klavier(self):
        """Enter van het klavier kiest in de menu's; + en - komen in het klad; Enter kijkt het antwoord na."""
        o = self.opslag(("Test", "5"))
        toetsen = [*self.plusmin()]
        toetsen[:2] = [PAD["Enter"], PAD["Enter"]]  # startscherm en "Wie ben jij?"
        toetsen += [TAB, *"47 ", PAD["+"], *" 100 = 147", PAD["Enter"], *"147 ", PAD["-"], *" 1 = 146",
                    PAD["Enter"], TAB, *"146", PAD["Enter"]]
        scherm, app = self.speel(toetsen + [ESC] * 5, opslag=o)
        self.assertTrue(self.ergens(scherm, "147 − 1 = 146"))
        rij = o.antwoorden(app.kind.id)[-1]
        self.assertEqual(rij["juist"], 1)
        self.assertIn('"klad_ok": true', rij["extra"])

    def test_elders_ongewijzigd(self):
        """Op Linux en macOS (ncurses) blijven die codes wat ze zijn."""
        from leeravontuur.terminal import scherm
        with mock.patch.object(scherm, "KLAVIER", {}):
            self.assertEqual(self.toetsen([463, 459]), [463, 459])

    def test_linux_op_naam(self):
        """ncurses: het klavier in toepassingsmodus geeft extra toetsen (code boven KEY_MAX) met een naam."""
        from leeravontuur.terminal import scherm
        from leeravontuur.terminal.scherm import teken_van
        namen = {583: b"kpADD", 585: b"kpDIV", 587: b"kpMUL", 588: b"kpSUB", 586: b"kpDOT", 600: b"kRIT5"}
        with mock.patch.object(scherm, "KLAVIER", {}), \
                mock.patch.object(scherm.curses, "keyname", side_effect=lambda k: namen[k]):
            uit = self.toetsen([583, 585, 587, 588, 586, 600])
        self.assertEqual([teken_van(k) for k in uit[:5]], list("+/*-."))
        self.assertEqual(uit[5], 600)  # een andere extra toets (Ctrl+pijl) blijft wat hij is


class TestMenuToetsen(unittest.TestCase):
    """Het menu met lettertoetsen per keuze (de onderwerpenlijst): de aanroeper bepaalt de toetsen."""

    OPTIES = [("Tafels", ""), ("Gemengd", ""), ("Hoeken", "")]
    TOETSEN = [[("Enter", "reeks"), ("v", "vrij"), ("s", "leerstof"), ("t", "60 s"), ("z", "20 sommen")],
               [("Enter", "20 sommen"), ("z", "20 sommen")],   # bv. zonder zichtbare timer
               [("Enter", "reeks"), ("v", "vrij"), ("s", "leerstof")]]

    def menu(self, toetsen, met_toetsen=True, **inst):
        win = NepScherm(toetsen)
        s = Scherm(win, Instellingen(**inst), kleuren=False)
        try:
            return s.menu([NAAM, "Hoofdrekenen"], "Wat wil je oefenen?", self.OPTIES,
                          toetsen=self.TOETSEN if met_toetsen else None), win
        except (ToetsenOp, SystemExit):  # SystemExit: Esc op het titelscherm sluit het programma
            return "op", win

    def test_hoofdletter_en_kleine_letter(self):
        self.assertEqual(self.menu(["v"])[0], (0, "v"))
        self.assertEqual(self.menu(["V"])[0], (0, "v"))
        self.assertEqual(self.menu(["j", "Z"])[0], (1, "z"))

    def test_letter_die_niet_geldt_doet_niets(self):
        self.assertEqual(self.menu(["j", "v"])[0], "op")      # Gemengd heeft geen V
        self.assertEqual(self.menu(["h", "x", "\n"])[0], (0, "Enter"))

    def test_enter_cijfer_en_klik_zijn_enter(self):
        self.assertEqual(self.menu(["\n"])[0], (0, "Enter"))
        self.assertEqual(self.menu(["3"])[0], (2, "Enter"))
        self.assertEqual(self.menu([("klik_op", ("kies", 1))])[0], (1, "Enter"))

    def test_voetregel_volgt_de_markering_en_is_klikbaar(self):
        _, win = self.menu(["j"])
        voet = [b.splitlines()[-1] for b in win.beelden]
        self.assertIn("[V] vrij", voet[0])
        self.assertIn("[T] 60 s", voet[0])
        self.assertNotIn("[V]", voet[1])
        self.assertIn("[Enter] 20 sommen", voet[1])
        self.assertEqual(self.menu([("klik_op", ord("v"))])[0], (0, "v"))  # de knop [V] in de voetregel

    def test_langste_voetregel_past_met_esc(self):
        _, win = self.menu([])
        voet = win.beelden[0].splitlines()[-1]
        for knop in ("[Enter] reeks", "[V] vrij", "[S] leerstof", "[T] 60 s", "[Z] 20 sommen", "[Esc] terug"):
            self.assertIn(knop, voet)
        self.assertLessEqual(len(voet.rstrip()), 79)

    def test_eenvoudige_tekens(self):
        _, win = self.menu([], ascii=True)
        self.assertTrue(all(ord(c) < 128 for c in win.beelden[0]))

    def test_zonder_toetsen_zoals_vroeger(self):
        self.assertEqual(self.menu(["2"], met_toetsen=False)[0], 1)
        self.assertEqual(self.menu(["v"], met_toetsen=False)[0], "op")
        _, win = self.menu([], met_toetsen=False)
        self.assertIn("[↑↓] kiezen", win.beelden[0].splitlines()[-1])


if __name__ == "__main__":
    unittest.main()
