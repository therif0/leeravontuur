"""Wat de PDCA van 1.2 vond (werk/afgewerkt/pdca-1.2.md), elk met een test die eerst faalde.

- "Bewaard" zeggen mag alleen als de opmerking echt bewaard is.
- De oude opmerkingen (feedback.txt, vóór 1.0.2) blijven niet eeuwig "nog te versturen".
- "Alle gegevens gewist" klopt: ook de opmerkingen van dat kind zijn weg.
- Een voorstel voor het leerjaar kijkt alleen naar het eigen leerjaar: Heel moeilijk oefenen en fouten maken is geen
  reden om een jaar lager te gaan, en Makkelijk vlot kunnen geen reden om een jaar hoger te gaan.
- Sluit het programma terwijl de democlas laadt, dan zijn de halve demokinderen nog weg te halen.
- De regels in het rapport passen op 80 breed.
- F12 in het deel ouder/leraar komt van ouder/leraar, niet van het kind dat eerder oefende.
- Een ander leerjaar voor het kind zet de klaargezette niveaus terug, zoals bij een eigen leerjaar per vak.
"""

import curses
import sqlite3
import unittest
from unittest import mock

from leeravontuur.kern import demo as DM
from leeravontuur.kern import feedback as F
from leeravontuur.kern import rapporten
from leeravontuur.kern import voor_jou as VJ
from leeravontuur.kern import voorstel as VS
from leeravontuur.terminal import curriculum as CU

from tests.test_ouder import WW, OuderBasis
from tests.test_schermen import ESC, OK
from tests.test_voorstel import antwoorden

DRIE = ("wiskunde.breuken.herkennen", "wiskunde.hoofdrekenen.tafels", "wiskunde.cijferen.optellen")


class VolleSchijf:
    """Een databank waar een nieuwe opmerking niet meer bij kan."""

    def __init__(self, con):
        self.con = con

    def execute(self, sql, *a):
        if sql.startswith("INSERT INTO opmerkingen"):
            raise sqlite3.OperationalError("database or disk is full")
        return self.con.execute(sql, *a)

    def __getattr__(self, naam):
        return getattr(self.con, naam)


