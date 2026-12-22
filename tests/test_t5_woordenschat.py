"""Taal T5 (0.59.0): Woordenschat (1): Synoniemen en tegenstellingen, Woorden maken. De kaartjes (kern/kaartjes.py),
de leerlijnen, de vragen per leerjaar, de denkfouten (verklappen niets), de herhaalbak per kaartje, de ASCII-modus,
het scherm (kiezen met toets en muis, typen met een tweede kans) en het menu."""

import json
import random
import unittest
from collections import Counter
from unittest import mock

from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
from leeravontuur.kern import kaartjes as KA
from leeravontuur.kern import leerlijnen
from leeravontuur.kern.modellen import LETTERS
from leeravontuur.kern.taal import spelling as SP
from leeravontuur.kern.taal import woordenschat as W
from leeravontuur.terminal import curriculum as CU
try:
    from .test_schermen import ESC, OK, Basis, naar
except ImportError:
    from test_schermen import ESC, OK, Basis, naar

ONDERWERPEN = (W.SYNONIEMEN, W.WOORDEN_MAKEN)
FAMILIES = KA.laad_lijst(W.THESAURUS, "families")
JAREN = ("3", "4", "5", "6", "m1")
# de velden die elke soort nodig heeft om zijn vraag te maken
VELDEN = {"synoniem": ("zin", "woord"), "tegenstelling": ("zin", "woord"), "trappen": ("reeks",),
          "overkoepelend": ("woorden",), "past_niet": ("uitleg",), "context": ("zin", "woord"),
          "nuance": ("zin", "uitleg"), "plak": ("delen",), "kern": ("woord",), "betekenis": ("woord",),
          "deel": ("woord", "deel"), "maak": ("delen",), "tussen": ("uitleg",)}


class TestKaartjes(unittest.TestCase):
    def test_elk_kaartje_is_volledig(self):
        for o in ONDERWERPEN:
            ids = [k["id"] for k in o.alle()]
            self.assertEqual(len(ids), len(set(ids)), o.id)
            soorten = set(leerlijnen.parameters(o.id, "m1")["soorten"]) | set(leerlijnen.parameters(o.id, "6")["soorten"])
            for k in o.alle():
                self.assertIn(k["soort"], soorten, k)
                self.assertIn(k["leerjaar"], (3, 4, 5, 6), k)
                for veld in VELDEN[k["soort"]]:
                    self.assertTrue(k.get(veld), (k["id"], veld))
                for code in k.get("fout", {}).values():   # elke denkfout heeft een melding
                    self.assertTrue(code == "" or code in o.DENKFOUT_TEKST, (k["id"], code))
                if KA.vorm(k) == "kies":
                    opties = KA.opties(k)
                    self.assertIn(len(opties), (2, 3, 4), k["id"])
                    self.assertEqual(len(opties), len(set(opties)), k["id"])   # geen dubbele keuze
                else:
                    self.assertTrue(set(map(SP.normaal, k.get("fout", {}))).isdisjoint(map(SP.normaal, KA.juiste(k))),
                                    k["id"])

    def test_synoniemen_en_tegenstellingen_worden_gekozen(self):
        for k in W.SYNONIEMEN.alle():
            if k["soort"] in ("synoniem", "tegenstelling", "overkoepelend", "context", "nuance", "past_niet"):
                self.assertEqual(KA.vorm(k), "kies", k["id"])
            if k["soort"] == "nuance":
                self.assertEqual(k["zin"].count("___"), 1, k["id"])
            if k["soort"] in ("synoniem", "tegenstelling", "context"):   # het woord staat in de zin
                self.assertIn(k["woord"].lower()[:3], k["zin"].lower(), k["id"])

    def test_plakken_is_de_twee_delen(self):
        for k in W.WOORDEN_MAKEN.alle():
            if k["soort"] == "plak":
                self.assertEqual(KA.juiste(k), ["".join(k["delen"])], k["id"])

    def test_genoeg_kaartjes_per_leerjaar(self):
        for o in ONDERWERPEN:
            for jaar in JAREN:
                p = o.parameters(jaar)
                ks = o.kaartjes(p)
                self.assertGreaterEqual(len(ks), 25, (o.id, jaar))
                per_soort = Counter(k["soort"] for k in ks)
                for soort in p["soorten"]:
                    self.assertGreaterEqual(per_soort[soort], 4, (o.id, jaar, soort))

    def test_de_lijsten_zijn_geldige_json_met_een_kaartje_per_regel(self):
        for o in ONDERWERPEN:
            tekst = (KA.PAD / o.lijst_pad).read_text(encoding="utf-8")
            self.assertEqual(len(json.loads(tekst)["kaartjes"]), tekst.count('{"id": '))
        self.assertEqual(len(FAMILIES), (KA.PAD / W.THESAURUS).read_text(encoding="utf-8").count('{"id": '))


