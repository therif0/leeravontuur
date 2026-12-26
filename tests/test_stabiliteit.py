"""Stabiliteit: geen crashes en geen verloren gegevens.

- elke vraaggenerator in elk leerjaar, ook met vreemde antwoorden
- herhalingen over leerjaren heen (een fout uit Moeilijk komt terug op het eigen leerjaar)
- toetsen: een pijltje mag nooit als teken in een antwoord belanden
- de databank: reservekopieën, een beschadigd bestand, een vergrendelde databank
- het vangnet: een fout in een scherm brengt je terug naar het menu (met een logboek)
- een "aapjestest": duizenden willekeurige toetsen, klikken en venstergroottes door de hele app
"""

import curses
import os
import random
import sqlite3
import tempfile
import time
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock

from leeravontuur.kern import catalogus, foutlog, klok, leerjaren, verhaal
from leeravontuur.kern.schermmaat import MINIMUM
from leeravontuur.kern.wiskunde import vraagstukken
from leeravontuur.kern.instellingen import Instellingen
from leeravontuur.kern.opslag import MIGRATIES, Opslag
from leeravontuur.kern.onderwerp import Vraag
from leeravontuur.terminal.app import App
from leeravontuur.terminal.nepscherm import HangtFout, NepScherm, ToetsenOp
from leeravontuur.terminal.scherm import Scherm, teken_van

try:
    from .test_schermen import ESC, OK, Basis, hm, naar, naar_spiekbrief
except ImportError:
    from test_schermen import ESC, OK, Basis, hm, naar, naar_spiekbrief

VREEMD = ["", " ", "abc", "-5", "0", "999999999", "1/2", "1 1/2", "3/0", "ja", "nee", "<", "=", "12,5", "€ 3",
          "35 %", "−0,001", "x/y", "9" * 30]


