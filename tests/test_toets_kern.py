"""De kern van overhoring, toets en examen (werk/toetsen.md, E1): elke toets klopt met haar matrijs, en elk recept geeft
overal en altijd dezelfde vragen.

Het grote bewijs, 1000 toetsen per leerjaar: LEERAVONTUUR_TOETSEN=1000 python3 -m unittest tests.test_toets_kern"""

import json
import os
import random
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from dataclasses import replace
from fractions import Fraction
from itertools import groupby
from pathlib import Path
from unittest import mock

from leeravontuur.kern import klok, leerjaren
from leeravontuur.kern.onderwerp import ONDERWERPEN
from leeravontuur.kern.opslag import Opslag
from leeravontuur.kern.toetsen import afdruk, controles as C, matrijs as M, raming as R, recept as RC
from leeravontuur.kern.toetsen.voorstel import verdeel, voorstel
from leeravontuur.terminal import curriculum

HIER = Path(__file__).resolve().parent
AANTAL = int(os.environ.get("LEERAVONTUUR_TOETSEN", 15))    # toetsen per leerjaar
OUDE = HIER / "oude_recepten.json"
MATEN = ("lengte", "massa", "inhoud", "oppervlakte", "volume")

BREUKEN = M.Regel("wiskunde.breuken.vergelijken")
OPTELLEN = M.Regel("wiskunde.breuken.optellen")
LEZEN = M.Regel("taal.lezen.teksten")
LENGTE = M.Regel("wiskunde.eenheden.omzetten", maat="lengte", menu="wiskunde.meten.lengte")


def alle_regels(leerjaar):
    """Alles wat in dit leerjaar in een toets kan."""
    alles = [M.Regel(i, domein=i.rsplit(".", 1)[0]) for i in sorted(ONDERWERPEN)]
    alles += [M.Regel(LENGTE.vaardigheid, maat=m, domein="wiskunde.meten") for m in MATEN]
    return [r for r in alles if M.NORMAAL in M.niveaus(r, leerjaar)]


def willekeurig(leerjaar, rng):
    """Een toets zoals een leraar ze kan maken: soort, onderwerpen, aantallen, niveaus en punten door elkaar."""
    soort, kan = rng.choice(list(M.SOORTEN)), alle_regels(leerjaar)
    regels = rng.sample(kan, rng.randint(1, {"overhoring": 2, "toets": 5, "examen": 8}[soort]))
    if rng.random() < 0.5:
        m = voorstel(soort, "Toets", leerjaar, regels)
    else:
        uit = []
        for r in regels:
            aantal = tuple((n, rng.randint(1, 2 if M.is_tekst(r) else 8)) for n in M.niveaus(r, leerjaar)
                           if n == M.NORMAAL or rng.random() < 0.3)
            uit.append(replace(r, aantal=aantal, punten=rng.randint(1, 3)))
        m = M.Matrijs("Toets", soort, leerjaar, tuple(uit), rng.choice((None, 25, 50)), M.SOORTEN[soort].delen)
    return replace(m, regels=tuple(r for r in m.regels if M.tekort(r, leerjaar) is None))


def heen_en_terug(toets):
    return RC.van_recept(json.loads(json.dumps(RC.naar_recept(toets))))