class TestThesaurus(unittest.TestCase):
    """De thesaurus (1.2.5): één betekenis per regel, twee vragen per woord."""
    def test_elke_familie_is_volledig(self):
        self.assertGreaterEqual(len(FAMILIES), 80)
        self.assertEqual(len(FAMILIES), len({f["id"] for f in FAMILIES}))
        for f in FAMILIES:
            self.assertEqual(set(f), {"id", "leerjaar", "woord", "zin", "zelfde", "omgekeerd", "ander"}, f)
            self.assertRegex(f["id"], r"^[a-z_]+$")
            self.assertRegex(f["zin"], rf"(?<!\w){f['woord']}(?!\w)", f["id"])   # het woord staat letterlijk in de zin
            keuzes = [f["zelfde"], f["omgekeerd"], f["ander"], f["woord"]]
            self.assertEqual(len(set(keuzes)), 4, f["id"])
            for keuze in keuzes[:3]:   # een keuze die al in de zin staat, valt op
                self.assertNotRegex(f["zin"], rf"(?<!\w){keuze}(?!\w)", f["id"])

    def test_elke_familie_geeft_twee_vragen(self):
        """Het juiste antwoord van de ene vraag is de denkfout van de andere, en de uitleg noemt beide woorden."""
        for f in FAMILIES:
            syn, teg = (W.SYNONIEMEN.kaartje(f"{s}.{f['id']}") for s in ("zelfde", "omgekeerd"))
            self.assertEqual((syn["juist"], syn["fout"][teg["juist"]]), (f["zelfde"], "wd_omgekeerd"))
            self.assertEqual((teg["juist"], teg["fout"][syn["juist"]]), (f["omgekeerd"], "wd_zelfde"))
            for k in (syn, teg):
                uitleg = W.SYNONIEMEN.uitleg_auto(k)[0]
                self.assertTrue(k["woord"] in uitleg and k["juist"] in uitleg, uitleg)

    def test_een_woord_wordt_niet_dubbel_gevraagd(self):
        """Staat een woord al bij de geschreven kaartjes, dan hoort het niet ook nog in de thesaurus."""
        geschreven = {k["woord"] for k in KA.laad(W.SYNONIEMEN.lijst_pad) if "woord" in k}
        self.assertFalse(geschreven & {f["woord"] for f in FAMILIES})

    def test_de_andere_soorten_blijven_aan_bod_komen(self):
        """Hoe groot de thesaurus ook wordt: samen weegt hij evenveel als de geschreven synoniemen en tegenstellingen."""
        o = W.SYNONIEMEN
        for jaar in JAREN:
            p, som = o.parameters(jaar), Counter()
            for k in o.kaartjes(p):
                som["thesaurus" if "patroon" in k else "paar" if k["soort"] in ("synoniem", "tegenstelling")
                    else "rest"] += o.gewicht(k, p)
            self.assertAlmostEqual(som["thesaurus"], som["paar"], msg=jaar)
            self.assertGreater(som["rest"] / sum(som.values()), 0.3, jaar)


class TestVragen(unittest.TestCase):
    def test_elke_vraag_heeft_een_juist_antwoord(self):
        for o in ONDERWERPEN:
            for jaar in JAREN:
                rng = random.Random(jaar)
                for _ in range(200):
                    v = o.maak(jaar, rng=rng)
                    self.assertTrue(v.tekst.strip())
                    self.assertTrue(o.nakijken(v, o.lees_vraag(v, v.antwoord)), v.tekst)
                    if v.invoer == "meerkeuze":
                        letter = LETTERS[v.model.juist]
                        self.assertTrue(o.nakijken(v, o.lees_vraag(v, letter)))
                        for i, optie in enumerate(v.model.opties):
                            if i != v.model.juist:
                                self.assertFalse(o.nakijken(v, o.lees_vraag(v, LETTERS[i])), (v.tekst, optie))
                    self.assertTrue(o.uitleg(v) and o.tips(v), v.tekst)

    def test_een_kaartje_van_het_leerjaar_komt_vaker(self):
        o = W.SYNONIEMEN
        rng = random.Random(3)
        jaren = Counter(o.k(o.maak("5", rng=rng))["leerjaar"] for _ in range(600))
        self.assertGreater(jaren[5], jaren[3])

    def test_herhaalbak_per_kaartje(self):
        o = W.WOORDEN_MAKEN
        v = o.maak("6", rng=random.Random(1))
        data = o.herhaal_data(v)
        self.assertEqual(data["onderwerp"], f"wv/{v.data['id']}")
        w = o.maak_herhaling(data, "6")
        self.assertEqual(w.data["id"], v.data["id"])
        self.assertEqual(o.onderwerp_van_sleutel(v.sleutel), data["onderwerp"])
        g = o.kies_onderwerp({data["onderwerp"]: 1000.0}, o.parameters("6"), random.Random(0))
        self.assertEqual(g, {"onderwerp": data["onderwerp"]})

    def test_herhaling_met_een_kaartje_dat_niet_meer_bestaat(self):
        o = W.SYNONIEMEN
        v = o.maak_herhaling({"onderwerp": "wb/bestaat_niet"}, "5")
        self.assertTrue(o.nakijken(v, o.lees_vraag(v, v.antwoord)))

    def test_ascii_modus(self):
        with mock.patch.object(SP, "ZONDER_TEKENS", True):
            p = W.SYNONIEMEN.parameters("6")
            ks = W.SYNONIEMEN.kaartjes(p)
            self.assertTrue(ks)
            for k in ks:
                self.assertFalse(any(SP.met_teken(t) for t in KA.opties(k) + KA.juiste(k)), k["id"])