class TempData(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.oud = os.environ.get("LEERAVONTUUR_DATA")
        os.environ["LEERAVONTUUR_DATA"] = self.tmp.name

    def tearDown(self):
        klok.zet(None)
        if self.oud is None:
            os.environ.pop("LEERAVONTUUR_DATA", None)
        else:
            os.environ["LEERAVONTUUR_DATA"] = self.oud
        self.tmp.cleanup()


class TestGeneratoren(TempData):
    def test_vreemde_sleutel_geen_crash(self):
        """Een oude of vreemde sleutel in de herhaalbak of het foutlog: geen crash (#87)."""
        for oid, o in catalogus.ONDERWERPEN.items():
            for sleutel in ("", "x", oid, oid + ":", f"{oid}:oud:1", f"{oid}:a:b:c", f"{oid}::", "::::"):
                with self.subTest(oid=oid, sleutel=sleutel):
                    o.onderwerp_van_sleutel(sleutel)

    def test_elk_kaartje_past_op_twee_regels(self):
        """Elk kaartje van elke lijst (niet alleen wat het toeval kiest): de vraag past op 2 regels (108 tekens)."""
        for oid, o in catalogus.ONDERWERPEN.items():
            if not (hasattr(o, "alle") and hasattr(o, "tekst")):
                continue
            for k in o.alle():
                with self.subTest(oid=oid, kaartje=k.get("id")):
                    self.assertLessEqual(len(o.tekst(k)), 108, o.tekst(k))

    def test_elk_onderwerp_elk_leerjaar(self):
        rng = random.Random(42)
        for oid, o in catalogus.ONDERWERPEN.items():
            for jaar in leerjaren.LEERJAREN:
                for _ in range(40):
                    begin = time.monotonic()
                    v = o.maak(jaar, rng=rng)  # ook in een leerjaar waar het onderwerp niet bestaat
                    self.assertLess(time.monotonic() - begin, 1.0, f"{oid} {jaar} is te traag")
                    self.assertIsInstance(v, Vraag)
                    if v.invoer in ("vraagstuk", "speur", "keuze"):  # een verhaal: hoogstens 4 regels in het kader
                        model = v.model if v.invoer == "vraagstuk" else v.model.verhaal
                        self.assertLessEqual(len(verhaal.regels(model.zinnen, vraagstukken.BREEDTE)),
                                             vraagstukken.REGELS, v.tekst)
                    else:
                        self.assertLessEqual(len(v.tekst), 108, v.tekst)  # past op 2 regels
                    if v.invoer != "veld":
                        self.assertTrue(o.nakijken(v, o.lees_vraag(v, v.verwacht)), (oid, v.tekst, v.verwacht))
                    o.uitleg(v)
                    o.tip(v)
                    groep = o.onderwerp_van_sleutel(v.sleutel)  # gebruikt voor de gewichten van een reeks
                    if o.aangeboden(jaar):
                        o.maak(jaar, rng=rng, gewichten={groep: 3.0, "iets anders": 1.0})
                    for tekst in VREEMD:
                        getal = o.lees_vraag(v, tekst)
                        o.nakijken(v, getal)
                        o.diagnose(v, getal)

    def test_herhaling_over_leerjaren_heen(self):
        rng = random.Random(7)
        for oid, o in catalogus.ONDERWERPEN.items():
            for bron in leerjaren.LEERJAREN:
                if not o.aangeboden(bron):
                    continue
                for _ in range(15):
                    data = o.herhaal_data(o.maak(bron, rng=rng))
                    for doel in leerjaren.LEERJAREN:
                        w = o.maak(doel, data=data)  # zonder vangnet: dit mag gewoon niet mislukken
                        o.uitleg(w)

    @mock.patch.object(foutlog, "streng", False)
    def test_herhaling_met_vreemde_data(self):
        for oid, o in catalogus.ONDERWERPEN.items():
            v = o.maak_herhaling({"soort": "bestaat-niet", "k": "x", "deler": None, "onderwerp": 3}, "5")
            self.assertIsInstance(v, Vraag, oid)
        self.assertGreater(foutlog.aantal(), 0)  # de vreemde data staat in het logboek


class TestToetsen(unittest.TestCase):
    def test_functietoetsen_typen_niets(self):
        for k in range(curses.KEY_MIN, curses.KEY_MAX + 1):
            if k in (curses.KEY_BACKSPACE,):
                continue
            self.assertEqual(Scherm.bewerk("12", k), "12", k)
        self.assertEqual(Scherm.bewerk("c", ("teken", "œ")), "cœ")
        self.assertEqual(teken_van(curses.KEY_LEFT), None)
        self.assertEqual(teken_van(ord("é")), "é")

    def test_teken_met_toetscode_wordt_teken(self):
        s = Scherm(NepScherm(["Ą"]), Instellingen(), kleuren=False)
        self.assertEqual(s.toets(), ("teken", "Ą"))


class TestDatabank(TempData):
    def pad(self):
        return Path(self.tmp.name) / "leeravontuur.db"

    def test_dagkopie_en_opruimen(self):
        begin = datetime(2026, 10, 1, 9, 0).astimezone()
        for dag in range(10):
            klok.zet(begin + timedelta(days=dag))
            o = Opslag.open(self.pad())
            if not dag:
                o.nieuw_kind("Mila", "5")
            o.sluit()
        kopieen = sorted(p.name for p in (Path(self.tmp.name) / "reserve").glob("leeravontuur-????-??-??.db"))
        self.assertEqual(len(kopieen), 7)
        self.assertEqual(kopieen[-1], "leeravontuur-2026-10-10.db")

    def test_beschadigd_bestand_krijgt_de_reservekopie(self):
        o = Opslag.open(self.pad())  # de eerste kopie van vandaag is nog leeg …
        kind = o.nieuw_kind("Mila", "5")
        o.sluit()  # … maar bij het afsluiten wordt ze ververst
        self.pad().write_bytes(b"kapot" * 100)
        o = Opslag.open(self.pad())
        self.assertIn("reservekopie", o.probleem)
        self.assertEqual([k.naam for k in o.kinderen()], ["Mila"])
        self.assertEqual(o.kinderen()[0].id, kind.id)
        self.assertTrue(list(Path(self.tmp.name).glob("leeravontuur.db.beschadigd-*")))
        o.sluit()

    def test_schade_op_een_willekeurige_plaats(self):
        """Soms geeft Python dan de fout (UnicodeDecodeError, een versie die geen getal is), en niet SQLite. Openen lukt altijd."""
        self.met_mila()
        heel, rng = self.pad().read_bytes(), random.Random(5)
        for n in range(200):
            stuk = bytearray(heel)
            for _ in range(40):
                stuk[rng.randrange(len(stuk))] = rng.randrange(256)
            self.pad().write_bytes(stuk)
            with self.subTest(n=n):
                Opslag.open(self.pad()).con.close()
        self.pad().write_bytes(heel)
        con = sqlite3.connect(self.pad())
        con.execute("DELETE FROM schema")
        con.commit()
        con.close()
        self.assertEqual(self.namen()[0], ["Mila"])

    def met_mila(self):
        o = Opslag.open(self.pad())
        o.nieuw_kind("Mila", "5")
        o.sluit()

    def namen(self):
        """Openen en sluiten: (de kinderen, de melding)."""
        o = Opslag.open(self.pad())
        uit = [k.naam for k in o.kinderen()], o.probleem
        o.sluit()
        return uit

    def test_een_lege_of_verdwenen_databank_komt_terug(self):
        """1.37.4: ze begon stil opnieuw, en bij het sluiten werd ook de goede kopie leeg."""
        self.met_mila()
        for weg in (lambda: self.pad().write_bytes(b""), self.pad().unlink):
            weg()
            namen, melding = self.namen()
            self.assertEqual(namen, ["Mila"])
            self.assertIn("De databank was weg. De reservekopie van", melding)
        self.assertEqual(self.namen(), (["Mila"], None))

    def test_een_nieuwe_installatie_zegt_niets(self):
        self.assertEqual(self.namen(), ([], None))
        self.assertEqual(list((Path(self.tmp.name) / "reserve").glob("*.db")), [])   # niets om te bewaren

    def test_een_lege_databank_verdringt_geen_goede_kopie(self):
        self.met_mila()
        o = Opslag(self.pad())
        for tabel in ("antwoorden", "sessies", "kinderen"):   # leeg door een fout, niet door "Alles van dit kind wissen"
            o.con.execute(f"DELETE FROM {tabel}")
        o.con.commit()
        with mock.patch("leeravontuur.kern.opslag.DAGKOPIEEN", 2):
            for dag in range(5):
                klok.zet(datetime(2027, 1, 1 + dag, 9).astimezone())
                o.dagkopie()
        o.sluit()
        self.pad().unlink()
        self.assertEqual(self.namen()[0], ["Mila"])

    def test_een_mislukte_kopie_laat_de_vorige_staan(self):
        """De schijf loopt vol, of de computer valt uit tijdens het kopiëren."""
        self.met_mila()
        kopie = Path(self.tmp.name) / "reserve" / f"leeravontuur-{klok.dag()}.db"
        eerst = kopie.read_bytes()
        o = Opslag(self.pad())
        with mock.patch("leeravontuur.kern.opslag._goed", return_value=False):
            o.sluit()
        self.assertEqual(kopie.read_bytes(), eerst)

    def test_een_lege_kopie_telt_niet(self):
        self.met_mila()
        (Path(self.tmp.name) / "reserve" / "leeravontuur-2099-01-01.db").write_bytes(b"")
        self.pad().write_bytes(b"kapot" * 100)
        self.assertEqual(self.namen()[0], ["Mila"])

    def test_de_klok_stond_fout(self):
        """Een kopie met een datum in 2031 is niet voor altijd de nieuwste, en verdringt de andere niet."""
        for jaar, naam in ((2031, "Mila"), (2026, "Anna"), (2025, "Bram")):
            moment = datetime(jaar, 10, 1, 9).astimezone()
            klok.zet(moment)
            o = Opslag.open(self.pad())
            o.nieuw_kind(naam, "5")
            o.sluit()
            os.utime(Path(self.tmp.name) / "reserve" / f"leeravontuur-{klok.dag()}.db", (moment.timestamp(),) * 2)
        self.pad().write_bytes(b"kapot" * 100)
        self.assertEqual(sorted(self.namen()[0]), ["Anna", "Bram", "Mila"])

    def test_terugzetten_lukt_niet(self):
        """Geen plaats voor de kopie: het beschadigde bestand blijft staan, zodat het de volgende keer wel kan."""
        self.met_mila()
        self.pad().write_bytes(b"kapot" * 100)
        with mock.patch("shutil.copy2", side_effect=OSError("de schijf is vol")):
            o = Opslag.open(self.pad())
        self.assertIn("niet bewaard", o.probleem)
        o.sluit()
        self.assertEqual(self.pad().read_bytes(), b"kapot" * 100)
        self.assertEqual(self.namen()[0], ["Mila"])

    def oude_versie(self, *kinderen):
        """Een databank van het eerste schema, met deze kinderen."""
        con = sqlite3.connect(str(self.pad()))
        con.execute("CREATE TABLE schema (versie INTEGER NOT NULL)")
        con.execute("INSERT INTO schema VALUES (1)")
        con.executescript(MIGRATIES[0])
        con.executemany("INSERT INTO kinderen (id, naam, leerjaar, aangemaakt, gewijzigd) VALUES (?, ?, '5', '', '')", [(n, n) for n in kinderen])
        con.commit()
        con.close()

    def test_geen_kopie_dan_geen_migratie(self):
        self.oude_versie("Mila")
        eerst = self.pad().read_bytes()
        with mock.patch.object(Opslag, "_kopie", return_value=None):
            o = Opslag.open(self.pad())
        self.assertIn("er is niets veranderd", o.probleem)
        o.sluit()
        self.assertEqual(self.pad().read_bytes(), eerst)
        self.assertEqual(self.namen(), (["Mila"], None))

    def test_kopie_voor_migratie(self):
        self.oude_versie("Mila")
        o = Opslag(self.pad())
        self.assertEqual(o.versie, len(MIGRATIES))
        self.assertTrue((Path(self.tmp.name) / "reserve" / f"leeravontuur-voor-v{len(MIGRATIES)}.db").exists())
        o.sluit()

    def test_vergrendelde_databank_crasht_niet(self):
        o = Opslag.open(self.pad())
        kind = o.nieuw_kind("Test", "5")
        o.con.execute("PRAGMA busy_timeout = 50")
        ander = sqlite3.connect(str(self.pad()), timeout=0.05)
        ander.execute("BEGIN EXCLUSIVE")
        try:
            self.assertEqual(o.telling(kind.id, klok.dag()), (0, 0))
            self.assertEqual(o.kinderen(), [])
            self.assertEqual(o.punten_saldo(kind.id), 0)
            self.assertFalse(o.bewaar_antwoord(None, kind.id, "x", "5", "vrij", "k", "v", "1", True))
            self.assertIsNotNone(o.probleem)
        finally:
            ander.rollback()
            ander.close()
        self.assertEqual(o.kinderen(), [kind])  # daarna werkt alles weer
        o.sluit()

    def test_beschadigde_json(self):
        o = Opslag.open(self.pad())
        kind = o.nieuw_kind("Test", "5")
        o._schrijf("UPDATE instellingen SET data = '{kapot' WHERE kind_id = ?", (kind.id,))
        o._schrijf("INSERT INTO avatar (kind_id, config, gewijzigd) VALUES (?, 'nee{', '')", (kind.id,))
        self.assertEqual(o.instellingen_van(kind.id).naam, "Test")
        self.assertIsNone(o.avatar(kind.id))
        o.sluit()


@mock.patch.object(foutlog, "streng", False)
class TestVangnet(Basis):
    """Wat het kind ziet als er toch iets misgaat. Elders in de tests staat het vangnet uit (foutlog.streng)."""

    def test_in_een_test_komt_een_fout_boven(self):
        """Het net dat ons bewaakt: een onverwachte fout, ook een die stil in het logboek zou gaan, maakt een test rood."""
        from leeravontuur.terminal import navigatie
        with mock.patch.object(foutlog, "streng", True):
            with mock.patch.object(navigatie, "spiekbrieven", side_effect=RuntimeError("expres")), self.assertRaises(RuntimeError):
                self.speel([OK, OK, hm("Leerstof"), OK, ESC, ESC])
            with self.assertRaises(ValueError):
                foutlog.schrijf("stil", ValueError("expres"))

    def test_fout_in_een_scherm_gaat_terug_naar_het_menu(self):
        from leeravontuur.terminal.oefenaar import Oefenaar
        o = self.opslag(("Test", "5"))
        with mock.patch.object(Oefenaar, "spiekbrief", side_effect=RuntimeError("expres")):
            # Esc in het hoofdmenu = het titelscherm, Esc daar = stoppen (0.23)
            scherm, app = self.speel([*naar_spiekbrief("Hoofdrekenen"), OK, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Oei, er ging iets mis."))
        self.assertIn("RuntimeError: expres", foutlog.meldingen()[-1])
        self.assertIn("Leerstof", foutlog.meldingen()[-1])  # waar het gebeurde
        laatste = [b for b in scherm.beelden if "Wat wil je doen?" in b]
        self.assertTrue(laatste)  # terug in het hoofdmenu

    def test_sessie_wordt_gesloten(self):
        from leeravontuur.terminal.oefenaar import Oefenaar
        o = self.opslag(("Test", "5"))
        from leeravontuur.kern.wiskunde import hoofdrekenen as H
        with mock.patch.object(Oefenaar, "stel_vraag", side_effect=RuntimeError("expres")):
            self.speel([*naar(H.TAFELS), OK, ESC, ESC, ESC], opslag=o)
        sessies = o.sessies(o.kinderen()[0].id)
        self.assertEqual(len(sessies), 1)
        self.assertIsNotNone(sessies[0]["einde"])

    def test_drie_keer_snel_dan_toch_stoppen(self):
        from leeravontuur.terminal import navigatie
        with mock.patch.object(navigatie, "spiekbrieven", side_effect=RuntimeError("expres")):
            with self.assertRaises(RuntimeError):
                self.speel([OK, OK, *[hm("Leerstof"), OK] * 3, ESC])


class TestAapjes(Basis):
    """Willekeurige toetsen en klikken door de hele app. Er mag nooit een fout komen, en niets mag blijven hangen."""
    STAPPEN = int(os.environ.get("LEERAVONTUUR_AAP", "700"))
    BEGIN = int(os.environ.get("LEERAVONTUUR_AAP_BEGIN", "0"))  # andere zaadjes: een nieuwe aap
    SEEDS = range(BEGIN, BEGIN + int(os.environ.get("LEERAVONTUUR_AAP_SEEDS", "12")))

    def gebeurtenissen(self, rng, n):
        toetsen = list("0123456789") * 3 + list("abcdefghijklmnopqrstuvwxyz") + list("VSTZH") + list(" ?+-,/<>=r") + list(":x*().") + ["\t"] * 2 + \
            [OK] * 8 + [ESC] * 2 + ["\t", "\b", "Ą", "œ", "é"] + \
            [curses.KEY_LEFT, curses.KEY_RIGHT, curses.KEY_UP, curses.KEY_DOWN] * 4 + \
            [curses.KEY_BACKSPACE, curses.KEY_DC, curses.KEY_HOME, curses.KEY_F1, curses.KEY_F5, curses.KEY_F12]
        uit = []
        for _ in range(n):
            r = rng.random()
            if r < 0.15:
                uit.append(("klik", rng.randrange(MINIMUM[1]), rng.randrange(MINIMUM[0])))
            elif r < 0.17:
                uit.append(("wiel", rng.choice([-1, 1])))
            elif r < 0.18:
                uit.append(("grootte", *rng.choice([(30, 120), (20, 70), (30, 120)])))
            elif r < 0.19:
                uit.append(("wacht",))
            else:
                uit.append(rng.choice(toetsen))
        return uit

    def test_aapjes(self):
        with mock.patch.dict(os.environ, {"LEERAVONTUUR_DEBUG": "1"}):  # geen vangnet: elke fout moet boven komen
            for seed in self.SEEDS:
                random.seed(seed)  # ook de vragen (die soms random gebruiken): een fout is zo na te spelen
                rng = random.Random(seed)
                opslag = self.opslag(("Aap", rng.choice(["3", "4", "5", "6", "m1"])))
                scherm = NepScherm(self.gebeurtenissen(rng, self.STAPPEN))
                while True:
                    app = App(scherm, opslag, kleuren=False)
                    try:
                        app.start()
                    except (ToetsenOp, SystemExit):
                        pass
                    except HangtFout as e:
                        self.fail(f"seed {seed}: het programma hangt ({e})\n{scherm.tekst()}")
                    except Exception as e:  # noqa: BLE001
                        raise AssertionError(f"seed {seed}: {type(e).__name__}: {e}\n{scherm.tekst()}") from e
                    if not scherm.toetsen:
                        break
                    scherm.h, scherm.w = 30, 120  # opnieuw starten, zoals een kind dat het programma weer opent

    def test_aapjes_vanaf_de_eerste_start(self):
        """Een nieuwe installatie, een bestaande zonder eerste start, en de demo (PDCA 1.2)."""
        from leeravontuur.kern import wachtwoord
        with mock.patch.dict(os.environ, {"LEERAVONTUUR_DEBUG": "1"}):
            for seed in self.SEEDS:
                random.seed(seed)
                rng = random.Random(1000 + seed)
                opslag = self.opslag(*([("Aap", "5", {"moeilijk_klaar": False, "instap_klaar": False})]
                                       if seed % 3 else []), onboarding=False)
                if seed % 3 == 2:
                    opslag.zet_ouder_wachtwoord(wachtwoord.maak("1111"))
                scherm = NepScherm(self.gebeurtenissen(rng, self.STAPPEN))
                while True:
                    try:
                        App(scherm, opslag, kleuren=False, demo=seed % 2 == 0).start()
                    except (ToetsenOp, SystemExit):
                        pass
                    except Exception as e:  # noqa: BLE001
                        raise AssertionError(f"seed {seed}: {type(e).__name__}: {e}\n{scherm.tekst()}") from e
                    if not scherm.toetsen:
                        break
                    scherm.h, scherm.w = 30, 120

    def test_gerichte_aapjes_in_elke_oefening(self):
        """Naar elke oefening (elk onderwerp van het leerplan, vrij oefenen en een reeks) en daar willekeurig
        drukken en klikken."""
        from leeravontuur.terminal import curriculum as CU
        self.bereikt = 0
        onderwerpen = [o for o in CU.onderwerpen() if {"vrij", "reeks"} <= set(o.modi)]
        rondes = int(os.environ.get("LEERAVONTUUR_AAP_RONDES", "1"))
        with mock.patch.dict(os.environ, {"LEERAVONTUUR_DEBUG": "1"}):
            for ronde in range(rondes):
                seed = self.BEGIN + 99 + ronde
                random.seed(seed)  # ook de vragen: een fout is zo na te spelen
                with self.subTest(aap_begin=self.BEGIN, ronde=ronde):
                    self.gericht(onderwerpen, random.Random(seed))
        self.assertGreater(self.bereikt, 0.9 * len(onderwerpen) * 2 * 2 * rondes,
                           "de aapjes kwamen niet in de oefeningen")

    def gericht(self, onderwerpen, rng):
        from leeravontuur.terminal import app as app_mod
        for o in onderwerpen:
            for toets in ("v", "Enter"):  # vrij oefenen, reeks
                for niveau in (OK, "4"):  # Normaal, Heel moeilijk
                    stappen = naar(o.id, toets, niveau=niveau)
                    stappen += [e for e in self.gebeurtenissen(rng, 160) if e != ESC] + [ESC] * 8
                    opslag = self.opslag(("Aap", "5"))
                    scherm = NepScherm(stappen)
                    try:
                        app_mod.App(scherm, opslag, kleuren=False).start()
                    except (ToetsenOp, SystemExit):
                        pass
                    except HangtFout as e:
                        self.fail(f"{o.id} {toets}: het programma hangt ({e})\n{scherm.tekst()}")
                    except Exception as e:  # noqa: BLE001
                        raise AssertionError(f"{o.id} {toets}: {type(e).__name__}: {e}\n"
                                             f"{scherm.tekst()}") from e
                    self.bereikt += any("─┤ Vraag " in bl for bl in scherm.beelden)

if __name__ == "__main__":
    unittest.main()
