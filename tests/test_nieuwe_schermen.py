"""Schermen 1.0, fase 7b (0.37.0): de schakelaar "Nieuwe schermen" per kind (Instellingen.nieuwe_schermen).
Standaard aan (de vader, 5/12); de ouder zet hem uit bij Ouders › Kinderen › kind › Weergave. LEERAVONTUUR_BETA=1
geeft altijd de nieuwe schermen, LEERAVONTUUR_BETA=0 altijd de oude. Bewaard in de instellingen van het kind (JSON):
geen migratie, een kind van vroeger (zonder het veld) krijgt de nieuwe schermen."""

import curses
import json
from types import SimpleNamespace

from leeravontuur.kern.instellingen import Instellingen
from leeravontuur.terminal import beta
from leeravontuur.terminal.curriculum.taal import ZINSONTLEDING
from leeravontuur.terminal.oefenaar import Oefenaar
from leeravontuur.terminal.schermen import eenheden as EH

try:
    from .test_beta import MetBeta
    from .test_ouder import WW, OuderBasis
    from .test_schermen import ESC, OK, naar
    from .test_taal_scherm import OMA, OMA_JUIST, ONDERWERP, vaste_zin
except ImportError:  # ook zo te starten: python -m unittest discover -s tests
    from test_beta import MetBeta
    from test_ouder import WW, OuderBasis
    from test_schermen import ESC, OK, naar
    from test_taal_scherm import OMA, OMA_JUIST, ONDERWERP, vaste_zin

VAK = "╭─┤ Vraag"  # alleen de nieuwe schermen tekenen vakken
NIEUWE_SCHERMEN = 7  # de plaats in de lijst Weergave


def app_met(aan):
    return SimpleNamespace(inst=Instellingen(nieuwe_schermen=aan))


class TestDeKeuze(OuderBasis):

    def test_standaard_aan_ook_voor_een_kind_van_vroeger(self):
        self.assertTrue(Instellingen().nieuwe_schermen)
        o = self.opslag(("Test", "5"))
        kind = o.kinderen()[0]
        data = json.loads(o.con.execute("SELECT data FROM instellingen WHERE kind_id = ?", (kind.id,)).fetchone()[0])
        data.pop("nieuwe_schermen", None)  # zoals bewaard door een versie van voor 0.37.0
        with o.con:
            o.con.execute("UPDATE instellingen SET data = ? WHERE kind_id = ?", (json.dumps(data), kind.id))
        self.assertTrue(o.instellingen_van(kind.id).nieuwe_schermen)
        self.assertIs(Instellingen(nieuwe_schermen="ja").gecontroleerd().nieuwe_schermen, True)  # ongeldig: standaard

    def test_de_variabele_gaat_voor_de_keuze(self):
        for aan in (True, False):
            with MetBeta(""):
                self.assertIs(beta.oefenaar_klasse(ZINSONTLEDING, app_met(aan)), beta.BetaOefenaar if aan else Oefenaar)
                self.assertIs(EH.maten_klasse(app_met(aan)), EH.BetaMatenOefenaar if aan else EH.MatenOefenaar)
            with MetBeta("1"):
                self.assertIs(beta.oefenaar_klasse(ZINSONTLEDING, app_met(aan)), beta.BetaOefenaar)
                self.assertIs(EH.maten_klasse(app_met(aan)), EH.BetaMatenOefenaar)
            with MetBeta(None):
                self.assertIs(beta.oefenaar_klasse(ZINSONTLEDING, app_met(aan)), Oefenaar)
                self.assertIs(EH.maten_klasse(app_met(aan)), EH.MatenOefenaar)

    def oefen(self, o):
        with MetBeta(""), vaste_zin(OMA):
            return self.speel([*naar(ONDERWERP, "Enter"), *OMA_JUIST, *[ESC] * 6], opslag=o)

    def test_het_kind_oefent_standaard_op_de_nieuwe_schermen(self):
        o = self.met_wachtwoord(("Test", "5"))
        scherm, app = self.oefen(o)
        self.assertTrue(self.ergens(scherm, VAK))
        self.assertTrue(self.ergens(scherm, "Elk zinsdeel juist, meteen!"))
        self.assertEqual(len(app.opslag.antwoorden(app.kind.id)), 1)

    def test_de_ouder_zet_ze_uit_en_weer_aan(self):
        o = self.met_wachtwoord(("Test", "5"))
        weergave = [OK, "3", *WW, OK, "3", "1", ("klik_op", ("kies", 2)), ("klik_op", ("kies", NIEUWE_SCHERMEN)),
                    *[ESC] * 6]
        with MetBeta(""):
            scherm, _ = self.speel(weergave, opslag=o)
        self.assertTrue(self.ergens(scherm, "Nieuwe schermen"))
        self.assertTrue(self.ergens(scherm, "uit (de oude schermen)"))
        self.assertFalse(o.instellingen_van(o.kinderen()[0].id).nieuwe_schermen)
        scherm, _ = self.oefen(o)
        self.assertFalse(self.ergens(scherm, VAK))  # het oude scherm
        self.assertTrue(self.ergens(scherm, "Elk zinsdeel juist, meteen!"))
        with MetBeta(""):
            self.speel(weergave, opslag=o)
        self.assertTrue(o.instellingen_van(o.kinderen()[0].id).nieuwe_schermen)
        scherm, _ = self.oefen(o)
        self.assertTrue(self.ergens(scherm, VAK))

    def test_alleen_voor_dat_kind(self):
        o = self.met_wachtwoord(("Ander", "4"), ("Test", "5"))
        with MetBeta(""):  # Wie ben jij?: 1 Ander, 2 Test, 3 Nieuw kind, 4 Ouders
            self.speel([OK, "4", *WW, OK, "3", "1", ("klik_op", ("kies", 2)), ("klik_op", ("kies", NIEUWE_SCHERMEN)),
                        *[ESC] * 6], opslag=o)
        ander, test = (o.instellingen_van(k.id) for k in o.kinderen())
        self.assertEqual((ander.nieuwe_schermen, test.nieuwe_schermen), (False, True))


