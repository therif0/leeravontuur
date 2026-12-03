"""De beta van de schermen 1.0 (werk/schermen.md): de oefeningen in vakken, alleen met LEERAVONTUUR_BETA=1.
Fase 2: Cijferen (rooster en staartdeling). Fase 3: de vragen met een gewoon antwoordvak (Getallen, Hoofdrekenen,
Breuken en procenten, Meten, Tijd/geld/snelheid), met klad, tips, spiekbrief, tweede kans en Rustig (F3)."""

import curses
import json
import os
import unittest
from unittest import mock

from leeravontuur.kern.onderwerp import ONDERWERPEN
from leeravontuur.terminal import beta
from leeravontuur.terminal import curriculum as CU
from leeravontuur.terminal.oefenaar import Oefenaar

from test_schermen import F1, OK, Basis, naar

TAB = 9
F3 = curses.KEY_F3


class MetBeta:
    def __init__(self, waarde):
        self.waarde = waarde

    def __enter__(self):
        self.oud = os.environ.get("LEERAVONTUUR_BETA")
        if self.waarde is None:
            os.environ.pop("LEERAVONTUUR_BETA", None)
        else:
            os.environ["LEERAVONTUUR_BETA"] = self.waarde

    def __exit__(self, *_):
        if self.oud is None:
            os.environ.pop("LEERAVONTUUR_BETA", None)
        else:
            os.environ["LEERAVONTUUR_BETA"] = self.oud


class TestKeuze(unittest.TestCase):
    def test_alleen_de_domeinen_van_de_beta_en_alleen_als_ze_aan_staat(self):
        labels = {d.label for v in CU.VAKKEN for d in v.domeinen}
        self.assertLessEqual(beta.DOMEINEN, labels)  # elk domein van de beta bestaat in het leerplan
        with MetBeta(None):
            for label in labels:
                self.assertIs(beta.oefenaar_klasse(label), Oefenaar)
        with MetBeta("1"):
            for label in labels:
                self.assertIs(beta.oefenaar_klasse(label), beta.BetaOefenaar if label in beta.DOMEINEN else Oefenaar)

    def test_gewone_vraag(self):
        """Fase 3 tekent alleen een gewoon antwoordvak; een model, een getallenlijn of het klokje volgt in fase 4."""
        tafel = ONDERWERPEN["wiskunde.hoofdrekenen.tafels"].maak("5")
        self.assertTrue(beta.gewoon(tafel))
        lijn = ONDERWERPEN["wiskunde.getallen.getallenlijn"]
        self.assertFalse(any(beta.gewoon(lijn.maak("5")) for _ in range(20)))
        self.assertFalse(beta.gewoon(ONDERWERPEN["wiskunde.cijferen.optellen"].maak("5")))

    def test_vraag_ruim_alleen_een_berekening(self):
        self.assertEqual(beta.vraag_ruim("7 × 8 ="), "7  ×  8  =")
        self.assertEqual(beta.vraag_ruim("35 : 7 = ?"), "35  :  7  =  ?")
        self.assertEqual(beta.vraag_ruim("Hoeveel is 3 + 4 ?"), "Hoeveel is 3 + 4 ?")  # een zin: niet
        self.assertEqual(beta.vraag_ruim("-5 + 3 ="), "-5  +  3  =")  # een min voor een getal blijft vast


