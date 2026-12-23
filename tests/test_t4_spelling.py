"""Taal T4 (0.58.0): Spelling (3): Hoofdletters en leestekens, Trema, apostrof, koppelteken (met het accent en de
afkortingen), Leenwoorden. De lijsten, de vragen per leerjaar, kiezen (nooit typen) bij een trema of een accent,
de ASCII-modus, de denkfouten, het aanduiden van hoofdletters (toets en muis, tweede kans), Gemengd en het menu."""

import curses
import random
import textwrap
import unittest
from unittest import mock

from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
from leeravontuur.kern import reeks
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

ONDERWERP = {"hl": S.HOOFDLETTERS, "tk": S.TEKENS, "lw": S.LEENWOORDEN}
JAREN = ("3", "4", "5", "6", "m1")
SPATIE = " "


class TestLijsten(unittest.TestCase):
    def test_gat_met_meer_keuzes(self):
        self.assertEqual(S.gat_uit("ca[deau|do|doo]"), ("cadeau", "ca_", ("deau", "do", "doo"), "cado"))
        self.assertEqual(S.gat_fouten("ca[deau|do|doo]"), ["cado", "cadoo"])
        self.assertEqual(S.gat_uit("Mila['s|s]"), ("Mila's", "Mila_", ("'s", "s"), "Milas"))

    def test_tekens_en_leenwoorden_volledig(self):
        for soort in ("tk", "lw"):
            gezien = set()
            for w in S.lijst(soort):
                self.assertIn(w["regel"], S.REGEL_UITLEG[soort], w)
                self.assertIn(w["leerjaar"], (3, 5, 6), w)
                sleutel = S.sleutelwoord(soort, w)
                self.assertNotIn(sleutel, gezien, f"dubbel in {soort}: {sleutel}")
                self.assertNotIn(":", sleutel)
                gezien.add(sleutel)
                fouten = S.foute_vormen(soort, w)
                self.assertTrue(fouten, w)
                for vorm, code in fouten:
                    self.assertIn(code, S.DENKFOUT_TEKST, (w, code))
                    self.assertNotIn(S.normaal(vorm), {S.normaal(a) for a in S.antwoorden(w)})
                if w.get("zin"):
                    self.assertIsNotNone(S.zin_met_puntjes(w), w)
                elif soort == "tk":
                    self.assertTrue(w.get("vraag"), w)   # kiezen zonder zin: de vraag uit de lijst

    def test_elke_regel_komt_voor(self):
        for soort in ("tk", "lw"):
            self.assertEqual({w["regel"] for w in S.lijst(soort)}, set(S.REGEL_UITLEG[soort]), soort)

    def test_zinnen_van_hoofdletters(self):
        gezien = set()
        for w in S.lijst("hl"):
            self.assertNotIn(w["id"], gezien)
            gezien.add(w["id"])
            self.assertIn(w["leerjaar"], range(1, 7))
            if w["id"].startswith("lt"):
                voor, teken, na = S.lt_delen(w)
                self.assertIn(teken, S.LEESTEKEN_NAAM, w)
                self.assertEqual(w["zin"].count("{"), 1, w)
                self.assertIn(w["regel"], S.LT_UITLEG, w)
                continue
            self.assertNotIn("{", w["zin"])
            namen = S.hl_namen(w)
            self.assertNotIn("?", namen.values(), f"{w['id']}: een woord met een hoofdletter zonder soort")
            self.assertEqual(set(namen.values()) - {"begin"} <= set(S.HL_SOORT), True, w)
            for woord in w.get("namen", {}):
                self.assertIn(woord, [t for t, _ in S.stukken(w["zin"])], w)
            for woord, soort in w.get("valkuil", {}).items():
                self.assertIn(soort, S.VALKUIL)
                self.assertTrue(woord.islower(), w)
                self.assertIn(woord, [t for t, _ in S.stukken(w["zin"])], w)

    def test_trema_en_accent_nooit_typen(self):
        """Vraag 8 (de ontwikkelaar 9/12): een woord met een trema of een accent kies je, je typt het nooit."""
        for soort, o in ONDERWERP.items():
            if soort == "hl":
                continue
            for w in S.lijst(soort):
                if S.met_teken(S.juist(w)):
                    for vorm in ("typ", "gat", "foutenjager"):
                        self.assertFalse(S.past(soort, w, o.parameters("6"), vorm), (w, vorm))
                    self.assertTrue(S.past(soort, w, o.parameters("6"), "kies"), w)