class TestHerhalenEnGemengd(OuderBasis):
    """0.37.1: Herhalen en Gemengd oefenen gebruiken ook de nieuwe schermen (beta.oefenaar_voor), met dezelfde
    bewaarde antwoorden als de oude schermen."""

    VELDEN = ("vaardigheid", "vraag", "gegeven", "juist", "diagnose", "hulp", "extra", "verwacht", "modus")

    def bewaard(self, o):
        kind = o.kinderen()[0]
        return ([{k: r[k] for k in self.VELDEN} for r in o.antwoorden(kind.id)],
                sorted((i["onderwerp"], i["bak"]) for i in o.herhaalbak(kind.id)))

    def herhalen(self, aan):
        from datetime import datetime, timedelta
        from decimal import Decimal
        from unittest import mock
        import random
        from leeravontuur.kern import herhaling, klok
        from leeravontuur.kern.wiskunde import eenheden as E
        try:
            from .test_schermen import hm
        except ImportError:
            from test_schermen import hm
        o = self.met_wachtwoord(("Test", "5"))
        kind = o.kinderen()[0]
        klok.zet(datetime.now().astimezone() - timedelta(days=1))
        herhaling.fout(o, kind.id, E.OMZETTEN.id, "km>m", {"van": "km", "naar": "m", "tabel": False})
        herhaling.fout(o, kind.id, "wiskunde.hoofdrekenen.tafels", "tafel 7", {"tafel": 7, "onderwerp": "tafel 7"})
        klok.zet(None)
        vast = E.Omzetting(E.LENGTE, "km", "m", Decimal(2))
        random.seed(3)
        with MetBeta(aan), mock.patch.object(E, "maak_herhaling", return_value=vast):
            # een lege Enter telt niet ("Typ eerst je antwoord."): zo komt 630 zeker bij de tafelvraag (7 × 90)
            scherm, _ = self.speel([OK, OK, hm("Herhalen"), "1", *"2000", OK, OK, OK, OK, *"630", OK, OK, OK, OK,
                                    ESC, ESC, ESC], opslag=o)
        self.assertFalse(self.ergens(scherm, "Oei, er ging iets mis"))
        return scherm, self.bewaard(o)

    def test_herhalen(self):
        nieuw_scherm, nieuw = self.herhalen("")
        self.assertTrue(self.ergens(nieuw_scherm, VAK))
        self.assertTrue(self.ergens(nieuw_scherm, "Je herhaalde 2 vragen"))
        self.tearDown()
        self.setUp()
        oud_scherm, oud = self.herhalen(None)
        self.assertFalse(self.ergens(oud_scherm, VAK))
        self.assertEqual(len(nieuw[0]), 2)
        self.assertEqual(nieuw, oud)

    def gemengd(self, aan):
        from unittest import mock
        from leeravontuur.kern import reeks
        try:
            from . import test_gemengd as TG
        except ImportError:
            import test_gemengd as TG
        b = TG.Basis()
        b.opslag, b.met_wachtwoord = self.opslag, self.met_wachtwoord
        o = b.met_oefeningen()
        keuze = [(TG.HOOFDREKENEN, TG.TAFELS), (TG.METEN, TG.MATEN), (TG.HOOFDREKENEN, TG.TAFELS)]
        plan = b.vast_plan(o, keuze)
        a, m, _ = (TG.antwoord(rv) for rv in plan.vragen)
        with MetBeta(aan), mock.patch.object(reeks, "gemengd_plan", return_value=plan):
            scherm, _ = self.speel([*TG.NAAR_GEMENGD, OK, *a, OK, OK, *m, OK, OK, *"0", OK, *"0", OK, OK,
                                    ESC, ESC, ESC], opslag=o)
        self.assertFalse(self.ergens(scherm, "Oei, er ging iets mis"))
        return scherm, self.bewaard(o)

    def test_gemengd_oefenen(self):
        nieuw_scherm, nieuw = self.gemengd("")
        self.assertTrue(self.ergens(nieuw_scherm, VAK))
        self.assertTrue(self.ergens(nieuw_scherm, "┤ Hoofdrekenen · Tafels ├"))  # het thema in de rand van Vraag
        self.assertTrue(self.ergens(nieuw_scherm, "Per thema: Hoofdrekenen 1/2 · Meten 1/1"))
        self.tearDown()
        self.setUp()
        oud_scherm, oud = self.gemengd(None)
        self.assertFalse(self.ergens(oud_scherm, VAK))
        self.assertGreaterEqual(len([r for r in nieuw[0] if r["modus"] == "gemengd"]), 3)
        self.assertEqual(nieuw, oud)


