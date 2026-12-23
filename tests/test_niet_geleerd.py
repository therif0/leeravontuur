"""Nog niet geleerd in de klas (1.24.0, kern/niet_geleerd.py): iets anders dan moeilijk. Het programma vraagt het niet uit
zichzelf, maar het menu blijft open."""

import unittest
from dataclasses import replace

from leeravontuur.kern import herhaling, klok, wachtwoord
from leeravontuur.kern import niet_geleerd as NG
from leeravontuur.kern import onboarding as OB
from leeravontuur.kern.instellingen import Instellingen
from leeravontuur.kern.opslag import Opslag
from leeravontuur.terminal import curriculum as CU

try:
    from .test_ouder import WW, OuderBasis
    from .test_schermen import ESC, OK, Basis, hm
except ImportError:
    from test_ouder import WW, OuderBasis
    from test_schermen import ESC, OK, Basis, hm

DOMEINEN = [("a", ["a.1", "a.2"]), ("b", ["b.1"])]
BREUKEN = "wiskunde.breuken"
VAN_BREUKEN = dict(CU.te_leren())[BREUKEN]
ALLES = {o: "2026-12-23" for _, onderwerpen in CU.te_leren() for o in onderwerpen}


class TestKern(unittest.TestCase):
    def test_een_heel_domein_zijn_al_zijn_onderwerpen(self):
        niet = NG.zet_domeinen({}, ["a"], DOMEINEN, "2026-12-23")
        self.assertEqual(niet, {"a.1": "2026-12-23", "a.2": "2026-12-23"})
        self.assertEqual(NG.hele_domeinen(niet, DOMEINEN), ["a"])
        self.assertEqual(NG.zet_domeinen(niet, [], DOMEINEN), {})

    def test_een_deel_van_een_domein_blijft_zoals_het_is(self):
        """De klas zag een stuk van Breuken: dat staat niet aangevinkt, en opnieuw antwoorden wist het niet."""
        niet = {"a.1": "2026-11-01"}
        self.assertEqual(NG.hele_domeinen(niet, DOMEINEN), [])
        self.assertEqual(NG.zet_domeinen(niet, ["b"], DOMEINEN, "2026-12-23"), {"a.1": "2026-11-01", "b.1": "2026-12-23"})
        self.assertEqual(NG.zet_domeinen(niet, ["a"], DOMEINEN, "2026-12-23"), {"a.1": "2026-11-01", "a.2": "2026-12-23"})

    def test_een_id_van_twee_onderwerpen(self):
        """De maten delen één bewaarde id: ze doet mee zolang het kind één ervan leerde."""
        onderwerpen = [("lengte", ("maten",)), ("massa", ("maten",)), ("tijd", ("tijd",))]
        self.assertEqual(NG.bewaarde_ids({"lengte": "d", "tijd": "d"}, onderwerpen), {"tijd"})
        self.assertEqual(NG.bewaarde_ids({"lengte": "d", "massa": "d"}, onderwerpen), {"maten"})

    def test_themas_zonder(self):
        themas = [("vak", "a", ("x", "y")), ("vak", "b", ("z",))]
        self.assertEqual(NG.zonder(themas, {"x", "z"}), [("vak", "a", ("y",))])

    def test_het_antwoord_van_het_kind(self):
        """Wat nog niet geleerd is, is niet moeilijk en niet de inhoud van Gemengd oefenen."""
        inst = Instellingen(moeilijk=["a", "b"], gemengd_themas=["a", "b"], moeilijk_klaar=True)
        self.assertTrue(OB.geleerd_vragen(inst))
        na = replace(inst, **OB.zet_niet_geleerd(inst, ["a"], DOMEINEN))
        self.assertEqual((na.moeilijk, na.gemengd_themas, sorted(na.niet_geleerd)), (["b"], ["b"], ["a.1", "a.2"]))
        self.assertFalse(OB.geleerd_vragen(na))
        self.assertIsNone(OB.zet_niet_geleerd(inst, ["a", "b"], DOMEINEN)["gemengd_themas"])
        self.assertFalse(OB.geleerd_vragen(Instellingen(moeilijk_klaar=True)))   # niets moeilijk: niets te vragen

    def test_vreemde_gegevens(self):
        i = Instellingen(niet_geleerd="kapot", niet_geleerd_klaar="ja").gecontroleerd()
        self.assertEqual((i.niet_geleerd, i.niet_geleerd_klaar), ({}, False))
        self.assertEqual(Instellingen(niet_geleerd={"a": "d", 3: "d", "b": 4}).gecontroleerd().niet_geleerd, {"a": "d"})

    def test_de_herhaalvragen_wachten(self):
        o = Opslag()
        kind = o.nieuw_kind("Lien", "5")
        for v in ("wiskunde.breuken.optellen", "wiskunde.hoofdrekenen.tafels"):
            o.herhaal_zet(kind.id, v, "x" + v, {}, 1, klok.dag())
        self.assertEqual(len(herhaling.aan_de_beurt(o, kind.id)), 2)
        self.assertEqual([i["vaardigheid"] for i in herhaling.aan_de_beurt(o, kind.id, {"wiskunde.breuken.optellen"})],
                         ["wiskunde.hoofdrekenen.tafels"])
        self.assertEqual(len(herhaling.aan_de_beurt(o, kind.id)), 2)   # er is niets gewist


