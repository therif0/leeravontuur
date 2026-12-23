"""Taal T3 (0.57.0): Spelling (2): d/t, b/p, ch/g aan het eind (met de verlengstap), ei/ij en au/ou, de doffe klank.
De lijsten met een gat ("hon[d|t]"), gat_uit, de foutmakers en de denkfouten, de vragen per leerjaar, de herhaalbak
per woord en de verlengstap."""

import curses
import json
import random
import textwrap
import unittest
from collections import Counter

from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
from leeravontuur.kern import leerlijnen, reeks
from leeravontuur.kern.onderwerp import ONDERWERPEN
from leeravontuur.kern.taal import spelling as S
from leeravontuur.terminal import curriculum as CU
try:
    from .test_gemengd import geoefend
    from .test_schermen import ESC, OK, Basis, naar
    from .test_t2_spelling import vaste_vraag
except ImportError:
    from test_gemengd import geoefend
    from test_schermen import ESC, OK, Basis, naar
    from test_t2_spelling import vaste_vraag

SOORTEN = ("el", "ei", "dk")
ONDERWERP = {"el": S.EINDLETTERS, "ei": S.EI_AU, "dk": S.DOFFE_KLANK}
REGELS = {"el": {"d", "t", "b", "p", "g", "ch", "cht", "ds"},
          "ei": {"ei", "ij", "au", "ou"},
          "dk": {"ig", "lijk", "heid", "voorvoegsel"}}
JAREN = ("3", "4", "5", "6", "m1")


def woorden_van_zin(zin):
    return [t.strip(".,!?").lower() for t in zin.split()]


class TestGatUit(unittest.TestCase):
    def test_voorbeelden(self):
        self.assertEqual(S.gat_uit("tr[ei|ij]n"), ("trein", "tr_n", ("ei", "ij"), "trijn"))
        self.assertEqual(S.gat_uit("hon[d|t]"), ("hond", "hon_", ("d", "t"), "hont"))
        self.assertEqual(S.gat_uit("[ij|ei]s"), ("ijs", "_s", ("ei", "ij"), "eis"))
        self.assertEqual(S.gat_uit("'s avon[ds|ts]"), ("'s avonds", "'s avon_", ("ds", "ts"), "'s avonts"))

    def test_de_volgorde_van_de_keuzes_verklapt_niets(self):
        self.assertEqual(S.gat_uit("t[ij|ei]d")[2], S.gat_uit("tr[ei|ij]n")[2])


class TestLijsten(unittest.TestCase):
    def test_elk_woord_is_volledig(self):
        for soort in SOORTEN:
            gezien, gaten = set(), set()
            for w in S.lijst(soort):
                woord, gat, keuzes, fout = S.gat_uit(w["gat"])
                self.assertEqual(w["woord"], woord)
                self.assertEqual(S.sleutelwoord(soort, w), woord)
                self.assertNotIn(woord, gezien, f"dubbel in {soort}: {woord}")
                self.assertNotIn((w["lidw"], gat), gaten, f"hetzelfde gat in {soort}: {gat}")
                gezien.add(woord)
                gaten.add((w["lidw"], gat))
                self.assertEqual(gat.count(S.GAT), 1, w)
                self.assertNotEqual(woord, fout, w)
                self.assertIn(w["regel"], REGELS[soort], w)
                self.assertIn(w["leerjaar"], (2, 3, 4, 5, 6), w)
                self.assertIn(w["lidw"], ("", "de", "het"), w)
                if w.get("zin"):
                    self.assertIn(woord.lower(), woorden_van_zin(w["zin"]), w)

    def test_elke_regel_komt_voor(self):
        for soort in SOORTEN:
            self.assertEqual({w["regel"] for w in S.lijst(soort)}, REGELS[soort], soort)

    def test_het_verlengde_woord(self):
        """Elk woord dat je kan verlengen, heeft het langere woord en het begin van de vraag (twee, een, wij)."""
        for w in S.lijst("el"):
            if w["regel"] in ("d", "t", "b", "p", "g") or w.get("verlengd"):
                self.assertIn(w.get("lang"), ("twee", "een", "wij"), w)
                self.assertTrue(w["verlengd"].startswith(w["woord"][:1]), w)
                letter = w["regel"]
                self.assertIn(letter, w["verlengd"], w)   # in het lange woord hoor je de letter

    def test_elk_woord_heeft_een_foute_vorm_die_niet_juist_is(self):
        for soort in SOORTEN:
            for w in S.lijst(soort):
                fouten = S.foute_vormen(soort, w)
                self.assertTrue(fouten, w)
                self.assertEqual(fouten[0][0], S.gat_uit(w["gat"])[3], w)   # de foute vorm van het gat eerst
                for vorm, code in fouten:
                    self.assertNotEqual(S.normaal(vorm), S.normaal(w["woord"]), w)
                    self.assertIn(code, S.DENKFOUT_TEKST, code)
                    self.assertIn(code, S.DENKFOUTEN, code)

    def test_een_zin_voor_de_foutenjager(self):
        for soort in SOORTEN:
            for w in S.lijst(soort):
                if not w.get("zin"):
                    continue
                zin, plek, fout = S.zin_met_fout(soort, w)
                self.assertEqual(zin.woorden[plek].tekst.lower(), fout.lower(), w)
                self.assertIn("___", S.zin_met_puntjes(w), w)


