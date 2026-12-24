"""Taal T2 (0.56.0): Spelling (1): Meervoud, Verkleinwoord, Open en gesloten lettergreep. De woordenlijsten, de
foutmakers en de denkfouten, de vragen per leerjaar, de herhaalbak per woord en de stappen (foutenjager, splitsen)."""

import curses
import random
import textwrap
import unittest
from unittest import mock

from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
from leeravontuur.kern.taal import spelling as S
try:
    from .test_schermen import ESC, OK, Basis, naar
except ImportError:
    from test_schermen import ESC, OK, Basis, naar

SOORTEN = ("mv", "vk", "lg")
ONDERWERP = {"mv": S.MEERVOUD, "vk": S.VERKLEINWOORD, "lg": S.LETTERGREEP}
REGELS = {"mv": {"en", "s", "eren", "verdubbel", "open", "f_v", "s_z", "apostrof", "ie_ee", "afwijkend"},
          "vk": {"je", "tje", "pje", "etje", "kje", "klinker", "onregelmatig"},
          "lg": {"open", "gesloten", "vrije_klinker"}}
JAREN = ("3", "4", "5", "6", "m1")


class TestLijsten(unittest.TestCase):
    def test_elk_woord_is_volledig(self):
        for soort in SOORTEN:
            gezien = set()
            for w in S.lijst(soort):
                sw = S.sleutelwoord(soort, w)
                self.assertNotIn(sw, gezien, f"dubbel in {soort}: {sw}")
                gezien.add(sw)
                self.assertIn(w["regel"], REGELS[soort], w)
                self.assertIn(w["leerjaar"], (2, 3, 4, 5, 6), w)
                self.assertTrue(S.antwoorden(w), w)
                if soort != "lg":
                    self.assertIn(w["lidw"], ("de", "het"), w)
                else:
                    self.assertEqual(w["antwoord"], w["lettergrepen"].replace("-", ""), w)
                    if w["regel"] != "vrije_klinker":
                        self.assertTrue(w.get("basis") and w.get("doel"), w)
                if w.get("zin"):
                    woorden = [t.strip(".,!?").lower() for t in w["zin"].split()]
                    self.assertIn(S.juist(w).lower(), woorden, w)

    def test_elke_regel_komt_voor(self):
        for soort in SOORTEN:
            self.assertEqual({w["regel"] for w in S.lijst(soort)}, REGELS[soort], soort)

    def test_elk_woord_heeft_een_foute_vorm_die_niet_juist_is(self):
        for soort in SOORTEN:
            for w in S.lijst(soort):
                fouten = S.foute_vormen(soort, w)
                self.assertTrue(fouten, w)
                goed = {S.normaal(a) for a in S.antwoorden(w)}
                for vorm, code in fouten:
                    self.assertNotIn(S.normaal(vorm), goed, (w, vorm))
                    self.assertIn(code, S.DENKFOUTEN, code)

    def test_het_gat_en_het_splitsen(self):
        for w in S.lijst("lg"):
            gat, letters, keuzes = S.gatwoord(w)
            self.assertEqual(gat.count(S.GAT), 1, w)
            self.assertIn(letters, keuzes, w)
            self.assertEqual(gat.replace(S.GAT, letters), w["antwoord"], w)
            if w["regel"] != "vrije_klinker":
                opties, j = S.splits_opties(w)
                self.assertEqual(len(opties), 2)
                self.assertTrue(opties[j].startswith(w["lettergrepen"] + ":"), (w, opties))

    def test_een_zin_voor_de_foutenjager(self):
        for soort in SOORTEN:
            for w in S.lijst(soort):
                if not w.get("zin") or S.met_teken(S.juist(w)):
                    continue
                zin, plek, fout = S.zin_met_fout(soort, w)
                self.assertEqual(zin.woorden[plek].tekst.lower(), fout.lower(), w)
                self.assertNotIn(S.normaal(fout), {S.normaal(a) for a in S.antwoorden(w)})


