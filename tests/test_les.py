"""Kijk en Probeer in de Leerstof (1.35.0, werk/leerstof.md): kern/les.py en terminal/schermen/les.py."""

import curses
import random
import re
import unittest
from types import SimpleNamespace
from unittest import mock

from leeravontuur.kern import catalogus, les as L
from leeravontuur.kern.getal import lees_getal
from leeravontuur.kern.klad import lees_regel
from leeravontuur.kern.leerjaren import LEERJAREN
from leeravontuur.kern.modellen import invul_waarden
from leeravontuur.kern.onderwerp import Onderwerp
from leeravontuur.kern.wiskunde.hoofdrekenen import SPLITSEN
from leeravontuur.terminal import curriculum as CU
from leeravontuur.terminal import navigatie
from leeravontuur.terminal.navigatie import ALLES_OP_1_BLAD
from leeravontuur.terminal.scherm import HULP, TAB
from leeravontuur.terminal.schermen import les as schermles
from test_schermen import ESC, OK, Basis, hm

def antwoord_klopt(test, o, vb):
    """De laatste regel is het antwoord van de vraag, en elke regel is evenveel als wat ervoor staat."""
    slot, v = vb.regels[-1].getal, vb.vraag
    if v.invoer == "rest":                     # 7 rest 2: elk stuk staat op zijn regel
        test.assertEqual(f"{vb.regels[-2].getal} rest {slot}", v.antwoord)
        slot = None
    elif v.invoer == "invultabel":             # één regel per leeg vakje
        lege = invul_waarden(v.antwoord)
        test.assertEqual([r.getal for r in vb.regels[-len(lege):]], lege)
        slot = None
    elif v.invoer == "orden":                  # de laatste regel is de hele rij
        test.assertEqual(vb.regels[-1].tekst, v.antwoord)
        slot = None
    elif vb.regels[-1].keuzes:
        test.assertTrue(v.antwoord.startswith(slot), vb.regels[-1])     # "recht evenredig (2 keer meer …)"
        slot = None
    antwoord = v.antwoord if slot is None else lees_getal(slot) if vb.vraag.invoer == "duur" else o.lees_vraag(vb.vraag, slot)     # 135 min = 2 u 15 min: in minuten
    test.assertEqual(getattr(antwoord, "waarde", antwoord), vb.vraag.antwoord, vb.regels[-1])
    som = ""
    for r in vb.regels[1:]:
        som = f"{som} {r.tekst}".strip() if r.tekst.startswith("=") else r.tekst
        if "≈" not in som and not re.search(r"\d ([A-Z]|mil)", som):        # 5 H is hier 500, geen maat
            test.assertIsNot(lees_regel(som).juist, False, som)


