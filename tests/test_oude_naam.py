"""Zevenmijl heette vroeger Leeravontuur (werk/afgewerkt/zevenmijl.md). Wat iemand ziet, heeft de nieuwe naam; wat bewaard is of door anderen gebruikt
wordt, houdt de oude. Deze tests bewaken allebei. Rood omdat je een oude naam "verbeterde"? Zet ze terug: er staan gegevens op."""

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import leeravontuur
from leeravontuur import NAAM, OUDE_NAAM
from leeravontuur import __main__ as hoofd
from leeravontuur.kern import blad as B
from leeravontuur.kern import herstel, licentie, paden, slot, wachtwoord
from leeravontuur.kern import logo as LG
from leeravontuur.kern import opslag as OP
from leeravontuur.kern.toetsen import deel as DL
from leeravontuur.kern.toetsen import toetsmap as TM
from leeravontuur.papier import pagina
from leeravontuur.terminal import titelbeeld
from leeravontuur.terminal.app import App
from leeravontuur.terminal.nepscherm import NepScherm
from leeravontuur.terminal.scherm import ESC
from tests.test_afdrukken import BRONNEN, png
from tests.test_herstel import PUBLIEK

WORTEL = Path(__file__).resolve().parent.parent
OUD = json.loads((WORTEL / "tests" / "oude_namen.json").read_text(encoding="utf-8"))     # gemaakt met 1.51.0

# ---- waar de oude naam nog mag staan -------------------------------------------------------------------------------------------
MAG = {
    "een omgevingsvariabele: scholen, CI en tests gebruiken ze": r"LEERAVONTUUR_[A-Z_]+|LEERAVONTUUR_…",
    "de kop van een bestand of de tekst onder een handtekening": r"LEERAVONTUUR-(TOETS|KLAS)(-1)?|leeravontuur-herstel-1",
    "de map met de geheime sleutel": r"\.leeravontuur\b",
    "de databank, het slot en de reservekopieën": r"leeravontuur\.(db|lock)|leeravontuur-(\?|\*|voor-v|\{klok)",
    "de gegevensmap": r'(APPDATA%|Roaming)\\Leeravontuur|share/leeravontuur|Application Support/Leeravontuur|(Path\(basis\)|"Application Support") / "[Ll]eeravontuur"',
    "de repo": r"therif0/leeravontuur|cd leeravontuur(?!\.)|leeravontuur-uitgave",
    "de starter": r"leeravontuur\.py",
    "het Python-pakket": r"(?<!\w)(from|import|-m|--collect-data|nieuw) leeravontuur\b|\bleeravontuur\.(kern|terminal|venster|papier)\b|leeravontuur[/\\]|/ \"leeravontuur\"|startswith\(\"leeravontuur\.\"\)",
    "de bestandsnaam van een snelkoppeling: de nieuwe vervangt de oude": r'"leeravontuur(-toetsen)?"',
    "de slogan: hier is het een gewoon woord, met een kleine letter": r"stap verder in je leeravontuur\.",
    "een tijdelijke map": r"leeravontuur-(demo|foto|voorbeeld)|/tmp/leeravontuur\b",
    "de vroegere naam zelf": r'OUDE_NAAM = "Leeravontuur"',
}
# in de documenten mag ook nog:
MAG_DOCUMENT = {
    "uitleg over de vroegere naam": r"[Vv]roeger Leeravontuur|(Tot|tot versie) 1\.51\.0 heette het programma Leeravontuur",
    "de map van vroeger, die nog gelezen wordt": r"Documenten/Leeravontuur",
}
GESCHIEDENIS = {"docs/plan.md", "werk/vaardigheidspunten.md"}       # en docs/voorstel-*.md, CHANGELOG.md en werk/<map>/
SOORTEN = (".py", ".json", ".sh", ".bat", ".ps1", ".yml")