class TestScherm(Basis):
    def test_staartdeling_in_vakken_en_bewaard(self):
        o = ONDERWERPEN["wiskunde.cijferen.delen"]
        with MetBeta("1"):
            scherm, app = self.speel([*naar(o, "Enter"), *["0", OK] * 40])
        beeld = next(b for b in scherm.beelden if "Vraag 1 van 10" in b)
        self.assertIn("╭─┤ Vraag 1 van 10 ├", beeld)
        self.assertIn("┤ Tip ├", beeld)
        self.assertTrue(beeld.splitlines()[1].startswith(" Reeks "))  # 24 rijen: de reeks is één regel bovenaan
        self.assertTrue(all(len(r) <= 80 for r in beeld.splitlines()))
        self.assertTrue(self.ergens(scherm, "┤ Wat ging er mis? ├") or self.ergens(scherm, "┤ Uitleg ├")
                        or self.ergens(scherm, "┤ Goed! ├"))
        rij = app.opslag.antwoorden(app.kind.id)[0]
        self.assertEqual(rij["vaardigheid"], o.id)

    def test_geen_klad_bij_cijferen_tab_is_volgende_rij(self):
        """De vader 22/11: Cijferen krijgt geen klad-kolom (het rooster is het rekenwerk); Tab houdt in het rooster zijn
        betekenis (volgende rij)."""
        o = ONDERWERPEN["wiskunde.cijferen.vermenigvuldigen"]
        with MetBeta("1"):
            scherm, _ = self.speel([*naar(o, "Enter"), TAB], hoogte=40, breedte=120)
        self.assertFalse(self.ergens(scherm, "┤ Klad ├"))
        self.assertFalse(self.ergens(scherm, "[Tab] klad"))
        self.assertTrue(self.ergens(scherm, "Tab = volgende rij"))

    def test_spiekbrief_onderaan_op_een_groot_scherm_niet_in_een_examen(self):
        from leeravontuur.kern.reeks import Hulp
        o = ONDERWERPEN["wiskunde.cijferen.optellen"]
        with MetBeta("1"):
            scherm, _ = self.speel([*naar(o, "Enter")], hoogte=46, breedte=150)
        beeld = next(b for b in scherm.beelden if "Vraag 1 van 10" in b)
        self.assertIn("┤ Spiekbrief ├", beeld)
        self.assertIn("▸ OPTELLEN", beeld)
        self.assertFalse(Hulp.EXAMEN.spiekbrief)  # in een examen: geen spiekbrief (spiek = ... and hulp.spiekbrief)

    def test_spiekbrief_scrollt(self):
        """Past de spiekbrief niet: PgDn en het scrollwiel tonen de rest."""
        import curses
        o = ONDERWERPEN["wiskunde.cijferen.vermenigvuldigen"]
        with MetBeta("1"):
            scherm, _ = self.speel([*naar(o, "Enter"), curses.KEY_NPAGE, ("wiel", 1)], hoogte=34, breedte=110)
        beelden = [b for b in scherm.beelden if "┤ Spiekbrief ├" in b]
        self.assertIn("PgUp PgDn", beelden[0])
        self.assertIn("▸ VERMENIGVULDIGEN", beelden[0])
        self.assertNotIn("▸ VERMENIGVULDIGEN", beelden[-1])
        self.assertTrue(all("[Esc] stoppen" in b for b in beelden))

    def test_vrij_oefenen_cijferen(self):
        """Vrij oefenen heeft geen lijst met resultaten: de regel Reeks mag daar niet op vastlopen."""
        o = ONDERWERPEN["wiskunde.cijferen.optellen"]
        with MetBeta("1"):
            scherm, _ = self.speel([*naar(o, "v")])
        self.assertTrue(self.ergens(scherm, "╭─┤ Vrij oefenen: 0 van 0 juist ├"))

    def test_spiekbrief_verliest_geen_letters(self):
        """Een lange regel in de spiekbrief wordt gebroken, nooit afgeknipt (ook met "▸ " ervoor)."""
        o = ONDERWERPEN["wiskunde.hoofdrekenen.plusmin"]
        with MetBeta("1"):
            scherm, _ = self.speel([*naar(o, "Enter")], hoogte=40, breedte=120)
        beeld = vraagbeeld(scherm, "┤ Spiekbrief ├")
        rijen = [r.split("│")[1] for r in beeld.splitlines() if "│" in r and "┤ Spiekbrief" not in r]
        brief = " ".join(w for r in rijen for w in r.split())
        self.assertIn("de tafel van 7 met een 0", brief)

    def test_zonder_beta_het_gewone_scherm(self):
        o = ONDERWERPEN["wiskunde.cijferen.delen"]
        with MetBeta(None):
            scherm, _ = self.speel([*naar(o, "Enter")])
        self.assertFalse(self.ergens(scherm, "╭─┤"))
        self.assertTrue(self.ergens(scherm, "Vraag 1 van 10"))



def vraagbeeld(scherm, tekst="┤ Vraag 1 van 10 ├"):
    return next(b for b in scherm.beelden if tekst in b)


