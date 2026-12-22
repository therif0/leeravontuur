"""Stap 3 (kern/voorstel.py): voorstellen voor ouder/leraar, een leerjaar per vak en een niveau per domein.

De regels die dit bewaakt: een voorstel pas na genoeg antwoorden (20) en nooit vanzelf; > 90 % = een niveau hoger,
< 50 % = lager, binnen de niveaus die bestaan; een leerjaar-voorstel pas als minstens 3 domeinen gemeten zijn en 2/3
in dezelfde richting wijzen; het eigen leerjaar van een vak geldt voor elke oefening van dat vak; het niveau dat
ouder/leraar koos, staat klaar bij "Hoe moeilijk?"; de instaptoets telt niet mee; vreemde bewaarde waarden worden
netjes genegeerd.
"""

import unittest

from leeravontuur.kern import klok
from leeravontuur.kern import voor_jou as VJ
from leeravontuur.kern import voorstel as VS
from leeravontuur.kern.instellingen import Instellingen
from leeravontuur.kern.opslag import Opslag

from tests.test_ouder import WW, OuderBasis
from tests.test_schermen import ESC, OK

THEMAS = [("a", "Getallen", ["a1"]), ("b", "Breuken", ["b1"])]
JAAR = {"a": "5", "b": "5"}
BREUKEN = "wiskunde.breuken.herkennen"


def antwoorden(o, kind, vid, jaar, juist, fout, modus="reeks"):
    s = o.start_sessie(kind.id, modus, vid, jaar)
    for i in range(juist + fout):
        o.bewaar_antwoord(s, kind.id, vid, jaar, modus, f"k{i}", "vraag", "1" if i < juist else "?", i < juist,
                          tijd_ms=5000, verwacht="1")
    o.sluit_sessie(s)


class TestKern(unittest.TestCase):
    def test_te_weinig_antwoorden_geen_voorstel(self):
        self.assertEqual(VS.niveaus(THEMAS, {("a1", "5"): (19, 19)}, JAAR, {}), [])

    def test_hoger_en_lager(self):
        tel = {("a1", "5"): (20, 19), ("b1", "5"): (20, 9)}
        a, b = VS.niveaus(THEMAS, tel, JAAR, {})
        self.assertEqual((a.thema, a.van, a.naar), ("a", 1, 2))
        self.assertEqual((b.thema, b.van, b.naar), ("b", 1, 0))
        self.assertIn("Normaal → Moeilijk (95 % juist van 20)", a.tekst())

    def test_tussen_de_drempels_niets(self):
        self.assertEqual(VS.niveaus(THEMAS, {("a1", "5"): (20, 15)}, JAAR, {}), [])

    def test_telt_op_het_niveau_dat_nu_geldt(self):
        tel = {("a1", "5"): (30, 30), ("a1", "6"): (20, 8)}
        (v,) = VS.niveaus(THEMAS, tel, JAAR, {"a": 2})  # Moeilijk = 6de leerjaar: daar gaat het mis
        self.assertEqual((v.van, v.naar), (2, 1))

    def test_niet_voorbij_het_hoogste_niveau(self):
        self.assertEqual(VS.niveaus(THEMAS, {("a1", "7"): (20, 20), ("a1", "m2"): (20, 20)},
                                    {"a": "m2", "b": "5"}, {"a": 3}), [])

    def test_leerjaar_voorstel(self):
        doms = VJ.domeinen([("a", "A", ["a"]), ("b", "B", ["b"]), ("c", "C", ["c"])],
                           {"a": (10, 10), "b": (10, 9), "c": (10, 5)}, [])
        (j,) = VS.jaren([("wiskunde", "Wiskunde", ["a", "b", "c"])], doms, {"wiskunde": "5"})
        self.assertEqual((j.van, j.naar, j.eens, j.domeinen), ("5", "6", 2, 3))
        self.assertIn("5de leerjaar → 6de leerjaar", j.tekst())

    def test_leerjaar_lager_en_te_weinig_domeinen(self):
        doms = VJ.domeinen([("a", "A", ["a"]), ("b", "B", ["b"]), ("c", "C", ["c"])],
                           {"a": (10, 2), "b": (10, 3), "c": (10, 4)}, [])
        (j,) = VS.jaren([("taal", "Taal", ["a", "b", "c"])], doms, {"taal": "5"})
        self.assertEqual(j.naar, "4")
        self.assertEqual(VS.jaren([("taal", "Taal", ["a", "b"])], doms, {"taal": "5"}), [])
        self.assertEqual(VS.jaren([("taal", "Taal", ["a", "b", "c"])], doms, {"taal": "3"}), [])

    def test_rapport_regels(self):
        self.assertEqual(VS.rapport_regels([], []), [])
        (v,) = VS.niveaus(THEMAS, {("a1", "5"): (20, 20)}, JAAR, {})
        regels = VS.rapport_regels([v], [])
        self.assertIn("VOORSTELLEN", regels[0][0])
        self.assertTrue(all(len(t) <= 80 for t, _ in regels))

    def test_instellingen(self):
        inst = Instellingen(leerjaar="5", leerjaar_vak={"taal": "6", "frans": "x", 3: "4"},
                            niveaus={"a": 2, "b": 9, "c": True, "d": "1"}).gecontroleerd()
        self.assertEqual(inst.leerjaar_vak, {"taal": "6"})
        self.assertEqual(inst.niveaus, {"a": 2})
        self.assertEqual((inst.leerjaar_voor("taal"), inst.leerjaar_voor("wiskunde")), ("6", "5"))
        self.assertEqual(Instellingen(leerjaar_vak="kapot", niveaus=[1]).gecontroleerd().niveaus, {})

    def test_opslag_telt_per_leerjaar_zonder_instaptoets(self):
        o = Opslag()
        kind = o.nieuw_kind("Lien", "5")
        antwoorden(o, kind, "a1", "5", 3, 1)
        antwoorden(o, kind, "a1", "6", 1, 1)
        antwoorden(o, kind, "a1", "5", 5, 0, modus="instap")
        self.assertEqual(o.telling_per_leerjaar(kind.id, klok.dag()), {("a1", "5"): (4, 3), ("a1", "6"): (2, 1)})


