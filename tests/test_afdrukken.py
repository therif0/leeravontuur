"""Afdrukken (werk/afdrukken.md, fase 1): het blad, de code, het bestand en de schermen in Ouder/leraar."""

import curses
import math
import os
import re
import struct
import tempfile
import unittest
from dataclasses import replace
from decimal import Decimal
from fractions import Fraction
from html.parser import HTMLParser
from pathlib import Path
from unittest import mock

from leeravontuur import NAAM, WEBADRES
from leeravontuur.kern import laars, licentie
from leeravontuur.kern import blad as B
from leeravontuur.kern import bladfiguren as BF
from leeravontuur.kern import bladvorm as BV
from leeravontuur.kern import logo as LG
from leeravontuur.kern import verfijnen as V
from leeravontuur.kern.modellen import Diagram, Figuur, Hoek, Kaart, Meetschaal, Wijzerklok
from leeravontuur.kern.sessie import Sessie
from leeravontuur.kern.toetsen import matrijs as M
from leeravontuur.kern.wiskunde import figuren
from leeravontuur.papier import openen, pagina, tekenen
from leeravontuur.terminal import curriculum as CU
from leeravontuur.terminal.scherm import Scherm
from leeravontuur.terminal.schermen import afdrukken

try:
    from . import test_ouder
except ImportError:
    import test_ouder

NEER = curses.KEY_DOWN
ESC, OK, WW = test_ouder.ESC, test_ouder.OK, test_ouder.WW
BRONNEN = CU.bladbronnen()
PER_ONDERWERP = [b for d in CU.domeinen() for _, b in CU.bladen(d)]
OP_SCHERM = re.compile(r"\b(typ|klik|muis|toets|Enter|Tab|Esc|F\d{1,2}|pijltjes|spatiebalk)\b", re.I)
LEEG = {"meta", "br"}


def blad(id_="wiskunde.getallen", jaar="5", niveau=1, aantal=10, zaad=7):
    return B.maak(B.Keuze((BRONNEN[id_],), jaar, niveau, aantal, zaad))


def voorkant(html):
    return html.split('<section class="antwoorden">')[0].split("</style>")[1]


class Boom(HTMLParser):
    """Gaat na dat elke tag weer dichtgaat."""

    def __init__(self):
        super().__init__()
        self.open, self.fout = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in LEEG:
            self.open.append(tag)

    def handle_endtag(self, tag):
        if not self.open or self.open.pop() != tag:
            self.fout.append(tag)


class TestHetBlad(unittest.TestCase):
    def test_elk_onderwerp_van_wiskunde(self):
        self.elk_onderwerp("wiskunde")

    def test_elk_onderwerp_van_taal(self):
        self.elk_onderwerp("taal")

    def test_elk_onderwerp_van_frans(self):
        self.elk_onderwerp("frans")

    def elk_onderwerp(self, vak):
        """Wat het menu aanbiedt, geeft een blad: opnieuw te maken met de code, geldige HTML, en zonder woorden die alleen op een scherm
        zin hebben."""
        klein = {}
        for b in PER_ONDERWERP:
            if not b.id.startswith(vak + ".") or B.stand(b) not in (B.HEEL, B.DEEL):
                continue
            for jaar in B.leerjaren_van(b):
                for niveau in range(4):
                    with self.subTest(b.id, jaar=jaar, niveau=niveau):
                        try:
                            blad_ = B.maak(B.Keuze((b,), jaar, niveau, 10, 3))
                        except B.BladFout:
                            klein[b.id, jaar] = klein.get((b.id, jaar), 0) + 1
                            continue
                        self.assertGreater(blad_.aantal, 0)
                        self.assertLessEqual(blad_.aantal, 10)
                        self.assertEqual(B.van_code(blad_.code, BRONNEN), blad_)
                        html = pagina.html(B.met_voorbeeld(blad_))
                        boom = Boom()
                        boom.feed(html)
                        self.assertEqual((boom.fout, boom.open), ([], []))
                        for g in blad_.groepen:
                            self.assertNotRegex(g.opdracht, OP_SCHERM)
                            for i in g.items:
                                self.assertNotRegex(i.vorm.tekst, r"\b[Tt]yp\b|Enter|\bTab\b|gekleurde")
                                self.assertTrue(BV.antwoord(i.vraag))
        self.assertEqual({k: n for k, n in klein.items() if n == 4}, {}, "in dit leerjaar niets op papier, op geen enkel niveau")

    def test_een_gemengd_blad(self):
        for v in CU.VAKKEN:
            for jaar in "3456":
                with self.subTest(v.id, jaar=jaar):
                    b = blad(v.id, jaar, aantal=20)
                    self.assertEqual(b.aantal, 20)
                    self.assertGreaterEqual(len({g.naam for g in b.groepen}), 5)
                    self.assertEqual([i.nr for g in b.groepen for i in g.items], list(range(1, 21)))

    def test_geen_vraag_twee_keer(self):
        b = blad("wiskunde.hoofdrekenen", "3", aantal=30)
        sleutels = [i.vraag.sleutel for g in b.groepen for i in g.items]
        self.assertEqual(len(sleutels), len(set(sleutels)))

    def test_elke_invoer_is_beslist(self):
        """Een nieuwe soort invoer: beslis in kern/bladvorm.py hoe ze op papier staat."""
        soorten = {}
        for r in {r for b in PER_ONDERWERP for r in b.regels}:
            for jaar in B.leerjaren_van(B.Bron("x", "x", (r,))):
                for k in M.kenmerken(r, jaar, M.niveaus(r, jaar)[0]):
                    soorten.setdefault(k.vraag.invoer, []).append(bool(BV.vorm(k.vraag)))
        self.assertEqual({s for s, kan in soorten.items() if not any(kan)}, set())

    def test_stand(self):
        for id_, stand in (("wiskunde.hoofdrekenen.tafels", B.HEEL), ("wiskunde.tijd_geld_snelheid.klok", B.HEEL), ("wiskunde.meetkunde.hoeken", B.HEEL),
                           ("wiskunde.procenten.honderdveld", B.HEEL), ("wiskunde.meetkunde.schatkaart", B.HEEL), ("wiskunde.meetkunde.spiegelen", B.HEEL),
                           ("wiskunde.meten.oppervlakte_omtrek", B.HEEL), ("wiskunde.data.kans", B.HEEL), ("frans.lezen.geheugen", B.SCHERM)):
            self.assertEqual(B.stand(BRONNEN[id_]), stand, id_)
        with mock.patch.object(BV, "vorm", return_value=None):
            self.assertEqual(B.stand(BRONNEN["wiskunde.data.kans"]), B.LATER)

    def test_wat_niet_op_papier_kan_zegt_het(self):
        with mock.patch.object(BV, "vorm", return_value=None), self.assertRaisesRegex(B.BladFout, "nog niets op papier"):
            blad("wiskunde.procenten.honderdveld")


