"""1.6.0 (werk/afgewerkt/motivatie.md): de badges, de trofeeënbalk in het hoofdmenu en de items die erbij horen (kern/badges.py)."""

import random
import unittest
from unittest import mock

from leeravontuur.kern import avatar, badges as B, lopend, winkel
from leeravontuur.kern import klok
from leeravontuur.kern.onderwerp import ONDERWERPEN
from leeravontuur.kern.sessie import Sessie
from leeravontuur.kern.vaardigheden import VAKKEN
from leeravontuur.kern.voor_jou import Domein
from leeravontuur.terminal.app import App
try:
    from .test_regelmaat import TAFELS, Dagen
    from .test_schermen import ESC, OK, naar
except ImportError:
    from test_regelmaat import TAFELS, Dagen
    from test_schermen import ESC, OK, naar


class BadgeBasis(Dagen):
    def standen(self, domeinen=()):
        return {s.badge.id: s for s in B.standen(self.o, self.kind.id, self.inst, domeinen)}

    def verdien(self, domeinen=()):
        return [b.id for b in B.verdien(self.o, self.kind.id, self.inst, domeinen)]

    def antwoorden(self, n, modus="vrij", vaardigheid=TAFELS, juist=True, begin="x"):
        with Sessie(self.o, self.kind.id, modus, vaardigheid, "5") as ses:
            for i in range(n):
                ses.vraag_getoond()
                ses.antwoord(f"{vaardigheid}:{begin}{i}", "2 x 3", "6", juist)

    def reeks(self, onderbreek=False):
        o = ONDERWERPEN[TAFELS]
        vragen = [(o, o.maak("5", rng=random.Random(i))) for i in range(10)]
        lp = lopend.Lopend.nieuw(self.o, self.kind.id, "tafels", "reeks", vragen, {})
        for i in range(10):
            if onderbreek and i == 5:
                lp.onderbreek()
            lp.antwoord(dict(antw="1", goed=False, tijd=1, d=None), 0)


class TestLijst(unittest.TestCase):
    def test_elke_badge_is_volledig_en_past(self):
        self.assertEqual(len({b.id for b in B.alle()}), len(B.alle()))
        for b in B.alle():
            self.assertLessEqual(len(b.naam), 14, b.id)      # de trofeeënbalk is 16 breed
            self.assertLessEqual(len(b.wat), 39, b.id)
            self.assertGreater(b.doel, 0, b.id)

    def test_een_item_bij_een_badge_bestaat_en_is_niet_te_koop(self):
        te_koop = {(i.laag, i.sleutel) for i in winkel.catalogus()}
        items = [b.item for b in B.alle() if b.item]
        self.assertEqual(len(items), 5)
        for laag, sleutel in items:
            self.assertIn(sleutel, avatar.opties(laag))
            self.assertNotIn((laag, sleutel), te_koop)

    def test_elk_onderdeel_van_de_avatar_kan_je_krijgen(self):
        krijgen = {(i.laag, i.sleutel) for i in winkel.catalogus()} | {i for b in B.alle() for i in b.items}
        for laag in winkel.LAGEN:
            for sleutel in avatar.opties(laag):
                self.assertIn((laag, sleutel), krijgen)