class TestLeerlijnen(unittest.TestCase):
    def test_geldig(self):
        for o in ONDERWERP.values():
            pad = leerlijnen.MAP / f"{o.id}.json"
            self.assertEqual(leerlijnen.valideer(json.loads(pad.read_text(encoding="utf-8"))), [])
            self.assertIn(o.id, ONDERWERPEN)

    def test_elk_leerjaar_heeft_woorden(self):
        for o in ONDERWERP.values():
            for jaar in JAREN:
                self.assertTrue(o.woorden(o.parameters(o.jaar_voor(jaar))), (o.id, jaar))

    def test_verlengen_tot_het_vijfde(self):
        """Verlengen als stap op Makkelijk en Normaal (de ontwikkelaar 9/12, vraag 7); Moeilijk vult meteen het gat in."""
        for jaar, aan in (("3", True), ("4", True), ("5", True), ("6", False), ("m1", False)):
            self.assertEqual(S.EINDLETTERS.parameters(jaar)["stap_voor_stap"], aan, jaar)


class TestVragen(unittest.TestCase):
    def test_25_vragen_per_leerjaar(self):
        rng = random.Random(7)
        for soort, o in ONDERWERP.items():
            for jaar in JAREN:
                p = o.parameters(o.jaar_voor(jaar))
                for _ in range(25):
                    v = o.maak(jaar, rng=rng)
                    w = o.w(v)
                    self.assertLessEqual(w["leerjaar"], p["max_leerjaar"], v.sleutel)
                    self.assertIn(v.data["vorm"], p["vormen"])
                    self.assertIn(v.invoer, ("spelling", "meerkeuze", "spellingstappen"))
                    self.assertEqual(o.onderwerp_van_sleutel(v.sleutel), v.data["onderwerp"])
                    self.assertLessEqual(len(v.tekst), 76, v.tekst)
                    if v.invoer == "spelling":
                        self.assertLessEqual(len(v.antwoord), 20, v)
                        self.assertTrue(o.nakijken(v, v.antwoord.upper() + " "))
                        self.assertTrue(o.nakijken(v, w["woord"]))       # bij het gat mag ook het hele woord
                    elif v.invoer == "meerkeuze":
                        self.assertIn(v.antwoord, v.model.opties)
                        self.assertEqual(len(set(v.model.opties)), len(v.model.opties))
                        self.assertTrue(o.nakijken(v, v.antwoord))
                    else:
                        stappen = S.stappen(v)
                        self.assertGreaterEqual(len(stappen), 2)
                        self.assertEqual(len(S.stappen(v, direct=True)), 1)
                        laatste = stappen[-1]
                        self.assertTrue(S.nakijken_stap(laatste, laatste.juist[0]))

    def test_het_gat_toont_het_lidwoord(self):
        """"de kra_" en niet "kra_": het lidwoord zegt welk woord (krab, geen krap)."""
        o = S.EINDLETTERS
        v = o.vraag(S.woord_van("el", "krab"), "gat", o.parameters("6"), random.Random(1))
        self.assertEqual(v.tekst, "de kra_  (b of p?)")
        self.assertEqual(v.invoer, "spelling")
        self.assertEqual(v.nadruk, (v.tekst.index("_"),))
        self.assertTrue(o.nakijken(v, "b") and o.nakijken(v, "krab"))
        self.assertFalse(o.nakijken(v, "p") or o.nakijken(v, "krap"))

    def test_typen_bij_de_eindletters(self):
        o = S.EINDLETTERS
        v = o.vraag(S.woord_van("el", "hond"), "typ", o.parameters("4"), random.Random(1))
        self.assertEqual(v.tekst, "twee honden → één")
        self.assertTrue(o.nakijken(v, "hond"))
        self.assertEqual(o.diagnose(v, "hont")[0], "el_d_t")
        v = o.vraag(S.woord_van("el", "lach"), "typ", o.parameters("4"), random.Random(1))
        self.assertEqual(v.tekst, "wij lachen → ik")

    def test_kiezen_toont_de_zin(self):
        o = S.EI_AU
        v = o.vraag(S.woord_van("ei", "trein"), "kies", o.parameters("4"), random.Random(1))
        self.assertEqual(v.tekst, "Welke schrijfwijze past? De ___ vertrekt om acht uur.")
        self.assertEqual(sorted(v.model.opties), ["trein", "trijn"])

    def test_ei_en_au_hebben_geen_typvraag(self):
        """Een woordbeeld zonder gat kan je niet vragen: ei/ij en de doffe klank hebben het gat, kiezen en de
        foutenjager."""
        for o in (S.EI_AU, S.DOFFE_KLANK):
            for w in S.lijst(o.soort):
                self.assertFalse(S.past(o.soort, w, o.parameters("5"), "typ"))


