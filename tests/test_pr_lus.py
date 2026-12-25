"""Bewaakt wat een test kan bewaken van docs/pr-loop.md: de kern los van het scherm, toetsen alleen op de vaste plaats in de
teksten, en niets nieuws bewaard zonder dat iemand ernaar kijkt. Wie beslist wat er na een antwoord gebeurt, moet je zelf lezen."""

import ast
import json
import re
import unittest
from collections import Counter
from pathlib import Path

PAKKET = Path(__file__).resolve().parent.parent / "leeravontuur"
KERN = PAKKET / "kern"
SCHERM = {"curses", "tkinter", "terminal", "venster", "papier"}

# Geen pijlen: "kind → kinderen" is leerstof.
TOETSEN = re.compile(r"\b(F\d{1,2}|Tab|Enter|Esc|Backspace|PgUp|PgDn|[Ss]patie|[Kk]lik|[Mm]uis|[Tt]oets|[Pp]ijltjes?)\b")
# In de data betekenen "muis", "toets" en "spatie" iets anders, en F1 tot F9 zijn de fasen van Frans.
TOETSEN_IN_DATA = re.compile(r"\b(Tab|Enter|Esc|Backspace|PgUp|PgDn|[Kk]lik|[Pp]ijltjes?)\b")

# In kern/toetsen/ is een toets een test van het kind (werk/toetsen.md), geen knop.
IN_TOETSEN = re.compile(TOETSEN.pattern.replace("|[Tt]oets", ""))

VASTE_PLAATS = {"werkwijze.py", "frans/hulp_fr.py"}
# Oude teksten die toch een toets noemen (of een woord dat erop lijkt), met hoe vaak. Er komt niets bij: een nieuwe zin over
# een toets hoort op de vaste plaats. Haal je er een weg, verlaag dan het getal.
OUD = {
    "datumveld.py": 3,
    "frans/consignes.py": 3,
    "frans/lezen.py": 1,
    "frans/lidwoorden.py": 2,
    "frans/woordenschat.py": 4,
    "rapporten.py": 2,   # een toets die het kind maakte
    "taal/spelling.py": 11,
    "taal/woordenschat.py": 1,
    "taal/woordsoorten.py": 2,
    "wiskunde/breuken.py": 1,
    "wiskunde/cijferen.py": 3,
    "wiskunde/data.py": 1,
    "wiskunde/getallen.py": 2,
    "wiskunde/hoofdrekenen.py": 1,
    "wiskunde/inzicht.py": 1,
}

# Wat er los bewaard wordt (Opslag.zet_algemeen): bestand en sleutel. Iets nieuws? Kijk eerst of het geen toets of plaats op
# het scherm is (punt 4 van docs/pr-loop.md) en zet het er dan bij.
BEWAARD = {
    ("kern/opslag.py", "f'gast:{kind.id}'"),
    ("kern/toetsen/toetsmap.py", "MAP"),
    ("kern/toetsen/toetsmap.py", "f'{AF.AFNAME}:{begin}'"),
    ("kern/toetsen/toetsmap.py", "f'{AF.VRAAG}:{begin}:{n}'"),
    ("kern/toetsen/toetsmap.py", "f'{RS.RESULTAAT}:{begin}'"),
    ("kern/toetsen/toetsmap.py", "sleutel"),
    ("kern/badges.py", "f'{BADGE}:{kind_id}:{b.id}'"),
    ("kern/badges.py", "sleutel"),
    ("kern/dagboek.py", "self._sleutel(f'blad:{len(self.bladen) + 1:04}')"),   # de id van een plaats op de kaart van het verhaal
    ("kern/dagboek.py", "self._sleutel('keuze')"),
    ("kern/dagboek.py", "self._sleutel('verdiend')"),
    ("kern/feedback.py", "_OUD"),
    ("kern/herstel.py", "_SLEUTEL"),
    ("kern/blad.py", "GEMAAKT + blad.code"),     # de code van een afgedrukt blad, voor de lijst bij Een blad opnieuw
    ("kern/noodmap.py", "SLEUTEL + leerjaar"),   # de keuzes van de noodmap
    ("kern/licentie.py", "GEZIEN_OPSLAG"),
    ("kern/licentie.py", "SLEUTEL_OPSLAG"),
    ("kern/lopend.py", "self.sleutel(STAND)"),
    ("kern/lopend.py", "self.sleutel(VRAGEN)"),
    ("kern/onboarding.py", "_KLAAR"),
    ("kern/onboarding.py", "_ROL"),
    ("kern/opslag.py", "'laatste_kind'"),
    ("kern/opslag.py", "'ouder_pin'"),
    ("kern/opslag.py", "'ouder_wachtwoord'"),
    ("kern/opslag.py", "f'vervallen:{kind_id}:{sessie_id}'"),
    ("kern/taal/zelf_schrijven.py", "_sleutel(kind_id, t.opdracht)"),
    ("kern/winkeltijd.py", "_sleutel(self.kind_id)"),
    ("kern/toetsen/ontwerp.py", "f'{ONTWERP}:{self.id}'"),
    ("kern/toetsen/resultaat.py", "self._sleutel"),
    ("kern/toetsen/publicatie.py", "f'{TOETS}:{publicatie.id}'"),
    ("kern/toetsen/afname.py", "self._sleutel(AFNAME)"),
    ("kern/toetsen/afname.py", "self._sleutel(VRAAG, self.nummer(self.nu))"),
    ("terminal/app.py", "'klokvenster_plek'"),
    ("terminal/app.py", "'laatste_kind'"),
    ("terminal/app.py", "f'laatste_oefening:{self.kind.id}'"),
}