MET_LES = [o for o in catalogus.ONDERWERPEN.values() if o.les and not o.les_met_regels]   # rekenen; regels: tests/test_les_regels.py
MET_SPEEL = [o for o in MET_LES if type(o).les_speel is not Onderwerp.les_speel]
ALLE_LESSEN = [o for o in catalogus.ONDERWERPEN.values() if o.les]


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

    def test_de_onderwerpen(self):
        self.assertEqual({o.id.split(".", 1)[1] for o in MET_LES}, {
            "breuken.herkennen", "breuken.gelijkwaardig", "breuken.vergelijken", "breuken.kommagetal", "procenten.omzetten",
            "hoofdrekenen.maaldeel10", "getallen.afronden",
            "getallen.plaatswaarde", "getallen.getallenkennis", "getallen.deelbaarheid", "getallen.getallenlijn", "hoofdrekenen.tafels",
            "cijferen.optellen", "cijferen.aftrekken", "cijferen.vermenigvuldigen", "cijferen.delen", "vraagstukken.verhoudingen",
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
                antwoord_klopt(self, o, vb)

    def test_het_past_op_een_scherm(self):
        """Hoogstens 7 regels onder de vraag, ook bij de staartdeling; een keuze staat in haar lijst, en maar één keer."""
        for _, _, vb in voorbeelden(30):
            with self.subTest(vb.vraag.tekst):
                self.assertLessEqual(len(vb.regels), 8)
                self.assertLessEqual(max(len(r.tekst) for r in vb.regels[1:]), 70)
                for r in vb.regels:
                    if r.keuzes:
                        self.assertIn(r.getal, r.keuzes)
                        self.assertEqual(len(set(r.keuzes)), len(r.keuzes))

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
        self.assertEqual(len(inv.getypt[a]), inv.breedte(a))
        inv.wis(a)
        self.assertEqual(len(inv.getypt[a]), inv.breedte(a) - 1)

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
        self.assertEqual(inv.toon(b), (L.ZO_KLOPT_HET.format("getallen"), "info"))         # niet "Alles klopt!" als het programma hielp
        self.assertTrue(inv.klaar)


class TestSpelen(unittest.TestCase):
    """Speel (1.55.0): het kind verandert zelf een getal."""
    @staticmethod
    def beurten():
        """(onderwerp, leerjaar, les, Voorbeeld): elke soort vraag van elke les in elk leerjaar."""
        for o in MET_SPEEL:
            for jaar in LEERJAREN:
                for soort, _, _ in L.soorten(o, jaar):
                    vb = None
                    for i in range(len(soort) if isinstance(soort, tuple) else 1):
                        vb = L.voorbeeld(o, soort, jaar, vb, random.Random(i + 4))
                        yield o, jaar, soort, vb

    @staticmethod
    def waarden(d, n=12):
        return [*d.waarden[::max(1, len(d.waarden) // n)], d.waarden[-1]]

    def test_elke_les_speelt(self):
        """Sinds 1.57.0 bij 12 onderwerpen, en vanaf elk voorbeeld: wat er staat, is altijd een van de waarden."""
        for o in MET_SPEEL:
            for jaar in LEERJAREN:
                for soort, _, _ in L.soorten(o, jaar):
                    p, rng = o.parameters(o.jaar_voor(jaar)), random.Random(4)
                    for lid in (soort if isinstance(soort, tuple) else (soort,)):
                        if lid in o.les_soorten(p):
                            for _ in range(250):
                                v = o.maak(jaar, rng=rng, data=o.les_data(lid))
                                for d in o.les_speel(v, p)[1]:
                                    self.assertIn(d.nu, d.waarden, v.tekst)

    def test_elke_waarde_geeft_een_voorbeeld_dat_klopt(self):
        for o, jaar, soort, vb in self.beurten():
            sp, leden = L.Spelen(o, vb, jaar), soort if isinstance(soort, tuple) else (soort,)
            self.assertTrue(any(len(d.waarden) > 1 for d in sp.draaien), vb.vraag.tekst)
            for i, d in enumerate(sp.draaien):
                self.assertEqual(d.vraag(d.nu).tekst, vb.vraag.tekst)   # dezelfde waarde geeft dezelfde vraag
                for w in self.waarden(d):
                    v = d.vraag(w)
                    with self.subTest(o=o.id, jaar=jaar, van=vb.vraag.tekst, naar=v.tekst):
                        self.assertIn(o.les_soort(v), leden)
                        v.leerjaar = jaar
                        nieuw = L.Voorbeeld(v, L._regels(o, v))
                        antwoord_klopt(self, o, nieuw)
                        anders = L.Spelen(o, nieuw, jaar)
                        self.assertEqual(anders.draaien[i].nu, w)       # de vraag heeft echt dat getal
                        self.assertEqual(len(anders.draaien), len(sp.draaien))
                        for ander in anders.draaien:                    # en van daaruit kan het kind verder
                            self.assertIn(ander.nu, ander.waarden)

    def test_een_tekening_blijft(self):
        """Een getal dat niet in de tekening past, wordt overgeslagen: anders verspringt het hele scherm."""
        for o, jaar, _, vb in self.beurten():
            if vb.tekening:
                sp, rng = L.Spelen(o, vb, jaar), random.Random(1)
                for _ in range(25):
                    sp.kies(rng.randrange(9))
                    vorige, d = sp.voorbeeld, sp.draaien[sp.nu]
                    stap = rng.choice((1, -1, 10, -10))
                    if sp.draai(stap):
                        self.assertNotEqual(sp.voorbeeld.vraag.sleutel, vorige.vraag.sleutel)
                        nu = sp.draaien[sp.nu].nu                       # altijd in de richting van de toets
                        self.assertGreater((d.waarden.index(nu) - d.waarden.index(d.nu)) * stap, 0)
                    self.assertIsNotNone(sp.voorbeeld.tekening, sp.voorbeeld.vraag.tekst)

    def test_een_woord_en_een_getal_dat_blijft(self):
        """Het drievoud, een zeshoek en maart kan je ook veranderen. π = 3,14 en het derde getal van 74 − 28 = 76 − … niet."""
        for oid, soort, jaar, i, stap, juist in (
                ("hoofdrekenen.dubbelhelft", "voud", "5", 0, 100, "tienvoud"), ("meetkunde.formules", "veelhoek_omtrek", "6", 0, 100, "tienhoek"),
                ("eenheden.tijd", "kalender", "5", 1, 100, "december"), ("meetkunde.formules", ("cirkel_omtrek", "cirkel_opp"), "6", 0, 100, "π = 3,14"),
                ("hoofdrekenen.plusmin", "gelijk_verschil", "5", 1, 100, "− 199 =")):
            o = catalogus.ONDERWERPEN["wiskunde." + oid]
            sp = L.Spelen(o, L.voorbeeld(o, soort, jaar, rng=random.Random(2)), jaar)
            sp.kies(i)
            sp.draai(stap)
            self.assertIn(juist, sp.voorbeeld.vraag.tekst)

    def test_dichtste(self):
        for rij in (range(4, 50, 6), range(3, 4), range(-20, 20)):
            for w in range(-30, 70):
                self.assertEqual(L.dichtste(rij, w), L.dichtste(list(rij), w), (rij, w))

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


# de plaats van Splitsen bij de lessen van Hoofdrekenen
PLEK = str([o.label for o in next(d for d in CU.VAKKEN[0].domeinen if d.label == "Hoofdrekenen").onderwerpen if o.les].index("Slim × en : (splitsen)") + 1)


class TestScherm(Basis):
    NAAR = [OK, OK, hm("Leerstof"), "1", "2"]   # Wiskunde › Hoofdrekenen

    def les(self, toetsen, jaar="5"):
        """Speelt toetsen in Splitsen bij :, met telkens hetzelfde eerste voorbeeld (594 : 9). Geeft (scherm, app)."""
        random.seed(5)
        return self.speel([*self.NAAR, PLEK, "2", *toetsen], opslag=self.opslag(("Test", jaar)))

    def test_het_menu(self):
        scherm, _ = self.speel(self.NAAR)
        self.assertIn(PLEK + ". Slim × en : (splitsen)", scherm.laatste)
        self.assertIn(f"{int(PLEK) + 1}. " + ALLES_OP_1_BLAD, scherm.laatste)
        scherm, _ = self.speel([*self.NAAR, str(int(PLEK) + 1)])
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
            scherm, app = self.speel([*self.NAAR, PLEK, "2", OK, OK, OK, OK, *getallen[0], OK, ("klik_op", ("gat", 3)), *getallen[2], OK,
                                      *getallen[1], OK], opslag=o)
        self.assertIn("✔ " + L.ALLES_JUIST, scherm.laatste)
        self.assertEqual(app.opslag.recente_antwoorden(app.kind.id, SPLITSEN.id, 5), [])   # er wordt niets bewaard

    def test_fout_en_het_getal_vragen(self):
        scherm, app = self.les(["p", OK, "1", OK])
        self.assertIn("✘ " + L.KIJK_ERBOVEN, scherm.laatste)
        scherm, app = self.les(["p", HULP, TAB, curses.KEY_UP, HULP, HULP])
        self.assertIn("! " + L.ZO_KLOPT_HET.format("getallen"), scherm.laatste)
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
                return self.speel([*self.NAAR, PLEK, "2", "s", *toetsen], opslag=o)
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
        with mock.patch.object(type(SPLITSEN), "les_speel", return_value=None):
            scherm, _ = self.les(["s"])
        self.assertIn("┤ Kijk ├", scherm.laatste)
        self.assertNotIn("speel", scherm.laatste)

    def test_speel_past_op_het_kleinste_scherm(self):
        for o, jaar, _, vb in TestSpelen.beurten():
            sp = L.Spelen(o, vb, jaar)
            self.assertLessEqual(len(sp.zoek), 108)
            for d in sp.draaien:
                for w in TestSpelen.waarden(d):
                    v = d.vraag(w)
                    v.leerjaar = jaar
                    rr = L._regels(o, v)
                    self.assertLessEqual(len(rr[0].tekst), 108)         # de vraag staat op één regel, met pijltjes erboven en eronder
                    self.assertLessEqual(5 + schermles.RIJ_H * len(rr), 28)
                    if vb.tekening and o.les_tekening(v):
                        self.assertLess(max(len(r.tekst) for r in rr[1:]) + 7, schermles.TEKENING_X, rr)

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
        for o in ALLE_LESSEN:
            for jaar in LEERJAREN:
                self.assertLessEqual(len(L.soorten(o, jaar)) + 1, 10, o.id)
        app = SimpleNamespace(basis=SimpleNamespace(verborgen=()))
        for vak in CU.VAKKEN:
            for d in vak.domeinen:
                if navigatie.lessen_van(app, d):
                    with mock.patch.object(navigatie, "_menu") as menu:
                        navigatie._lessen(app, d, [])
                    self.assertLessEqual(len(menu.call_args.args[3]), 10, d.label)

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