class ElkeToetsKlopt(unittest.TestCase):
    JAREN, REEKS = leerjaren.LEERJAREN, ""     # het grote bewijs draait elk leerjaar en elke reeks in een eigen proces

    def test_matrijs_en_recept(self):
        for leerjaar in self.JAREN:
            rng = random.Random(f"proef {leerjaar}{self.REEKS}")
            for i in range(AANTAL):
                m = willekeurig(leerjaar, rng)
                if not m.regels:
                    continue
                m = replace(m, volgorde=M.VOLGORDES[i % 3])
                with self.subTest(leerjaar=leerjaar, toets=i):
                    t = RC.maak(m, rng.getrandbits(32))
                    self.klopt_met_de_matrijs(t)
                    self.volgorde_klopt(t, rng)
                    self.onderwerpen_kloppen(t, rng)
                    random.seed(rng.getrandbits(32))     # het gewone toeval van het programma mag niets veranderen
                    for terug in (heen_en_terug(t), heen_en_terug(heen_en_terug(t))):
                        self.assertEqual(terug.stukken, t.stukken)
                        self.assertEqual(terug.id, t.id)

    def klopt_met_de_matrijs(self, t):
        geteld = Counter((s.regel, s.niveau) for s in t.stukken)
        gevraagd = {(i, niveau): n for i, r in enumerate(t.matrijs.regels) for niveau, n in r.aantal if n}
        self.assertEqual(dict(geteld), gevraagd)
        for s in t.stukken:
            r = t.matrijs.regels[s.regel]
            self.assertTrue(s.vragen)
            self.assertEqual({v.vaardigheid for v in s.vragen}, {r.vaardigheid})
            self.assertEqual({v.leerjaar for v in s.vragen}, {leerjaren.leerjaar_voor_niveau(t.matrijs.leerjaar, s.niveau)})
            self.assertEqual(bool(s.tekst), M.is_tekst(r))
        vragen = [v for _, (_, v) in t.vragen]
        self.assertEqual(len({v.sleutel for v in vragen}), len(vragen), "2 keer dezelfde vraag")
        losse = [afdruk.van_vraag(s.vragen[0]) for s in t.stukken if not s.tekst]
        self.assertEqual(len(set(losse)), len(losse), "2 vragen die er hetzelfde uitzien")
        self.assertEqual(len(t.punten()), len(vragen))

    def volgorde_klopt(self, t, rng):
        per_deel = RC.volgorde(t, rng.random())
        self.assertLessEqual(len(per_deel), t.matrijs.delen)
        nummers = [n for deel in per_deel for n in deel]
        self.assertEqual(sorted(nummers), [n for n, _ in t.vragen])
        plaats, n = {nr: p for p, nr in enumerate(nummers)}, 1
        for s in t.stukken:
            eerste = plaats[n]
            self.assertEqual([plaats[n + k] for k in range(len(s.vragen))], list(range(eerste, eerste + len(s.vragen))),
                             "een tekst blijft samen, met zijn vragen in volgorde")
            n += len(s.vragen)

    def onderwerpen_kloppen(self, t, rng):
        """Door elkaar: elk onderwerp met genoeg vragen in elk deel. Per onderwerp: elk onderwerp in één stuk, ook voor het kind."""
        if t.matrijs.volgorde == M.GEMENGD:
            self.assertEqual(len(RC.delen(t)), min(t.matrijs.delen, len(t.stukken)))
            self.assertTrue(RC.overal(RC.delen(t)))
        elif t.matrijs.volgorde == M.PER_ONDERWERP:
            self.assertEqual([s.regel for s in t.stukken], sorted(s.regel for s in t.stukken))
            vragen = dict(t.vragen)
            for deel in RC.volgorde(t, rng.random()):
                rij = [k for k, _ in groupby(vragen[n][0].regel for n in deel)]
                self.assertEqual(len(rij), len(set(rij)), "een onderwerp staat in 2 stukken")


