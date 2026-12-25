"""Kijk en Probeer in de Leerstof (1.35.0, werk/leerstof.md): kern/les.py en terminal/schermen/les.py."""

import curses
import random
import unittest
from types import SimpleNamespace
from unittest import mock

from leeravontuur.kern import catalogus, les as L
from leeravontuur.kern.klad import lees_regel
from leeravontuur.kern.leerjaren import LEERJAREN
from leeravontuur.kern.wiskunde.hoofdrekenen import SPLITSEN
from leeravontuur.terminal import curriculum as CU
from leeravontuur.terminal.navigatie import ALLES_OP_1_BLAD
from leeravontuur.terminal.scherm import HULP, TAB
from leeravontuur.terminal.schermen import les as schermles
from test_schermen import ESC, OK, Basis, hm

MET_LES = [o for o in catalogus.ONDERWERPEN.values() if o.les]


def voorbeelden(n=60):
    """(onderwerp, leerjaar, Voorbeeld) voor elke les in elk leerjaar."""
    for o in MET_LES:
        for jaar in LEERJAREN:
            for soort, _, _ in L.soorten(o, jaar):
                for i in range(n):
                    yield o, jaar, L.voorbeeld(o, soort, jaar, rng=random.Random(i))


class TestKern(unittest.TestCase):
    def test_er_is_een_les(self):
        self.assertIn(SPLITSEN, MET_LES)

    def test_elke_soort_bestaat_en_heeft_een_oplossing(self):
        for o in MET_LES:
            gezien = {s for jaar in LEERJAREN for s, _, _ in L.soorten(o, jaar)}
            self.assertEqual(gezien, set(o.les), o.id)

    def test_de_twaalf_onderwerpen(self):
        self.assertEqual({o.id.split(".", 1)[1] for o in MET_LES}, {
            "hoofdrekenen.plusmin", "hoofdrekenen.dubbelhelft", "hoofdrekenen.splitsen", "breuken.optellen", "breuken.van",
            "procenten.van", "procenten.korting", "eenheden.tijd", "eenheden.geld", "eenheden.snelheid", "meetkunde.formules",
            "meetkunde.schaal"})

    def test_een_les_met_meer_soorten_wisselt_af(self):
        o = catalogus.ONDERWERPEN["wiskunde.eenheden.tijd"]
        soort, vb, gezien = ("gemengd_naar", "naar_gemengd"), None, []
        for i in range(4):
            vb = L.voorbeeld(o, soort, "5", vb, random.Random(i))
            gezien.append(vb.vraag.data["soort"])
        self.assertEqual(gezien, [*soort, *soort])
        for i in range(4):                                             # in het 3de leerjaar is er maar één van de twee
            vb = L.voorbeeld(o, soort, "3", vb, random.Random(i))
            self.assertEqual(vb.vraag.data["soort"], "gemengd_naar")

    def test_elk_voorbeeld_klopt(self):
        for o, jaar, vb in voorbeelden():
            with self.subTest(o=o.id, jaar=jaar, vraag=vb.vraag.tekst):
                regels = vb.regels
                self.assertGreater(len(regels), 1)
                self.assertIsNone(regels[0].gat)                       # de vraag zelf
                self.assertTrue(regels[1].uitleg)                      # hoe je begint
                self.assertTrue(regels[1].hint)                        # bij Probeer: hoe je begint
                slot = regels[-1]
                if len(slot.getal) > 2 and slot.getal not in ("100", "1000", *regels[0].tekst.split()):   # 100 en 1000 horen bij de regel
                    self.assertNotIn(slot.getal, L._GETAL.findall(slot.hint))
                for r in regels[1:]:
                    self.assertEqual(r.kijk_na(r.getal), "", r.tekst)
                    self.assertEqual(r.kijk_na("7777"), L.KIJK_ERBOVEN)
                antwoord = o.lees_vraag(vb.vraag, regels[-1].getal)
                self.assertEqual(getattr(antwoord, "waarde", antwoord), vb.vraag.antwoord, regels[-1])
                som = ""
                for r in regels[1:]:                                    # elke regel is evenveel als wat ervoor staat
                    som = f"{som} {r.tekst}".strip() if r.tekst.startswith("=") else r.tekst
                    self.assertIsNot(lees_regel(som).juist, False, som)

    def test_het_gat_is_nieuw_in_zijn_regel(self):
        """91 : 7 = 70 : 7 + __ : 7: het gat is de 21, niet de 7 die er al stond."""
        stappen = [SimpleNamespace(reken="91 : 7 = 70 : 7 + 21 : 7 = 10 + 3 = 13", waarom="w")]
        o = SimpleNamespace(oplossing=lambda v: SimpleNamespace(stappen=stappen), tip=lambda v: "tip", les_uitleg=lambda v, r: None)
        regels = L._regels(o, SimpleNamespace(tekst="91 : 7 ="))
        self.assertEqual([r.getal for r in regels], ["", "21", "3", "13"])
        self.assertEqual([r.uitleg for r in regels], ["", "tip", "w", L.KLAAR])

    def test_de_regels_van_een_oplossing(self):
        for vraag, stappen, juist in (
                ("18 × 5", ["18 × 10 = 180", "180 : 2 = 90"], ["18 × 10 = 180", "180 : 2 = 90"]),
                ("Het dubbel van 15", ["2 × 15 = 20 + 10 = 30"], ["2 × 15", "= 20 + 10", "= 30"]),       # de vraag is een zin
                ("3 1/3 − 1 1/3", ["10/3 − 4/3 = 6/3 = 2"], ["= 10/3 − 4/3", "= 6/3", "= 2"]),            # evenveel, anders geschreven
                ("3 u = ? min", ["3 × 60 = 180"], ["3 × 60", "= 180"]),
                ("Een cirkel …", ["6 : 2 = 3", "3 × 3 × 2 = 9 × 2 = 18"], ["6 : 2 = 3", "3 × 3 × 2", "= 9 × 2", "= 18"])):
            self.assertEqual(L._teksten(vraag, stappen), juist)

    def test_breuken_en_uren_in_een_gat(self):
        def regel(tekst, laatste=False, bekend=()):
            return L.Regel(tekst, "", L._gat(tekst, set(bekend), laatste))
        breuk = regel("= 4/8")
        self.assertEqual(breuk.getal, "4/8")
        for getypt, melding in (("4/8", ""), ("1/2", ""), ("2/4", L.EENVOUDIGER), ("0,5", ""), ("4", L.KIJK_ERBOVEN), ("8/4", L.KIJK_ERBOVEN)):
            self.assertEqual(breuk.kijk_na(getypt), melding, getypt)
        self.assertEqual(regel("= 1 1/8").kijk_na("9/8"), L.KIJK_ERBOVEN)      # alleen het gat zelf: 1/8
        self.assertEqual(regel("9.45 u + 15 min = 10.00 u").getal, "15")       # liever de minuten dan het uur
        uur = regel("10.00 u + 70 min = 11.10 u", laatste=True)
        self.assertEqual(uur.getal, "11.10")
        for getypt, melding in (("11.10", ""), ("11:10", ""), ("11,10", L.KIJK_ERBOVEN), ("1110", ""), ("11.1", L.KIJK_ERBOVEN)):
            self.assertEqual(uur.kijk_na(getypt), melding, getypt)

    def test_typen(self):
        inv = L.Invullen(L.voorbeeld(SPLITSEN, "deel_splitsen", "5", rng=random.Random(1)))
        a = inv.plaatsen[0]
        for ch in " 1.5x-":
            inv.typ(a, ch)
        self.assertEqual(inv.getypt[a], "1,5−")
        for _ in range(20):
            inv.typ(a, "1")
        self.assertEqual(len(inv.getypt[a]), inv.breedte)
        inv.wis(a)
        self.assertEqual(len(inv.getypt[a]), inv.breedte - 1)

    def test_een_latere_regel_verklapt_niets(self):
        """30 + 165 = …: de 30 en de 165 zijn een ? tot het kind ze gevonden heeft."""
        for o, jaar, vb in voorbeelden(15):
            inv = L.Invullen(vb)
            for i in inv.plaatsen:
                te_zien = "".join(inv.rond_gat(i))
                self.assertFalse(inv.verborgen(i) & set(L._GETAL.findall(te_zien)), (vb.vraag.tekst, te_zien))
            for i in inv.plaatsen:
                inv.toon(i)
            r = vb.regels[-1]
            self.assertEqual(inv.rond_gat(len(vb.regels) - 1), (r.tekst[:r.gat[0]], r.tekst[r.gat[1]:]))
        o = catalogus.ONDERWERPEN["wiskunde.eenheden.tijd"]
        inv = L.Invullen(L.voorbeeld(o, "duur", "5", rng=random.Random(3)))
        self.assertEqual(inv.rond_gat(3), ("? + ? = ", ""))
        inv.toon(1)
        self.assertEqual(inv.rond_gat(3), (f"{inv.voorbeeld.regels[1].getal} + ? = ", ""))

    def test_andere_getallen(self):
        vb = L.voorbeeld(SPLITSEN, "deel_splitsen", "5", rng=random.Random(1))
        for i in range(50):
            nieuw = L.voorbeeld(SPLITSEN, "deel_splitsen", "5", vb, random.Random(i))
            self.assertNotEqual(nieuw.vraag.sleutel, vb.vraag.sleutel)
            vb = nieuw

    def test_invullen(self):
        inv = L.Invullen(L.voorbeeld(SPLITSEN, "deel_splitsen", "5", rng=random.Random(1)))
        a, b, c = inv.plaatsen
        self.assertEqual(inv.kijk_na(a)[1], "info")                      # leeg
        inv.getypt[a] = "1"
        self.assertEqual(inv.kijk_na(a), (L.KIJK_ERBOVEN, "fout"))
        inv.getypt[a] = inv.voorbeeld.regels[a].getal
        self.assertEqual(inv.kijk_na(a), ("", ""))
        self.assertEqual(inv.volgende(a), b)
        inv.getypt[c] = inv.voorbeeld.regels[c].getal                    # in een andere volgorde mag ook
        inv.kijk_na(c)
        self.assertEqual(inv.volgende(c), b)
        self.assertEqual(inv.toon(b), (L.ZO_KLOPT_HET, "info"))         # niet "Alles klopt!" als het programma hielp
        self.assertTrue(inv.klaar)


