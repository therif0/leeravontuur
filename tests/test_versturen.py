"""Opmerkingen versturen via ouder/leraar (kern/feedback.py, Ouder/leraar › Opmerkingen › V).

De regels die dit bewaakt: niets gaat vanzelf weg; ouder/leraar krijgt een pakje (papier/meldingpakje.py) en verstuurt het zelf;
geen enkele naam van een kind gaat mee; een verstuurde of opzijgezette opmerking komt niet opnieuw mee.
"""

import json
import os
import tempfile
import unittest
import xml.dom.minidom
import zipfile
from pathlib import Path
from unittest import mock

from leeravontuur.kern import feedback
from leeravontuur.kern.opslag import Opslag
from leeravontuur.papier import meldingpakje as MP
from leeravontuur.papier import openen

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


class TestPakje(unittest.TestCase):
    BEELD = [[["Hallo ", 252, -1, 0], ["Lien", 208, 236, 1], [", dag 3      │", 252, -1, 0]],
             [["▀▄", 42, 203, 0], [" <7 & 8>", -1, -1, 8]]]

    def melding(self, **extra):
        return {"tijdstip": "2026-12-25T10:05:00", "naam": "Lien", "bron": "kind", "tekst": "- Liens som\n- klopt niet",
                "context": {"waar": "Wiskunde", "vraag": "Lien heeft 7 × 8 knikkers", "melding": "fout",
                            "scherm": ["Hallo Lien, dag 3      │"], "beeld": self.BEELD}, **extra}

    def test_wat_erin_zit(self):
        i = MP.inhoud([self.melding(), self.melding(context={})], {"Lien"})
        self.assertEqual(sorted(i), ["gegevens.json", "melding-1.svg", "melding-1.txt", "melding-2.txt"])
        self.assertIn("- klopt niet", i["melding-1.txt"].split("\n"))   # de regels blijven
        g = json.loads(i["gegevens.json"])
        self.assertEqual((g[0]["nummer"], g[0]["vraag"]), (1, "het kind heeft 7 × 8 knikkers"))
        self.assertNotIn("beeld", g[0])
        self.assertNotIn("Lien", "".join(i.values()))

    def test_de_afdruk_heeft_de_kleuren_en_is_een_geldige_tekening(self):
        svg = MP.afdruk(self.BEELD, {"Lien"})
        teksten = [t.firstChild.data for t in xml.dom.minidom.parseString(svg).getElementsByTagName("text")]
        self.assertIn("het kind", teksten)
        self.assertIn(" <7 & 8>", teksten)
        for kleur in ("#ff8700", "#303030", 'font-weight="bold"'):
            self.assertIn(kleur, svg)

    def test_een_naam_verschuift_de_rand_niet(self):
        for naam in ("Lien", "Jo", "Maximiliaan-Alexander"):
            with self.subTest(naam):
                rij = [(t, None, None, False, False, False) for t in f"│ {naam}, dag 3                    │ Maatje │"]
                nieuw = "".join(c[0] for c in MP._rij_zonder_namen(rij, MP._patroon({naam})))
                self.assertEqual(len(nieuw), len(rij))
                self.assertEqual(nieuw[-10:], "│ Maatje │")
                self.assertIn("het kind, dag 3", nieuw)

    def test_alleen_hele_namen(self):
        z = lambda t: MP.zonder_namen(t, {"Roos", "Jan"})  # noqa: E731
        self.assertEqual(z("Roos, ROOS en Jans hond"), "het kind, het kind en het kinds hond")
        self.assertEqual(z("Een roos in januari, Janneke en Roosmarijn"), "Een roos in januari, Janneke en Roosmarijn")
        self.assertEqual(MP.zonder_namen({"a": ["Jan", 3]}, {"Jan"}), {"a": ["het kind", 3]})
        self.assertEqual(MP.zonder_namen("Jan", {""}), "Jan")

    def test_de_namen_van_alle_kinderen_en_van_een_gewist_kind(self):
        o = Opslag()
        o.nieuw_kind("Noor", 5)
        self.assertEqual(MP.namen_van(o, [self.melding(), self.melding(naam="ouder/leraar", bron="ouder")]), {"Noor", "Lien"})

    def test_een_vaste_naam_die_nooit_een_pakje_overschrijft(self):
        with tempfile.TemporaryDirectory() as d:
            paden = [MP.bewaar(Path(d) / "sub", [self.melding()]).name for _ in range(3)]
        self.assertRegex(paden[0], r"^zevenmijl-melding-\d{4}-\d\d-\d\d\.zip$")
        self.assertEqual(paden[1:], [paden[0].replace(".zip", f"-{n}.zip") for n in (2, 3)])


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

    def versturen(self, o, opent=False):
        """V › Een pakje maken; geeft (scherm, wat er geopend werd, de pakjes)."""
        geopend = []
        with mock.patch.object(openen, "link", side_effect=lambda doel: geopend.append(doel) or opent), \
                mock.patch.object(openen, "toon_in_map", side_effect=lambda pad: geopend.append(str(pad)) or opent):
            scherm, _ = self.speel([*self.naar_opmerkingen(), "v", "1", OK, ESC, ESC, ESC], opslag=o)
        return scherm, geopend, sorted(Path(self.docs.name).glob("zevenmijl-melding-*.zip"))

    def test_zonder_mailprogramma_een_pakje_en_het_adres(self):
        o = self.met_opmerking()
        scherm, geopend, (pad,) = self.versturen(o)
        with zipfile.ZipFile(pad) as z:
            self.assertIn("7 × 8", z.read("melding-1.txt").decode("utf-8"))
        self.assertEqual(len(geopend), 2)
        self.assertEqual(geopend[1], str(pad))           # de map als laatste: zo staat ze vooraan
        for stuk in ("Er is nog niets verstuurd", pad.name, "Open de map hierboven.", "Maak een mail naar hallo@zevenmijl.be."):
            self.assertTrue(self.ergens(scherm, stuk), stuk)
        self.assertEqual(o.opmerkingen()[0]["status"], "verstuurd")

    def test_de_mail_gaat_open_zonder_naam(self):
        o = self.met_opmerking()
        scherm, geopend, (pad,) = self.versturen(o, opent=True)
        self.assertTrue(geopend[0].startswith("mailto:hallo%40zevenmijl.be?subject="))
        self.assertIn(pad.name, geopend[0])
        self.assertNotIn("Lien", geopend[0])
        self.assertTrue(self.ergens(scherm, "Je mail gaat ook open."))

    def test_een_map_waar_niets_in_kan(self):
        o = self.met_opmerking()
        with mock.patch.object(MP, "bewaar", side_effect=OSError("vol")):
            scherm, _ = self.speel([*self.naar_opmerkingen(), "v", "1", ESC, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "! Het pakje kan niet bewaard worden."))
        self.assertEqual(o.opmerkingen()[0]["status"], "nieuw")

    def test_opzijzetten(self):
        o = self.met_opmerking()
        scherm, _ = self.speel([*self.naar_opmerkingen(), "v", "2", ESC, ESC, ESC], opslag=o)
        self.assertEqual(o.opmerkingen()[0]["status"], "niet")
        self.assertTrue(self.ergens(scherm, "Alles is verstuurd of opzijgezet."))
        self.assertEqual(list(Path(self.docs.name).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