class EenAnderRecept(unittest.TestCase):
    """Wat een andere computer of een andere versie met een recept doet."""

    @classmethod
    def setUpClass(cls):
        cls.toets = RC.maak(voorstel("toets", "Breuken hoofdstuk 4", "5", [BREUKEN, OPTELLEN, LEZEN]), 7)

    def test_een_ander_proces(self):
        """Een ander Python-proces met andere hashes maakt precies dezelfde vragen."""
        code = ("import json,sys; from leeravontuur.kern.toetsen import recept as R; "
                "t = R.van_recept(json.loads(sys.stdin.read())); print(t.id, t.vingerafdruk())")
        for hash_ in ("1", "2"):
            uit = subprocess.run([sys.executable, "-c", code], input=json.dumps(RC.naar_recept(self.toets)), text=True,
                                 capture_output=True, cwd=HIER.parent, env={**os.environ, "PYTHONHASHSEED": hash_})
            self.assertEqual(uit.stdout.split(), [self.toets.id, self.toets.vingerafdruk()], uit.stderr)

    def test_oude_recepten(self):
        """Bewaarde recepten geven op elk systeem en in elke versie nog dezelfde toets. Rood? Deze versie maakt een vraag
        anders: zet dat in de CHANGELOG, en zet bij het recept "anders_vanaf" met die versie."""
        for oud in json.loads(OUDE.read_text(encoding="utf-8")):
            with self.subTest(oud["id"]):
                if oud["anders_vanaf"]:
                    self.assertRaises(RC.AndereVragen, RC.van_recept, oud["recept"])
                else:
                    self.assertEqual(RC.van_recept(oud["recept"]).id, oud["id"])

    def test_een_vraag_anders(self):
        """Eén vraag die anders gemaakt wordt: geen toets, en de melding zegt welke vraag."""
        nr = next(n for n, (s, _) in self.toets.vragen if self.toets.matrijs.regels[s.regel].vaardigheid == OPTELLEN.vaardigheid)
        recept = RC.naar_recept(self.toets)
        echt, eerste = M.maak, []

        def anders(regel, leerjaar, niveau, zaad):
            v = echt(regel, leerjaar, niveau, zaad)
            if regel.vaardigheid == OPTELLEN.vaardigheid and not eerste:
                eerste.append(v)
                v.tekst += " "
            return v
        with mock.patch.object(M, "maak", anders), self.assertRaises(RC.AndereVragen) as fout:
            RC.van_recept({**recept, "versie": "99.0.0"})
        self.assertEqual(fout.exception.nummers, [nr])
        self.assertIn(f"gemaakt met 99.0.0. Jij hebt {RC.VERSIE}, en die maakt vraag {nr} anders. Werk bij,", str(fout.exception))

    def test_een_onderwerp_dat_hier_niet_bestaat(self):
        recept = RC.naar_recept(self.toets)
        recept["regels"][1][0] = "wiskunde.bestaat.niet"
        self.assertRaises(RC.AndereVragen, RC.van_recept, recept)

    def test_een_toets_van_vroeger_blijft_zoals_ze_was(self):
        """Zonder volgorde: hetzelfde recept (een oudere versie leest het nog), hetzelfde ID en dezelfde nummers. Met een volgorde:
        dezelfde vragen, met andere nummers en een ander ID."""
        self.assertEqual((self.toets.matrijs.volgorde, RC.naar_recept(self.toets)["vorm"]), ("", 1))
        ids = {self.toets.id}
        for volgorde in (M.GEMENGD, M.PER_ONDERWERP):
            t = RC.orden(replace(self.toets, matrijs=replace(self.toets.matrijs, volgorde=volgorde)), 1)
            self.assertEqual({v.sleutel for _, (_, v) in t.vragen}, {v.sleutel for _, (_, v) in self.toets.vragen})
            self.assertEqual((RC.naar_recept(t)["vorm"], heen_en_terug(t).matrijs.volgorde, heen_en_terug(t).id), (2, volgorde, t.id))
            ids.add(t.id)
        self.assertEqual(len(ids), 3)
        self.assertRaises(RC.ReceptFout, RC.van_recept, {**RC.naar_recept(t), "volgorde": "iets"})

    def test_een_nieuw_leeg_veld_is_dezelfde_vraag(self):
        v = self.toets.stukken[0].vragen[0]
        nieuw = replace(v, data={**(v.data or {}), "later": None, "lijst": []}, model_na=v.model)
        self.assertEqual(afdruk.van_vraag(v), afdruk.van_vraag(nieuw))
        self.assertNotEqual(afdruk.van_vraag(v), afdruk.van_vraag(replace(v, tekst=v.tekst + "?")))

    def test_onzin_van_buiten(self):
        """Een kapotte of vreemde deelcode geeft een nette melding, nooit een crash."""
        goed = RC.naar_recept(self.toets)
        for fout in ({}, [], None, "x", {**goed, "vorm": 2}, {**goed, "titel": "\x1b[2J"}, {**goed, "leerjaar": "9"},
                     {**goed, "limiet": "veel"}, {**goed, "delen": 0}, {**goed, "stukken": [[0, 9, 1, "AB"]]},
                     {**goed, "stukken": [[-1, 1, 1, "AB"]]}, {**goed, "stukken": 3}, {**goed, "regels": [[1]]},
                     {**goed, "versie": 3}, {**goed, "stukken": [[0, 1, 10 ** 30, "AB"]]}):
            with self.subTest(str(fout)[:60]):
                self.assertRaises(RC.ReceptFout, RC.van_recept, fout)
        self.assertRaises(RC.AndereVragen, RC.van_recept, {**goed, "vinger": "0" * 16})
        self.assertRaises(RC.AndereVragen, RC.van_recept, {**goed, "stukken": [[0, 1, 1, "tekst", "titel", "AB"]]})


