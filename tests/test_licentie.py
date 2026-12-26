"""Licenties (0.29.0, werk/licentie.md): Ed25519 volgens RFC 8032, de licentiesleutel, de schakelaar en het script
om sleutels te maken. Nooit een crash: alles wat niet klopt, is "geen licentie"."""

import ast
import subprocess
import sys
import tempfile
import textwrap
import unittest
from datetime import date, datetime, timedelta
from pathlib import Path
from unittest import mock

from leeravontuur.kern import ed25519, klok, licentie
from leeravontuur.kern.opslag import Opslag

WORTEL = Path(__file__).resolve().parent.parent
GEHEIM = bytes(range(32))  # alleen voor de tests
PUBLIEK = ed25519.publieke_sleutel(GEHEIM)
ANDER = ed25519.publieke_sleutel(bytes(range(1, 33)))
GEGEVENS = {"v": 1, "id": "test", "klant": "School De Linde", "editie": "volledig", "van": "2026-09-01",
            "tot": "2027-08-31", "kinderen": 25}


def sleutel(**anders):
    return licentie.maak_sleutel(GEHEIM, {**GEGEVENS, **anders})


class TestEd25519(unittest.TestCase):
    """De testvectoren uit RFC 8032 (7.1, test 1 en 2)."""
    VECTOREN = [
        ("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60",
         "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a", "",
         "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b"),
        ("4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb",
         "3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c", "72",
         "92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69da085ac1e43e15996e458f3613d0f11d8c387b2eaeb4302aeeb00d291612bb0c00"),
    ]

    def test_rfc8032(self):
        for geheim, publiek, bericht, handtekening in self.VECTOREN:
            g, p, m, h = (bytes.fromhex(x) for x in (geheim, publiek, bericht, handtekening))
            with self.subTest(publiek=publiek[:8]):
                self.assertEqual(ed25519.publieke_sleutel(g), p)
                self.assertEqual(ed25519.onderteken(g, m), h)
                self.assertTrue(ed25519.controleer(p, m, h))
                self.assertFalse(ed25519.controleer(p, m + b"x", h))
                self.assertFalse(ed25519.controleer(p, m, h[:-1] + bytes([h[-1] ^ 1])))

    def test_rommel_geeft_false(self):
        for p, m, h in ((b"", b"", b""), (b"\xff" * 32, b"x", b"\xff" * 64), (PUBLIEK, b"x", b"\x00" * 64),
                        (None, b"x", b"y")):
            self.assertFalse(ed25519.controleer(p, m, h))


