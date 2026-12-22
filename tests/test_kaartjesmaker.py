"""De kaartjesmaker (1.2.1): sjablonen × taferelen voor Soorten zinnen (kern/kaartjesmaker.py)."""

import random
import re
import unittest

from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
from leeravontuur.kern import kaartjes as KA
from leeravontuur.kern import kaartjesmaker as KM
from leeravontuur.kern import leerlijnen, lopend
from leeravontuur.kern.modellen import LETTERS
from leeravontuur.kern.onderwerp import ONDERWERPEN
from leeravontuur.kern.taal import zinnen_bouwen as ZB
try:
    from .test_schermen import ESC, OK, Basis, naar
    from .test_t11_taal import vaste_vraag
except ImportError:
    from test_schermen import ESC, OK, Basis, naar
    from test_t11_taal import vaste_vraag

SZ = ZB.SOORTEN_ZINNEN
TAFERELEN = KM.taferelen("taal/zinsontleding/taferelen.json")
GEMAAKT = [k for k in SZ.alle() if "patroon" in k]
TEKEN = {ZB.MEDEDELEND: ".", ZB.VRAGEND: "?", ZB.UITROEPEND: "!", ZB.GEBIEDEND: ".!"}


class TestTaferelen(unittest.TestCase):
    def test_elk_tafereel_is_volledig(self):
        velden = {"id", "wie", "pv", "rest", "vooraan", "vraagwoord", "weet", "wat", "roep", "bevel", "bevel_roep"}
        self.assertEqual(len({t["id"] for t in TAFERELEN}), len(TAFERELEN))
        for t in TAFERELEN:
            self.assertEqual(set(t) - {"pv_ev"}, velden, t["id"])
            self.assertTrue(all(isinstance(w, str) and w == w.strip() and w for w in t.values()), t["id"])
            self.assertRegex(t["id"], r"^[a-z]+$")

    def test_elke_zin_past_bij_haar_soort(self):
        """Elke uitgeschreven zin: een hoofdletter, het juiste leesteken, geen restjes, en nergens twee keer."""
        zinnen = [k["zin"] for k in SZ.alle()]
        self.assertEqual(len(zinnen), len(set(zinnen)))
        for k in GEMAAKT:
            zin = k["zin"]
            self.assertTrue(zin[0].isupper(), zin)
            self.assertIn(zin[-1], TEKEN[k["juist"]], zin)
            self.assertEqual(len(re.findall(r"[.?!]", zin)), 1, zin)
            self.assertNotRegex(zin, r"  | [.?!,]|[{}|;]", zin)
            self.assertLessEqual(len(zin), 60, zin)

    def test_de_volledige_zinnen_volgen_hun_sjabloon(self):
        for t in TAFERELEN:
            self.assertRegex(t["wat"], r"^Wat .*!$")
            self.assertRegex(t["roep"], r"^[^,]+, .*!$")
            self.assertRegex(t["weet"], r" (wie|wat|waar|hoe|hoeveel|of) .*\.$")

    def test_bij_een_bevel_met_een_uitroepteken_is_uitroepend_ook_juist(self):
        """Zet je helm op! is gebiedend en uitroepend: allebei tellen ze, en alleen daar."""
        for k in SZ.alle():
            twee = k["juist"] == ZB.GEBIEDEND and k["zin"].endswith("!")
            self.assertEqual(list(k.get("ook", ())), [ZB.UITROEPEND] if twee else [], k["zin"])

    def test_genoeg_patronen_en_vaste_ids(self):
        self.assertGreaterEqual(len({k["patroon"] for k in GEMAAKT if k["leerjaar"] == 3}), 6)
        self.assertEqual({k["id"] for k in GEMAAKT},
                         {f"{s.id}.{t['id']}" for s in ZB.SJABLONEN_SZ for t in TAFERELEN})
        # de herhaalbak van een kind bewaart deze ids: nooit hernoemen
        self.assertEqual([s.id for s in ZB.SJABLONEN_SZ],
                         ["gewoon", "vooraan", "weet", "janee", "wie", "vraagwoord", "wat", "roep", "bevel", "bevelroep"])
        self.assertLessEqual({"planten", "brood", "boek", "bal", "hond", "soep", "kasteel", "bus", "raam", "fiets", "taart",
                              "poes", "tent", "lied", "sneeuw"}, {t["id"] for t in TAFERELEN})


