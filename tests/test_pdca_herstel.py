"""PDCA module 6 (0.99.7): de kleine issues uit de PDCA (#187, #191, #189)."""
import curses
import random
import unittest
from unittest import mock

from leeravontuur.kern.catalogus import ONDERWERPEN
from leeravontuur.terminal.oefenaar import Oefenaar

try:
    from .test_schermen import ESC, OK, Basis, naar
except ImportError:
    from test_schermen import ESC, OK, Basis, naar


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
                    delen = [d.strip() for d in " ".join(tekst.split()).rstrip(".").split("=")]
                    self.assertFalse(len(delen) >= 2 and " = ".join(delen[:2]) in zo, (oid, v.sleutel, zo, tekst))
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


class TestUitlegBladert(Basis):
    """#189: een lange uitleg na het nakijken eindigde op 80×24 op "…"; nu blader je in het vak "Wat ging er mis?", zoals
    in de Leerstof (1.4.2: overal pagina's)."""

    LANG = [f"Regel {i} van de uitleg." for i in range(1, 15)]

    def speel_fout(self, na):
        o = ONDERWERPEN["wiskunde.breuken.optellen"]
        v = o.maak("5", rng=random.Random(3), data={"soort": "ongelijknamig"})
        with mock.patch.object(Oefenaar, "nieuwe_vragen", lambda self, o_, jaar: [(o, v)]), \
                mock.patch.object(type(o), "uitleg", lambda self, v_: list(TestUitlegBladert.LANG)), \
                mock.patch.object(type(o), "oplossing_of_niets", lambda self, v_: None):
            scherm, _ = self.speel([*naar(o, "Enter"), "1", curses.KEY_DOWN, "2", OK, "1", curses.KEY_DOWN, "2", OK,
                                    *na, ESC, ESC, ESC, ESC, ESC, ESC])
        return [b for b in scherm.beelden if "Wat ging er mis?" in b and "✘ Niet juist" in b]

    def test_eerst_het_begin_met_pijl_omlaag(self):
        beeld = self.speel_fout([])[-1]
        self.assertIn("Regel 1 van de uitleg.", beeld)
        self.assertNotIn("Regel 14 van de uitleg.", beeld)
        self.assertIn("pagina 1 van", beeld)
        self.assertIn("PgDn ▶", beeld)
        self.assertNotIn("│ …", beeld)

    def test_pgdn_toont_het_einde(self):
        beeld = self.speel_fout([curses.KEY_NPAGE, curses.KEY_NPAGE, curses.KEY_NPAGE])[-1]
        self.assertIn("Regel 14 van de uitleg.", beeld)
        self.assertIn("◀ PgUp", beeld)
        self.assertNotIn("PgDn ▶", beeld)

    def test_wiel_en_klik(self):
        beelden = self.speel_fout([("wiel", 1), ("wiel", 1), ("wiel", 1), ("wiel", 1),
                                   *[("klik_op", ("blad", "uitleg", -1))] * 4])
        self.assertTrue(any("Regel 14 van de uitleg." in b for b in beelden))
        self.assertIn("Regel 1 van de uitleg.", beelden[-1])


if __name__ == "__main__":
    unittest.main()
