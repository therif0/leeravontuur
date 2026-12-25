"""0.99.8: Gemengd onderaan elk domein van Wiskunde (de vraag van het kind: "Waarom kan ik bij Cijferen niet gemengd
kiezen?"). Dezelfde reeks als Taal › Spelling › Gemengd (`curriculum.gemengd_onderwerp`)."""

import unittest

from leeravontuur import NAAM
from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
from leeravontuur.terminal import curriculum as CU

try:
    from .test_gemengd import geoefend
    from .test_schermen import ESC, OK, Basis, naar
except ImportError:
    from test_gemengd import geoefend
    from test_schermen import ESC, OK, Basis, naar

WISKUNDE = next(v for v in CU.VAKKEN if v.id == "wiskunde")
CIJFEREN = ("wiskunde.cijferen.optellen", "wiskunde.cijferen.aftrekken", "wiskunde.cijferen.vermenigvuldigen",
            "wiskunde.cijferen.delen")


class TestMenu(unittest.TestCase):
    def test_elk_domein_eindigt_met_gemengd(self):
        thema = {d.id for _, d, _ in CU.gemengd_themas()}
        for d in WISKUNDE.domeinen:
            with self.subTest(d.id):
                o = d.onderwerpen[-1]
                self.assertEqual(o.label, "Gemengd")
                self.assertEqual(tuple(o.modi), ("reeks",))
                self.assertEqual(o.opslag, ())                  # bewaart niets onder een eigen id
                self.assertIn(d.id, thema)                       # het domein is een thema van Gemengd oefenen
                self.assertLessEqual(len(d.onderwerpen), CU.MAX_PER_MENU)
                self.assertEqual(o.uitleg, f"alles van {d.label} door elkaar")

    def test_snel_gemengd_houdt_zijn_id(self):
        """Het oude Gemengd van Hoofdrekenen (snelrekenen) heet nu Snel gemengd; de id blijft (bewaarde gegevens)."""
        snel = CU.zoek("wiskunde.hoofdrekenen.gemengd")
        self.assertEqual(snel.label, "Snel gemengd")
        self.assertEqual(tuple(snel.modi), ("60s", "20sommen"))
        d = CU.domein_van(snel)
        self.assertEqual([o.id for o in d.onderwerpen[-2:]],
                         ["wiskunde.hoofdrekenen.gemengd", "wiskunde.hoofdrekenen.door_elkaar"])

    def test_taal_en_frans_ongewijzigd(self):
        for vak, ids in (("taal", {"taal.zinsontleding.gemengd", "taal.spelling.gemengd", "taal.woordenschat.gemengd"}),
                         ("frans", {"frans.lidwoorden.gemengd", "frans.werkwoorden.gemengd",
                                    "frans.voornaamwoorden.gemengd", "frans.zinnen.gemengd", "frans.lezen.gemengd",
                                    "frans.cultuur.gemengd"})):
            v = next(v for v in CU.VAKKEN if v.id == vak)
            gevonden = {o.id for d in v.domeinen for o in d.onderwerpen if o.label == "Gemengd"}
            self.assertEqual(gevonden, ids)


class TestSpelen(Basis):
    def test_cijferen_gemengd(self):
        o = self.opslag(("Test", "5"))
        geoefend(o, o.kinderen()[0].id, *CIJFEREN)
        scherm, app = self.speel([*naar("wiskunde.cijferen.gemengd", "Enter", niveau=None), ESC, OK], opslag=o)
        self.assertTrue(self.ergens(scherm, "Vraag 1 van 10"))
        self.assertTrue(self.ergens(scherm, f"{NAAM} › Wiskunde › Cijferen › Gemengd"))
        kop = next(r for b in scherm.beelden for r in b.splitlines() if "Vraag 1 van 10" in r)
        self.assertTrue(any(lab in kop for lab in ("Optellen", "Aftrekken", "Vermenigvuldigen", "Staartdeling")), kop)
        self.assertIn("cijferen gemengd", app._vorige_voorstel()[0])

    def test_cijferen_nog_niets_geoefend(self):
        scherm, _ = self.speel([*naar("wiskunde.cijferen.gemengd", "Enter", niveau=None), OK, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "In Cijferen heb je nog niets geoefend."))

    def test_hoofdrekenen_gemengd_komt_terug_via_verder(self):
        o = self.opslag(("Test", "5"))
        geoefend(o, o.kinderen()[0].id, "wiskunde.hoofdrekenen.tafels", "wiskunde.hoofdrekenen.plusmin")
        scherm, app = self.speel([*naar("wiskunde.hoofdrekenen.door_elkaar", "Enter", niveau=None), ESC, OK],
                                 opslag=o)
        self.assertTrue(self.ergens(scherm, f"{NAAM} › Wiskunde › Hoofdrekenen › Gemengd"))
        self.assertEqual(app.laatste_oefening().get("menu"), "wiskunde.hoofdrekenen.door_elkaar")
        self.assertIn("hoofdrekenen gemengd", app._vorige_voorstel()[0])


if __name__ == "__main__":
    unittest.main()
