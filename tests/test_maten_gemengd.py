"""1.37.1: een vraag van Meten in het echt in Maten gemengd, langs elke weg: juist, 1 of 2 keer fout, F5, fouten opnieuw, ▶ Verder en
Herhalen. Elke test kijkt ook in het foutenlogboek: het vangnet van het programma verbergt een fout voor een gewone schermtest."""

import curses
import os
import random
import tempfile
import unittest
from dataclasses import replace
from unittest import mock

from leeravontuur.kern import foutlog
from leeravontuur.kern.getal import fmt
from leeravontuur.kern.leerjaren import LEERJAREN
from leeravontuur.kern.onderwerp import Onderwerp
from leeravontuur.kern.wiskunde import eenheden as E
from leeravontuur.kern.wiskunde.echt import ECHT, MatenMetEcht
from leeravontuur.terminal.nepscherm import ToetsenOp

try:
    from .test_schermen import ESC, OK, Basis, hm, naar
except ImportError:
    from test_schermen import ESC, OK, Basis, hm, naar

F5 = curses.KEY_F0 + 5
JAREN = [j for j in LEERJAREN if ECHT.aangeboden(j)]
GEVALLEN = [(j, s) for j in JAREN for s in ECHT.parameters(j)["soorten"]]
VERDER = [OK, OK, hm("▶ Verder")]


def vraag(jaar, soort):
    """(de vraag, de toetsen voor het juiste antwoord, de toetsen voor een fout antwoord)."""
    v = ECHT.maak(jaar, rng=random.Random(3), data={"soort": soort})
    if v.invoer != "meerkeuze":
        return v, [*fmt(v.antwoord), OK], [*"999", OK]
    juist = "abcdef"[v.model.opties.index(v.antwoord)]
    return v, [juist], ["b" if juist == "a" else "a"]   # de letter kiest meteen


