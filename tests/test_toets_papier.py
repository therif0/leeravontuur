"""Een toets op papier (werk/afdrukken.md, fase 4): dezelfde vragen, nummers en punten als op het scherm, en nooit een antwoord op het blad."""

import re
import unittest
from dataclasses import replace
from decimal import Decimal
from unittest import mock

from leeravontuur.kern import bladvorm as BV
from leeravontuur.kern.blad import BladFout
from leeravontuur.kern.toetsen import matrijs as M
from leeravontuur.kern.toetsen import papier as PP
from leeravontuur.kern.toetsen import publicatie as PB
from leeravontuur.kern.toetsen import recept, voorstel
from leeravontuur.kern.wiskunde import verhoudingen as VH
from leeravontuur.kern.wiskunde.data import LIJNEN, STAVEN, Grafiek
from leeravontuur.kern.wiskunde.procenten import DINGEN
from leeravontuur.papier import pagina
from leeravontuur.terminal import curriculum as CU

BRONNEN = CU.bladbronnen()
STOF = ("wiskunde.hoofdrekenen.tafels", "wiskunde.tijd_geld_snelheid.klok", "wiskunde.cijferen.staartdeling", "taal.lezen.teksten",
        "wiskunde.meten.oppervlakte_omtrek")


def toets(soort="toets", stof=STOF, zaad=7, punten=1, volgorde=M.GEMENGD):
    m = voorstel.voorstel(soort, "Hoofdstuk 3", "5", [BRONNEN[i].regels[0] for i in stof])
    return recept.maak(replace(m, regels=tuple(replace(r, punten=punten) for r in m.regels), volgorde=volgorde), zaad)


def papier(*a, variant_van="", **k):
    return PP.maak(PB.Publicatie(toets(*a, **k), variant_van=variant_van))


def nummers(html):
    return [int(n) for n in re.findall(r"<b>(\d+)</b><div>", html)]


