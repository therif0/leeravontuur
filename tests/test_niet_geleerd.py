"""Nog niet geleerd in de klas (1.24.0, kern/niet_geleerd.py): iets anders dan moeilijk. Het programma vraagt het niet uit
zichzelf, maar het menu blijft open."""

import curses
import unittest
from dataclasses import replace
from datetime import timedelta
from unittest import mock

from leeravontuur.kern import herhaling, klok, wachtwoord
from leeravontuur.kern import lopend as LP
from leeravontuur.kern import niet_geleerd as NG
from leeravontuur.kern import onboarding as OB
from leeravontuur.kern.instellingen import Instellingen
from leeravontuur.kern.opslag import Opslag
from leeravontuur.kern.wiskunde import hoofdrekenen as H
from leeravontuur.terminal import curriculum as CU

try:
    from .test_ouder import WW, OuderBasis
    from .test_schermen import ESC, OK, Basis, hm, naar
except ImportError:
    from test_ouder import WW, OuderBasis
    from test_schermen import ESC, OK, Basis, hm, naar

DOMEINEN = [("a", ["a.1", "a.2"]), ("b", ["b.1"])]
BREUKEN = "wiskunde.breuken"
VAN_BREUKEN = dict(CU.te_leren())[BREUKEN]
ALLES = {o: "2026-12-23" for _, onderwerpen in CU.te_leren() for o in onderwerpen}


class TestKern(unittest.TestCase):
    def test_een_heel_domein_zijn_al_zijn_onderwerpen(self):
        niet = NG.zet_domeinen({}, ["a"], DOMEINEN, "2026-12-23")
        self.assertEqual(niet, {"a.1": "2026-12-23", "a.2": "2026-12-23"})
        self.assertEqual(NG.hele_domeinen(niet, DOMEINEN), ["a"])
        self.assertEqual(NG.zet_domeinen(niet, [], DOMEINEN), {})

    def test_een_deel_van_een_domein_blijft_zoals_het_is(self):
        """De klas zag een stuk van Breuken: dat staat niet aangevinkt, en opnieuw antwoorden wist het niet."""
        niet = {"a.1": "2026-11-01"}
        self.assertEqual(NG.hele_domeinen(niet, DOMEINEN), [])
        self.assertEqual(NG.zet_domeinen(niet, ["b"], DOMEINEN, "2026-12-23"), {"a.1": "2026-11-01", "b.1": "2026-12-23"})
        self.assertEqual(NG.zet_domeinen(niet, ["a"], DOMEINEN, "2026-12-23"), {"a.1": "2026-11-01", "a.2": "2026-12-23"})

    def test_een_id_van_twee_onderwerpen(self):
        """De maten delen één bewaarde id: ze doet mee zolang het kind één ervan leerde."""
        onderwerpen = [("lengte", ("maten",)), ("massa", ("maten",)), ("tijd", ("tijd",))]
        self.assertEqual(NG.bewaarde_ids({"lengte": "d", "tijd": "d"}, onderwerpen), {"tijd"})
        self.assertEqual(NG.bewaarde_ids({"lengte": "d", "massa": "d"}, onderwerpen), {"maten"})

    def test_themas_zonder(self):
        themas = [("vak", "a", ("x", "y")), ("vak", "b", ("z",))]
        self.assertEqual(NG.zonder(themas, {"x", "z"}), [("vak", "a", ("y",))])

    def test_het_antwoord_van_het_kind(self):
        """Wat nog niet geleerd is, is niet moeilijk en niet de inhoud van Gemengd oefenen."""
        inst = Instellingen(moeilijk=["a", "b"], gemengd_themas=["a", "b"], moeilijk_klaar=True)
        self.assertTrue(OB.geleerd_vragen(inst))
        na = replace(inst, **OB.zet_niet_geleerd(inst, ["a"], DOMEINEN))
        self.assertEqual((na.moeilijk, na.gemengd_themas, sorted(na.niet_geleerd)), (["b"], ["b"], ["a.1", "a.2"]))
        self.assertFalse(OB.geleerd_vragen(na))
        self.assertIsNone(OB.zet_niet_geleerd(inst, ["a", "b"], DOMEINEN)["gemengd_themas"])
        self.assertFalse(OB.geleerd_vragen(Instellingen(moeilijk_klaar=True)))   # niets moeilijk: niets te vragen

    def test_vreemde_gegevens(self):
        i = Instellingen(niet_geleerd="kapot", niet_geleerd_klaar="ja").gecontroleerd()
        self.assertEqual((i.niet_geleerd, i.niet_geleerd_klaar), ({}, False))
        self.assertEqual(Instellingen(niet_geleerd={"a": "d", 3: "d", "b": 4}).gecontroleerd().niet_geleerd, {"a": "d"})

    def test_de_herhaalvragen_wachten(self):
        o = Opslag()
        kind = o.nieuw_kind("Lien", "5")
        for v in ("wiskunde.breuken.optellen", "wiskunde.hoofdrekenen.tafels"):
            o.herhaal_zet(kind.id, v, "x" + v, {}, 1, klok.dag())
        self.assertEqual(len(herhaling.aan_de_beurt(o, kind.id)), 2)
        self.assertEqual([i["vaardigheid"] for i in herhaling.aan_de_beurt(o, kind.id, {"wiskunde.breuken.optellen"})],
                         ["wiskunde.hoofdrekenen.tafels"])
        self.assertEqual(len(herhaling.aan_de_beurt(o, kind.id)), 2)   # er is niets gewist


