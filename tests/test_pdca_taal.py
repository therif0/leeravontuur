"""PDCA module 3 (Taal): wat de tocht door alle Taal-schermen (80×24) vond, en de regels die het nu bewaken."""

import random
import unittest

from leeravontuur.kern import leerlijnen
from leeravontuur.kern.leerjaren import LEERJAREN
from leeravontuur.kern.taal import zinnenmachine as M
from leeravontuur.kern.taal import zinsontleding as Z
from leeravontuur.terminal import indeling as I
from leeravontuur.terminal.tekst import regels

SMAL = 56  # de binnenbreedte van het vak Vraag in Taal op 80×24 (het smalste scherm)


class TestMeldingZinsdelenPast(unittest.TestCase):
    """Een foute keuze in Zinsdelen geeft een melding van hoogstens MELDING_TAAL_MAX regels: meer wordt afgeknipt
    (de tocht vond 'De pv staat niet altijd vooraan, …' op drie regels, de laatste viel weg)."""

    def test_elke_denkfout_past(self):
        for jaar in LEERJAREN:
            p = leerlijnen.parameters("taal.zinsontleding", jaar)
            for zb in [*p["zinsbouw"], *(z for z in p.get("twee_pv", ()) if z in M.ZINSBOUW)]:
                for seed in range(15):
                    z = M.maak(zb, random.Random(seed), p["tijden"], p["max_woorden"], p["zonder_lv"])
                    for label in Z.stappen(z, p["delen"]):
                        keuzes = [None, *((i,) for i, w in enumerate(z.woorden) if not w.leesteken)]
                        for keuze in keuzes:
                            d = Z.diagnose(z, label, keuze)
                            if d:
                                self.assertLessEqual(len(regels("✘ " + d[1], SMAL)), I.MELDING_TAAL_MAX,
                                                     (jaar, zb, label, z.tekst, d[1]))
                        self.assertLessEqual(len(regels("✘ " + Z.uitleg(z, label), SMAL)), I.MELDING_TAAL_MAX,
                                             (jaar, zb, label, z.tekst))


if __name__ == "__main__":
    unittest.main()


class TestLeerstofZonderKnik(unittest.TestCase):
    """Een zin in de leerstof die over twee regels loopt, past op 80×24 op elke regel: anders breekt het vak Leerstof
    de eerste regel nog eens en staat er een stukje alleen ('Ze / staan voor een / zelfstandig naamwoord')."""

    def test_geen_lange_regel_met_een_vervolg(self):
        from leeravontuur.kern.catalogus import ONDERWERPEN
        for oid, o in ONDERWERPEN.items():
            if not oid.startswith("taal."):
                continue
            r = [x[0] if isinstance(x, tuple) else x for x in o.spiekbrief()]
            for a, b in zip(r, r[1:]):
                tabel = "  " in a.strip()  # kolommen: die breken netjes met inspringen
                vervolg = b.strip()[:1].islower() and not a.rstrip().endswith((".", ":", "?", "!"))
                self.assertFalse(len(a) > 55 and not tabel and vervolg, (oid, a, b))