class TestVerlengstap(unittest.TestCase):
    def vraag(self, woord, jaar="4"):
        o = S.EINDLETTERS
        return o.vraag(S.woord_van("el", woord), "gat", o.parameters(jaar), random.Random(1))

    def test_eerst_verlengen_dan_het_gat(self):
        v = self.vraag("hond")
        self.assertEqual(v.invoer, "spellingstappen")
        verleng, gat = S.stappen(v)
        self.assertEqual((verleng.naam, verleng.soort, verleng.voor), ("verleng", "typ", "twee"))
        self.assertTrue(S.nakijken_stap(verleng, "Honden "))
        self.assertFalse(S.nakijken_stap(verleng, "honten"))
        self.assertEqual(S.diagnose_stap(v, verleng, "hond")[0], "sp_verleng")
        self.assertEqual(S.kort(verleng, v), "twee honden")
        self.assertEqual(gat.voor, "hon_")
        self.assertTrue(S.nakijken_stap(gat, "d") and S.nakijken_stap(gat, "hond"))
        self.assertEqual(S.diagnose_stap(v, gat, "t")[0], "el_d_t")

    def test_tab_en_moeilijk_vullen_meteen_het_gat_in(self):
        v = self.vraag("hond")
        self.assertEqual([s.naam for s in S.stappen(v, direct=True)], ["vorm"])
        self.assertEqual(self.vraag("hond", "6").invoer, "spelling")

    def test_geen_verlengstap_bij_cht_en_ds_en_woordbeelden(self):
        for woord in ("nacht", "steeds", "toch"):
            self.assertEqual(self.vraag(woord).invoer, "spelling", woord)
        self.assertEqual(self.vraag("lach").invoer, "spellingstappen")   # lach → wij lachen: dat helpt wel

    def test_ei_en_doffe_klank_zonder_stap(self):
        for o in (S.EI_AU, S.DOFFE_KLANK):
            w = S.lijst(o.soort)[0]
            self.assertEqual(o.vraag(w, "gat", o.parameters("4"), random.Random(1)).invoer, "spelling")