class TestSleutel(unittest.TestCase):
    def test_geldig(self):
        lic = licentie.controleer(sleutel(), date(2026, 12, 4), PUBLIEK)
        self.assertEqual((lic.geldig, lic.reden, lic.klant, lic.tot, lic.kinderen), (True, "geldig", "School De Linde",
                                                                                     "2027-08-31", 25))
        self.assertEqual(lic.dagen_over, (date(2027, 8, 31) - date(2026, 12, 4)).days)
        self.assertFalse(lic.bijna_op)
        self.assertTrue(licentie.controleer(sleutel(), date(2027, 8, 10), PUBLIEK).bijna_op)

    def test_de_grenzen_van_de_periode(self):
        self.assertTrue(licentie.controleer(sleutel(), date(2026, 9, 1), PUBLIEK).geldig)
        self.assertTrue(licentie.controleer(sleutel(), date(2027, 8, 31), PUBLIEK).geldig)
        self.assertTrue(licentie.controleer(sleutel(), date(2027, 9, 14), PUBLIEK).geldig)    # 14 dagen uitstel
        self.assertEqual(licentie.controleer(sleutel(), date(2027, 9, 15), PUBLIEK).reden, "verlopen")
        self.assertEqual(licentie.controleer(sleutel(), date(2026, 8, 31), PUBLIEK).reden, "nog niet geldig")

    def test_geplakt_met_spaties_regeleinden_en_kleine_letters(self):
        s = sleutel()
        rommelig = "  " + s.lower().replace("-", " - ")[:30] + "\n" + s.lower().replace("-", " - ")[30:] + "\n"
        self.assertTrue(licentie.controleer(rommelig, date(2026, 12, 4), PUBLIEK).geldig)

    def test_geplakt_uit_een_mail(self):
        """Een mailprogramma breekt regels af, zet er > voor, of plakt er iets onzichtbaars bij; en een ouder kopieert al eens te veel."""
        s = sleutel(klant="Één gezin")
        regels = textwrap.wrap(s, 70)
        for tekst in ("\n".join(regels), "> " + "\n> ".join(regels), f'"{s}"', f"„{s}”", f"Dit is je sleutel LA1: {s}", f"{s}.", f"{s} Groeten, de makers",
                      s.replace("-", "\u2013"), s.replace("-", "\u2011"), "\ufeff" + s, s[:50] + "\u200b\u00ad" + s[50:], f"La1\n{s}\nLA1"):
            with self.subTest(tekst=tekst[:20]):
                self.assertTrue(licentie.controleer(tekst, date(2026, 12, 4), PUBLIEK).geldig)
        for plek in (8, 60, len(s) - 9):
            fout = s[:plek] + ("A" if s[plek] != "A" else "B") + s[plek + 1:]
            if s[plek] != "-":
                self.assertFalse(licentie.controleer(fout, date(2026, 12, 4), PUBLIEK).geldig)
        for te_kort in (s[:-1], s[:-30], s[:40]):
            self.assertFalse(licentie.controleer(te_kort, date(2026, 12, 4), PUBLIEK).geldig)

    def test_vervalst(self):
        s = sleutel()
        ruw = licentie._uit_tekst(s)
        aangepast = licentie._naar_tekst(ruw.replace(b'"kinderen":25', b'"kinderen":99'))
        self.assertEqual(licentie.controleer(aangepast, date(2026, 12, 4), PUBLIEK).reden, "vervalst")
        self.assertEqual(licentie.controleer(s, date(2026, 12, 4), ANDER).reden, "vervalst")

    def test_rommel_nooit_een_crash(self):
        for tekst in (None, "", "   ", "LA1", "LA1-", "hallo", "LA1-!!!!!", "LA1-AAAAA", "LA2-" + sleutel()[4:],
                      12, "LA1-" + "A" * 200):
            with self.subTest(tekst=str(tekst)[:12]):
                lic = licentie.controleer(tekst, date(2026, 12, 4), PUBLIEK)
                self.assertFalse(lic.geldig)
                self.assertIn(lic.reden, ("geen", "onleesbaar", "vervalst"))

    def test_ondertekende_maar_onvolledige_gegevens(self):
        s = licentie.maak_sleutel(GEHEIM, {"klant": "x"})  # geen einddatum
        self.assertEqual(licentie.controleer(s, date(2026, 12, 4), PUBLIEK).reden, "onleesbaar")

    def test_voor_altijd(self):
        s = licentie.maak_sleutel(GEHEIM, {"id": "a1", "klant": "x", "van": "2027-01-01", "tot": ""})
        lic = licentie.controleer(s, date(2090, 1, 1), PUBLIEK)
        self.assertTrue(lic.geldig and lic.altijd)
        self.assertFalse(lic.bijna_op)
        self.assertIn("voor altijd", licentie.uitleg(lic))
        self.assertEqual(licentie.looptijd(lic), "voor altijd")
        self.assertEqual(licentie.controleer(s, date(2026, 12, 31), PUBLIEK).reden, "nog niet geldig")

    def test_ingetrokken(self):
        """Eén uitgelekte sleutel weigeren op haar nummer; de andere blijven werken."""
        weg, blijft = (licentie.maak_sleutel(GEHEIM, {"id": i, "klant": "x", "tot": ""}) for i in ("a1", "b2"))
        with mock.patch.object(licentie, "INGETROKKEN", frozenset({"a1"})):
            lic = licentie.controleer(weg, date(2027, 1, 1), PUBLIEK)
            self.assertEqual((lic.geldig, lic.reden, lic.nummer), (False, "ingetrokken", "a1"))
            self.assertTrue(licentie.controleer(blijft, date(2027, 1, 1), PUBLIEK).geldig)

    def test_zonder_publieke_sleutel_in_het_programma(self):
        with mock.patch.object(licentie, "PUBLIEKE_SLEUTEL", None):
            self.assertEqual(licentie.controleer(sleutel(), date(2026, 12, 4)).reden, "geen publieke sleutel")

    def test_uitleg_voor_elke_reden(self):
        for reden in ("uitgeschakeld", "geldig", "geen", "onleesbaar", "vervalst", "ingetrokken", "verlopen", "nog niet geldig",
                      "geen publieke sleutel"):
            self.assertTrue(licentie.uitleg(licentie.Licentie(reden == "geldig", reden, tot="2027-08-31")))
        self.assertIn("31/08/2027", licentie.uitleg(licentie.controleer(sleutel(), date(2026, 12, 4), PUBLIEK)))


