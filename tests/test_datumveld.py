"""Een datum kiezen (0.45.0, #105): het vak met het patroon ../../.... en de kalender (kern/datumveld.py)."""

import unittest
from datetime import date

from leeravontuur.kern import datumveld as DV

VANDAAG = date(2026, 12, 8)


class TestVak(unittest.TestCase):
    def veld(self, cijfers="", begin=None):
        v = DV.DatumVeld(VANDAAG, begin)
        for c in cijfers:
            v.typ(c)
        return v

    def test_patroon_en_cursor(self):
        v = self.veld()
        self.assertEqual((v.tekst(), v.cursor()), ("../../....", 0))
        v = self.veld("011")
        self.assertEqual((v.tekst(), v.cursor()), ("01/1./....", 4))  # de / wordt overgeslagen
        v = self.veld("01102026")
        self.assertEqual((v.tekst(), v.cursor()), ("01/10/2026", 10))

    def test_alleen_cijfers_en_een_vol_vak_begint_opnieuw(self):
        v = self.veld("0a1/-.10 2026")
        self.assertEqual(v.tekst(), "01/10/2026")
        self.assertFalse(v.typ(None))
        self.assertFalse(v.typ("²"))  # isdigit() zou dit wel een cijfer noemen
        v.typ("3")
        self.assertEqual(v.tekst(), "3./../....")

    def test_backspace(self):
        v = self.veld("0110")
        v.terug()
        self.assertEqual(v.tekst(), "01/1./....")
        for _ in range(5):
            v.terug()
        self.assertEqual(v.tekst(), "../../....")

    def test_datum_en_fout(self):
        self.assertEqual(self.veld("01102026").datum(), date(2026, 10, 1))
        self.assertEqual(self.veld("29022028").datum(), date(2028, 2, 29))  # schrikkeljaar
        for cijfers in ("31022026", "29022027", "00012026", "01132026", "01010000"):
            self.assertIsNone(self.veld(cijfers).datum(), cijfers)
            self.assertEqual(self.veld(cijfers).fout(), DV.ONGELDIG)
        self.assertEqual(self.veld().fout(), DV.LEEG)
        self.assertEqual(self.veld("0110").fout(), DV.ONGELDIG)
        self.assertIsNone(self.veld("01102026").fout())

    def test_een_volledige_datum_zet_de_kalender(self):
        v = self.veld("0110202")
        self.assertEqual(v.maand, (2026, 12))
        v.typ("6")
        self.assertEqual(v.maand, (2026, 10))


class TestKalender(unittest.TestCase):
    def test_begint_bij_vandaag_of_de_begindatum(self):
        v = DV.DatumVeld(VANDAAG)
        self.assertEqual((v.maand, v.gekozen), ((2026, 12), None))
        v = DV.DatumVeld(VANDAAG, VANDAAG)
        self.assertEqual((v.tekst(), v.gekozen), ("08/12/2026", VANDAAG))

    def test_pijltjes_vanaf_vandaag_en_over_de_grens(self):
        v = DV.DatumVeld(VANDAAG)
        v.schuif(1)
        self.assertEqual(v.gekozen, date(2026, 12, 9))
        v.schuif(7 * 4)
        self.assertEqual((v.gekozen, v.maand, v.tekst()), (date(2027, 1, 6), (2027, 1), "06/01/2027"))
        v.schuif(-7)
        self.assertEqual(v.gekozen, date(2026, 12, 30))

    def test_bladeren_een_dag_gaat_mee(self):
        v = DV.DatumVeld(VANDAAG, date(2027, 1, 31))
        v.blader(1)
        self.assertEqual(v.gekozen, date(2027, 2, 28))
        v.blader(-2)
        self.assertEqual(v.gekozen, date(2026, 12, 28))
        v = DV.DatumVeld(VANDAAG)
        v.blader(-12)
        self.assertEqual((v.maand, v.gekozen), ((2025, 12), None))
        v.schuif(1)  # vandaag staat niet in die maand: vanaf de eerste dag
        self.assertEqual(v.gekozen, date(2025, 12, 2))

    def test_klik_op_een_dag(self):
        v = DV.DatumVeld(VANDAAG)
        v.blader(1)
        v.kies_dag(15)
        self.assertEqual((v.gekozen, v.tekst()), (date(2027, 1, 15), "15/01/2027"))

    def test_grenzen_van_de_kalender(self):
        v = DV.DatumVeld(VANDAAG, date(9999, 12, 31))
        v.schuif(1)
        v.blader(1)
        self.assertEqual(v.gekozen, date(9999, 12, 31))
        v = DV.DatumVeld(VANDAAG, date(1, 1, 1))
        v.schuif(-1)
        v.blader(-1)
        self.assertEqual(v.gekozen, date(1, 1, 1))

    def test_plekken_en_kop(self):
        p = DV.kalender_plekken(2026, 12)  # 1 december 2026 is een dinsdag
        self.assertEqual((p[1], p[7], p[31]), ((0, 4), (1, 0), (4, 12)))
        self.assertEqual(DV.DatumVeld(VANDAAG).kop(), "December 2026")
        self.assertEqual(DV.DAGEN_KOP, "ma  di  wo  do  vr  za  zo")


if __name__ == "__main__":
    unittest.main()
