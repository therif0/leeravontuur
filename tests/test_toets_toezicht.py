"""De tijd en het toezicht bij een toets (E3, werk/toetsen.md). Elke rij van "De toets starten" en van "Toezicht" heeft hier een test."""

import curses
import json
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock

from leeravontuur import NAAM
from leeravontuur import __main__ as main
from leeravontuur.kern import klok, lopend, slot, wachtwoord
from leeravontuur.kern.onderwerp import ONDERWERPEN
from leeravontuur.kern.opslag import Opslag
from leeravontuur.kern.toetsen import afname as AF
from leeravontuur.kern.toetsen import matrijs as M
from leeravontuur.kern.toetsen import publicatie as PB
from leeravontuur.kern.toetsen import recept
from leeravontuur.kern.toetsen import toezicht as TZ
from leeravontuur.terminal import navigatie
from leeravontuur.terminal import curriculum as CU
from leeravontuur.terminal.app import App
from leeravontuur.terminal.nepscherm import NepScherm, ToetsenOp
from leeravontuur.terminal.scherm import ESC, MELDEN
from leeravontuur.terminal.schermen import reeksen as RS
from leeravontuur.terminal.schermen.toetsstart import ToetsStart

TAFELS = "wiskunde.hoofdrekenen.tafels"
VOLGENDE, F3, F9 = curses.KEY_NPAGE, curses.KEY_F3, curses.KEY_F9
WW = [*"geheim", "\n"]
NEGEN = datetime(2027, 1, 12, 9, 0).astimezone()
OPTELLEN = "wiskunde.breuken.optellen"


class Tijd:
    """Een klok die alleen verspringt als de test dat vraagt: het uur en de monotone klok samen."""

    def __init__(self, test, nu):
        self.mono = 1000.0
        for doel in (TZ, AF):
            p = mock.patch.object(doel.time, "monotonic", lambda: self.mono)
            p.start()
            test.addCleanup(p.stop)
        self.zet(nu)
        test.addCleanup(klok.zet, None)

    def zet(self, nu):
        self.nu = nu
        klok.zet(nu)

    def voorbij(self, seconden, uur=None):
        """uur = zoveel seconden verspringt het uur (anders evenveel)."""
        self.mono += seconden
        self.zet(self.nu + timedelta(seconds=seconden if uur is None else uur))


class Toezicht(unittest.TestCase):
    def setUp(self):
        self.opslag = Opslag()
        self.opslag.zet_ouder_wachtwoord(wachtwoord.maak("geheim", 1000))
        ouder = mock.patch.object(wachtwoord, "ITERATIES", 1000)
        ouder.start()
        self.addCleanup(ouder.stop)
        self.kind = self.opslag.nieuw_kind("Mila", "5")
        self.tijd = Tijd(self, NEGEN)

    def publiceer(self, limiet=35, van=None, tot=None, ww="", regels=((TAFELS, 4),)):
        m = M.Matrijs("Tafels hoofdstuk 4", "toets", "5", tuple(M.Regel(r, ((1, n),)) for r, n in regels), limiet)
        self.p = PB.Publicatie(recept.maak(m, 1), van and klok.iso(van), tot and klok.iso(tot), ww)
        self.p = PB.Publicatie(self.p.toets, self.p.van or "", self.p.tot or "", ww)
        PB.bewaar(self.opslag, self.p)
        return self.p

    def venster(self, **meer):
        return self.publiceer(van=NEGEN, tot=NEGEN + timedelta(minutes=15), **meer)

    def speel(self, toetsen):
        """Het kind opent de toets, tot de toetsen op zijn (= het venster gaat dicht). Een getal in een tuple ("na", s) laat zoveel
        seconden voorbijgaan vóór de volgende toets."""
        test = self

        class Scherm(NepScherm):
            def get_wch(self):
                while self.toetsen and isinstance(self.toetsen[0], tuple) and self.toetsen[0][0] == "na":
                    _, s, *uur = self.toetsen.pop(0)
                    test.tijd.voorbij(s, *uur)
                    raise curses.error
                return super().get_wch()
        self.s = Scherm(list(toetsen))
        self.app = App(self.s, self.opslag)
        self.app.activeer(self.kind)
        try:
            self.einde = ToetsStart(self.app, PB.laad(self.opslag, self.p.id)).open()
        except ToetsenOp:
            self.einde = "dicht"
        return self.afname

    @property
    def afname(self):
        return AF.Afname.laad(self.opslag, self.kind.id, self.p.toets)

    @property
    def beeld(self):
        return self.s.beelden[-1]

    def wat(self):
        return [(g["wat"], g.get("reden", "")) for g in self.afname.gebeurd]