class TestHerhaalbak(unittest.TestCase):
    def test_hetzelfde_woord_terug(self):
        for o, groep in ((S.EINDLETTERS, "el/hond"), (S.EI_AU, "ei/trein"), (S.DOFFE_KLANK, "dk/gezellig"),
                         (S.EINDLETTERS, "el/'s avonds")):
            for z in range(10):
                v = o.maak_herhaling({"onderwerp": groep}, "5")
                self.assertEqual(o.onderwerp(v), groep)
                self.assertEqual(o.herhaal_data(v), {"onderwerp": groep})

    def test_onbekend_woord_crasht_niet(self):
        for o in ONDERWERP.values():
            v = o.maak_herhaling({"onderwerp": f"{o.soort}/bestaatniet"}, "5")
            self.assertTrue(v.data["onderwerp"].startswith(o.soort + "/"))
            v = o.maak_herhaling({"onderwerp": "mv/stad"}, "5")
            self.assertTrue(v.data["onderwerp"].startswith(o.soort + "/"))

    def test_sleutel_van_een_ander_onderwerp(self):
        self.assertIsNone(S.EI_AU.onderwerp_van_sleutel("taal.spelling.eindletters:el/hond:gat"))
        self.assertEqual(S.EI_AU.onderwerp_van_sleutel("taal.spelling.ei_au:ei/trein:kies"), "ei/trein")


class TestDenkfouten(unittest.TestCase):
    def test_de_bekende_fouten(self):
        for soort, woord, getypt, code in (
                ("el", "hond", "hont", "el_d_t"), ("el", "hond", "hondt", "el_dt"), ("el", "kat", "kad", "el_d_t"),
                ("el", "web", "wep", "el_b_p"), ("el", "dag", "dach", "el_g_ch"), ("el", "lach", "lag", "el_g_ch"),
                ("el", "nacht", "nagt", "el_cht"), ("el", "steeds", "steets", "el_ds"),
                ("el", "toch", "tog", "el_woordbeeld"),
                ("ei", "trein", "trijn", "ei_woordbeeld"), ("ei", "oud", "aud", "ei_woordbeeld"),
                ("dk", "gezellig", "gezellijk", "dk_ig_lijk"), ("dk", "vriendelijk", "vriendelig", "dk_ig_lijk"),
                ("dk", "gezellig", "gezelluk", "dk_uk"), ("dk", "prettig", "prettich", "dk_ich"),
                ("dk", "waarheid", "waarhijd", "dk_heid"), ("dk", "verhaal", "vurhaal", "dk_voorvoegsel")):
            w = S.woord_van(soort, woord)
            self.assertIsNotNone(w, woord)
            self.assertEqual(S.diagnose(soort, w, getypt)[0], code, (woord, getypt))

    def test_het_gat(self):
        w = S.woord_van("el", "hond")
        self.assertIsNone(S.diagnose("el", w, "d", gat=True))
        self.assertIsNone(S.diagnose("el", w, "Hond", gat=True))
        self.assertEqual(S.diagnose("el", w, "t", gat=True)[0], "el_d_t")
        self.assertEqual(S.diagnose("ei", S.woord_van("ei", "trein"), "ij", gat=True)[0], "ei_woordbeeld")

    def test_juist_geeft_geen_diagnose(self):
        for soort in SOORTEN:
            for w in S.lijst(soort):
                self.assertIsNone(S.diagnose(soort, w, w["woord"]), w)

    def test_elke_melding_past_in_twee_regels_en_verklapt_niets(self):
        from leeravontuur.terminal import indeling as I
        teksten = {S.DENKFOUT_TEKST[c] for c in S.DENKFOUT_TEKST if c[:3] in ("el_", "ei_", "dk_")}
        for t in teksten:
            self.assertLessEqual(len(textwrap.wrap("✘ " + t, 56)), I.MELDING_KLEIN_MAX, t)
        for soort in SOORTEN:
            for w in S.lijst(soort):
                for vorm, code in S.foute_vormen(soort, w):
                    tekst = f" {S.DENKFOUT_TEKST[code]} ".replace(",", " ").replace(".", " ").lower()
                    self.assertNotIn(f" {w['woord'].lower()} ", tekst, (w, code))
        v = S.EINDLETTERS.vraag(S.woord_van("el", "hond"), "gat", S.EINDLETTERS.parameters("4"), random.Random(1))
        melding = S.diagnose_stap(v, S.stappen(v)[0], "x")[1]
        self.assertLessEqual(len(textwrap.wrap("✘ " + melding, 56)), I.MELDING_KLEIN_MAX)
        self.assertNotIn("honden", melding)

    def test_uitleg_tips_en_spiekbrief(self):
        for soort, o in ONDERWERP.items():
            for w in S.lijst(soort):
                regel = S.uitleg(soort, w)[0]
                self.assertTrue(regel.startswith(w["woord"] + ":") or regel.startswith(w["woord"] + " ("), regel)
            v = o.maak("5", rng=random.Random(2))
            self.assertTrue(o.tips(v))
            self.assertEqual(o.kop_op_spiekbrief(v), S.KOP[soort])
            for regel, _ in o.spiekbrief():  # past in het vak Leerstof bij 80×24 (56 breed)
                self.assertLessEqual(len(regel), 56, regel)
        self.assertIn("twee honden", S.uitleg("el", S.woord_van("el", "hond"))[0])
        self.assertIn("Familie: treinen", S.uitleg("ei", S.woord_van("ei", "trein"))[0])


