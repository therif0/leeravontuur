"""Het verslag van een toets (E5, werk/toetsen.md): kern/toetsen/resultaat.py en verslag.py, en de schermen voor leraar en kind.

"Klaar als": de leraar vindt elke pauze en reden terug (HetVerslag.test_elke_pauze_en_reden)."""

import csv
import curses
import json
import os
import random
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock

from leeravontuur.kern import catalogus, klok, onboarding, rapporten, wachtwoord
from leeravontuur.kern import punten as P
from leeravontuur.kern.opslag import Opslag
from leeravontuur.kern.toetsen import afname as AF
from leeravontuur.kern.toetsen import matrijs as M
from leeravontuur.kern.toetsen import publicatie as PB
from leeravontuur.kern.toetsen import recept
from leeravontuur.kern.toetsen import resultaat as RS
from leeravontuur.kern.toetsen import verslag as VS
from leeravontuur.terminal.app import App
from leeravontuur.terminal.nepscherm import NepScherm, ToetsenOp
from leeravontuur.terminal.resultaatoefenaar import ResultaatOefenaar
from leeravontuur.terminal.scherm import ESC
from tests.test_toets_afname import OPTELLEN, SOORTEN, TAFELS, toets_van
from tests.test_toets_bouwer import ENTER, VOLGENDE, typ

KEER = int(os.environ.get("LEERAVONTUUR_AAP_RONDES", "1"))
DAG = datetime(2027, 1, 12, 9, 0).astimezone()


class Basis(unittest.TestCase):
    def setUp(self):
        documenten = tempfile.TemporaryDirectory()      # een test schrijft nooit in de echte Documenten
        self.addCleanup(documenten.cleanup)
        omgeving = mock.patch.dict(os.environ, LEERAVONTUUR_DOCUMENTEN=documenten.name)
        omgeving.start()
        self.addCleanup(omgeving.stop)
        self.opslag = Opslag()
        self.addCleanup(self.opslag.sluit)
        self.addCleanup(klok.zet, None)
        klok.zet(DAG)
        self.mila = self.opslag.nieuw_kind("Mila", "5")
        onboarding.klaar(self.opslag)
        self.opslag.zet_ouder_wachtwoord(wachtwoord.maak("geheim"))

    def publiceer(self, *regels, **velden):
        t = toets_van(*(regels or (M.Regel(TAFELS, ((1, 4),)), M.Regel(OPTELLEN, ((1, 6),), punten=2))))
        p = PB.Publicatie(t, gemaakt=klok.iso(), **velden)
        PB.bewaar(self.opslag, p)
        return p

    def later(self, **tijd):
        klok.zet(klok.nu() + timedelta(**tijd))

    def maak(self, p, kind=None, fout=(), leeg=(), poging=1, diagnose=None, klaar=True):
        """Het kind vult elke vraag juist in, behalve deze vaste nummers."""
        af = AF.Afname.nieuw(self.opslag, (kind or self.mila).id, p.toets, poging=poging, limiet=35)
        for plaats, nummer in enumerate(af.nummers):
            af.ga(plaats)
            af.vraag_getoond()
            _, v, _ = af.vraag(plaats)
            if nummer not in leeg:
                af.antwoord("999" if nummer in fout else v.verwacht, nummer not in fout, diagnose if nummer in fout else None,
                            {"klad": ["3 + 4 = 7"]} if nummer in fout else None)
            else:
                af.sluit_vraag()
        if klaar:
            self.later(minutes=20)
            af.lever_in()
        return RS.Resultaat(self.opslag, af)


