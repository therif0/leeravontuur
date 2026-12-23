"""Geen dode code: elke functie, klasse en constante van het programma wordt ergens gebruikt, en elke import ook. En geen
kopieën van een functie.
Alleen de standaardbibliotheek (dus geen pyflakes nodig)."""

import ast
import collections
import re
import unittest
from pathlib import Path

WORTEL = Path(__file__).resolve().parent.parent
PROGRAMMA = {p: p.read_text(encoding="utf-8") for p in sorted((WORTEL / "leeravontuur").rglob("*.py"))}
ELDERS = {p: p.read_text(encoding="utf-8") for m in ("tests", "tools", "docs/tools") for p in sorted((WORTEL / m).glob("*.py"))
          if p != Path(__file__).resolve()}
# alleen voor de tests en de hulpprogramma's (die maken er sleutels, codes, lijnen en een nepvenster mee)
MAG = {"maak_code", "maak_sleutel", "lijn_rond", "NepKlokvenster", "JAREN", "MAX_PER_MENU", "MELDING_KLEIN_MAX"}
# de kern van een toets wacht op haar schermen (werk/toetsen.md, E3 en E6); eens in gebruik, gaat de naam hier weg
WACHT = {"kind_van", "naar_recept", "bewaar_toets", "laad_toets", "Afname", "ToetsOefenaar"}
LADEN = ("catalogus.py",)   # importeert elk onderwerp om het te laten registreren


def namen(tekst):
    return re.findall(r"\w+", tekst)


def gemaakt(boom):
    """De namen die een bestand maakt: functies, klassen en constanten."""
    for n in ast.walk(boom):
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and not n.name.startswith("__"):
            yield n.name
    for n in boom.body:
        if isinstance(n, ast.Assign):
            yield from (t.id for t in n.targets if isinstance(t, ast.Name))


def soorten_van_leerlijnen():
    """`_<soort>` wordt gemaakt uit een soort in de data of in een lijst (getattr): die naam telt als gebruikt."""
    data = " ".join(p.read_text(encoding="utf-8") for p in (WORTEL / "leeravontuur" / "inhoud").rglob("*.json"))
    return {"_" + n for n in set(namen(data)) | {n for s in PROGRAMMA.values() for n in re.findall(r'"(\w+)"', s)}}


def ongebruikte_imports(tekst):
    boom = ast.parse(tekst)
    regels = tekst.split("\n")
    telling = collections.Counter(n.id for n in ast.walk(boom) if isinstance(n, ast.Name))
    uit = []
    for n in ast.walk(boom):
        if isinstance(n, (ast.Import, ast.ImportFrom)) and "noqa" not in regels[n.lineno - 1]:
            uit += [a.asname or a.name for a in n.names if not telling[(a.asname or a.name).split(".")[0]]]
    return uit


class TestOpgeruimd(unittest.TestCase):
    def test_alles_wordt_gebruikt(self):
        aantal = collections.Counter(n for s in PROGRAMMA.values() for n in namen(s))
        soorten = soorten_van_leerlijnen()
        dood = [f"{p.name}: {n}" for p, s in PROGRAMMA.items() for n in gemaakt(ast.parse(s))
                if aantal[n] == 1 and n not in MAG | WACHT and n not in soorten]
        self.assertEqual(dood, [], "nergens gebruikt: weg ermee")
        self.assertEqual({n for n in WACHT if aantal[n] != 1}, set(), "intussen in gebruik: haal het uit WACHT")

    def test_geen_kopieen(self):
        """Dezelfde functie van 4 regels of meer op twee plaatsen: zet ze samen op één plaats."""
        plaatsen = collections.defaultdict(list)
        for p, s in PROGRAMMA.items():
            for n in ast.walk(ast.parse(s)):
                if isinstance(n, ast.FunctionDef):
                    inhoud = n.body[1:] if ast.get_docstring(n) else n.body
                    if inhoud and n.end_lineno - inhoud[0].lineno >= 3:
                        plaatsen[ast.dump(ast.Module(inhoud, []))].append(f"{p.name}: {n.name}")
        self.assertEqual([p for p in plaatsen.values() if len(p) > 1], [])

    def test_de_uitzonderingen_zijn_nodig(self):
        elders = {n for s in ELDERS.values() for n in namen(s)}
        self.assertEqual(MAG - elders, set())

    def test_elke_import_wordt_gebruikt(self):
        fout = [f"{p.name}: {n}" for p, s in {**PROGRAMMA, **ELDERS}.items() if p.name not in LADEN
                for n in ongebruikte_imports(s)]
        self.assertEqual(fout, [])


if __name__ == "__main__":
    unittest.main()