def nagekeken():
    """Het programma, de startbestanden, tools/ en .github/."""
    yield from (p for p in WORTEL.iterdir() if p.is_file() and p.suffix in SOORTEN)
    for map_ in ("leeravontuur", "tools", ".github"):
        yield from (p for p in (WORTEL / map_).rglob("*") if p.is_file() and p.suffix in SOORTEN)


def documenten():
    """Wat iemand vandaag leest: de README, de licentie, docs/, de handleiding met haar beelden, en het lopende werk."""
    lijst = [WORTEL / n for n in ("README.md", "CLAUDE.md", "LICENSE")]
    lijst += [*(WORTEL / "docs").glob("*.md"), *(WORTEL / "werk").glob("*.md")]
    lijst += [p for p in (WORTEL / "docs" / "handleiding").rglob("*") if p.suffix in (".md", ".html", ".svg")]
    return [p for p in lijst if p.relative_to(WORTEL).as_posix() not in GESCHIEDENIS and not p.name.startswith("voorstel-")]


class DeNieuweNaam(unittest.TestCase):
    def oude_namen(self, paden_, toegelaten):
        mag, gevonden = re.compile("|".join(f"(?:{m})" for m in toegelaten)), []
        for pad in paden_:
            naam = pad.relative_to(WORTEL).as_posix()
            for nr, regel in enumerate(pad.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                regel = mag.sub("", regel)
                if re.search("leeravontuur|l e e r a v", regel, re.I):
                    gevonden.append(f"{naam}:{nr}: {regel.strip()[:100]}")
        return gevonden

    def test_de_oude_naam_staat_nergens_meer(self):
        self.assertEqual(self.oude_namen(nagekeken(), MAG.values()), [], "Gebruik NAAM uit leeravontuur/__init__.py. Moet de oude naam blijven? Zet ze met een reden in MAG.")

    @unittest.skipUnless((WORTEL / "docs").is_dir(), "de documenten zijn niet meegeleverd")
    def test_ook_niet_in_de_documenten(self):
        self.assertEqual(self.oude_namen(documenten(), [*MAG.values(), *MAG_DOCUMENT.values()]), [], "Het programma heet Zevenmijl.")
        self.assertTrue((WORTEL / "docs" / "plan.md").read_text(encoding="utf-8").startswith("# Plan voor Zevenmijl"))

    def test_de_naam_staat_op_een_plaats(self):
        """In de code nooit letterlijk in een tekst: altijd NAAM. In een uitleg voor makers mag het wel."""
        los = [f"{p.name}:{nr}" for p in (WORTEL / "leeravontuur").rglob("*.py") for nr, regel in enumerate(p.read_text(encoding="utf-8").splitlines(), 1)
               if re.search(r"[\"'][^\"']*Zevenmijl", regel.split("  # ")[0]) and '"""' not in regel and not regel.startswith("NAAM = ")]
        self.assertEqual(los, [])
        self.assertEqual((NAAM, leeravontuur.NAAM_TOETSEN, OUDE_NAAM), ("Zevenmijl", "Zevenmijl Toetsen", "Leeravontuur"))


class WatBlijft(unittest.TestCase):
    def test_de_gegevensmap(self):
        """Een andere map, en al het werk van een kind lijkt weg."""
        with mock.patch.object(paden.Path, "home", return_value=Path("/thuis")):
            for systeem, omgeving, map_ in (("win32", {"APPDATA": "/roaming"}, "/roaming/Leeravontuur"), ("win32", {}, "/thuis/AppData/Roaming/Leeravontuur"),
                                            ("darwin", {}, "/thuis/Library/Application Support/Leeravontuur"),
                                            ("linux", {}, "/thuis/.local/share/leeravontuur"), ("linux", {"XDG_DATA_HOME": "/data"}, "/data/leeravontuur")):
                with self.subTest(systeem, omgeving=omgeving), mock.patch("sys.platform", systeem), mock.patch.dict("os.environ", omgeving, clear=True):
                    self.assertEqual(paden.data_map(), Path(map_))

    def test_de_bestanden_erin(self):
        """Hetzelfde slotbestand: zo kunnen een oude en een nieuwe versie nooit samen open."""
        self.assertEqual((OP.BESTAND, slot.BESTAND), ("leeravontuur.db", "leeravontuur.lock"))
        with tempfile.TemporaryDirectory() as map_:
            o = OP.Opslag.open(Path(map_) / OP.BESTAND)
            o.nieuw_kind("Mila", "5")
            o.sluit()
            OP.Opslag.open(Path(map_) / OP.BESTAND).sluit()
            kopieen = [p.name for p in Path(map_).rglob("*.db") if p.name != OP.BESTAND]
            self.assertTrue(kopieen)
            self.assertTrue(all(re.fullmatch(r"leeravontuur-\d{4}-\d\d-\d\d\.db", n) for n in kopieen), kopieen)

    def test_de_codes(self):
        self.assertEqual((DL.CODE, DL.BESTAND, TM.KOP), ("LT1-", "LEERAVONTUUR-TOETS-1\n", "LEERAVONTUUR-KLAS-1\n"))
        self.assertEqual((herstel.VRAAG_VOORVOEGSEL, herstel.CODE_VOORVOEGSEL, herstel._DOMEIN), ("HV", "HO1", b"leeravontuur-herstel-1:"))
        self.assertIn('VOORVOEGSEL = "LA1', Path(licentie.__file__).read_text(encoding="utf-8"))
        self.assertIn('Path.home() / ".leeravontuur" / "geheim.key"', (WORTEL / "tools" / "licentie_maken.py").read_text(encoding="utf-8"))

    def test_een_ontgrendelcode_van_vroeger(self):
        self.assertTrue(herstel.klopt(OUD["herstel"]["vraag"], OUD["herstel"]["code"], PUBLIEK))

    def test_een_blad_van_vroeger(self):
        """Dezelfde code geeft hetzelfde blad. Rood omdat een vraag verbeterd is? Haal dat blad uit oude_namen.json, en zet het in de CHANGELOG."""
        for oud in OUD["bladen"]:
            with self.subTest(oud["bron"]):
                b = B.van_code(oud["code"], BRONNEN)
                self.assertEqual([i.vraag.sleutel for g in b.groepen for i in g.items], oud["vragen"])

    def test_een_klastoets_van_vroeger(self):
        oud, o = OUD["klas"], OP.Opslag()
        self.addCleanup(o.sluit)
        with tempfile.TemporaryDirectory() as map_:
            (Path(map_) / oud["naam"]).write_bytes(oud["inhoud"].encode("ascii"))
            TM.zet_map(o, map_)
            p = TM.zoek(o, oud["id"])
        self.assertEqual((p.id, p.toets.vingerafdruk()), (oud["id"], oud["vingerafdruk"]))
        self.assertTrue(wachtwoord.controleer(oud["wachtwoord"], p.wachtwoord))


class WindowsZegtHet(unittest.TestCase):
    @unittest.skipUnless(sys.platform == "win32", "alleen Windows")
    def test_de_echte_map(self):
        self.assertTrue(paden._windows_documenten().is_absolute())


class DeMapInDocumenten(unittest.TestCase):
    def setUp(self):
        tijdelijk = tempfile.TemporaryDirectory()
        self.addCleanup(tijdelijk.cleanup)
        self.thuis = Path(tijdelijk.name)
        self.docs = self.thuis / "Documents"
        self.docs.mkdir()
        self.oud, self.nieuw = self.docs / OUDE_NAAM, self.docs / NAAM
        for m in (mock.patch.object(paden.Path, "home", return_value=self.thuis), mock.patch.dict("os.environ", {}, clear=True),
                  mock.patch.object(paden, "_windows_documenten", return_value=None)):
            m.start()
            self.addCleanup(m.stop)

    def logo(self, map_, breed=500):
        (map_ / LG.MAP).mkdir(parents=True, exist_ok=True)
        (map_ / LG.MAP / "school.png").write_bytes(png(breed, 300))

    def test_nieuwe_bestanden_in_de_nieuwe_map(self):
        self.assertEqual((paden.documenten_map(), paden.documenten_mappen()), (self.nieuw, [self.nieuw]))
        self.oud.mkdir()
        self.assertEqual((paden.documenten_map(), paden.documenten_mappen()), (self.nieuw, [self.nieuw, self.oud]))
        with mock.patch.dict("os.environ", LEERAVONTUUR_DOCUMENTEN="/eigen"):
            self.assertEqual((paden.documenten_map(), paden.documenten_mappen()), (Path("/eigen"), [Path("/eigen")]))

    def test_documenten_in_onedrive(self):
        """Windows zegt waar Documenten echt staat. Wat een oudere versie naast OneDrive bewaarde, wordt nog gevonden."""
        echt = self.thuis / "OneDrive" / "Documenten"
        echt.mkdir(parents=True)
        with mock.patch.object(paden, "_windows_documenten", return_value=echt):
            self.assertEqual((paden.documenten_map(), paden.documenten_mappen()), (echt / NAAM, [echt / NAAM]))
            self.nieuw.mkdir()
            self.oud.mkdir()
            self.assertEqual(paden.documenten_mappen(), [echt / NAAM, self.nieuw, self.oud])

    def test_het_logo_in_de_oude_map(self):
        """Een school die niets doet, houdt haar logo. Zet ze er een in de nieuwe map, dan gaat dat voor."""
        self.logo(self.oud, 500)
        LG.zet_klaar(self.nieuw)                       # de lege nieuwe map met de uitleg
        logo, map_, fout = LG.kies(paden.documenten_mappen())
        self.assertEqual((logo.breed, map_, fout), (500, self.oud / LG.MAP, ""))
        self.logo(self.nieuw, 600)
        self.assertEqual(LG.kies(paden.documenten_mappen())[0].breed, 600)

    def test_een_logo_dat_niet_kan(self):
        """Is het nieuwe logo te klein, dan zegt het programma dat, en neemt het niet stil het oude."""
        self.logo(self.oud)
        self.logo(self.nieuw, 50)
        (self.nieuw / LG.MAP / "school.png").write_bytes(png(50, 50))
        logo, map_, fout = LG.kies(paden.documenten_mappen())
        self.assertEqual((logo, map_), (None, self.nieuw / LG.MAP))
        self.assertIn("50 × 50", fout)
        self.assertEqual(LG.kies([self.thuis / "leeg"]), (None, None, ""))

    def test_een_toetsbestand_in_de_oude_map(self):
        for map_ in (self.oud, self.nieuw):
            map_.mkdir()
            (map_ / f"in {map_.name}.toets").write_text("x", encoding="ascii")
        self.assertEqual({p.name for p in DL.bestanden()}, {f"in {OUDE_NAAM}.toets", f"in {NAAM}.toets"})


# de eerste rij van de grote letters op het titelscherm
GROOT = "  ".join(titelbeeld.LETTERS[t].split()[0] for t in NAAM).replace("#", "█").replace(".", " ").rstrip()


class DeWebsite(unittest.TestCase):
    """Het webadres staat op het titelscherm, onderaan elk blad en bij --versie."""

    def overal(self):
        o = OP.Opslag()
        self.addCleanup(o.sluit)
        scherm = NepScherm([ESC])
        with self.assertRaises(SystemExit):
            App(scherm, o).startscherm()
        with mock.patch("builtins.print") as print_:
            hoofd.main(["--versie"])
        blad = B.maak(B.Keuze((BRONNEN["wiskunde.hoofdrekenen.tafels"],), "4", 1, 10, 1))
        return "\n".join(scherm.beelden).replace(GROOT, NAAM), print_.call_args[0][0], pagina.html(blad)

    def test_het_webadres_staat_er(self):
        for tekst in self.overal():
            self.assertIn(f" · {leeravontuur.WEBADRES}", tekst)


if __name__ == "__main__":
    unittest.main()
