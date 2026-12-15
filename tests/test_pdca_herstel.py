"""PDCA module 6 (0.99.7): de kleine issues uit de PDCA (#187, #191, #189)."""
import random
import unittest

from leeravontuur.kern.catalogus import ONDERWERPEN


def _vragen_met_stappen(oid, n=60):
    o = ONDERWERPEN[oid]
    for lj in "3456":
        rng = random.Random(187)
        for _ in range(n):
            try:
                v = o.maak(lj, rng=rng)
            except Exception:
                continue
            opl = o.oplossing_of_niets(v) if o.klad_voor(v) else None
            if opl and opl.stappen:
                yield o, v, opl


class TestGeenDubbeleBerekening(unittest.TestCase):
    """#187: onder "Zo kan het" stond dezelfde berekening nog eens in het waarom."""

    TOPICS = ["wiskunde.breuken.optellen", "wiskunde.hoofdrekenen.splitsen", "wiskunde.hoofdrekenen.plusmin",
              "wiskunde.eenheden.klok", "wiskunde.breuken.van"]

    def test_geen_berekening_twee_keer(self):
        gezien = 0
        for oid in self.TOPICS:
            for o, v, opl in _vragen_met_stappen(oid):
                zo = " ".join(" ".join(st.reken.split()) for st in opl.stappen)
                for r in o.waarom_na(v, opl):
                    tekst = r[0] if isinstance(r, tuple) else r
                    gewoon = " ".join(tekst.split()).rstrip(".")
                    self.assertFalse("=" in gewoon and gewoon in zo, (oid, v.sleutel, zo, tekst))
                gezien += 1
        self.assertGreater(gezien, 100)

    def test_breuken_gelijknamig_maken_blijft(self):
        """De uitleg die niet in de stappen staat (gelijknamig maken), blijft wel."""
        for o, v, opl in _vragen_met_stappen("wiskunde.breuken.optellen"):
            uitleg = o.uitleg(v)
            if uitleg[0].startswith("Maak eerst gelijknamig"):
                self.assertEqual(o.waarom_na(v, opl)[0], uitleg[0])
                return
        self.fail("geen vraag met ongelijke noemers gevonden")

    def test_waarom_van_de_stappen_wint(self):
        """Hebben de stappen zelf een waarom, dan is dat het waarom (zoals voordien)."""
        for oid, o in ONDERWERPEN.items():
            for o, v, opl in _vragen_met_stappen(oid, n=5):
                eigen = [st.waarom for st in opl.stappen if st.waarom]
                if eigen:
                    self.assertEqual(o.waarom_na(v, opl), eigen)
                    return
        self.skipTest("geen onderwerp met een waarom per stap")


class TestTijdEnWoordbeeld(unittest.TestCase):
    """#191: de tijd na een antwoord stond soms alleen op een regel; ei/ij zei twee keer "woordbeeld"."""

    def test_tijd_staat_nooit_alleen(self):
        from leeravontuur.terminal.tekst import regels
        for kop in ("✘ Niet juist. Het juiste antwoord is trein.  (1 s)", "✔ Goed zo!  (12 s)  +5 punten",
                    "✘ Niet juist.  (3 s)"):
            for breed in range(14, len(kop) + 2):
                for r in regels(kop, breed):
                    self.assertFalse(r.strip().startswith("("), (kop, breed, regels(kop, breed)))

    def test_ei_uitleg_herhaalt_de_denkfout_niet(self):
        o = ONDERWERPEN["taal.spelling.ei_au"]
        rng = random.Random(191)
        gezien = 0
        for lj in "3456":
            for _ in range(40):
                try:
                    v = o.maak(lj, rng=rng)
                except Exception:
                    continue
                if not v.data or v.data.get("soort", "ei") != "ei":
                    continue
                self.assertNotIn("woordbeeld", " ".join(map(str, o.uitleg(v))), v.sleutel)
                gezien += 1
        self.assertGreater(gezien, 10)


if __name__ == "__main__":
    unittest.main()
