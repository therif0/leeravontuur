"""Kijk, Probeer en vervagen bij regels (Spelling; werk/leerstof.md, vorm B): kern/taal/spelling_les.py."""

import curses
import json
import random
import unittest
from types import SimpleNamespace
from unittest import mock

try:
    from .test_schermen import ESC, OK, Basis, hm, naar
except ImportError:
    from test_schermen import ESC, OK, Basis, hm, naar

from leeravontuur.kern import catalogus, les as L
from leeravontuur.kern import vervagen as V
from leeravontuur.kern.leerjaren import LEERJAREN
from leeravontuur.kern.sessie import Sessie
from leeravontuur.kern.taal import spelling as SP
from leeravontuur.terminal.scherm import HULP
from leeravontuur.terminal.schermen import les as schermles

# ei/ij en au/ou: tests/test_les_onthouden.py; Werkwoordspelling: tests/test_les_werkwoorden.py; hoofdletters en leestekens (een zin): tests/test_les_zinnen.py
REGELS = [o for o in catalogus.ONDERWERPEN.values() if o.steun and isinstance(o, SP.Spelling) and not o.alleen_zin]


def alle_voorbeelden():
    """(onderwerp, leerjaar, het woord uit de lijst, Voorbeeld) voor elk woord dat een kind kan krijgen."""
    for o in REGELS:
        for jaar in LEERJAREN:
            p = o.parameters(o.jaar_voor(jaar))
            for w in o.woorden(p):
                if w["regel"] not in ONTHOUDEN:
                    v = o.vraag(w, o.les_vraagvorm(w), p, random.Random(1))
                    yield o, jaar, w, L.Voorbeeld(v, o.les_regels(v, p), wat=o.les_wat)


ONTHOUDEN = {"ch", "grieks"}    # geen regel (pech, chaos): zo'n woord heeft geen les


class TestKern(unittest.TestCase):
    def test_wie_meedoet(self):
        self.assertEqual([o.id for o in REGELS], [f"taal.spelling.{x}" for x in ("meervoud", "verkleinwoord", "lettergreep", "eindletters",
                                                                             "doffe_klank", "tekens", "leenwoorden")])

    def test_elke_regel_heeft_een_les(self):
        for o in REGELS:
            regels = {w["regel"] for w in SP.lijst(o.soort)}
            self.assertEqual({r for s in o.les for r in (s if isinstance(s, tuple) else (s,))}, regels - ONTHOUDEN)
            self.assertEqual(set(o.steun), regels)

    def test_elk_woord_klopt(self):
        for o, jaar, w, vb in alle_voorbeelden():
            with self.subTest(o=o.id, jaar=jaar, woord=SP.juist(w)):
                vraag, kijk, regel, woord = vb.regels
                self.assertNotIn(SP.juist(w), vraag.tekst.split())
                self.assertGreater(len(regel.keuzes), 1)
                self.assertIn(regel.getal, regel.keuzes)
                self.assertEqual(len(regel.keuzes), len(set(regel.keuzes)))
                self.assertLessEqual(len(regel.keuzes), len(schermles.LETTERS))
                self.assertEqual(woord.getal, SP.juist(w))
                if kijk.gat:                                               # twee honden: het kind maakt het woord zelf langer
                    self.assertEqual(kijk.getal, w["verlengd"])
                elif w["regel"] not in ("initiaal", "letterwoord"):        # daar staan de 2 schrijfwijzen er: c.d. of cd
                    self.assertNotIn(SP.juist(w), kijk.tekst)              # wat je ziet, verklapt het woord niet
                self.assertEqual(regel.kijk_na(regel.getal), "")
                for fout in set(regel.keuzes) - {regel.getal}:
                    self.assertEqual(regel.kijk_na(fout), L.KIJK_ERBOVEN)
                self.assertEqual(woord.kijk_na(SP.juist(w).upper()), "")
                for fout, _ in SP.foute_vormen(o.soort, w):
                    if L._kaal(fout, True) != L._kaal(SP.juist(w), True):  # een vergeten trema telt hier niet
                        self.assertEqual(woord.kijk_na(fout), L.KIJK_ERBOVEN, fout)

    def test_elk_voorbeeld_past_op_het_kleinste_scherm(self):
        for o, _, _, vb in alle_voorbeelden():
            inv = L.Invullen(vb)
            ux = schermles.Les.uitleg_x(SimpleNamespace(voorbeeld=vb, invullen=inv))
            for r in vb.regels[1:]:
                self.assertLess(5 + 2 + len(r.tekst), ux, r.tekst)
                self.assertLessEqual(len(schermles.breek(r.uitleg, 120 - 4 - ux)), 2)
            self.assertLessEqual(5 + schermles.RIJ_H * len(vb.regels) + len(vb.regels[2].keuzes) + 1, 28)

    def test_een_les_houdt_haar_regel_en_door_elkaar_niet(self):
        for o in REGELS:
            for jaar in LEERJAREN:
                gezien = set()
                for soort, _, _ in L.soorten(o, jaar):
                    vb = None
                    for i in range(6):
                        nieuw = L.voorbeeld(o, soort, jaar, vb, random.Random(i))
                        self.assertIn(o.les_soort(nieuw.vraag), soort if isinstance(soort, tuple) else (soort,))
                        self.assertNotEqual(vb and vb.vraag.sleutel, nieuw.vraag.sleutel)
                        vb = nieuw
                for i in range(80):
                    gezien.add(o.les_soort(L.voorbeeld(o, soort, jaar, None, random.Random(i), door_elkaar=True).vraag))
                self.assertGreaterEqual(len(gezien), min(3, len(o.les_soorten(o.parameters(o.jaar_voor(jaar))) - ONTHOUDEN)))

    def test_het_blad_per_stap(self):
        """Het blad met voorbeelden, zonder voorbeelden, het geheugensteuntje, dicht; spieken en nakijken openen alles."""
        for o in REGELS:
            for jaar in LEERJAREN:
                for i in range(20):
                    v, brief = o.maak(jaar, rng=random.Random(i)), o.spiekbrief()
                    ls = V.Leerstof(o, v, V.OPEN)
                    self.assertIsNone(ls.regels())
                    self.assertEqual(ls.blad(brief), brief)
                    ls.stap = V.GATEN
                    self.assertIsNone(ls.regels())
                    self.assertFalse(any("→" in t for t, _ in ls.blad(brief)))
                    for ls.stap in (V.STEUN, V.DICHT):
                        self.assertIsNotNone(ls.regels())
                    ls.spiek()
                    self.assertEqual((ls.regels(), ls.blad(brief)), (None, brief))
                    self.assertNotIn(v.verwacht, " ".join(t for t, _ in brief).split())   # het blad toont nooit het woord zelf