class DeToetsStarten(Toezicht):
    def test_binnen_het_venster(self):
        self.venster()
        self.tijd.zet(NEGEN + timedelta(minutes=14))
        af = self.speel(["\n"])
        self.assertEqual((self.wat(), af.limiet), ([(AF.GESTART, "")], 35))   # wie om 9.14 u. start, krijgt zijn volle tijd
        self.assertIn("vraag 1 van 4", self.beeld)

    def test_het_startscherm(self):
        self.venster()
        self.speel([])
        for stuk in ("Tafels hoofdstuk 4", "Mila", "4 vragen · 35 minuten", "[Enter] beginnen"):
            self.assertIn(stuk, self.beeld)
        self.assertIn("█", self.beeld)   # het uur, groot

    def test_te_vroeg_klaarzetten(self):
        self.venster()
        self.tijd.zet(NEGEN - timedelta(minutes=3))
        af = self.speel(["\n", *WW, "1", "1"])
        self.assertIsNone(af)
        self.assertIn("nog 3:00", self.beeld)
        af = self.speel(["\n", *WW, "1", "1", ("na", 100), ("na", 81)])   # start vanzelf
        self.assertIn("vraag 1 van 4", self.beeld)
        self.assertEqual(self.wat(), [(AF.GESTART, "klas voorbereiden")])

    def test_te_vroeg_nu_starten(self):
        self.venster()
        self.tijd.zet(NEGEN - timedelta(minutes=3))
        af = self.speel(["\n", *WW, "4", "2"])
        self.assertEqual((self.wat(), af.limiet), ([(AF.GESTART, "technisch probleem")], 35))

    def test_te_vroeg_zonder_wachtwoord(self):
        self.venster()
        self.tijd.zet(NEGEN - timedelta(minutes=3))
        self.assertIsNone(self.speel(["\n", *"fout", "\n"]))
        self.assertIn("Niet juist", self.beeld)

    def test_te_laat_volle_tijd(self):
        self.venster()
        self.tijd.zet(NEGEN + timedelta(minutes=30))
        af = self.speel(["\n", *WW, "2", "1"])
        self.assertEqual((self.wat(), af.limiet), ([(AF.GESTART, "te laat")], 35))

    def test_te_laat_stoppen_samen_met_de_klas(self):
        """De laatste van de klas begon om 9.15 u. en stopt om 9.50 u."""
        self.venster()
        self.tijd.zet(NEGEN + timedelta(minutes=30))
        af = self.speel(["\n", *WW, "2", "2"])
        self.assertEqual(af.limiet, 20)

    def test_te_laat_en_de_klas_is_al_klaar(self):
        self.venster()
        self.tijd.zet(NEGEN + timedelta(hours=3))
        self.assertEqual(self.speel(["\n", *WW, "3"]).limiet, 35)

    def test_geen_venster(self):
        self.publiceer()
        self.assertIsNone(self.speel(["\n"]))
        self.assertIn("Wachtwoord van je ouder of leraar", self.beeld)
        self.assertEqual(self.speel(["\n", *WW]).gebeurd[0]["wat"], AF.GESTART)

    def test_een_andere_reden_typen(self):
        self.venster()
        self.tijd.zet(NEGEN + timedelta(hours=3))
        self.speel(["\n", *WW, "5", "\n", "5", *"bus, file", "\n"])   # leeg telt niet
        self.assertEqual(self.wat(), [(AF.GESTART, "bus, file")])

    def test_het_toetswachtwoord(self):
        self.publiceer(ww=wachtwoord.maak("toets-2027", 1000))
        self.assertTrue(self.speel(["\n", *"toets-2027", "\n"]))
        self.assertNotIn("toets-2027", self.opslag.algemeen(f"toets:{self.p.id}"))

    def test_het_uur_komt_terwijl_het_kind_wacht(self):
        self.venster()
        self.tijd.zet(NEGEN - timedelta(seconds=5))
        self.speel([("na", 6), "\n"])
        self.assertIn("vraag 1 van 4", self.beeld)

    def test_een_halve_publicatie(self):
        self.venster()
        self.opslag.zet_algemeen(f"toets:{self.p.id}", json.dumps({"van": "gisteren"}))
        self.assertIsNone(PB.laad(self.opslag, self.p.id))


