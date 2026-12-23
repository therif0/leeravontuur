"""Genoeg verschillende vragen per leerjaar: Taal (#158, werk/afgewerkt/taal/kaartjesmaker.md) en Frans (#226)."""

import random
import unittest

from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
from leeravontuur.kern import leerlijnen
from leeravontuur.kern.onderwerp import ONDERWERPEN
from leeravontuur.kern.taal.schrijven import TEKST_ORDENEN, ZINNEN_VERBINDEN
from leeravontuur.kern.taal.woordenschat import SYNONIEMEN, TAAL_EN_MENSEN, UITDRUKKINGEN, WOORDEN_MAKEN

MINSTENS = 60   # zes reeksen van 10 zonder herhaling (30 in ronde 1; sinds 1.2.5 haalt elk onderwerp van Taal 60)
# kaartjes; Soorten zinnen: tests/test_kaartjesmaker.py
AANGEVULD = (ZINNEN_VERBINDEN, TAAL_EN_MENSEN, TEKST_ORDENEN, UITDRUKKINGEN, SYNONIEMEN, WOORDEN_MAKEN)
JAREN = ("3", "4", "5", "6", "m1")
# Frans, aangevuld in 1.8 (werk/afgewerkt/frans/aanvullen.md, A1 en A2). De derde regel: A4 (1.14).
FRANS = tuple(f"frans.{x}" for x in (
    "lidwoorden.deel", "lidwoorden.samen", "lidwoorden.structuren", "zinnen.antwoorden", "zinnen.verbinden",
    "lezen.naar_nl", "lezen.naar_fr", "lezen.raden", "cultuur.waar", "cultuur.belgie", "cultuur.weetjes",
    "lidwoorden.markeerders", "lidwoorden.bijvoeglijk", "woordenschat.woordveld", "voornaamwoorden.onderwerp", "voornaamwoorden.beklemtoond",
    "voornaamwoorden.vragend", "voornaamwoorden.lijdend", "zinnen.bouwen", "zinnen.ontkennen", "zinnen.vragen"))
FRANS_JAREN = ("5", "6")   # in het 4de begint Frans pas: kortere lijsten


class TestGenoegVragen(unittest.TestCase):
    def test_genoeg_verschillende_kaartjes_per_leerjaar(self):
        for o in AANGEVULD:
            for jaar in JAREN:
                vragen = {(o.tekst(k), str(k["juist"])) for k in o.kaartjes(leerlijnen.parameters(o.id, jaar))}
                self.assertGreaterEqual(len(vragen), MINSTENS, (o.id, jaar))

    def test_heel_taal_heeft_genoeg_vragen_per_leerjaar(self):
        """Wat het kind echt krijgt (maak_met), voor elk onderwerp van Taal, ook een nieuw (#158)."""
        taal = [o for id_, o in ONDERWERPEN.items() if id_.startswith("taal.")]
        self.assertGreater(len(taal), 20)
        self._genoeg(taal, JAREN)

    def test_frans_heeft_genoeg_vragen_per_leerjaar(self):
        self._genoeg([ONDERWERPEN[id_] for id_ in FRANS], FRANS_JAREN)

    def _genoeg(self, onderwerpen, jaren):
        for o in onderwerpen:
            for jaar in jaren:
                p, rng, vragen = leerlijnen.parameters(o.id, jaar), random.Random(1), set()
                for _ in range(3000):
                    v = o.maak_met(p, rng)
                    vragen.add((v.tekst, str(v.antwoord)))
                    if len(vragen) >= MINSTENS:
                        break
                self.assertGreaterEqual(len(vragen), MINSTENS, (o.id, jaar))

    def test_begin_midden_en_slot_in_evenwicht(self):
        """Leerjaar 3: geen van de drie antwoorden komt veel vaker voor, zodat gokken niet loont."""
        ks = TEKST_ORDENEN.kaartjes(leerlijnen.parameters(TEKST_ORDENEN.id, "3"))
        aantal = [sum(k["juist"] == a for k in ks) for a in ("het begin", "het midden", "het slot")]
        self.assertLessEqual(max(aantal) - min(aantal), 2, aantal)

    def test_elk_soort_vraag_en_voegwoord_komt_genoeg_voor(self):
        """De matrix van leerjaar 3 heeft geen gaten: elk voegwoord is minstens 6 keer juist, elke soort 10 keer."""
        ks = ZINNEN_VERBINDEN.kaartjes(leerlijnen.parameters(ZINNEN_VERBINDEN.id, "3"))
        for woord in ("en", "maar", "want", "of", "toen", "omdat", "dus"):
            self.assertGreaterEqual(sum(k["juist"].lower() == woord for k in ks), 6, woord)
        ks = TAAL_EN_MENSEN.kaartjes(leerlijnen.parameters(TAAL_EN_MENSEN.id, "3"))
        for soort in ("formeel", "communicatie", "taalsoort"):
            self.assertGreaterEqual(sum(k["soort"] == soort for k in ks), 10, soort)

    def test_en_is_nooit_een_foute_keuze_waar_het_ook_kan(self):
        """'en' past in bijna elke gewone zin: het is alleen fout als de pv achteraan staat (zv_volgorde)."""
        for k in ZINNEN_VERBINDEN.alle():
            if k["soort"] == "voegwoord":
                self.assertIn(k["fout"].get("en"), (None, "zv_volgorde"), k["id"])

    def test_een_juist_voegwoord_is_ook_vaak_een_foute_keuze(self):
        """Anders leert een kind: staat 'en' erbij, dan is het altijd juist (de ontwikkelaar, 22/12/2026)."""
        ks = ZINNEN_VERBINDEN.kaartjes(leerlijnen.parameters(ZINNEN_VERBINDEN.id, "3"))
        for woord in {k["juist"].lower() for k in ks}:
            self.assertGreaterEqual(sum(woord in map(str.lower, k["fout"]) for k in ks), 5, woord)

    def test_een_fout_komt_terug_als_dezelfde_vraag(self):
        for o in AANGEVULD:
            for jaar in ("3", "6"):
                p = leerlijnen.parameters(o.id, jaar)
                for k in o.kaartjes(p):
                    v = o.maak_met(p, random.Random(1), {"onderwerp": f"{o.prefix}/{k['id']}"})
                    self.assertEqual(o.onderwerp_van_sleutel(v.sleutel), f"{o.prefix}/{k['id']}")
                    terug = o.maak_met(p, random.Random(2), o.herhaal_data(v))
                    self.assertEqual((terug.sleutel, terug.tekst, terug.antwoord), (v.sleutel, v.tekst, v.antwoord))


if __name__ == "__main__":
    unittest.main()