class TestKind(Basis):
    def inst(self, o):
        return o.instellingen_van(o.kinderen()[0].id)

    def test_een_nieuw_kind_twee_vragen(self):
        """Het kind uit de feedback: Getallen leerde het nog niet, Hoofdrekenen vindt het moeilijk."""
        o = self.opslag(("Lien", "5", {"moeilijk_klaar": False}))
        scherm, app = self.speel([OK, OK, " ", OK, " ", OK, OK, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Wat heb je nog niet geleerd in de klas?"))
        vraag2 = next(b for b in scherm.beelden if "wat vind je nog moeilijk?" in b)
        self.assertNotIn("Getallen", vraag2.replace("Getallenkennis", ""))
        inst = self.inst(o)
        self.assertEqual(NG.hele_domeinen(inst.niet_geleerd, CU.te_leren()), ["wiskunde.getallen"])
        self.assertEqual(inst.moeilijk, ["wiskunde.hoofdrekenen"])
        self.assertTrue(inst.niet_geleerd_klaar and inst.moeilijk_klaar)

    def test_wie_al_iets_moeilijk_noemde_krijgt_een_vraag(self):
        o = self.opslag(("Lien", "5", {"moeilijk": [BREUKEN, "taal.spelling"], "gemengd_themas": [BREUKEN]}))
        scherm, _ = self.speel([OK, OK, " ", OK, OK, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "dit vond je moeilijk. Wat heb je nog niet geleerd in de klas?"))
        inst = self.inst(o)
        self.assertEqual((inst.moeilijk, inst.gemengd_themas), (["taal.spelling"], None))
        self.assertEqual(sorted(inst.niet_geleerd), sorted(VAN_BREUKEN))
        scherm, _ = self.speel([OK, OK, ESC], opslag=o)
        self.assertFalse(self.ergens(scherm, "dit vond je moeilijk"))   # één keer

    def test_het_programma_vraagt_het_niet(self):
        """Voor jou, Gemengd oefenen, de instaptoets, de korte check en de uitdaging slaan het over."""
        from leeravontuur.terminal.schermen import instaptoets as IS
        o = self.opslag(("Lien", "5", {"niet_geleerd": {i: "2026-12-23" for i in VAN_BREUKEN}, "niet_geleerd_klaar": True,
                                       "moeilijk": [BREUKEN]}))
        _, app = self.speel([OK, OK, ESC], opslag=o)
        app.activeer(o.kinderen()[0])
        self.assertNotIn(BREUKEN, [d.id for _, d, _ in app.geleerd()])
        self.assertNotIn("Breuken", [t[0] for t in app.voor_jou_tips()])
        self.assertNotIn(BREUKEN, [t for t, _, _ in IS.domeinen(app, CU.VAKKEN[0])])
        app.bewaar_velden(niet_geleerd={})
        self.assertIn("Breuken", [t[0] for t in app.voor_jou_tips()])

    def test_het_menu_blijft_open(self):
        o = self.opslag(("Lien", "5", {"niet_geleerd": {i: "2026-12-23" for i in VAN_BREUKEN}}))
        scherm, _ = self.speel([OK, OK, hm("Wiskunde"), "4", "1", ESC, ESC, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "nog niet geleerd ·"))
        self.assertTrue(self.ergens(scherm, "intussen geleerd in de klas?"))
        self.assertEqual(len(self.inst(o).niet_geleerd), len(VAN_BREUKEN))   # Esc verandert niets
        self.speel([OK, OK, hm("Wiskunde"), "4", "1", "2", ESC, ESC, ESC, ESC], opslag=o)
        self.assertEqual(len(self.inst(o).niet_geleerd), len(VAN_BREUKEN))   # gewoon eens proberen
        self.speel([OK, OK, hm("Wiskunde"), "4", "1", "1", ESC, ESC, ESC, ESC], opslag=o)
        self.assertEqual(len(self.inst(o).niet_geleerd), len(VAN_BREUKEN) - 1)   # ja: dat onderwerp doet weer mee

    def test_alles_nog_niet_geleerd(self):
        """Ook dan werkt elk scherm; Gemengd oefenen zegt wat er aan de hand is."""
        o = self.opslag(("Lien", "5", {"niet_geleerd": ALLES, "niet_geleerd_klaar": True}))
        scherm, _ = self.speel([OK, OK, hm("Herhalen"), "2", OK, ESC, hm("★ Voor jou"), "1", "4", ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Je vinkte alles aan als nog niet geleerd."))

    def test_alles_aanvinken_bij_de_eerste_vraag(self):
        o = self.opslag(("Lien", "5", {"moeilijk_klaar": False}))
        scherm, _ = self.speel([OK, OK, "a", OK, OK, ESC], opslag=o)
        self.assertFalse(self.ergens(scherm, "wat vind je nog moeilijk?"))   # er blijft niets over om te vragen
        self.assertEqual(len(self.inst(o).niet_geleerd), len(ALLES))


class TestOuder(OuderBasis):
    def test_ouder_vinkt_aan_per_onderwerp(self):
        o = self.opslag(("Lien", "5", {"moeilijk_klaar": False}))
        o.zet_ouder_wachtwoord(wachtwoord.maak(WW))
        scherm, _ = self.speel([OK, "3", *WW, OK, "3", "1", ("klik_op", ("kies", 1)), ("klik_op", ("kies", 5)), "1", " ", OK, ESC, ESC, ESC, ESC],
                               opslag=o)
        self.assertTrue(self.ergens(scherm, "Wiskunde: wat heeft Lien nog niet geleerd in de klas?"))
        inst = o.instellingen_van(o.kinderen()[0].id)
        self.assertEqual(list(inst.niet_geleerd), [CU.VAKKEN[0].domeinen[0].onderwerpen[0].id])
        self.assertTrue(inst.niet_geleerd_klaar)
        scherm, _ = self.speel([OK, OK, OK, ESC], opslag=o)   # het kind: enkel nog de vraag wat het moeilijk vindt
        self.assertFalse(self.ergens(scherm, "Wat heb je nog niet geleerd in de klas?"))
        self.assertTrue(self.ergens(scherm, "wat vind je nog moeilijk?"))


if __name__ == "__main__":
    unittest.main()
