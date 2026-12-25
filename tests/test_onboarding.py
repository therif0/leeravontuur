"""De eerste start (kern/onboarding.py, terminal/schermen/onboarding.py).

De regels die dit bewaakt: alleen een lege installatie krijgt de eerste start; overslaan kan altijd en werkt zoals
vroeger; ouder/leraar kiest eerst het wachtwoord en maakt dan de kinderen; een nieuw kind krijgt één keer *Wat vind
je moeilijk?*, en dat komt klaar te staan in Gemengd oefenen; ook een bestaande installatie en elk bestaand kind krijgen ze, tot ze gedaan zijn.
"""

import unittest
from dataclasses import replace

from leeravontuur import NAAM
from leeravontuur.kern import onboarding as OB
from leeravontuur.kern import wachtwoord
from leeravontuur.kern.instellingen import Instellingen
from leeravontuur.kern.opslag import Opslag

from tests.test_ouder import WW, OuderBasis
from tests.test_schermen import ESC, OK, staat_in


class TestKern(unittest.TestCase):
    def test_elke_installatie_tot_ze_gedaan_is(self):
        o = Opslag()
        self.assertTrue(OB.nodig(o))
        o.nieuw_kind("Lien", "5")
        o.zet_ouder_wachtwoord(wachtwoord.maak("geheim1"))
        self.assertTrue(OB.nodig(o))          # ook een bestaande installatie
        OB.klaar(o)
        self.assertFalse(OB.nodig(o))

    def test_rol_en_woorden(self):
        o = Opslag()
        self.assertEqual(OB.rol(o), OB.OUDER)
        OB.zet_rol(o, OB.LERAAR)
        self.assertEqual(OB.woorden(o)["kinderen"], "je leerlingen")
        OB.zet_rol(o, "iets anders")
        self.assertEqual(OB.rol(o), OB.LERAAR)

    def test_moeilijk(self):
        alle = ["a", "b", "c"]
        self.assertEqual(OB.zet_moeilijk(Instellingen(), ["c", "a"], alle),
                         {"moeilijk": ["a", "c"], "moeilijk_klaar": True, "gemengd_themas": ["a", "c"]})
        uit = OB.zet_moeilijk(Instellingen(moeilijk=["a"], gemengd_themas=["a"]), [], alle)
        self.assertEqual((uit["moeilijk"], uit["gemengd_themas"]), ([], None))   # alles uitvinken kan
        self.assertEqual(OB.zet_moeilijk(Instellingen(), [], alle), {"moeilijk": [], "moeilijk_klaar": True})
        self.assertIsNone(OB.zet_moeilijk(Instellingen(), alle, alle)["gemengd_themas"])

    def test_elk_kind_krijgt_de_vraag_een_keer(self):
        self.assertTrue(OB.moeilijk_vragen(Instellingen()))          # ook een bestaand kind
        self.assertFalse(OB.moeilijk_vragen(Instellingen(moeilijk_klaar=True)))
        i = Instellingen(moeilijk="kapot", moeilijk_klaar="ja").gecontroleerd()
        self.assertEqual((i.moeilijk, i.moeilijk_klaar), ([], False))


