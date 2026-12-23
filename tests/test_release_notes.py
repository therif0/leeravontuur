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

    def test_een_tussenversie_neemt_de_herstelversies_mee(self):
        log = "## 1.4.1 — d\nVier.\n\n## 1.4.0 — c\nDrie.\n\n## 1.3.2 — b\nTwee.\n\n## 1.3.1\nEen.\n\n## 1.3.0 — a\nNul.\n"
        titel, tekst = release_notities(log, "1.4.0")
        self.assertEqual(titel, "1.4.0 — c")
        self.assertEqual(tekst, "Drie.\n\n## 1.3.2 — b\nTwee.\n\n## 1.3.1\nEen.")
        self.assertEqual(release_notities(log, "1.4.1")[1], "Vier.")
        self.assertEqual(release_notities(log, "1.3.0")[1], "Nul.")

    def test_de_versies_zonder_eigen_release_staan_eronder(self):
        log = "## 1.6.0 — e\nVijf.\n\n## 1.5.0 — d\nVier.\n\n## 1.4.1\nX.\n\n## 1.4.0 — c\nDrie.\n\n## 1.3.0 — a\nNul.\n"
        ook = "\n\n## Ook nieuw sinds 1.3.0\n- 1.5.0 — d\n- 1.4.0 — c"
        self.assertEqual(release_notities(log, "1.6.0", ["v1.10.0", "v1.3.0", "v1.0.0", "proef"])[1], "Vijf." + ook)
        self.assertEqual(release_notities(log, "1.6.0", ["v1.5.0", "v1.3.0"])[1], "Vijf.")
        self.assertEqual(release_notities(log, "1.4.0", ["v1.6.0"])[1], "Drie.")

    def test_ontbrekende_versie_is_een_fout(self):
        with self.assertRaisesRegex(ValueError, "Geen changelog-sectie"):
            release_notities("## 0.74.0 — Avatar\nTekst.\n", "0.75.0")

    def test_leeg_gedeelte_is_een_fout(self):
        with self.assertRaisesRegex(ValueError, "sectie.*leeg"):
            release_notities("## 0.75.0 — Windows-uitgave\n\n## 0.74.0\nTekst.", "0.75.0")


if __name__ == "__main__":
    unittest.main()