class HetId(unittest.TestCase):
    def setUp(self):
        self.m = voorstel("toets", "Breuken hoofdstuk 4", "5", [BREUKEN, OPTELLEN])
        self.t = RC.maak(self.m, 3)

    def test_wat_erbij_hoort(self):
        self.assertRegex(self.t.id, "^[2-9A-HJ-NP-Z]{5}$")
        ander = {"titel": "Breuken hoofdstuk 5", "soort": "examen", "limiet": 99,
                 "regels": tuple(replace(r, punten=2) for r in self.m.regels)}
        ids = {self.t.id} | {replace(self.t, matrijs=replace(self.m, **{k: w})).id for k, w in ander.items()}
        self.assertEqual(len(ids), 1 + len(ander))
        self.assertNotEqual(RC.maak(self.m, 4).id, self.t.id)

    def test_de_vingerafdruk_kijkt_alleen_naar_de_vragen(self):
        ander = replace(self.t, matrijs=replace(self.m, titel="Iets anders", limiet=5))
        self.assertEqual(ander.vingerafdruk(), self.t.vingerafdruk())

    def test_geen_dag_wachtwoord_of_kind_in_het_recept(self):
        self.assertEqual(set(RC.naar_recept(self.t)), {"vorm", "versie", "titel", "soort", "leerjaar", "limiet", "delen",
                                                       "regels", "stukken", "vinger"})

    def test_dezelfde_titel_anders_getypt(self):
        a, b = (replace(self.t, matrijs=replace(self.m, titel=x)).id for x in ("Écrire  twee", "E\u0301crire twee "))
        self.assertEqual(a, b)


