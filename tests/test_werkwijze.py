"""De vaste werkwijze bewaken: elk onderwerp met klad kent zijn oplossing in klad-regels, en de tips verklappen niets."""

import random
import re
import unittest
from fractions import Fraction

from leeravontuur.kern import catalogus  # noqa: F401  (registreert alle onderwerpen)
from leeravontuur.kern.getal import fmt
from leeravontuur.kern.klad import lees_regel
from leeravontuur.kern.leerjaren import LEERJAREN
from leeravontuur.kern.onderwerp import ONDERWERPEN

ZADEN = 30
# onderwerpen waarin gerekend wordt: die moeten een klad hebben (de vaste werkwijze)
MET_KLAD = {"wiskunde.hoofdrekenen.splitsen", "wiskunde.hoofdrekenen.plusmin", "wiskunde.hoofdrekenen.dubbelhelft",
            "wiskunde.hoofdrekenen.tafels", "wiskunde.procenten.van", "wiskunde.procenten.korting",
            "wiskunde.breuken.van", "wiskunde.breuken.optellen", "wiskunde.eenheden.tijd", "wiskunde.eenheden.geld",
            "wiskunde.eenheden.snelheid", "wiskunde.eenheden.klok", "wiskunde.meetkunde.formules",
            "wiskunde.meetkunde.schaal"}


def vragen(o):
    for jaar in LEERJAREN:
        if not o.aangeboden(jaar):
            continue
        for zaad in range(ZADEN):
            yield jaar, zaad, o.maak(jaar, rng=random.Random(zaad))


def als_getal(x):
    if isinstance(x, Fraction):
        return x
    return Fraction(str(x))


class TestWerkwijze(unittest.TestCase):
    def test_elk_rekenonderwerp_heeft_klad(self):
        for oid in MET_KLAD:
            self.assertIn(ONDERWERPEN[oid].klad, ("ja", "verplicht"), oid)

    def test_oplossing_klopt_en_eindigt_op_het_antwoord(self):
        for oid, o in ONDERWERPEN.items():
            for jaar, zaad, v in vragen(o):
                if not o.klad_voor(v):
                    continue
                with self.subTest(oid=oid, jaar=jaar, zaad=zaad, vraag=v.tekst):
                    opl = o.oplossing(v)
                    self.assertTrue(opl and opl.stappen, "geen oplossing")
                    for st in opl.stappen:
                        r = lees_regel(st.reken)
                        self.assertTrue(r.juist, f"{st.reken}: {r.melding}")
                    self.assertEqual(lees_regel(opl.stappen[-1].reken).uitkomst % (1440 if v.invoer == "klok" else 10 ** 9),
                                     als_getal(v.antwoord) % (1440 if v.invoer == "klok" else 10 ** 9),
                                     opl.stappen[-1].reken)

    def test_geen_vraagteken_als_hulptoets(self):
        """#122: de hulptoets is F1; geen tip zegt nog "Druk ?"."""
        for oid, o in ONDERWERPEN.items():
            for jaar, zaad, v in vragen(o):
                with self.subTest(oid=oid, jaar=jaar, zaad=zaad):
                    for tip in [o.tip(v), *o.tips(v)]:
                        self.assertNotIn("Druk ?", tip or "")
                break  # één leerjaar en één zaad per onderwerp volstaat

    def test_tips_verklappen_het_antwoord_niet(self):
        for oid, o in ONDERWERPEN.items():
            for jaar, zaad, v in vragen(o):
                if not o.klad_voor(v):
                    continue
                antwoord = v.verwacht.split(" ")[0] if v.invoer in ("klok", "duur") else fmt(v.antwoord) \
                    if not isinstance(v.antwoord, Fraction) else None
                if not antwoord or re.search(rf"(?<![\d,./]){re.escape(antwoord)}(?![\d,/])", v.tekst):
                    continue  # het antwoord staat al in de vraag (bv. een omzetting terug)
                with self.subTest(oid=oid, jaar=jaar, zaad=zaad, vraag=v.tekst):
                    # de tip uit de oplossing (het begin van het klad) mag de uitkomst niet tonen; de vaste tips
                    # (bv. "een uur heeft 60 minuten") zijn algemeen en schreven we zelf
                    for tip in (t for t in o.tips(v) if t.startswith("Begin je klad zo:")):
                        getoond = tip.split("=", 1)[1]  # wat na de eerste = staat: de tussenstappen
                        self.assertNotRegex(getoond, rf"(?<![\d,./]){re.escape(antwoord)}(?![\d,/])", tip)

    def test_splitsen_vraagt_eerst_een_splitsing(self):
        o = ONDERWERPEN["wiskunde.hoofdrekenen.splitsen"]
        from leeravontuur.kern.wiskunde.inzicht import SPLITS_SOORTEN
        for jaar, zaad, v in vragen(o):
            with self.subTest(jaar=jaar, zaad=zaad, vraag=v.tekst):
                if v.data["soort"] in SPLITS_SOORTEN:  # handig rekenen (0.48): klad mag, maar moet niet
                    self.assertNotEqual(o.klad_voor(v), "verplicht")
                    continue
                self.assertFalse(o.klad_klaar(v, [])[0])
                self.assertFalse(o.klad_klaar(v, [lees_regel(f"{v.tekst} {fmt(v.antwoord)}")])[0])
                self.assertTrue(o.klad_klaar(v, [lees_regel(st.reken) for st in o.oplossing(v).stappen])[0])