class TestMatenGemengd(Basis):
    def setUp(self):
        super().setUp()
        self.fouten = []
        for p in (mock.patch.object(foutlog, "schrijf", side_effect=lambda waar, e: self.fouten.append(e)),
                  mock.patch.object(MatenMetEcht, "KANS", 1)):
            p.start()
            self.addCleanup(p.stop)

    def elk_geval(self, proef):
        """proef(opslag, kind, vraag, juist, fout) voor elke soort vraag in elk leerjaar, telkens met een nieuwe databank."""
        for jaar, soort in GEVALLEN:
            with self.subTest(jaar=jaar, soort=soort):
                self.fouten.clear()
                os.environ["LEERAVONTUUR_DATA"] = tempfile.mkdtemp(dir=self.tmp.name)
                o = self.opslag(("Test", jaar))
                proef(o, o.kinderen()[0].id, *vraag(jaar, soort))

    def doe(self, o, v, *toetsen):
        """Speelt de toetsen; elke nieuwe vraag van Maten gemengd is v. Geeft het nepscherm; er mag niets in het logboek staan."""
        with mock.patch.object(MatenMetEcht, "maak", return_value=v):
            scherm, _ = self.speel(list(toetsen), opslag=o)
        self.assertEqual([repr(e) for e in self.fouten if not isinstance(e, ToetsenOp)], [])
        self.fouten.clear()
        return scherm

    def juist(self, o, kind):
        return [a["juist"] for a in o.antwoorden(kind)]

    def test_alle_leerjaren(self):
        self.assertEqual(JAREN, LEERJAREN)

    def test_juist(self):
        def proef(o, kind, v, goed, _fout):
            scherm = self.doe(o, v, *naar(ECHT, "Enter"), *goed, OK)
            self.assertEqual(self.juist(o, kind), [1])
            self.assertIn("Vraag 2 van 10", scherm.laatste)
        self.elk_geval(proef)

    def test_een_keer_fout_dan_juist(self):
        """Een meerkeuzevraag heeft geen tweede kans (raden is te makkelijk): daar telt de fout."""
        def proef(o, kind, v, goed, fout):
            scherm = self.doe(o, v, *naar(ECHT, "Enter"), *fout, *goed, OK)
            self.assertEqual(self.juist(o, kind), [0 if v.invoer == "meerkeuze" else 1])
            self.assertIn("Vraag 2 van 10", scherm.laatste)
        self.elk_geval(proef)

    def test_twee_keer_fout(self):
        def proef(o, kind, v, _goed, fout):
            scherm = self.doe(o, v, *naar(ECHT, "Enter"), *fout, *fout, OK)
            self.assertEqual(self.juist(o, kind), [0])
            self.assertIn("Vraag 2 van 10", scherm.laatste)
        self.elk_geval(proef)

    def test_nog_niet_geleerd(self):
        """F5 › Leg het me uit: eerst de leerstof over deze vraag (#302), dan een reeks op Makkelijk over alle maten."""
        def proef(o, kind, v, _goed, _fout):
            scherm = self.doe(o, v, *naar(ECHT, "Enter"), F5, ("klik_op", ("kies", 0)))
            self.assertIn(ECHT.kop_op_spiekbrief(v), scherm.laatste)
            self.assertNotIn("terug naar je vraag", scherm.laatste)
            o.bewaar_instellingen(kind, replace(o.instellingen_van(kind), niet_geleerd={}))
            scherm = self.doe(o, v, *naar(ECHT, "Enter"), F5, ("klik_op", ("kies", 0)), OK)
            self.assertIn("Vraag 1 van 10", scherm.laatste)
            self.assertIn("Makkelijk", scherm.laatste)
            self.assertEqual(list(o.instellingen_van(kind).niet_geleerd), ["wiskunde.meten.maten_gemengd"])
        self.elk_geval(proef)

    def test_fouten_opnieuw_en_gelijkaardig(self):
        def proef(o, kind, v, goed, fout):
            reeks = [*naar(ECHT, "Enter"), *[*fout, *fout, OK], *[*goed, OK] * 9]
            scherm = self.doe(o, v, *reeks, "f", *fout, *fout, OK)
            self.assertTrue(self.ergens(scherm, "Je score: 9 / 10"))
            self.assertEqual(self.juist(o, kind), [0, *[1] * 9, 0])
            scherm = self.doe(o, v, *reeks, "g")
            self.assertIn("Vraag 1 van 1", scherm.laatste)   # G: een nieuwe vraag van dezelfde soort
        self.elk_geval(proef)

    def test_verder(self):
        """Na 1 vraag stoppen, en later verder: de vraag die wachtte, komt terug en werkt."""
        def proef(o, kind, v, goed, fout):
            self.doe(o, v, *naar(ECHT, "Enter"), *goed, OK)
            scherm = self.doe(o, v, *VERDER, *fout, *fout, OK)
            self.assertEqual(self.juist(o, kind), [1, 0])
            self.assertIn("Vraag 3 van 10", scherm.laatste)
        self.elk_geval(proef)

    def test_herhalen(self):
        """Een vraag die fout was, komt terug bij Herhalen, met de data van toen."""
        def proef(o, kind, v, goed, fout):
            self.doe(o, v, *naar(ECHT), *fout, *fout, OK, ESC)
            item, = o.herhaalbak(kind, "2999-01-01")
            self.assertEqual(item["vaardigheid"], ECHT.id)
            o.herhaal_zet(kind, item["vaardigheid"], item["onderwerp"], item["data"], 3, "2000-01-01")
            with mock.patch.object(ECHT, "maak", return_value=v):
                self.doe(o, v, OK, OK, hm("Herhalen"), "1", *goed, OK)
            self.assertEqual(self.juist(o, kind), [0, 1])
        self.elk_geval(proef)

    def test_een_gewone_omzetting(self):
        """Tussen de vragen in het echt staan gewone omzettingen: die blijven werken, en staan onder hun eigen id."""
        o = self.opslag(("Test", "5"))
        kind = o.kinderen()[0].id
        with mock.patch.object(MatenMetEcht, "KANS", 0):
            v = MatenMetEcht().maak("5")
        self.doe(o, v, *naar(ECHT, "Enter"), *fmt(v.antwoord), OK, OK, *"0", OK, *"0", OK, OK)
        self.assertEqual(self.juist(o, kind), [1, 0])
        self.assertEqual({a["vaardigheid"] for a in o.antwoorden(kind)}, {E.OMZETTEN.id})

    def test_geen_methode_vergeten(self):
        """Elke methode van een Onderwerp bestaat ook in Maten gemengd, behalve deze: die krijgen geen vraag. Komt er een bij, dan
        is deze test rood tot iemand kiest."""
        zonder_vraag = {"maak_met", "soort", "reeks_klaar", "parameters", "jaar_naam", "aangeboden", "jaar_voor", "kies_onderwerp",
                        "lees", "groep_van_sleutel"}
        m = MatenMetEcht()
        ontbreekt = {n for n, f in vars(Onderwerp).items() if callable(f) and not n.startswith("__") and not hasattr(m, n)}
        self.assertEqual(ontbreekt, zonder_vraag)


if __name__ == "__main__":
    unittest.main()