class TestGemengdNazicht(OuderBasis):
    """0.37.2: het nazicht van Gemengd oefenen op de nieuwe schermen (80×24), vergeleken met wat het oude scherm
    toonde: de punten blijven in de regel Reeks, het onderwerp valt nooit weg uit de rand van Vraag, en na het
    nakijken staan het oordeel en de hele uitleg er (ook bij een hoog model: schatkaart, klok, schatten)."""

    def gemengd(self, vids, toetsen, midden=False):
        """midden = de vraag is nog niet nagekeken: Esc vraagt eerst "Wil je stoppen?" (Enter = ja)."""
        from unittest import mock
        from leeravontuur.kern import reeks
        try:
            from . import test_gemengd as TG
        except ImportError:
            import test_gemengd as TG
        b = TG.Basis()
        b.opslag, b.met_wachtwoord = self.opslag, self.met_wachtwoord
        o = b.met_oefeningen(*dict.fromkeys(vids))
        plan = b.vast_plan(o, [(".".join(v.split(".")[:2]), v) for v in vids])
        a = [TG.antwoord(rv) for rv in plan.vragen]
        with MetBeta("1"), mock.patch.object(reeks, "gemengd_plan", return_value=plan):
            scherm, _ = self.speel([*TG.NAAR_GEMENGD, OK, *toetsen(a), *([ESC, curses.KEY_LEFT, OK] if midden else []), *[ESC] * 8],
                                   opslag=o)
        self.assertFalse(self.ergens(scherm, "Oei, er ging iets mis"))
        return scherm

    def test_de_punten_blijven_in_de_regel_reeks(self):
        scherm = self.gemengd(["wiskunde.hoofdrekenen.tafels"] * 20,
                              lambda a: [k for i in range(6) for k in [*a[i], OK, OK]], midden=True)
        self.assertTrue(any("✔✔✔✔✔✔◉" in b and "punten +" in b and "6 op rij" in b for b in scherm.beelden))

    def test_het_onderwerp_valt_nooit_weg(self):
        scherm = self.gemengd(["wiskunde.hoofdrekenen.splitsen"] * 2, lambda a: [], midden=True)
        self.assertTrue(self.ergens(scherm, "┤ 1/2 · Slim × en : (splitsen) ├"))  # naast het klad: links in de rand

    def test_schatkaart_het_oordeel_en_de_uitleg(self):
        scherm = self.gemengd(["wiskunde.meetkunde.coordinaten"] * 2, lambda a: ["1", OK, "1", OK])
        self.assertTrue(self.ergens(scherm, "✘ Niet juist. Het juiste antwoord is"))
        self.assertTrue(self.ergens(scherm, "Eerst de kolom (de letter onderaan)"))
        self.assertFalse(self.ergens(scherm, "│  …"))  # vroeger: één rij "…" onder de schatkaart

    def test_klok_de_uitleg_naast_de_klok(self):
        scherm = self.gemengd(["wiskunde.eenheden.klok"] * 2, lambda a: ["1", OK, "1", OK])
        self.assertTrue(self.ergens(scherm, "Zo kan het:"))
        self.assertTrue(self.ergens(scherm, "Is het 's avonds? Dan"))
        self.assertFalse(self.ergens(scherm, "│  …"))

    def test_schatten_de_hele_uitleg(self):
        scherm = self.gemengd(["wiskunde.vraagstukken.schatten"] * 2, lambda a: ["1", OK])
        self.assertTrue(self.ergens(scherm, "Controle: In één wagentje"))
        self.assertFalse(self.ergens(scherm, "│  …"))