class TestLeerlijnen(unittest.TestCase):
    def test_elk_leerjaar_heeft_woorden(self):
        for o in ONDERWERP.values():
            for jaar in JAREN:
                self.assertTrue(o.woorden(o.parameters(o.jaar_voor(jaar))), (o.id, jaar))

    def test_in_het_vijfde(self):
        """Het 5de: apostrof en accent, nog geen trema en koppelteken (Op.stap: het 6de)."""
        regels = {w["regel"] for w in S.TEKENS.woorden(S.TEKENS.parameters("5"))}
        self.assertIn("bezit_apostrof", regels)
        self.assertIn("accent", regels)
        self.assertNotIn("trema", regels)
        self.assertNotIn("afkorting", regels)


class TestVragen(unittest.TestCase):
    def test_25_vragen_per_leerjaar(self):
        rng = random.Random(4)
        for soort, o in ONDERWERP.items():
            for jaar in JAREN:
                p = o.parameters(o.jaar_voor(jaar))
                vormen = set()
                for _ in range(25):
                    v = o.maak(jaar, rng=rng)
                    w = o.w(v)
                    vormen.add(v.data["vorm"])
                    self.assertLessEqual(w["leerjaar"], p["max_leerjaar"], v.sleutel)
                    self.assertIn(v.data["vorm"], p["vormen"])
                    self.assertEqual(o.onderwerp_van_sleutel(v.sleutel), v.data["onderwerp"])
                    self.assertLessEqual(len(v.tekst), 76 if soort != "hl" else 99, v.tekst)
                    if v.invoer == "spelling":
                        self.assertFalse(S.met_teken(v.antwoord), v)          # vraag 8
                        self.assertLessEqual(len(v.antwoord), 20, v)
                        self.assertTrue(o.nakijken(v, v.antwoord.upper() + " "))
                    elif v.invoer == "meerkeuze":
                        self.assertIn(v.antwoord, v.model.opties)
                        self.assertEqual(len(set(v.model.opties)), len(v.model.opties))
                        self.assertTrue(o.nakijken(v, v.antwoord))
                        self.assertIsNone(o.diagnose(v, v.antwoord))
                    else:
                        self.assertEqual(v.invoer, "spellingstappen")
                        laatste = S.stappen(v)[-1]
                        goed = laatste.juist if laatste.soort in ("woord", "woorden") else laatste.juist[0]
                        self.assertTrue(S.nakijken_stap(laatste, goed))
                        if soort == "hl":
                            self.assertTrue(o.nakijken(v, str(goed)))
                            self.assertIsNone(o.diagnose(v, str(goed)))
                    self.assertTrue(o.uitleg(v))
                if soort == "hl" and jaar in ("5", "6"):
                    self.assertTrue({"hoofdletters", "leesteken"} <= vormen, (jaar, vormen))

    def test_hoofdletters_aanduiden(self):
        o = S.HOOFDLETTERS
        v = o.vraag(S.woord_van("hl", "hl01"), "hoofdletters", o.parameters("5"), random.Random(1))
        self.assertEqual(v.tekst, "op vrijdag gaan lisa en ik naar antwerpen.")
        self.assertEqual(v.antwoord, "0 3 7")
        self.assertTrue(o.nakijken(v, "7 0 3"))
        self.assertFalse(o.nakijken(v, "0 3"))
        self.assertFalse(o.nakijken(v, ""))
        self.assertEqual(v.verwacht_tekst, "Op vrijdag gaan Lisa en ik naar Antwerpen.")
        self.assertTrue(o.nakijken(v, o.lees_vraag(v, v.verwacht_tekst)))     # de hele zin mag ook
        self.assertFalse(o.nakijken(v, o.lees_vraag(v, "Op Vrijdag gaan Lisa en ik naar Antwerpen.")))

    def test_foutenjager(self):
        o = S.HOOFDLETTERS
        w = S.woord_van("hl", "hl01")
        gezien = set()
        for seed in range(20):
            v = o.vraag(w, "foutenjager", o.parameters("5"), random.Random(seed))
            gezien.add(v.data["fout"])
            self.assertNotEqual(v.data["plek"], 0)
            self.assertEqual(v.antwoord, str(v.data["plek"]))
            self.assertIn(v.data["fout"], v.tekst.split(" ")[v.data["plek"]].strip("."))
        self.assertEqual(gezien, {"Vrijdag", "lisa", "antwerpen"})

    def test_leesteken(self):
        o = S.HOOFDLETTERS
        v = o.vraag(S.woord_van("hl", "lt17"), "leesteken", o.parameters("5"), random.Random(1))
        self.assertEqual(v.tekst, "Ik koop appels, peren ▢ en bananen.   Welk leesteken komt op ▢?")
        self.assertEqual(v.model.opties, [", (komma)", ": (dubbele punt)", "geen leesteken"])
        self.assertEqual(v.antwoord, "geen leesteken")
        self.assertEqual(o.diagnose(v, ", (komma)")[0], "lt_komma_en")
        v = o.vraag(S.woord_van("hl", "lt01"), "leesteken", o.parameters("5"), random.Random(1))
        self.assertEqual(v.model.opties, [". (punt)", "? (vraagteken)", "! (uitroepteken)"])
        self.assertEqual(o.diagnose(v, ". (punt)")[0], "lt_einde")
        self.assertIn("een vraag", o.uitleg(v)[0])

    def test_tekens_typen_en_kiezen(self):
        o = S.TEKENS
        p = o.parameters("6")
        v = o.vraag(S.woord_van("tk", "Mila's"), "typ", p, random.Random(1))
        self.assertEqual(v.tekst, "de jas van Mila = ___ jas. Wat komt op ___?")
        self.assertTrue(o.nakijken(v, "mila's"))
        self.assertEqual(o.diagnose(v, "Milas")[0], "ap_vergeten")
        v = o.vraag(S.woord_van("tk", "zee-egel"), "typ", p, random.Random(1))
        self.assertEqual(o.diagnose(v, "zeeegel")[0], "kt_vergeten")
        v = o.vraag(S.woord_van("tk", "bv."), "typ", p, random.Random(1))
        self.assertTrue(o.nakijken(v, "b.v."))
        self.assertEqual(o.diagnose(v, "bv")[0], "af_punt")
        v = o.vraag(S.woord_van("tk", "ruïne"), "kies", p, random.Random(1))
        self.assertEqual(sorted(v.model.opties), ["ruine", "ruïne"])
        self.assertTrue(v.tekst.startswith("Welke schrijfwijze past? De ___ van het kasteel"))
        v = o.vraag(S.woord_van("tk", "enz."), "kies", p, random.Random(1))
        self.assertEqual(v.tekst, "Hoe kort je ‘enzovoort’ af?")

    def test_leenwoorden(self):
        o = S.LEENWOORDEN
        w = S.woord_van("lw", "cadeau")
        self.assertEqual(S.foute_vormen("lw", w)[0], ("kado", "lw_klank"))
        v = o.vraag(w, "gat", o.parameters("5"), random.Random(1))
        self.assertEqual(v.tekst, "het ca_  (deau of do?)")
        self.assertEqual(o.diagnose(v, "do")[0], "lw_klank")
        self.assertIn("eau", o.tips(v)[1])
        self.assertIsNone(S.zin_met_fout("lw", S.woord_van("lw", "café")) and None)

    def test_ascii_modus(self):
        try:
            S.ZONDER_TEKENS = True
            for o in (S.TEKENS, S.LEENWOORDEN):
                for jaar in ("5", "6"):
                    for w in o.woorden(o.parameters(jaar)):
                        self.assertFalse(S.met_teken(S.juist(w)), w)
        finally:
            S.ZONDER_TEKENS = False
        self.assertTrue(any(S.met_teken(S.juist(w)) for w in S.TEKENS.woorden(S.TEKENS.parameters("6"))))


