"""Kijk, Probeer en vervagen bij Werkwoordspelling (werk/leerstof.md, vorm B): kern/taal/werkwoord_les.py en alle_tijden.py."""

import json
import random
import unittest
from types import SimpleNamespace
from unittest import mock

try:
    from .test_schermen import ESC, OK, Basis, hm, naar, vaste_vraag
except ImportError:
    from test_schermen import ESC, OK, Basis, hm, naar, vaste_vraag

from leeravontuur.kern import catalogus, les as L, licht
from leeravontuur.kern import vervagen as V
from leeravontuur.kern.leerjaren import LEERJAREN
from leeravontuur.kern.sessie import Sessie
from leeravontuur.kern.taal import alle_tijden as AT, werkwoord_les as WL, werkwoorden as WW
from leeravontuur.terminal.schermen import les as schermles

WERKWOORDEN = [o for o in catalogus.ONDERWERPEN.values() if o.steun and isinstance(o, (WW.Werkwoordspelling, AT.AlleTijden))]
ONTHOUDEN = {"eigen", "sterk"}      # zijn, hebben en een sterk voltooid deelwoord: van buiten, dus geen les


def voorbeelden(keren=40):
    """(onderwerp, leerjaar, soort, Voorbeeld) van elke les in elk leerjaar."""
    for o in WERKWOORDEN:
        for jaar in LEERJAREN:
            for soort, _, _ in L.soorten(o, jaar):
                for i in range(keren):
                    yield o, jaar, soort, L.voorbeeld(o, soort, jaar, None, random.Random(i))


class TestKern(unittest.TestCase):
    def test_wie_meedoet(self):
        """Sterke werkwoorden leer je van buiten (vorm E, tests/test_les_onthouden.py): die vervagen niet."""
        self.assertEqual([o.id.rpartition(".")[2] for o in WERKWOORDEN], ["tt", "vt_zwak", "vd", "naar_vt", "alle_tijden"])
        self.assertEqual((list(WW.VERLEDEN_TIJD_STERK.les), WW.VERLEDEN_TIJD_STERK.steun), (["rijtje"], {}))

    def test_elke_vraag_heeft_een_geheugensteuntje(self):
        for o in WERKWOORDEN:
            for jaar in LEERJAREN:
                kan = o.les_soorten(o.parameters(o.jaar_voor(jaar)))
                for i in range(150):
                    soort = o.les_soort(o.maak(jaar, rng=random.Random(i)))
                    self.assertIn(soort, kan, (o.id, jaar))
                    self.assertIn(soort, o.steun)
                    self.assertTrue(soort in o.les or soort in ONTHOUDEN, soort)

    def test_elk_voorbeeld_klopt(self):
        for o, jaar, soort, vb in voorbeelden():
            v = vb.vraag
            with self.subTest(o=o.id, jaar=jaar, vraag=v.tekst):
                self.assertEqual(o.les_soort(v), soort)
                laatste = vb.regels[-1]
                if v.data.get("soort") != "welke_tijd":
                    self.assertTrue(o.nakijken(v, laatste.getal), laatste.getal)
                    if not getattr(v.model, "omzetten", False):     # wij redden en wij redden: 2 keer hetzelfde woord
                        self.assertNotIn(f" {laatste.getal.lower()} ", vb.regels[0].tekst.lower())
                else:
                    self.assertEqual(laatste.getal, AT.NAAM[v.data["tijd"]])
                for r in vb.regels[1:]:
                    self.assertTrue(r.uitleg and r.hint)
                    self.assertEqual(r.kijk_na(r.getal), "")
                    if r.keuzes:
                        self.assertEqual(len(set(r.keuzes)), len(r.keuzes))
                        self.assertLessEqual(len(r.keuzes), len(schermles.LETTERS))
                        self.assertEqual({r.kijk_na(k) for k in r.keuzes if k != r.getal}, {L.KIJK_ERBOVEN})

    def test_geen_ge_bij_een_voorvoegsel(self):
        """De reden bij "Komt er ge- vooraan?" moet kloppen voor elk werkwoord zonder ge-."""
        for w in WW.lijst():
            if not w["ge"] and w["vd_soort"] == "zwak":
                self.assertTrue(w["inf"].startswith(("be", "ver", "ont", "her", "ge")), w["inf"])

    def test_let_op_bij_een_stam_op_t_of_d(self):
        """Praatte krijgt 2 t's, hij praat maar één; bij een sterk werkwoord (vond, at) zegt de uitleg daar niets over."""
        for inf, vorm, persoon, begin in (("praten", "vt", "hij", "De stam eindigt op t en"), ("praten", "tt", "hij", "De stam eindigt al op t"),
                                          ("praten", "tt", "ik", ""), ("planten", "vd", "hij", "De stam eindigt al op t"),
                                          ("vinden", "vt", "hij", ""), ("eten", "vt", "hij", ""), ("werken", "vt", "hij", "")):
            zin = WW.maak_zin(WW.ww(inf), vorm, random.Random(1), (persoon,), ("gewoon",))
            self.assertTrue("".join(WW.let_op(zin)).startswith(begin) if begin else not WW.let_op(zin), (inf, vorm, persoon))
            self.assertEqual(any("De stam eindigt" in r for r in WW.uitleg(zin)), bool(begin), (inf, vorm))

    def test_wat_ook_juist_is(self):
        """Ik rij en ik rijd, jij zal en jij zult: het voorbeeld keurt goed wat de oefening goed keurt."""
        self.assertEqual(WL.woord("ik ", "rijd", "", "", ["rij"]).kijk_na("rij"), "")
        d = {"soort": "zet", "tijd": "ottt", "van": "ott", "inf": "fietsen", "o": "jij", "persoon": "jij", "rest": "naar school"}
        self.assertEqual(AT.goede_vormen(d), {("zult", "fietsen"), ("zal", "fietsen")})

    def test_elk_voorbeeld_past_op_het_kleinste_scherm(self):
        for _, _, _, vb in voorbeelden():
            ux = schermles.Les.uitleg_x(SimpleNamespace(voorbeeld=vb, invullen=L.Invullen(vb)))
            for r in vb.regels[1:]:
                self.assertLess(5 + 2 + len(r.tekst), ux, r.tekst)
                for uitleg in (r.uitleg, r.hint):
                    self.assertLessEqual(len(schermles.breek(uitleg, 120 - 4 - ux)), 2, uitleg)
            self.assertLessEqual(5 + schermles.RIJ_H * len(vb.regels) + max(len(r.keuzes) for r in vb.regels) + 1, 28)

    def test_het_blad_zonder_voorbeelden(self):
        """Het korte blad heeft het kopje van elke vraag, zodat het licht het juiste stuk vindt, en is korter."""
        for o in WERKWOORDEN:
            brief = o.spiekbrief()
            self.assertLess(len(o.blad_kort), len(brief))
            for jaar in LEERJAREN:
                for i in range(40):
                    v = o.maak(jaar, rng=random.Random(i))
                    ls = V.Leerstof(o, v, V.GATEN)
                    kort = ls.blad(brief)
                    self.assertEqual(kort, list(o.blad_kort))
                    if licht.nummers(o, v, brief, licht.ALTIJD)[0] is not None and o.les_soort(v) not in ONTHOUDEN:
                        self.assertIsNotNone(licht.nummers(o, v, kort, licht.ALTIJD)[0], (o.id, o.kop_op_spiekbrief(v)))
                    ls.spiek()
                    self.assertEqual(ls.blad(brief), brief)