class TestDeCode(unittest.TestCase):
    def test_elke_bron_eigen_letters(self):
        self.assertEqual(len({B.bron_letters(i) for i in BRONNEN}), len(BRONNEN))

    def test_drie_bronnen_en_kleine_letters(self):
        namen = ("wiskunde.hoofdrekenen.tafels", "taal.spelling", "frans")
        b = B.maak(B.Keuze(tuple(BRONNEN[n] for n in namen), "6", 3, 30, B.LETTERS ** B.ZAAD - 1))
        self.assertEqual(B.van_code(b.code.lower().replace("-", " "), BRONNEN), b)

    def test_een_fout_in_de_code(self):
        code = blad().code
        for fout in ("", "ABC", code[:-1], code + "A", "O" + code[1:]):
            with self.subTest(fout), self.assertRaisesRegex(B.BladFout, "klopt niet"):
                B.van_code(fout, BRONNEN)
        letters = code.replace("-", "")
        for i in range(len(letters)):
            with self.subTest(i), self.assertRaises(B.BladFout):
                B.van_code(letters[:i] + ("A" if letters[i] != "A" else "B") + letters[i + 1:], BRONNEN)

    def test_een_nieuwere_versie_met_andere_vragen(self):
        b = blad()
        with mock.patch.object(B.A, "van_vraag", return_value="anders"), self.assertRaisesRegex(B.BladFout, "niet meer precies zo"):
            B.van_code(b.code, BRONNEN)


class TestVerfijnen(unittest.TestCase):
    """Fase 3: een zeef op dezelfde vragen, en het blad komt met zijn code precies terug."""
    TAFELS, PLUSMIN, KLOK = "wiskunde.hoofdrekenen.tafels", "wiskunde.hoofdrekenen.optellen_aftrekken", "wiskunde.tijd_geld_snelheid.klok"

    def maak(self, id_, jaar, niveau=1, aantal=15, fijn=()):
        b = B.maak(B.Keuze((BRONNEN[id_],), jaar, niveau, aantal, 7, fijn))
        self.assertEqual(B.van_code(b.code, BRONNEN), b)
        return b, [i.vraag for g in b.groepen for i in g.items]

    def test_deze_onderwerpen_en_niet_meer(self):
        wel = {b.id for b in PER_ONDERWERP if any(B.fijn_niveau(B.Keuze((b,), j)) for j in B.leerjaren_van(b))}
        self.assertEqual(len(wel), 17, wel)
        self.assertNotIn("frans.woordenschat.woordveld", wel)
        self.assertIsNone(B.fijn_niveau(B.Keuze((BRONNEN["wiskunde"],), "5")))          # een gemengd blad: niets te verfijnen
        self.assertEqual({b.id for b in PER_ONDERWERP if B.DRIL[0] in B.aantallen(B.Keuze((b,), "5"))}, {self.TAFELS, self.PLUSMIN})

    def test_elke_optie_in_elk_leerjaar(self):
        """Wat het scherm aanbiedt, geeft een blad met enkel vragen die passen."""
        for b in PER_ONDERWERP:
            for jaar in B.leerjaren_van(b):
                waar = B.fijn_niveau(B.Keuze((b,), jaar))
                if not waar:
                    continue
                alle, kan = V.keuzes(*waar), V.bestaan(*waar)
                self.assertLessEqual(len(alle), 3)
                for k, keus in enumerate(alle):
                    for i in kan[k]:
                        with self.subTest(b.id, jaar=jaar, optie=keus.opties[i].naam):
                            _, vragen = self.maak(b.id, jaar, aantal=10, fijn=tuple((i,) if n == k else () for n in range(len(alle))))
                            self.assertGreaterEqual(len(vragen), 5)
                            self.assertTrue(all(keus.opties[i].past(v) for v in vragen))

    def test_enkele_tafels_zonder_verhaaltjes(self):
        _, vragen = self.maak(self.TAFELS, "3", aantal=30, fijn=((5, 6), (1,)))
        self.assertEqual(len(vragen), 20)                                                # 2 tafels van 10, enkel delen: meer zijn er niet
        for v in vragen:
            self.assertRegex(v.tekst, r"^\d+ : [67] =$")

    def test_met_en_zonder_brug(self):
        for a, op, b, brug in ("28", "+", "5", True), ("23", "+", "5", False), ("52", "−", "7", True), ("57", "−", "2", False), ("1,5", "+", "0,5", True):
            a, b = (Decimal(x.replace(",", ".")) for x in (a, b))
            v = mock.Mock(data={"a": a, "b": b, "op": op}, antwoord=a + b if op == "+" else a - b)
            self.assertIs(V.met_brug(v), brug, (a, op, b))
        _, vragen = self.maak(self.PLUSMIN, "3", fijn=((0,), (0,), (0,)))
        for v in vragen:
            a, b = Decimal(v.data["a"]), Decimal(v.data["b"])
            self.assertTrue(a + b <= 100 and a % 10 + b % 10 < 10, v.tekst)

    def test_hele_uren(self):
        _, vragen = self.maak(self.KLOK, "3", fijn=((0,), (1,)))
        self.assertTrue(vragen and all(v.data["t"] % 60 == 0 and v.data["soort"] == "zetten" for v in vragen))

    def test_het_voorbeeld_past_ook(self):
        b, _ = self.maak(self.TAFELS, "4", fijn=((6,), ()))
        self.assertEqual({g.voorbeeld.vraag.data["tafel"] for g in B.met_voorbeeld(b).groepen}, {7})

    def test_een_gekozen_tekst(self):
        waar = B.fijn_niveau(B.Keuze((BRONNEN["taal.lezen.teksten"],), "5"))
        keus = V.keuzes(*waar)[0]
        b, vragen = self.maak("taal.lezen.teksten", "5", aantal=30, fijn=((8,),))
        self.assertEqual(b.verfijning, keus.opties[8].naam)
        self.assertEqual({v.data["tekst"] for v in vragen}, {keus.opties[8].tekst})
        self.assertEqual(pagina.html(b).count('class="tekst"'), 1)                       # de tekst staat er 1 keer op

    def test_korte_sommen(self):
        for id_, jaar, fijn in (self.TAFELS, "5", ()), (self.PLUSMIN, "3", ((), (0,), (1,))):
            b, vragen = self.maak(id_, jaar, aantal=100, fijn=fijn)
            html = pagina.html(b, B.STAPPEN)
            self.assertEqual(len(vragen), 100)
            self.assertTrue(all(i.vorm.soort == BV.KORT for g in b.groepen for i in g.items))
            self.assertIn("repeat(4,1fr)", html)
            self.assertNotIn("<small>", html)                                           # nooit stappen op een drilblad
        breed, _ = self.maak(self.PLUSMIN, "6", 3, 50)
        self.assertRegex(pagina.html(breed), r"repeat\([12],1fr\)")                     # grote getallen: minder kolommen

    def test_keuzes_die_niet_samengaan(self):
        with mock.patch.object(B.verfijnen, "zeef", return_value=lambda v: False), self.assertRaisesRegex(B.BladFout, "Verfijn wat minder"):
            self.maak(self.TAFELS, "5", fijn=((6,), ()))

    def test_een_ander_leerjaar(self):
        """Wat daar niet bestaat, valt weg."""
        lijst = afdrukken.Afdrukken(mock.Mock(), [])
        tafels = B.Keuze((BRONNEN[self.TAFELS],), "3", fijn=((0, 5), (1,)))
        self.assertEqual(lijst.pas_aan(tafels, leerjaar="6").fijn, ((5,), (1,)))         # geen tafel van 1 in het 6de
        self.assertEqual(lijst.pas_aan(B.Keuze(tafels.bronnen, "3"), leerjaar="6").fijn, ())
        tekst = B.Keuze((BRONNEN["taal.lezen.teksten"],), "3", fijn=((8,),))
        titels = [[o.naam for o in V.keuzes(*B.fijn_niveau(replace(tekst, leerjaar=j)))[0].opties] for j in "345"]
        for jaar, hier in zip("45", titels[1:]):                                        # dezelfde titel, of geen: nooit een andere tekst
            (nrs,) = lijst.pas_aan(tekst, leerjaar=jaar).fijn
            self.assertEqual([hier[i] for i in nrs], [t for t in hier if t == titels[0][8]])

    def test_de_letters_van_de_verfijning(self):
        regel = BRONNEN[self.TAFELS].regels[0]
        alle = V.keuzes(regel, "5", 1)
        for fijn in ((), ((0,), ()), (tuple(range(12)), (1,)), ((), (0,))):
            self.assertEqual(V.van_getal(alle, V.naar_getal(alle, fijn)), fijn)
        self.assertIsNone(V.van_getal(alle, V.naar_getal(alle, (tuple(range(12)), (1,))) + 1))
        for b in PER_ONDERWERP:                                                         # de grootste verfijning past in de letters
            for waar in filter(None, (B.fijn_niveau(B.Keuze((b,), j)) for j in B.leerjaren_van(b))):
                keuzes = V.keuzes(*waar)
                meest = tuple(tuple(range(len(k.opties))) if k.meer else (len(k.opties) - 1,) for k in keuzes)
                self.assertLess((V.naar_getal(keuzes, meest) + 1) * (len(B.DRIL) + 1), B.LETTERS ** B.FIJN)

    def test_een_fout_in_een_lange_code(self):
        letters = self.maak(self.TAFELS, "5", aantal=50, fijn=((6,), ()))[0].code.replace("-", "")
        for i in range(len(letters)):
            with self.subTest(i), self.assertRaises(B.BladFout):
                B.van_code(letters[:i] + ("A" if letters[i] != "A" else "B") + letters[i + 1:], BRONNEN)

    def test_een_gewoon_blad_houdt_zijn_code(self):
        """Een code van vóór 1.44.0 blijft werken: zonder verfijning verandert er niets aan."""
        self.assertEqual(len(blad(self.TAFELS).code.replace("-", "")), B.KOP + B.ZAAD + B.BRON + B.CONTROLE)
        self.assertEqual(blad(self.TAFELS, "5", 1, 15, 7).code, "5H22-29S6-ZXX")


