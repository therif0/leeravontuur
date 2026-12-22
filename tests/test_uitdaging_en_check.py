"""De korte check na 6 weken en de uitdaging (stap 3, deel 2; 1.0.11), allebei via ▶ Verder.

De regels die dit bewaakt: de check komt pas 6 weken na de vorige meting, alleen voor wat het kind intussen oefende, en
na "Nu niet" een week niet meer; het kind ziet hoe het groeide, zonder score en zonder dat achteruitgaan als falen
klinkt; een uitdaging komt pas als het kind Heel moeilijk beheerst; Verder onderbreekt nooit een oefening die nog bezig
is; en nee zeggen brengt het kind gewoon verder.
"""

import curses
import json
import unittest
from datetime import date, timedelta
from unittest import mock

from leeravontuur.kern import gebruikslog as GL
from leeravontuur.kern import instaptoets as IT
from leeravontuur.kern import klok
from leeravontuur.kern import voor_jou as VJ
from leeravontuur.kern import voorstel as VS
from leeravontuur.kern.instellingen import Instellingen
from leeravontuur.terminal import curriculum as CU
from leeravontuur.terminal.schermen import instaptoets as S

from tests.test_ouder import OuderBasis
from tests.test_schermen import ESC, OK
from tests.test_voorstel import BREUKEN, antwoorden

D = date(2026, 12, 22)
VAKKEN = [("w", [("a", ["a1"]), ("b", ["b1"])]), ("t", [("c", ["c1"]), ("d", ["d1"]), ("e", ["e1"])])]


def gemeten(dagen, staat=VJ.OEFENEN):
    return {"staat": staat, "dag": (D - timedelta(days=dagen)).isoformat()}


class TestCheckKern(unittest.TestCase):
    def check(self, instap, tel, later=""):
        return IT.check(VAKKEN, instap, lambda dag: tel, later, D)

    def test_pas_na_6_weken_en_alleen_wat_geoefend_is(self):
        self.assertIsNone(self.check({"a": gemeten(41)}, {"a1": 50}))
        self.assertIsNone(self.check({"a": gemeten(42)}, {"a1": 7}))
        self.assertIsNone(self.check({}, {"a1": 50}))                       # nooit een instaptoets: niets te vergelijken
        self.assertEqual(self.check({"a": gemeten(42), "b": gemeten(90)}, {"a1": 8}), ("w", ["a"]))

    def test_het_vak_met_de_meeste_domeinen(self):
        alles = {t: gemeten(50) for t in "abcde"}
        self.assertEqual(self.check(alles, dict.fromkeys(["a1", "b1", "c1", "d1", "e1"], 9)), ("t", ["c", "d", "e"]))

    def test_hoogstens_5_domeinen_de_meest_geoefende(self):
        vak = [("w", [(f"t{i}", [f"o{i}"]) for i in range(8)])]
        tel = {f"o{i}": 10 + i for i in range(8)}
        uit = IT.check(vak, {f"t{i}": gemeten(50) for i in range(8)}, lambda d: tel, "", D)
        self.assertEqual(uit, ("w", ["t3", "t4", "t5", "t6", "t7"]))

    def test_later(self):
        instap, tel = {"a": gemeten(60)}, {"a1": 20}
        self.assertEqual(IT.check_later(D), "2026-12-29")
        self.assertIsNone(self.check(instap, tel, "2026-12-29"))
        self.assertIsNotNone(self.check(instap, tel, "2026-12-22"))
        self.assertIsNotNone(self.check(instap, tel, "geen datum"))

    def test_vreemde_waarden(self):
        for fout in ({"dag": "2026-01-01"}, {"staat": "raar", "dag": "2026-01-01"}, {"staat": "bijna", "dag": 7}, {}):
            self.assertIsNone(self.check({"a": fout}, {"a1": 50}))
        self.assertEqual(Instellingen(check_later=3).gecontroleerd().check_later, "")

    def test_groei_zonder_score_en_zonder_falen(self):
        self.assertEqual(IT.groei(VJ.OEFENEN, VJ.STAAT_BEHEERST), ("✔ van nog oefenen naar sterk", "goed"))
        alle = (VJ.OEFENEN, VJ.STAAT_BIJNA, VJ.STAAT_BEHEERST)
        for oud in alle:
            for nieuw in alle:
                tekst, rol = IT.groei(oud, nieuw)
                self.assertFalse(any(c.isdigit() or c == "✘" for c in tekst))
                self.assertNotEqual(rol, "fout")
                self.assertEqual(IT.gegroeid(oud, nieuw), "van" in tekst)


class TestUitdagingKern(unittest.TestCase):
    def test_alleen_op_heel_moeilijk(self):
        themas, jaar = [("a", "A", ["a1", "a2"])], {"a": "4"}
        self.assertEqual(VS.beheerst_heel_moeilijk(themas, {("a1", "6"): (10, 9), ("a2", "6"): (10, 8)}, jaar), ["a"])
        self.assertEqual(VS.beheerst_heel_moeilijk(themas, {("a1", "6"): (19, 19)}, jaar), [])
        self.assertEqual(VS.beheerst_heel_moeilijk(themas, {("a1", "6"): (20, 16)}, jaar), [])
        self.assertEqual(VS.beheerst_heel_moeilijk(themas, {("a1", "5"): (50, 50)}, jaar), [])

    def test_elke_uitdaging_bestaat(self):
        self.assertEqual(set(CU.UITDAGING), {d.id for _, d, _ in CU.gemengd_themas()})
        for domein, (id_, modus) in CU.UITDAGING.items():
            o = CU.zoek(id_)
            self.assertIn(modus, o.modi, domein)
            self.assertTrue(modus != "reeks" or CU.domein_van(o).id != domein, domein)


