"""Het gebruikslog (kern/gebruikslog.py): lokaal, zonder namen of scores, en nooit in de weg.

De regels die dit bewaakt: in het bestand staan alleen het tijdstip, het willekeurige id van het kind en het onderwerp;
schrijven geeft nooit een fout en het kind ziet er niets van; een venster dat zomaar sluit, kost hoogstens een minuut;
een stilte van meer dan 5 minuten telt niet mee; elk geopend onderwerp geeft precies één regel, langs welke weg ook;
alleen ouder/leraar ziet het, en "Alles van dit kind wissen" wist ook zijn regels.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

from leeravontuur.kern import demo as DM
from leeravontuur.kern import gebruikslog as GL
from leeravontuur.kern import klok, paden
from leeravontuur.terminal import curriculum as CU
from leeravontuur.terminal.schermen import eenheden as EH

from tests.test_ouder import WW, OuderBasis
from tests.test_schermen import ESC, OK, hm

NU = datetime(2026, 12, 22, 16, 30, tzinfo=timezone(timedelta(hours=1)))
TAFELS = "wiskunde.hoofdrekenen.tafels"


def ruw():
    return [json.loads(r) for r in GL.pad().read_text(encoding="utf-8").splitlines()]


class TestKern(unittest.TestCase):
    def setUp(self):
        self.map = tempfile.TemporaryDirectory()
        self.addCleanup(self.map.cleanup)
        p = mock.patch.dict(os.environ, {"LEERAVONTUUR_DATA": self.map.name})
        p.start()
        self.addCleanup(p.stop)
        self.addCleanup(klok.zet, None)
        self.op(0)

    def op(self, minuten=0, seconden=0):
        klok.zet(NU + timedelta(minutes=minuten, seconds=seconden))

    def test_een_gewone_sessie(self):
        log = GL.Log()
        log.begin("k1")
        self.op(1)
        log.onderwerp(TAFELS)
        self.op(4)
        log.einde()
        self.assertEqual([r["wat"] for r in ruw()], ["start", "onderwerp", "einde"])
        self.assertEqual(ruw()[0], {"tijd": "2026-12-22T16:30:00+01:00", "kind": "k1", "wat": "start", "v": 1})
        (s,) = GL.sessies("k1")
        self.assertEqual((s["duur"], s["onderwerpen"]), (timedelta(minutes=4), [TAFELS]))

    def test_bezig_hoogstens_een_keer_per_minuut(self):
        log = GL.Log()
        log.bezig()                          # nog geen kind: niets
        self.assertFalse(GL.pad().exists())
        log.begin("k1")
        for sec in range(0, 181, 5):
            self.op(0, sec)
            log.bezig()
        self.assertEqual([r["wat"] for r in ruw()], ["start"] + ["bezig"] * 3)

    def test_zonder_einde_blijft_de_duur_bekend(self):
        log = GL.Log()
        log.begin("k1")
        for m in (1, 2, 3):
            self.op(m)
            log.bezig()
        self.op(600)
        GL.Log().begin("k1")                 # het venster sloot; later opnieuw gestart
        a, b = GL.sessies("k1")
        self.assertEqual((a["duur"], b["duur"]), (timedelta(minutes=3), timedelta(0)))

    def test_een_lange_stilte_telt_niet_mee(self):
        log = GL.Log()
        log.begin("k1")
        for m in (4, 9, 40, 42):             # 4 + 5 minuten, een pauze van 31, en nog 2
            self.op(m)
            log.bezig()
        self.assertEqual(GL.sessies("k1")[0]["duur"], timedelta(minutes=11))

    def test_kinderen_en_vensters_door_elkaar(self):
        a, b = GL.Log(), GL.Log()
        a.begin("k1")
        b.begin("k2")
        self.op(2)
        a.onderwerp("x")
        b.einde()
        self.op(3)
        a.begin("k2")                        # een ander kind: de sessie van k1 eindigt
        self.assertEqual(GL.sessies("k1")[0]["duur"], timedelta(minutes=3))
        self.assertEqual(len(GL.sessies("k2")), 2)
        self.assertEqual(GL.sessies("k2")[0]["onderwerpen"], [])

    def test_afgebroken_en_vreemde_regels(self):
        GL.Log().begin("k1")
        with GL.pad().open("a", encoding="utf-8") as f:
            f.write('[]\n3\n{"wat": "start"}\n{"tijd": "gisteren", "kind": "k1", "wat": "bezig"}\n'
                    '{"tijd": "2026-12-22T16:31:00", "kind": "k1", "wat": "bezig"}\n{"tijd": "2026-12-2')
        self.op(1)
        GL.Log().begin("k2")                 # na een halve regel begint een nieuwe
        self.assertEqual([(g["kind"], g["wat"]) for g in GL.lees()], [("k1", "start"), ("k2", "start")])

    def test_schrijven_geeft_nooit_een_fout(self):
        log = GL.Log()
        with mock.patch.object(Path, "open", side_effect=OSError(28, "No space left on device")):
            log.begin("k1")
            log.onderwerp("x")
            log.bezig()
            log.einde()
        Path(self.map.name, "bestand").write_text("")
        with mock.patch.dict(os.environ, {"LEERAVONTUUR_DATA": str(Path(self.map.name, "bestand", "map"))}):
            log.begin("k1")                  # de datamap kan niet gemaakt worden
            log.einde()
            self.assertEqual(GL.lees(), [])
            self.assertIsNone(GL.overzicht("k1"))
            self.assertIsNone(GL.bewaar_kopie(Path(self.map.name, "kopie")))

    def test_overzicht(self):
        log = GL.Log()
        for dag, keer in ((-40, 1), (-3, 2), (0, 1)):
            for i in range(keer):
                klok.zet(NU + timedelta(days=dag, hours=i))
                log.begin("k1")
                log.onderwerp(TAFELS)
                if dag == 0:
                    log.onderwerp("herhalen")
                klok.zet(NU + timedelta(days=dag, hours=i, minutes=5))
                log.einde()
        self.op(10)
        o = GL.overzicht("k1")
        self.assertEqual((o["dagen"], o["keer"], o["duur"]), (2, 3, timedelta(minutes=15)))
        self.assertEqual(o["onderwerpen"], [(TAFELS, 3), ("herhalen", 1)])
        self.assertEqual(str(o["eerst"]), "2026-11-12")   # de eerste keer ooit, ook van vóór de 30 dagen
        tekst = "\n".join(t for t, _ in GL.regels("k1", "Lien", CU.log_naam))
        self.assertIn("GEBRUIK VAN LIEN", tekst)
        self.assertIn("3 ×  Hoofdrekenen · Tafels", tekst)
        self.assertIn("1 ×  Mijn herhaalvragen", tekst)
        self.assertIn("staat nog niet in het log", GL.regels("k9", "Bo")[2][0])

    def test_duur_tekst(self):
        self.assertEqual([GL.duur_tekst(timedelta(minutes=m)) for m in (0.5, 18, 60, 155)],
                         ["minder dan 1 minuut", "18 min", "1 u", "2 u 35 min"])

    def test_wissen_en_kopie(self):
        for k in ("k1", "k2"):
            GL.Log().begin(k)
        kopie = GL.bewaar_kopie(Path(self.map.name, "Documenten"))
        self.assertEqual(kopie.read_bytes(), GL.pad().read_bytes())
        self.assertTrue(GL.wis("k1"))
        self.assertEqual({r["kind"] for r in ruw()}, {"k2"})
        with mock.patch.object(os, "replace", side_effect=OSError):
            self.assertFalse(GL.wis("k2"))
        self.assertEqual({r["kind"] for r in ruw()}, {"k2"})

    def test_een_hard_afgebroken_programma(self):
        code = ("import os\nfrom leeravontuur.kern.gebruikslog import Log\n"
                "log = Log(); log.begin('k1'); log.onderwerp('x'); os._exit(9)")
        r = subprocess.run([sys.executable, "-c", code], cwd=Path(__file__).resolve().parent.parent)
        self.assertEqual(r.returncode, 9)
        self.assertEqual([g["wat"] for g in GL.lees()], ["start", "onderwerp"])

    def test_dezelfde_datamap_in_een_exe(self):
        gewoon = GL.pad()
        with mock.patch.object(sys, "frozen", True, create=True), \
                mock.patch.object(sys, "_MEIPASS", self.map.name + "/tijdelijk", create=True):
            self.assertEqual(GL.pad(), gewoon)
        self.assertEqual(gewoon.parent, paden.data_map())


class TestScherm(OuderBasis):
    def onderwerpen(self):
        return [g["id"] for g in GL.lees() if g["wat"] == "onderwerp"]

    def test_elke_weg_geeft_een_regel(self):
        wissel = {"onderwerp": "oefenaar", "vaardigheid": TAFELS, "vorm": "reeks", "niveau": 1, "domein": "x"}
        for naam, vorige, toetsen, verwacht in (
                ("menu en terug", None, [hm("Wiskunde"), "2", "3", ESC, ESC, ESC, ESC], [TAFELS]),
                ("verder", wissel, [OK], [TAFELS]),
                ("maten", {"onderwerp": "eenheden", "vorm": "reeks", "eenheden": "alles", "niveau": 1,
                           "soort": "Door elkaar"}, [OK], ["wiskunde.meten.maten_gemengd"]),
                ("domein gemengd", {"onderwerp": "gemengd", "domein": "wiskunde.breuken"}, [OK],
                 ["wiskunde.breuken.gemengd"]),
                ("herhalen", None, [hm("Herhalen"), "1", OK, ESC, ESC], ["herhalen"]),
                ("gemengd", None, [hm("Herhalen"), "2", ESC, ESC, ESC], ["gemengd"])):
            with self.subTest(naam):
                GL.pad().unlink(missing_ok=True)
                o = self.opslag((naam, "5"))
                kind = next(k for k in o.kinderen() if k.naam == naam)
                o.zet_algemeen("laatste_kind", kind.id)
                if vorige:
                    o.zet_algemeen(f"laatste_oefening:{kind.id}", json.dumps(vorige))
                self.speel([OK, OK, *toetsen], opslag=o)
                self.assertEqual(self.onderwerpen(), verwacht)
                self.assertEqual({g["kind"] for g in GL.lees()}, {kind.id})

    def test_leerstof_en_instaptoets(self):
        o = self.opslag(("Lien", "5", {"instap_klaar": False}))
        self.speel([OK, OK, "1", ESC, hm("Leerstof"), "1", "1", ESC, ESC, ESC, ESC], opslag=o)
        eerste = self.onderwerpen()
        self.assertEqual(eerste[0], "instaptoets")
        self.assertEqual(len(eerste), 2)
        self.assertIsNotNone(CU.zoek(eerste[1]))

    def test_alle_ids_zijn_bekend(self):
        for soort in ("Door elkaar", "Zelf gekozen", *EH.E.NAMEN.values()):
            self.assertIsNotNone(CU.zoek(EH.menu_id({"soort": soort})), soort)
        self.assertEqual(CU.log_naam("instaptoets"), "Instaptoets")
        self.assertEqual(CU.log_naam("bestaat.niet"), "bestaat.niet")

    def test_geen_naam_antwoord_of_score(self):
        o = self.opslag(("Geheimpje", "5"))
        self.speel([OK, OK, hm("Wiskunde"), "2", "3", "2", *"98765", OK, *"98765", OK, OK, ESC, OK, *[ESC] * 4],
                   opslag=o)
        self.assertTrue(o.telling_per_vaardigheid(o.kinderen()[0].id, "2000-01-01"))   # er is echt geantwoord
        tekst = GL.pad().read_text(encoding="utf-8")
        self.assertNotIn("Geheimpje", tekst)
        self.assertNotIn("98765", tekst)
        for r in ruw():
            self.assertLessEqual(set(r), {"tijd", "kind", "wat", "v", "id"})

    def test_stoppen_en_een_fout_eindigen_de_sessie(self):
        o = self.opslag(("Lien", "5"))
        self.speel([OK, OK, ESC, ESC], opslag=o)
        self.assertEqual([g["wat"] for g in GL.lees()], ["start", "einde"])

    def test_het_kind_merkt_niets_als_loggen_mislukt(self):
        o = self.opslag(("Lien", "5"))
        toetsen = [OK, OK, hm("Wiskunde"), "2", ESC, ESC, ESC]
        goed, _ = self.speel(list(toetsen), opslag=o)
        with mock.patch.object(GL, "pad", side_effect=OSError("geen schijf")):
            fout, _ = self.speel(list(toetsen), opslag=o)
        self.assertEqual(goed.beelden, fout.beelden)
        self.assertIsNone(o.probleem)

    def test_een_demokind_wordt_niet_gelogd(self):
        o = self.opslag(("Lien", "5"))
        o.zet_algemeen(DM._SLEUTEL, json.dumps([o.kinderen()[0].id]))
        self.speel([OK, OK, hm("Wiskunde"), "2", "3", ESC, ESC, ESC, ESC], opslag=o)
        self.assertEqual(GL.lees(), [])

    def test_ouder_leraar_ziet_en_bewaart_het(self):
        o = self.met_wachtwoord(("Lien", "5"))
        self.speel([OK, "1", hm("Wiskunde"), "2", "3", ESC, ESC, ESC, ESC], opslag=o)
        voor = len(GL.lees())
        for g, b in (("g", "b"), (("klik_op", ("gebruik",)), ("klik_op", ("bewaar",)))):
            with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, {"LEERAVONTUUR_DOCUMENTEN": d}):
                scherm, _ = self.speel([OK, "3", *WW, OK, "1", "1", "1", g, b, OK, *[ESC] * 6], opslag=o)
                (kopie,) = Path(d).glob("gebruikslog-*.jsonl")
                self.assertEqual(kopie.read_bytes(), GL.pad().read_bytes())
            self.assertTrue(self.ergens(scherm, "GEBRUIK VAN LIEN"))
            self.assertTrue(self.ergens(scherm, "Hoofdrekenen · Tafels"))
            self.assertTrue(self.ergens(scherm, "Het gebruikslog is bewaard"))
        self.assertEqual(len(GL.lees()), voor)        # ouder/leraar zelf wordt niet gelogd

    def test_alles_wissen_wist_ook_het_log(self):
        o = self.met_wachtwoord(("Lien", "5"))
        self.speel([OK, "1", ESC, ESC], opslag=o)
        self.assertTrue(GL.lees())
        self.speel([OK, "3", *WW, OK, "3", "1", ("klik_op", ("kies", 9)), *"Lien", OK, OK, *[ESC] * 4], opslag=o)
        self.assertEqual((o.kinderen(), GL.lees()), ([], []))


if __name__ == "__main__":
    unittest.main()