class TestLeerlijnen(unittest.TestCase):
    def test_stap_voor_stap_tot_het_vijfde(self):
        """Lettergrepen splitsen als stap op Makkelijk en Normaal (de ontwikkelaar 9/12, vraag 6); Moeilijk typt meteen."""
        o = S.LETTERGREEP
        for jaar, aan in (("4", True), ("5", True), ("6", False), ("m1", False)):
            self.assertEqual(o.parameters(jaar)["stap_voor_stap"], aan, jaar)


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
                        self.assertFalse(S.met_teken(v.antwoord), v)     # trema's worden gekozen (vraag 8)
                        self.assertLessEqual(len(v.antwoord), 20, v)     # past in het vak (VAK["spelling"])
                        self.assertTrue(o.nakijken(v, v.antwoord.upper() + " "))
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

    def test_geen_splitsstap_op_moeilijk(self):
        rng = random.Random(3)
        for _ in range(60):
            v = S.LETTERGREEP.maak("6", rng=rng)
            if v.data["vorm"] == "gat":
                self.assertEqual(v.invoer, "spelling")

    def test_apostrof_typen(self):
        o = S.MEERVOUD
        v = o.vraag(S.woord_van("mv", "auto"), "typ", o.parameters("5"), random.Random(1))
        self.assertTrue(o.nakijken(v, "auto’s"))
        self.assertTrue(o.nakijken(v, "Auto's"))
        self.assertFalse(o.nakijken(v, "autos"))

    def test_twee_juiste_meervouden(self):
        o = S.MEERVOUD
        v = o.vraag(S.woord_van("mv", "museum"), "typ", o.parameters("6"), random.Random(1))
        self.assertTrue(o.nakijken(v, "musea") and o.nakijken(v, "museums"))


class TestHerhaalbak(unittest.TestCase):
    def test_hetzelfde_woord_terug(self):
        """De herhaalbak per woord (vraag 5): alleen {"onderwerp": …} geeft hetzelfde woord, in een andere vorm."""
        for o, groep in ((S.MEERVOUD, "mv/stad"), (S.VERKLEINWOORD, "vk/bal"), (S.LETTERGREEP, "lg/bomen")):
            for z in range(10):
                v = o.maak_herhaling({"onderwerp": groep}, "5")
                self.assertEqual(o.onderwerp(v), groep)
                self.assertEqual(o.herhaal_data(v), {"onderwerp": groep})

    def test_onbekend_woord_crasht_niet(self):
        v = S.MEERVOUD.maak_herhaling({"onderwerp": "mv/bestaatniet"}, "5")
        self.assertTrue(v.data["onderwerp"].startswith("mv/"))
        v = S.MEERVOUD.maak_herhaling({"onderwerp": "vk/bal"}, "5")   # een groepje van een ander onderwerp
        self.assertTrue(v.data["onderwerp"].startswith("mv/"))

    def test_sleutel_van_een_ander_onderwerp(self):
        self.assertIsNone(S.MEERVOUD.onderwerp_van_sleutel("taal.spelling.verkleinwoord:vk/bal:typ"))
        self.assertEqual(S.MEERVOUD.onderwerp_van_sleutel("taal.spelling.meervoud:mv/stad:kies"), "mv/stad")


