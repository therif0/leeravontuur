"""1.37.5: lukt bewaren niet (een volle schijf, of de databank gaat niet open), dan zegt het programma dat, en nooit het omgekeerde."""

import contextlib
import io
import random
import unittest
from pathlib import Path
from unittest import mock

from leeravontuur import NAAM
from leeravontuur import __main__ as hoofd
from leeravontuur.kern import foutlog
from leeravontuur.kern import werkwijze as W
from leeravontuur.kern.opslag import Opslag
from leeravontuur.kern.wiskunde import hoofdrekenen as H

try:
    from . import test_stabiliteit   # de module, niet de klasse: anders draait de aapjestest hier nog eens
    from .test_schermen import ESC, OK, Basis, hm, naar
except ImportError:
    import test_stabiliteit
    from test_schermen import ESC, OK, Basis, hm, naar


def vol(opslag):
    """Elke keer bewaren mislukt, zoals bij een volle schijf."""
    opslag.con.execute("PRAGMA query_only = ON")


def net_vol(opslag):
    """Er ging al iets mis. Zonder de melding bij het starten: de toetsen beginnen op het titelscherm."""
    vol(opslag)
    opslag.zet_algemeen("x", "y")
    opslag.probleem = None


def ruimte(opslag):
    opslag.con.execute("PRAGMA query_only = OFF")


class TestOpslag(Basis):
    def test_de_databank_weet_of_het_lukte(self):
        o = self.opslag(("Test", "5"))
        kind = o.kinderen()[0].id
        self.assertEqual((o.bewaart, o.net_mislukt, o.iets_kwijt), (True, False, False))
        vol(o)
        o.punten_bij(kind, 10, "x")
        self.assertEqual((o.bewaart, o.net_mislukt, o.iets_kwijt), (False, True, True))
        ruimte(o)
        o.verwijder_algemeen("bestaat niet")   # verandert niets: dat zegt niet dat er weer plaats is
        with o.samen():
            pass
        self.assertFalse(o.bewaart)
        o.punten_bij(kind, 10, "ok")
        self.assertEqual((o.bewaart, o.iets_kwijt), (True, True))

    def test_samen(self):
        """In één blok telt pas wat het bestand echt haalt."""
        o = self.opslag(("Test", "5"))
        kind = o.kinderen()[0].id
        vol(o)
        with o.samen():
            o.punten_bij(kind, 1, "x")
            o.zet_algemeen("a", "b")
        self.assertFalse(o.bewaart)
        ruimte(o)
        with o.samen():
            o.punten_bij(kind, 1, "a")
        self.assertTrue(o.bewaart)

    def test_een_blok_in_een_blok_is_ook_samen(self):
        """Lukt het binnenste blok niet, dan komt er niets van het buitenste, ook niet als iemand de fout opvangt."""
        o = self.opslag(("Test", "5"))
        with o.samen():
            o.zet_algemeen("a", "1")
            try:
                with o.samen():
                    o.zet_algemeen("b", "2")
                    raise ValueError
            except ValueError:
                pass
            o.zet_algemeen("c", "3")
        self.assertEqual([o.algemeen(x) for x in "abc"], [None] * 3)
        o.zet_algemeen("d", "4")
        self.assertEqual(o.algemeen("d"), "4")

    def test_alleen_in_het_geheugen(self):
        with mock.patch("leeravontuur.kern.opslag._beschadigd", return_value=False):
            (pad := Path(self.tmp.name) / "leeravontuur.db").write_bytes(b"kapot" * 99)
            o = Opslag.open(pad)
        self.addCleanup(o.sluit)
        o.nieuw_kind("Test", "5")
        self.assertEqual((o.bewaart, o.net_mislukt, o.iets_kwijt), (False, True, True))


    def test_het_begin_van_de_sessie_raakte_niet_bewaard(self):
        """1.37.4: dan viel de oefening bij elk antwoord weg, ook als het bewaren weer lukte (een vreemde sleutel zonder sessie)."""
        from leeravontuur.kern.sessie import Sessie
        o = self.opslag(("Test", "5"))
        kind = o.kinderen()[0].id
        vol(o)
        ses = Sessie(o, kind, "reeks", "x", "5")
        ses.antwoord("a", "1 + 1", "2", True)
        ruimte(o)
        ses.antwoord("b", "1 + 2", "3", True)
        ses.sluit()
        self.assertEqual([a["sleutel"] for a in o.antwoorden(kind)], ["b"])
        self.assertTrue(o.sessies(kind)[0]["einde"])
        self.assertTrue(o.bewaart)

    def test_een_nieuw_kind_raakte_niet_bewaard(self):
        o = self.opslag()
        vol(o)
        self.assertIsNone(o.nieuw_kind("Test", "5"))
        self.assertIsNone(o.gast("Test (3)", "5"))
        ruimte(o)
        o.punten_bij("bestaat-niet", 1, "x")   # geen crash: het hoort bij iets dat kwijt is
        self.assertFalse(o.bewaart)
        self.assertEqual(o.nieuw_kind("Test", "5").naam, "Test")


