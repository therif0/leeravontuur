"""De handleiding (docs/handleiding) volgt het programma: elk onderwerp en elk startargument staat erin, elke
verwijzing klopt en de automatische stukken (tabellen per leerjaar, denkfouten, spiekbrieven) zijn bijgewerkt.
Rood? Draai `python3 docs/tools/handleiding.py` en vul de handleiding aan.

De handleiding wordt in één handleidingproject herschreven (zie CLAUDE.md). Tot dan komt een nieuw onderwerp in
NOG_TE_BESCHRIJVEN in plaats van in de handleiding: die lijst is de to-do van dat project."""

import importlib.util
import re
import unittest
from pathlib import Path

from leeravontuur.__main__ import maak_parser
from leeravontuur.kern import catalogus  # noqa: F401  (alle onderwerpen laden)
from leeravontuur.kern.onderwerp import ONDERWERPEN

WORTEL = Path(__file__).resolve().parent.parent
MAP = WORTEL / "docs" / "handleiding"

NOG_TE_BESCHRIJVEN = {"taal.zinsontleding", "taal.werkwoordspelling.tt", "taal.werkwoordspelling.vt_zwak",
                      "taal.werkwoordspelling.vt_sterk", "taal.werkwoordspelling.vd",
                      "taal.werkwoordspelling.naar_vt", "wiskunde.vraagstukken.verhoudingen",
                      "wiskunde.meten.echt", "wiskunde.meetkunde.spiegelen", "wiskunde.meetkunde.figuren",
                      "wiskunde.data.grafieken", "wiskunde.data.kans", "wiskunde.data.logica",
                      "taal.woordsoorten.aanduiden", "taal.werkwoordspelling.alle_tijden",
                      "taal.spelling.meervoud", "taal.spelling.verkleinwoord", "taal.spelling.lettergreep",
                      "taal.spelling.eindletters", "taal.spelling.ei_au", "taal.spelling.doffe_klank",
                      "taal.spelling.hoofdletters", "taal.spelling.tekens", "taal.spelling.leenwoorden",
                      "taal.woordenschat.synoniemen", "taal.woordenschat.woorden_maken",
                      "taal.woordenschat.uitdrukkingen", "taal.woordenschat.taal_en_mensen",
                      "taal.zinsontleding.soorten", "taal.zinsontleding.bouwen", "taal.lezen.teksten", "taal.lezen.tekstsoorten", "taal.zinsontleding.verbinden", "taal.lezen.ordenen", "taal.woordenschat.woordenboek",
                      "frans.woordenschat.familie", "frans.woordenschat.thuis", "frans.woordenschat.tijd", "frans.woordenschat.school", "frans.woordenschat.lichaam", "frans.woordenschat.eten", "frans.woordenschat.vrije_tijd", "frans.woordenschat.weer",
                      "frans.woordenschat.getallen", "frans.woordenschat.woordveld", "frans.lidwoorden.lidwoord",
                      "frans.lidwoorden.deel", "frans.lidwoorden.samen", "frans.lidwoorden.bijvoeglijk",
                      "frans.lidwoorden.structuren", "frans.werkwoorden.etre_avoir", "frans.werkwoorden.er",
                      "frans.werkwoorden.aller_faire", "frans.werkwoorden.wie", "frans.werkwoorden.tabel",
                      "frans.werkwoorden.futur_proche", "frans.werkwoorden.passe_compose",
                      "frans.werkwoorden.welke_tijd", "frans.werkwoorden.omzetten",
                      "frans.voornaamwoorden.onderwerp", "frans.voornaamwoorden.beklemtoond", "frans.voornaamwoorden.bezittelijk",
                      "frans.voornaamwoorden.aanwijzend", "frans.voornaamwoorden.vragend", "frans.voornaamwoorden.lijdend",
                      "frans.zinnen.bouwen", "frans.zinnen.ontkennen", "frans.zinnen.vragen", "frans.zinnen.antwoorden",
                      "frans.zinnen.verbinden", "frans.lezen.teksten", "frans.lezen.naar_nl", "frans.lezen.naar_fr",
                      "frans.lezen.raden",
                      "frans.cultuur.waar", "frans.cultuur.belgie", "frans.cultuur.weetjes",
                      "frans.uit_het_hoofd.presenter", "frans.uit_het_hoofd.semaine", "frans.uit_het_hoofd.jacques", "frans.uit_het_hoofd.magasin", "frans.uit_het_hoofd.famille", "frans.uit_het_hoofd.weekend", "frans.uit_het_hoofd.eigen"}  # onderwerp-ids (bv. "taal.werkwoorden.tt"), leeg na het handleidingproject


def laad_script():
    spec = importlib.util.spec_from_file_location("handleiding_script", WORTEL / "docs" / "tools" / "handleiding.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@unittest.skipUnless(MAP.is_dir(), "de handleiding is niet meegeleverd")
class TestHandleiding(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.paginas = {p: p.read_text(encoding="utf-8") for p in MAP.rglob("*.md")}
        cls.alles = "\n".join(cls.paginas.values())

    def test_elk_onderwerp_staat_erin(self):
        for o in ONDERWERPEN.values():
            if o.id in NOG_TE_BESCHRIJVEN:
                continue
            with self.subTest(o.id):
                self.assertTrue(o.naam in self.alles, f"'{o.naam}' staat nergens in de handleiding")
                self.assertTrue(f"auto:leerlijn {o.id} " in self.alles, f"geen tabel per leerjaar voor {o.id}")
                self.assertTrue(f"auto:denkfouten {o.id} " in self.alles, f"geen denkfouten voor {o.id}")

    def test_nog_te_beschrijven_bestaat(self):
        """Elke id in NOG_TE_BESCHRIJVEN is een echt onderwerp (geen tikfout, niets vergeten na een hernoeming)."""
        for i in NOG_TE_BESCHRIJVEN:
            with self.subTest(i):
                self.assertIn(i, ONDERWERPEN)

    def test_elk_startargument_staat_erin(self):
        tekst = self.paginas[MAP / "startargumenten.md"]
        for a in maak_parser()._actions:
            for naam in a.option_strings:
                if naam not in ("-h",):
                    self.assertTrue(naam in tekst, f"{naam} staat niet in startargumenten.md")

    def test_verwijzingen_kloppen(self):
        for pad, tekst in self.paginas.items():
            for doel in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", tekst):
                if doel.startswith("http"):
                    continue
                with self.subTest(f"{pad.relative_to(MAP)} → {doel}"):
                    self.assertTrue((pad.parent / doel).exists(), f"{doel} bestaat niet")

    def test_automatische_stukken_zijn_bijgewerkt(self):
        script = laad_script()
        for pad, tekst in self.paginas.items():
            with self.subTest(str(pad.relative_to(MAP))):
                self.assertEqual(script.vul_in(tekst), tekst,
                                 "niet bijgewerkt: draai python3 docs/tools/handleiding.py")


if __name__ == "__main__":
    unittest.main()
