"""De leerstof naast een vraag vervaagt (1.39.0, werk/leerstof.md fase 2): kern/vervagen.py en het vak Leerstof."""

import curses
import json
import random
import re
import unittest
from datetime import date
from decimal import Decimal
from unittest import mock

try:
    from .test_schermen import ESC, OK, Basis, hm, naar
except ImportError:
    from test_schermen import ESC, OK, Basis, hm, naar

from leeravontuur.kern import catalogus, lopend, rapporten, reeks
from leeravontuur.kern import vervagen as V
from leeravontuur.kern.leerjaren import LEERJAREN
from leeravontuur.kern.onderwerp import Vraag
from leeravontuur.kern.sessie import Sessie
from leeravontuur.kern.wiskunde.hoofdrekenen import SPLITSEN, TAFELS
from leeravontuur.terminal.scherm import HULP, TAB

DAG = date(2027, 1, 11)
MENU = "wiskunde.hoofdrekenen.slim_splitsen"
MET_STEUN = [o for o in catalogus.ONDERWERPEN.values() if o.steun]
O_, G_, S_, D_ = V.OPEN, V.GATEN, V.STEUN, V.DICHT


def antw(stap, juist=True, soort="deel_splitsen", dag="2027-01-11", hulp=False, **extra):
    fout = {} if juist or hulp else {"ls_fout": True}
    return {"juist": juist, "hulp": hulp, "dag": dag,
            "extra": json.dumps({"ls_soort": soort, "ls_stap": stap, **fout, **extra})}