class TestTellen(BadgeBasis):
    def test_elke_badge_heeft_een_telling(self):
        self.assertEqual(set(self.standen()), {b.id for b in B.alle()})
        self.assertEqual(self.verdien(), [])

    def test_dagen_en_weken(self):
        for week in range(4):
            for d in range(5):
                self.dag(7 * week + d)
                self.oefen(20)
        st = self.standen()
        self.assertEqual((st["dagen10"].aantal, st["weken4"].aantal), (20, 4))
        self.assertEqual(self.verdien(), ["dagen10", "weken4"])
        self.assertEqual(self.verdien(), [])   # één keer
        self.assertEqual(self.standen()["dagen50"].aantal, 20)

    def test_dagen_van_voor_het_dagdoel_tellen_mee(self):
        self.oefen(25)
        self.dag(1)
        self.oefen(10)
        self.inst.dagdoel_sinds = klok.dag()
        self.assertEqual(self.standen()["dagen10"].aantal, 1)

    def test_een_dag_met_een_hoger_doel_telt_pas_als_het_gehaald_is(self):
        self.inst.dagdoel = 40
        self.o.bewaar_instellingen(self.kind.id, self.inst)
        self.oefen(25)
        self.assertEqual(self.standen()["dagen10"].aantal, 0)
        self.oefen(15)
        self.assertEqual(self.standen()["dagen10"].aantal, 1)

    def test_reeksen_van_vroeger_en_van_nu(self):
        for _ in range(3):
            self.antwoorden(10, "reeks")
        self.antwoorden(3, "reeks")            # te kort: gestopt
        self.antwoorden(10, "vrij")
        self.assertEqual(self.standen()["reeksen10"].aantal, 3)
        self.antwoorden(10, "reeks")
        B.reeks_af(self.o, self.kind.id, True)  # de eerste reeks met 1.6.0 staat zelf al in de sessies
        self.assertEqual(self.standen()["reeksen10"].aantal, 4)
        self.reeks()
        self.assertEqual(self.standen()["reeksen10"].aantal, 5)
        self.assertEqual(self.standen()["wachtte"].aantal, 0)
        self.reeks(onderbreek=True)
        self.assertEqual(self.verdien(), ["wachtte"])

    def test_een_te_korte_reeks_telt_niet(self):
        o = ONDERWERPEN[TAFELS]
        lp = lopend.Lopend.nieuw(self.o, self.kind.id, "tafels", "fouten_opnieuw", [(o, o.maak("5"))], {})
        lp.antwoord(dict(antw="1", goed=True, tijd=1, d=None), 1)
        self.assertEqual(self.standen()["reeksen10"].aantal, 0)

    def test_een_badge_die_niet_bewaard_raakt_komt_later(self):
        """Een volle schijf: geen badge, en zeker geen eindeloze lus. Is er weer plaats, dan komt ze alsnog, één keer."""
        self.antwoorden(3, juist=False)
        self.antwoorden(1)
        self.o.con.execute("PRAGMA query_only = ON")
        self.assertEqual(self.verdien(), [])
        self.o.con.execute("PRAGMA query_only = OFF")
        self.assertEqual(self.verdien(), ["rechtgezet"])
        self.assertEqual(self.verdien(), [])

    def test_rechtgezet_herhaald_en_beheerst(self):
        self.antwoorden(3, juist=False)
        self.assertEqual(self.standen()["rechtgezet"].aantal, 0)
        self.antwoorden(1)
        self.assertEqual(self.verdien(), ["rechtgezet"])
        self.antwoorden(100, "herhaalbak")
        self.assertEqual(self.verdien(), ["herhaal100"])
        zwak, kort, sterk = (Domein("a", "A", False, n, j) for n, j in ((40, 30), (10, 10), (40, 38)))
        self.assertEqual(self.verdien([zwak, kort]), [])
        self.assertEqual(self.verdien([zwak, kort, sterk]), ["beheerst"])

    def test_een_fout_na_een_juist_antwoord_is_niet_rechtgezet(self):
        self.antwoorden(3)
        self.antwoorden(3, juist=False)
        self.assertEqual(self.standen()["rechtgezet"].aantal, 0)

    def test_elk_vak(self):
        for i, vak in enumerate(VAKKEN):
            self.antwoorden(B.MIN_VAK, vaardigheid=f"{vak}.a.b")
            self.assertEqual(self.standen()["vakken"].aantal, i + 1)

    def test_het_item_ligt_in_de_kast_en_een_badge_blijft(self):
        sterk = [Domein("a", "A", False, 40, 40)]
        self.assertNotIn(("accessoire", "medaille"), winkel.in_kast(self.o, self.kind.id))
        self.verdien(sterk)
        self.assertIn(("accessoire", "medaille"), winkel.in_kast(self.o, self.kind.id))
        self.assertTrue(winkel.draag(self.o, self.kind.id, "accessoire", "medaille"))
        self.assertTrue(self.standen()["beheerst"].dag)     # ook als het domein later zakt
        self.assertEqual(self.o.punten_saldo(self.kind.id), 0)

    def test_een_gewist_kind_laat_niets_achter(self):
        self.reeks()
        self.verdien([Domein("a", "A", False, 40, 40)])
        self.o.verwijder_kind(self.kind.id)
        self.assertEqual(self.o.algemeen_met(f"badge:{self.kind.id}") + self.o.algemeen_met(f"teller:{self.kind.id}"), [])