class TestSchakelaar(unittest.TestCase):
    def setUp(self):
        self.o = Opslag()
        klok.zet(datetime(2026, 12, 4, 10, 0).astimezone())
        patch = mock.patch.object(licentie, "ACTIEF", False)
        patch.start()
        self.addCleanup(patch.stop)
        self.addCleanup(klok.zet, None)

    def test_in_het_programma_staan_ze_aan(self):
        """De tests zetten ze uit (tests/hulp.py): lees daarom de code zelf."""
        code = ast.parse((WORTEL / "leeravontuur" / "kern" / "licentie.py").read_text(encoding="utf-8"))
        waarden = {d.targets[0].id: ast.unparse(d.value) for d in code.body if isinstance(d, ast.Assign)}
        self.assertEqual((waarden["ACTIEF"], waarden["PUBLIEKE_SLEUTEL"]), ("True", "herstel.PUBLIEKE_SLEUTEL"))
        self.assertNotIn("environ", ast.unparse(code))

    def test_uit_is_alles_open(self):
        self.assertEqual(licentie.status(self.o, PUBLIEK).reden, "uitgeschakeld")
        self.assertTrue(licentie.status(self.o, PUBLIEK).geldig)

    def test_aan_zonder_sleutel_is_ongeldig(self):
        with mock.patch.object(licentie, "ACTIEF", True):
            self.assertTrue(licentie.actief())
            self.assertEqual(licentie.status(self.o, PUBLIEK).reden, "geen")
            self.assertFalse(licentie.status(self.o, PUBLIEK).geldig)

    def test_bewaren_alleen_als_ze_geldig_is(self):
        with mock.patch.object(licentie, "ACTIEF", True):
            self.assertEqual(licentie.bewaar(self.o, "rommel", PUBLIEK).reden, "onleesbaar")
            self.assertIsNone(self.o.algemeen(licentie.SLEUTEL_OPSLAG))
            self.assertTrue(licentie.bewaar(self.o, sleutel(), PUBLIEK).geldig)
            self.assertTrue(licentie.status(self.o, PUBLIEK).geldig)
            self.assertTrue(licentie.status(self.o, PUBLIEK).geldig)

    def test_de_klok_terugzetten_helpt_niet(self):
        with mock.patch.object(licentie, "ACTIEF", True):
            licentie.bewaar(self.o, sleutel(), PUBLIEK)
            for dag in range(0, 294, 7):   # wie gewoon oefent
                klok.zet(datetime(2026, 12, 4, 10, 0).astimezone() + timedelta(days=dag))
                licentie.status(self.o, PUBLIEK)
            self.assertEqual(licentie.status(self.o, PUBLIEK).reden, "verlopen")
            klok.zet(datetime(2027, 1, 5, 10, 0).astimezone())  # de klok teruggezet
            self.assertEqual(licentie.status(self.o, PUBLIEK).reden, "verlopen")

    def test_een_klok_die_even_voorliep(self):
        with mock.patch.object(licentie, "ACTIEF", True):
            licentie.bewaar(self.o, sleutel(), PUBLIEK)
            klok.zet(datetime(2028, 12, 4, 10, 0).astimezone())
            self.assertEqual(licentie.status(self.o, PUBLIEK).reden, "verlopen")
            klok.zet(datetime(2026, 12, 5, 10, 0).astimezone())
            self.assertTrue(licentie.status(self.o, PUBLIEK).geldig)

    def test_een_verkeerde_klok_bij_de_allereerste_start(self):
        with mock.patch.object(licentie, "ACTIEF", True):
            klok.zet(datetime(2099, 1, 1, 10, 0).astimezone())
            licentie.status(self.o, PUBLIEK)
            lic = licentie.bewaar(self.o, sleutel(), PUBLIEK)
            self.assertEqual(lic.reden, "verlopen")
            self.assertIn("Volgens deze computer is het vandaag 01/01/2099", licentie.uitleg(lic))
            klok.zet(datetime(2026, 12, 4, 10, 0).astimezone())
            self.assertTrue(licentie.bewaar(self.o, sleutel(), PUBLIEK).geldig)
            self.assertTrue(licentie.status(self.o, PUBLIEK).geldig)

    def test_een_datum_die_al_vastzat(self):
        """Een oudere versie onthield de datum ook zonder sleutel."""
        with mock.patch.object(licentie, "ACTIEF", True):
            self.o.zet_algemeen(licentie.GEZIEN_OPSLAG, "2099-01-01")
            self.assertTrue(licentie.bewaar(self.o, sleutel(), PUBLIEK).geldig)
            self.assertTrue(licentie.status(self.o, PUBLIEK).geldig)

    def test_een_klok_die_vaak_voorliep_vraagt_een_nieuwere_sleutel(self):
        with mock.patch.object(licentie, "ACTIEF", True):
            licentie.bewaar(self.o, sleutel(), PUBLIEK)
            klok.zet(datetime(2099, 1, 1, 10, 0).astimezone())
            for _ in range(80):
                licentie.status(self.o, PUBLIEK)
            klok.zet(datetime(2026, 12, 4, 10, 0).astimezone())
            lic = licentie.status(self.o, PUBLIEK)
            self.assertEqual(lic.reden, "verlopen")
            self.assertIn("je krijgt een nieuwe sleutel", licentie.uitleg(lic))
            for oud in (sleutel(), sleutel(id="ouder", van="2026-08-01")):     # dezelfde of een oudere: niets gewonnen
                self.assertEqual(licentie.bewaar(self.o, oud, PUBLIEK).reden, "verlopen")
            self.assertTrue(licentie.bewaar(self.o, sleutel(id="nieuw", van="2026-12-03"), PUBLIEK).geldig)
            self.assertTrue(licentie.status(self.o, PUBLIEK).geldig)

    def test_de_melding(self):
        zeg = lambda dag: licentie.melding(licentie.controleer(sleutel(), dag, PUBLIEK))   # noqa: E731
        self.assertEqual(zeg(date(2027, 7, 31)), "")
        self.assertEqual(zeg(date(2027, 8, 30)), "De licentie loopt af op 31/08/2027 (nog 1 dag).")
        self.assertEqual(zeg(date(2027, 9, 3)), "De licentie liep af op 31/08/2027. Oefenen kan nog tot en met 14/09/2027.")
        self.assertEqual(zeg(date(2027, 9, 15)), "")

    def test_rare_datum_in_de_opslag(self):
        with mock.patch.object(licentie, "ACTIEF", True):
            self.o.zet_algemeen(licentie.GEZIEN_OPSLAG, "kapot")
            licentie.bewaar(self.o, sleutel(), PUBLIEK)
            self.assertTrue(licentie.status(self.o, PUBLIEK).geldig)