class Test(OuderBasis):
    def ouder(self, o, *toetsen):
        return self.speel([OK, "3", *WW, OK, *toetsen, *[ESC] * 6], opslag=o)

    def test_bewaard_alleen_als_het_bewaard_is(self):
        o = self.opslag(("Lien", "5"))
        echt, o.con = o.con, VolleSchijf(o.con)
        self.assertFalse(F.bewaar_melding(o, "help", {}))
        scherm, _ = self.speel([OK, OK, curses.KEY_F12, *"help", OK, OK, ESC], opslag=o)
        o.con = echt
        self.assertTrue(self.ergens(scherm, "Bewaren lukte niet"))
        self.assertFalse(self.ergens(scherm, "Je melding is bewaard"))

    def test_oude_opmerkingen_raken_verstuurd(self):
        o = self.opslag(("Lien", "5"))
        F.bewaar("Lien", "oud")
        self.assertEqual(len(F.te_versturen(F.alle(o))), 1)
        F.markeer(o, F.te_versturen(F.alle(o)), "verstuurd")
        self.assertEqual(F.te_versturen(F.alle(o)), [])
        self.assertEqual([(m["tekst"], m["status"]) for m in F.alle(o)], [("oud", "verstuurd")])

    def test_alles_wissen_wist_ook_de_opmerkingen(self):
        o = self.met_wachtwoord(("Lien", "5"), ("Bo", "4"))
        lien = next(k for k in o.kinderen() if k.naam == "Lien")
        F.bewaar("Lien", "oud van Lien")
        F.bewaar("Bo", "oud van Bo")
        F.bewaar_melding(o, "nieuw van Lien", {"scherm": ["Hallo Lien!"]}, lien.id, "Lien")
        F.bewaar_melding(o, "van de ouder", {}, None, "ouder/leraar", "ouder")
        o.zet_algemeen(f"laatste_oefening:{lien.id}", "{}")
        nr = str([k.naam for k in o.kinderen()].index("Lien") + 1)
        # met 2 kinderen is Ouder/leraar de 4de keuze
        self.speel([OK, "4", *WW, OK, "3", nr, ("klik_op", ("kies", 9)), *"Lien", OK, OK, *[ESC] * 5], opslag=o)
        self.assertEqual([k.naam for k in o.kinderen()], ["Bo"])
        self.assertEqual(sorted(m["tekst"] for m in F.alle(o)), ["oud van Bo", "van de ouder"])
        self.assertIsNone(o.algemeen(f"laatste_oefening:{lien.id}"))

    def test_leerjaar_voorstel_kijkt_naar_het_eigen_leerjaar(self):
        o = self.opslag(("Hoog", "5"), ("Laag", "5"), ("Echt", "5"))
        _, app = self.speel([OK], opslag=o)
        for naam, jaar, juist, fout, verwacht in (("Hoog", "m1", 4, 8, []), ("Laag", "4", 20, 0, []),
                                                  ("Echt", "5", 12, 0, [("5", "6")])):
            k = next(k for k in o.kinderen() if k.naam == naam)
            for vid in DRIE:
                antwoorden(o, k, vid, jaar, juist, fout)
            _, jaren = app.voorstellen(k, o.instellingen_van(k.id))
            self.assertEqual([(j.van, j.naar) for j in jaren], verwacht, naam)

    def test_f12_bij_ouder_leraar_is_van_ouder_leraar(self):
        o = self.met_wachtwoord(("Lien", "5"))
        # eerst oefent Lien, dan Stoppen, en daarna opent de ouder zijn deel
        self.speel([OK, "1", ESC, OK, "3", *WW, OK, curses.KEY_F12, *"vraag", OK, OK, ESC, ESC, ESC], opslag=o)
        (m,) = F.alle(o)
        self.assertEqual((m["naam"], m["bron"], m["kind_id"]), ("ouder/leraar", "ouder", None))

    def test_een_ander_leerjaar_zet_de_niveaus_terug(self):
        o = self.met_wachtwoord(("Lien", "5", {"leerjaar_vak": {"taal": "4"},
                                               "niveaus": {"wiskunde.breuken": 2, "taal.spelling": 0}}))
        scherm, _ = self.ouder(o, "3", "1", ("klik_op", ("kies", 1)), ("klik_op", ("kies", 0)), "4")
        inst = o.instellingen_van(o.kinderen()[0].id)
        self.assertEqual((inst.leerjaar, inst.niveaus), ("6", {"taal.spelling": 0}))   # Taal heeft een eigen leerjaar
        self.assertTrue(self.ergens(scherm, "staan weer op Normaal"))

    def test_demo_half_geladen_is_nog_weg_te_halen(self):
        """Het programma sluit terwijl de democlas geladen wordt: wat er al is, blijft een demokind."""
        o = self.opslag(("Lien", "5"))
        echt = DM._sessie
        teller = []

        def sluit_halverwege(*a):
            teller.append(1)
            if len(teller) > 40:
                raise KeyboardInterrupt
            return echt(*a)
        with mock.patch.object(DM, "_sessie", sluit_halverwege), self.assertRaises(KeyboardInterrupt):
            DM.laad(o, [(d.id, d.label, list(ids)) for _, d, ids in CU.gemengd_themas()], klas=True)
        self.assertGreater(len(o.kinderen()), 1)
        DM.weg(o)
        self.assertEqual([k.naam for k in o.kinderen()], ["Lien"])

    def test_het_rapport_past_op_een_regel(self):
        """De lezer toont 72 tekens per regel; langer breekt af midden in "(100 % van 11)"."""
        lang = "Lidwoorden en naamwoorden"
        for n, juist in ((99, 99), (3, 0)):
            d = VJ.Domein("x", lang, True, n, juist, VJ.OEFENEN)
            self.assertLessEqual(max(len(t) for t, _ in VJ.rapport_regels([d], "Lien")), rapporten.LEZER)
        niv = VS.Niveau("x", lang, 2, 3, 120, 120)
        jaar = VS.Jaar("wiskunde", "Wiskunde", "m1", "m2", 10, 10)
        self.assertLessEqual(max(len(t) for t, _ in VS.rapport_regels([niv], [jaar])), rapporten.LEZER)

    def test_twee_domeinen_met_dezelfde_naam(self):
        """Woordenschat bestaat bij Taal en bij Frans: buiten het vak staat het vak erbij."""
        o = self.met_wachtwoord(("Lien", "5", {"moeilijk": ["taal.woordenschat", "frans.woordenschat"]}))
        scherm, _ = self.speel([OK, "1", ESC, OK, "3", *WW, OK, "1", "1", "1", *[ESC] * 6], opslag=o)
        self.assertTrue(self.ergens(scherm, "Voor jou: Woordenschat (Taal), Woordenschat (Frans)"))
        for naam in ("Woordenschat (Taal)", "Woordenschat (Frans)"):
            self.assertTrue(any("zegt: moeilijk" in r and naam in r for b in scherm.beelden for r in b.split("\n")))
        breuken = CU.domein_van(CU.zoek("wiskunde.breuken.herkennen"))
        self.assertEqual(CU.domein_naam(breuken), "Breuken")

    def test_instaptoets_heeft_een_naam_in_het_rapport(self):
        self.assertEqual(rapporten.MODI_RAPPORT["instap"], "instaptoets")


if __name__ == "__main__":
    unittest.main()