class TestScherm(OuderBasis):
    def leeg(self):
        return self.opslag(onboarding=False)

    def test_later_werkt_zoals_vroeger_en_komt_terug(self):
        o = self.leeg()
        scherm, app = self.speel([OK, ESC, *"Zoë", OK, OK, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, f"Welkom bij {NAAM}!"))
        self.assertEqual([k.naam for k in o.kinderen()], ["Zoë"])
        self.assertIsNone(o.ouder_wachtwoord())
        self.assertTrue(OB.nodig(o))                     # Esc = later
        scherm, _ = self.speel([OK, ESC, ESC], opslag=o)  # bij de volgende start: weer het welkom
        self.assertTrue(self.ergens(scherm, f"Welkom bij {NAAM}!"))

    def test_overgeslagen_vragen_komen_terug_na_de_eerste_start(self):
        """1.2.0: een kind dat eerder alleen begon en de vragen oversloeg, krijgt ze na de eerste start van ouder/leraar
        nog een keer; wie wel antwoordde, niet."""
        o = self.opslag(("Lien", "5"), ("Sem", "5"), onboarding=False)
        lien, sem = o.kinderen()
        for kind, moeilijk, instap in ((lien, [], {}), (sem, ["wiskunde.breuken"], {"x": {"staat": "bijna"}})):
            o.bewaar_instellingen(kind.id, replace(o.instellingen_van(kind.id), moeilijk=moeilijk, moeilijk_klaar=True,
                                                   instap=instap, instap_klaar=True))
        OB.klaar(o)
        self.assertEqual([(o.instellingen_van(k.id).moeilijk_klaar, o.instellingen_van(k.id).instap_klaar)
                          for k in (lien, sem)], [(False, False), (True, True)])
        self.assertEqual(o.instellingen_van(sem.id).moeilijk, ["wiskunde.breuken"])

    def test_bestaande_installatie_vraagt_eerst_het_wachtwoord(self):
        o = self.opslag(("Lien", "5"), onboarding=False)
        o.zet_ouder_wachtwoord(wachtwoord.maak(WW))
        # een kind kent het wachtwoord niet: 3 keer fout = later, oefenen gaat gewoon
        fout = [*"fout1", OK] * 3
        scherm, _ = self.speel([OK, OK, *fout, OK, OK, ESC], opslag=o)
        self.assertTrue(OB.nodig(o))
        # ouder/leraar: het wachtwoord, leraar, de bestaande kinderen, klaar
        scherm, _ = self.speel([OK, OK, *WW, OK, "2", "2", OK], opslag=o)
        self.assertFalse(OB.nodig(o))
        self.assertEqual(OB.rol(o), OB.LERAAR)
        self.assertTrue(self.ergens(scherm, "Wie oefent: Lien."))
        self.assertTrue(wachtwoord.controleer(WW, o.ouder_wachtwoord()))  # het wachtwoord bleef

    def test_ouder_stelt_in(self):
        o = self.leeg()
        toetsen = [OK, OK,               # titelscherm, welkom: Enter = instellen
                   "1",                  # een ouder
                   *WW, OK, *WW, OK,     # het wachtwoord, twee keer
                   *"Lien", OK, OK,      # het eerste kind, 5de leerjaar
                   "1",                  # nog een kind
                   *"Bram", OK, OK,
                   "2",                  # klaar
                   OK]                   # het overzicht
        scherm, app = self.speel(toetsen, opslag=o)
        self.assertEqual(sorted(k.naam for k in o.kinderen()), ["Bram", "Lien"])
        self.assertTrue(wachtwoord.controleer(WW, o.ouder_wachtwoord()))
        self.assertEqual(OB.rol(o), OB.OUDER)
        self.assertTrue(self.ergens(scherm, f"{NAAM} is ingesteld."))
        self.assertTrue(self.ergens(scherm, "Wie oefent: Lien, Bram."))
        self.assertTrue(self.ergens(scherm, "Wie ben jij?"))
        self.assertTrue(all(OB.moeilijk_vragen(o.instellingen_van(k.id)) for k in o.kinderen()))

    def test_leraar_woorden(self):
        o = self.leeg()
        scherm, _ = self.speel([OK, OK, "2", *WW, OK, *WW, OK, *"Sem", OK, OK], opslag=o)
        self.assertEqual(OB.rol(o), OB.LERAAR)
        self.assertTrue(self.ergens(scherm, "Nog een leerling toevoegen"))

    def test_het_kind_kiest_wat_moeilijk_is(self):
        o = self.opslag(("Lien", "5", {"moeilijk_klaar": False}))
        scherm, app = self.speel([OK, OK, OK, " ", OK, OK, ESC], opslag=o)   # niets nog niet geleerd, één moeilijk
        self.assertTrue(self.ergens(scherm, "wat vind je nog moeilijk?"))
        inst = o.instellingen_van(o.kinderen()[0].id)
        self.assertEqual(len(inst.moeilijk), 1)
        self.assertTrue(inst.moeilijk_klaar)
        self.assertEqual(inst.gemengd_themas, inst.moeilijk)
        # ouder/leraar ziet het bij Kinderen › het kind
        o.zet_ouder_wachtwoord(wachtwoord.maak(WW))
        scherm2, _ = self.speel([OK, "3", *WW, OK, "3", "1", ESC, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm2, "Lien vindt moeilijk: "))
        # de volgende keer vraagt het niets meer
        scherm, _ = self.speel([OK, OK, ESC], opslag=o)
        self.assertFalse(self.ergens(scherm, "vind je nog moeilijk?"))

    def test_esc_slaat_de_vraag_over(self):
        o = self.opslag(("Lien", "5", {"moeilijk_klaar": False}))
        self.speel([OK, OK, ESC, ESC, ESC], opslag=o)   # twee vragen overslaan, dan stoppen
        inst = o.instellingen_van(o.kinderen()[0].id)
        self.assertEqual((inst.moeilijk, inst.moeilijk_klaar), ([], True))

    def test_een_kind_dat_al_antwoordde_krijgt_de_vraag_niet(self):
        o = self.opslag(("Lien", "5"))
        scherm, _ = self.speel([OK, OK, ESC], opslag=o)
        self.assertFalse(self.ergens(scherm, "vind je nog moeilijk?"))
        self.assertTrue(any(staat_in(b, "Hallo Lien!") for b in scherm.beelden))


if __name__ == "__main__":
    unittest.main()
