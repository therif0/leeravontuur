"""Taal T11 (0.65): de toekomende tijd (ottt) in Alle tijden en het nieuwe onderwerp Alfabet en woordenboek
(kern/taal/woordenboek.py, inhoud/taal/woordenschat/woordenboek.json). Ook: hebben en zijn mogen allebei bij een
werkwoord met hulp_beide (reizen, rijden …) in "zet in de vtt"."""

import curses
import random
import re
import unittest
from unittest import mock

from hulp import altijd, klik_in_volgorde
from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
from leeravontuur.kern import foutlog, leerlijnen
from leeravontuur.kern.modellen import LETTERS
from leeravontuur.kern.taal import alle_tijden as A
from leeravontuur.kern.taal import werkwoorden as WW
from leeravontuur.kern.taal import woordenboek as W
try:
    from .test_schermen import ESC, OK, Basis, naar
    from .test_t7_zinsontleding import zet_goed
except ImportError:
    from test_schermen import ESC, OK, Basis, naar
    from test_t7_zinsontleding import zet_goed

WB = W.WOORDENBOEK
AT = A.ALLE_TIJDEN
JAREN = ("3", "4", "5", "6", "m1")


def p(jaar, o=WB):
    return leerlijnen.parameters(o.id, jaar)


class TestLijst(unittest.TestCase):
    def test_groepen(self):
        for g in W.groepen():
            with self.subTest(g=g["letters"]):
                ws = g["woorden"]
                self.assertEqual(ws, sorted(ws))
                self.assertEqual(len(ws), len(set(ws)))
                self.assertGreaterEqual(len(ws), 6)   # genoeg voor "tussen" (5 trefwoorden + het woord)
                for w in ws:
                    self.assertRegex(w, r"^[a-z]+$")
                    self.assertNotIn("ij", w)
                    self.assertNotIn("y", w)
                    self.assertTrue(w.startswith(g["letters"]), w)
                self.assertIn(g["leerjaar"], (3, 4, 5, 6))

    def test_kaartjes(self):
        ids = [k["id"] for k in WB.alle()]
        self.assertEqual(len(ids), len(set(ids)))
        for k in WB.alle():
            with self.subTest(k=k["id"]):
                self.assertEqual(k["soort"], "trefwoord")
                self.assertIn(k["leerjaar"], (4, 5, 6))
                self.assertLessEqual(len(WB.tekst(k)), 108)
                self.assertEqual(len(k["tekst"]), 1)
                self.assertLessEqual(len(k["tekst"][0]), 56)
                self.assertIn(k["woord"], re.findall(r"[a-z]+", k["tekst"][0].lower()))
                self.assertEqual(len(k["fout"]), 2)
                self.assertIn(k["woord"], k["fout"])   # de vorm uit de zin is altijd een foute keuze
                self.assertNotIn(k["juist"], k["fout"])
                for c in k["fout"].values():
                    self.assertIn(c, WB.DENKFOUT_TEKST)
                self.assertLessEqual(len(k["uitleg"]), 112)

    def test_genoeg_per_leerjaar(self):
        regels = {jaar: {k["regel"] for k in WB.kaartjes(p(jaar))} for jaar in ("4", "5", "6")}
        self.assertEqual(regels["4"], {"meervoud", "verkleinwoord"})
        self.assertEqual(regels["5"], {"meervoud", "verkleinwoord", "werkwoord"})
        self.assertEqual(regels["6"], {"meervoud", "verkleinwoord", "werkwoord", "trap"})
        self.assertGreaterEqual(len(WB.kaartjes(p("4"))), 10)

    def test_spiekbrief_verklapt_niets(self):
        woorden = {k["woord"] for k in WB.alle()} | {k["juist"] for k in WB.alle()} | \
            {w for k in WB.alle() for w in k["fout"]}   # de antwoorden en keuzes van "welk woord zoek je op?"
        for regel, _ in WB.SPIEKBRIEF:
            for w in re.findall(r"[a-z]{3,}", regel):
                if w in ("aap", "arm", "auto", "hand", "handdoek") or "→" not in regel and "," not in regel:
                    continue
                self.assertNotIn(w, woorden, regel)
        for code in WB.DENKFOUT_TEKST:
            self.assertIn(code, W.DENKFOUTEN)
            self.assertLessEqual(len(WB.DENKFOUT_TEKST[code]), 112)
        for regel, _ in WB.SPIEKBRIEF:
            self.assertLessEqual(len(regel), 60, regel)