BS = curses.KEY_BACKSPACE
TAB = "\t"
SPELLING = ("taal.spelling.meervoud", "taal.spelling.verkleinwoord", "taal.spelling.lettergreep",
            "taal.spelling.eindletters", "taal.spelling.ei_au", "taal.spelling.doffe_klank")


class TestScherm(Basis):
    def speel_vraag(self, o, woord, vorm, toetsen, niveau=OK):
        with vaste_vraag(o, woord, vorm):
            scherm, app = self.speel([*naar(o.id, "Enter", niveau=niveau), *toetsen, ESC, ESC])
        for b in scherm.beelden:
            for regel in b.splitlines():
                self.assertLessEqual(len(regel), 120, regel)
        return scherm, app.opslag.recente_antwoorden(app.kind.id, o.id, 5)

    def test_verlengen_dan_het_gat(self):
        scherm, a = self.speel_vraag(S.EINDLETTERS, "hond", "gat", [*"honden", OK, "d", OK])
        self.assertTrue(self.ergens(scherm, "Stap 1 van 2: Maak het woord langer."))
        self.assertTrue(self.ergens(scherm, "Stap 2 van 2: Typ wat er op de plaats van _ komt: d of t?"))
        self.assertTrue(self.ergens(scherm, "Meteen juist!"))
        self.assertTrue(self.ergens(scherm, "hond  (twee honden)"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_verlengen_fout_dan_tweede_kans(self):
        scherm, a = self.speel_vraag(S.EINDLETTERS, "hond", "gat",
                                     [OK, *"hond", OK, *[BS] * 4, *"honden", OK, "d", OK])
        self.assertTrue(self.ergens(scherm, "Typ eerst het woord."))
        self.assertTrue(self.ergens(scherm, "Maak het woord langer: twee …"))
        self.assertTrue(self.ergens(scherm, "Juist, met een tweede kans bij: het verlengen."))
        self.assertIn('"eerste_fout": "verleng"', a[0]["extra"])

    def test_tab_en_moeilijk(self):
        scherm, a = self.speel_vraag(S.EINDLETTERS, "hond", "gat", [TAB, "d", OK])
        self.assertTrue(self.ergens(scherm, "Tab stappen"))
        self.assertTrue(a and a[0]["juist"], a)
        scherm, a = self.speel_vraag(S.EINDLETTERS, "hond", "gat", ["t", OK, BS, "d", OK], niveau="3")
        self.assertFalse(self.ergens(scherm, "Stap 1 van"))
        self.assertTrue(self.ergens(scherm, "de hon_  (d of t?)"))
        self.assertTrue(self.ergens(scherm, "hoor je dan een d of een t?"))

    def test_foutenjager_met_de_muis(self):
        scherm, a = self.speel_vraag(S.EI_AU, "trein", "foutenjager", [("klik_op", ("woord", 1)), *"trein", OK])
        self.assertTrue(self.ergens(scherm, "De trijn vertrekt"))
        self.assertTrue(self.ergens(scherm, "Meteen juist!"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_kiezen_met_de_zin(self):
        o = S.DOFFE_KLANK
        v = o.vraag(S.woord_van("dk", "gezellig"), "kies", o.parameters("5"), random.Random(1))
        self.assertEqual(sorted(v.model.opties), ["gezellig", "gezellijk", "gezelluk"])
        scherm, a = self.speel_vraag(o, "gezellig", "kies", [])
        self.assertTrue(self.ergens(scherm, "Welke schrijfwijze past? Het was een ___ feest."))
        self.assertFalse(self.ergens(scherm, "feest. ?"))   # een zin met een gat krijgt geen ? erachter

    def test_in_het_menu(self):
        scherm, _ = self.speel([*naar(S.DOFFE_KLANK.id, "Enter", niveau=None), ESC, ESC, ESC])
        for label in ("d/t, b/p, ch/g aan het eind", "ei/ij, au/ou", "De doffe klank (-ig, -lijk)", "Gemengd"):
            self.assertTrue(self.ergens(scherm, label), label)


class TestGemengd(Basis):
    def met_spelling(self):
        o = self.opslag(("Test", "5"))
        geoefend(o, o.kinderen()[0].id, *SPELLING)
        return o

    def test_de_reeks_komt_uit_de_onderwerpen_van_spelling(self):
        o = self.met_spelling()
        d, ids = next((d, ids) for _, d, ids in CU.gemengd_themas() if d.id == "taal.spelling")
        self.assertLessEqual(set(SPELLING), set(ids))     # T4 voegde er 3 bij (tests/test_t4_spelling.py)
        for seed in range(20):
            keuze = reeks.kies_onderwerpen(o, o.kinderen()[0].id, {d.id: ids}, rng=random.Random(seed))
            self.assertEqual(len(keuze), reeks.GEMENGD_AANTAL)
            vids = [v for _, v in keuze]
            self.assertLessEqual(set(vids), set(ids))
            self.assertGreaterEqual(len(Counter(vids)), 3)
            for i in range(len(vids) - reeks.MAX_NA_ELKAAR):   # met één thema: hoogstens 2 na elkaar per onderwerp
                self.assertGreater(len(set(vids[i:i + reeks.MAX_NA_ELKAAR + 1])), 1, vids)

    def test_spelen_in_het_menu(self):
        o = self.met_spelling()
        scherm, app = self.speel([*naar("taal.spelling.gemengd", "Enter", niveau=None), ESC, OK], opslag=o)
        self.assertTrue(self.ergens(scherm, "Vraag 1 van 10"))
        self.assertTrue(self.ergens(scherm, "Leeravontuur › Taal › Spelling › Gemengd"))
        kop = next(r for b in scherm.beelden for r in b.splitlines() if "Vraag 1 van 10" in r)
        labels = [CU.van_opslag(i)[0].label for i in SPELLING]   # het onderwerp staat boven de vraag
        self.assertTrue(any(label in kop for label in labels), kop)
        self.assertIn("spelling gemengd", app._vorige_voorstel()[0])

    def test_nog_niets_geoefend(self):
        scherm, _ = self.speel([*naar("taal.spelling.gemengd", "Enter", niveau=None), OK, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "In Spelling heb je nog niets geoefend."))


if __name__ == "__main__":
    unittest.main()