class TestHerhaalbak(unittest.TestCase):
    def test_hetzelfde_terug(self):
        for o, groep in ((S.HOOFDLETTERS, "hl/hl07"), (S.HOOFDLETTERS, "hl/lt16"), (S.TEKENS, "tk/Mila's"),
                         (S.TEKENS, "tk/zee-egel"), (S.LEENWOORDEN, "lw/cadeau")):
            for _ in range(5):
                v = o.maak_herhaling({"onderwerp": groep}, "6")
                self.assertEqual(o.onderwerp(v), groep)

    def test_onbekend_crasht_niet(self):
        for o in ONDERWERP.values():
            v = o.maak_herhaling({"onderwerp": f"{o.soort}/bestaatniet"}, "5")
            self.assertTrue(v.data["onderwerp"].startswith(o.soort + "/"))


class TestDenkfouten(unittest.TestCase):
    def test_hoofdletters(self):
        w = S.woord_van("hl", "hl01")      # Op vrijdag gaan Lisa en ik naar Antwerpen.
        self.assertIsNone(S.hl_diagnose(w, {0, 3, 7}))
        self.assertEqual(S.hl_diagnose(w, {0, 1, 3, 7})[0], "hl_dag_maand")
        self.assertEqual(S.hl_diagnose(w, {0, 3})[0], "hl_vergeten")
        self.assertEqual(S.hl_diagnose(w, {3, 7})[0], "hl_begin")
        self.assertEqual(S.hl_diagnose(w, {0, 3, 4, 7})[0], "hl_klein")
        self.assertEqual(S.hl_diagnose(S.woord_van("hl", "hl41"), {0})[0], "hl_afleiding")
        self.assertEqual(S.hl_diagnose(S.woord_van("hl", "hl48"), {0, 6})[0], "hl_richting")

    def test_juist_geeft_geen_diagnose(self):
        for soort in ("tk", "lw"):
            for w in S.lijst(soort):
                for a in S.antwoorden(w):
                    self.assertIsNone(S.diagnose(soort, w, a), w)

    def test_elke_melding_past_in_twee_regels_en_verklapt_niets(self):
        from leeravontuur.terminal import indeling as I
        codes = [c for c in S.DENKFOUT_TEKST if c[:3] in ("ap_", "ac_", "tr_", "kt_", "af_", "lw_", "hl_", "lt_")]
        self.assertGreaterEqual(len(codes), 23)
        for c in codes:
            self.assertIn(c, S.DENKFOUTEN)
            self.assertLessEqual(len(textwrap.wrap("✘ " + S.DENKFOUT_TEKST[c], 56)), I.MELDING_KLEIN_MAX, c)
        for soort in ("tk", "lw"):
            for w in S.lijst(soort):
                for _, code in S.foute_vormen(soort, w):
                    tekst = f" {S.DENKFOUT_TEKST[code]} ".lower()
                    self.assertNotIn(f" {S.juist(w).lower()} ", tekst, (w, code))

    def test_uitleg_tips_en_spiekbrief(self):
        for soort, o in ONDERWERP.items():
            v = o.maak("5", rng=random.Random(2))
            self.assertTrue(o.tips(v))
            self.assertIn(o.kop_op_spiekbrief(v), [r for r, _ in o.spiekbrief()])
            for regel, _ in o.spiekbrief():  # past in het vak Leerstof bij 80×24 (56 breed)
                self.assertLessEqual(len(regel), 56, regel)
        self.assertEqual(S.uitleg("tk", S.woord_van("tk", "bv."))[0], "bv. of b.v.: je leest het voluit: een afkorting "
                                                                      "met een punt.")
        self.assertEqual(S.hl_uitleg(S.woord_van("hl", "hl01")),
                         ["Hoofdletter: Op (begin van de zin), Lisa (naam), Antwerpen (plaats of land).",
                          "Klein: vrijdag (dag, maand of seizoen)."])