class TestDePagina(unittest.TestCase):
    def test_het_antwoordblad(self):
        b = blad("wiskunde.cijferen", aantal=10)
        zonder, kort, alles = (pagina.html(b, a) for a in (B.GEEN, B.ANTWOORDEN, B.STAPPEN))
        self.assertNotIn("Antwoorden:", zonder)
        self.assertIn("Antwoorden:", kort)
        self.assertNotIn("<small>", kort)
        self.assertIn("<small>", alles)
        self.assertEqual(voorkant(kort), voorkant(alles))
        self.assertEqual(alles.count('<table class="blad">'), 2)      # het antwoordblad begint op een nieuwe bladzijde

    def test_geen_stappen_op_de_voorkant(self):
        b = blad("wiskunde.hoofdrekenen.tafels", aantal=20)
        voor = voorkant(pagina.html(b))
        self.assertNotIn("<small>", voor)
        for i in (i for g in b.groepen for i in g.items):
            self.assertNotIn(pagina._t(f"= {i.vraag.antwoord}"), voor)

    def test_bovenaan_en_onderaan(self):
        b = blad()
        html = pagina.html(b, groot=True)
        self.assertIn(f"<footer>{laars.svg()} {NAAM} · Solve It Now · {WEBADRES}</footer>", html)
        voor, achter = (x.split("</header>")[0] for x in html.split("<header>")[1:])
        for tekst in ("Logo", "Naam:", "Voornaam:", "Klas:", "Datum:"):
            self.assertIn(tekst, voor)
            self.assertNotIn(tekst, achter)
        self.assertTrue(b.code in voor and b.code in achter)            # zo hoort een antwoordblad altijd bij zijn blad
        self.assertIn("class=groot", html)
        self.assertNotRegex(html, r"https?://|<script|<link|<img")

    def test_tekst_is_veilig(self):
        self.assertEqual(pagina._t('<b>"3 < 4" & '), "&lt;b&gt;&quot;3 &lt; 4&quot; &amp; ")

    def test_genoeg_plaats_om_te_schrijven(self):
        """Een lijn is breed genoeg voor het langste antwoord in haar groep (een kind schrijft ongeveer 5 mm per letter), en alle lijnen
        in een groep zijn even breed: de lijn verraadt niets."""
        for id_ in ("wiskunde", "taal", "frans", "frans.lezen.naar_fr"):
            for g in blad(id_, "6", aantal=30).groepen:
                if g.items[0].vorm.soort in pagina.GAT_MINST:
                    breed = pagina._gat(g.items)
                    self.assertGreaterEqual(breed, 32)
                    for i in g.items:
                        nodig = 5 * len(BV.antwoord(i.vraag)) / max(1, i.vorm.tekst.count(BV.GAT))
                        self.assertGreaterEqual(breed, min(nodig, pagina.GAT_MEEST), i.vorm.tekst)

    def test_een_deling_krijgt_meer_plaats_dan_een_som(self):
        self.assertLess(pagina._ruimte("812 − 75 ="), pagina._ruimte("812 × 75 ="))
        self.assertLess(pagina._ruimte("812 × 75 ="), pagina._ruimte("812 : 7 ="))

    def test_grote_letters_minder_kolommen(self):
        item = blad("wiskunde.hoofdrekenen.tafels", "3").groepen[-1].items[0]
        som = replace(item, vorm=BV.Vorm(BV.KORT, "Reken uit.", f"38 + 66 + 62 = {BV.GAT}"))
        self.assertTrue(pagina._smal([som, som], 32))
        self.assertFalse(pagina._smal([som, som], 32, groot=True))
        self.assertFalse(pagina._smal([som, som], 55))          # een brede lijn: 1 kolom

    def test_een_voorbeeld_toont_ook_de_stukken(self):
        b = B.met_voorbeeld(blad("taal.zinsontleding.bouwen", "5"))
        self.assertRegex(pagina.html(b), r'Voorbeeld</b>[^/]*<div><span class="stuk">')

    def test_een_woord_vragen_is_geen_half_woord(self):
        """"Wat voor hoek is dat?" vraagt een antwoord; "Schrijf het hele woord." hoort bij r_men (a of aa?)."""
        vormen = [i for z in range(4) for g in blad("wiskunde.meetkunde.hoeken", aantal=30, zaad=z).groepen for i in g.items]
        self.assertNotIn("Schrijf het hele woord.", {i.vorm.opdracht for i in vormen})

    def test_voorbeeld_is_geen_vraag_van_het_blad(self):
        b = blad("wiskunde.hoofdrekenen.tafels", "3")
        vb = [g.voorbeeld for g in B.met_voorbeeld(b).groepen if g.voorbeeld]
        self.assertTrue(vb)
        self.assertTrue({v.vraag.sleutel for v in vb}.isdisjoint(i.vraag.sleutel for g in b.groepen for i in g.items))
        self.assertNotIn("Voorbeeld", pagina.html(b))


