"""De titel en tekst van een uitgave komen uit precies de bijhorende changelog-sectie."""

import unittest

from tools.release_notes import release_notities


class TestReleaseNotities(unittest.TestCase):
    def test_selecteert_exact_de_gevraagde_sectie(self):
        titel, tekst = release_notities(
            "## 0.75.0 — Windows-uitgave\nEerste regel.\nTweede regel.\n"
            "\n## 0.74.0 — Avatar\nOudere tekst.\n",
            "0.75.0",
        )
        self.assertEqual(titel, "0.75.0 — Windows-uitgave")
        self.assertEqual(tekst, "Eerste regel.\nTweede regel.")

    def test_ontbrekende_versie_is_een_fout(self):
        with self.assertRaisesRegex(ValueError, "Geen changelog-sectie"):
            release_notities("## 0.74.0 — Avatar\nTekst.\n", "0.75.0")

    def test_leeg_gedeelte_is_een_fout(self):
        with self.assertRaisesRegex(ValueError, "sectie.*leeg"):
            release_notities("## 0.75.0 — Windows-uitgave\n\n## 0.74.0\nTekst.", "0.75.0")


if __name__ == "__main__":
    unittest.main()