def bomen(map_):
    """(naam, boom) van elk Python-bestand in deze map."""
    for pad in sorted(map_.rglob("*.py")):
        yield pad.relative_to(map_).as_posix(), ast.parse(pad.read_text(encoding="utf-8"))


def teksten(boom):
    """Alle teksten in de code, zonder de docstrings."""
    uitleg = {id(n.body[0].value) for n in ast.walk(boom)
              if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef)) and n.body and isinstance(n.body[0], ast.Expr)}
    return [n.value for n in ast.walk(boom)
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in uitleg]


def aan_het_scherm(boom):
    """De regels die iets van het scherm invoeren, of print() of input() gebruiken."""
    fout = []
    for n in ast.walk(boom):
        if isinstance(n, ast.Import):
            namen = [a.name for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            namen = [n.module or "", *(a.name for a in n.names)]
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("print", "input"):
            fout.append((n.lineno, n.func.id + "()"))
            continue
        else:
            continue
        fout += [(n.lineno, naam) for naam in namen if SCHERM & set(naam.split("."))]
    return fout


def teksten_in(data):
    """Alle teksten in een JSON-bestand, zonder de namen van de velden."""
    if isinstance(data, str):
        return [data]
    delen = data.values() if isinstance(data, dict) else data if isinstance(data, list) else []
    return [t for deel in delen for t in teksten_in(deel)]


def toetsen_per_bestand():
    gevonden = Counter({naam: sum(len((IN_TOETSEN if naam.startswith("toetsen/") else TOETSEN).findall(t))
                                  for t in teksten(boom)) for naam, boom in bomen(KERN) if naam not in VASTE_PLAATS})
    return dict(+gevonden)


def bewaard():
    return {(naam, ast.unparse(n.args[0])) for naam, boom in bomen(PAKKET) for n in ast.walk(boom)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "zet_algemeen"}


class TestPrLus(unittest.TestCase):
    def test_kern_los_van_het_scherm(self):
        """Punt 1: geen print() of input(), en niets uit terminal/ of venster/, ook niet binnen een functie."""
        for naam, boom in bomen(KERN):
            with self.subTest(naam):
                self.assertEqual(aan_het_scherm(boom), [], "de kern kent het scherm niet")

    def test_toetsen_alleen_op_de_vaste_plaats(self):
        """Punt 2: hoe je iets bedient, staat in kern/werkwijze.py en kern/frans/hulp_fr.py."""
        nu = toetsen_per_bestand()
        for naam in sorted(nu.keys() | OUD.keys()):
            with self.subTest(naam):
                self.assertEqual(nu.get(naam, 0), OUD.get(naam, 0),
                                 "meer: zet de zin over de toets in kern/werkwijze.py; minder: verlaag het getal in OUD")

    def test_geen_toetsen_in_de_data(self):
        for pad in sorted((PAKKET / "inhoud").rglob("*.json")):
            with self.subTest(pad.name):
                fout = [t for t in teksten_in(json.loads(pad.read_text(encoding="utf-8"))) if TOETSEN_IN_DATA.search(t)]
                self.assertEqual(fout, [], "de data zegt wat het kind moet doen, niet met welke toets")

    def test_niets_nieuws_bewaard_zonder_kijken(self):
        """Punt 4, voor een deel: elke losse sleutel staat in de lijst."""
        self.assertEqual(bewaard(), BEWAARD)

    def test_de_controle_ziet_een_fout(self):
        """De zoekers zelf: een verstopte import, een print, en een toets in een f-string; een docstring telt niet."""
        boom = ast.parse('"""Druk Enter."""\ndef f(x):\n    """Esc = terug."""\n    from ..terminal import thema\n'
                         '    from .. import venster\n    import curses.ascii\n    print(x)\n    return f"Druk {x} op Tab"\n')
        self.assertEqual([wat for _, wat in sorted(aan_het_scherm(boom))], ["terminal", "venster", "curses.ascii", "print()"])
        self.assertEqual([m for t in teksten(boom) for m in TOETSEN.findall(t)], ["Tab"])
        self.assertEqual(IN_TOETSEN.findall("De toets begint met Enter"), ["Enter"])


if __name__ == "__main__":
    unittest.main()