class TestTekeningen(unittest.TestCase):
    """Fase 2a: de klok, de getallenlijn, breukbalken en een rooster."""

    def vragen(self, id_, soort, jaar="5", niveau=1):
        r = BRONNEN[id_].regels[0]
        return [v for v in (M.maak(r, jaar, niveau, z) for z in range(300)) if v.data.get("soort") == soort]

    def test_elk_model_heeft_een_tekening(self):
        """Wat bladvorm.py als tekening meegeeft, kan papier/tekenen.py ook tekenen, de vraag en het antwoord."""
        gezien = set()
        for r in {r for b in PER_ONDERWERP for r in b.regels}:
            for jaar in B.leerjaren_van(B.Bron("x", "x", (r,))):
                for niveau in M.niveaus(r, jaar):
                    for k in M.kenmerken(r, jaar, niveau):
                        f = BV.vorm(k.vraag)
                        if f and "tekening" in f.extra:
                            for model in filter(None, (f.extra["tekening"], BV.opgelost(k.vraag))):
                                gezien.add(type(model))
                                self.assertIn("<svg", tekenen.svg(model))
        self.assertEqual(gezien, set(tekenen.TEKENAAR))

    def test_de_lege_klok_verraadt_niets(self):
        for v in self.vragen("wiskunde.tijd_geld_snelheid.klok", "zetten", "3"):
            f = BV.vorm(v)
            self.assertFalse(f.extra["tekening"].wijzers)
            self.assertNotIn("Zet de klok", f.tekst)
            self.assertEqual(BV.opgelost(v).minuten, v.antwoord)

    def test_de_wijzers_staan_juist(self):
        """Om 3 uur wijst de korte wijzer naar rechts en de lange naar boven."""
        _, _, delen = tekenen.TEKENAAR[Wijzerklok](Wijzerklok(180))
        kort, lang = [re.findall(r"[-\d.]+", d)[:4] for d in delen if "round" in d]
        midden = tekenen.KLOK / 2
        self.assertGreater(float(kort[2]), midden + 8)
        self.assertAlmostEqual(float(kort[3]), midden, 1)
        self.assertAlmostEqual(float(lang[2]), midden, 1)
        self.assertLess(float(lang[3]), midden - 15)

    def test_het_getal_ligt_op_een_streepje(self):
        """Op papier kan je niet inzoomen."""
        for niveau in range(4):
            for v in self.vragen("wiskunde.getallen.getallenlijn", "aanduiden", "6", niveau):
                f = BV.vorm(v)
                if f:
                    self.assertIn(v.antwoord, f.extra["tekening"].streepjes())
                    self.assertIsNone(f.extra["tekening"].pijl)
                    self.assertEqual(BV.opgelost(v).pijl, v.antwoord)

    def test_breukbalken(self):
        for v in self.vragen("wiskunde.breuken.herkennen", "arceren") + self.vragen("wiskunde.breuken.vereenvoudigen", "balk"):
            leeg, klaar = BV.vorm(v).extra["tekening"], BV.opgelost(v)
            self.assertEqual((leeg.teller, leeg.noemer), (0, klaar.noemer))
            self.assertEqual(Fraction(klaar.teller, klaar.noemer), v.antwoord)
        for v in self.vragen("wiskunde.breuken.zien", "som"):
            self.assertEqual(BV.vorm(v).extra["onder"].count(BV.GAT), 3)
            self.assertEqual(BV.opgelost(v).teller, v.antwoord * BV.opgelost(v).noemer)

    def test_de_uitleg_zegt_niets_over_het_scherm(self):
        for id_ in ("wiskunde.getallen.getallenlijn", "wiskunde.breuken", "wiskunde.tijd_geld_snelheid.klok", "wiskunde.meetkunde.spiegelen",
                    "wiskunde.meten.oppervlakte_omtrek"):
            for g in blad(id_, "5", 2, 30).groepen:
                for i in g.items:
                    for s in i.stappen:
                        self.assertNotRegex(s, r"Enter|zoom|Zet de noemer|Groen|aangeduid|↑|↓")

    def test_alles_wat_het_scherm_kan_kan_op_papier(self):
        """Behalve wat pas zin heeft op een scherm (Van buiten leren, Uit het geheugen, Snel gemengd)."""
        for b in PER_ONDERWERP:
            self.assertIn(B.stand(b), (B.HEEL, B.SCHERM), b.id)

    def test_figuren_met_echte_verhoudingen(self):
        """Even veel tekeningen als op het scherm, en elke figuur klopt met haar naam: het kind mag meten."""
        self.assertEqual({n: len(x) for n, x in BF.FIGUREN.items()}, {n: len(x) for n, x in figuren.TEKENINGEN.items()})
        self.assertEqual({n: len(x) for n, x in BF.LIJNEN.items()}, {n: len(x) for n, x in figuren.LIJNEN.items()})

        def zijden(f):
            return [(x2 - x1, y2 - y1) for (x1, y1), (x2, y2) in f.lijnen]

        def recht(f):
            z = zijden(f)
            return sum(ax * bx + ay * by == 0 for (ax, ay), (bx, by) in zip(z, z[1:] + z[:1]))

        def lengtes(f):
            return len({round(math.hypot(*z), 2) for z in zijden(f)})

        def evenwijdig(f):
            z = zijden(f)
            return sum(ax * by == ay * bx for i, (ax, ay) in enumerate(z) for bx, by in z[i + 1:])
        # (zijden, rechte hoeken, verschillende lengtes, evenwijdige paren)
        klopt = {"vierkant": (4, 4, 1, 2), "rechthoek": (4, 4, 2, 2), "rechthoekige driehoek": (3, 1, 3, 0), "gelijkbenige driehoek": (3, 0, 2, 0),
                 "parallellogram": (4, 0, 2, 2), "ruit": (4, 0, 1, 2)}
        for naam, verwacht in klopt.items():
            for f in BF.FIGUREN[naam]:
                self.assertEqual((len(f.lijnen), recht(f), lengtes(f), evenwijdig(f)), verwacht, naam)
        self.assertEqual([evenwijdig(f) for f in BF.FIGUREN["trapezium"]], [1, 1])
        self.assertEqual([len(BF.FIGUREN[n][0].lijnen) for n in ("vijfhoek", "zeshoek")], [5, 6])
        for naam, (ev, lood) in {figuren.EVENWIJDIG: (True, False), figuren.LOODRECHT: (False, True), figuren.GEEN: (False, False)}.items():
            for f in BF.LIJNEN[naam]:
                (a, b), (c, d) = zijden(f)
                self.assertEqual((a * d == b * c, a * c + b * d == 0), (ev, lood), naam)

    def test_ontvouwing_heeft_de_randen_van_6_vakjes(self):
        """6 vakjes aan elkaar: 24 randen, en 1 minder per rand die 2 vakjes delen."""
        for v in self.vragen("wiskunde.meetkunde.figuren", "ontvouwing", niveau=3):
            vast = v.model.vast
            gedeeld = sum((r, k + 1) in vast for r, k in vast) + sum((r + 1, k) in vast for r, k in vast)
            self.assertEqual(len(BF.voor(v).lijnen), 24 - gedeeld)

    def test_data_op_papier_zegt_hetzelfde(self):
        for niveau in range(4):
            for v in self.vragen("wiskunde.data.kans", "experiment", "6", niveau):
                self.assertEqual(sum(n for _, n in BF.voor(v).rijen), 20)
                self.assertIn("De computer trok 20 keer", BV.vorm(v).tekst)
            for v in self.vragen("wiskunde.data.grafieken", "staaf", "5", niveau) + self.vragen("wiskunde.data.grafieken", "lijn", "5", niveau):
                m = BV.vorm(v).extra["tekening"]
                self.assertEqual((m.soort, m.labels, m.waarden), (v.data["soort"], v.data["labels"], v.data["waarden"]))
        _, _, staven = tekenen.TEKENAAR[Diagram](Diagram("staaf", ["ma", "di"], [4, 8], 2))
        self.assertEqual([re.search(r'height="([\d.]+)"', d)[1] for d in staven if "<rect" in d], ["12.00", "24.00"])

    def test_de_schaal_wijst_juist(self):
        """De vulling van de maatbeker komt tot aan het streepje van de waarde."""
        m = Meetschaal("maatbeker", 0, 500, 100, 100, 300, "ml")
        _, _, delen = tekenen.TEKENAAR[Meetschaal](m)
        vol = float(re.search(r' y="([\d.]+)"', next(d for d in delen if "<rect" in d))[1])
        self.assertIn(f"M14.50 {vol:.2f}L", "".join(delen))

    def test_de_hoek_verraadt_niets(self):
        """Elke hoek krijgt een even groot vak; een rechte hoek krijgt geen ander teken."""
        self.assertEqual(len({tekenen.TEKENAAR[Hoek](Hoek(g))[:2] for g in range(5, 181, 5)}), 1)
        for v in self.vragen("wiskunde.meetkunde.hoeken", "vergelijk", "3"):
            self.assertEqual(BV.vorm(v).extra["onder"], f"Deze hoek {BV.GAT} een rechte hoek")

    def test_stippen(self):
        for v in self.vragen("wiskunde.vraagstukken.schatten_controleren", "aantal", "4"):
            self.assertEqual(tekenen.svg(BF.voor(v)).count("<circle"), v.data["n"])
            self.assertNotIn("seconden", BV.vorm(v).tekst)

    def test_tekeningen_staan_bij_elkaar_in_een_groep(self):
        g = next(g for z in range(20) for g in B.maak(B.Keuze((BRONNEN["wiskunde.data.grafieken"],), "5", 1, 30, z)).groepen
                 if len({"tekening" in i.vorm.extra for i in g.items}) == 2)
        met = ["tekening" in i.vorm.extra for i in g.items]
        self.assertEqual(met, sorted(met))
        self.assertEqual(pagina._groep(g, False, False).count("<h2>"), 1)

    def test_honderdveld(self):
        for v in self.vragen("wiskunde.procenten.honderdveld", "kleuren") + self.vragen("wiskunde.procenten.honderdveld", "kleuren_breuk", niveau=2):
            self.assertEqual((BV.vorm(v).extra["tekening"].gekleurd, len(BV.opgelost(v).gekleurd)), (set(), v.antwoord))

    def test_een_cm2_is_echt_een_cm2(self):
        """Het kind mag meten: 6 kolommen zijn 6 cm (en de rand), en de tekening past in haar kolom."""
        breed, _, delen = tekenen.TEKENAAR[Figuur](Figuur(4, 6, {(0, 0)}, {(1, 1)}))
        self.assertEqual((breed, sum('width="10.00" height="10.00"' in d for d in delen)), (61, 24))
        for niveau in range(4):
            for v in self.vragen("wiskunde.meten.oppervlakte_omtrek", "oppervlakte", "6", niveau):
                self.assertLessEqual(tekenen.breedte(v.model), 85)

    def test_het_kruisje_ligt_juist(self):
        """Op een kaart in het vakje, in een assenstelsel op de kruising; de vraag zelf toont het nooit."""
        for soort in ("aanduiden", "route", "assen_aanduiden", "assen_route"):
            for v in self.vragen("wiskunde.meetkunde.schatkaart", soort, "5", 2):
                nieuw = {p for p, t in BV.opgelost(v).punten.items() if t == "✘"}
                self.assertEqual([v.model.naam(*p) for p in nieuw], [v.antwoord])
                self.assertNotIn("✘", BV.vorm(v).extra["tekening"].punten.values())
                self.assertNotRegex(BV.vorm(v).tekst, "kruisje|Typ")
        with mock.patch.object(tekenen, "_punt", side_effect=lambda x, y, t: [f"{x:.1f} {y:.1f}"]):
            _, hoog, kaart = tekenen.TEKENAAR[Kaart](Kaart(6, 6, punten={(1, 1): "S"}))
            _, _, assen = tekenen.TEKENAAR[Kaart](Kaart(assen=3, punten={(0, 0): "S", (1, 2): "S"}))
        half = tekenen.PLEK / 2
        self.assertEqual(kaart[-1], f"{9 + half:.1f} {hoog - 7 - half:.1f}")
        self.assertEqual(assen[-2:], [f"{3 + 3 * tekenen.PLEK:.1f} {3 + 3 * tekenen.PLEK:.1f}", f"{3 + 4 * tekenen.PLEK:.1f} {3 + tekenen.PLEK:.1f}"])

    def test_spiegelen(self):
        """Het antwoord staat enkel op het antwoordblad, en ligt naast de gegeven figuur."""
        for soort in ("spiegel_v", "spiegel_h", "verschuiven"):
            for v in self.vragen("wiskunde.meetkunde.spiegelen", soort, niveau=2):
                klaar = BV.opgelost(v)
                self.assertFalse(BV.vorm(v).extra["tekening"].gekleurd)
                self.assertEqual(len(klaar.gekleurd), len(klaar.vast))
                self.assertFalse(klaar.gekleurd & klaar.vast)

    def test_tekeningen_naast_elkaar(self):
        for id_, klasse in (("wiskunde.meetkunde.spiegelen", " g2"), ("wiskunde.meetkunde.schatkaart", " g2"), ("wiskunde.procenten.honderdveld", " g2 g3")):
            for g in blad(id_, "5", 2, 30).groepen:
                if len(g.items) > 1 and "tekening" in g.items[0].vorm.extra:
                    self.assertEqual(pagina._kolommen(g.items, 32, False), klasse, id_)

    def test_een_korte_eenheid_blijft_bij_haar_lijn(self):
        self.assertIn('</span> °C</span>', pagina._t(f"Hoeveel is het? {BV.GAT} °C"))
        self.assertNotIn("heel", pagina._t(f"Ik {BV.GAT} naar school."))