class TestScherm(Basis):
    LES = [OK, OK, hm("Leerstof"), "2", "2"]       # Taal › Werkwoordspelling

    def test_probeer_tot_het_einde(self):
        """Elke soort regel op het scherm: kiezen, de stam typen, de vorm typen."""
        for o in WERKWOORDEN:
            v = L.voorbeeld(o, next(iter(o.les)), "6", None, random.Random(3))
            toetsen = []
            for r in (r for r in v.regels if r.gat):
                toetsen += [schermles.LETTERS[r.keuzes.index(r.getal)], OK] if r.keuzes else [*r.getal.lower(), OK]
            menu = self.speel(self.LES, opslag=self.opslag(("Test", "6")))[0].laatste
            plek = next(r.split(".")[0].strip("│ ") for r in menu.splitlines() if f". {o.naam}" in r)
            with mock.patch.object(schermles.L, "voorbeeld", return_value=v):
                scherm, app = self.speel([*self.LES, plek, "1", "p", *toetsen], opslag=self.opslag(("Test", "6")))
            self.assertIn("✔ " + L.ALLES_JUIST, scherm.laatste, o.id)
            self.assertEqual(app.opslag.recente_antwoorden(app.kind.id, o.id, 5), [])

    def test_naast_een_vraag(self):
        o = WW.VERLEDEN_TIJD_ZWAK
        v = next(v for v in (o.maak("5", rng=random.Random(i)) for i in range(200)) if o.les_soort(v) == "te")
        for stap, wel, niet in ((V.OPEN, "werken: werk + te = werkte", "xx"), (V.GATEN, "Ja: de stam + te.", "werken: werk + te"),
                                (V.STEUN, o.steun["te"][:40], "Ja: de stam + te."), (V.DICHT, "Dicht: je kan", "Ja: de stam + te.")):
            opslag = self.opslag(("Test", "5"))
            Sessie(opslag, opslag.kinderen()[0].id, "reeks", o.id, "5").antwoord(
                "x", "x", "1", True, extra={"ls_soort": "te", "ls_stap": stap}, leerjaar="5")
            with mock.patch.object(o, "maak", vaste_vraag(o, [v])):
                scherm, app = self.speel([*naar(o), "\t", *v.antwoord, OK, ESC, ESC, ESC], opslag=opslag, hoogte=40)
            beeld = next(b for b in scherm.beelden if "┤ Leerstof" in b and "Typ de juiste vorm" in b)
            self.assertIn(wel, beeld, stap)
            self.assertNotIn(niet, beeld, stap)
            extra = json.loads(app.opslag.recente_antwoorden(app.kind.id, o.id, 5)[0]["extra"])
            self.assertEqual((extra["ls_soort"], extra["ls_stap"]), ("te", stap))


if __name__ == "__main__":
    unittest.main()