def deel(q=13, f=7):
    """q × f : f, altijd dezelfde soort vraag."""
    a = q * f
    delen = [str(f * (q // 10) * 10), str(f * (q % 10))]
    return Vraag(SPLITSEN.id, f"{SPLITSEN.id}:deel_splitsen:{a}:{f}", f"{a} : {f} =", Decimal(q),
                 leerjaar="5", data={"soort": "deel_splitsen", "a": str(a), "f": str(f), "op": ":", "delen": delen,
                                     "onderwerp": "deel_splitsen"})


class TestStap(unittest.TestCase):
    def stap(self, *antwoorden, vandaag=DAG, **kw):
        return V.stand(antwoorden, "deel_splitsen", vandaag, **kw)

    def test_zonder_gegevens_open(self):
        self.assertEqual(self.stap(), (O_, ""))
        oud = {"juist": True, "hulp": False, "dag": "2020-01-01"}
        for extra in (None, "", "geen json", "[1]", "{}", '{"ls_soort": "deel_splitsen", "ls_stap": 9}'):
            self.assertEqual(self.stap(*[{**oud, "extra": extra}] * 5), (O_, ""), extra)

    def test_twee_juist_is_een_stap_dichter(self):
        self.assertEqual(self.stap(antw(1)), (O_, ""))
        self.assertEqual(self.stap(antw(1), antw(1)), (G_, V.DICHTER))
        self.assertEqual(self.stap(antw(1), antw(1), antw(2)), (G_, ""))
        self.assertEqual(self.stap(antw(1), antw(1), antw(2), antw(2)), (S_, V.DICHTER))
        self.assertEqual(self.stap(antw(3), antw(3)), (D_, V.DICHTER))
        self.assertEqual(self.stap(antw(4), antw(4), antw(4), antw(4)), (D_, ""))

    def test_twee_fouten_is_een_stap_terug(self):
        self.assertEqual(self.stap(antw(3, False)), (S_, ""))
        self.assertEqual(self.stap(antw(3, False), antw(3, False)), (G_, V.TERUG))
        self.assertEqual(self.stap(antw(3, False), antw(3), antw(3, False)), (S_, ""))     # niet na elkaar
        self.assertEqual(self.stap(antw(2), antw(2, False), antw(2)), (G_, ""))            # ook 2 keer juist: na elkaar
        self.assertEqual(self.stap(antw(1, False), antw(1, False)), (O_, V.NOG_LASTIG))    # al helemaal open

    def test_met_hulp_telt_niet_mee(self):
        hulp = [antw(2, hulp=True), antw(2, hulp=True, ls_spiek=True), antw(2, False, hulp=True)]
        self.assertEqual(self.stap(*hulp, *hulp), (G_, ""))
        self.assertEqual(self.stap(antw(2), *hulp, antw(2)), (S_, V.DICHTER))

    def test_de_tweede_kans_is_een_fout(self):
        tweede = antw(2, True, eerste_fout="12", ls_fout=True)
        self.assertEqual(self.stap(tweede, tweede), (O_, V.TERUG))

    def test_elke_soort_apart(self):
        self.assertEqual(self.stap(*[antw(1, soort="maal_splitsen")] * 4), (O_, ""))

    def test_na_7_dagen(self):
        a = [antw(2), antw(2)]
        self.assertEqual(self.stap(*a, vandaag=date(2027, 1, 17)), (S_, V.DICHTER))
        self.assertEqual(self.stap(*a, vandaag=date(2027, 1, 18)), (G_, V.LANG_GELEDEN))
        self.assertEqual(self.stap(*a, antw(2, dag="2027-01-18"), vandaag=date(2027, 1, 18)), (G_, ""))
        self.assertEqual(self.stap(antw(1), vandaag=date(2028, 1, 1)), (O_, ""))
        self.assertEqual(self.stap(*a, vandaag=date(2026, 1, 1)), (S_, V.DICHTER))          # de klok staat terug

    def test_zonder_voorbeeld_meteen_het_steuntje(self):
        self.assertEqual(self.stap(antw(1), antw(1), met_voorbeeld=False), (S_, V.DICHTER))
        self.assertEqual(self.stap(antw(3, False), antw(3, False), met_voorbeeld=False), (O_, V.TERUG))


class TestLeerstof(unittest.TestCase):
    def test_wie_meedoet(self):
        self.assertEqual(MET_STEUN, [SPLITSEN])      # een proef: eerst één onderwerp
        for o in MET_STEUN:
            soorten = {s for j in LEERJAREN for s in (o.parameters(o.jaar_voor(j)) or {}).get("soorten", ())}
            self.assertEqual(set(o.steun), soorten)
            self.assertLessEqual(set(o.les), soorten)

    def test_het_voorbeeld_verklapt_niets(self):
        for jaar in LEERJAREN:
            for i in range(60):
                v = SPLITSEN.maak(jaar, rng=random.Random(i))
                ls = V.Leerstof(SPLITSEN, v, O_)
                if ls.voorbeeld is None:
                    self.assertIsNone(ls.regels())
                    continue
                self.assertEqual(ls.voorbeeld.vraag.data["soort"], v.data["soort"])
                getallen = set(re.findall(r"\d+(?:,\d+)?", f"{v.tekst} {v.verwacht}"))
                getoond = set(re.findall(r"\d+(?:,\d+)?", ls.voorbeeld.vraag.tekst))
                self.assertFalse(getallen & getoond, (v.tekst, ls.voorbeeld.vraag.tekst))
                self.assertEqual(ls.regels(), V.Leerstof(SPLITSEN, v, O_).regels())        # altijd hetzelfde voorbeeld

    def test_de_vier_stappen(self):
        tekst = [" ".join(r for r, _ in V.Leerstof(SPLITSEN, deel(), s).regels()) for s in (O_, G_, S_, D_)]
        self.assertNotIn(V.GAT, tekst[0])
        self.assertIn(V.GAT, tekst[1])
        self.assertEqual(tekst[2], SPLITSEN.steun["deel_splitsen"])
        self.assertIn("F1", tekst[3])

    def test_spieken_en_nakijken_openen_alles(self):
        for doe in (V.Leerstof.spiek, lambda ls: setattr(ls, "klaar", True)):
            ls = V.Leerstof(SPLITSEN, deel(), D_)
            doe(ls)
            self.assertEqual(ls.regels(), V.Leerstof(SPLITSEN, deel(), O_).regels())


class TestScherm(Basis):
    def zet_stap(self, o, stap, n=1):
        """Het laatste antwoord van het kind stond op deze stap."""
        kind = o.kinderen()[0]
        ses = Sessie(o, kind.id, "reeks", SPLITSEN.id, "5")
        for i in range(n):
            ses.antwoord(f"x{i}", "x", "1", True, extra={"ls_soort": "deel_splitsen", "ls_stap": stap}, leerjaar="5")

    KLAD = [*"70:7=10", OK, *"21:7=3", OK, TAB]

    def vraag(self, toetsen, stap=None, opties=None):
        o = self.opslag(("Test", "5", opties or {}))
        if stap:
            self.zet_stap(o, stap)
        with mock.patch.object(type(SPLITSEN), "maak_met", side_effect=lambda p, rng, data=None: deel()):
            scherm, app = self.speel([*naar(MENU, "Enter", niveau=OK), *toetsen, ESC, ESC, ESC], opslag=o)
        antwoorden = [a for a in app.opslag.recente_antwoorden(app.kind.id, SPLITSEN.id, 5) if a["vraag"] != "x"]
        return scherm, [json.loads(a["extra"] or "{}") for a in antwoorden], o

    def test_het_vak_per_stap(self):
        naam, steun = "▸ Splitsen bij :", SPLITSEN.steun["deel_splitsen"]
        for stap, wel, niet in ((O_, [naam, steun], [V.GAT]), (G_, [naam, V.GAT], []), (S_, [steun], [naam]),
                                (D_, ["Dicht: je kan het al zelf"], [naam, steun])):
            scherm, _, _ = self.vraag([], stap)
            beeld = next(b for b in scherm.beelden if "91" in b and "┤ Leerstof ├" in b)
            for x in wel:
                self.assertIn(x, beeld, stap)
            for x in niet:
                self.assertNotIn(x, beeld, stap)

    @staticmethod
    def plaats(beeld):
        return next(i for i, r in enumerate(beeld.splitlines()) if "┤ Leerstof ├" in r)

    def test_het_vak_verspringt_niet(self):
        plaatsen = set()
        for stap in (O_, G_, S_, D_):
            scherm, _, _ = self.vraag([], stap)
            plaatsen.add(self.plaats(next(b for b in scherm.beelden if "91" in b and "┤ Leerstof ├" in b)))
        self.assertEqual(len(plaatsen), 1)

    def test_spieken_met_f1(self):
        scherm, extra, _ = self.vraag([HULP, HULP, HULP, HULP, *self.KLAD, *"13", OK], D_)
        self.assertTrue(self.ergens(scherm, "▸ Splitsen bij :"))
        self.assertTrue(extra[0]["ls_spiek"])
        self.assertEqual((extra[0]["ls_stap"], extra[0]["ls_soort"]), (D_, "deel_splitsen"))
        self.assertNotIn("ls_fout", extra[0])

    def test_na_het_nakijken_open(self):
        scherm, extra, _ = self.vraag([*self.KLAD, *"12", OK, *"12", OK], D_)
        beeld = next(b for b in scherm.beelden if "volgende vraag" in b)
        self.assertIn("▸ Splitsen bij :", beeld)
        self.assertNotIn("Dicht: je kan het al zelf", beeld)
        self.assertEqual(extra[0], {**extra[0], "ls_stap": D_})
        self.assertNotIn("ls_spiek", extra[0])

    def test_een_eerste_fout_wordt_bewaard(self):
        _, extra, _ = self.vraag([*self.KLAD, *"12", OK, *"13", OK], G_)
        self.assertTrue(extra[0]["ls_fout"])
        _, extra, _ = self.vraag([HULP, *self.KLAD, *"12", OK, *"13", OK], G_)     # met een tip: geen fout
        self.assertNotIn("ls_fout", extra[0])

    def test_de_melding_en_de_stap_erna(self):
        scherm, extra, _ = self.vraag([*self.KLAD, *"13", OK, OK, *self.KLAD, *"13", OK, OK])
        self.assertEqual([e["ls_stap"] for e in extra], [O_, O_])
        self.assertTrue(self.ergens(scherm, V.DICHTER))

    def test_altijd_open(self):
        scherm, extra, _ = self.vraag([*self.KLAD, *"13", OK], D_, {"leerstof_open": True})
        self.assertFalse(self.ergens(scherm, "Dicht: je kan het al zelf"))
        self.assertEqual(extra[0]["ls_stap"], O_)

    def test_een_toets_heeft_geen_leerstof(self):
        self.assertFalse(reeks.Hulp.TOETS.spiekbrief)
        self.assertFalse(reeks.Hulp.EXAMEN.spiekbrief)

    def test_een_ander_onderwerp_blijft_zoals_het_was(self):
        o = self.opslag(("Test", "5"))
        self.assertIsNone(V.bij_vraag(o, o.kinderen()[0].id, TAFELS, TAFELS.maak("5")))

    def test_de_stap_blijft_bij_een_vraag_die_weer_opengaat(self):
        """Stoppen midden in een vraag; intussen verandert de stap. De vraag gaat open zoals ze was, de volgende niet."""
        o = self.opslag(("Test", "5"))
        kind = o.kinderen()[0]
        self.zet_stap(o, G_)
        with mock.patch.object(type(SPLITSEN), "maak_met", side_effect=lambda p, rng, data=None: deel()):
            stop = [ESC, curses.KEY_LEFT, OK]
            self.speel([*naar(MENU, "Enter", niveau=OK), *self.KLAD, *"13", OK, OK, *"70:7", *stop], opslag=o)
            self.assertEqual(lopend.open_reeksen(o, kind.id)[0].leerstof, S_)
            self.zet_stap(o, D_)
            scherm, app = self.speel([OK, OK, hm("▶ Verder"), OK], opslag=o)
        self.assertTrue(self.ergens(scherm, SPLITSEN.steun["deel_splitsen"]))
        self.assertFalse(self.ergens(scherm, "Dicht: je kan het al zelf"))


class TestRapport(Basis):
    def regels(self, *antwoorden):
        o = self.opslag(("Test", "5"))
        kind = o.kinderen()[0]
        ses = Sessie(o, kind.id, "reeks", SPLITSEN.id, "5")
        for i, (stap, juist, hulp) in enumerate(antwoorden):
            extra = {"ls_soort": "deel_splitsen", "ls_stap": abs(stap), "ls_fout": stap < 0} if stap else None
            ses.antwoord(f"v{i}", "x", "1", juist, hulp=hulp, extra=extra, leerjaar="5")
        r = rapporten.maak_rapport(o, kind, rapporten.Periode(date(2000, 1, 1), date(2100, 1, 1), "alles"))
        return [t.strip() for t, _ in rapporten.regels(r) if "zonder voorbeeld" in t]

    def test_de_regel(self):
        self.assertEqual(self.regels((None, True, False)), [])
        self.assertEqual(self.regels((O_, True, False), (G_, True, False)),
                         ["juist zonder voorbeeld: nog niet (het voorbeeld staat er nog bij)"])

    def test_wat_telt(self):
        self.assertEqual(self.regels((O_, True, False), (S_, True, False), (D_, True, False), (D_, False, False),
                                     (S_, True, True), (-S_, True, False)), ["juist zonder voorbeeld: 2 van 5"])


if __name__ == "__main__":
    unittest.main()