class TestDenkfouten(unittest.TestCase):
    def test_inkje_alleen_met_de_klemtoon_net_voor_ing(self):
        """koning → koninkje, maar leerling → leerlingetje en tekening → tekeningetje (nagekeken met de woordenlijst van OpenTaal)."""
        woorden = {w["woord"]: w["antwoord"] for w in S.lijst("vk")}
        for w in S.lijst("vk"):
            if w["regel"] == "kje":
                self.assertEqual(w["antwoord"], w["woord"][:-1] + "kje")
                self.assertFalse(w["woord"].endswith("ling"), w["woord"])
                self.assertEqual(sum(1 for c, d in zip(" " + w["woord"], w["woord"]) if d in "aeiou" and c not in "aeiou"), 2, w["woord"])
        self.assertNotIn("leerling", woorden)
        self.assertNotIn("tekeninkje", " ".join(t for t, _ in S.VERKLEINWOORD.spiekbrief()))

    def test_de_bekende_fouten(self):
        for soort, woord, getypt, code in (
                ("mv", "auto", "autos", "mv_apostrof"), ("mv", "brief", "briefen", "mv_f_v"),
                ("mv", "maan", "maanen", "mv_open"), ("mv", "tafel", "tafelen", "mv_s_en"),
                ("mv", "huis", "huisen", "mv_s_z"), ("mv", "bal", "balen", "mv_verdubbel"),
                ("mv", "tante", "tante's", "mv_apostrof_e"), ("mv", "kind", "kinds", "mv_eren"),
                ("vk", "bal", "baltje", "vk_etje"), ("vk", "auto", "autotje", "vk_klinker"),
                ("vk", "boom", "boomtje", "vk_pje"), ("vk", "boek", "boektje", "vk_je"),
                ("vk", "koning", "koningje", "vk_kje"),
                ("lg", "ballen", "balen", "lg_verdubbel"), ("lg", "bomen", "bommen", "lg_kort"),
                ("lg", "bomen", "boomen", "lg_open")):
            w = S.woord_van(soort, woord)
            self.assertIsNotNone(w, woord)
            self.assertEqual(S.diagnose(soort, w, getypt)[0], code, (woord, getypt))

    def test_juist_geeft_geen_diagnose(self):
        for soort in SOORTEN:
            for w in S.lijst(soort):
                self.assertIsNone(S.diagnose(soort, w, S.juist(w)), w)

    def test_het_gat(self):
        w = S.woord_van("lg", "bomen")
        self.assertIsNone(S.diagnose("lg", w, "o", gat=True))
        self.assertEqual(S.diagnose("lg", w, "oo", gat=True)[0], "lg_open")

    def test_elke_melding_past_in_twee_regels_en_verklapt_niets(self):
        """Na een eerste fout: hoogstens 2 regels van 56 tekens, en nooit het juiste woord (de tweede kans)."""
        from leeravontuur.terminal import indeling as I
        teksten = set(S.DENKFOUT_TEKST.values())
        teksten.add(S.diagnose("mv", S.woord_van("mv", "boek"), "bxk")[1])
        for t in teksten:
            self.assertLessEqual(len(textwrap.wrap("✘ " + t, 56)), I.MELDING_KLEIN_MAX, t)
        for soort in SOORTEN:
            for w in S.lijst(soort):
                for vorm, code in S.foute_vormen(soort, w):
                    tekst = S.DENKFOUT_TEKST.get(code, "")
                    for a in S.antwoorden(w):
                        self.assertNotIn(f" {a} ", f" {tekst} ".replace(",", " ").replace(".", " "), (w, code))

    def test_uitleg_en_tips(self):
        for soort, o in ONDERWERP.items():
            v = o.maak("5", rng=random.Random(2))
            self.assertIn(S.juist(o.w(v)), o.uitleg(v)[0])
            self.assertTrue(o.tips(v))
            self.assertTrue(o.spiekbrief())
            for regel, _ in o.spiekbrief():  # past in het vak Leerstof bij 80×24 (56 breed)
                self.assertLessEqual(len(regel), 56, regel)


class TestStappen(unittest.TestCase):
    def _vraag(self, o, woord, vorm, jaar="5"):
        return o.vraag(S.woord_van(o.soort, woord), vorm, o.parameters(jaar), random.Random(1))

    def test_foutenjager(self):
        o = S.MEERVOUD
        v = self._vraag(o, "auto", "foutenjager")
        self.assertEqual(v.invoer, "spellingstappen")
        woord, typ = S.stappen(v)
        self.assertEqual(woord.soort, "woord")
        self.assertEqual(v.model.woorden[woord.juist].tekst, "autos")
        self.assertTrue(S.nakijken_stap(woord, woord.juist))
        self.assertEqual(S.diagnose_stap(v, woord, woord.juist + 1)[0], "sp_woord")
        self.assertEqual(S.diagnose_stap(v, typ, "autos")[0], "mv_apostrof")
        self.assertIsNone(S.diagnose_stap(v, typ, "auto's"))
        self.assertTrue(o.nakijken(v, "auto's"))

    def test_splitsen(self):
        o = S.LETTERGREEP
        v = self._vraag(o, "bomen", "gat")
        self.assertEqual(v.invoer, "spellingstappen")
        splits, gat = S.stappen(v)
        self.assertEqual(splits.opties[splits.juist], "bo-men: een lange o")
        self.assertEqual(S.diagnose_stap(v, splits, 1 - splits.juist)[0], "sp_splits")
        self.assertEqual(S.diagnose_stap(v, gat, "oo")[0], "lg_open")
        self.assertTrue(o.nakijken(v, "o"))
        self.assertNotIn("bomen", splits.sub)   # de vraag verklapt het woord niet
        v = self._vraag(o, "bomen", "gat", "6")
        self.assertEqual(v.invoer, "spelling")


def vaste_vraag(o, woord, vorm, jaar="5"):
    """Elke vraag van de reeks is dit woord in deze vorm (de parameters van het gekozen niveau)."""
    w = S.woord_van(o.soort, woord)
    return mock.patch.object(type(o), "maak_met", side_effect=lambda p, rng, data=None: o.vraag(w, vorm, p, rng))


BS = curses.KEY_BACKSPACE
TAB = "\t"