class TestTweeJuisteKeuzes(unittest.TestCase):
    def test_een_keuze_is_juist_of_fout_nooit_allebei(self):
        """In elke lijst van kaartjes, ook in Frans: juist, ook en fout overlappen niet, en ook staat alleen bij kiezen."""
        lijsten = [o for o in ONDERWERPEN.values() if isinstance(o, KA.Kaartjes) and o.alle()]
        self.assertGreater(len(lijsten), 10)
        for o in lijsten:
            for k in o.alle():
                if KA.vorm(k) == "kies":
                    self.assertEqual(len(KA.opties(k)), len(set(KA.opties(k))), (o.id, k["id"]))
                else:
                    self.assertFalse(k.get("ook"), (o.id, k["id"]))


class TestSoortenZinnenMetTaferelen(unittest.TestCase):
    def test_minstens_dertig_vragen_en_een_evenwicht(self):
        """Elk leerjaar: genoeg verschillende vragen, en geen soort zin die de andere verdringt."""
        for jaar in ("3", "4", "5", "6", "m1"):
            p = leerlijnen.parameters(SZ.id, jaar)
            ks = SZ.kaartjes(p)
            self.assertGreaterEqual(len(ks), 30, jaar)
            w = {}
            for k in ks:
                if k["soort"] == "soort":
                    w[k["juist"]] = w.get(k["juist"], 0) + SZ.gewicht(k, p)
            self.assertEqual(len(w), 3 if jaar == "3" else 4, jaar)
            for soort, x in w.items():
                self.assertGreater(x / sum(w.values()), 0.15, (jaar, soort))
                self.assertLess(x / sum(w.values()), 0.45, (jaar, soort))

    def test_vanaf_l4_staat_gebiedend_er_altijd_bij(self):
        for jaar, keuzes in (("3", 3), ("4", 4), ("6", 4)):
            p = leerlijnen.parameters(SZ.id, jaar)
            for k in SZ.kaartjes(p):
                if k["soort"] == "soort":
                    v = SZ.maak_met(p, random.Random(1), {"onderwerp": f"sz/{k['id']}"})
                    self.assertEqual(len(v.model.opties), keuzes, k["id"])
                    self.assertEqual(ZB.GEBIEDEND in v.model.opties, keuzes == 4, k["id"])

    def test_een_fout_komt_terug_als_dezelfde_zin(self):
        for jaar in ("3", "4"):
            p = leerlijnen.parameters(SZ.id, jaar)
            for k in SZ.kaartjes(p):
                v = SZ.maak_met(p, random.Random(1), {"onderwerp": f"sz/{k['id']}"})
                self.assertEqual(SZ.onderwerp_van_sleutel(v.sleutel), f"sz/{k['id']}")
                terug = SZ.maak_met(p, random.Random(2), SZ.herhaal_data(v))
                self.assertEqual((terug.sleutel, terug.tekst, terug.antwoord), (v.sleutel, v.tekst, v.antwoord))

    def test_een_geschrapte_zin_breekt_herhalen_niet(self):
        v = SZ.maak_met(leerlijnen.parameters(SZ.id, "3"), random.Random(1), {"onderwerp": "sz/wie.bestaat_niet"})
        self.assertTrue(v.tekst and SZ.nakijken(v, v.antwoord))

    def test_twee_juiste_antwoorden(self):
        """Allebei juist, zonder denkfout, en het kind leest dat het andere ook juist was."""
        for id_ in ("bevelroep.fiets", "sz22"):
            v = SZ.vraag(SZ.kaartje(id_), random.Random(0))
            for keuze, ander in ((ZB.GEBIEDEND, ZB.UITROEPEND), (ZB.UITROEPEND, ZB.GEBIEDEND)):
                self.assertTrue(SZ.nakijken(v, keuze), (id_, keuze))
                self.assertIsNone(SZ.diagnose(v, keuze), (id_, keuze))
                self.assertIn(f"{ander} was ook juist", SZ.bij_juist(v, keuze)[0])
            self.assertRegex(v.verwacht, r"^[a-d]\) een gebiedende zin of [a-d]\) een uitroepende zin$")
            for keuze in (ZB.MEDEDELEND, ZB.VRAGEND):
                self.assertFalse(SZ.nakijken(v, keuze), (id_, keuze))
        v = SZ.vraag(SZ.kaartje("bevel.fiets"), random.Random(0))
        self.assertFalse(SZ.nakijken(v, ZB.UITROEPEND))
        self.assertEqual(SZ.bij_juist(v, ZB.GEBIEDEND), [])

    def test_diagnose_en_uitleg(self):
        for id_, fout, code in (("wat.taart", ZB.VRAGEND, "zs_eerste_woord"), ("weet.poes", ZB.VRAGEND, "zs_eerste_woord"),
                                ("bevel.soep", ZB.MEDEDELEND, "zs_teken"), ("bevel.fiets", ZB.MEDEDELEND, "zs_teken")):
            v = SZ.vraag(SZ.kaartje(id_), random.Random(0))
            self.assertEqual(SZ.diagnose(v, fout)[0], code, id_)
            self.assertTrue(SZ.uitleg(v)[0], id_)