class HetResultaat(Basis):
    def test_de_score_en_het_woord(self):
        """4 vragen van 1 punt en 6 van 2: het woord per onderwerp volgt de 80 %."""
        r = self.maak(self.publiceer(), fout=(5, 6), leeg=(7,))
        self.assertEqual((r.score, VS.score(r)), ((10, 16), "10 op 16"))
        tafels, breuken = r.groepen
        self.assertEqual((tafels.woord, tafels.zekerheid), (RS.WEINIG, M.GEEN))
        self.assertEqual((breuken.gehaald, breuken.meest, breuken.woord, breuken.zekerheid), (6, 12, RS.NOG_OEFENEN, M.AANWIJZING))
        self.assertEqual([RS.woord(n, 10, M.OORDEEL) for n in (10, 8, 7, 6, 5)],
                         [RS.ZIT_GOED, RS.ZIT_GOED, RS.BIJNA, RS.BIJNA, RS.NOG_OEFENEN])

    def test_verbeteren_blijft_ernaast_staan(self):
        r = self.maak(self.publiceer(), fout=(5, 6))
        r.verbeter(5, RS.GOED, "het antwoord is ook juist")
        r.verbeter(6, RS.HALF, "de werkwijze is juist")
        r = RS.laad(self.opslag, self.mila.id, r.toets)
        self.assertEqual((r.score, r.afname.staten[5].antwoord["goed"]), ((15, 16), False))
        tekst = "\n".join(t for t, _ in VS.regels(r))
        for stuk in ("alsnog goed: het antwoord is ook juist", "half goed: de werkwijze is juist", "999"):
            self.assertIn(stuk, tekst)
        r.verbeter(5, "", "")
        self.assertEqual(RS.laad(self.opslag, self.mila.id, r.toets).score, (13, 16))

    def test_tot_het_vrijgeven_weet_niemand_iets(self):
        r = self.maak(self.publiceer(), fout=(5,))
        r.verbeter(5, RS.HALF, "x")
        self.assertEqual((self.opslag.antwoorden(self.mila.id), self.opslag.herhaalbak(self.mila.id)), ([], []))
        self.assertEqual(RS.nieuw_voor(self.opslag, self.mila.id), [])

    def test_vrijgeven(self):
        """De antwoorden komen erbij zoals de leraar ze verbeterde, met de dag van de toets. Leeg komt er niet bij, half is niet juist."""
        r = self.maak(self.publiceer(), fout=(2, 5, 6), leeg=(7,), diagnose="tellers_noemers")
        r.verbeter(2, RS.GOED, "x")
        r.verbeter(5, RS.HALF, "x")
        self.later(days=3)
        r.geef_vrij()
        rijen = {a["sleutel"]: a for a in self.opslag.antwoorden(self.mila.id)}
        sleutels = {n: v.sleutel for n, (_, v) in r.toets.vragen}
        self.assertEqual(len(rijen), 9)
        self.assertEqual({a["dag"] for a in rijen.values()}, {"2027-01-12"})
        self.assertEqual({a["modus"] for a in rijen.values()}, {"toets"})
        self.assertEqual([rijen[sleutels[n]]["juist"] for n in (1, 2, 5, 6)], [1, 1, 0, 0])
        self.assertEqual([rijen[sleutels[n]]["diagnose"] for n in (2, 5, 6)], [None, None, "tellers_noemers"])
        self.assertNotIn(sleutels[7], rijen)
        ses, = self.opslag.sessies(self.mila.id)
        self.assertEqual((ses["start"][:10], ses["einde"][:10]), ("2027-01-12", "2027-01-12"))
        self.assertTrue(self.opslag.herhaalbak(self.mila.id))
        self.assertEqual({i["vaardigheid"] for i in self.opslag.herhaalbak(self.mila.id)}, {OPTELLEN})

    def test_wat_niet_juist_was_komt_in_de_herhaalbak(self):
        """Elk apart: fout, half en leeg. Wat juist was, of door de leraar juist gerekend, komt er niet in."""
        for hoe, opties in (("fout", {"fout": (6,)}), ("half", {"fout": (6,)}), ("leeg", {"leeg": (6,)}), ("juist", {}), ("verbeterd", {"fout": (6,)})):
            with self.subTest(hoe=hoe):
                kind = self.opslag.nieuw_kind(f"Kind {hoe}", "5")
                r = self.maak(self.publiceer(), kind=kind, **opties)
                if hoe in ("half", "verbeterd"):
                    r.verbeter(6, RS.HALF if hoe == "half" else RS.GOED, "x")
                r.geef_vrij()
                v = dict((n, v) for n, (_, v) in r.toets.vragen)[6]
                verwacht = [] if hoe in ("juist", "verbeterd") else [(OPTELLEN, catalogus.ONDERWERPEN[OPTELLEN].onderwerp(v))]
                self.assertEqual([(i["vaardigheid"], i["onderwerp"]) for i in self.opslag.herhaalbak(kind.id)], verwacht)

    def test_daarna_in_het_gewone_rapport(self):
        """Een vrijgegeven toets staat in het rapport van die dag, met haar eigen manier van oefenen."""
        self.maak(self.publiceer(), fout=(5,)).geef_vrij()
        dag = DAG.date()
        r = rapporten.maak_rapport(self.opslag, self.mila, rapporten.Periode(dag, dag, "vandaag"))
        self.assertIn("toets 6", "\n".join(t for t, _ in rapporten.regels(r)))

    def test_vrijgeven_kan_maar_een_keer(self):
        r = self.maak(self.publiceer(), fout=(5,))
        r.geef_vrij()
        r.geef_vrij()
        RS.laad(self.opslag, self.mila.id, r.toets).geef_vrij()
        self.assertEqual((len(self.opslag.antwoorden(self.mila.id)), len(self.opslag.sessies(self.mila.id))), (10, 1))
        with self.assertRaises(ValueError):
            r.verbeter(5, RS.GOED, "x")

    def test_alles_of_niets(self):
        """Valt de computer uit tijdens het vrijgeven, dan is er niets vrijgegeven en staat er niets half."""
        r = self.maak(self.publiceer(), fout=(5,))
        with mock.patch.object(r, "bewaar", side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            r.geef_vrij()
        self.assertEqual(self.opslag.antwoorden(self.mila.id), [])
        r = RS.laad(self.opslag, self.mila.id, r.toets)
        r.geef_vrij()
        self.assertEqual(len(self.opslag.antwoorden(self.mila.id)), 10)

    def test_niet_vrijgeven_voor_het_inleveren(self):
        r = self.maak(self.publiceer(), klaar=False)
        r.geef_vrij()
        self.assertEqual((r.vrijgegeven, self.opslag.antwoorden(self.mila.id)), ("", []))

    def test_elke_soort_vraag_kan_vrijgegeven_worden(self):
        for sleutel, (stuk, regel, jaar) in SOORTEN.items():
            with self.subTest(sleutel):
                t = recept.Toets(M.Matrijs(f"Proef {sleutel}", "toets", jaar, (M.replace(regel, aantal=((1, 1),)),)), (stuk,))
                r = self.maak(PB.Publicatie(t), fout=(1,))
                voor = len(self.opslag.antwoorden(self.mila.id))
                r.geef_vrij()
                self.assertEqual(len(self.opslag.antwoorden(self.mila.id)), voor + 1)

    def test_punten_voor_het_inleveren(self):
        """Eén keer per toets, nooit voor de score, en alleen als minstens de helft ingevuld is."""
        p = self.publiceer()
        self.maak(p, leeg=range(1, 7))
        self.assertEqual(self.opslag.punten_saldo(self.mila.id), 0)
        self.maak(p, fout=range(1, 6), leeg=range(6, 11), poging=2)
        self.assertEqual(self.opslag.punten_saldo(self.mila.id), P.BONUS_TOETS)
        self.maak(p, poging=3)
        self.assertEqual(self.opslag.punten_saldo(self.mila.id), P.BONUS_TOETS)

    def test_een_kind_wissen_wist_ook_zijn_resultaat(self):
        r = self.maak(self.publiceer(), fout=(5,))
        r.verbeter(5, RS.GOED, "x")
        self.opslag.verwijder_kind(self.mila.id)
        self.assertEqual([k for k, _ in self.opslag.algemeen_met("") if self.mila.id in k], [])

    def test_een_examen_oordeelt_per_domein(self):
        regels = (M.Regel(TAFELS, ((1, 4),), domein="Rekenen"), M.Regel(OPTELLEN, ((1, 6),), domein="Breuken"),
                  M.Regel("wiskunde.getallen.plaatswaarde", ((1, 6),), domein="Rekenen"))
        r = self.maak(PB.Publicatie(recept.maak(M.Matrijs("E", "examen", "5", regels, delen=2), 1)))
        self.assertEqual([(g.naam, g.aantal, g.woord) for g in r.groepen], [("Rekenen", 10, RS.ZIT_GOED), ("Breuken", 6, RS.ZIT_GOED)])


class HetVerslag(Basis):
    def test_elke_pauze_en_reden(self):
        """Elke pauze, onderbreking en reden staat in het verslag, met uur en duur; samen staan ze bovenaan."""
        af = AF.Afname.nieuw(self.opslag, self.mila.id, self.publiceer().toets, limiet=44, reden="klas voorbereiden")
        gebeurt = [(17, lambda: af.meld(AF.PAUZE, "toilet")), (4, lambda: af.meld(AF.VERDER, duur=240)),
                   (9, lambda: af.meld(AF.GESTOPT)), (3, lambda: af.hervat("per ongeluk op het kruisje")),
                   (2, lambda: af.sliep(90)), (1, lambda: af.leeft(0, meteen=True)), (6, lambda: af.hervat("technisch probleem")),
                   (5, lambda: af.lever_in())]
        for minuten, doe in gebeurt:
            self.later(minutes=minuten)
            doe()
        tekst = "\n".join(t for t, _ in VS.regels(RS.Resultaat(self.opslag, af)))
        kop = tekst.split("WAT ER GEBEURDE")[0]
        self.assertIn("! 2 onderbrekingen, 9 min · 1 pauze, 4 min · 1 keer sliep de computer, 2 min", kop)
        self.assertIn("Tijd voor dit kind: 44 min, in plaats van zonder limiet", kop)
        for stuk in ('9.00  gestart', '"klas voorbereiden"', "9.17  pauze · 9.21 verder", '4 min            "toilet"', "9.30  gestopt · 9.33 hervat",
                     '"per ongeluk op het kruisje"', "9.36  venster gesloten · 9.42 hervat", '"technisch probleem"', "de computer sliep",
                     "9.47  ingeleverd", "leeg gebleven: vraag 1, 2"):
            self.assertIn(stuk, tekst)

    def test_inleveren_is_geen_onderbreking(self):
        """Het laatste teken van leven is een paar seconden oud als het kind inlevert: dat is geen venster dat dichtging."""
        r = self.maak(self.publiceer(), klaar=False)
        self.later(seconds=3)
        r.afname.lever_in()
        self.assertEqual((r.stops, [g["wat"] for g in r.afname.gebeurd]), ([], [AF.GESTART, AF.INGELEVERD_ZELF]))

    def test_een_pauze_die_nog_loopt(self):
        r = self.maak(self.publiceer(), klaar=False)
        r.afname.meld(AF.PAUZE, "toilet")
        self.assertEqual([(s.wat, s.seconden) for s in r.stops], [(AF.PAUZE, None)])
        self.assertIn("(nog niet verder)", "\n".join(t for t, _ in VS.regels(r)))

    def test_op_een_andere_dag_verder(self):
        r = self.maak(self.publiceer(), klaar=False)
        r.afname.meld(AF.GESTOPT)
        self.later(days=1)
        r.afname.hervat("ziek geweest")
        r.afname.lever_in()
        self.assertIn("9.00  gestopt · 13/1 9.00 hervat", "\n".join(t for t, _ in VS.regels(r)))

    def test_de_vragen(self):
        r = self.maak(self.publiceer(), fout=(5,), leeg=(2,))
        af = r.afname
        af.staten[5].vorige.append({"gegeven": "12", "goed": False})
        tekst = "\n".join(t for t, _ in VS.regels(r))
        juist = dict(r.toets.vragen)[5][1].verwacht
        self.assertIn(f"999  (juist: {juist})", tekst)
        self.assertIn("veranderd, eerst 12", tekst)
        self.assertIn("geen antwoord", tekst)
        self.assertIn("ID " + r.toets.id, tekst)
        self.assertIn("  3 + 4 = 7", [t for t, _ in VS.bij_antwoord(r.regels[4])])

    def test_de_klas(self):
        p = self.publiceer()
        self.assertEqual(VS.klas([]), [("Er heeft nog niemand ingeleverd.", "dim")])
        for naam, fout in (("Tom", (5,)), ("Aya", (5, 6)), ("Jef", ())):
            self.maak(p, self.opslag.nieuw_kind(naam, "5"), fout)
        self.maak(p, klaar=False)
        alle, _ = RS.van_toets(self.opslag, p.toets)
        self.assertEqual([r.kind.naam for r in alle], ["Aya", "Jef", "Mila", "Tom"])
        eerste = RS.per_vraag(alle)[0]
        self.assertEqual((eerste.nummer, eerste.fout, eerste.aantal, eerste.antwoorden), (5, 2, 3, [("999", 2)]))
        tekst = "\n".join(t for t, _ in VS.klas(alle))
        self.assertIn("3 kinderen klaar  ·  gemiddeld 14 op 16", tekst)
        self.assertIn("2 van 3 niet juist  ·  vraag 5", tekst)
        tom = next(r for r in alle if r.kind.naam == "Tom")
        self.assertEqual([r.kind.naam for r in RS.met_hetzelfde(alle, tom, 5)], ["Aya"])

    def test_het_kind_ziet_geen_oordeel_over_te_weinig_vragen(self):
        tekst = "\n".join(t for t, _ in VS.kind_regels(self.maak(self.publiceer(), fout=(5,))))
        self.assertIn("14 op 16", tekst)
        self.assertNotIn(RS.WEINIG, tekst)
        self.assertIn("1 vraag was nog niet juist", tekst)

    def test_exporteren(self):
        p = self.publiceer()
        r = self.maak(p, fout=(5,), leeg=(2,))
        tom = self.maak(p, self.opslag.nieuw_kind("Tom", "5"))
        with tempfile.TemporaryDirectory() as map_:
            txt, tabel, alles = VS.exporteer([r, tom], Path(map_) / "nieuw", "Breuken: 1/2 & meer")
            self.assertIn("2 kinderen klaar", txt.read_text(encoding="utf-8"))
            with open(tabel, encoding="utf-8-sig", newline="") as f:
                rijen = list(csv.DictReader(f, delimiter=";"))
            self.assertEqual((len(rijen), rijen[4]["antwoord"], rijen[4]["resultaat"], rijen[1]["resultaat"]), (20, "999", "fout", "leeg"))
            data = json.loads(alles.read_text(encoding="utf-8"))
            self.assertEqual([(d["kind"], len(d["vragen"])) for d in data], [("Mila", 10), ("Tom", 10)])
            een, *_ = VS.exporteer([r], map_, "Breuken")
            self.assertIn("Mila", een.name)


class Schermen(Basis):
    def app(self, toetsen, kind=None):
        self.scherm = NepScherm(toetsen)
        app = App(self.scherm, self.opslag)
        app.oeps = self.fout
        if kind:
            app.activeer(kind)
        return app

    def fout(self, e):
        raise e

    def speel(self, toetsen, id_=""):
        try:
            self.app(toetsen).start(toets=id_)
        except ToetsenOp:
            pass
        return self.scherm.beelden

    NAAR = [ord("2"), *typ("geheim"), ENTER, ord("4")]     # Voor ouder of leraar › Resultaten

    def test_verbeteren_en_vrijgeven(self):
        """De leraar rekent een antwoord alsnog goed, ook bij wie hetzelfde typte, en geeft iedereen vrij."""
        p = self.publiceer()
        tom = self.opslag.nieuw_kind("Tom", "5")
        self.maak(p, fout=(5, 6))
        self.maak(p, tom, fout=(5,))
        beelden = self.speel([*self.NAAR, ord("1"), ord("1"), ord("1"), ENTER, *[VOLGENDE] * 4, ord("g"), ord("1"), ord("1"),
                              VOLGENDE, ord("h"), ord("1"), ESC, ESC, ESC, ord("3"), curses.KEY_LEFT, ENTER])
        self.assertTrue(any("1 ander kind typte hetzelfde" in b for b in beelden))
        self.assertTrue(any("alsnog goed, bij 2 kinderen" in b for b in beelden))
        mila, van_tom = RS.van_toets(self.opslag, p.toets)[0]
        self.assertEqual((mila.score, van_tom.score), ((15, 16), (16, 16)))
        self.assertTrue(mila.vrijgegeven and van_tom.vrijgegeven)
        self.assertIn("Alles is al vrijgegeven", self.speel([*self.NAAR, ord("1"), ord("3")])[-1])

    def test_terug_zoals_het_was(self):
        p = self.publiceer()
        self.maak(p, fout=(1,))
        self.speel([*self.NAAR, ord("1"), ord("1"), ord("1"), ENTER, ord("g"), ord("1"), ord("t"), ESC])
        r, = RS.van_toets(self.opslag, p.toets)[0]
        self.assertEqual(r.verbeterd, {})

    def test_langs_rapporten(self):
        p = self.publiceer()
        self.maak(p, fout=(5,))
        app = self.app([ENTER, *typ("geheim"), ENTER, ord("1"), ord("2"), ord("1"), ord("1"), ord("1")])
        with self.assertRaises(ToetsenOp):
            app.start(ouder=True)
        self.assertIn("14 op 16", self.scherm.beelden[-1])

    def test_het_kind_na_het_vrijgeven(self):
        """Voor het vrijgeven niets; daarna één keer bij de start, en altijd met het ID. Bespreken toont alleen wat niet juist was."""
        p = self.publiceer()
        r = self.maak(p, fout=(5, 6))
        self.assertIn("als je ouder of leraar alles nagekeken heeft", self.speel([ord("1")], id_=p.id)[-1])
        r.geef_vrij()
        app = self.app([ENTER, VOLGENDE, VOLGENDE], self.mila)
        from leeravontuur.terminal.schermen.toetsverslag import nieuwe_resultaten
        nieuwe_resultaten(app)
        beelden = self.scherm.beelden
        self.assertIn("12 op 16", beelden[0])
        self.assertIn("vraag 1 van 2", beelden[1])
        self.assertIn("Jij typte: 999", beelden[1])
        self.assertNotIn("alsnog goed", beelden[1])
        self.assertEqual(RS.nieuw_voor(self.opslag, self.mila.id), [])
        self.assertIn("12 op 16", self.speel([ord("1")], id_=p.id)[-1])

    def test_meteen_zijn_resultaat(self):
        """De leraar koos: meteen na het inleveren."""
        p = self.publiceer(TAFELS, meteen=True)
        self.speel([ord("1"), ENTER, *typ("geheim"), ENTER, *typ("1"), ENTER, *typ("1"), ENTER, *typ("1"), ENTER, *typ("1"), ENTER, ord("2"), ENTER], id_=p.id)
        self.assertIn("op 4", self.scherm.beelden[-1])
        self.assertIn(f"+{P.BONUS_TOETS} punten", self.scherm.beelden[-2])
        self.assertEqual(len(self.opslag.antwoorden(self.mila.id)), 4)

    def test_een_nieuwe_poging(self):
        """Alleen als de leraar het zegt, met een reden. De eerste poging blijft bewaard."""
        p = self.publiceer(TAFELS)
        self.maak(p, fout=(1,))
        self.speel([*self.NAAR, ord("1"), ord("1"), ord("1"), ord("n"), ord("1"), ENTER])
        self.speel([ord("1"), ENTER, *typ("geheim"), ENTER, *typ("1")], id_=p.id)
        alle, _ = RS.van_toets(self.opslag, p.toets)
        self.assertEqual([(r.afname.poging, r.ingeleverd) for r in alle], [(1, True), (2, False)])
        self.assertEqual(alle[1].afname.gebeurd[0]["reden"], "ziek geweest")
        self.assertIn("poging 2", self.speel([*self.NAAR, ord("1"), ord("1")])[-1])
        self.assertIn("onderbroken", self.speel([ord("1")], id_=p.id)[-1])   # verder met poging 2, niet opnieuw beginnen

    def test_veel_kinderen(self):
        p = self.publiceer(TAFELS)
        for i in range(24):
            self.maak(p, self.opslag.nieuw_kind(f"Kind {i:02}", "5"))
        beeld = self.speel([*self.NAAR, ord("1"), ord("1"), ord("9"), ord("9")])[-1]
        self.assertIn("Kind 16", beeld)
        self.assertIn("Vorige kinderen", beeld)

    def test_geen_resultaten(self):
        self.assertIn("Er is nog geen toets gemaakt", self.speel(self.NAAR)[-1])

    def test_elke_soort_vraag(self):
        """De leraar en het kind zien bij elke soort vraag het antwoord, het juiste antwoord en de uitwerking."""
        for sleutel, (stuk, regel, jaar) in SOORTEN.items():
            t = recept.Toets(M.Matrijs(f"Proef {sleutel}", "toets", jaar, (M.replace(regel, aantal=((1, 1),)),)), (stuk,))
            r = self.maak(PB.Publicatie(t), fout=(1,))
            for leraar in (True, False):
                with self.subTest(sleutel, leraar=leraar):
                    app = self.app([ESC], self.mila)
                    ResultaatOefenaar(app, ["Toets"], r, leraar).toon(0)
                    beeld = self.scherm.beelden[-1]
                    self.assertIn("Antwoord: 999 ✘" if leraar else "Jij typte: 999 ✘", beeld)
                    self.assertIn("Juist:", beeld)
                    self.assertEqual("[G] alsnog goed" in beeld, leraar)

    def test_aap(self):
        """Willekeurige toetsen in de resultaten: nooit een fout, en de afname zelf verandert nooit."""
        p = self.publiceer()
        r = self.maak(p, fout=(1, 5, 6), leeg=(7,))
        self.maak(p, self.opslag.nieuw_kind("Tom", "5"), fout=(5,))
        voor = self.opslag.algemeen(f"{AF.AFNAME}:{self.mila.id}:{p.id}:1")
        toetsen = [ENTER, ENTER, ESC, VOLGENDE, curses.KEY_PPAGE, curses.KEY_DOWN, curses.KEY_UP, curses.KEY_LEFT, 9, *map(ord, "123456ghtvnGHx")]
        for zaad in range(12 * KEER):
            with self.subTest(zaad=zaad):
                rng = random.Random(zaad)
                self.speel([*self.NAAR, *(rng.choice(toetsen) for _ in range(120))])
        self.assertEqual(self.opslag.algemeen(f"{AF.AFNAME}:{self.mila.id}:{p.id}:1"), voor)
        self.assertLessEqual(len(self.opslag.antwoorden(self.mila.id)), 9)
        self.assertEqual(r.toets.id, p.id)


if __name__ == "__main__":
    unittest.main()