class TestKind(Basis):
    def inst(self, o):
        return o.instellingen_van(o.kinderen()[0].id)

    def test_een_nieuw_kind_twee_vragen(self):
        """Het kind uit de feedback: Getallen leerde het nog niet, Hoofdrekenen vindt het moeilijk."""
        o = self.opslag(("Lien", "5", {"moeilijk_klaar": False}))
        scherm, app = self.speel([OK, OK, " ", OK, " ", OK, OK, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Wat heb je nog niet geleerd in de klas?"))
        vraag2 = next(b for b in scherm.beelden if "wat vind je nog moeilijk?" in b)
        self.assertNotIn("Getallen", vraag2.replace("Getallenkennis", ""))
        inst = self.inst(o)
        self.assertEqual(NG.hele_domeinen(inst.niet_geleerd, CU.te_leren()), ["wiskunde.getallen"])
        self.assertEqual(inst.moeilijk, ["wiskunde.hoofdrekenen"])
        self.assertTrue(inst.niet_geleerd_klaar and inst.moeilijk_klaar)

    def test_wie_al_iets_moeilijk_noemde_krijgt_een_vraag(self):
        o = self.opslag(("Lien", "5", {"moeilijk": [BREUKEN, "taal.spelling"], "gemengd_themas": [BREUKEN]}))
        scherm, _ = self.speel([OK, OK, " ", OK, OK, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "dit vond je moeilijk. Wat heb je nog niet geleerd in de klas?"))
        inst = self.inst(o)
        self.assertEqual((inst.moeilijk, inst.gemengd_themas), (["taal.spelling"], None))
        self.assertEqual(sorted(inst.niet_geleerd), sorted(VAN_BREUKEN))
        scherm, _ = self.speel([OK, OK, ESC], opslag=o)
        self.assertFalse(self.ergens(scherm, "dit vond je moeilijk"))   # één keer

    def test_het_programma_vraagt_het_niet(self):
        """Voor jou, Gemengd oefenen, de instaptoets, de korte check en de uitdaging slaan het over."""
        from leeravontuur.terminal.schermen import instaptoets as IS
        o = self.opslag(("Lien", "5", {"niet_geleerd": {i: "2026-12-23" for i in VAN_BREUKEN}, "niet_geleerd_klaar": True,
                                       "moeilijk": [BREUKEN]}))
        _, app = self.speel([OK, OK, ESC], opslag=o)
        app.activeer(o.kinderen()[0])
        self.assertNotIn(BREUKEN, [d.id for _, d, _ in app.geleerd()])
        self.assertNotIn("Breuken", [t[0] for t in app.voor_jou_tips()])
        self.assertNotIn(BREUKEN, [t for t, _, _ in IS.domeinen(app, CU.VAKKEN[0])])
        app.bewaar_velden(niet_geleerd={})
        self.assertIn("Breuken", [t[0] for t in app.voor_jou_tips()])

    def test_het_menu_blijft_open(self):
        o = self.opslag(("Lien", "5", {"niet_geleerd": {i: "2026-12-23" for i in VAN_BREUKEN}}))
        scherm, _ = self.speel([OK, OK, hm("Wiskunde"), "4", "1", ESC, ESC, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "nog niet geleerd ·"))
        self.assertTrue(self.ergens(scherm, "intussen geleerd in de klas?"))
        self.assertEqual(len(self.inst(o).niet_geleerd), len(VAN_BREUKEN))   # Esc verandert niets
        self.speel([OK, OK, hm("Wiskunde"), "4", "1", "2", ESC, ESC, ESC, ESC], opslag=o)
        self.assertEqual(len(self.inst(o).niet_geleerd), len(VAN_BREUKEN))   # gewoon eens proberen
        self.speel([OK, OK, hm("Wiskunde"), "4", "1", "1", ESC, ESC, ESC, ESC], opslag=o)
        self.assertEqual(len(self.inst(o).niet_geleerd), len(VAN_BREUKEN) - 1)   # ja: dat onderwerp doet weer mee

    def test_alles_nog_niet_geleerd(self):
        """Ook dan werkt elk scherm; Gemengd oefenen zegt wat er aan de hand is."""
        o = self.opslag(("Lien", "5", {"niet_geleerd": ALLES, "niet_geleerd_klaar": True}))
        scherm, _ = self.speel([OK, OK, hm("Herhalen"), "2", OK, ESC, hm("★ Voor jou"), "1", "4", ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Je vinkte alles aan als nog niet geleerd."))

    def test_alles_aanvinken_bij_de_eerste_vraag(self):
        o = self.opslag(("Lien", "5", {"moeilijk_klaar": False}))
        scherm, _ = self.speel([OK, OK, "a", OK, OK, ESC], opslag=o)
        self.assertFalse(self.ergens(scherm, "wat vind je nog moeilijk?"))   # er blijft niets over om te vragen
        self.assertEqual(len(self.inst(o).niet_geleerd), len(ALLES))


class TestOuder(OuderBasis):
    def test_ouder_vinkt_aan_per_onderwerp(self):
        o = self.opslag(("Lien", "5", {"moeilijk_klaar": False}))
        o.zet_ouder_wachtwoord(wachtwoord.maak(WW))
        scherm, _ = self.speel([OK, "3", *WW, OK, "3", "1", ("klik_op", ("kies", 1)), ("klik_op", ("kies", 5)), "1", " ", OK, ESC, ESC, ESC, ESC],
                               opslag=o)
        self.assertTrue(self.ergens(scherm, "Wiskunde: wat heeft Lien nog niet geleerd in de klas?"))
        inst = o.instellingen_van(o.kinderen()[0].id)
        self.assertEqual(list(inst.niet_geleerd), [CU.VAKKEN[0].domeinen[0].onderwerpen[0].id])
        self.assertTrue(inst.niet_geleerd_klaar)
        scherm, _ = self.speel([OK, OK, OK, ESC], opslag=o)   # het kind: enkel nog de vraag wat het moeilijk vindt
        self.assertFalse(self.ergens(scherm, "Wat heb je nog niet geleerd in de klas?"))
        self.assertTrue(self.ergens(scherm, "wat vind je nog moeilijk?"))


class TestKernLater(unittest.TestCase):
    """1.25.0: het vangnet, na 4 weken opnieuw vragen, en het lijstje in het rapport."""

    def test_het_vangnet(self):
        fout, juist = {"juist": 0}, {"juist": 1}
        self.assertTrue(NG.is_nieuw_en_fout([fout] * 3))
        for rij in ([fout] * 2, [fout] * 4, [fout, juist, fout]):   # nog niet, al eerder geoefend, iets juist
            self.assertFalse(NG.is_nieuw_en_fout(rij))

    def test_na_vier_weken(self):
        niet = {"a.1": "2026-11-01", "a.2": "2026-11-01", "b.1": "2026-12-01"}
        self.assertEqual(NG.te_vragen(niet, {}, DOMEINEN, "2026-11-28"), [])
        self.assertEqual(NG.te_vragen(niet, {}, DOMEINEN, "2026-11-29"), [("a", ["a.1", "a.2"])])   # het hele domein: één regel
        self.assertEqual(NG.te_vragen({"a.1": "2026-11-01"}, {}, DOMEINEN, "2026-11-29"), [("a.1", ["a.1"])])
        self.assertEqual(NG.te_vragen({"a.1": "?"}, {"weg": "?"}, DOMEINEN, "2026-11-29"), [("a.1", ["a.1"])])   # vreemde dag

    def test_hoogstens_drie_en_niet_elke_dag(self):
        domeinen = [(d, [f"{d}.1"]) for d in "abcde"]
        niet = {f"{d}.1": f"2026-10-0{i}" for i, d in enumerate("abcde", 1)}
        eerst = NG.te_vragen(niet, {}, domeinen, "2026-12-01")
        self.assertEqual([d for d, _ in eerst], ["a", "b", "c"])   # wat het langst wacht
        gevraagd = NG.na_vraag(niet, {"oud": "2026-01-01"}, ["a.1", "b.1", "c.1"], "2026-12-01")
        self.assertEqual(sorted(gevraagd), ["a.1", "b.1", "c.1"])
        self.assertEqual(NG.te_vragen(niet, gevraagd, domeinen, "2026-12-07"), [])
        self.assertEqual([d for d, _ in NG.te_vragen(niet, gevraagd, domeinen, "2026-12-08")], ["d", "e"])
        self.assertEqual([d for d, _ in NG.te_vragen(niet, gevraagd, domeinen, "2026-12-29")][:2], ["d", "e"])

    def test_het_lijstje_in_het_rapport(self):
        domeinen = [("Breuken", [("a.1", "Herkennen"), ("a.2", "Vergelijken")]), ("Meten", [("b.1", "Lengte")])]
        self.assertEqual(NG.rapport_regels({}, "Mila", domeinen), [])
        tekst = "\n".join(t for t, _ in NG.rapport_regels({"a.1": "2026-12-23", "b.1": "?"}, "Mila", domeinen))
        self.assertRegex(tekst, r"Breuken › Herkennen +sinds 23/12/2026")
        self.assertIn("Meten: alles", tekst)
        self.assertNotIn("Vergelijken", tekst)


VERGELIJKEN = "wiskunde.breuken.vergelijken"
F5 = curses.KEY_F5
TAFELS = "wiskunde.hoofdrekenen.tafels"
EERST_KIEZEN = ("taal.zinsontleding.taaldossier", "taal.lezen.teksten", "frans.lezen.teksten")  # welke tekst?
ZONDER = ("wiskunde.meten.maten_zelf_kiezen", "frans.uit_het_hoofd.eigen")  # eerst eenheden kiezen, of nog geen tekst
UITLEG, ANDERS = ("klik_op", ("kies", 0)), ("klik_op", ("kies", 1))


class TestInEenOefening(Basis):
    """De knop "nog niet geleerd" (F5) en het vangnet (terminal/nog_niet.py)."""
    vangnet = True

    def setUp(self):
        super().setUp()
        self.o = self.opslag(("Lien", "5"))
        self.kind = self.o.kinderen()[0].id

    def inst(self):
        return self.o.instellingen_van(self.kind)

    def doe(self, *toetsen):
        return self.speel(list(toetsen), opslag=self.o)

    def test_iets_anders_oefenen(self):
        scherm, _ = self.doe(*naar(TAFELS, "Enter"), F5, ANDERS)
        self.assertEqual(list(self.inst().niet_geleerd), [TAFELS])
        self.assertIn("wat wil je oefenen?", scherm.laatste)   # het menu van het domein
        self.assertEqual((self.o.antwoorden(self.kind), LP.open_reeksen(self.o, self.kind)), ([], []))   # geen fout, geen reeks

    def test_de_knop_doet_hetzelfde(self):
        self.doe(*naar(TAFELS, "Enter"), ("klik_op", F5), ANDERS)
        self.assertEqual(list(self.inst().niet_geleerd), [TAFELS])

    def test_esc_verandert_niets(self):
        scherm, _ = self.doe(*naar(TAFELS, "Enter"), F5, ESC)
        self.assertEqual(self.inst().niet_geleerd, {})
        self.assertIn("Vraag 1 van 10", scherm.laatste)

    def test_leg_het_me_uit(self):
        """Eerst de leerstof, dan een reeks op Makkelijk, en die telt gewoon."""
        scherm, _ = self.doe(*naar(TAFELS, "Enter"), F5, UITLEG, ESC, "0", OK, "0", OK)
        self.assertTrue(self.ergens(scherm, "Leerstof"))
        self.assertIn("Makkelijk", scherm.laatste)
        rij, = self.o.antwoorden(self.kind)
        self.assertEqual(rij["leerjaar"], "4")
        self.assertNotIn("nog niet geleerd", scherm.laatste.split("\n")[-1])   # al genoteerd: geen knop meer

    def test_de_pot_is_van_het_kind(self):
        """Wat het al juist had, blijft: de pot wordt uitbetaald, zonder bonus."""
        v = gewone(H.TAFELS)("5", set())
        with mock.patch.object(H.TAFELS, "maak", lambda *a, **k: v):
            self.doe(*naar(TAFELS, "Enter"), *str(v.antwoord), OK, OK, F5, ANDERS)
        rij, = self.o.antwoorden(self.kind)
        self.assertEqual(rij["juist"], 1)
        self.assertGreater(self.o.punten_saldo(self.kind), 0)
        self.assertEqual(LP.open_reeksen(self.o, self.kind), [])

    def test_vrij_oefenen(self):
        scherm, _ = self.doe(*naar(TAFELS, "v"), F5, ANDERS)
        self.assertEqual(list(self.inst().niet_geleerd), [TAFELS])
        self.assertIn("wat wil je oefenen?", scherm.laatste)

    def test_de_maten(self):
        """De maten delen één bewaarde id: de eenheid zegt welk onderwerp het is."""
        for soort in ("massa", "volume"):
            self.doe(*naar(f"wiskunde.meten.{soort}", "Enter"), F5, ANDERS)
        self.assertEqual(sorted(self.inst().niet_geleerd), ["wiskunde.meten.massa", "wiskunde.meten.volume"])
        self.doe(*naar("wiskunde.meten.lengte", "Enter"), F5, UITLEG, ESC, "0", OK, OK)
        self.assertEqual(self.o.antwoorden(self.kind)[0]["leerjaar"], "4")

    def geoefend(self):
        """Gemengd vraagt alleen wat het kind al eens oefende."""
        for v in (H.TAFELS, H.PLUSMIN):
            ses = self.o.start_sessie(self.kind, "reeks", v.id, "5")
            self.o.bewaar_antwoord(ses, self.kind, v.id, "5", "reeks", v.id + ":x", "x", "1", True)

    def test_in_gemengd_gaat_de_reeks_verder(self):
        self.geoefend()
        scherm, app = self.doe(*naar("wiskunde.hoofdrekenen.door_elkaar", "Enter", niveau=None), F5, ANDERS)
        weg, = self.inst().niet_geleerd
        st, = LP.open_reeksen(self.o, self.kind) or [None]
        self.assertIsNotNone(st)
        lp = LP.Lopend.laad(st)
        self.assertLess(lp.totaal, 10)
        self.assertEqual((len(lp.vragen), len(lp.kader["soorten"]), len(lp.kader["themas"]), lp.volledig), (lp.totaal,) * 3 + (False,))
        self.assertTrue(all(app.onderwerp_van(o, v).id != weg for o, v in lp.vragen))
        self.assertTrue(self.ergens(scherm, f"Vraag 1 van {lp.totaal}"))

    def test_gemengd_tot_er_niets_overblijft(self):
        """Alle onderwerpen van de reeks nog niet geleerd: dan stopt ze gewoon."""
        self.geoefend()
        scherm, _ = self.doe(*naar("wiskunde.hoofdrekenen.door_elkaar", "Enter", niveau=None), *[F5, ANDERS] * 2)
        self.assertEqual(len(self.inst().niet_geleerd), 2)
        self.assertEqual(LP.open_reeksen(self.o, self.kind), [])
        self.assertIn("wat wil je oefenen?", scherm.laatste)

    def test_het_vangnet_na_drie_fouten(self):
        fout = ["0", OK, "0", OK, OK]
        with mock.patch.object(H.TAFELS, "maak", gewone(H.TAFELS)):
            scherm, _ = self.doe(*naar(TAFELS, "Enter"), *fout * 3)
            self.assertIn("heb je dit al geleerd in de klas?", scherm.laatste)
            scherm, _ = self.doe(OK, OK, hm("▶ Verder"), *fout)      # daarna niet meer
            self.assertNotIn("heb je dit al geleerd", scherm.laatste)
        self.assertEqual(self.inst().niet_geleerd, {})

    def test_het_vangnet_nee(self):
        fout = ["0", OK, "0", OK, OK]
        with mock.patch.object(H.TAFELS, "maak", gewone(H.TAFELS)):
            self.doe(*naar(TAFELS, "Enter"), *fout * 3, ("klik_op", ("kies", 1)), ANDERS)
        self.assertEqual(list(self.inst().niet_geleerd), [TAFELS])
        self.assertEqual(LP.open_reeksen(self.o, self.kind), [])

    def test_de_knop_past_overal(self):
        """Op 120 breed staat de knop bij elk onderwerp, en Esc ook."""
        for x in CU.onderwerpen():
            if not x.opslag or not {"reeks", "vrij"} & set(x.modi) or x.id in ZONDER:
                continue
            with self.subTest(x.id):
                vorm = "Enter" if "reeks" in x.modi else "v"
                kies = [OK] if x.id in EERST_KIEZEN else []
                scherm, _ = self.speel([*naar(x.id, vorm), *kies], opslag=self.opslag(("Lien", "5")))
                balk = scherm.laatste.split("\n")[-1]
                self.assertIn("[F5] nog niet geleerd", balk)
                self.assertIn("[Esc]", balk)


def gewone(o):
    """Alleen gewone vragen (geen meerkeuze: die heeft maar één kans), zodat de toetsen altijd kloppen."""
    echt = o.maak
    return lambda *a, **k: next(v for v in (echt(*a, **k) for _ in range(500)) if v.model is None)


class TestLater(OuderBasis):
    """Na 4 weken vraagt het programma het zelf, en ouder/leraar doet het voor de hele klas."""

    def test_na_vier_weken_vraagt_het_programma(self):
        lang = klok.dag(klok.nu() - timedelta(days=30))
        o = self.opslag(("Lien", "5", {"niet_geleerd": {**dict.fromkeys(VAN_BREUKEN, lang), TAFELS: lang}}))
        inst = lambda: o.instellingen_van(o.kinderen()[0].id)
        scherm, _ = self.speel([OK, OK, " ", OK], opslag=o)
        self.assertTrue(self.ergens(scherm, "dit leerde je nog niet. Nu wel?"))
        self.assertEqual(len(inst().niet_geleerd), len(VAN_BREUKEN))   # Tafels (de eerste) doet weer mee
        scherm, _ = self.speel([OK, OK], opslag=o)                     # en niet meteen opnieuw
        self.assertFalse(self.ergens(scherm, "Nu wel?"))

    def test_voor_een_klas(self):
        o = self.opslag(("Lien", "5"), ("Noor", "5", {"niet_geleerd": {VERGELIJKEN: "2026-11-01"}}))
        o.zet_ouder_wachtwoord(wachtwoord.maak(WW))
        van = lambda: [o.instellingen_van(k.id).niet_geleerd for k in o.kinderen()]
        klas = [OK, ("klik_op", ("kies", 3)), *WW, OK, "3", ("klik_op", ("kies", 2))]
        self.speel([*klas, "3", "1", " ", OK], opslag=o)
        eerste = CU.te_leren()[0][1][0]
        self.assertEqual([sorted(x) for x in van()], [[eerste], sorted([eerste, VERGELIJKEN])])
        self.assertEqual(van()[1][VERGELIJKEN], "2026-11-01")
        self.speel([*klas, "4", "a", OK], opslag=o)
        self.assertEqual(van(), [{}, {}])
        scherm, _ = self.speel([*klas, "4"], opslag=o)
        self.assertTrue(self.ergens(scherm, "Bij geen enkel kind"))


if __name__ == "__main__":
    unittest.main()
