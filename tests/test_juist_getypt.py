"""Een juist antwoord blijft juist, hoe een kind het ook typt (1.48.2): elk onderwerp, elk leerjaar."""

import random
import unittest
from decimal import Decimal

from leeravontuur.kern import catalogus, rapporten
from leeravontuur.kern.getal import fmt, lees_getal, met_punt_als_komma
from leeravontuur.kern.leerjaren import LEERJAREN
from leeravontuur.kern.modellen import LETTERS, meerkeuze
from leeravontuur.kern.onderwerp import verklapt
from leeravontuur.kern.opslag import Opslag
from leeravontuur.kern.sessie import Sessie
from leeravontuur.kern.taal import spelling, werkwoorden
from leeravontuur.kern.toetsen.nakijken import _kandidaten

GETAL = ("getal", "rooster", "staart", "lijn")
WOORD = ("spelling", "werkwoord", "tekst", "frans")


def vormen(v):
    """Hoe een kind het juiste antwoord van v kan typen."""
    if v.invoer in GETAL and isinstance(v.antwoord, (int, Decimal)):
        g = fmt(v.antwoord)
        return [g, f" {g} ", g.replace("−", "-"), g.replace(",", "."), f"{g} {v.eenheid}"]
    if v.invoer in WOORD:
        a = v.verwacht
        return [a, f"  {a} ", a.replace("'", "’"), a.replace("’", "'"), *([] if a.endswith(".") else [a + "."])]
    if v.invoer == "meerkeuze":
        i = v.model.opties.index(v.antwoord)
        return [LETTERS[i], LETTERS[i].upper(), v.antwoord, f"{LETTERS[i]}) {v.antwoord}"]
    if v.invoer == "breuk":
        return [v.verwacht, v.verwacht.replace("/", " / ")]
    return []


class JuistGetypt(unittest.TestCase):
    def test_elk_onderwerp(self):
        rng = random.Random(1482)
        for oid, o in catalogus.ONDERWERPEN.items():
            for jaar in (j for j in LEERJAREN if o.aangeboden(j)):
                for _ in range(40):
                    v = o.maak(jaar, rng=rng)
                    for t in vormen(v):
                        g = o.lees_vraag(v, t)
                        self.assertTrue(g is not None and o.nakijken(v, g), (oid, jaar, v.tekst, v.verwacht, t))

    def test_een_punt_met_drie_cijfers(self):
        """'522.722' is 522 722, behalve als 522,722 juist is (het klavier rechts geeft een punt)."""
        o = catalogus.ONDERWERPEN["wiskunde.hoofdrekenen.plusmin"]
        v = o.maak("5", rng=random.Random(1))
        for antwoord, getypt, goed in (("522.722", "522.722", True), ("522722", "522.722", True), ("522.722", "522.721", False),
                                       ("-1.250", "−1.250", True), ("522.722", "522722", False)):
            v.antwoord, v.verwacht_tekst = Decimal(antwoord), ""
            self.assertEqual(o.nakijken(v, o.lees_vraag(v, getypt)), goed, (antwoord, getypt))
        self.assertIsNone(met_punt_als_komma("1.250.000"))
        self.assertEqual(lees_getal("3.500"), 3500)

    def test_een_optie_van_een_letter_staat_bij_haar_letter(self):
        """Het Franse woord a, of ploeg D: wie die letter typt, kiest nooit iets anders."""
        for zaad in range(60):
            for opties in (["a", "as", "ont", "fait"], ["A", "B", "D", "E"], ["D", "C", "B", "A"]):
                m = meerkeuze(opties, opties[0], random.Random(zaad))["model"]
                self.assertEqual((sorted(m.opties), m.opties[m.juist]), (sorted(opties), opties[0]))
                for i, optie in enumerate(m.opties):
                    if optie.lower() in LETTERS[:4]:
                        self.assertEqual(optie.lower(), LETTERS[i], m.opties)

    def test_een_punt_na_een_woord(self):
        """Een punt telt niet, behalve bij een afkorting: daar is ze net de oefening."""
        self.assertEqual(spelling.normaal("Vogels. "), "vogels")
        self.assertEqual(werkwoorden.getypt_woord(" Gewoond."), "gewoond")
        for w in spelling.lijst("tk"):
            if w["regel"] in ("afkorting", "initiaal"):
                goed = {spelling.normaal(a) for a in spelling.antwoorden(w)}
                self.assertFalse(goed & {spelling.normaal(f) for f in w["fouten"]}, w)

    def test_genoeg_vragen_voor_een_reeks(self):
        """Een reeks van 10 stelt nooit twee keer dezelfde vraag."""
        for oid, o in catalogus.ONDERWERPEN.items():
            for jaar in (j for j in LEERJAREN if o.aangeboden(j)):
                rng, gehad = random.Random(3), set()
                for _ in range(10):
                    v = o.maak(jaar, vermijd=gehad, rng=rng)
                    self.assertNotIn(v.sleutel, gehad, (oid, jaar))
                    gehad.add(v.sleutel)

    def test_de_hint_verklapt_niets(self):
        """Vóór de tweede kans staat het antwoord nergens in de hint, tenzij het er op de schrijfwijze na al was ("Bijna!")."""
        rng, hints = random.Random(9), 0
        for oid, o in catalogus.ONDERWERPEN.items():
            for jaar in (j for j in LEERJAREN if o.aangeboden(j)):
                for _ in range(40):
                    v = o.maak(jaar, rng=rng)
                    if v.invoer in ("meerkeuze", "janee", "vergelijk"):   # geen tweede kans
                        continue
                    for t in _kandidaten(v):
                        g = o.lees_vraag(v, t)
                        d = None if g is None or o.nakijken(v, g) else o.diagnose(v, g)
                        hint = o.hint_bij_fout(v, d)
                        self.assertTrue(hint)
                        hints += d is not None
                        self.assertTrue(hint.startswith("Bijna!") or not verklapt(v, hint), (oid, v.tekst, v.verwacht, hint))
        self.assertGreater(hints, 500)

    def test_een_juist_antwoord_heeft_geen_denkfout(self):
        """Ook als het onderwerp er een teruggeeft, en ook bij wat vóór 1.48.2 bewaard is."""
        opslag = Opslag()
        self.addCleanup(opslag.sluit)
        kind, onderwerp = opslag.nieuw_kind("Mila", "5"), "wiskunde.procenten.omzetten"
        ses = Sessie(opslag, kind.id, "oefenen", onderwerp, "5")
        ses.antwoord("a", "1/4 = ?", "25", True, diagnose="cijfers_overnemen")
        ses.antwoord("b", "1/5 = ?", "15", False, diagnose="cijfers_overnemen")
        self.assertEqual([a["diagnose"] for a in opslag.antwoorden(kind.id)], [None, "cijfers_overnemen"])
        opslag.bewaar_antwoord(ses.id, kind.id, onderwerp, "5", "oefenen", "c", "1/2 = ?", "50", True, "cijfers_overnemen")
        vandaag = rapporten.periodes()[0]
        self.assertEqual(rapporten.maak_rapport(opslag, kind, vandaag).denkfouten["cijfers_overnemen"], 1)


if __name__ == "__main__":
    unittest.main()