class TestTekst(BadgeBasis):
    def test_de_balk_en_het_scherm_passen(self):
        for klaar in (0, 4, len(B.alle())):
            lijst = [B.Stand(b, b.doel if i < klaar else b.doel - 1, f"2026-11-{i + 1:02d}T10:00:00+01:00" if i < klaar else "")
                     for i, b in enumerate(B.alle())]
            self.assertTrue(all(len(t) <= 17 for t, _ in B.balk(lijst)), B.balk(lijst))
            self.assertLessEqual(len(B.balk(lijst)), 9)
            self.assertTrue(all(len(t) <= 112 for t, _ in B.scherm(lijst)))
            self.assertLessEqual(len(B.scherm(lijst)), 26)   # één pagina op 120x30
        self.assertIsNone(B.volgende(lijst))

    def test_de_volgende_is_er_een_waar_je_iets_voor_kan_doen(self):
        """Met 11 van de 12 is de laatste badge het dichtst, maar het kind moet die ene andere nog halen."""
        lijst = [B.Stand(b, 11 if b.id == B.LAATSTE else 50, "" if b.id in ("dagen100", B.LAATSTE) else "2026-11-01") for b in B.alle()]
        self.assertEqual(B.volgende(lijst).badge.id, "dagen100")

    def test_de_laatste_drie_en_de_dichtste(self):
        lijst = [B.Stand(b, n, dag) for b, n, dag in zip(B.alle(), (10, 40, 40, 4, 10, 49),
                                                       ("2026-11-01", "", "", "2026-11-03", "2026-11-02", ""))]
        self.assertEqual([t for t, _ in B.balk(lijst)][1:4], ["✔ Vier weken", "✔ Op dreef", "✔ Goed begonnen"])
        self.assertEqual(B.volgende(lijst).badge.id, "reeksen50")
        self.assertEqual(B.meter(B.volgende(lijst)), "█" * 9 + "░")   # pas vol als het gehaald is

    def test_veel_badges_tegelijk_is_een_regel(self):
        self.assertEqual(len(B.melding(B.alle()[:3])), 3)
        self.assertEqual(len(B.melding(B.alle())), 1)
        self.assertEqual(B.melding([]), [])


class TestScherm(BadgeBasis):
    def beeld(self, scherm, tekst):
        return next((b for b in scherm.beelden if tekst in b), None)

    def test_de_balk_staat_in_het_hoofdmenu_ook_zonder_avatar(self):
        for aan in (True, False):
            self.inst.avatar = aan
            self.o.bewaar_instellingen(self.kind.id, self.inst)
            for h, b in ((30, 120), (40, 120), (50, 200)):
                scherm, _ = self.speel([OK, OK], self.o, hoogte=h, breedte=b)
                beeld = self.beeld(scherm, f"BADGES 0 van {len(B.alle())}")
                self.assertIsNotNone(beeld, (aan, h, b))
                self.assertIn("[B] badges", beeld)

    def test_toets_en_klik_openen_hetzelfde_scherm(self):
        for toets in ("b", "B", ("klik_op", ord("b"))):
            scherm, _ = self.speel([OK, OK, toets, OK, "0"], self.o)
            self.assertIsNotNone(self.beeld(scherm, "Je hebt 0 van de 13 badges"), toets)
        scherm, _ = self.speel([OK, OK, "8", "b", ESC, ESC], self.o)
        self.assertIsNotNone(self.beeld(scherm, "Mijn avatar › Badges"))

    def test_een_badge_na_een_reeks_staat_in_het_resultaat_en_komt_een_keer(self):
        for _ in range(9):
            self.reeks()
        scherm, _ = self.speel([*naar(ONDERWERPEN[TAFELS], "Enter"), *["1", OK, "1", OK, OK] * 11], self.o)
        self.assertIsNotNone(self.beeld(scherm, "Badge verdiend: Op dreef (10 reeksen afgemaakt)."))
        self.assertIn("reeksen10", {s.badge.id for s in self.standen().values() if s.dag})
        scherm, _ = self.speel([OK, OK], self.o)
        self.assertIsNone(self.beeld(scherm, "Badge verdiend"))
        self.assertIsNotNone(self.beeld(scherm, "✔ Op dreef"))

    def test_een_uitdaging_telt_als_er_echt_geoefend_is(self):
        scherm, app = self.speel([OK, OK], self.o)
        uitdaging = (None, app_onderwerp(), "v")
        for n, verwacht in ((3, 0), (B.MIN_UITDAGING, 1)):
            with mock.patch("leeravontuur.terminal.navigatie.start", lambda *a, n=n, **k: self.antwoorden(n, begin=f"u{n}-")):
                App.open_uitdaging(app, uitdaging)
            self.assertEqual(self.standen()["uitdaging"].aantal, verwacht)


def app_onderwerp():
    from leeravontuur.terminal import curriculum as CU
    return CU.van_opslag(TAFELS)[0]


if __name__ == "__main__":
    unittest.main()