def png(breed, hoog):
    return b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" + struct.pack(">II", breed, hoog) + b"\x08\0\0\0\0" + b"\0" * 20 + b"IEND\xaeB`\x82"


def jpg(breed, hoog):
    return (b"\xff\xd8\xff\xe0\0\x10JFIF" + b"\0" * 10 + b"\xff\xc4\0\x04\0\0" + b"\xff\xc2\0\x11\x08" + struct.pack(">HH", hoog, breed)
            + b"\0" * 30)


class TestLogo(unittest.TestCase):
    """Het logo staat in een vaste map; de eisen kijkt het programma na in het bestand zelf."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.docs = Path(tmp.name)
        self.map = LG.zet_klaar(self.docs)

    def test_de_map_met_de_eisen(self):
        tekst = (self.map / LG.LEES_MIJ).read_text(encoding="utf-8-sig")
        for eis in ("png of jpg", "480", "240", "1 MB"):
            self.assertIn(eis, tekst)
        self.assertIsNone(LG.zoek(self.docs))                           # enkel de uitleg: geen logo
        self.assertIsNone(LG.zoek(self.docs / "bestaat niet"))

    def test_een_goed_logo(self):
        for inhoud, soort in (png(480, 100), "png"), (png(240, 240), "png"), (jpg(600, 90), "jpeg"), (jpg(90, 900), "jpeg"):
            with self.subTest(soort, n=len(inhoud)):
                (self.map / "logo.png.png").write_bytes(inhoud)         # de naam telt niet: Windows verbergt .png
                logo = LG.zoek(self.docs)
                self.assertEqual(logo.soort, soort)
                html = pagina.html(blad(), logo=logo)
                self.assertIn(f'src="data:image/{soort};base64,', html)
                self.assertNotIn(">Logo</div>", html)
                self.assertNotRegex(html, r"https?://|<script|<link")

    def test_elke_eis(self):
        for inhoud, wat in ((b"<svg onload=alert(1)>", "geen png of jpg"), (b"", "geen png of jpg"), (png(400, 200), "400 × 200"), (jpg(100, 100), "100 × 100"),
                            (png(900, 900)[:30], "beschadigd"), (b"\xff\xd8\xff", "beschadigd"), (b"\xff\xd8\xff\xe0\0\0" * 9, "beschadigd"),
                            (png(900, 900) + b"\0" * LG.MEEST, "1 MB")):
            with self.subTest(wat, inhoud=inhoud[:12]):
                (self.map / "school.png").write_bytes(inhoud)
                with self.assertRaisesRegex(LG.LogoFout, wat):
                    LG.zoek(self.docs)

    def test_twee_logos(self):
        for naam in ("a.png", "b.png", "desktop.ini", ".verborgen"):
            (self.map / naam).write_bytes(png(500, 500))
        with self.assertRaisesRegex(LG.LogoFout, "2 bestanden"):
            LG.zoek(self.docs)


class TestOpenen(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.map = Path(tmp.name)

    def test_bewaren(self):
        pad = openen.bewaar(self.map / "nieuw", "ABCD", "é")
        self.assertEqual(openen.bewaar(self.map / "nieuw", "ABCD", "ë"), pad)
        self.assertEqual(pad.read_text(encoding="utf-8"), "ë")

    def test_linux_zonder_bureaublad(self):
        with mock.patch("sys.platform", "linux"), mock.patch.dict(os.environ, {"DISPLAY": "", "WAYLAND_DISPLAY": ""}), \
                mock.patch("shutil.which", return_value="/usr/bin/xdg-open"), mock.patch("subprocess.Popen") as start:
            self.assertFalse(openen.toon(self.map / "a.html"))
            start.assert_not_called()
            os.environ["DISPLAY"] = ":0"
            self.assertTrue(openen.toon(self.map / "a.html"))

    def test_windows(self):
        with mock.patch("sys.platform", "win32"), mock.patch("webbrowser.open", return_value=True) as open_:
            self.assertTrue(openen.toon(self.map / "a.html"))
            self.assertTrue(open_.call_args[0][0].startswith("file://"))
        with mock.patch("sys.platform", "win32"), mock.patch("webbrowser.open", side_effect=OSError):
            self.assertFalse(openen.toon(self.map / "a.html"))

    def test_een_bestand_in_zijn_map(self):
        """Op Windows is het bestand aangeduid; elders, of als dat niet lukt, gaat de map open."""
        pad = self.map / "een map" / "a.zip"
        with mock.patch("sys.platform", "win32"), mock.patch("subprocess.Popen") as start:
            self.assertTrue(openen.toon_in_map(pad))
            self.assertEqual(start.call_args[0][0], f'explorer.exe /select,"{pad.absolute()}"')
            start.side_effect = OSError
            with mock.patch.object(openen, "toon", return_value=True) as toon:
                self.assertTrue(openen.toon_in_map(pad))
                toon.assert_called_once_with(pad.parent)
        with mock.patch("sys.platform", "linux"), mock.patch.object(openen, "toon", return_value=True) as toon:
            self.assertTrue(openen.toon_in_map(pad))
            toon.assert_called_once_with(pad.parent)


class TestSchermen(test_ouder.OuderBasis):
    NAAR = [OK, "3", *WW, OK, "9"]          # Ouder/leraar › Afdrukken

    def setUp(self):
        super().setUp()
        toon = mock.patch.object(afdrukken.openen, "toon", return_value=True)
        self.toon = toon.start()
        self.addCleanup(toon.stop)

    def bladen(self):
        return list(Path(self.docs.name).rglob("blad-*.html"))

    def test_een_onderwerp(self):
        o = self.met_wachtwoord(("Test", "4"))
        scherm, _ = self.speel([*self.NAAR, "1", "2", "1", OK, "o", OK, *[ESC] * 6], opslag=o)
        self.assertEqual(len(self.bladen()), 1)
        self.assertEqual(self.toon.call_count, 2)                      # gemaakt, en met O nog eens geopend
        html = self.bladen()[0].read_text(encoding="utf-8")
        self.assertIn("4de leerjaar", html)                            # het leerjaar van het kind staat klaar
        self.assertIn("Antwoorden:", html)
        self.assertTrue(self.ergens(scherm, "✔ Het blad opent in de browser."))

    def test_het_gemengde_blad_met_andere_keuzes(self):
        o = self.met_wachtwoord(("Test", "5"))
        # Wiskunde, gemengd: leerjaar, hoe moeilijk, aantal, letters, voorbeeld, antwoordblad 2 keer (= geen)
        self.speel([*self.NAAR, "4", *[NEER, OK] * 6, OK, NEER, OK, *[ESC] * 5], opslag=o)
        html = self.bladen()[0].read_text(encoding="utf-8")
        for tekst in ("Wiskunde, gemengd", "6de leerjaar", "class=groot", "Voorbeeld"):
            self.assertIn(tekst, html)
        self.assertNotIn("Antwoorden:", html)

    def test_verfijnen(self):
        """Hoofdrekenen, Tafels: 3 keer naar de korte sommen, dan Verfijnen: tafels van 6 en 7, enkel delen."""
        o = self.met_wachtwoord(("Test", "5"))
        # van Maak naar Leerjaar, Moeilijk, Aantal vragen: 15, 20, 30, 50 korte sommen
        kies = [NEER, OK, OK, *[NEER] * 4, " ", NEER, " ", OK, NEER, OK, OK, NEER, OK]
        scherm, _ = self.speel([*self.NAAR, "1", *self.menu_naar("Hoofdrekenen"), *self.onderwerp("Hoofdrekenen", "Tafels"),
                                *[NEER] * 3, *[OK] * 3, *kies, *[NEER] * 4, OK, OK, *[ESC] * 6], opslag=o)
        html = self.bladen()[0].read_text(encoding="utf-8")
        for tekst in ("tafels van 6 en 7 · delen", "class=\"g dril"):
            self.assertIn(tekst, html)
        self.assertTrue(self.ergens(scherm, "alleen de antwoorden, op een aparte bladzijde"))
        self.assertTrue(self.ergens(scherm, "Er zijn met deze keuzes maar 38 verschillende vragen"))

    def menu_naar(self, domein):
        vak = CU.VAKKEN[0]
        return [str([d.label for d in vak.domeinen if CU.bladen(d)].index(domein) + 1)]

    def onderwerp(self, domein, naam):
        d = next(d for d in CU.VAKKEN[0].domeinen if d.label == domein)
        return [str([label for label, _ in CU.bladen(d)].index(naam) + 1)]

    def test_een_tekst_kiezen(self):
        """Taal, Lezen: Verfijnen, Welke tekst, Meer teksten, dan de 2de op de 2de bladzijde."""
        o = self.met_wachtwoord(("Test", "5"))
        app = mock.Mock()
        lijst = afdrukken.Afdrukken(mock.Mock(app=app, s=mock.Mock(), o=o), [])
        keus = V.keuzes(*B.fijn_niveau(B.Keuze((BRONNEN["taal.lezen.teksten"],), "5")))[0]
        lijst.s.menu.side_effect = [9, 2]
        self.assertEqual(lijst.kies_optie([], keus, tuple(range(len(keus.opties))), ()), (9,))
        for aanroep in lijst.s.menu.call_args_list:
            self.assertLessEqual(len(aanroep.args[2]), CU.MAX_PER_MENU)
        lijst.s.menu.side_effect = [0]
        self.assertEqual(lijst.kies_optie([], keus, tuple(range(len(keus.opties))), (9,)), ())

    def test_opnieuw_met_de_code(self):
        o = self.met_wachtwoord(("Test", "5"))
        code = blad().code
        self.speel([*self.NAAR, "8", *code.lower(), OK, OK, OK, *[ESC] * 5], opslag=o)
        self.assertEqual([p.name for p in self.bladen()], [f"blad-{code}.html"])
        scherm, _ = self.speel([*self.NAAR, "8", "1", *"fout", OK, OK, *[ESC] * 5], opslag=o)
        self.assertTrue(self.ergens(scherm, "Deze code klopt niet"))

    def test_het_logo(self):
        """Het scherm zegt waar het logo hoort, of het goed is, en wat er scheelt. Een fout logo houdt het blad niet tegen."""
        o = self.met_wachtwoord(("Test", "5"))
        naar = [*self.NAAR, "4", OK, OK, *[ESC] * 5]
        scherm, _ = self.speel(naar, opslag=o)
        self.assertTrue(self.ergens(scherm, "Zet het in deze map"))
        logo = Path(self.docs.name) / LG.MAP / "school.png"
        logo.write_bytes(png(200, 90))
        scherm, _ = self.speel(naar, opslag=o)
        self.assertTrue(self.ergens(scherm, "! Het logo staat er niet op. Je logo is 200 × 90 beeldpunten."))
        self.assertTrue(self.ergens(scherm, "✔ Het blad opent in de browser."))
        logo.write_bytes(png(800, 300))
        voor = set(self.bladen())
        scherm, _ = self.speel(naar, opslag=o)
        self.assertTrue(self.ergens(scherm, "✔ Het logo van de school staat op elk blad."))
        (nieuw,) = set(self.bladen()) - voor
        self.assertIn("data:image/png;base64,", nieuw.read_text(encoding="utf-8"))

    def test_de_code_kopieren(self):
        """C, of een klik op de code of de knop: 1 keer dezelfde weg."""
        o = self.met_wachtwoord(("Test", "5"))
        with mock.patch.object(afdrukken.klembord, "kopieer", return_value=True) as kopieer:
            scherm, _ = self.speel([*self.NAAR, "4", OK, "c", ("klik_op", ("code",)), OK, *[ESC] * 5], opslag=o)
        self.assertEqual([k.args[0] for k in kopieer.call_args_list], [B.gemaakt(o)[0][0]] * 2)
        self.assertTrue(self.ergens(scherm, "✔ De code staat op het klembord."))
        with mock.patch.object(afdrukken.klembord, "kopieer", return_value=False):
            scherm, _ = self.speel([*self.NAAR, "4", OK, "c", OK, *[ESC] * 5], opslag=o)
        self.assertTrue(self.ergens(scherm, "! Het klembord werkt niet"))

    def test_een_gemaakt_blad_staat_in_de_lijst(self):
        """Een blad opnieuw: zonder de code te typen precies hetzelfde blad, en het blijft 1 regel."""
        o = self.met_wachtwoord(("Test", "5"))
        self.speel([*self.NAAR, "4", OK, OK, *[ESC] * 5], opslag=o)
        (code, _, wat), = B.gemaakt(o)
        self.assertEqual(wat, "Wiskunde, gemengd · 5de leerjaar · 15 vragen")
        eerste = self.bladen()[0].read_text(encoding="utf-8")
        self.bladen()[0].unlink()
        scherm, _ = self.speel([*self.NAAR, "8", "2", OK, OK, *[ESC] * 5], opslag=o)
        self.assertTrue(self.ergens(scherm, code))
        self.assertEqual([p.read_text(encoding="utf-8") for p in self.bladen()], [eerste])
        self.assertEqual(len(B.gemaakt(o)), 1)
        o.zet_algemeen(B.GEMAAKT + "KAPOT", "{")                       # een kapotte regel houdt de lijst niet tegen
        self.assertEqual(len(B.gemaakt(o)), 1)

    def test_geen_browser_dan_toont_het_scherm_waar(self):
        self.toon.return_value = False
        o = self.met_wachtwoord(("Test", "5"))
        scherm, _ = self.speel([*self.NAAR, "4", OK, OK, *[ESC] * 5], opslag=o)
        self.assertTrue(self.ergens(scherm, "Open dit bestand in een browser"))
        self.assertTrue(self.ergens(scherm, "Afdrukken"))

    def test_de_map_kan_niet_geschreven_worden(self):
        o = self.met_wachtwoord(("Test", "5"))
        with mock.patch.object(afdrukken.openen, "bewaar", side_effect=PermissionError(13, "Geen toegang")):
            scherm, _ = self.speel([*self.NAAR, "4", OK, *[ESC] * 5], opslag=o)
        self.assertTrue(self.ergens(scherm, "Het blad kan niet bewaard worden: Geen toegang."))

    def test_wat_nog_niet_kan_staat_grijs(self):
        o = self.met_wachtwoord(("Test", "5"))
        wiskunde = [d.id for d in CU.VAKKEN[0].domeinen if CU.bladen(d)]
        nr = wiskunde.index("wiskunde.procenten") + 1
        with mock.patch.object(afdrukken.B, "stand", side_effect=lambda b: B.LATER if "honderdveld" in b.id else B.HEEL):
            scherm, _ = self.speel([*self.NAAR, "1", str(nr), *[ESC] * 6], opslag=o)
        self.assertTrue(self.ergens(scherm, "nog niet op papier"))

    def test_moeilijk(self):
        o = self.met_wachtwoord(("Test", "4"))
        kind = o.kinderen()[0]
        scherm, _ = self.speel([*self.NAAR, "7", "1", OK, *[ESC] * 5], opslag=o)
        self.assertTrue(self.ergens(scherm, "oefende nog niet genoeg"))
        t = BRONNEN["wiskunde.hoofdrekenen.tafels"].regels[0]
        with Sessie(o, kind.id, "vrij", t.vaardigheid, "4") as ses:
            for i in range(6):
                v = M.maak(t, "4", M.NORMAAL, i)
                ses.antwoord(v.sleutel, v.tekst, "0", i < 2)
        lijst = B.moeilijk(o, kind, PER_ONDERWERP)
        self.assertEqual([(b.id, juist, n) for b, juist, n in lijst], [("wiskunde.hoofdrekenen.tafels", 2, 6)])
        self.speel([*self.NAAR, "7", "1", OK, OK, *[ESC] * 5], opslag=o)
        self.assertIn("Tafels", self.bladen()[0].read_text(encoding="utf-8"))

    def test_in_de_demo_wordt_niets_bewaard(self):
        o = self.met_wachtwoord(("Test", "5"))
        with mock.patch("leeravontuur.terminal.schermen.ouder.Ouderdeel.mag_bewaren", return_value=False):
            self.speel([*self.NAAR, "4", OK, *[ESC] * 5], opslag=o)
        self.assertEqual(self.bladen(), [])

    def menulengte(self, toetsen, o):
        """Hoeveel keuzes het menu Ouder/leraar heeft."""
        gezien, echt = [], Scherm.menu

        def menu(s, kr, vraag, opties, *a, **k):
            if kr[-1] == "Ouder/leraar":
                gezien.append(len(opties))
            return echt(s, kr, vraag, opties, *a, **k)
        with mock.patch.object(Scherm, "menu", menu):
            scherm, _ = self.speel(toetsen, opslag=o)
        self.assertTrue(gezien)
        return max(gezien), scherm

    def test_het_menu_blijft_binnen_tien(self):
        o = self.met_wachtwoord(("Test", "5"))
        self.assertEqual(self.menulengte([OK, "3", *WW, OK, ESC, ESC], o)[0], 10)
        with mock.patch.object(licentie, "ACTIEF", True):      # met Licentie erbij: zonder Sluiten
            n, scherm = self.menulengte(["3", *WW, OK, "9", "4", OK, *[ESC] * 5], o)
        self.assertEqual(n, 10)
        self.assertTrue(self.ergens(scherm, "is een geldige licentie nodig"))
        self.assertEqual(self.bladen(), [])


if __name__ == "__main__":
    unittest.main()