class DeTijd(Toezicht):
    def setUp(self):
        super().setUp()
        self.venster()

    def test_in_minuten(self):
        self.speel(["\n"])
        self.assertIn("nog 35 min", self.beeld)
        self.speel([*self.weer(), *[("na", 20)] * 10])
        self.assertIn("nog 32 min", self.beeld)

    def weer(self):
        """De knoppen om na een onderbreking verder te gaan."""
        return ["\n", *WW, "4", "1"]

    def test_het_uur_verzetten_geeft_geen_tijd(self):
        af = self.speel(["\n", ("na", 20, -3600), ("na", 20, 7200)])
        self.assertEqual(af.gebruikt, 40)

    def test_een_melding_bij_5_minuten(self):
        self.speel(["\n", *[("na", 29)] * 61])
        self.assertNotIn("nog 5 minuten", self.beeld)
        self.speel([*self.weer(), *[("na", 29)] * 2])
        self.assertIn("nog 5 minuten: werk rustig verder", self.beeld)
        self.speel([*self.weer(), *[("na", 29)] * 2])
        self.assertNotIn("nog 5 minuten", self.beeld)

    def test_de_tijd_verbergen(self):
        af = self.speel(["\n", F3])
        self.assertNotIn(" min", self.beeld)
        self.assertIn("[F3] tijd tonen", self.beeld)
        self.assertEqual(self.wat(), [(AF.GESTART, "")])
        self.assertFalse(af.toon_tijd)
        self.speel([*self.weer(), F3])
        self.assertIn("nog 35 min", self.beeld)

    def test_de_tijd_is_om(self):
        """Wat getypt is, telt, ook zonder Enter. De rest is niet gemaakt."""
        af = self.speel(["\n", "1", "\n", "2", "3", *[("na", 29)] * 80, "\n"])
        self.assertEqual((self.einde, af.staat), (True, AF.INGELEVERD))
        self.assertEqual(self.wat()[-1][0], AF.TIJD_OP)
        self.assertEqual([af.staten[n].antwoord and af.staten[n].antwoord["gegeven"] for n in af.nummers], ["1", "23", None, None])
        self.assertIn("De tijd is om", self.beeld)

    def test_ook_in_het_overzicht_en_in_het_kader(self):
        for voor in ([VOLGENDE] * 4, [ESC]):
            with self.subTest(voor=voor):
                self.setUp()
                af = self.speel(["\n", *voor, *[("na", 29)] * 80, "\n"])
                self.assertEqual((self.einde, af.staat), (True, AF.INGELEVERD))

    def test_zonder_limiet(self):
        self.venster(limiet=None)
        af = self.speel(["\n", *[("na", 29)] * 90])
        self.assertEqual((af.staat, af.gebruikt), (AF.BEZIG, 90 * 29))
        self.assertNotIn(" min", self.beeld)
        self.assertNotIn("[F3]", self.beeld)