class OpPapier(unittest.TestCase):
    def test_dezelfde_vragen_en_nummers_als_op_het_scherm(self):
        for soort in M.SOORTEN:
            for zaad in range(3):
                t = toets(soort, zaad=zaad, punten=2, volgorde=M.VOLGORDES[zaad])
                p = PP.maak(PB.Publicatie(t))
                items = [i for d in p.delen for i in d.items]
                self.assertEqual([(i.nr, i.vraag) for i in items], [(n, v) for n, (_, v) in t.vragen])
                self.assertEqual([i.punten for i in items], list(t.punten()))
                self.assertEqual(p.punten, sum(t.punten()))
                self.assertEqual(len(p.delen), len(recept.delen(t)))
                blad = pagina.toets(p)
                self.assertEqual(nummers(blad), [i.nr for i in items])
                self.assertEqual(blad.count('class="pt"'), len(items))
                self.assertIn(f'<div class="score">/ {p.punten}</div>', blad)

    def test_grafieken_kunnen_echt(self):
        """Elke grafiek heeft een grens die echt kan (`hoogste_stap` is verplicht), en geen vraag gaat erover, in elk leerjaar."""
        grenzen = {g.titel: 8 * g.hoogste_stap for g in STAVEN + LIJNEN}
        self.assertEqual([grenzen[t] for t in ("Temperatuur (°C)", "Lengte van de plant (cm)", "Gelezen boeken per dag")], [40, 160, 80])
        with self.assertRaises(TypeError):
            Grafiek("Zonder grens", ["a"], "boeken", waarde="", meeste="", verschil="")
        gezien = set()
        for leerjaar in ("3", "4", "5", "6", "m1", "m2"):
            for zaad in range(150):
                v = M.maak(M.Regel("wiskunde.data.grafieken"), leerjaar, M.NORMAAL, zaad)
                titel = v.data.get("titel") or getattr(v.model, "titel", None)
                if titel in grenzen:
                    gezien.add(titel)
                    self.assertLessEqual(max(v.data["waarden"]), grenzen[titel], v.sleutel)
        self.assertEqual(gezien, set(grenzen))

    def test_verhoudingen_en_gemiddelden_kunnen_echt(self):
        """De grens hoort bij elk verhaaltje (verplicht), en elke vraag houdt zich eraan."""
        with self.assertRaises(TypeError):
            VH.Drie("Voor {a}", "Hoeveel?", "euro", ("x", "x"))
        with self.assertRaises(TypeError):
            VH.Tabel("zakjes", "snoepjes", "")
        for g1, g2, zin, vraag, _ in VH.RELATIEF:   # ook met de langste getallen op 2 regels
            self.assertLessEqual(len(" ".join([zin.format(g=g1, a=99, n=99), zin.format(g=g2, a=99, n=99), vraag])), 108, vraag)
        hoogste = {(t.boven, t.onder): t.hoogste for t in VH.TABELLEN}
        soorten = set()
        for zaad in range(600):
            v = M.maak(M.Regel("wiskunde.vraagstukken.verhoudingen"), "6", M.NORMAAL, zaad)
            soorten.add(v.data["soort"])
            if v.data["soort"] == "tabel":
                self.assertLessEqual(Decimal(v.data["r"]), hoogste[tuple(v.data["koppen"])])
            elif v.data["soort"] == "regel_van_drie" and "fietst" in v.tekst:
                self.assertLessEqual(max(v.data["a"], v.data["b"]), 6, v.tekst)
        self.assertLessEqual({"tabel", "regel_van_drie"}, soorten)
        for zaad in range(300):   # een fiets kost geen € 10
            v = M.maak(M.Regel("wiskunde.procenten.van"), "6", M.NORMAAL, zaad)
            self.assertFalse("voor een fiets:" in v.tekst and v.data["totaal"] < 100, v.tekst)
        for zaad in range(400):   # de bibliotheek koopt boeken per maand, niet per dag
            tekst = M.maak(M.Regel("wiskunde.vraagstukken.oplossen"), "6", M.NORMAAL, zaad).tekst
            self.assertFalse("de bibliotheek" in tekst and "boeken" in tekst and "per dag" in tekst, tekst)

    def test_de_eenheid_blijft_naast_haar_lijn(self):
        self.assertIn('class="heel"><span class="gat"></span> bezoekers</span>', pagina._t(BV.GAT + " bezoekers"))

    def test_prijzen_kunnen_echt(self):
        """Geen voetbal van € 380 en geen fiets van € 10."""
        for soort in ("korting", "btw"):
            for zaad in range(400):
                v = M.maak(M.Regel("wiskunde.procenten.korting"), "6", M.NORMAAL, zaad)
                if v.data["soort"] == soort:
                    van, tot = DINGEN[v.data["ding"]]
                    self.assertTrue(van <= v.data["prijs"] <= tot, v.tekst)
                    self.assertTrue(v.tekst.startswith(v.data["ding"].capitalize()), v.tekst)

    def test_door_elkaar_en_per_onderwerp(self):
        """Dezelfde nummers als op het scherm, in elke volgorde. Door elkaar staat elk onderwerp in beide delen; per onderwerp zijn er
        minder opdrachten."""
        koppen = {}
        for volgorde in (M.GEMENGD, M.PER_ONDERWERP):
            t = toets("examen", volgorde=volgorde)
            p = PP.maak(PB.Publicatie(t))
            self.assertEqual([(i.nr, i.vraag) for d in p.delen for i in d.items], [(n, v) for n, (_, v) in t.vragen])
            sleutel = pagina.toets(p, pagina.SLEUTEL)
            self.assertEqual(nummers(sleutel.replace("<div><strong>", "<div>")), [n for d in p.delen for n in sorted(i.nr for i in d.items)])
            koppen[volgorde] = sum(len(d.groepen) for d in p.delen)
            if volgorde == M.GEMENGD:
                self.assertTrue(recept.overal(recept.delen(t)))
        self.assertGreater(koppen[M.GEMENGD], koppen[M.PER_ONDERWERP])

    def test_geen_antwoord_op_de_toets(self):
        p = papier()
        blad, sleutel = pagina.toets(p), pagina.toets(p, pagina.SLEUTEL)
        for woord in ("antwoorden", "Verbetersleutel", "Alleen voor ouder of leraar"):
            self.assertNotIn(woord, blad.split("</style>")[1])
        for i in (i for d in p.delen for i in d.items):
            for stap in i.stappen:
                self.assertNotIn(pagina._t(stap, i.vraag), blad.split("</style>")[1])
        self.assertIn("Alleen voor ouder of leraar", sleutel)
        self.assertEqual(nummers(sleutel.replace("<div><strong>", "<div>")), list(range(1, len(p.delen[0].items) + 1)))

    def test_allebei_begint_met_de_toets(self):
        p = papier()
        blad = pagina.toets(p, pagina.ALLEBEI)
        self.assertLess(blad.index('class="score"'), blad.index("Verbetersleutel"))

    def test_een_examen_heeft_2_delen_met_eigen_punten(self):
        p = papier("examen", punten=3)
        blad = pagina.toets(p)
        self.assertEqual(len(p.delen), 2)
        for n, d in enumerate(p.delen, 1):
            self.assertRegex(blad, rf"Deel {n} van 2(</h1><p><span>| · ){d.punten} punten")

    def test_handtekening_niet_bij_een_overhoring(self):
        for soort in M.SOORTEN:
            self.assertEqual("Handtekening" in pagina.toets(papier(soort, STOF[:1])), soort != "overhoring", soort)

    def test_variant_b_en_het_id_op_elke_bladzijde(self):
        p = papier(variant_van="K7M4P")
        blad = pagina.toets(p)
        self.assertIn("<h1>Hoofdstuk 3 · B</h1>", blad)
        self.assertIn(f"Hoofdstuk 3 · B · ID {p.id}</span></footer>", blad)

    def test_wat_niet_op_papier_kan_wordt_genoemd(self):
        t = toets()
        weg = t.vragen[4][1][1]
        echt = BV.vorm
        with mock.patch.object(BV, "vorm", side_effect=lambda v: None if v is weg else echt(v)):
            with self.assertRaisesRegex(BladFout, "Vraag 5 kan niet op papier"):
                PP.maak(PB.Publicatie(t))

    def test_elk_onderwerp_van_een_toets_kan_op_papier(self):
        """Een nieuw onderwerp dat in een toets mag, heeft ook een vorm op papier."""
        for bron in BRONNEN.values():
            if len(bron.regels) == 1 and M.doet_mee(bron.regels[0]):
                for jaar in "3456":
                    for niveau in M.niveaus(bron.regels[0], jaar):
                        self.assertTrue(BV.vorm(M.maak(bron.regels[0], jaar, niveau, 1)), (bron.id, jaar, niveau))


if __name__ == "__main__":
    unittest.main()