class TestSpelen(unittest.TestCase):
    """Speel (1.55.0): het kind verandert zelf een getal."""
    MET_SPEEL = [(o, jaar, soort, vb) for o in MET_LES for jaar in LEERJAREN for soort, _, _ in L.soorten(o, jaar)
                 for vb in [L.voorbeeld(o, soort, jaar, rng=random.Random(4))] if L.speelt(o, vb, jaar)]

    def test_wie_speelt(self):
        """Eerst alleen Slim × en :, maar daar wel elke les."""
        self.assertEqual({o.id for o, *_ in self.MET_SPEEL}, {SPLITSEN.id})
        for jaar in LEERJAREN:
            self.assertEqual({s for _, j, s, _ in self.MET_SPEEL if j == jaar}, {s for s, _, _ in L.soorten(SPLITSEN, jaar)})

    def test_elke_waarde_geeft_een_voorbeeld_dat_klopt(self):
        for o, jaar, soort, vb in self.MET_SPEEL:
            sp = L.Spelen(o, vb, jaar)
            for i, d in enumerate(sp.draaien):
                self.assertGreater(len(d.waarden), 1)
                self.assertIn(d.nu, d.waarden)
                for w in d.waarden[::max(1, len(d.waarden) // 25)]:
                    v = d.vraag(w)
                    self.assertEqual(o.les_soort(v), soort)
                    self.assertIs(lees_regel(f"{v.tekst} {v.verwacht}".replace(".", "")).juist, True, v.tekst)
                    v.leerjaar = jaar
                    anders = L.Spelen(o, L.Voorbeeld(v, L._regels(o, v)), jaar)
                    self.assertEqual(anders.draaien[i].nu, w)           # de vraag heeft echt dat getal
                    self.assertEqual(len(anders.plaatsen), len(sp.draaien))
                    for ander in anders.draaien:                        # en van daaruit kan het kind verder
                        self.assertIn(ander.nu, ander.waarden)

    def test_draaien_en_wat_verandert(self):
        v = SPLITSEN._vraag("deel_splitsen", 91, 7)
        sp = L.Spelen(SPLITSEN, L.Voorbeeld(v, L._regels(SPLITSEN, v)), "5")
        self.assertEqual(sp.veranderd(1), [])
        self.assertTrue(sp.draai(1))
        tekst = [r.tekst for r in sp.voorbeeld.regels]
        self.assertEqual(tekst, ["98 : 7", "= 70 : 7 + 28 : 7", "= 10 + 4", "= 14"])
        self.assertEqual([[tekst[i][a:b] for a, b in sp.veranderd(i)] for i in range(4)], [["98"], ["28"], ["4"], ["14"]])
        sp.kies(1)
        self.assertTrue(sp.draai(1))                                    # door 8: 98 kan niet, 96 wel
        self.assertEqual(sp.voorbeeld.regels[0].tekst, "96 : 8")
        self.assertTrue(sp.draai(100))
        self.assertFalse(sp.draai(1))                                   # het einde
        self.assertTrue(sp.voorbeeld.vraag.tekst.endswith(": 9 ="))
        self.assertIsNotNone(sp.voorbeeld.tekening)


class TestScherm(Basis):
    NAAR = [OK, OK, hm("Leerstof"), "1", "2"]   # Wiskunde › Hoofdrekenen

    def les(self, toetsen, jaar="5"):
        """Speelt toetsen in Splitsen bij :, met telkens hetzelfde eerste voorbeeld (594 : 9). Geeft (scherm, app)."""
        random.seed(5)
        return self.speel([*self.NAAR, "3", "2", *toetsen], opslag=self.opslag(("Test", jaar)))

    def test_het_menu(self):
        scherm, _ = self.speel(self.NAAR)
        self.assertIn("3. Slim × en : (splitsen)", scherm.laatste)
        self.assertIn("4. " + ALLES_OP_1_BLAD, scherm.laatste)
        scherm, _ = self.speel([*self.NAAR, "4"])
        self.assertIn("HANDIG REKENEN", scherm.laatste)
        self.assertIn("› " + ALLES_OP_1_BLAD, scherm.laatste.splitlines()[0])

    def test_kijk_regel_per_regel(self):
        scherm, _ = self.les([OK, OK, OK])
        aantal = [b.count("  = ") for b in scherm.beelden if "┤ Kijk ├" in b]
        self.assertEqual(aantal, [0, 1, 2, 3])
        self.assertIn("zelf proberen", scherm.laatste)

    def test_probeer_met_toetsen_en_klik(self):
        o = self.opslag(("Test", "5"))
        vast = L.voorbeeld(SPLITSEN, "deel_splitsen", "5", rng=random.Random(1))
        getallen = [r.getal for r in vast.regels if r.gat]
        with mock.patch.object(schermles.L, "voorbeeld", return_value=vast):
            scherm, app = self.speel([*self.NAAR, "3", "2", OK, OK, OK, OK, *getallen[0], OK, ("klik_op", ("gat", 3)), *getallen[2], OK,
                                      *getallen[1], OK], opslag=o)
        self.assertIn("✔ " + L.ALLES_JUIST, scherm.laatste)
        self.assertEqual(app.opslag.recente_antwoorden(app.kind.id, SPLITSEN.id, 5), [])   # er wordt niets bewaard

    def test_fout_en_het_getal_vragen(self):
        scherm, app = self.les(["p", OK, "1", OK])
        self.assertIn("✘ " + L.KIJK_ERBOVEN, scherm.laatste)
        scherm, app = self.les(["p", HULP, TAB, curses.KEY_UP, HULP, HULP])
        self.assertIn("! " + L.ZO_KLOPT_HET, scherm.laatste)
        self.assertNotIn("✔", scherm.laatste)
        self.assertEqual(app.opslag.recente_antwoorden(app.kind.id, SPLITSEN.id, 5), [])

    def test_probeer_verklapt_niets(self):
        """Het waarom van een regel (100 × 4 = 400 …) staat er bij Probeer pas na het juiste getal."""
        vast = L.voorbeeld(SPLITSEN, "maal_splitsen", "5", rng=random.Random(1))       # een les zonder tekening
        waarom = vast.regels[2].uitleg[:20]
        with mock.patch.object(schermles.L, "voorbeeld", return_value=vast):
            self.assertIn(waarom, self.les([OK, OK, OK])[0].laatste)
            self.assertNotIn(waarom, self.les(["p"])[0].laatste)

    def test_speel_met_toetsen_en_klik(self):
        vast = L.voorbeeld(SPLITSEN, "deel_splitsen", "5", rng=random.Random(1))
        vraag = vast.regels[0].tekst
        o = self.opslag(("Test", "5"))
        with mock.patch.object(schermles.L, "voorbeeld", return_value=vast):
            def speel(*toetsen):
                return self.speel([*self.NAAR, "3", "2", "s", *toetsen], opslag=o)
            a, app = speel(curses.KEY_DOWN)
            b, _ = speel(("klik_op", ("draai", 0, -1)))
            self.assertEqual(a.laatste, b.laatste)
            self.assertIn("┤ Speel ├", a.laatste)
            self.assertNotIn(vraag, a.laatste)
            a, _ = speel(curses.KEY_RIGHT, curses.KEY_DOWN)
            b, _ = speel(("klik_op", ("getal", 1)), curses.KEY_DOWN)
            self.assertEqual(a.laatste, b.laatste)
            terug, _ = speel(curses.KEY_DOWN, "k")                      # Kijk en Probeer houden hun eigen getallen
            self.assertIn(vraag, terug.laatste)
        self.assertEqual(app.opslag.recente_antwoorden(app.kind.id, SPLITSEN.id, 5), [])

    def test_elke_knop_staat_op_de_balk(self):
        """Ook [Esc] terug, helemaal achteraan: een knop te veel duwt ze van de balk, en dan kan je er niet meer op klikken."""
        for toetsen in ([], [OK, OK, OK], ["p"], ["p", HULP], ["p", HULP, HULP, HULP], ["s"]):
            laatste = self.les(toetsen)[0].laatste.splitlines()[-1]
            for knop in ("[S] speel", "[O] nu oefenen", "[Esc] terug")[1 if toetsen == ["s"] else 0:]:
                self.assertIn(knop, laatste, toetsen)

    def test_speel_alleen_waar_het_kan(self):
        scherm, _ = self.speel([*self.NAAR, "1", "1", "s"])               # Optellen en aftrekken
        self.assertIn("┤ Kijk ├", scherm.laatste)
        self.assertNotIn("speel", scherm.laatste)

    def test_speel_past_op_het_kleinste_scherm(self):
        for o, jaar, soort, vb in TestSpelen.MET_SPEEL:
            sp = L.Spelen(o, vb, jaar)
            self.assertLessEqual(len(sp.zoek), 108)
            for d in sp.draaien:
                for w in d.waarden[::max(1, len(d.waarden) // 25)]:
                    v = d.vraag(w)
                    v.leerjaar = jaar
                    rr = L._regels(o, v)
                    self.assertLessEqual(5 + schermles.RIJ_H * len(rr), 28)
                    if o.les_soort(v) in o.les_getekend:
                        self.assertIsNotNone(o.les_tekening(v), v.tekst)
                        self.assertLess(max(len(r.tekst) for r in rr) + 7, schermles.TEKENING_X)

    def test_andere_getallen_en_oefenen(self):
        scherm, _ = self.les(["n"])
        a, b = [x.splitlines()[3] for x in scherm.beelden if "┤ Kijk ├" in x][:2]
        self.assertNotEqual(a, b)
        scherm, _ = self.les(["o"])
        self.assertIn("Hoe moeilijk?", scherm.laatste)
        self.assertIn("Slim × en : (splitsen) › Reeks van 10", scherm.laatste.splitlines()[0])

    def test_esc_en_de_broodkruimel(self):
        scherm, _ = self.les([ESC])
        self.assertIn("Wat wil je bekijken?", scherm.laatste)
        scherm, _ = self.les([("klik_op", ("kruimel", 4))])                # het onderwerp
        self.assertIn("Wat wil je bekijken?", scherm.laatste)
        scherm, _ = self.les([("klik_op", ("kruimel", 3))])                # het domein
        self.assertIn("Welke leerstof?", scherm.laatste)

    def test_ook_met_s_op_het_onderwerp(self):
        d = next(d for d in CU.VAKKEN[0].domeinen if d.label == "Hoofdrekenen")
        plek = [o.id for o in d.onderwerpen].index("wiskunde.hoofdrekenen.slim_splitsen")
        scherm, _ = self.speel([OK, OK, hm("Wiskunde"), "2", *[curses.KEY_DOWN] * plek, "s"])
        self.assertIn("Wat wil je bekijken?", scherm.laatste)
        self.assertIn("6. " + ALLES_OP_1_BLAD, scherm.laatste)

    def test_hoogstens_10_in_elk_menu(self):
        for o in MET_LES:
            for jaar in LEERJAREN:
                self.assertLessEqual(len(L.soorten(o, jaar)) + 1, 10, o.id)
        for vak in CU.VAKKEN:
            for d in vak.domeinen:
                self.assertLessEqual(sum(1 for x in d.onderwerpen if x.les) + len({x.spiek.titel for x in d.onderwerpen if x.spiek}), 10)

    def test_elke_les_past_op_het_kleinste_scherm(self):
        """Een regel met zijn gat komt nooit tegen de uitleg, en de uitleg is hoogstens 2 regels."""
        for o, jaar, vb in voorbeelden():
            self.assertLessEqual(len(schermles.breek(vb.regels[0].tekst, 120 - 4 - 6)), 2)
            ux = schermles.Les.uitleg_x(SimpleNamespace(voorbeeld=vb, invullen=L.Invullen(vb)))
            for r in vb.regels[1:]:
                self.assertLessEqual(len(schermles.breek(r.uitleg, 120 - 4 - ux)), 2, r.uitleg)
            self.assertLessEqual(4 + schermles.RIJ_H * len(vb.regels), 28)


if __name__ == "__main__":
    unittest.main()