class TestDenkfouten(unittest.TestCase):
    def kaartje(self, o, id_):
        k = o.kaartje(id_)
        return o.vraag(k, random.Random(0))

    def test_foute_keuzes_geven_hun_denkfout(self):
        o = W.SYNONIEMEN
        v = self.kaartje(o, "syn01")      # blij: verdrietig is het omgekeerde
        self.assertEqual(o.diagnose(v, "verdrietig")[0], "wd_omgekeerd")
        self.assertIsNone(o.diagnose(v, "moe"))
        v = next(o.vraag(k, random.Random(0)) for k in o.alle() if k.get("fout", {}).get("donker") == "wd_betekenis_zin")
        self.assertEqual(o.diagnose(v, "donker")[0], "wd_betekenis_zin")

    def test_typen_herkent_gekende_fouten(self):
        o = W.SYNONIEMEN
        v = next(o.vraag(k, random.Random(0)) for k in o.alle() if k.get("reeks") == "goed, ___, best")
        self.assertFalse(o.nakijken(v, o.lees_vraag(v, "goeder")))
        self.assertEqual(o.diagnose(v, o.lees_vraag(v, " Goeder ")), ("wd_trappen_onregelmatig",
                                                                       W.TEKST_WB["wd_trappen_onregelmatig"]))
        self.assertTrue(o.nakijken(v, o.lees_vraag(v, "Beter")))
        v = next(o.vraag(k, random.Random(0)) for k in o.alle() if k.get("reeks") == "groot, groter, ___")
        for goed in ("grootst", "grootste"):
            self.assertTrue(o.nakijken(v, o.lees_vraag(v, goed)))
        m = W.WOORDEN_MAKEN
        v = next(m.vraag(k, random.Random(0)) for k in m.alle() if k.get("delen") == ["hand", "doek"])
        self.assertEqual(m.diagnose(v, "handoek")[0], "wv_letter_weg")
        v = next(m.vraag(k, random.Random(0)) for k in m.alle() if k.get("delen") == ["hoop", "-loos"])
        self.assertEqual(m.diagnose(v, "hoopeloos")[0], "wv_spelling")

    def test_plakken_herkent_een_letter_te_veel_te_weinig_of_los(self):
        m = W.WOORDEN_MAKEN
        v = next(m.vraag(k, random.Random(0)) for k in m.alle() if k.get("delen") == ["zwem", "bad"])
        for fout, code in (("zwemmbad", "wv_letter_erbij"), ("zwebad", "wv_letter_weg"), ("zwem bad", "wv_los"),
                           ("zwem-bad", "wv_los")):
            self.assertEqual(m.diagnose(v, m.lees_vraag(v, fout))[0], code, fout)
        self.assertIsNone(m.diagnose(v, "badzwem"))

    def test_typen_krijgt_de_hint_voor_een_woord(self):
        from leeravontuur.kern.werkwijze import HINTS, ONLEESBAAR, soort_hint
        for o in ONDERWERPEN:
            for k in o.alle():
                v = o.vraag(k, random.Random(0))
                if v.invoer != "meerkeuze":
                    self.assertEqual(v.invoer, "spelling")
                    self.assertEqual(HINTS[soort_hint(v)], "Typ het woord en druk Enter.")
                    self.assertIn(soort_hint(v), ONLEESBAAR)

    def test_een_getypte_keuze_zonder_hoofdletter_telt(self):
        o = W.SYNONIEMEN
        v = o.vraag(o.kaartje("pn08"), random.Random(0))  # Leuven, Gent, Brugge, Frankrijk
        self.assertEqual(o.lees_vraag(v, "frankrijk"), "Frankrijk")

    def test_tips_en_spiekbrief_verklappen_geen_kaartje(self):
        """De Leerstof staat altijd naast de vraag: geen voorbeeld mag het antwoord (of het gevraagde woord) van een
        kaartje zijn. Behalve bij "deel": de lijst van voor- en achtervoegsels is de leerstof zelf."""
        import re
        for o in ONDERWERPEN:
            tekst = " ".join([t for t, _ in o.SPIEKBRIEF] + [t for ts in o.TIPS.values() for t in ts]).lower()
            for k in o.alle():
                if k["soort"] == "deel":
                    continue
                for w in filter(None, [KA.juiste(k)[0], k.get("woord")]):
                    self.assertIsNone(re.search(r"(?<!\w)" + re.escape(w.lower()) + r"(?!\w)", tekst), (k["id"], w))

    def test_de_meldingen_zijn_kort_en_verklappen_niets(self):
        for o in ONDERWERPEN:
            for code, tekst in o.DENKFOUT_TEKST.items():
                self.assertLessEqual(len(tekst), 112, code)        # hoogstens 2 regels in het vak
                self.assertIn(code, o.denkfouten)
            for k in o.alle():
                if KA.vorm(k) != "typ":
                    continue      # bij kiezen is er geen tweede kans; de uitleg mag het antwoord dan noemen
                for code in k.get("fout", {}).values():
                    if code:
                        for j in KA.juiste(k):
                            self.assertNotIn(f" {j} ", f" {o.DENKFOUT_TEKST[code]} ", (k["id"], code))

    def test_uitleg_tips_en_spiekbrief(self):
        for o in ONDERWERPEN:
            koppen = [r for r, _ in o.spiekbrief()]
            for regel in koppen:   # past in het vak Leerstof bij 80×24 (56 breed)
                self.assertLessEqual(len(regel), 56, regel)
            for soort in leerlijnen.parameters(o.id, "6")["soorten"]:
                self.assertIn(o.KOP[soort], koppen, soort)
                self.assertEqual(len(o.TIPS[soort]), 2, soort)
        v = self.kaartje(W.WOORDEN_MAKEN, "plak01")
        self.assertEqual(W.WOORDEN_MAKEN.uitleg(v), ["hand + doek = handdoek: er valt geen letter weg."])


