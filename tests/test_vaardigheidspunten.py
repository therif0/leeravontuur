"""Vaardigheidspunten, fase 1 (werk/vaardigheidspunten.md): de berekening en het testrapport van de ontwikkelaar."""
import contextlib
import importlib.util
import io
import random
import statistics
import tempfile
import unittest
from pathlib import Path

from leeravontuur.kern import vaardigheidspunten as VP
from leeravontuur.kern.opslag import BESTAND, Opslag
from leeravontuur.kern.sessie import Sessie

WORTEL = Path(__file__).resolve().parent.parent
TAFELS = "wiskunde.hoofdrekenen.tafels"


def a(juist=1, leerjaar="5", vaardigheid=TAFELS, modus="reeks", hulp=0, extra=None):
    return {"juist": juist, "leerjaar": leerjaar, "vaardigheid": vaardigheid, "modus": modus, "hulp": hulp, "extra": extra}


def kind_met_niveau(echt, aantal, zaad, jaren=("5",)):
    """Antwoorden van een kind dat echt `echt` punten waard is."""
    rng = random.Random(zaad)
    return [a(int(rng.random() < VP.verwacht(echt, j)), j) for j in (rng.choice(jaren) for _ in range(aantal))]


class TestBerekening(unittest.TestCase):
    def test_drie_op_vier_op_het_eigen_niveau(self):
        self.assertEqual([VP.van_leerjaar(j) for j in ("3", "5", "m1")], [300, 500, 700])
        self.assertAlmostEqual(VP.verwacht(500, "5"), VP.DOEL, places=2)
        self.assertAlmostEqual(VP.verwacht(500, "6"), 0.5, places=2)
        self.assertGreater(VP.verwacht(500, "4"), 0.88)

    def test_hulp_telt_half(self):
        self.assertEqual(VP.score(a()), 1)
        self.assertEqual(VP.score(a(0)), 0)
        for v in (a(hulp=1), a(extra='{"tips": 1}'), a(extra='{"eerste_fout": "0"}')):
            self.assertEqual(VP.score(v), 0.5, v)
        for v in (a(extra='{"tips": 0, "eerste_fout": null}'), a(extra="kapot"), a(extra="[1]")):
            self.assertEqual(VP.score(v), 1, v)

    def test_begint_op_het_leerjaar_van_de_eerste_vraag(self):
        self.assertEqual(VP.standen([a(leerjaar="4")])[TAFELS].start, 400)
        self.assertEqual(VP.standen([]), {})

    def test_juist_stijgt_en_fout_daalt_binnen_de_grenzen(self):
        self.assertGreater(VP.standen([a()])[TAFELS].punten, 500)
        self.assertLess(VP.standen([a(0)])[TAFELS].punten, 500)
        self.assertEqual(VP.standen([a(0, "3")] * 2000)[TAFELS].punten, VP.LAAGST)
        self.assertLessEqual(VP.standen([a(1, "m2")] * 5000)[TAFELS].punten, VP.HOOGST)

    def test_vindt_het_echte_niveau(self):
        """Gemiddeld over 40 kinderen klopt het getal, en ook voor één kind zit het er zelden een half leerjaar naast."""
        for echt in (420, 500, 580):
            punten = [VP.standen(kind_met_niveau(echt, 120, z, ("4", "5", "6")))[TAFELS].punten for z in range(40)]
            self.assertLess(abs(statistics.mean(punten) - echt), 15, echt)
            self.assertGreater(sum(abs(p - echt) <= 50 for p in punten), 32, echt)

    def test_snelrekenen_telt_niet_en_vaardigheden_staan_los(self):
        s = VP.standen([a(), a(0, modus="snel60"), a(0, modus="snel20"), a(0, vaardigheid="taal.lezen.teksten")])
        self.assertEqual(s[TAFELS].aantal, 1)
        self.assertLess(s["taal.lezen.teksten"].punten, 500)
        self.assertGreater(s[TAFELS].punten, 500)

    def test_de_voorspelling_klopt_bij_een_gewoon_kind(self):
        """In elke groep hoogstens 10 procentpunten verschil (de punten schommelen een beetje), en gemiddeld bijna geen."""
        alle = {z: VP.standen(kind_met_niveau(540, 200, z, ("4", "5", "6")))[TAFELS] for z in range(200)}
        groepen = VP.klopt_het(alle)
        for _, _, _, verwacht, echt in groepen:
            self.assertLess(abs(verwacht - echt), 0.10)
        self.assertLess(abs(sum(n * (v - e) for _, _, n, v, e in groepen) / sum(g[2] for g in groepen)), 0.02)


class TestTestrapport(unittest.TestCase):
    """tools/vaardigheidspunten.py: leest een kopie en verandert niets."""

    def setUp(self):
        spec = importlib.util.spec_from_file_location("vp_tool", WORTEL / "tools" / "vaardigheidspunten.py")
        self.tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.tool)
        map_ = tempfile.TemporaryDirectory()
        self.addCleanup(map_.cleanup)
        self.pad = Path(map_.name) / BESTAND
        opslag = Opslag(self.pad)
        kind = opslag.nieuw_kind("Mila", "5")
        with Sessie(opslag, kind.id, "reeks", TAFELS, "5") as ses:
            for i in range(12):
                ses.antwoord(f"{TAFELS}:{i}", "6 × 7 =", "42", True)
        opslag.sluit()

    def draai(self, *args):
        uit = io.StringIO()
        with contextlib.redirect_stdout(uit):
            code = self.tool.main([str(x) for x in args])
        return code, uit.getvalue()

    def test_rapport(self):
        voor = self.pad.read_bytes()
        code, tekst = self.draai(self.pad)
        self.assertEqual(code, 0)
        self.assertIn("VAARDIGHEIDSPUNTEN VAN MILA  (12 vragen)", tekst)
        self.assertIn("12 vragen   begon op 500", tekst)
        self.assertEqual(self.pad.read_bytes(), voor, "de echte gegevens blijven zoals ze zijn")

    def test_een_ander_kind_of_geen_bestand(self):
        self.assertIn("Geen kind gevonden", self.draai(self.pad, "--kind", "Noor")[1])
        self.assertEqual(self.draai(self.pad.parent / "weg.db")[0], 1)

    def test_het_programma_toont_ze_nergens(self):
        """Fase 1 is onzichtbaar meten: geen scherm en geen rapport gebruikt de punten."""
        for map_ in ("terminal", "kern"):
            for pad in (WORTEL / "leeravontuur" / map_).rglob("*.py"):
                if pad.name != "vaardigheidspunten.py":
                    self.assertNotIn("vaardigheidspunten", pad.read_text(encoding="utf-8"), pad)


if __name__ == "__main__":
    unittest.main()