class DeMatrijs(unittest.TestCase):
    def test_wat_niet_meedoet(self):
        """Uit het geheugen en Van buiten leren zijn een andere manier van meten."""
        uit = {i for i, o in ONDERWERPEN.items() if not o.in_toets}
        self.assertTrue(all(i.startswith("frans.uit_het_hoofd.") or i == "frans.lezen.geheugen" for i in uit), uit)
        self.assertIn("frans.lezen.geheugen", uit)
        for i in uit:
            self.assertRaises(M.MatrijsFout, voorstel, "toets", "T", "5", [M.Regel(i)])

    def test_makkelijk(self):
        """In het 3de bestaat Makkelijk nergens; dezelfde leerstof een jaar lager is geen Makkelijk, behalve in het Frans."""
        self.assertFalse([r for r in alle_regels("3") if M.MAKKELIJK in M.niveaus(r, "3")
                          and not r.vaardigheid.startswith("frans.")])
        self.assertIn(M.MAKKELIJK, M.niveaus(BREUKEN, "5"))
        self.assertNotIn(M.MAKKELIJK, M.niveaus(LEZEN, "4"))
        self.assertEqual(verdeel(5, BREUKEN, "5"), ((0, 1), (1, 4)))
        self.assertEqual(verdeel(10, BREUKEN, "5"), ((0, 3), (1, 7)))
        self.assertRaises(M.MatrijsFout, RC.maak, M.Matrijs("T", "toets", "3", (replace(LENGTE, aantal=((0, 1),)),)), 1)

    def test_begint_makkelijk_of_kort(self):
        t = RC.maak(voorstel("toets", "T", "5", [BREUKEN, OPTELLEN]), 1)
        self.assertEqual([s.niveau for s in t.stukken[:2]], [M.MAKKELIJK] * 2)
        derde = RC.maak(voorstel("toets", "T", "3", [M.Regel("wiskunde.hoofdrekenen.tafels"), LENGTE]), 1)
        duur = [R.van_stuk(s) for s in derde.stukken]
        self.assertEqual(max(duur[:2]), min(duur))
        for zaad in range(20):
            eerst = RC.volgorde(t, zaad)[0][:2]
            self.assertEqual([t.vragen[n - 1][1][0].niveau for n in eerst], [M.MAKKELIJK] * 2)
        self.assertGreater(len({RC.volgorde(t, z) for z in range(20)}), 15)

    def test_het_voorstel(self):
        for soort, minst, meest in (("overhoring", 10, 10), ("toets", 20, 30), ("examen", 38, 42)):
            for n in (1, 2) if soort == "overhoring" else (2, 5):
                regels = alle_regels("5")[:n]
                m = voorstel(soort, "T", "5", regels)
                self.assertTrue(minst <= sum(r.totaal for r in m.regels) <= meest, (soort, n))
                self.assertEqual(m.limiet is None, soort == "overhoring")
        m = voorstel("examen", "T", "5", [replace(BREUKEN, domein="A"), replace(OPTELLEN, domein="A"),
                                          replace(LENGTE, domein="B")])
        self.assertEqual([r.totaal for r in m.regels], [10, 10, 20])

    def test_eerst_getypt(self):
        """Heeft een onderwerp kiezen en typen, dan is minstens de helft getypt."""
        for leerjaar in ("4", "5", "6"):
            for r in alle_regels(leerjaar):
                soorten = {M.is_meerkeuze(k.vraag) for k in M.kenmerken(r, leerjaar, M.NORMAAL)} if not M.is_tekst(r) else ()
                if len(soorten) == 2:
                    m = M.Matrijs("T", "toets", leerjaar, (replace(r, aantal=((M.NORMAAL, 6),)),))
                    if M.tekort(m.regels[0], leerjaar, 3) is not None:
                        continue
                    keuze = sum(M.is_meerkeuze(s.vragen[0]) for s in RC.maak(m, 5).stukken)
                    self.assertLessEqual(keuze, 3, (r.vaardigheid, leerjaar))

    def test_te_weinig_vragen(self):
        r = M.Regel("wiskunde.breuken.gelijkwaardig", aantal=((M.NORMAAL, 30),))
        m = M.Matrijs("T", "toets", "4", (r,))
        n = M.tekort(r, "4")
        self.assertTrue(n and n < 30)
        with self.assertRaises(RC.TeWeinigVragen) as fout:
            RC.maak(m, 1)
        self.assertEqual(fout.exception.aantal, n)
        self.assertEqual(voorstel("overhoring", "T", "4", [replace(r, aantal=())]).regels[0].totaal, min(n, 10))

    def test_net_genoeg_vragen(self):
        """Makkelijk en Normaal delen vragen: is er samen net genoeg, dan lukt de toets altijd, zonder herhaling."""
        for id_ in sorted(i for i in ONDERWERPEN if i.startswith("frans.zinnen.")):
            for niveaus in ((0, 1), (0, 1, 2)):
                r = M.Regel(id_)
                if not set(niveaus) <= set(M.niveaus(r, "5")):
                    continue
                n = next((k for k in range(30, 0, -1) if M.tekort(replace(r, aantal=tuple((x, k) for x in niveaus)), "5")
                          is None), 0)
                m = M.Matrijs("T", "toets", "5", (replace(r, aantal=tuple((x, n) for x in niveaus)),))
                with self.subTest(id_, niveaus=niveaus, n=n):
                    for zaad in range(2):
                        ElkeToetsKlopt.klopt_met_de_matrijs(self, RC.maak(m, zaad))

    def test_lengte_en_alle_maten_samen(self):
        """2 regels die vragen kunnen delen: toch nooit 2 keer dezelfde. En hetzelfde onderwerp staat er maar één keer in."""
        m = M.Matrijs("T", "toets", "3", tuple(replace(LENGTE, maat=x, aantal=((1, 30),)) for x in ("lengte", "")))
        for zaad in range(3):
            ElkeToetsKlopt.klopt_met_de_matrijs(self, RC.maak(m, zaad))
        self.assertRaises(M.MatrijsFout, RC.maak, replace(m, regels=m.regels[:1] * 2), 1)

    def test_vermijdt_wat_het_kind_pas_kreeg(self):
        m = M.Matrijs("T", "toets", "5", (replace(OPTELLEN, aantal=((M.NORMAAL, 8),)), replace(LEZEN, aantal=((1, 1),))))
        eerst = RC.maak(m, 1)
        gezien = {v.sleutel for _, (_, v) in eerst.vragen}
        self.assertFalse(gezien & {v.sleutel for _, (_, v) in RC.maak(m, 1, vermijd=gezien).vragen})