class TestScherm(OuderBasis):
    def kind(self, af=True, oefening="wiskunde.breuken.herkennen", **velden):
        o = self.opslag(("Lien", "5", velden))
        kind = o.kinderen()[0]
        if oefening:
            o.zet_algemeen(f"laatste_oefening:{kind.id}", json.dumps(
                {"onderwerp": "oefenaar", "vaardigheid": oefening, "vorm": "reeks", "niveau": 1, "af": af}))
        return o, kind

    def vroeger(self, staat=VJ.OEFENEN):
        dag = (klok.nu() - timedelta(days=50)).date().isoformat()
        return {"wiskunde.breuken": {"staat": staat, "dag": dag}}

    def test_check_via_verder_en_zo_ben_je_gegroeid(self):
        o, kind = self.kind(instap=self.vroeger())
        antwoorden(o, kind, BREUKEN, "5", 5, 4)
        # de tafels als vragen, zodat elk antwoord een getal is; de uitslag ligt vast
        een = [("wiskunde.breuken", "Breuken", ["wiskunde.hoofdrekenen.tafels"])]
        with mock.patch.object(IT, "staat", lambda goed: VJ.STAAT_BEHEERST), \
                mock.patch.object(S, "domeinen", lambda vak: een):
            scherm, _ = self.speel([OK, OK, OK, curses.KEY_LEFT, OK, *["0", OK, OK] * 3, OK, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "korte check: hoe ver sta je nu?"))
        self.assertTrue(self.ergens(scherm, "Zin in een korte check?"))
        self.assertTrue(self.ergens(scherm, "Korte check Wiskunde · Breuken"))
        self.assertTrue(self.ergens(scherm, "Zo ben je gegroeid!"))
        self.assertTrue(self.ergens(scherm, "van nog oefenen naar sterk"))
        inst = o.instellingen_van(kind.id)
        self.assertEqual(inst.instap["wiskunde.breuken"], {"staat": VJ.STAAT_BEHEERST, "dag": klok.dag()})
        self.assertEqual(inst.check_later, IT.check_later())
        self.assertIn("check", [g.get("id") for g in GL.lees()])

    def test_nu_niet_gaat_verder_en_vraagt_het_een_week_niet(self):
        o, kind = self.kind(instap=self.vroeger())
        antwoorden(o, kind, BREUKEN, "5", 5, 4)
        scherm, app = self.speel([OK, OK, OK, OK], opslag=o)
        self.assertTrue(self.ergens(scherm, "Breuken › Herkennen"))    # gewoon verder met de vorige oefening
        self.assertIsNone(app.check())
        with mock.patch.object(klok, "nu", lambda echt=klok.nu(): echt + timedelta(days=7)):
            self.assertIsNotNone(app.check())

    def test_nooit_midden_in_een_oefening(self):
        o, kind = self.kind(af=False, instap=self.vroeger())
        antwoorden(o, kind, BREUKEN, "m1", 25, 0)
        scherm, app = self.speel([OK, OK, ESC], opslag=o)
        self.assertIsNotNone(app.check())
        self.assertFalse(self.ergens(scherm, "korte check"))
        self.assertFalse(self.ergens(scherm, "uitdaging:"))

    def test_uitdaging_na_een_oefening_die_af_is(self):
        o, kind = self.kind()
        antwoorden(o, kind, BREUKEN, "m1", 24, 1)
        scherm, _ = self.speel([OK, OK, OK, curses.KEY_LEFT, OK, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "uitdaging: Oplossen"))
        self.assertTrue(self.ergens(scherm, "Knap: Breuken op Heel moeilijk!"))
        self.assertTrue(self.ergens(scherm, "Vraagstukken › Oplossen"))
        self.assertTrue(self.ergens(scherm, "Uitdaging voor jou: Oplossen"))
        self.assertEqual([g["id"] for g in GL.lees() if g["wat"] == "onderwerp"], ["wiskunde.vraagstukken.oplossen"])
        # Verder zeggen = de vorige oefening, en in deze start niet opnieuw vragen
        scherm, app = self.speel([OK, OK, OK, OK], opslag=o)
        self.assertTrue(self.ergens(scherm, "Breuken › Herkennen"))
        self.assertEqual(app.uitgedaagd, {"wiskunde.breuken"})
        self.assertNotIn("uitdaging", app.voorstel()[0])

    def test_uitdaging_zonder_vorige_oefening(self):
        o, kind = self.kind(oefening=None)
        antwoorden(o, kind, "wiskunde.hoofdrekenen.tafels", "m1", 25, 0)
        scherm, _ = self.speel([OK, OK, OK, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "uitdaging: Tafels"))
        self.assertTrue(self.ergens(scherm, "Tafels › 60 seconden"))

    def test_een_voorstel_om_te_oefenen_gaat_voor(self):
        o, kind = self.kind(oefening=None, moeilijk=["wiskunde.meten"])
        antwoorden(o, kind, BREUKEN, "m1", 25, 0)
        scherm, _ = self.speel([OK, OK, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Voor jou: Meten"))
        self.assertFalse(self.ergens(scherm, "Uitdaging voor jou"))

    def test_een_fout_breekt_het_menu_niet(self):
        o, kind = self.kind(instap=self.vroeger())
        with mock.patch.object(type(o), "telling_per_leerjaar", side_effect=RuntimeError("expres")):
            scherm, app = self.speel([OK, OK, ESC], opslag=o)
            self.assertEqual((app.check(), app.uitdaging()), (None, None))
        self.assertTrue(self.ergens(scherm, "Wat wil je doen?"))


if __name__ == "__main__":
    unittest.main()