class TestWoordenboek(unittest.TestCase):
    def test_ordenen_per_leerjaar(self):
        """Hoeveel eerste letters de woorden delen, groeit met het leerjaar."""
        for jaar, minst in (("3", 0), ("4", 1), ("5", 2), ("6", 3)):
            for zaad in range(40):
                v = WB.maak_met(p(jaar), random.Random(zaad), {"onderwerp": "wb/orden"})
                ws = v.data["woorden"]
                self.assertEqual(len(ws), 4)
                self.assertNotEqual(v.model.items, ws)
                self.assertEqual(sorted(v.model.items), ws)
                gedeeld = min(W.gedeeld(a, b) for a in ws for b in ws if a != b)
                self.assertGreaterEqual(gedeeld, minst, ws)
                self.assertTrue(WB.nakijken(v, WB.lees_vraag(v, v.verwacht)))
                self.assertTrue(WB.nakijken(v, ", ".join(ws)))
                self.assertFalse(WB.nakijken(v, " / ".join(v.model.items)))
                self.assertEqual(len(WB.uitleg(v)), 2)

    def test_tussen_heeft_altijd_een_juiste_bladzijde(self):
        for jaar in JAREN:
            for zaad in range(60):
                v = WB.maak_met(p(jaar), random.Random(zaad), {"onderwerp": "wb/tussen"})
                doel = v.data["doel"]
                juist = [o for o in v.model.opties if o.split(" – ")[0] < doel < o.split(" – ")[1]]
                self.assertEqual(juist, [v.antwoord], (doel, v.model.opties))
                self.assertEqual(len(v.model.opties), 4)
                self.assertLessEqual(len(v.tekst), 108)
                fout = LETTERS[(v.model.juist + 1) % 4]
                self.assertEqual(WB.diagnose(v, WB.lees_vraag(v, fout))[0], "wb_tussen")
                self.assertEqual(len(WB.uitleg(v)), 3)

    def test_diagnose_bij_ordenen(self):
        f = W.Woordenboek.orden_fout
        self.assertEqual(f(["bal", "bank", "beer"], ["bank", "bal", "beer"]), "wb_volgende_letter")
        self.assertEqual(f(["bal", "kat", "zon"], ["kat", "bal", "zon"]), "wb_eerste_letter")
        self.assertEqual(f(["bal", "balk", "bus"], ["balk", "bal", "bus"]), "wb_kort_eerst")
        self.assertIsNone(f(["bal", "balk"], ["bal", "balk"]))
        self.assertIsNone(f(["bal", "balk"], ["bal"]))

    def test_waarom(self):
        self.assertEqual(W.waarom("bal", "bank"), "‘bal’ voor ‘bank’: de 3de letter beslist, l komt voor n.")
        self.assertEqual(W.waarom("bal", "balk"), "‘bal’ is het begin van ‘balk’: het kortste woord komt eerst.")

    def test_trefwoord(self):
        v = WB.maak_met(p("6"), random.Random(2), {"onderwerp": "wb/wb18"})
        self.assertEqual(v.invoer, "meerkeuze")
        self.assertEqual(v.antwoord, "lopen")
        self.assertEqual(v.model.boven[0], "Noor liep naar de bakker.")
        self.assertEqual(WB.diagnose(v, "liep")[0], "wb_werkwoord")
        self.assertEqual(WB.diagnose(v, "gelopen")[0], "wb_andere_vorm")

    @mock.patch.object(foutlog, "streng", False)
    def test_herhaling_en_vreemde_data(self):
        """Een herhaling: dezelfde soort en moeilijkheid (gelijk), maar andere woorden (het kind zag het antwoord)."""
        for soort in ("wb/orden", "wb/tussen"):
            v = WB.maak_met(p("5"), random.Random(1), {"onderwerp": soort})
            self.assertEqual(WB.onderwerp_van_sleutel(v.sleutel), soort)
            w = WB.maak_herhaling(WB.herhaal_data(v), "5", vermijd={v.sleutel})
            self.assertEqual((w.data["soort"], w.data["gelijk"]), (v.data["soort"], v.data["gelijk"]))
            self.assertNotEqual(w.sleutel, v.sleutel)
        for vreemd in ({"onderwerp": "wb/orden", "gelijk": "x"}, {"onderwerp": "wb/tussen", "gelijk": 9},
                       {"onderwerp": "wb/bestaat-niet"}, {"onderwerp": 7}):
            v = WB.maak_herhaling(vreemd, "4")
            self.assertTrue(v.tekst)

    def test_gewichten(self):
        """Met gewichten (een reeks): orden, tussen en trefwoord komen ongeveer even vaak."""
        rng = random.Random(3)
        tel = {}
        for _ in range(600):
            s = WB.maak("6", gewichten={"x": 1.0}, rng=rng).data["soort"]
            tel[s] = tel.get(s, 0) + 1
        self.assertEqual(set(tel), {"orden", "tussen", "trefwoord"})
        self.assertGreater(min(tel.values()), 120, tel)