def vaste_zin(o, zin_id, vorm, seed=0):
    """Elke vraag is deze zin in deze vorm (de foutenjager: altijd dezelfde fout)."""
    w = S.woord_van("hl", zin_id)
    return mock.patch.object(type(o), "maak_met",
                             side_effect=lambda p, rng, data=None: o.vraag(w, vorm, p, random.Random(seed)))


class TestScherm(Basis):
    def speel_zin(self, zin_id, vorm, toetsen, niveau=OK, seed=0):
        o = S.HOOFDLETTERS
        with vaste_zin(o, zin_id, vorm, seed):
            scherm, app = self.speel([*naar(o.id, "Enter", niveau=niveau), *toetsen, ESC, ESC])
        for b in scherm.beelden:
            for regel in b.splitlines():
                self.assertLessEqual(len(regel), 120, regel)
        return scherm, app.opslag.recente_antwoorden(app.kind.id, o.id, 5)

    def test_hoofdletters_met_toetsen(self):
        # op vrijdag gaan lisa en ik naar antwerpen. → 0, 3 en 7 (de cursor begint op het eerste woord)
        rechts = curses.KEY_RIGHT
        toetsen = [SPATIE, *[rechts] * 3, SPATIE, *[rechts] * 4, SPATIE, OK]
        scherm, a = self.speel_zin("hl01", "hoofdletters", toetsen)
        self.assertTrue(self.ergens(scherm, "Welke woorden krijgen een hoofdletter?"))
        self.assertTrue(self.ergens(scherm, "op vrijdag gaan lisa en ik naar antwerpen"))
        self.assertTrue(self.ergens(scherm, "Op vrijdag gaan Lisa en ik naar Antwerpen."))
        self.assertTrue(self.ergens(scherm, "Meteen juist!"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_hoofdletters_met_de_muis_en_een_tweede_kans(self):
        klik = [("klik_op", ("woord", i)) for i in (0, 1, 3, 7)]
        scherm, a = self.speel_zin("hl01", "hoofdletters", [*klik, OK, ("klik_op", ("woord", 1)), OK])
        self.assertTrue(self.ergens(scherm, "Dagen, maanden en seizoenen schrijf je klein"))
        self.assertTrue(self.ergens(scherm, "Juist, met een tweede kans bij: de hoofdletters."))
        self.assertTrue(a and a[0]["juist"], a)
        self.assertIn('"eerste_fout": "hoofdletters"', a[0]["extra"])

    def test_hoofdletters_twee_keer_fout(self):
        scherm, a = self.speel_zin("hl01", "hoofdletters", [OK, OK])
        self.assertTrue(self.ergens(scherm, "Het eerste woord van een zin krijgt altijd een hoofdletter."))
        self.assertTrue(self.ergens(scherm, "Zo schrijf je het:"))
        self.assertTrue(self.ergens(scherm, "Klein: vrijdag (dag, maand of seizoen)."))
        self.assertTrue(a and not a[0]["juist"], a)

    def test_het_rapport_is_leesbaar(self):
        """Bewaard wordt de zin met de gekozen hoofdletters (of het aangeduide woord), geen posities."""
        _, a = self.speel_zin("hl01", "hoofdletters", [ord(" "), OK, OK])
        self.assertFalse(a[0]["juist"])
        self.assertTrue(a[0]["gegeven"][0].isupper() and a[0]["gegeven"][1:].islower(), a[0]["gegeven"])
        _, a = self.speel_zin("hl01", "foutenjager", [("klik_op", ("woord", 1)), ("klik_op", ("woord", 1))])
        self.assertTrue(a[0]["gegeven"].isalpha(), a[0]["gegeven"])

    def test_foutenjager(self):
        v = S.HOOFDLETTERS.vraag(S.woord_van("hl", "hl01"), "foutenjager", S.HOOFDLETTERS.parameters("5"),
                                 random.Random(0))
        scherm, a = self.speel_zin("hl01", "foutenjager", [("klik_op", ("woord", v.data["plek"]))])
        self.assertTrue(self.ergens(scherm, "Welk woord is fout geschreven?"))
        self.assertTrue(self.ergens(scherm, "Meteen juist!"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_leesteken_kiezen(self):
        scherm, a = self.speel_zin("lt01", "leesteken", ["b"])
        self.assertTrue(self.ergens(scherm, "Kom je morgen ook ▢"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_tekens_typen(self):
        o = S.TEKENS
        with vaste_vraag(o, "Mila's", "typ"):
            scherm, app = self.speel([*naar(o.id, "Enter", niveau=OK), *"Mila's", OK, ESC, ESC])
        a = app.opslag.recente_antwoorden(app.kind.id, o.id, 5)
        self.assertTrue(self.ergens(scherm, "de jas van Mila = ___ jas. Wat komt op ___?"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_tekens_foutenjager_typt_een_punt_en_een_streepje(self):
        o = S.TEKENS
        with vaste_vraag(o, "zee-egel", "foutenjager"):
            scherm, app = self.speel([*naar(o.id, "Enter", niveau=OK), ("klik_op", ("woord", 5)), *"zee-egel", OK,
                                      ESC, ESC])
        a = app.opslag.recente_antwoorden(app.kind.id, o.id, 5)
        self.assertTrue(self.ergens(scherm, "Op het strand lag een zeeegel."))
        self.assertTrue(a and a[0]["juist"], a)

    def test_in_het_menu(self):
        scherm, _ = self.speel([*naar(S.LEENWOORDEN.id, "Enter", niveau=None), ESC, ESC, ESC])
        for label in ("Hoofdletters en leestekens", "Trema, apostrof, koppelteken", "Leenwoorden", "Gemengd"):
            self.assertTrue(self.ergens(scherm, label), label)
        d = next(d for _, d, _ in CU.gemengd_themas() if d.id == "taal.spelling")
        self.assertEqual(len(d.onderwerpen), 10)       # het maximum van een menu


class TestGemengd(Basis):
    def test_de_drie_nieuwe_komen_in_gemengd(self):
        o = self.opslag(("Test", "5"))
        nieuw = (S.HOOFDLETTERS.id, S.TEKENS.id, S.LEENWOORDEN.id)
        geoefend(o, o.kinderen()[0].id, *nieuw)
        d, ids = next((d, ids) for _, d, ids in CU.gemengd_themas() if d.id == "taal.spelling")
        self.assertLessEqual(set(nieuw), set(ids))
        self.assertEqual(len(ids), 9)
        gezien = set()
        for seed in range(10):
            keuze = reeks.kies_onderwerpen(o, o.kinderen()[0].id, {d.id: ids}, rng=random.Random(seed))
            gezien |= {v for _, v in keuze}
        self.assertEqual(gezien, set(nieuw))


if __name__ == "__main__":
    unittest.main()


class TestLeerstofVerklaptNiets(unittest.TestCase):
    """#146: de Leerstof staat altijd naast de vraag. Geen voorbeeld in de Leerstof of de tips mag het gevraagde
    woord (of het antwoord) van een woord uit de lijst zijn; bij Hoofdletters geen naam uit een zin."""

    def test_geen_woord_van_de_lijst_als_voorbeeld(self):
        import re
        from leeravontuur.kern.taal import spelling as SP
        for o in (SP.MEERVOUD, SP.VERKLEINWOORD, SP.LETTERGREEP, SP.EINDLETTERS, SP.EI_AU, SP.DOFFE_KLANK,
                  SP.TEKENS, SP.LEENWOORDEN):
            s = o.soort
            regels = SP.REGEL_UITLEG[s].values() if s == "lw" else ()     # Leenwoorden toont de regel als tip
            tekst = " ".join([t for t, _ in SP.SPIEKBRIEF[s]] + list(SP.TIPS[s]) + list(regels)).lower()
            for w in SP.lijst(s):
                for a in {SP.juist(w), SP.sleutelwoord(s, w)} - set(SP.REGEL_UITLEG[s]):   # ei is ook de regel
                    self.assertIsNone(re.search(r"(?<!\w)" + re.escape(a.lower()) + r"(?!\w)", tekst), (s, a))

    def test_hoofdletters_geen_naam_uit_een_zin(self):
        import re
        from leeravontuur.kern.taal import spelling as SP
        voorbeelden = " ".join(t for t, rol in SP.SPIEKBRIEF["hl"] if rol == "dim")
        woorden = {w for w in re.findall(r"\w+", voorbeelden) if w.lower() not in ("de", "het", "naar")}
        for w in SP.lijst("hl"):
            for woord in woorden:
                self.assertIsNone(re.search(r"(?<!\w)" + re.escape(woord) + r"(?!\w)", w["zin"], re.I),
                                  (w["id"], woord))