class TestGewoneVraag(Basis):
    """Fase 3: een vraag met een gewoon antwoordvak in vakken."""

    def speel_beta(self, o, toetsen, vorm="Enter", **opties):
        with MetBeta("1"):
            return self.speel([*naar(ONDERWERPEN[o], vorm), *toetsen], **opties)

    def test_in_vakken_en_bewaard_zoals_altijd(self):
        o = "wiskunde.hoofdrekenen.tafels"
        scherm, app = self.speel_beta(o, ["0", OK, "0", OK, OK] * 10)  # fout, nog eens fout, verder
        beeld = vraagbeeld(scherm)
        self.assertIn("╭─┤ Vraag 1 van 10 ├", beeld)
        self.assertIn("┤ Tip ├", beeld)
        self.assertIn("F1 = tip 1 van", beeld)  # vóór F1 alleen welke tip er komt
        self.assertIn("┤ F3 rustig ├", beeld)
        self.assertTrue(beeld.splitlines()[1].startswith(" Reeks "))
        self.assertTrue(all(len(r) <= 80 for r in beeld.splitlines()))
        self.assertTrue(self.ergens(scherm, "┤ Wat ging er mis? ├"))
        rijen = app.opslag.antwoorden(app.kind.id)
        self.assertEqual(len(rijen), 10)
        self.assertTrue(all(r["vaardigheid"] == ONDERWERPEN[o].id for r in rijen))
        self.assertTrue(self.ergens(scherm, "Je score:"))

    def test_tweede_kans(self):
        """Fout = één tweede kans: de vraag blijft open, en pas het tweede antwoord wordt bewaard (met het eerste)."""
        scherm, app = self.speel_beta("wiskunde.hoofdrekenen.plusmin", ["1", OK, "2", OK])
        self.assertTrue(self.ergens(scherm, "Nog niet juist") or self.ergens(scherm, "Probeer nog"))
        rijen = app.opslag.antwoorden(app.kind.id)
        self.assertEqual(len(rijen), 1)
        self.assertEqual(rijen[0]["gegeven"], "2")
        self.assertEqual(json.loads(rijen[0]["extra"])["eerste_fout"], "1")

    def test_klad_kolom_en_na_een_fout_jouw_klad_en_zo_kan_het(self):
        scherm, app = self.speel_beta("wiskunde.hoofdrekenen.plusmin",
                                      [TAB, *"100-1=99", OK, *"5+5=11", OK, TAB, "1", OK, "2", OK], hoogte=40,
                                      breedte=120)
        self.assertTrue(self.ergens(scherm, "┤ Klad ├"))
        self.assertTrue(self.ergens(scherm, "100 − 1 = 99"))
        na = next(b for b in scherm.beelden if "┤ Jouw klad ├" in b)
        self.assertIn("┤ Zo kan het ├", na)
        self.assertIn("┤ Wat ging er mis? ├", na)
        self.assertIn("✘ Niet juist", na)
        self.assertIn("✘", next(r for r in na.splitlines() if "5 + 5 = 11" in r))  # ✔ ✘ ! achter elke regel
        rij = app.opslag.antwoorden(app.kind.id)[0]
        self.assertEqual(json.loads(rij["extra"])["klad"], ["100-1=99", "5+5=11"])

    def test_geen_klad_kolom_waar_geen_klad_is(self):
        scherm, _ = self.speel_beta("wiskunde.getallen.afronden", [])
        self.assertTrue(self.ergens(scherm, "┤ Vraag 1 van 10 ├"))
        self.assertFalse(self.ergens(scherm, "┤ Klad ├"))
        self.assertFalse(self.ergens(scherm, "[Tab]"))

    def test_tips_in_het_vak_tip_dan_de_spiekbrief(self):
        """F1 = tip 1 van n (met ●○ in de rand), … dan de spiekbrief: open waar er plaats is, anders over het hele
        scherm (zoals altijd)."""
        o = ONDERWERPEN["wiskunde.hoofdrekenen.plusmin"]
        scherm, app = self.speel_beta("wiskunde.hoofdrekenen.plusmin", [F1, F1, F1, F1])
        self.assertTrue(self.ergens(scherm, "┤ Tip 1 van 3  ●○○ ├"))
        self.assertTrue(self.ergens(scherm, "┤ Tip 2 van 3  ●●○ ├"))
        self.assertTrue(self.ergens(scherm, "┤ F1 spiekbrief ├"))
        self.assertTrue(self.ergens(scherm, "Kijk in je spiekbrief"))  # de spiekbrief staat open: naar het stuk
        self.assertFalse(self.ergens(scherm, "terug naar je vraag"))
        self.assertGreater(len(o.tips(o.maak("5"))), 0)
        with mock.patch.object(beta.I, "SPIEK_MIN", 99):  # geen plaats: over het hele scherm
            scherm, _ = self.speel_beta("wiskunde.hoofdrekenen.plusmin", [F1, F1, F1, F1])
        self.assertTrue(self.ergens(scherm, "terug naar je vraag"))

    def test_rustig_f3_alleen_vraag_en_klad_en_onthouden(self):
        scherm, app = self.speel_beta("wiskunde.hoofdrekenen.plusmin", [F3, F1])
        rustig = [b for b in scherm.beelden if "┤ F3 alles ├" in b]
        self.assertTrue(rustig)
        self.assertNotIn("┤ Tip ├", rustig[0])
        self.assertNotIn("┤ Spiekbrief ├", rustig[0])
        self.assertNotIn("┤ Maatje ├", rustig[0])
        self.assertEqual(rustig[0].splitlines()[1].strip(), "")  # geen reeks
        self.assertIn("┤ Klad ├", rustig[0])
        self.assertIn("┤ Tip", rustig[-1])  # F1 geeft toch een tip
        self.assertTrue(app.inst.rustig)
        self.assertTrue(app.opslag.instellingen_van(app.kind.id).rustig)  # onthouden voor dit kind
        scherm, app = self.speel_beta("wiskunde.hoofdrekenen.plusmin", [F3], opslag=app.opslag)
        self.assertFalse(app.inst.rustig)  # nog eens F3: alles tonen

    def test_vrij_oefenen(self):
        scherm, app = self.speel_beta("wiskunde.hoofdrekenen.tafels", ["0", OK, "0", OK], vorm="v")
        self.assertTrue(self.ergens(scherm, "╭─┤ Vrij oefenen: 0 van 0 juist ├"))
        self.assertEqual(len(app.opslag.antwoorden(app.kind.id)), 1)

    def test_examen_geen_tips_geen_tweede_kans_niets_verklappen(self):
        from leeravontuur.kern import reeks
        with mock.patch.object(reeks.Hulp, "ALLES", reeks.Hulp.EXAMEN):
            scherm, app = self.speel_beta("wiskunde.hoofdrekenen.plusmin", [F1, "1", OK])
        beeld = vraagbeeld(scherm)
        self.assertNotIn("┤ Tip", beeld)
        self.assertNotIn("┤ Spiekbrief ├", beeld)
        self.assertNotIn("[F1]", beeld)
        self.assertTrue(self.ergens(scherm, "Je antwoord is bewaard."))
        self.assertFalse(self.ergens(scherm, "Niet juist"))
        self.assertFalse(self.ergens(scherm, "Wat ging er mis?"))
        self.assertEqual(len(app.opslag.antwoorden(app.kind.id)), 1)  # geen tweede kans

    def test_een_vraag_met_een_model_blijft_op_het_gewone_scherm(self):
        scherm, _ = self.speel_beta("wiskunde.procenten.van", [])
        self.assertFalse(self.ergens(scherm, "╭─┤ Vraag"))
        self.assertTrue(self.ergens(scherm, "Vraag 1 van 10"))

    def test_past_op_elke_grootte_in_elk_domein(self):
        """Elk onderwerp met gewone vragen: de vraag staat in het vak Vraag en niets valt buiten het scherm."""
        ids = {m.opslag[0] for d in CU.VAKKEN[0].domeinen if d.label in beta.DOMEINEN for m in d.onderwerpen
               if m.opslag and m.opslag[0] in ONDERWERPEN}
        for oid in sorted(ids):
            if not any(beta.gewoon(ONDERWERPEN[oid].maak("5")) for _ in range(30)):
                continue
            for h, w in ((24, 80), (40, 120), (67, 240)):
                with self.subTest(oid=oid, maat=(h, w)):
                    scherm, _ = self.speel_beta(oid, [*"12", OK], hoogte=h, breedte=w)
                    for b in scherm.beelden:
                        self.assertTrue(all(len(r) <= w for r in b.splitlines()))
                        self.assertLessEqual(len(b.splitlines()), h)


class TestKladblad(unittest.TestCase):
    def test_een_lange_regel_eindigt_op_puntjes(self):
        from leeravontuur.terminal.kladblad import kort
        self.assertEqual(kort("12345", 5), "12345")
        self.assertEqual(kort("123456", 5), "1234…")

    def test_rustig_is_een_gewone_instelling(self):
        from leeravontuur.kern.instellingen import Instellingen
        self.assertFalse(Instellingen().rustig)
        self.assertFalse(Instellingen(rustig="ja").gecontroleerd().rustig)


if __name__ == "__main__":
    unittest.main()