class HetToezicht(Toezicht):
    def setUp(self):
        super().setUp()
        self.venster()

    def test_pauze(self):
        af = self.speel(["\n", ("na", 10), F9, ("na", 8), *WW, "1", *[("na", 25)] * 4])
        self.assertIn("Pauze: 1:40", self.beeld)
        self.assertNotIn("vraag 1 van 4", self.beeld)
        self.assertEqual(af.gebruikt, 10)   # vanaf F9, dus ook zonder het typen van het wachtwoord
        self.assertEqual(self.wat()[-1], (AF.PAUZE, "toilet"))

    def test_verder_na_de_pauze_met_het_wachtwoord(self):
        af = self.speel(["\n", "7", ("na", 10), F9, *WW, "2", ("na", 25), "\n", *"fout", "\n", ESC, "\n", *WW, ("na", 5)])
        self.assertIn("vraag 1 van 4", self.beeld)
        self.assertEqual((af.gebruikt, af.gebeurd[-1]["wat"], af.gebeurd[-1]["duur"]), (15, AF.VERDER, 25))
        self.assertEqual(af.staten[af.nummers[0]].tijd, 15)

    def test_f9_zonder_wachtwoord_is_geen_pauze(self):
        af = self.speel(["\n", ("na", 10), F9, ("na", 20), ESC, ("na", 1)])
        self.assertEqual((af.gebruikt, self.wat()), (31, [(AF.GESTART, "")]))
        self.assertNotIn("F9", "".join(self.s.beelden))

    def test_stoppen(self):
        self.speel(["\n", ESC])
        self.assertIn("Als je stopt, kan alleen je ouder of leraar je weer laten beginnen.", self.beeld)
        self.speel(["\n", *WW, "4", "1", ESC, "\n"])   # Verder werken staat klaar
        self.assertIn("vraag 1 van 4", self.beeld)
        self.assertEqual(self.einde, "dicht")
        self.speel(["\n", *WW, "4", "1", ESC, curses.KEY_LEFT, "\n"])
        self.assertFalse(self.einde)
        self.assertEqual(self.wat()[-1][0], AF.GESTOPT)

    def test_het_venster_gaat_dicht(self):
        """Tijd eruit = het laatste teken van leven, hoogstens 5 seconden ernaast."""
        with mock.patch.object(TZ.Toetsklok, "bewaar", lambda self: None):   # zoals bij een stroompanne: niets op het einde
            self.speel(["\n", *[("na", 3)] * 9])
        uit = self.tijd.nu
        self.tijd.voorbij(600)
        self.speel(["\n", *WW, "4", "1"])
        weg = next(g for g in self.afname.gebeurd if g["wat"] == AF.WEG)
        self.assertLessEqual((uit - datetime.fromisoformat(weg["uur"])).total_seconds(), 5)
        self.assertEqual(self.wat()[-1], (AF.HERVAT, "technisch probleem"))
        self.assertLessEqual(27 - self.afname.gebruikt, 5)

    def test_hervatten_bij_dezelfde_vraag(self):
        self.speel(["\n", "7", "\n", VOLGENDE, "4"])
        self.assertIsNotNone(self.speel(["\n"]))
        self.assertIn("Wachtwoord van je ouder of leraar", self.beeld)
        af = self.speel(["\n", *WW, "4", "1"])
        self.assertIn("vraag 3 van 4", self.beeld)
        self.assertEqual((af.nu, af.standen()[:2]), (2, [AF.INGEVULD, AF.OVERGESLAGEN]))

    def test_de_toetstijd_staat_stil_tijdens_een_onderbreking(self):
        self.speel(["\n", ("na", 25)])
        self.tijd.voorbij(5000)
        self.assertEqual(self.speel(["\n", *WW, "4", "1", ("na", 25)]).gebruikt, 50)

    def test_een_computer_die_sliep(self):
        af = self.speel(["\n", ("na", 10), ("na", 1200), ("na", 10)])
        self.assertEqual((af.gebruikt, af.gebeurd[-1]["wat"], af.gebeurd[-1]["duur"]), (20, AF.SLIEP, 1200))

    def test_afsluiten_door_de_leraar(self):
        self.speel(["\n", "7", "\n"])
        af = self.speel(["\n", *WW, "3", "2", "\n"])
        self.assertEqual((af.staat, self.wat()[-1]), (AF.INGELEVERD, (AF.AFGESLOTEN, "ziek geweest")))
        self.assertEqual([w for w, _ in self.wat()], [AF.GESTART, AF.AFGESLOTEN] if AF.WEG not in dict(self.wat())
                         else [AF.GESTART, AF.WEG, AF.AFGESLOTEN])
        self.speel(["\n"])
        self.assertIn("al ingeleverd", self.beeld)

    def test_f12_is_geen_gratis_pauze(self):
        af = self.speel(["\n", MELDEN, ("na", 20), ESC, ("na", 1)])
        self.assertEqual(af.gebruikt, 21)
        self.assertEqual(af.staten[af.nummers[0]].tijd, 21)

    def test_f12_toont_geen_oplossing(self):
        self.speel(["\n", MELDEN, "4"])
        self.assertIn("Er klopt iets niet. Wil je er iets bij schrijven?", "".join(self.s.beelden))
        self.assertNotIn("programma rekent", "".join(self.s.beelden))

    def test_geen_2de_venster(self):
        with tempfile.TemporaryDirectory() as map_:
            map_ = Path(map_)
            slot.neem(map_)
            slot.zet_toets(True, map_)
            self.assertTrue((map_ / slot.BESTAND).read_text().endswith(slot.TOETS))   # een 2de programma: tests/test_scherpe_grenzen.py
            slot.zet_toets(False, map_)
            self.assertFalse((map_ / slot.BESTAND).read_text().endswith(slot.TOETS))
            slot.geef_vrij(map_)

    def test_een_2de_venster_wordt_geweigerd(self):
        with mock.patch.object(slot, "neem", return_value=False), mock.patch.object(slot, "met_toets", return_value=True), \
                mock.patch("builtins.print") as zegt:
            self.assertFalse(main.alleen_open())
        self.assertIn("Er loopt een toets", str(zegt.call_args_list))

    def test_onleesbaar_is_geen_crash_en_geen_nieuwe_toets(self):
        self.speel(["\n", "7", "\n"])
        sleutel = f"afname:{self.kind.id}:{self.p.id}:1"
        self.opslag.zet_algemeen(sleutel, "{")
        self.app.activeer(self.kind)
        self.s.toetsen = ["\n"]
        self.assertFalse(ToetsStart(self.app, self.p).open())
        self.assertEqual(self.opslag.algemeen(sleutel), "{")


