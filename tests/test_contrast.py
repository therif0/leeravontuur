"""Leesbaar in elke terminal: het programma heeft zijn eigen achtergrond en vaste kleuren, en elke rol haalt in elk
thema een contrast van minstens 4,5 (WCAG 2.1 AA). Een melding in het rood heeft altijd ook een symbool."""

import curses
import unittest
from unittest import mock

from leeravontuur.kern import rapporten
from leeravontuur.kern import werkwijze as W
from leeravontuur.terminal import achtergrond as AC
from leeravontuur.terminal import thema
from leeravontuur.terminal.nepscherm import NepScherm
from leeravontuur.terminal.tekst import melding_regels, uitleg_regels


def rgb(nummer):
    if nummer >= 232:
        return (8 + 10 * (nummer - 232),) * 3
    nummer -= 16
    trap = (0, 95, 135, 175, 215, 255)
    return trap[nummer // 36], trap[nummer // 6 % 6], trap[nummer % 6]


def contrast(voor, achter):
    def licht(nummer):
        k = [c / 255 / 12.92 if c <= 10 else ((c / 255 + 0.055) / 1.055) ** 2.4 for c in rgb(nummer)]
        return 0.2126 * k[0] + 0.7152 * k[1] + 0.0722 * k[2]
    a, b = sorted((licht(voor), licht(achter)), reverse=True)
    return (a + 0.05) / (b + 0.05)


class TestAchtergrond(unittest.TestCase):
    def test_het_antwoord_van_de_terminal(self):
        self.assertEqual(AC.lees(b"\x1b]11;rgb:ffff/ffff/ffff\x07\x1b[?62;c"), (1, 1, 1))
        self.assertEqual(AC.lees(b"\x1b]11;rgb:00/00/00\x1b\\"), (0, 0, 0))
        self.assertIsNone(AC.lees(b"\x1b[?6c"))

    def test_donker_blijft_van_de_terminal(self):
        for hexa, donker in (("000000", True), ("0c0c0c", True), ("171421", True), ("1e1e1e", True), ("300a24", True),
                             ("ffffff", False), ("33cc33", False), ("002b36", False), ("444444", False)):
            with self.subTest(hexa):
                self.assertEqual(AC.is_donker(tuple(int(hexa[i:i + 2], 16) / 255 for i in (0, 2, 4))), donker)
        self.assertFalse(AC.is_donker(None))   # onbekend: onze eigen achtergrond, altijd leesbaar

    def test_op_een_donkere_terminal_tekenen_we_geen_achtergrond(self):
        with mock.patch.object(thema, "eigen_achtergrond", False):
            self.assertEqual(thema._kleur(-1, True), -1)
        self.assertEqual(thema._kleur(-1, True), thema._ACHTER[0])


class TestContrast(unittest.TestCase):
    def test_ook_op_de_lichtste_donkere_achtergrond(self):
        for naam, palet in thema.PALETTEN.items():
            for rol, (voor, achter, _) in palet.items():
                if achter == -1:
                    with self.subTest(thema=naam, rol=rol):
                        licht = AC.licht([c / 255 for c in rgb(thema._kleur(voor, True))])
                        self.assertGreaterEqual((licht + 0.05) / (AC.DONKER + 0.05), 3 if rol.startswith("rand") else 4.5)

    def test_elke_rol_in_elk_thema_is_te_lezen(self):
        for naam, palet in thema.PALETTEN.items():
            for rol, (voor, achter, _) in palet.items():
                with self.subTest(thema=naam, rol=rol):
                    minstens = 3 if rol in ("rand", "rand_focus") else 4.5  # een rand is geen tekst
                    self.assertGreaterEqual(contrast(thema._kleur(voor, True), thema._kleur(achter, True)), minstens)

    def test_vaste_kleuren_de_terminal_kiest_niets(self):
        """De kleuren 0 tot 15 en -1 kiest de terminal zelf: een wit venster of groen op zwart maakt ze onleesbaar."""
        for naam, palet in thema.PALETTEN.items():
            for rol, (voor, achter, _) in palet.items():
                for kleur in (voor, achter):
                    with self.subTest(thema=naam, rol=rol):
                        self.assertGreaterEqual(thema._kleur(kleur, True), 16)

    def test_pixels_zonder_achtergrond_krijgen_die_van_het_programma(self):
        gemaakt = {}
        with mock.patch.multiple(curses, create=True, COLORS=256, COLOR_PAIRS=256,
                                 init_pair=lambda n, v, a: gemaakt.__setitem__(n, (v, a)), color_pair=lambda n: n << 8), \
                mock.patch.dict(thema._paren, clear=True):
            thema.pixel("#ff0000")
            thema.rol_pixel("lijn")
        self.assertEqual({a for _, a in gemaakt.values()}, {thema._ACHTER[0]})


class TestSymbool(unittest.TestCase):
    def test_een_rode_melding_heeft_altijd_een_symbool(self):
        self.assertEqual(melding_regels(W.LEEG, 60, 2, "fout"), ["! " + W.LEEG])
        self.assertEqual(melding_regels("✘ Kijk nog eens.", 60, 2, "fout"), ["✘ Kijk nog eens."])
        self.assertEqual(melding_regels("Samengevoegd.", 60, 2, "info"), ["Samengevoegd."])
        self.assertEqual(W.met_symbool("", "fout"), "")

    def test_de_tweede_kans(self):
        self.assertEqual(W.tweede_kans(W.NOG_NIET), "✘ " + W.NOG_NIET)
        self.assertEqual(W.tweede_kans("Bijna! Let op het accent."), "! Bijna! Let op het accent.")


class TestWeinigKleur(unittest.TestCase):
    def test_de_uitleg_is_gewone_tekst_en_alleen_een_kop_heeft_een_kleur(self):
        uit = uitleg_regels([("✘ Niet juist.", "fout"), "Tel de tientallen bij elkaar op.", ("30 + 40 = 70", "")], 60)
        self.assertEqual([rol for _, rol in uit], ["fout", "", ""])

    def test_een_aankoop_is_geen_fout(self):
        opslag = mock.Mock()
        opslag.punten_log.return_value = [{"tijdstip": "2026-12-25T10:00:00+00:00", "punten": n, "reden": "x"} for n in (8, -40)]
        (tekst, verdiend), (_, betaald) = rapporten.punten_regels(opslag, 1)
        (plaats, lengte, rol), = verdiend
        self.assertEqual((tekst[plaats:plaats + lengte].strip(), rol, betaald), ("+8", "goed", ""))


class TestVoetbalk(unittest.TestCase):
    def test_esc_staat_altijd_laatst_en_valt_nooit_weg(self):
        from leeravontuur.kern.instellingen import Instellingen
        from leeravontuur.terminal.scherm import Scherm
        win = NepScherm()
        s = Scherm(win, Instellingen(), kleuren=False)
        s.voet([("Enter", "ok", None), ("Esc", "stoppen", None), ("F3", "rustig", None)])
        self.assertIn("[F3] rustig  [Esc] stoppen", "".join(win.raster[-1]))
        s.voet([("Esc", "stoppen", None)] + [(f"F{i}", "een lange uitleg", None) for i in range(1, 12)])
        self.assertTrue("".join(win.raster[-1]).rstrip().endswith("[Esc] stoppen"))


if __name__ == "__main__":
    unittest.main()