def vast_kaartje(o, id_):
    """Elke vraag van de reeks is dit kaartje (de keuzes altijd in dezelfde volgorde)."""
    k = o.kaartje(id_)
    return mock.patch.object(type(o), "maak_met", side_effect=lambda p, rng, data=None: o.vraag(k, random.Random(0)))


class TestScherm(Basis):
    def speel_kaartje(self, o, id_, toetsen):
        with vast_kaartje(o, id_):
            scherm, app = self.speel([*naar(o.id, "Enter", niveau=OK), *toetsen, ESC, ESC])
        for b in scherm.beelden:
            for regel in b.splitlines():
                self.assertLessEqual(len(regel), 120, regel)
        return scherm, app.opslag.recente_antwoorden(app.kind.id, o.id, 5)

    def test_kiezen_met_een_toets(self):
        o = W.SYNONIEMEN
        v = o.vraag(o.kaartje("syn01"), random.Random(0))
        scherm, a = self.speel_kaartje(o, "syn01", [LETTERS[v.model.juist]])
        self.assertTrue(self.ergens(scherm, "Lisa is blij met haar cadeau."))
        self.assertTrue(self.ergens(scherm, "✔"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_kiezen_met_de_muis_en_fout(self):
        o = W.SYNONIEMEN
        v = o.vraag(o.kaartje("syn01"), random.Random(0))
        fout = v.model.opties.index("verdrietig")
        scherm, a = self.speel_kaartje(o, "syn01", [("klik_op", ("optie", fout))])
        self.assertTrue(self.ergens(scherm, "Dat betekent net het omgekeerde."))
        self.assertTrue(self.ergens(scherm, "‘blij’ en ‘vrolijk’ betekenen hier ongeveer hetzelfde."))
        self.assertTrue(a and not a[0]["juist"], a)

    def test_typen_met_een_tweede_kans(self):
        o = W.WOORDEN_MAKEN
        scherm, a = self.speel_kaartje(o, "plak01", [*"handoek", OK, *"handdoek", OK])
        self.assertTrue(self.ergens(scherm, "Plak aan elkaar: hand + doek ="))
        self.assertTrue(self.ergens(scherm, "Bij het plakken valt geen letter weg"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_in_het_menu(self):
        scherm, _ = self.speel([*naar(W.WOORDEN_MAKEN.id, "Enter", niveau=None), ESC, ESC, ESC])
        for label in ("Synoniemen en tegenstellingen", "Woorden maken"):
            self.assertTrue(self.ergens(scherm, label), label)