class DeRaming(unittest.TestCase):
    def test_vaste_waarden(self):
        def van(id_, leerjaar="5"):
            return R.per_vraag(M.maak(M.Regel(id_), leerjaar, M.NORMAAL, 1))
        self.assertEqual(van("wiskunde.hoofdrekenen.tafels"), R.KORT)
        self.assertEqual(van("wiskunde.breuken.optellen"), R.MET_KLAD)
        self.assertEqual(van("wiskunde.cijferen.delen"), R.LANG)
        self.assertEqual(van("wiskunde.vraagstukken.oplossen"), R.LANG)
        self.assertEqual(R.per_tekst(8), 13)

    def test_tijdslimiet(self):
        """De raming en een kwart, naar boven afgerond op 5 minuten."""
        self.assertEqual([R.tijdslimiet(Fraction(x)) for x in (28, 20, 21, 4)], [35, 25, 30, 5])

    def test_eigen_tijd(self):
        self.assertIsNone(R.eigen_tijd([60_000] * 9 + [0]))
        self.assertEqual(R.eigen_tijd([60_000] * 5 + [180_000] * 5), 2)
        self.assertEqual(R.voor_kinderen(Fraction(1), []), 1)
        self.assertEqual(R.voor_kinderen(Fraction(1), [None, Fraction(3)]), 3)
        self.assertEqual(R.voor_kinderen(Fraction(1), [Fraction(i) for i in range(1, 9)]), 6)    # 8 kinderen: 6 zijn klaar

    def test_het_oordeel(self):
        """Eén tekst is hoogstens een aanwijzing, ook met 10 vragen of meer."""
        self.assertEqual([M.oordeel(n) for n in (4, 5, 9, 10)], [M.GEEN, M.AANWIJZING, M.AANWIJZING, M.OORDEEL])
        self.assertEqual([M.oordeel(0, [n]) for n in (4, 10, 14)], [M.GEEN, M.AANWIJZING, M.AANWIJZING])
        self.assertEqual(M.oordeel(0, [8, 6]), M.OORDEEL)
        self.assertEqual(M.oordeel(5, [10]), M.OORDEEL)