class TestScherm(Basis):
    def test_elke_oefening_werkt_verder(self):
        """Willekeurige toetsen in elke oefening terwijl er niets bewaard kan worden, met en zonder dat het intussen weer lukt."""
        from leeravontuur.terminal import curriculum as CU
        onderwerpen = [o for o in CU.onderwerpen() if {"vrij", "reeks"} <= set(o.modi)]
        for n, x in enumerate(onderwerpen):
            seed = test_stabiliteit.TestAapjes.BEGIN + n
            random.seed(seed)
            rng = random.Random(seed)
            o = self.opslag(("Aap", "5"))
            net_vol(o)
            aap = [e for e in test_stabiliteit.TestAapjes.gebeurtenissen(None, rng, 100) if e != ESC] + [ESC] * 8
            with self.subTest(onderwerp=x.id, aap_begin=test_stabiliteit.TestAapjes.BEGIN):
                sinds = [0]

                def soms_ruimte():
                    sinds[0] += 1
                    if n % 2 and sinds[0] == 30:
                        ruimte(o)
                with mock.patch("leeravontuur.kern.gebruikslog.Log.bezig", side_effect=soms_ruimte):
                    self.speel([*naar(x.id, "v" if n % 3 else "Enter", niveau=OK), *aap], opslag=o)

    def test_een_nieuw_kind(self):
        o = self.opslag()
        net_vol(o)
        scherm, _ = self.speel([OK, *"Mila", OK, OK, OK, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, W.NIET_BEWAARD[0]))

    def speel_vol(self, toetsen, **opties):
        o = self.opslag(("Test", "5"), **opties)
        net_vol(o)
        return self.speel(toetsen, opslag=o)[0], o

    def test_een_oefening(self):
        v = H.TAFELS.maak("5", data={"tafel": 7})
        with mock.patch.object(type(H.TAFELS), "maak", return_value=v):
            scherm, o = self.speel_vol([*naar(H.TAFELS, "v"), *v.verwacht, OK, OK, ESC, OK, ESC, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "· niet bewaard"))
        self.assertFalse(any(" punten" in r and "+" in r for b in scherm.beelden for r in b.splitlines() if "✔" in r))
        na = [b for b in scherm.beelden if "· niet bewaard" in b][0]
        self.assertIn(W.NIET_BEWAARD_KORT, na.splitlines()[0])   # elk scherm, bovenaan
        self.assertFalse(self.ergens(scherm, "Je verdiende"))

    def test_melden(self):
        """F12 zei het al: "Bewaren lukte niet"."""
        import curses
        scherm, _ = self.speel_vol([OK, OK, curses.KEY_F12, OK, *"abc", curses.KEY_F2, OK])
        self.assertFalse(self.ergens(scherm, "Je melding is bewaard"))

    def test_eerst_een_vinkje_dan_niet(self):
        """Geen enkel scherm dat met ✔ begint, komt er nog als het bewaren net mislukte. Een later scherm weer wel."""
        o = self.opslag(("Test", "5"))
        scherm, app = self.speel([OK, OK], opslag=o)
        klaar = [("✔ Je tekst is ingeleverd.", "goed"), ("", ""), ("Daarna krijg je 20 punten.", "")]
        self.assertEqual(app.s.eerlijk(klaar), klaar)
        net_vol(o)
        self.assertEqual([t for t, _ in app.s.eerlijk(klaar)], W.NIET_BEWAARD)
        o.net_mislukt = False   # een toets later: dit vinkje gaat over iets anders (bv. een bestand in Documenten)
        self.assertEqual(app.s.eerlijk(klaar), klaar)
        self.assertEqual(app.s.eerlijk([("Je score: 8 / 10", ""), ("★ Je verdiende 20 punten.", "accent")]),
                         [(W.PUNTEN_KWIJT, "fout"), ("", ""), ("Je score: 8 / 10", "")])

    def test_elk_scherm_waarschuwt(self):
        scherm, _ = self.speel_vol([OK, OK, hm("Leerstof")])
        self.assertTrue(all(W.NIET_BEWAARD_KORT in b.splitlines()[0] for b in scherm.beelden if f" {NAAM} ›" in b or "Hallo" in b))

    def test_oei(self):
        """Het vangnet belooft niets wat niet waar is."""
        from leeravontuur.terminal import navigatie
        for is_vol in (False, True):
            o = self.opslag(("Test", "5")) if not is_vol else o
            if is_vol:
                net_vol(o)
            with mock.patch.object(navigatie, "spiekbrieven", side_effect=RuntimeError("expres")), mock.patch.object(foutlog, "streng", False):
                scherm, _ = self.speel([OK, OK, hm("Leerstof"), OK, ESC, ESC], opslag=o)
            self.assertTrue(self.ergens(scherm, "Oei, er ging iets mis."))
            self.assertEqual(self.ergens(scherm, "Je punten en antwoorden zijn bewaard"), not is_vol)

    def test_het_afscheid_in_de_terminal(self):
        import argparse
        o = self.opslag(("Test", "5"))
        o.iets_kwijt = True
        uit = io.StringIO()
        with mock.patch("curses.wrapper", side_effect=RuntimeError("expres")), contextlib.redirect_stdout(uit), \
                mock.patch.object(foutlog, "streng", False):
            hoofd.speel(o, {}, argparse.Namespace(debug=False, ouder=False, toets=False, toetsid=None))
        self.open.remove(o)
        self.assertIn("moest stoppen", uit.getvalue())
        self.assertNotIn("zijn bewaard", uit.getvalue())


class TestExamen(unittest.TestCase):
    def test_de_tekst_na_een_vraag(self):
        from types import SimpleNamespace as N
        self.assertEqual(W.bewaard_tekst(N(bewaart=True)), (W.BEWAARD, "info"))
        self.assertEqual(W.bewaard_tekst(N(bewaart=False)), (W.ANTWOORD_KWIJT, "fout"))


if __name__ == "__main__":
    unittest.main()
