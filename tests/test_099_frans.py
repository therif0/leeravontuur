"""0.99.0 Frans compleet: geen herhaling meer in een reeks Frans (#182).

Frans begint op het niveau "begin Frans" (leerjaar 4). Daar hadden 12 onderwerpen minder dan 12 kaartjes
(Cultuur › Waar spreekt men Frans? maar 3), zodat een reeks van 10 vragen al na een paar vragen herhaalde.
Deze tests bewaken dat elk Frans onderwerp met kaartjes op elk niveau genoeg kaartjes heeft.
"""

import random
import unittest

from leeravontuur.kern import catalogus as C, leerlijnen as L
from leeravontuur.kern.kaartjes import Kaartjes
from leeravontuur.kern.taal import spelling as SP

MIN_KAARTJES = 12   # een reeks is 10 vragen: met 12 kaartjes komt er geen enkele twee keer


def frans_kaartjes():
    alle = C.ONDERWERPEN.items() if isinstance(C.ONDERWERPEN, dict) else [(o.id, o) for o in C.ONDERWERPEN]
    return sorted((oid, o) for oid, o in alle if oid.startswith("frans.") and isinstance(o, Kaartjes))


def aantal_per_niveau(o):
    return {j: len(o.kaartjes(o.parameters(j))) for j in L.LEERJAREN if o.parameters(j) is not None}


class TestGenoegKaartjes(unittest.TestCase):
    def test_er_zijn_frans_onderwerpen_met_kaartjes(self):
        self.assertGreaterEqual(len(frans_kaartjes()), 20)

    def test_elk_niveau_minstens_12_kaartjes(self):
        for oid, o in frans_kaartjes():
            for jaar, n in aantal_per_niveau(o).items():
                with self.subTest(onderwerp=oid, leerjaar=jaar):
                    self.assertGreaterEqual(n, MIN_KAARTJES)

    def test_ook_zonder_accenten_minstens_10(self):
        """In de ASCII-modus vallen kaartjes weg waarvan twee keuzes zonder accent gelijk zijn (a en à)."""
        oud = SP.ZONDER_TEKENS
        SP.ZONDER_TEKENS = True
        try:
            for oid, o in frans_kaartjes():
                for jaar, n in aantal_per_niveau(o).items():
                    with self.subTest(onderwerp=oid, leerjaar=jaar):
                        self.assertGreaterEqual(n, 10)
        finally:
            SP.ZONDER_TEKENS = oud


class TestReeksZonderHerhaling(unittest.TestCase):
    def test_tien_vragen_begin_frans_allemaal_anders(self):
        """Zoals een reeks: elke vraag vermijdt de vorige (Onderwerp.maak met vermijd)."""
        for oid, o in frans_kaartjes():
            with self.subTest(onderwerp=oid):
                rng = random.Random(oid)
                gezien = []
                for _ in range(10):
                    gezien.append(o.maak("4", vermijd=set(gezien), rng=rng).sleutel)
                self.assertEqual(len(set(gezien)), 10, gezien)


class TestCultuurBelgisch(unittest.TestCase):
    """Een paar nieuwe kaartjes van #182: België eerst, met wat de Fransen anders zeggen."""

    def kaartjes(self):
        return {k["id"]: k for k in dict(frans_kaartjes())["frans.cultuur.waar"].alle()}

    def test_nieuwe_kaartjes_er(self):
        ks = self.kaartjes()
        for kid in ("rijsel", "duinkerke", "la_belgique", "nonante", "tantot", "praline", "dejeuner", "vlag"):
            self.assertIn(kid, ks)

    def test_nonante_belgisch_quatre_vingt_dix_frans(self):
        k = self.kaartjes()["nonante"]
        self.assertEqual(k["juist"], "nonante")
        self.assertEqual(k["fout"]["quatre-vingt-dix"], "cu_frankrijk")
        self.assertIn("quatre-vingt-dix", k["uitleg"])

    def test_dejeuner_is_in_belgie_het_ontbijt(self):
        k = self.kaartjes()["dejeuner"]
        self.assertEqual(k["juist"], "het ontbijt")
        self.assertEqual(k["fout"]["het middagmaal"], "cu_frankrijk")


if __name__ == "__main__":
    unittest.main()
