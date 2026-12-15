"""0.99.0 Frans compleet: geen herhaling meer in een reeks Frans (#182).

Frans begint op het niveau "begin Frans" (leerjaar 4). Daar hadden 12 onderwerpen minder dan 12 kaartjes
(Cultuur › Waar spreekt men Frans? maar 3), zodat een reeks van 10 vragen al na een paar vragen herhaalde.
Deze tests bewaken dat elk Frans onderwerp met kaartjes op elk niveau genoeg kaartjes heeft.
"""

import copy
import random
import unittest
from unittest import mock

from leeravontuur.kern import catalogus as C, leerlijnen as L
from leeravontuur.kern.frans.woordenschat import woord
from leeravontuur.kern.kaartjes import Kaartjes
from leeravontuur.kern.taal import spelling as SP

try:
    from .test_schermen import ESC, OK, Basis, naar
except ImportError:
    from test_schermen import ESC, OK, Basis, naar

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
        for kid in ("rijsel", "duinkerke", "la_belgique", "chicon", "tantot", "praline", "dejeuner", "vlag"):
            self.assertIn(kid, ks)

    def kaartjes_belgie(self):
        return {k["id"]: k for k in dict(frans_kaartjes())["frans.cultuur.belgie"].alle()}

    def test_chicon_belgisch_endive_frans(self):
        k = self.kaartjes_belgie()["chicon"]
        self.assertEqual(k["juist"], "le chicon")
        self.assertEqual(k["fout"]["l'endive"], "cu_frankrijk")

    def test_dejeuner_is_in_belgie_het_ontbijt(self):
        k = self.kaartjes_belgie()["dejeuner"]
        self.assertEqual(k["juist"], "het ontbijt")
        self.assertEqual(k["fout"]["het middagmaal"], "cu_frankrijk")


class TestJijEnU(Basis):
    """#181: s'il te plaît (jij) en s'il vous plaît (u). Alstublieft bij s'il te plaît blijft juist (Vlaams), met een
    korte opmerking; omgekeerd net zo."""

    def setUp(self):
        super().setUp()
        self.O = C.ONDERWERPEN["frans.woordenschat.familie"]

    def vraag(self, wid, vorm):
        return self.O.vraag(woord(wid), vorm, random.Random(0))

    def antwoord(self, v, tekst):
        a = self.O.lees_vraag(v, tekst)
        return self.O.nakijken(v, a), self.O.bij_juist(v, a)

    def test_s_il_vous_plait_bestaat(self):
        w = woord("s_il_vous_plait")
        self.assertEqual(w["nl"][0], "alstublieft")
        self.assertEqual(w["leerjaar"], 4)

    def test_naar_het_nederlands(self):
        te, vous = self.vraag("s_il_te_plait", "lees_typ"), self.vraag("s_il_vous_plait", "lees_typ")
        self.assertEqual(self.antwoord(te, "alsjeblieft"), (True, []))
        juist, noot = self.antwoord(te, "alstublieft")
        self.assertTrue(juist)
        self.assertIn("tegen jij zeg je alsjeblieft", noot[0])
        self.assertEqual(self.antwoord(vous, "alstublieft"), (True, []))
        juist, noot = self.antwoord(vous, "alsjeblieft")
        self.assertTrue(juist)
        self.assertIn("tegen u zeg je alstublieft", noot[0])

    def test_naar_het_frans(self):
        te = self.vraag("s_il_te_plait", "schrijf_typ")
        self.assertEqual(self.antwoord(te, "s'il te plaît"), (True, []))
        juist, noot = self.antwoord(te, "s'il vous plaît")
        self.assertTrue(juist)
        self.assertIn("tegen u", noot[0])

    def test_meerkeuze_zonder_opmerking(self):
        v = self.vraag("s_il_te_plait", "lees_kies")
        self.assertEqual(self.O.bij_juist(v, v.antwoord), [])

    def test_noten_passen_op_twee_regels(self):
        for wid in ("s_il_te_plait", "s_il_vous_plait"):
            for noot in [woord(wid)["noot"], *woord(wid)["juist_noot"].values()]:
                self.assertLessEqual(len(noot), 108, noot)

    def test_foute_keuzes_nooit_twee_met_dezelfde_betekenis(self):
        """Code-review 0.99.0: alsjeblieft en alstublieft (of s'il te plaît en s'il vous plaît) nooit samen."""
        from leeravontuur.kern.frans.woordenschat import juiste_nl, woorden
        for w in woorden("familie"):
            for seed in range(30):
                fout = self.O.andere(w, random.Random(seed), max_leerjaar=4)
                for i, x in enumerate(fout):
                    for y in fout[i + 1:]:
                        with self.subTest(woord=w["id"], seed=seed):
                            self.assertFalse(juiste_nl(x) & juiste_nl(y), (x["id"], y["id"]))

    def test_alstublieft_is_s_il_vous_plait_in_de_uitleg(self):
        """Een fout antwoord alstublieft bij een ander woord: dat is s'il vous plaît (niet s'il te plaît)."""
        v = self.vraag("merci", "lees_typ")
        code, tekst = self.O.diagnose(v, self.O.lees_vraag(v, "alstublieft"))
        self.assertEqual(code, "fr_verwisseld")
        self.assertIn("s'il vous plaît", tekst)

    def test_op_het_scherm(self):
        v = self.vraag("s_il_te_plait", "lees_typ")
        with mock.patch.object(type(self.O), "maak_met", side_effect=lambda p, rng, data=None: copy.deepcopy(v)):
            scherm, _ = self.speel([*naar(self.O.id, "Enter", niveau=OK), *"alstublieft", OK, ESC, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "✔ "))
        self.assertTrue(self.ergens(scherm, "tegen jij zeg je alsjeblieft"))


if __name__ == "__main__":
    unittest.main()
