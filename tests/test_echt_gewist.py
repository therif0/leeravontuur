"""1.37.6: "Alle gegevens zijn gewist" is waar: na het wissen staat de naam (of het id) van het kind in geen enkel bestand meer, ook niet in de
reservekopieën, en komt het kind niet terug als er een kopie teruggezet wordt."""

import json
import sqlite3
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock

from leeravontuur.kern import feedback, foutlog, klok, lopend
from leeravontuur.kern import opslag as O
from leeravontuur.kern.opslag import MIGRATIES, Opslag
from leeravontuur.kern.sessie import Sessie

try:
    from .test_ouder import WW, OuderBasis
    from .test_schermen import ESC, OK
except ImportError:
    from test_ouder import WW, OuderBasis
    from test_schermen import ESC, OK

NAAM, ANDER = "Zebedeus", "Wilhelmina"


class TestEchtGewist(OuderBasis):
    def setUp(self):
        super().setUp()
        self.addCleanup(klok.zet, None)
        self.map = Path(self.tmp.name)
        self.pad = self.map / "leeravontuur.db"
        (self.map / "instellingen.json.oud").write_text(json.dumps({"naam": NAAM}), encoding="utf-8")
        begin = datetime(2026, 12, 1, 9).astimezone()
        for dag in range(4):
            klok.zet(begin + timedelta(days=dag))
            o = Opslag.open(self.pad)
            if not dag:
                self.met_ww(o)
                self.kind, self.ander = o.nieuw_kind(NAAM, "5"), o.nieuw_kind(ANDER, "4")
            for kind in (self.kind, self.ander):
                ses = Sessie(o, kind.id, "reeks", "wiskunde.hoofdrekenen.tafels", "5")
                for i in range(30):
                    ses.antwoord(f"k{dag}{i}", f"Hoeveel knikkers heeft {kind.naam}?", str(i), i % 2, extra={"wie": kind.naam})
                feedback.bewaar_melding(o, f"{kind.naam} vindt dit leuk", {}, kind_id=kind.id, naam=kind.naam)
                o.bewaar_instellingen(kind.id, o.instellingen_van(kind.id))
                o.zet_algemeen(f"iets_van_later:{kind.id}:1", kind.naam)   # een soort die nu nog niet bestaat
            o.zet_algemeen("laatste_kind", self.kind.id)
            o.sluit()
        feedback.bewaar(NAAM, "een oude opmerking")
        with mock.patch.object(foutlog, "streng", False):
            foutlog.schrijf(f"Ouder/leraar › {NAAM}", ValueError("expres"))
            foutlog.schrijf("Wiskunde", ValueError("ook expres"))

    @staticmethod
    def met_ww(o):
        from leeravontuur.kern import wachtwoord
        o.zet_ouder_wachtwoord(wachtwoord.maak(WW))
        o.zet_algemeen("onboarding", "klaar")

    def bestanden_met(self, *woorden):
        return [p.name for p in sorted(self.map.rglob("*")) if p.is_file() and any(w.encode() in p.read_bytes() for w in woorden)]

    def wis(self, naam=NAAM):
        o = Opslag.open(self.pad)
        self.open.append(o)
        nr = [k.naam for k in o.kinderen()].index(naam) + 1
        with mock.patch.object(lopend, "open_reeksen", return_value=[]):
            scherm, _ = self.speel([OK, str(len(o.kinderen()) + 2), *WW, OK, "3", str(nr), ("klik_op", ("kies", 9)), *naam, OK, OK, ESC, ESC, ESC, ESC], opslag=o)
        return o, scherm

    def test_nergens_nog_een_spoor(self):
        self.assertGreater(len(self.bestanden_met(NAAM)), 5)
        volgorde = [p.name for p in O._oud_naar_nieuw(self.map / "reserve")]
        o, scherm = self.wis()
        o.sluit()
        self.open.clear()
        self.assertTrue(self.ergens(scherm, f"✔ Alle gegevens van {NAAM} zijn gewist."))
        self.assertFalse(self.ergens(scherm, "Alleen in deze bestanden"))
        self.assertEqual(self.bestanden_met(NAAM, self.kind.id), [])
        self.assertEqual([p.name for p in O._oud_naar_nieuw(self.map / "reserve")], volgorde)
        self.assertIn("ook expres", foutlog.meldingen()[0])
        # het andere kind mist niets, ook niet in een teruggezette kopie; het gewiste kind komt niet terug
        self.pad.unlink()
        o = Opslag.open(self.pad)
        self.open.append(o)
        self.assertEqual([k.naam for k in o.kinderen()], [ANDER])
        self.assertEqual(len(o.antwoorden(self.ander.id)), 4 * 30)
        self.assertEqual(o.algemeen(f"iets_van_later:{self.ander.id}:1"), ANDER)

    def test_een_kopie_van_een_oude_versie(self):
        """Een kopie van vóór een migratie heeft minder tabellen."""
        kopie = self.map / "reserve" / "leeravontuur-voor-v2.db"
        con = sqlite3.connect(str(kopie))
        con.execute("CREATE TABLE schema (versie INTEGER NOT NULL)")
        con.execute("INSERT INTO schema VALUES (1)")
        con.executescript(MIGRATIES[0])
        for kind in (self.kind, self.ander):
            con.execute("INSERT INTO kinderen (id, naam, leerjaar, aangemaakt, gewijzigd) VALUES (?, ?, '5', '', '')", (kind.id, kind.naam))
        con.commit()
        con.close()
        o = Opslag.open(self.pad)
        self.open.append(o)
        self.assertEqual(o.verwijder_kind(self.kind.id), [])
        self.assertNotIn(NAAM.encode(), kopie.read_bytes())
        self.assertIn(ANDER.encode(), kopie.read_bytes())

    def test_waar_het_niet_kan_staat_op_het_scherm(self):
        (self.map / "leeravontuur.db.beschadigd-20261201-090000").write_bytes(b"kapot" * 50 + NAAM.encode())
        (self.map / "reserve" / "leeravontuur-2026-12-02.db").write_bytes(b"kapot" * 50 + NAAM.encode())
        _, scherm = self.wis()
        self.assertTrue(self.ergens(scherm, "✘ Alleen in deze bestanden kan nog iets staan."))
        self.assertTrue(self.ergens(scherm, "beschadigd-20261201-090000"))
        self.assertTrue(self.ergens(scherm, "leeravontuur-2026-12-02.db"))

    def test_als_wissen_niet_lukt(self):
        o = Opslag.open(self.pad)
        self.open.append(o)
        o.con.execute("PRAGMA query_only = ON")
        self.assertIsNone(o.verwijder_kind(self.kind.id))
        self.assertEqual(len(o.kinderen()), 2)
        self.assertEqual(len(o.antwoorden(self.kind.id)), 4 * 30)   # alles of niets


if __name__ == "__main__":
    unittest.main()