class TestScherm(OuderBasis):
    def ouder(self, o, *toetsen):
        """Ouderdeel → Kinderen → eerste kind → Leerjaar en niveau, dan de gegeven toetsen."""
        return self.speel([OK, "3", *WW, OK, "3", "1", ("klik_op", ("kies", 1)), *toetsen, ESC, ESC, ESC, ESC, ESC,
                           ESC], opslag=o)

    def test_voorstel_aanpassen(self):
        o = self.met_wachtwoord(("Lien", "5"))
        kind = o.kinderen()[0]
        antwoorden(o, kind, BREUKEN, "5", 20, 0)
        scherm, _ = self.ouder(o)
        self.assertTrue(self.ergens(scherm, "→ Breuken"))
        self.assertTrue(self.ergens(scherm, "Normaal → Moeilijk (100 % van 20)"))
        self.ouder(o, ("klik_op", ("kies", 5)))   # 1 + 3 vakken + Niveau per domein, dan het voorstel
        self.assertEqual(o.instellingen_van(kind.id).niveaus, {"wiskunde.breuken": 2})

    def test_leerjaar_per_vak_zet_de_niveaus_terug(self):
        o = self.met_wachtwoord(("Lien", "5", {"niveaus": {"wiskunde.breuken": 2, "taal.woordsoorten": 0}}))
        kind = o.kinderen()[0]
        scherm, _ = self.ouder(o, ("klik_op", ("kies", 1)), "5")   # Wiskunde: "5" = 6de leerjaar
        inst = o.instellingen_van(kind.id)
        self.assertEqual(inst.leerjaar_vak, {"wiskunde": "6"})
        self.assertEqual(inst.niveaus, {"taal.woordsoorten": 0})  # alleen die van Wiskunde terug
        self.assertTrue(self.ergens(scherm, "De niveaus van dit vak staan weer op Normaal."))
        self.ouder(o, ("klik_op", ("kies", 1)), "1")   # Zoals het kind
        self.assertEqual(o.instellingen_van(kind.id).leerjaar_vak, {})

    def test_niveau_per_domein_kiezen(self):
        o = self.met_wachtwoord(("Lien", "5"))
        kind = o.kinderen()[0]
        self.ouder(o, ("klik_op", ("kies", 4)), "1", "1", "4")   # Wiskunde › eerste domein › Heel moeilijk
        (n,) = o.instellingen_van(kind.id).niveaus.values()
        self.assertEqual(n, 3)

    def test_leerjaar_van_het_vak_en_klaargezet_niveau_bij_het_kind(self):
        o = self.opslag(("Lien", "5", {"leerjaar_vak": {"wiskunde": "6"}, "niveaus": {"wiskunde.breuken": 2}}))
        _, app = self.speel([OK, OK, ESC], opslag=o)
        self.assertEqual(app.leerjaar_voor(BREUKEN), "6")
        self.assertEqual(app.leerjaar_voor("taal.zinsontleding"), "5")
        self.assertEqual(app.niveau_voor(BREUKEN), 2)
        self.assertIsNone(app.niveau_voor("taal.zinsontleding"))
        self.assertIsNone(app.niveau_voor("bestaat.niet"))

    def test_rapport_toont_de_voorstellen(self):
        o = self.met_wachtwoord(("Lien", "5"))
        antwoorden(o, o.kinderen()[0], BREUKEN, "5", 20, 0)
        scherm, _ = self.speel([OK, "3", *WW, OK, "1", "1", "1", ESC, ESC, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "VOORSTELLEN"))


if __name__ == "__main__":
    unittest.main()
