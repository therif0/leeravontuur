"""Schermen 1.0, fase 7b (0.37.0): de schakelaar "Nieuwe schermen" per kind (Instellingen.nieuwe_schermen).
Standaard aan (de vader, 5/12); de ouder zet hem uit bij Ouders › Kinderen › kind › Weergave. LEERAVONTUUR_BETA=1
geeft altijd de nieuwe schermen, LEERAVONTUUR_BETA=0 altijd de oude. Bewaard in de instellingen van het kind (JSON):
geen migratie, een kind van vroeger (zonder het veld) krijgt de nieuwe schermen."""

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
