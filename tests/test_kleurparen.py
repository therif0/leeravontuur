"""De kleurparen van de pixels raken nooit op (1.9.0: een achtergrond vraagt er veel). Zonder echte terminal."""

import curses
import unittest
from unittest import mock

from leeravontuur.kern import avatar as A
from leeravontuur.terminal import avatar as AV
from leeravontuur.terminal import thema


def paren_van(config):
    raster = A.teken(config, "blij")
    return {(raster[y][x], raster[y + 1][x]) for y in range(0, A.GROOTTE, 2) for x in range(A.GROOTTE)
            if raster[y][x] or raster[y + 1][x]}


class TestKleurparen(unittest.TestCase):
    def setUp(self):
        self.gemaakt = {}
        for naam, waarde in {"COLORS": 256, "COLOR_PAIRS": 256}.items():
            self.zet(naam, waarde)
        for naam, functie in {"init_pair": lambda n, v, a: self.gemaakt.__setitem__(n, (v, a)),
                              "color_pair": lambda n: n << 8}.items():
            p = mock.patch.object(curses, naam, side_effect=functie)
            p.start()
            self.addCleanup(p.stop)
        p = mock.patch.dict(thema._paren, clear=True)
        p.start()
        self.addCleanup(p.stop)

    def zet(self, naam, waarde):
        p = mock.patch.object(curses, naam, waarde, create=True)
        p.start()
        self.addCleanup(p.stop)

    def teken(self, config):
        for boven, onder in paren_van(config):
            attr = thema.pixel(boven, onder) if boven else thema.pixel(onder)
            self.assertGreater(attr, 0, (config, boven, onder))

    def test_dezelfde_kleur_op_het_scherm_is_een_paar(self):
        self.assertEqual(thema.pixel("#ffffff", "#000000"), thema.pixel("#fffffe", "#000001"))
        self.assertEqual(len(self.gemaakt), 1)

    def test_heel_de_winkel_bekijken_met_256_paren(self):
        for achter in A.opties("achtergrond"):
            for dier in A.opties("huisdier"):
                for kleur in A.opties("kleur"):
                    thema.nieuw_beeld()
                    self.teken({"achtergrond": achter, "huisdier": dier, "kleur": kleur, "hoed": "bloemenkrans",
                                "hand": "bloem", "aura": "aurora"})
        self.assertLess(max(self.gemaakt), 256)

    def test_een_terminal_die_65536_paren_belooft(self):
        """Een teken onthoudt zijn paar in 8 bits: curses.color_pair(300) geeft paar 44, met de kleuren van iets anders."""
        self.zet("COLOR_PAIRS", 65536)
        self.test_heel_de_winkel_bekijken_met_256_paren()

    def test_na_andere_schermkleuren_houdt_de_avatar_zijn_kleuren(self):
        """Op Windows wist start_color() alle kleurparen (PDCurses): de avatar werd wit na Mijn avatar › Schermkleuren."""
        self.zet("has_colors", lambda: True)
        self.zet("start_color", self.gemaakt.clear)
        self.zet("use_default_colors", lambda: None)
        config = {**A.STANDAARD, "kleur": "rood"}
        for naam in ("standaard", "rood-groen", "standaard"):
            with self.subTest(naam):
                thema.maak(naam)
                self.teken(config)
                for boven, onder in paren_van(config):
                    attr = thema.pixel(boven, onder) if boven else thema.pixel(onder)
                    voor = thema._naar_256(boven or onder)
                    self.assertEqual(self.gemaakt.get(attr >> 8, (None,))[0], voor, "dit kleurpaar bestaat niet meer")

    def test_een_oude_terminal_toont_de_avatar_zonder_achtergrond(self):
        self.zet("COLORS", 8)
        self.zet("COLOR_PAIRS", 64)
        config = {**A.STANDAARD, "achtergrond": "nacht", "kleur": "rood"}
        self.assertEqual(AV._raster(config, "blij"), A.teken({"kleur": "rood"}, "blij"))
        self.zet("COLOR_PAIRS", 256)
        self.assertEqual(AV._raster(config, "blij"), A.teken(config, "blij"))


if __name__ == "__main__":
    unittest.main()
