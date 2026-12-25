"""Kijk, Probeer en vervagen bij kaartjes: Frans, Bijzondere vormen, Woordenschat en Zinsontleding (werk/leerstof.md, vorm B en D;
kern/kaart_les.py)."""

import curses
import itertools
import random
import unittest
from types import SimpleNamespace
from unittest import mock

try:
    from .test_schermen import ESC, OK, Basis, hm, leerstof_vak, menu_onderwerp, naar, vaste_vraag
except ImportError:
    from test_schermen import ESC, OK, Basis, hm, leerstof_vak, menu_onderwerp, naar, vaste_vraag

from leeravontuur.kern import catalogus, les as L, licht
from leeravontuur.kern import vervagen as V
from leeravontuur.kern.frans import taalniveau as FT
from leeravontuur.kern.kaartjes import Kaartjes, juiste
from leeravontuur.kern.leerjaren import LEERJAREN
from leeravontuur.kern.sessie import Sessie
from leeravontuur.kern.taal.bijzondere_les import eerste_stuk
from leeravontuur.terminal import curriculum as CU
from leeravontuur.terminal.scherm import TAAL
from leeravontuur.terminal.schermen import les as schermles

KAARTJES = [o for o in catalogus.ONDERWERPEN.values() if isinstance(o, Kaartjes) and o.les and o.steun]   # zonder steun: test_les_onthouden.py
ZONDER_LES = {"gesprek", "lang"}      # een gesprekje heeft geen regel, een lange zin past niet: alleen een geheugensteuntje


def alle_voorbeelden():
    """(onderwerp, leerjaar, kaartje, Voorbeeld) voor elk kaartje dat een kind kan krijgen."""
    for o in KAARTJES:
        for jaar in LEERJAREN:
            p = o.parameters(o.jaar_voor(jaar))
            for k in o.kaartjes(p):
                if k["soort"] not in ZONDER_LES:
                    k = o.voor_niveau(k, p)
                    v = o.vraag(k, random.Random(1))
                    yield o, jaar, k, L.Voorbeeld(v, o.les_regels(v, p), wat=o.les_wat)


class TestKern(unittest.TestCase):
    def test_wie_meedoet(self):
        self.assertEqual({o.id for o in KAARTJES}, {
            "taal.werkwoordspelling.bijzonder", "taal.zinsontleding.soorten", "taal.zinsontleding.verbinden", "taal.woordenschat.woorden_maken",
            "taal.woordenschat.woordenboek", "frans.zinnen.bouwen", *(f"frans.{x}" for x in (
            "lidwoorden.lidwoord", "lidwoorden.deel", "lidwoorden.samen", "lidwoorden.bijvoeglijk", "lidwoorden.structuren", "lidwoorden.markeerders",
            "voornaamwoorden.onderwerp", "voornaamwoorden.beklemtoond", "voornaamwoorden.bezittelijk", "voornaamwoorden.aanwijzend",
            "voornaamwoorden.vragend", "voornaamwoorden.lijdend", "zinnen.ontkennen", "zinnen.vragen", "zinnen.antwoorden", "zinnen.verbinden"))})

    def test_elke_soort_heeft_een_les_en_een_geheugensteuntje(self):
        for o in KAARTJES:
            soorten = {s for jaar in LEERJAREN for s in o.parameters(o.jaar_voor(jaar))["soorten"]}
            self.assertEqual(set(o.steun), soorten, o.id)
            self.assertEqual({r for s in o.les for r in (s if isinstance(s, tuple) else (s,))}, soorten - ZONDER_LES, o.id)

    def test_elk_kaartje_klopt(self):
        """De stappen zijn te kiezen of te typen, ze staan in de keuzes, en de laatste regel is het juiste antwoord."""
        for o, jaar, k, vb in alle_voorbeelden():
            with self.subTest(o=o.id, jaar=jaar, kaartje=k["id"]):
                self.assertGreater(len(vb.regels), 1)
                for r in vb.regels[1:]:
                    self.assertTrue(r.gat and r.uitleg and r.hint)
                    self.assertEqual(r.kijk_na(r.getal), "")
                    if r.keuzes:
                        self.assertIn(r.getal, r.keuzes)
                        self.assertEqual(len(set(r.keuzes)), len(r.keuzes))
                        self.assertLessEqual(len(r.keuzes), len(schermles.LETTERS))
                if o.id == "frans.zinnen.bouwen":
                    self.assertEqual(vb.regels[-1].tekst, " ".join(k["juist"]))
                elif o.id != "frans.lidwoorden.markeerders":
                    self.assertEqual(vb.regels[-1].getal, vb.vraag.antwoord if vb.vraag.invoer == "meerkeuze" else juiste(k)[0])

    def test_elk_voorbeeld_past_op_het_kleinste_scherm(self):
        for o, _, k, vb in alle_voorbeelden():
            ux = schermles.Les.uitleg_x(SimpleNamespace(voorbeeld=vb, invullen=L.Invullen(vb)))
            for r in vb.regels[1:]:
                self.assertLess(5 + 2 + len(r.tekst), ux, r.tekst)
                for uitleg in (r.uitleg, r.hint):
                    self.assertLessEqual(len(schermles.breek(uitleg, 120 - 4 - ux)), 2, (k["id"], uitleg))
            self.assertLessEqual(5 + schermles.RIJ_H * len(vb.regels) + max(len(r.keuzes) for r in vb.regels) + 1, 28, (o.id, k["id"]))

    def test_dezelfde_stappen_geven_hetzelfde_antwoord(self):
        """Een regel die niet volstaat, is geen regel: bij de lidwoorden en de voornaamwoorden mogen 2 kaartjes met dezelfde
        stappen nooit een ander antwoord hebben."""
        for o in KAARTJES:
            if not o.id.startswith("frans.voornaamwoorden.") and o.id not in ("frans.lidwoorden.lidwoord", "frans.lidwoorden.deel", "frans.lidwoorden.samen"):
                continue
            gezien = {}
            for k in o.alle():
                if o.id.endswith("lijdend") and k["soort"] == "plaats":
                    continue
                stappen = (k["soort"], *(r.getal for r in o_stappen(o, k)))
                eerste = gezien.setdefault(stappen, k)
                self.assertEqual(juiste(eerste)[0].lower(), juiste(k)[0].lower(), (o.id, eerste["id"], k["id"], stappen))

    def test_bijvoeglijk_getal(self):
        """Eén of meer volgt uit de zin, ook als het woord zelf niet verandert (gris, vieux, orange)."""
        o = catalogus.ONDERWERPEN["frans.lidwoorden.bijvoeglijk"]
        meer = {k["zin"]: o_stappen(o, k)[1].getal for k in o.alle() if k["soort"] != "plaats"}
        for zin, getal in (("Le ciel est ___.", "één"), ("un ___ cheval", "één"), ("des chaussettes ___", "meer dan één"), ("Les murs sont ___.", "meer dan één")):
            self.assertEqual(meer[zin], getal, zin)

    def test_eerste_stuk_van_een_scheidbaar_werkwoord(self):
        for k in catalogus.ONDERWERPEN["taal.werkwoordspelling.bijzonder"].alle():
            if k["soort"] != "bijv":
                self.assertTrue(k["ww"].startswith(eerste_stuk(k)) and k["ww"] != eerste_stuk(k), k["id"])

    def test_het_blad_zonder_voorbeelden(self):
        """Het korte blad heeft het kopje van elke vraag (zo vindt het licht het juiste stuk) en is niet langer."""
        for o in KAARTJES:
            brief = o.spiekbrief()
            self.assertLessEqual(len(o.blad_kort), len(brief), o.id)
            for k in o.alle():
                v = o.vraag(k, random.Random(1))
                ls = V.Leerstof(o, v, V.GATEN)
                kort = ls.blad(brief)
                if o.blad_kort:
                    self.assertEqual(kort, list(o.blad_kort))
                self.assertFalse([t for t, rol in kort if rol == "dim" or t.endswith(":") and not o.blad_kort and (t, "") not in brief])
                self.assertIsNotNone(licht.nummers(o, v, kort, licht.ALTIJD)[0], (o.id, k["soort"]))
                ls.spiek()
                self.assertEqual(ls.blad(brief), brief)


