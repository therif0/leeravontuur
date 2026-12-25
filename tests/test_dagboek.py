"""1.56.0 (werk/avontuur.md): het dagboek en het eiland (kern/dagboek.py, terminal/eilandkaart.py, terminal/schermen/dagboek.py)."""

import curses
import random
import textwrap
import unittest
from unittest import mock

from leeravontuur.kern import dagboek as D
from leeravontuur.kern import lopend
from leeravontuur.kern.onderwerp import ONDERWERPEN
from leeravontuur.terminal import eilandkaart as EK
from leeravontuur.terminal import thema
from leeravontuur.terminal.app import App
from leeravontuur.terminal.nepscherm import NepScherm, ToetsenOp
from leeravontuur.terminal.schermen import dagboek as S
try:
    from .test_regelmaat import TAFELS, Dagen
    from .test_schermen import ESC, OK, naar
except ImportError:
    from test_regelmaat import TAFELS, Dagen
    from test_schermen import ESC, OK, naar

EILAND = D.gebieden()[0]
WOORDEN = ("dagboek", "bladzijde", "eiland", "vuurtoren")


class DagboekBasis(Dagen):
    def setUp(self):
        super().setUp()
        self.d = D.Dagboek(self.o, self.kind.id)

    def reeks(self, goed=False, aantal=10):
        o = ONDERWERPEN[TAFELS]
        lp = lopend.Lopend.nieuw(self.o, self.kind.id, "tafels", "reeks", [(o, o.maak("5", rng=random.Random(i))) for i in range(10)], {})
        for _ in range(aantal):
            lp.antwoord(dict(antw="1", goed=goed, tijd=1, d=None), 0)

    def lees(self, dagen, rnd=None):
        """Zoveel dagen: oefenen, kiezen en lezen."""
        for _ in range(dagen):
            self.nr += 1
            self.dag(self.nr)
            D.reeks_af(self.o, self.kind.id)
            twee = self.d.keuze()
            if twee:
                self.d.kies((rnd or random).choice(twee))
            self.d.lees(self.d.volgende)

    def scherm(self, *toetsen):
        """Alle beelden vanaf het hoofdmenu, tot de toetsen op zijn."""
        s = NepScherm([OK, OK, *toetsen])
        with self.assertRaises(ToetsenOp):
            App(s, self.o).start()
        return s


class TestInhoud(unittest.TestCase):
    def test_elke_bladzijde_is_volledig_en_past(self):
        for g in D.gebieden():
            self.assertLessEqual(len(g.vraag), S.TEKST_B)
            self.assertLessEqual(len(g.bewaard), S.BLOK_B - 6)
            self.assertEqual(len({p.id for p in g.plaatsen}), len(g.plaatsen))
            for p in g.plaatsen:
                with self.subTest(p.id):
                    self.assertTrue(p.id.startswith(g.id + "."))
                    self.assertTrue(p.bron and all(b.startswith("https://") for b in p.bron), "een weetje zonder bron")
                    self.assertEqual((len(p.beeld), {len(r) for r in p.beeld}), (52, {56}))
                    regels = sum(len(textwrap.wrap(t, S.TEKST_B)) for t in p.verhaal.split("\n"))
                    regels += 1 + len(textwrap.wrap(p.vraag, S.TEKST_B)) if p.vraag else 0
                    onder = max(19, 5 + regels + 1) + 3 + len(textwrap.wrap(p.echt_waar, S.TEKST_B))
                    self.assertLessEqual(onder, S.BLOK_H - 1)

    def test_de_uitsnede_verklapt_niets(self):
        for g in D.gebieden():
            for p in g.midden:
                x, y = p.uitsnede
                stuk = [[p.nog_uit.get(k, k) for k in rij[x:x + 48]] for rij in p.beeld[y:y + 30]]
                self.assertEqual((len(stuk), {len(r) for r in stuk}), (30, {48}), p.id)
                self.assertFalse({k for rij in stuk for k in rij} & set(p.verklapt), p.id)