class TestScherm(Basis):
    def speel_vraag(self, o, woord, vorm, toetsen, niveau=OK):
        with vaste_vraag(o, woord, vorm):
            scherm, app = self.speel([*naar(o.id, "Enter", niveau=niveau), *toetsen, ESC, ESC])
        for b in scherm.beelden:
            for regel in b.splitlines():
                self.assertLessEqual(len(regel), 120, regel)
        return scherm, app.opslag.recente_antwoorden(app.kind.id, o.id, 5)

    def test_typen_met_een_apostrof(self):
        scherm, a = self.speel_vraag(S.MEERVOUD, "auto", "typ", [*"auto's", OK])
        self.assertTrue(self.ergens(scherm, "de auto → de"))
        self.assertTrue(self.ergens(scherm, "auto's"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_fout_dan_tweede_kans(self):
        scherm, a = self.speel_vraag(S.MEERVOUD, "auto", "typ", [*"autos", OK, *[BS] * 5, *"auto's", OK])
        self.assertTrue(self.ergens(scherm, "Dan komt er een apostrof"))
        self.assertEqual(len(a), 1)
        self.assertTrue(a[0]["juist"])

    def test_foutenjager_met_de_toetsen(self):
        scherm, a = self.speel_vraag(S.MEERVOUD, "auto", "foutenjager",
                                     [curses.KEY_RIGHT, OK, *"auto's", OK])
        self.assertTrue(self.ergens(scherm, "Stap 1 van 2: Welk woord is fout geschreven?"))
        self.assertTrue(self.ergens(scherm, "Stap 2 van 2: Typ het woord juist."))
        self.assertTrue(self.ergens(scherm, "Meteen juist!"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_foutenjager_met_de_muis(self):
        scherm, a = self.speel_vraag(S.MEERVOUD, "auto", "foutenjager",
                                     [("klik_op", ("woord", 1)), *"auto's", OK])
        self.assertTrue(self.ergens(scherm, "Meteen juist!"))

    def test_foutenjager_fout_woord_dan_tweede_kans(self):
        scherm, a = self.speel_vraag(S.MEERVOUD, "auto", "foutenjager", [OK, curses.KEY_RIGHT, OK, *"auto's", OK])
        self.assertTrue(self.ergens(scherm, "Dat woord is goed geschreven."))
        self.assertTrue(self.ergens(scherm, "Juist, met een tweede kans bij: het foute woord."))
        self.assertIn('"eerste_fout": "woord"', a[0]["extra"])  # zoals de werkwoordmachine: met een tweede kans

    def test_splitsen_dan_het_gat(self):
        scherm, a = self.speel_vraag(S.LETTERGREEP, "bomen", "gat", ["1", "o", OK])
        self.assertTrue(self.ergens(scherm, "Stap 1 van 2: Hoe splits je het woord?"))
        self.assertTrue(self.ergens(scherm, "bo-men: een lange o"))
        self.assertTrue(self.ergens(scherm, "Meteen juist!"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_splitsen_met_de_muis_en_fout(self):
        scherm, a = self.speel_vraag(S.LETTERGREEP, "bomen", "gat",
                                     [("klik_op", ("optie", 1)), ("klik_op", ("optie", 0)), *"oo", OK, BS, OK])
        self.assertTrue(self.ergens(scherm, "Klap het woord nog eens"))
        self.assertTrue(self.ergens(scherm, "Staat de lange klank op het eind"))

    def test_tab_meteen_typen(self):
        scherm, a = self.speel_vraag(S.LETTERGREEP, "bomen", "gat", [TAB, "o", OK])
        tab = next(i for i, b in enumerate(scherm.beelden) if "Tab stappen" in b)
        self.assertNotIn("Stap 1 van", scherm.beelden[tab])
        self.assertTrue(a and a[0]["juist"], a)

    def test_moeilijk_typt_meteen(self):
        scherm, a = self.speel_vraag(S.LETTERGREEP, "bomen", "gat", ["o", OK], niveau="3")
        self.assertFalse(self.ergens(scherm, "Stap 1 van"))
        self.assertTrue(self.ergens(scherm, "één boom → twee b_men"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_kiezen(self):
        o = S.MEERVOUD
        v = o.vraag(S.woord_van("mv", "knie"), "kies", o.parameters("6"), random.Random(1))
        letter = "abcd"[v.model.opties.index("knieën")]
        scherm, a = self.speel_vraag(o, "knie", "kies", [letter], niveau="3")
        self.assertTrue(self.ergens(scherm, "Het meervoud van ‘knie’"))
        self.assertTrue(self.ergens(scherm, "knieën"))

    def test_in_het_menu(self):
        scherm, _ = self.speel([*naar(S.LETTERGREEP.id, "Enter", niveau=None), ESC, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "Open en gesloten lettergreep"))
        self.assertTrue(self.ergens(scherm, "Verkleinwoord"))


if __name__ == "__main__":
    unittest.main()