if __name__ == "__main__":
    unittest.main()


class TestVoorbeeldIsNooitHetAntwoord(unittest.TestCase):
    """1.57.2: "Wat is de schaal? (typ bv. 1:500)" mag niet staan als 1:500 juist is, en "bv. C4" niet als de schat op C4 ligt."""

    def test_elk_voorbeeld_in_een_hint_heeft_een_ander(self):
        from leeravontuur.kern import werkwijze as W
        teksten = [*W.HINTS.values(), *W.ONLEESBAAR.values(), *W.VRAAGSTUK_HINTS.values(), *W.VRAAGSTUK_ONLEESBAAR.values(), W.GEEN_GETAL]
        vorm = re.compile(r"\d u \d+ min|\d r(?:est)? \d|\(3, −2\)|C4|\d+[.]\d+|-?\d+(?:,\d+)?(?:/\d+)?|kwart over drie|vijf voor half vier|(?<=, )half vier"
                          r"|vierduizend zeventig|heeft gefietst")
        gezien = 0
        for tekst in teksten:
            for voorbeeld in vorm.findall(re.sub(r"\(of 95 voor 95 minuten\)|of 1\d\d\d|of 2u15|hoogstens 59", "", tekst)):
                if voorbeeld == "1":      # "1 3/4": het gemengde getal, samen met 3/4
                    voorbeeld = "1 3/4"
                gezien += 1
                self.assertNotIn(voorbeeld, W.ander_voorbeeld(tekst, voorbeeld), tekst)
        self.assertGreater(gezien, 20)

    def test_een_ander_antwoord_verandert_niets(self):
        from leeravontuur.kern import werkwijze as W
        for tekst in W.HINTS.values():
            self.assertEqual(W.ander_voorbeeld(tekst, "12345"), tekst)

    def test_in_elke_vraag_die_een_voorbeeld_geeft(self):
        zelf = {"wiskunde.meetkunde.coordinaten": 0, "wiskunde.meetkunde.schaal": 0}
        for vid in zelf:
            for jaar in LEERJAREN:
                for i in range(1500):
                    v = ONDERWERPEN[vid].maak(jaar, rng=random.Random(i))
                    voorbeeld = re.search(r"[Tt]yp bv\. (1:\d+|[A-Z]\d|\(.*?\))", v.tekst)
                    if voorbeeld:
                        zelf[vid] += voorbeeld[1] not in ("C4", "(2, −3)", "1:500")
                        self.assertNotEqual(voorbeeld[1].replace(" ", ""), v.verwacht.replace(" ", ""), v.tekst)
        self.assertTrue(all(zelf.values()), zelf)    # het geval kwam echt voor

    # tips met een vast voorbeeld: {onderwerp: antwoorden die gewoon een woord van de uitleg zijn}
    TIPS = {"wiskunde.meetkunde.schaal": (), "wiskunde.breuken.herkennen": (), "wiskunde.breuken.kommagetal": (), "wiskunde.eenheden.tijd": (),
            "wiskunde.eenheden.snelheid": (), "wiskunde.eenheden.klok": (), "frans.werkwoorden.aller_faire": (), "frans.werkwoorden.etre_avoir": (),
            "frans.werkwoorden.passe_compose": (), "frans.werkwoorden.omzetten": (), "taal.werkwoordspelling.vt_sterk": (),
            "frans.woordenschat.getallen": ("11", "16", "un", "quatre")}

    def test_een_tip_toont_het_antwoord_niet(self):
        """1.57.2: "Tu ___ du vélo (faire)" kreeg "je fais, tu fais", en bij "Wat is de schaal?" stond de schaal in de tip."""
        for vid, gewoon in self.TIPS.items():
            o = ONDERWERPEN[vid]
            for jaar in LEERJAREN:
                for i in range(120):
                    v = o.maak(jaar, rng=random.Random(i))
                    antwoord = v.verwacht.lower()
                    zoek = re.compile(rf"(?<![\w,.]){re.escape(antwoord)}(?![\w]|[,.]\d)")
                    if antwoord in gewoon or zoek.search(v.tekst.lower()) or v.invoer in ("getal", "breuk") and antwoord.isdigit() and int(antwoord) < 10:
                        continue
                    for tip in o.tips(v):
                        self.assertIsNone(zoek.search(tip.lower()), (vid, jaar, v.tekst, antwoord, tip))