class TestVerdienen(DagboekBasis):
    def test_de_score_telt_niet(self):
        for goed in (True, False):
            self.dag(self.nr)
            self.assertFalse(self.d.wacht)
            self.reeks(goed)
            self.assertTrue(self.d.wacht)
            twee = self.d.keuze()
            if twee:
                self.d.kies(twee[0])
            self.d.lees(self.d.volgende)
            self.nr += 1
        self.assertEqual(len(self.d.bladen), 2)

    def test_een_halve_reeks_geeft_niets(self):
        self.reeks(aantal=9)
        self.assertFalse(self.d.wacht)

    def test_een_bladzijde_per_dag(self):
        self.reeks()
        self.d.lees(self.d.volgende)
        self.reeks()
        self.assertFalse(self.d.wacht)

    def test_niets_loopt_af_en_er_wacht_er_hoogstens_een(self):
        for dag in (0, 1, 2, 60):
            self.dag(dag)
            self.reeks()
            self.assertTrue(self.d.wacht)
        self.d.lees(self.d.volgende)
        self.assertFalse(self.d.wacht)
        self.assertEqual(self.d.bladen, [EILAND.eerst])

    def test_uitgezet_komt_er_niets_bij_en_blijft_alles_staan(self):
        self.lees(3)
        self.inst.dagboek = False
        self.o.bewaar_instellingen(self.kind.id, self.inst)
        self.dag(40)
        self.reeks()
        self.assertFalse(self.d.wacht)
        self.assertEqual(len(self.d.bladen), 3)

    def test_geen_punten_voor_een_bladzijde(self):
        voor = self.o.punten_saldo(self.kind.id)
        self.lees(2)
        self.assertEqual(self.o.punten_saldo(self.kind.id), voor)

    def test_een_gewist_kind_laat_niets_achter(self):
        self.lees(2)
        self.o.verwijder_kind(self.kind.id)
        self.assertEqual(self.o.algemeen_met(f"dagboek:{self.kind.id}"), [])


class TestWeg(DagboekBasis):
    def test_elke_weg_komt_overal_een_keer(self):
        for zaad in range(12):
            self.o.con.execute("DELETE FROM algemeen WHERE sleutel LIKE 'dagboek:%'")
            self.lees(12, random.Random(zaad))
            weg = self.d.bladen
            self.assertEqual((weg[0], weg[-1], len(set(weg)), len(weg)), (EILAND.eerst, EILAND.laatst, 12, 12))
            self.assertFalse(set(weg[:7]) & set(EILAND.laat), "een late plaats kwam te vroeg")

    def test_na_het_eiland_komt_het_volgende_gebied_en_dan_is_het_uit(self):
        alle = [p for g in D.gebieden() for p in g.plaatsen]
        for i, g in enumerate(D.gebieden()):
            self.assertIs(self.d.gebied, g)
            self.assertFalse(self.d.uit)
            self.lees(len(g.plaatsen), random.Random(i))
            weg = self.d.bezocht(g)
            self.assertEqual((weg[0], weg[-1], set(weg)), (g.eerst, g.laatst, set(g.plaatsen)))
            self.assertFalse(set(weg[:-5]) & set(g.laat), "een late plaats kwam te vroeg")
        self.assertTrue(self.d.uit)
        self.lees(1)
        self.assertEqual((len(self.d.bladen), self.d.wacht), (len(alle), False))

    def test_de_keuze_blijft_dezelfde_tot_je_kiest(self):
        self.lees(1)
        twee = self.d.keuze()
        self.assertEqual(len(twee), 2)
        self.assertEqual(twee, D.Dagboek(self.o, self.kind.id).keuze())
        self.assertIsNone(self.d.volgende)
        self.d.kies(twee[1])
        self.assertIs(self.d.volgende, twee[1])

    def test_dezelfde_bladzijde_komt_geen_twee_keer(self):
        self.reeks()
        self.d.lees(EILAND.eerst)
        self.d.lees(EILAND.eerst)      # bv. een 2de venster
        self.assertEqual(len(self.d.bladen), 1)