class ZolangDeToetsNietAfIs(Toezicht):
    def setUp(self):
        super().setUp()
        self.venster(regels=((TAFELS, 1), (OPTELLEN, 1)))
        self.speel(["\n"])
        self.menu = CU.van_opslag(OPTELLEN)[0]
        self.ander = CU.zoek("wiskunde.breuken.vereenvoudigen")

    def app_nu(self):
        app = App(NepScherm([]), self.opslag)
        app.activeer(self.kind)
        return app

    def scherm(self, doe):
        app = self.app_nu()
        try:
            doe(app)
        except ToetsenOp:
            pass
        return app.s.win.beelden[-1]

    def test_de_onderwerpen_zijn_dicht(self):
        beeld = self.scherm(lambda app: navigatie.start(app, self.menu, "Enter", [NAAM, self.menu.label]))
        self.assertIn("Je toets is nog niet klaar.", beeld)
        beeld = self.scherm(lambda app: navigatie.start(app, self.menu, CU.SPIEK_TOETS, [NAAM, self.menu.label]))
        self.assertIn("Vraag je ouder of leraar om verder te doen.", beeld)

    def test_leerstof_is_dicht(self):
        beeld = self.scherm(lambda app: app.leerstof())
        self.assertIn("Je toets is nog niet klaar.", beeld)

    def test_het_programma_vraagt_ze_niet(self):
        app = self.app_nu()
        self.assertIn(OPTELLEN, app.niet_geleerd())
        self.assertNotIn(OPTELLEN, [i for *_, ids in app.geleerd() for i in ids])

    def test_een_ander_onderwerp_blijft_open(self):
        beeld = self.scherm(lambda app: navigatie.start(app, self.ander, "Enter", [NAAM, self.ander.label]))
        self.assertNotIn("Je toets", beeld)

    def test_na_7_dagen_vanzelf_open(self):
        app = self.app_nu()
        self.tijd.zet(self.tijd.nu + timedelta(days=6, hours=23))
        self.assertTrue(app.toets_dicht())
        self.tijd.zet(self.tijd.nu + timedelta(hours=2))
        self.assertFalse(app.toets_dicht())
        self.assertEqual(self.afname.staat, AF.BEZIG)   # de toets zelf blijft onderbroken

    def test_een_klok_die_voorliep_houdt_niets_dicht(self):
        nu = klok.nu()
        for dagen, dicht in ((-400, False), (-6, True), (0, True), (2, False), (400, False)):
            with self.subTest(dagen=dagen):
                for sleutel, tekst in self.opslag.algemeen_met(f"{AF.AFNAME}:{self.kind.id}:"):
                    self.opslag.zet_algemeen(sleutel, json.dumps({**json.loads(tekst), "leven": (nu + timedelta(days=dagen)).isoformat()}))
                self.assertEqual(bool(TZ.onderbroken(self.opslag, self.kind.id, nu)), dicht)

    def test_open_na_het_inleveren(self):
        self.speel(["\n", *WW, "4", "2", "\n"])
        app = self.app_nu()
        self.assertFalse(app.toets_dicht())

    def test_een_reeks_met_dat_onderwerp_wacht(self):
        for oid in (OPTELLEN, self.ander.opslag[0]):
            o = ONDERWERPEN[oid]
            lopend.Lopend.nieuw(self.opslag, self.kind.id, oid, "reeks", [(o, M.maak(M.Regel(oid), "5", M.NORMAAL, 1))], {})
        app = self.app_nu()
        self.assertEqual([st.naam for st in RS.open_van(app)], [self.ander.opslag[0]])

    def test_vreemde_gegevens_houden_niets_dicht(self):
        self.opslag.zet_algemeen(f"afname:{self.kind.id}:K7M4P:1", json.dumps({"staat": "bezig", "leven": 5}))
        self.opslag.zet_algemeen(f"afname:{self.kind.id}:K7M4Q:1", "{")
        self.assertEqual(len(TZ.onderbroken(self.opslag, self.kind.id)), 2)


if __name__ == "__main__":
    unittest.main()