def o_stappen(o, k):
    """De stappen zonder de vraag en het antwoord."""
    regels = o.les_regels(o.vraag(k, random.Random(1)), {**o.parameters("6"), "soorten": sorted({x["soort"] for x in o.alle()})})
    return regels[1:-1]


class TestScherm(Basis):
    def test_probeer_tot_het_einde(self):
        """In het menu Leerstof, bij elk onderwerp: kiezen en typen tot alles klopt. Er wordt niets bewaard."""
        for o in KAARTJES:
            v = L.voorbeeld(o, next(iter(o.les)), "6", None, random.Random(3))
            toetsen = []
            for r in (r for r in v.regels if r.gat):
                toetsen += [schermles.LETTERS[r.keuzes.index(r.getal)], OK] if r.keuzes else [*r.getal, OK]
            d = CU.domein_van(menu_onderwerp(o.id))
            vak = CU.vak_van(d)
            pad = [OK, OK, hm("Leerstof"), *leerstof_vak(vak), str([x for x in vak.domeinen if any(m.spiek for m in x.onderwerpen)].index(d) + 1)]
            menu = self.speel(pad, opslag=self.opslag(("Test", "6")))[0].laatste
            plek = next(r.split(".")[0].strip("│▸► ") for r in menu.splitlines() if f". {o.naam}" in r)
            with mock.patch.object(schermles.L, "voorbeeld", return_value=v):
                scherm, app = self.speel([*pad, plek, "1", "p", *toetsen], opslag=self.opslag(("Test", "6")))
            self.assertIn("✔ " + L.ALLES_JUIST, scherm.laatste, o.id)
            self.assertEqual(app.opslag.recente_antwoorden(app.kind.id, o.id, 5), [])

    def test_vervagen_naast_een_vraag(self):
        """Makkelijk: Nederlands. Moeilijk: het geheugensteuntje in het Frans, en F4 toont het Nederlands."""
        o = catalogus.ONDERWERPEN["frans.lidwoorden.lidwoord"]
        v = o.vraag(next(k for k in o.alle() if k["soort"] == "bepaald" and k["leerjaar"] <= 5), random.Random(1))
        nl = o.steun["bepaald"]
        for niveau, toetsen, tekst in (((curses.KEY_UP, OK), [], nl), ((curses.KEY_DOWN, OK), [], FT.frans_van(nl)), ((curses.KEY_DOWN, OK), [TAAL], nl)):
            opslag = self.opslag(("Test", "5"))
            Sessie(opslag, opslag.kinderen()[0].id, "reeks", o.id, "5").antwoord(
                "x", "x", "1", True, hulp=True, extra={"ls_soort": "bepaald", "ls_stap": V.STEUN}, leerjaar="5")   # met hulp: telt niet mee voor het vervagen
            with mock.patch.object(o, "maak", vaste_vraag(o, itertools.repeat(v))):
                scherm, _ = self.speel([*naar(o.id, "Enter", niveau=None), *niveau, *toetsen, ESC, ESC, ESC], opslag=opslag, hoogte=40)
            self.assertTrue(any(tekst[:30] in b for b in scherm.beelden), (niveau, tekst))


if __name__ == "__main__":
    unittest.main()