class TestScherm(Basis):
    LES = [OK, OK, hm("Leerstof"), "2", "4"]       # Taal › Spelling

    def test_het_menu_toont_elk_blad_een_keer(self):
        scherm, _ = self.speel(self.LES)
        self.assertEqual(scherm.laatste.count("Meervoud"), 1)
        self.assertIn("9. Leenwoorden", scherm.laatste)
        scherm, _ = self.speel([*self.LES, "2"])
        self.assertIn("Alles op 1 blad", scherm.laatste)
        self.assertIn("Met -pje", scherm.laatste)

    def les(self, toetsen, woord="raam"):
        o = SP.VERKLEINWOORD
        p = o.parameters("5")
        w = next(x for x in o.woorden(p) if x["woord"] == woord)
        v = o.vraag(w, "typ", p, random.Random(1))
        with mock.patch.object(schermles.L, "voorbeeld", return_value=L.Voorbeeld(v, o.les_regels(v, p), wat="woorden")) as maak:
            scherm, app = self.speel([*self.LES, "2", "1", *toetsen], opslag=self.opslag(("Test", "5")))
        return scherm, app, maak

    def test_kijk(self):
        scherm, _, _ = self.les([OK, OK, OK])
        for tekst in ("raam: eindigt op een m", "Na m: -pje.", "het raampje", "zelf proberen"):
            self.assertIn(tekst, scherm.laatste)

    def test_probeer_met_toetsen(self):
        """↑↓ of een letter kiest de regel; k, n, o en p zijn gewone letters in het woord."""
        for kies in ([curses.KEY_DOWN] * 3, ["c"], [("klik_op", ("keuze", 2))]):
            scherm, app, _ = self.les(["p", *kies, OK, *"raampje", OK])
            self.assertIn("✔ " + L.ALLES_JUIST, scherm.laatste)
            self.assertEqual(app.opslag.recente_antwoorden(app.kind.id, SP.VERKLEINWOORD.id, 5), [])
        scherm, _, _ = self.les(["p", "c", OK, *"knoop"])
        self.assertIn("het  knoop", scherm.laatste)
        self.assertNotIn("[K]", scherm.laatste)

    def test_een_woord_met_een_apostrof_een_punt_of_een_spatie(self):
        """Bij Trema, apostrof, koppelteken en bij d/t typt het kind ook '  .  -  en een spatie."""
        for o, woord, plek, stappen in ((SP.TEKENS, "o.a.", "7", ["o.a."]), (SP.TEKENS, "'s avonds", "7", ["'s avonds"]),
                                        (SP.EINDLETTERS, "hond", "4", ["honden", "d", "hond"])):
            p = o.parameters("6")
            w = next(x for x in o.woorden(p) if SP.juist(x) == woord)
            v = o.vraag(w, o.les_vraagvorm(w), p, random.Random(1))
            vb = L.Voorbeeld(v, o.les_regels(v, p), wat="woorden")
            toetsen = []
            for r in (r for r in vb.regels if r.gat):
                if r.keuzes:
                    toetsen += [schermles.LETTERS[r.keuzes.index(r.getal)], OK]
                else:
                    self.assertIn(r.getal, stappen)
                    toetsen += [*r.getal, OK]
            with mock.patch.object(schermles.L, "voorbeeld", return_value=vb):
                scherm, _ = self.speel([*self.LES, plek, "1", "p", *toetsen], opslag=self.opslag(("Test", "6")))
            self.assertIn("✔ " + L.ALLES_JUIST, scherm.laatste, woord)

    def test_elke_knop_staat_op_de_balk(self):
        for toetsen in ([], ["p"], ["p", HULP, HULP]):
            balk = self.les(toetsen)[0].laatste.splitlines()[-1]
            for knop in ("[N]", "[O] nu oefenen", "[Esc] terug") if toetsen != ["p", HULP, HULP] else ("[O] nu oefenen", "[Esc] terug"):
                self.assertIn(knop, balk, toetsen)

    def test_een_verkeerde_regel(self):
        scherm, _, _ = self.les(["p", "a", OK])
        self.assertIn("✘ " + L.KIJK_ERBOVEN, scherm.laatste)
        scherm, _, _ = self.les(["p", HULP, HULP])
        self.assertIn(L.ZO_KLOPT_HET.format("woorden"), scherm.laatste)

    def test_bij_probeer_komen_de_regels_door_elkaar(self):
        scherm, _, maak = self.les(["n", "p", HULP, HULP, OK])
        self.assertEqual([k.kwargs["door_elkaar"] for k in maak.call_args_list], [False, False, True])
        self.assertIn(schermles.DOOR_ELKAAR, scherm.laatste.splitlines()[0])

    def test_naast_een_vraag(self):
        for stap, wel, niet in ((V.OPEN, "lip → lipje", "xx"), (V.GATEN, "Na m: -pje.", "lip → lipje"),
                                (V.STEUN, SP.VERKLEINWOORD.steun["pje"][:40], "Na m: -pje."), (V.DICHT, "Dicht: je kan", "Na m: -pje.")):
            o = self.opslag(("Test", "5"))
            Sessie(o, o.kinderen()[0].id, "reeks", SP.VERKLEINWOORD.id, "5").antwoord(
                "x", "x", "1", True, extra={"ls_soort": "pje", "ls_stap": stap}, leerjaar="5")
            p = SP.VERKLEINWOORD.parameters("5")
            w = next(x for x in SP.VERKLEINWOORD.woorden(p) if x["woord"] == "raam")
            with mock.patch.object(type(SP.VERKLEINWOORD), "maak_met", side_effect=lambda p, rng, data=None: SP.VERKLEINWOORD.vraag(w, "typ", p, rng)):
                scherm, app = self.speel([*naar(SP.VERKLEINWOORD), *"raampje", OK, ESC, ESC, ESC], opslag=o)
            beeld = next(b for b in scherm.beelden if "de raam" in b or "het raam →" in b)
            self.assertIn(wel, beeld, stap)
            self.assertNotIn(niet, beeld, stap)
            extra = json.loads(app.opslag.recente_antwoorden(app.kind.id, SP.VERKLEINWOORD.id, 5)[0]["extra"])
            self.assertEqual((extra["ls_soort"], extra["ls_stap"]), ("pje", stap))

    def test_ook_een_vraag_in_stappen_vervaagt(self):
        """De foutenjager en de verlengstap bewaren hoe ver de leerstof open stond, en of het kind het zelf kon."""
        o = SP.EINDLETTERS
        v = next(v for v in (o.maak("5", rng=random.Random(i)) for i in range(300)) if v.invoer == "spellingstappen" and v.data["vorm"] == "gat")
        for toetsen, fout in (([*v.antwoord], False), (["q", OK, *v.antwoord], True)):
            opslag = self.opslag(("Test", "5"))
            with mock.patch.object(o, "maak", return_value=v):
                _, app = self.speel([*naar(o), "\t", *toetsen, OK, ESC, ESC, ESC], opslag=opslag)
            extra = json.loads(app.opslag.recente_antwoorden(app.kind.id, o.id, 5)[0]["extra"])
            self.assertEqual((extra["ls_soort"], extra["ls_stap"], extra.get("ls_fout", False)), (v.data["regel"], V.OPEN, fout))


if __name__ == "__main__":
    unittest.main()