class TestOpHetScherm(Basis):
    def test_het_tweede_juiste_antwoord_telt_volledig(self):
        """Uitroepend bij Zet je helm op!: juist, evenveel punten als gebiedend, en geen kruisje op het scherm."""
        v = SZ.vraag(SZ.voor_niveau(SZ.kaartje("bevelroep.fiets"), leerlijnen.parameters(SZ.id, "4")), random.Random(0))
        punten = []
        for keuze, ander in ((ZB.GEBIEDEND, ZB.UITROEPEND), (ZB.UITROEPEND, ZB.GEBIEDEND)):
            with vaste_vraag(SZ, v):
                scherm, app = self.speel([*naar(SZ.id, "Enter", niveau=OK), LETTERS[v.model.opties.index(keuze)], ESC, ESC])
            self.assertTrue(app.opslag.recente_antwoorden(app.kind.id, SZ.id, 5)[0]["juist"], keuze)
            self.assertTrue(self.ergens(scherm, f"{ander} was ook juist"), keuze)
            for soort in (keuze, ander):
                self.assertFalse(self.ergens(scherm, f"✘ {LETTERS[v.model.opties.index(soort)]}) {soort}"), soort)
            st, = lopend.open_reeksen(app.opslag, app.kind.id)   # de reeks is nog niet af: de punten wachten
            punten.append(st.pot)
            st.laat_vallen()   # dan geeft dezelfde vraag straks weer punten
        self.assertGreater(punten[0], 0)
        self.assertEqual(punten[0], punten[1])

    def test_de_langste_zin_past(self):
        k = max(GEMAAKT, key=lambda k: len(k["zin"]))
        p = leerlijnen.parameters(SZ.id, "4")
        v = SZ.vraag(SZ.voor_niveau(k, p), random.Random(0))
        for h, b in ((30, 120), (40, 120)):
            with vaste_vraag(SZ, v):
                scherm, app = self.speel([*naar(SZ.id, "Enter", niveau=OK), LETTERS[v.model.juist], ESC, ESC],
                                         hoogte=h, breedte=b)
            antwoorden = app.opslag.recente_antwoorden(app.kind.id, SZ.id, 5)
            self.assertTrue(antwoorden and antwoorden[0]["juist"], antwoorden)
            for keuze in KA.opties(SZ.voor_niveau(k, p)):
                self.assertTrue(self.ergens(scherm, keuze), keuze)


if __name__ == "__main__":
    unittest.main()