class TestToekomendeTijd(unittest.TestCase):
    def d(self, **kw):
        d = {"soort": "zet", "tijd": "ottt", "inf": "fietsen", "o": "Noor", "persoon": "hij", "rest": "in het park"}
        d.update(kw)
        return d

    def test_leerlijn(self):
        self.assertNotIn("ottt", p("5", AT)["tijden"])
        self.assertIn("ottt", p("6", AT)["tijden"])
        self.assertIn("ottt", p("m1", AT)["tijden"])

    def test_welke_tijd(self):
        for zaad in range(40):
            v = AT.maak_met(p("6", AT), random.Random(zaad), {"onderwerp": "welke_tijd/ottt"})
            self.assertTrue(set(v.tekst.lower().replace(".", " ").split()) & set(A.ZAL_VORMEN), v.tekst)
            self.assertEqual(len(v.model.opties), 4)
            self.assertIn(v.antwoord, v.model.opties)
            self.assertEqual(v.model.opties, [o for o in A.OPTIES if o in v.model.opties])   # vaste volgorde
            fout = next(o for o in v.model.opties if o != v.antwoord)
            self.assertEqual(AT.diagnose(v, fout)[0], "ws_toekomend")

    def test_zet(self):
        self.assertTrue(A.nakijken_zet(self.d(), "zal fietsen"))
        self.assertTrue(A.nakijken_zet(self.d(), "fietsen zal"))
        self.assertTrue(A.nakijken_zet(self.d(persoon="jij", o="jij"), "zult fietsen"))
        self.assertTrue(A.nakijken_zet(self.d(persoon="jij", o="jij"), "zal fietsen"))   # jij zal mag ook
        self.assertTrue(A.nakijken_zet(self.d(persoon="mv", o="we"), "zullen fietsen"))
        self.assertFalse(A.nakijken_zet(self.d(persoon="mv", o="we"), "zal fietsen"))
        self.assertEqual(A.diagnose(self.d(), "zal fietst")[0], "ws_ottt_inf")
        self.assertEqual(A.diagnose(self.d(persoon="mv", o="we"), "zal fietsen")[0], "ws_ottt_zal")
        self.assertEqual(A.diagnose(self.d(), "heeft gefietst"), ("ws_toekomend", "Dat is de vtt. De ottt is zal, "
                                                                 "zult of zullen + het hele werkwoord."))
        self.assertIn("Dat is de ovt.", A.diagnose(self.d(), "fietste")[1])
        self.assertIn("Dat is de ott.", A.diagnose(self.d(), "fietst")[1])
        self.assertEqual(A.diagnose(self.d(tijd="vtt"), "zal fietsen")[0], "ws_niet_toekomend")
        self.assertEqual(A.uitleg(self.d()), ["In de ottt (onvoltooid tegenwoordige toekomende tijd): "
                                              "Noor zal in het park fietsen."])
        for code in ("ws_toekomend", "ws_ottt_inf", "ws_ottt_zal", "ws_niet_toekomend", "ws_tijd"):
            self.assertIn(code, A.DENKFOUTEN)

    def test_spiekbrief_verklapt_geen_zin_uit_de_vragen(self):
        """De voorbeelden van de spiekbrief gebruiken een werkwoord dat niet in de lijst staat."""
        self.assertIsNone(next((w for w in WW.lijst() if w["inf"] == "puzzelen"), None))

    def test_hebben_en_zijn_mogen_allebei(self):
        for inf in ("reizen", "rijden"):
            w = WW.ww(inf)
            self.assertTrue(w.get("hulp_beide"), inf)
            d = self.d(tijd="vtt", inf=inf, rest="met de bus")
            self.assertTrue(A.nakijken_zet(d, f"heeft {w['vd']}"))
            self.assertTrue(A.nakijken_zet(d, f"is {w['vd']}"))
            self.assertTrue(A.nakijken_zet(dict(d, tijd="vvt"), f"was {w['vd']}"))
        self.assertFalse(A.nakijken_zet(self.d(tijd="vtt"), "is gefietst"))


def vaste_vraag(o, v):
    return altijd(o, lambda p_, rng, data=None: v)