class TestKaart(unittest.TestCase):
    def test_namen_vallen_niet_over_elkaar_of_over_het_figuurtje(self):
        for g in D.gebieden():
            with self.subTest(g.id):
                self.namen_kloppen(g)

    def namen_kloppen(self, g):
        namen = {}
        for p in g.plaatsen:
            y, x = EK.naam_plek(p)
            namen[p] = {(y, x - 1 + i) for i in range(len(p.naam) + 2)}
            self.assertTrue(all(0 <= r < EK.HOOG // 2 and 0 <= k < EK.BREED for r, k in namen[p]), p.id)
        for p in g.plaatsen:
            for q in g.plaatsen:
                self.assertFalse(p is not q and namen[p] & namen[q], (p.id, q.id))
            x, y = EK.staat(p)
            figuur = {(j // 2, i) for j in range(y - EK.MIDDEN[1], y + 5) for i in range(x - EK.MIDDEN[0], x + 6)}
            self.assertTrue(all(0 <= r < EK.HOOG // 2 and 0 <= k < EK.BREED for r, k in figuur), p.id)
            for q in g.plaatsen[:-1] if p is not g.laatst else g.plaatsen:
                self.assertFalse(figuur & namen[q], (p.id, q.id))

    def test_het_land_is_even_groot_als_de_kaart(self):
        for g in D.gebieden():
            self.assertEqual((len(g.land), {len(r) for r in g.land}, {c for r in g.land for c in r}), (EK.HOOG, {EK.BREED}, {"#", "."}), g.id)
            self.assertEqual((len(EK.pixels(g, g.plaatsen)), {len(r) for r in EK.pixels(g, g.plaatsen)}), (EK.HOOG, {EK.BREED}))

    def test_de_grote_kaart_heeft_elk_gebied(self):
        z = D.zee()
        self.assertEqual([p.gebied for p in z.plekken], list(D.gebieden()))
        self.assertEqual((len(z.beeld), {len(r) for r in z.beeld}), (EK.HOOG, {EK.BREED}))
        self.assertLessEqual(set(z.lijnen), {g.id for g in D.gebieden()})
        namen = [{(EK.naam_plek(p)[0], EK.naam_plek(p)[1] - 1 + i) for i in range(len(p.naam) + 2)} for p in z.plekken]
        for i, p in enumerate(z.plekken):
            x, y = EK.naast(p)
            figuur = {(j // 2, k) for j in range(y - EK.MIDDEN[1], y + 5) for k in range(x - EK.MIDDEN[0], x + 6)}
            self.assertTrue(all(0 <= r < EK.HOOG // 2 and 0 <= k < EK.BREED for r, k in figuur | namen[i]), p.naam)
            self.assertFalse([1 for j, n in enumerate(namen) if figuur & n or j != i and namen[i] & n], p.naam)

    def test_de_grote_kaart_in_gewone_tekens(self):
        z, alle = D.zee(), D.gebieden()
        begin, eind = (EK.zee_in_tekens(z, alle, klaar, EK.naast(z.plekken[-1])) for klaar in ((), alle))
        for r in (begin, eind):
            self.assertEqual((len(r), {len(rij) for rij in r}), (EK.HOOG // 2, {EK.BREED}))
            self.assertEqual("".join(r).count("@"), 1)
            self.assertTrue(all(r[p.y // 2][p.x] == "#" for p in z.plekken))
        self.assertEqual(("." in "".join(begin), "." in "".join(eind)), (False, True))

    def test_de_kaart_is_altijd_even_groot_en_de_lamp_klopt(self):
        for dag, kleur in ((True, EK.LAMP_UIT), (False, EK.LAMP_AAN)):
            p = EK.pixels(EILAND, EILAND.plaatsen, dag)
            self.assertEqual((len(p), {len(r) for r in p}), (EK.HOOG, {EK.BREED}))
            y, x, h, b = EK.lamp(EILAND)
            self.assertEqual([p[j][i] for j in range(2 * y, 2 * (y + h)) for i in range(x, x + b)].count(kleur), 4)

    def test_genoeg_kleurparen(self):
        """Elk beeld past in de kleurparen van een terminal met 256 paren, met de avatar en de teksten erbij."""
        gemaakt = {}
        figuur = [[k and thema.nummer(k) for k in rij] for rij in S.A.teken_klein(S.A.STANDAARD)]
        beelden = {p.id: p.beeld for g in D.gebieden() for p in g.plaatsen}
        for g in D.gebieden():
            beelden[f"kaart {g.id}"] = EK.pixels(g, g.plaatsen, True, (g.plaatsen[3], g.laatst), figuur, EK.staat(g.laatst))
        z = D.zee()
        beelden["zee"] = EK.zee(z, D.gebieden(), D.gebieden(), z.plekken[-2:], figuur, EK.naast(z.plekken[-1]))
        beelden["nacht"] = EK.pixels(EILAND, EILAND.plaatsen, False, None, figuur, EK.staat(EILAND.laatst))
        with mock.patch.object(curses, "COLORS", 256, create=True), mock.patch.object(curses, "COLOR_PAIRS", 256, create=True), \
                mock.patch.object(curses, "init_pair", side_effect=lambda n, v, a: gemaakt.__setitem__(n, (v, a))), \
                mock.patch.object(curses, "color_pair", side_effect=lambda n: n << 8):
            for naam, p in beelden.items():
                with self.subTest(naam), mock.patch.dict(thema._paren, clear=True):
                    gemaakt.clear()
                    vakjes = {v for r in range(0, len(p), 2) for v in zip(p[r], p[r + 1])}
                    for v in sorted(vakjes, key=lambda v: v[0] == v[1]):
                        teken, attr = thema.halfblok(*v)
                        voor, achter = gemaakt[(attr & ~curses.A_REVERSE) >> 8]
                        if attr & curses.A_REVERSE:
                            voor, achter = achter, voor
                        self.assertEqual(v, {"▀": (voor, achter), "▄": (achter, voor), " ": (achter, achter)}[teken])
                    self.assertLessEqual(len(gemaakt), 100)

    def test_met_de_pijlen_kom_je_overal(self):
        for plaatsen in [*[g.plaatsen for g in D.gebieden()], D.zee().plekken]:
            bereikt, rij = {plaatsen[0]}, [plaatsen[0]]
            while rij:
                van = rij.pop()
                for r in S.RICHTING.values():
                    p = S.buur(van, plaatsen, r)
                    if p not in bereikt:
                        bereikt.add(p)
                        rij.append(p)
            self.assertEqual(bereikt, set(plaatsen))


class TestSchermen(DagboekBasis):
    def test_het_hoofdmenu_zegt_dat_er_een_bladzijde_is(self):
        self.assertIn("nog leeg", self.scherm().laatste)
        self.reeks()
        beeld = self.scherm().laatste
        self.assertIn("nieuwe bladzijde", beeld)
        self.assertIn("[D] dagboek", beeld)

    def test_uitgezet_is_er_niets_van_te_zien(self):
        self.lees(2)
        self.inst.dagboek = False
        self.o.bewaar_instellingen(self.kind.id, self.inst)
        self.assertNotIn("dagboek", self.scherm().laatste.lower())
        self.assertNotIn("De vuurtoren", self.scherm("d").laatste)

    def test_een_leeg_dagboek(self):
        self.assertIn("Je dagboek is nog leeg.", self.scherm("d").laatste)
        self.assertIn("Je dagboek is nog leeg.", self.scherm(("klik_op", ord("d"))).laatste)

    def test_de_eerste_bladzijde_dan_kiezen_dan_de_kaart(self):
        self.reeks()
        beeld = self.scherm("d").laatste
        self.assertIn("De vuurtoren", beeld)
        self.assertIn("dag 1", beeld)
        self.assertFalse(self.d.wacht)          # gelezen is gelezen, ook als het venster nu dichtgaat
        twee = self.d.keuze()
        self.assertIn(f"Volgende keer: {twee[0].naam}", self.keuze_na_reeks("1"))

    def keuze_na_reeks(self, toets):
        self.o.con.execute("DELETE FROM algemeen WHERE sleutel LIKE 'dagboek:%'")
        D.reeks_af(self.o, self.kind.id)
        s = self.scherm("d", "\n", toets)
        self.assertTrue(any("Waar wil je de volgende keer naartoe?" in b for b in s.beelden))
        return s.laatste

    def test_klikken_is_hetzelfde_als_de_toets(self):
        self.lees(1)
        twee = self.d.keuze()
        self.assertIn(f"Volgende keer: {twee[1].naam}", self.keuze_na_reeks(("klik_op", ("ga", 2))))

    def test_later_kiezen_mag(self):
        self.lees(1)
        self.dag(9)
        self.reeks()
        twee = self.d.keuze()
        self.assertIn("Waar ga je nu naartoe?", self.scherm("d").laatste)
        self.scherm("d", ESC)
        self.assertTrue(self.d.wacht)
        self.assertIn(twee[0].verhaal[:20], self.scherm("d", "1", "\n").laatste)

    def test_de_laatste_dag_vraagt_eerst_zelf_na_te_denken(self):
        self.lees(11)
        self.dag(30)
        self.reeks()
        beeld = self.scherm("d").laatste
        self.assertIn(EILAND.vraag, beeld)
        self.assertNotIn(EILAND.laatst.naam, beeld)
        s = self.scherm("d", "k")
        self.assertIn(" Kaart", s.laatste)
        beeld = self.scherm("d", "\n", "\n").laatste
        self.assertIn("dag 12", beeld)
        self.assertNotIn("waar ga je naartoe", beeld)
        self.assertNotIn(EILAND.vraag, self.scherm("d").laatste)

    def test_naar_het_volgende_gebied(self):
        nieuw = D.gebieden()[1]
        self.lees(12)
        beeld = self.scherm("d").laatste                      # nog geen nieuwe bladzijde: het eiland, en het grapje werkt
        self.assertIn(EILAND.naam, beeld)
        self.assertNotIn(EILAND.vraag, beeld)
        self.assertNotIn(nieuw.naam, "".join(self.scherm("d", "z").beelden))
        self.dag(40)
        self.reeks()
        beelden = self.scherm("d", "\n", "\n", "\n").beelden
        self.assertTrue(any("De zee" in b and EILAND.naam in b and nieuw.naam in b for b in beelden))
        self.assertIn("dag 13", self.scherm("d", "z", "\n", "\n").laatste)
        self.assertEqual(self.d.bladen[-1], nieuw.eerst)

    def test_terug_naar_een_oud_gebied_kijken(self):
        nieuw = D.gebieden()[1]
        self.lees(14)
        self.assertIn(nieuw.vraag, self.scherm("d").laatste)
        for kies in ((curses.KEY_LEFT, "\n"), (("klik_op", ("gebied", EILAND.id)),)):
            beeld = self.scherm("d", "z", *kies).laatste
            self.assertIn(EILAND.eerst.naam, beeld)
            self.assertNotIn("Volgende keer", beeld)
        beeld = self.scherm("d", "z", ("klik_op", ("gebied", EILAND.id)), ("klik_op", ("lees", EILAND.eerst.id))).laatste
        self.assertIn("dag 1", beeld)
        self.scherm("d", *["z", "\n"] * 300, ESC)              # heen en weer blijft gewoon werken

    def test_voor_het_eiland_uit_is_is_er_geen_grote_kaart(self):
        self.lees(11)
        self.assertNotIn("de grote kaart", self.scherm("d").laatste)
        self.assertIn(EILAND.vraag, self.scherm("d", "z").laatste)

    def test_een_oude_bladzijde_opnieuw_lezen(self):
        self.lees(5)
        beeld = self.scherm("d", ("klik_op", ("lees", EILAND.eerst.id))).laatste
        self.assertIn("dag 1", beeld)
        self.assertNotIn("waar ga je naartoe", beeld)

    def test_in_elke_maat(self):
        self.lees(6)
        for maat in ((30, 120), (40, 120), (60, 200)):
            self.assertIn("De vuurtoren", self.scherm("d", ("grootte", *maat)).laatste)

    def test_na_een_reeks_en_niets_tijdens_een_vraag(self):
        toetsen = naar(TAFELS, "Enter")
        s = NepScherm([*toetsen, *["1", "\n", "\n", "\n"] * 25])
        with self.assertRaises(ToetsenOp):
            App(s, self.o).start()
        vragen = [b for b in s.beelden if "raag " in b and " van 10" in b and "Resultaat" not in b]
        self.assertGreater(len(vragen), 9)
        for b in vragen:
            self.assertFalse([w for w in WOORDEN if w in b.lower()], b)
        resultaat = next(b for b in s.beelden if "Resultaat" in b)
        self.assertIn(D.NIEUW, resultaat)
        self.assertIn("[D] dagboek", resultaat)

    def test_na_het_lezen_is_de_bladzijde_niet_meer_nieuw(self):
        class TotResultaat(NepScherm):
            """Antwoordt tot het resultaat er staat, en doet dan de rest."""
            rest = ["d", "\n", "1", ESC]       # lezen, kiezen, de kaart dicht

            def get_wch(self):
                if not self.toetsen:
                    if "Resultaat" not in self.beelden[-1] and self.rest:
                        self.toetsen = ["1", "\n"]
                    else:
                        self.toetsen, self.rest = self.rest, []
                return super().get_wch()
        s = TotResultaat(naar(TAFELS, "Enter"))
        with self.assertRaises(ToetsenOp):
            App(s, self.o).start()
        self.assertEqual(len(self.d.bladen), 1)
        self.assertIn("Resultaat", s.laatste)
        self.assertIn("[D] dagboek", s.laatste)
        self.assertNotIn(D.NIEUW, s.laatste)