class TestTekstenInDeKern(unittest.TestCase):
    """E2 (0.43.2): de teksten van de werkwijze staan in de kern (kern/werkwijze.py); de schermen tonen ze alleen."""

    def test_tip_titel_en_nummer(self):
        from leeravontuur.kern import werkwijze as W
        self.assertEqual(W.tip_titel(0, 3), "Tip")
        self.assertEqual(W.tip_titel(2, 4), "Tip 2 van 4")
        self.assertEqual(W.tip_titel(2, 3, bolletjes=True), "Tip 2 van 3  ●●○")
        for tekst in ("Tip 2: eerst dit", "Tip 2 van 3: eerst dit", "Tip: eerst dit"[5:]):
            self.assertEqual(W.tip_zonder_nummer(tekst), "eerst dit")
        self.assertEqual(W.kop_fout(None, ""), "✘ Niet juist.")
        self.assertEqual(W.kop_fout("12", "  1 s"), "✘ Niet juist. Het juiste antwoord is 12.  1 s")

    def test_schermen_hebben_geen_eigen_kopie(self):
        """Een tekst uit kern/werkwijze.py staat nergens nog letterlijk in de terminal."""
        import pathlib
        from leeravontuur.kern import werkwijze as W
        teksten = [f'"{t}"' for t in (W.LEEG, W.GEEN_GETAL, W.GEEN_TIPS, W.BEWAARD, W.SPIEK_TIP, *W.LOF,
                                      *W.HINTS.values(), *W.ONLEESBAAR.values())]  # als losse tekst in de code
        teksten += ["Het juiste antwoord is {v.verwacht}", "loste het zo op", "Probeer nog eens!"]
        terminal = pathlib.Path(W.__file__).parent.parent / "terminal"
        for p in terminal.rglob("*.py"):
            code = p.read_text(encoding="utf-8")
            for tekst in teksten:
                self.assertFalse(tekst in code, f"{p.name}: {tekst}")

    def test_vraagstuk_tips_uit_de_kern(self):
        from leeravontuur.kern.wiskunde import vraagstukken as VS
        o = ONDERWERPEN["wiskunde.vraagstukken.oplossen"] if "wiskunde.vraagstukken.oplossen" in ONDERWERPEN else \
            next(o for o in ONDERWERPEN.values() if o.id.endswith("oplossen"))
        v = o.maak(LEERJAREN[1], rng=random.Random(1))
        for nr in range(1, VS.AANTAL_TIPS + 1):
            tekst = VS.tip(v.model, nr, [], set())
            self.assertTrue(tekst and not tekst.startswith("Tip"), (nr, tekst))
