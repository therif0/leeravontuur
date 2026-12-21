"""Opmerkingen versturen via ouder/leraar (kern/feedback.py, Ouder/leraar › Opmerkingen › V).

De regels die dit bewaakt: niets gaat vanzelf weg; ouder/leraar ziet de mail eerst (het e-mailprogramma) of krijgt
een bestand; zonder adres altijd het bestand; een verstuurde of opzijgezette opmerking komt niet opnieuw mee; het
adres staat niet in de repo.
"""

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from leeravontuur.kern import feedback
from leeravontuur.kern.opslag import Opslag

from tests.test_ouder import WW, OuderBasis
from tests.test_schermen import ESC, OK

WORTEL = Path(__file__).resolve().parent.parent


class TestKern(unittest.TestCase):
    def test_mail_met_context(self):
        o, t = feedback.mail([{"tijdstip": "2026-12-21T10:05:00", "naam": "Lien", "tekst": "de som klopt niet",
                               "notitie": "gezien", "context": {"waar": "Wiskunde › Breuken", "vraag": "1/2 + 1/4",
                                                                "juist": "3/4", "scherm": ["regel 1"]}}])
        self.assertIn("1 opmerking", o)
        for stuk in ("de som klopt niet", "Waar: Wiskunde › Breuken", "Vraag: 1/2 + 1/4", "Juist antwoord: 3/4",
                     "Notitie van ouder/leraar: gezien", "  regel 1"):
            self.assertIn(stuk, t)

    def test_mailto_kort_en_ingekort(self):
        link, ingekort = feedback.mailto("a@b.c", "Onderwerp", "kort")
        self.assertTrue(link.startswith("mailto:a%40b.c?subject=Onderwerp&body=kort"))
        self.assertFalse(ingekort)
        link, ingekort = feedback.mailto("a@b.c", "O", "x" * 5000)
        self.assertTrue(ingekort)
        self.assertLess(len(link), feedback.MAX_MAILTO + 400)

    def test_te_versturen_en_markeren(self):
        o = Opslag()
        feedback.bewaar_melding(o, "een", {})
        feedback.bewaar_melding(o, "twee", {})
        alle = o.opmerkingen()
        feedback.markeer(o, alle[:1], "verstuurd")
        self.assertEqual([m["tekst"] for m in feedback.te_versturen(o.opmerkingen())], [alle[1]["tekst"]])

    def test_bestand(self):
        with tempfile.TemporaryDirectory() as d:
            pad = feedback.bewaar_bestand(Path(d) / "sub", "Onderwerp", "tekst")
            self.assertTrue(pad.read_text(encoding="utf-8").startswith("Onderwerp\n\ntekst"))

    def test_geen_adres_in_de_repo(self):
        self.assertIn("leeravontuur/kern/_contact.py", (WORTEL / ".gitignore").read_text(encoding="utf-8"))
        bron = (WORTEL / "leeravontuur" / "kern" / "feedback.py").read_text(encoding="utf-8")
        self.assertNotIn("@", bron.split("# ---- versturen")[1].split("MAX_MAILTO")[0].replace("ADRES", ""))


class TestScherm(OuderBasis):
    def setUp(self):
        super().setUp()
        self.docs = tempfile.TemporaryDirectory()
        self.addCleanup(self.docs.cleanup)
        p = mock.patch.dict(os.environ, {"LEERAVONTUUR_DOCUMENTEN": self.docs.name})
        p.start()
        self.addCleanup(p.stop)

    def met_opmerking(self):
        o = self.met_wachtwoord(("Lien", "5"))
        feedback.bewaar_melding(o, "de som klopt niet", {"waar": "Wiskunde", "vraag": "7 × 8"}, None, "Lien")
        return o

    def naar_opmerkingen(self):
        return [OK, "3", *WW, OK, "6"]

    def test_zonder_adres_een_bestand(self):
        o = self.met_opmerking()
        with mock.patch.object(feedback, "ADRES", ""):
            scherm, _ = self.speel([*self.naar_opmerkingen(), "v", "1", ESC, ESC, ESC], opslag=o)
        bestanden = list(Path(self.docs.name).glob("opmerkingen-*.txt"))
        self.assertEqual(len(bestanden), 1)
        self.assertIn("7 × 8", bestanden[0].read_text(encoding="utf-8"))
        self.assertTrue(self.ergens(scherm, "✔ Bewaard als"))
        self.assertEqual(o.opmerkingen()[0]["status"], "verstuurd")

    def test_met_adres_het_e_mailprogramma(self):
        o = self.met_opmerking()
        with mock.patch.object(feedback, "ADRES", "test@voorbeeld.invalid"), \
                mock.patch("webbrowser.open", return_value=True) as open_:
            scherm, _ = self.speel([*self.naar_opmerkingen(), "v", "1", ESC, ESC, ESC], opslag=o)
        self.assertTrue(open_.call_args[0][0].startswith("mailto:test%40voorbeeld.invalid?subject="))
        self.assertTrue(self.ergens(scherm, "Je e-mailprogramma opent"))
        self.assertEqual(o.opmerkingen()[0]["status"], "verstuurd")

    def test_geen_e_mailprogramma_dan_het_bestand(self):
        o = self.met_opmerking()
        with mock.patch.object(feedback, "ADRES", "test@voorbeeld.invalid"), \
                mock.patch("webbrowser.open", return_value=False):
            scherm, _ = self.speel([*self.naar_opmerkingen(), "v", "1", ESC, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "✔ Bewaard als"))

    def test_opzijzetten(self):
        o = self.met_opmerking()
        with mock.patch.object(feedback, "ADRES", ""):
            scherm, _ = self.speel([*self.naar_opmerkingen(), "v", "2", ESC, ESC, ESC], opslag=o)
        self.assertEqual(o.opmerkingen()[0]["status"], "niet")
        self.assertTrue(self.ergens(scherm, "Alles is verstuurd of opzijgezet."))
        self.assertEqual(list(Path(self.docs.name).glob("*.txt")), [])


if __name__ == "__main__":
    unittest.main()