class TestScherm(Basis):
    def speel_vraag(self, o, v, toetsen, **maat):
        with vaste_vraag(o, v):
            scherm, app = self.speel([*naar(o.id, "Enter", niveau=OK), *toetsen, ESC, ESC, ESC], **maat)
        return scherm, app.opslag.recente_antwoorden(app.kind.id, o.id, 5)

    def test_ordenen_met_toetsen(self):
        v = WB.maak_met(p("5"), random.Random(0), {"onderwerp": "wb/orden"})
        scherm, a = self.speel_vraag(WB, v, [*zet_goed(v.model.items, v.data["woorden"]), OK])
        self.assertTrue(self.ergens(scherm, "Zet de woorden in de volgorde van het alfabet"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_ordenen_fout_toont_de_juiste_volgorde(self):
        v = WB.maak_met(p("5"), random.Random(0), {"onderwerp": "wb/orden"})
        scherm, a = self.speel_vraag(WB, v, [*klik_in_volgorde(v.model.items, v.model.items), OK, OK])
        code = WB.diagnose(v, " / ".join(v.model.items))
        self.assertTrue(code and self.ergens(scherm, code[1][:40]), code)
        laatste = next(b for b in reversed(scherm.beelden) if "┤ Wat ging er mis? ├" in b)
        rijen = [r for r in laatste.splitlines() if "  [ " in r]
        for rij, woord in zip(rijen, v.data["woorden"]):
            self.assertIn(woord, rij)
            self.assertTrue("✔" in rij or "✘" in rij, rij)
        self.assertIn("Zo staan ze in het alfabet", laatste)
        self.assertTrue(a and not a[0]["juist"], a)

    def test_tussen_met_de_muis(self):
        v = WB.maak_met(p("4"), random.Random(5), {"onderwerp": "wb/tussen"})
        scherm, a = self.speel_vraag(WB, v, [("klik_op", ("optie", v.model.juist))])
        self.assertTrue(self.ergens(scherm, f"staat ‘{v.data['doel']}’?"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_trefwoord_fout_met_een_letter(self):
        v = WB.maak_met(p("6"), random.Random(2), {"onderwerp": "wb/wb33"})
        scherm, a = self.speel_vraag(WB, v, [LETTERS[v.model.opties.index("mooiste")]])
        self.assertTrue(self.ergens(scherm, "Dat is de mooiste tekening."))
        self.assertTrue(self.ergens(scherm, WB.DENKFOUT_TEKST["wb_trap"][:40]))
        self.assertTrue(a and not a[0]["juist"], a)

    def test_tip_en_spiekbrief(self):
        v = WB.maak_met(p("3"), random.Random(0), {"onderwerp": "wb/orden"})
        scherm, _ = self.speel_vraag(WB, v, [curses.KEY_F1, curses.KEY_F1, curses.KEY_F1])
        self.assertTrue(self.ergens(scherm, WB.TIPS["orden"][0][:40]))
        self.assertTrue(self.ergens(scherm, "hand, handdoek"))

    def test_elke_soort_past_op_elke_grootte(self):
        vragen = [WB.maak_met(p("6"), random.Random(z), {"onderwerp": g})
                  for z, g in enumerate(("wb/orden", "wb/tussen"))]
        vragen += [WB.vraag(k, random.Random(0)) for k in WB.alle()]
        for v in vragen:
            fout = ([*klik_in_volgorde(v.model.items, v.model.items), OK, OK] if v.invoer == "orden" else
                    [LETTERS[(v.model.juist + 1) % len(v.model.opties)]])
            for h, b in ((30, 120), (40, 120)):
                with self.subTest(v=v.sleutel, grootte=(h, b)):
                    scherm, _ = self.speel_vraag(WB, v, fout, hoogte=h, breedte=b)
                    for beeld in scherm.beelden:
                        self.assertLessEqual(len(beeld.splitlines()), h)
                        for regel in beeld.splitlines():
                            self.assertLessEqual(len(regel), b, regel)
                    for t in (v.model.items if v.invoer == "orden" else [*v.model.boven[:1], *v.model.opties]):
                        self.assertTrue(self.ergens(scherm, t), t)
                    if h == 40:
                        self.assertTrue(self.ergens(scherm, WB.uitleg(v)[0][-25:]), WB.uitleg(v)[0])

    def test_ottt_typen(self):
        v = AT.maak_met(p("6", AT), random.Random(1), {"onderwerp": "zet/ottt"})
        scherm, a = self.speel_vraag(AT, v, [*v.antwoord, "\n"])
        self.assertTrue(self.ergens(scherm, "Zet in de ottt:"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_in_het_menu_en_gemengd(self):
        scherm, _ = self.speel([*naar(WB.id, "Enter", niveau=None), ESC, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "Alfabet en woordenboek"))
        from leeravontuur.terminal import curriculum as C
        ids = [i for _, _, ids in C.gemengd_themas() for i in ids]
        self.assertIn(WB.id, ids)


if __name__ == "__main__":
    unittest.main()