class TestScript(unittest.TestCase):
    """tools/licentie_maken.py: een sleutelpaar buiten de repo, een sleutel maken en nakijken."""

    def draai(self, *args):
        return subprocess.run([sys.executable, str(WORTEL / "tools" / "licentie_maken.py"), *args],
                              capture_output=True, text=True, encoding="utf-8", timeout=60)

    def test_nieuw_maken_nakijken(self):
        with tempfile.TemporaryDirectory() as tmp:
            pad = str(Path(tmp) / "geheim.key")
            uit = self.draai("--sleutel", pad, "--nieuw")
            self.assertEqual(uit.returncode, 0, uit.stderr)
            publiek = bytes.fromhex(uit.stdout.strip().splitlines()[-1])
            self.assertEqual(self.draai("--sleutel", pad, "--nieuw").returncode != 0, True)  # nooit overschrijven
            uit = self.draai("--sleutel", pad, "--klant", "Test", "--van", "2026-01-01", "--tot", "2099-12-31",
                             "--kinderen", "3")
            self.assertEqual(uit.returncode, 0, uit.stderr)
            s = uit.stdout.strip()
            self.assertTrue(s.startswith("LA1-"))
            lic = licentie.controleer(s, date(2026, 12, 4), publiek)
            self.assertEqual((lic.geldig, lic.klant, lic.kinderen), (True, "Test", 3))
            self.assertEqual(self.draai("--sleutel", pad, "--controleer", s).returncode, 0)

    def test_maanden_altijd_en_de_lijst(self):
        with tempfile.TemporaryDirectory() as tmp:
            pad = Path(tmp) / "geheim.key"
            pad.write_text(GEHEIM.hex(), encoding="ascii")
            sleutels = [self.draai("--sleutel", str(pad), "--klant", "Test", "--van", van, *duur).stdout.strip()
                        for van, duur in (("2027-01-05", ("--maanden", "10")), ("2027-04-30", ("--maanden", "10")), ("2027-01-05", ("--altijd",)))]
            lics = [licentie.controleer(s, date(2027, 6, 1), PUBLIEK) for s in sleutels]
            self.assertEqual([x.tot for x in lics], ["2027-11-04", "2028-02-29", ""])
            lijst = (Path(tmp) / "licenties.csv").read_text(encoding="utf-8").splitlines()
            self.assertEqual(lijst[0], "nummer;klant;van;tot;kinderen")
            self.assertEqual([r.split(";")[0] for r in lijst[1:]], [x.nummer for x in lics])
            self.assertFalse(any(s in "".join(lijst) for s in sleutels))
            self.assertNotEqual(self.draai("--sleutel", str(pad), "--klant", "Test", "--altijd", "--maanden", "10").returncode, 0)

    def test_nooit_in_de_repo(self):
        uit = self.draai("--sleutel", str(WORTEL / "geheim.key"), "--nieuw")
        self.assertNotEqual(uit.returncode, 0)
        self.assertIn("niet in de repo", uit.stderr)
        self.assertFalse((WORTEL / "geheim.key").exists())


if __name__ == "__main__":
    unittest.main()