class DeControles(unittest.TestCase):
    def staat(self, m, **extra):
        return {c.id: c for c in C.controleer(m, **extra)}

    def test_een_goede_toets(self):
        m = voorstel("toets", "Breuken", "5", [BREUKEN, OPTELLEN])
        mila = C.Kind("Mila", {}, {(r.vaardigheid, "") for r in m.regels}, set(), set())
        self.assertEqual({c.staat for c in C.controleer(m, [mila], RC.maak(m, 1), ["Iets anders"])}, {C.GOED})

    def test_niets_nagekeken_is_niet_goed(self):
        uit = self.staat(voorstel("toets", "Breuken", "5", [BREUKEN]))
        self.assertEqual({i for i, c in uit.items() if c.staat == C.NIET}, {"geleerd", "geoefend", "getypt", "gezien"})

    def test_elke_melding(self):
        def m(*regels, soort="toets", leerjaar="5"):
            return M.Matrijs("Breuken", soort, leerjaar, regels, None, M.SOORTEN[soort].delen)
        breuken = replace(BREUKEN, aantal=((1, 3),), menu="b")
        kinderen = [C.Kind(n, {}, set(), niet, set()) for n, niet in (("Mila", {"b"}), ("Tom", set()), ("Jef", set()))]
        uit = self.staat(m(breuken), kinderen=kinderen)
        self.assertEqual(uit["geleerd"].regels, ("Mila leerde Breuken vergelijken nog niet in de klas.",))
        self.assertEqual(uit["geoefend"].regels, ("Tom en Jef oefenden Breuken vergelijken nog niet.",))
        self.assertEqual(uit["genoeg"].regels, ("Met 3 vragen weet je nog niets over Breuken vergelijken.",))
        self.assertEqual(self.staat(m(replace(BREUKEN, aantal=((0, 20),))))["verdeling"].regels,
                         ("Van de 20 vragen zijn er 20 Makkelijk; ongeveer 5 is het best.",))
        self.assertEqual(self.staat(m(replace(LENGTE, aantal=((1, 5),)), leerjaar="3"))["makkelijk"].regels,
                         ("Lengte heeft geen Makkelijk in dit leerjaar: die vragen zijn Normaal.",))
        self.assertEqual(self.staat(m(replace(OPTELLEN, aantal=((1, 25),))))["duur"].regels,
                         ("± 50 minuten: maak er 2 delen van, of haal 5 vragen weg.",))
        self.assertEqual(self.staat(m())["genoeg"].staat, C.LET_OP)

    def test_examen_per_domein(self):
        """In een examen telt het domein: 2 onderwerpen met elk 3 vragen zijn samen genoeg voor een aanwijzing."""
        regels = tuple(replace(r, aantal=((1, 3),), domein="Breuken") for r in (BREUKEN, OPTELLEN))
        for soort, staat in (("examen", C.GOED), ("toets", C.LET_OP)):
            self.assertEqual(self.staat(M.Matrijs("T", soort, "5", regels))["genoeg"].staat, staat)

    def test_variant_b(self):
        """Genoeg voor één toets, te weinig voor een variant B zonder herhaling: de controle zegt het."""
        r = M.Regel("wiskunde.breuken.gelijkwaardig", aantal=((1, 15),))
        uit = self.staat(M.Matrijs("T", "toets", "4", (r,)))
        self.assertEqual((uit["voorraad"].staat, uit["variant_b"].staat), (C.GOED, C.LET_OP))
        self.assertIn("variant B van Gelijkwaardig en vereenvoudigen zonder herhaling", uit["variant_b"].regels[0])
        teksten = len({t for t, _ in M.teksten(LEZEN, "5", 1)})
        for n, staat in ((teksten // 2, C.GOED), (teksten // 2 + 1, C.LET_OP)):
            uit = self.staat(M.Matrijs("T", "toets", "5", (replace(LEZEN, aantal=((1, n),)),)))
            self.assertEqual(uit["variant_b"].staat, staat)

    def test_de_titel(self):
        """Alleen een nieuwe toets heeft een unieke titel nodig; een geïmporteerde houdt altijd haar titel en ID."""
        m = voorstel("toets", "Breuken", "5", [BREUKEN])
        self.assertEqual(self.staat(m, titels=["breuken "])["titel"].staat, C.STOP)
        self.assertEqual(self.staat(m, titels=["breuken "], nieuw=False)["titel"].staat, C.GOED)
        self.assertEqual(self.staat(replace(m, titel=" "))["titel"].staat, C.STOP)
        toets = RC.maak(m, 1)
        terug = heen_en_terug(toets)
        self.assertEqual((terug.matrijs.titel, terug.id), ("Breuken", toets.id))

    def test_wat_een_kind_deed(self):
        """Uit de opslag: geoefend, eigen tijden, nog niet geleerd en de vragen van deze week."""
        with tempfile.TemporaryDirectory() as map_:
            opslag = Opslag(Path(map_) / "t.db")
            try:
                kind = opslag.nieuw_kind("Mila", "5")
                opslag.bewaar_instellingen(kind.id, replace(opslag.instellingen_van(kind.id), niet_geleerd={"b": "2026-12-01"}))
                m = voorstel("overhoring", "T", "5", [LENGTE])
                toets, massa = RC.maak(m, 1), M.maak(replace(LENGTE, maat="massa"), "5", M.NORMAAL, 1)
                sessie = opslag.start_sessie(kind.id, "reeks", LENGTE.vaardigheid, "5")
                for v in [s.vragen[0] for s in toets.stukken] + [massa]:
                    opslag.bewaar_antwoord(sessie, kind.id, v.vaardigheid, "5", "reeks", v.sleutel, v.tekst, "1", True,
                                           tijd_ms=120_000)
                k = C.kind_van(opslag, kind, [LENGTE, replace(LENGTE, maat="inhoud"), BREUKEN])
                self.assertEqual(k.geoefend, {(LENGTE.vaardigheid, "lengte")})
                self.assertEqual(k.tijden[LENGTE.vaardigheid, "lengte"], 2)
                self.assertIsNone(k.tijden[BREUKEN.vaardigheid, ""])
                self.assertEqual(k.niet_geleerd, {"b"})
                self.assertEqual(self.staat(m, kinderen=[k], toets=toets)["gezien"].regels, ("Mila kreeg 10 vragen deze week al.",))
                self.assertEqual(R.van_toets(toets, [k]), 20)
                with mock.patch.object(klok, "nu", lambda echt=klok.nu(): echt.replace(year=echt.year + 1)):
                    self.assertFalse(C.kind_van(opslag, kind, [LENGTE]).gezien)
            finally:
                opslag.sluit()


class HetLeerplan(unittest.TestCase):
    def test_elk_onderwerp_van_het_menu_kan_of_doet_bewust_niet_mee(self):
        """Een nieuw onderwerp in het leerplan doet vanzelf mee in een toets."""
        for o in curriculum.onderwerpen():
            for id_ in o.opslag:
                if id_ in ONDERWERPEN:
                    r = M.Regel(id_, menu=o.id)
                    mee = any(M.niveaus(r, j) for j in leerjaren.LEERJAREN)
                    self.assertEqual(mee, ONDERWERPEN[id_].in_toets, id_)


if __name__ == "__main__":
    unittest.main()
