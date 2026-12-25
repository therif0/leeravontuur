"""Ouder/leraar › Afdrukken › De noodmap (kern/noodmap.py): bladen voor 5 dagen klaarleggen, voor als de computers uitvallen."""

from dataclasses import replace

from ... import NAAM
from ...kern import klok, leerjaren
from ...kern import noodmap as NM
from ...kern.blad import BladFout
from ...kern.paden import documenten_map
from ...papier import openen, pagina
from .. import curriculum as CU
from ..scherm import ENTER, ESC

TITEL = "De noodmap"
MAP = "Noodmap"
BLADEN, ANTWOORDEN, LEES_MIJ = "1 bladen", "2 antwoorden", "lees mij.txt"
UITLEG = "Bladen voor 5 dagen, voor als de computers uitvallen. Druk ze nu al af: bij een panne kan dat niet meer."
TEKST = """De noodmap van {naam}

Voor als de computers of het internet uitvallen. Druk ze nu af, niet pas bij een panne.

1. "{bladen}.html": de bladen voor de kinderen, van dag 1 tot dag 5. Druk ze 1 keer af en kopieer ze.
2. "{antwoorden}.html": alleen voor de leraar. Vooraan staat een overzicht van elke dag.

De bestanden openen in een browser, ook op een computer zonder {naam} en zonder internet.
Zet deze map dus gerust ook op een USB-stick.
"""


def stof():
    return [NM.Stof(v.id, v.label, d.id, d.label, CU.gemengd_blad(d), CU.tekstbladen(d)) for v in CU.VAKKEN for d in v.domeinen if CU.bladen(d)]


def map_van(leerjaar):
    return documenten_map() / MAP / leerjaren.NAMEN[leerjaar]


class Noodmap:
    def __init__(self, afdrukken):
        self.af, self.ouder, self.s, self.o = afdrukken, afdrukken.ouder, afdrukken.s, afdrukken.o
        self.kr, self.stof = [*afdrukken.kr, TITEL], stof()

    def open(self):
        jaren, kinderen = NM.leerjaren_van(self.stof), self.o.kinderen()
        jaar = next((k.leerjaar for k in kinderen if k.leerjaar in jaren), "5")
        sel, melding = 4, ""
        while True:
            k, kan = NM.keuzes(self.o, jaar, self.stof), NM.stof_van(self.stof, jaar)
            aan = [s for s in kan if s.id not in k.uit]
            gemaakt = f"Gemaakt op {klok.datum(k.gemaakt)}." if k.gemaakt else ""
            n = self.ouder.lijst(self.kr, UITLEG, [
                ("Leerjaar", leerjaren.NAMEN[jaar]), ("Leerstof", "alles" if len(aan) == len(kan) else f"{len(aan)} van de {len(kan)} domeinen"),
                ("Hoe moeilijk", leerjaren.NIVEAUS[k.niveau][0]), ("Letters", "groot" if k.groot else "gewoon"),
                ("Maak de noodmap", "de bladen, en de antwoorden apart")], sel, melding or gemaakt)
            if n is None:
                return
            sel, melding = n, ""
            if n == 0:
                jaar = jaren[(jaren.index(jaar) + 1) % len(jaren)]
            elif n == 1:
                NM.bewaar(self.o, jaar, replace(k, uit=self.kies_stof(kan, k.uit)))
            elif n == 2:
                NM.bewaar(self.o, jaar, replace(k, niveau=(k.niveau + 1) % len(leerjaren.NIVEAUS)))
            elif n == 3:
                NM.bewaar(self.o, jaar, replace(k, groot=not k.groot))
            else:
                melding = self.maak(jaar, k)

    def kies_stof(self, kan, uit):
        """Uitvinken wat de klas nog niet leerde. Geeft wat er uit staat; wat hier niet in de lijst staat, blijft zoals het was."""
        koppen = {i: s.vaknaam.upper() for i, s in enumerate(kan) if not i or kan[i - 1].vak != s.vak}
        aan = self.s.afvink([*self.kr, "Leerstof"], "Wat leerde de klas al?", [(s.id, s.naam, "") for s in kan], [s.id for s in kan if s.id not in uit],
                            koppen, ok="bewaren")
        return uit if aan is None else (*(s.id for s in kan if s.id not in aan), *(x for x in uit if x not in {s.id for s in kan}))

    def maak(self, jaar, k):
        """Maakt de 3 bestanden. Geeft wat er scheelt, of ""."""
        if (fout := self.af.mag_niet()) is not None:
            return fout
        waar = map_van(jaar)
        if (waar / f"{BLADEN}.html").exists() and not self.s.bevestig("De noodmap opnieuw maken?", [
                "Er komen nieuwe vragen. De oude bestanden verdwijnen.", "Wat je al afdrukte, past dan niet meer bij de nieuwe antwoorden."], "Opnieuw maken", "Houden"):
            return ""
        try:
            bladen = NM.maak(self.stof, jaar, k)
        except BladFout as e:
            return str(e)
        logo, over_logo = self.af.logo()
        nu = klok.iso()
        try:
            openen.schrijf(waar, LEES_MIJ, TEKST.format(naam=NAAM, bladen=BLADEN, antwoorden=ANTWOORDEN))
            antwoorden = openen.schrijf(waar, f"{ANTWOORDEN}.html", pagina.noodmap_antwoorden(bladen, klok.datum(nu)))
            pad = openen.schrijf(waar, f"{BLADEN}.html", pagina.noodmap(bladen, k.groot, logo))
        except OSError as e:
            return f"De noodmap kan niet bewaard worden: {e.strerror or e}."
        NM.bewaar(self.o, jaar, replace(k, gemaakt=nu))
        self.toon(waar, pad, antwoorden, len(bladen), self.af.logo_fout(over_logo))
        return ""

    def toon(self, waar, pad, antwoorden, hoeveel, fouten):
        open_ = openen.toon(pad)
        regels = [(f"✔ De noodmap is klaar: {hoeveel} bladen voor 5 dagen.", "goed"), *((r, "info") for r in fouten), ("", ""), (str(waar), "accent"), ("", ""),
                  (f"{pad.name}{' (opent nu in de browser)' if open_ else ''}: voor de kinderen", ""),
                  (f"{antwoorden.name}: alleen voor de leraar, met een overzicht van elke dag", ""), ("", ""),
                  ("Druk alles nu af (Ctrl+P) en leg het klaar in de klas. Bij een panne kan het niet meer.", "bold"),
                  ("De map werkt ook vanaf een USB-stick, op elke computer met een browser.", "dim")]
        knoppen = [("B", "bladen openen", ("bladen",)), ("A", "antwoorden openen", ("antwoorden",)), ("Enter", "klaar", ("ok",))]
        toetsen = {**{x: None for x in (*ENTER, ESC, ("ok",))}, **{x: pad for x in (ord("b"), ord("B"), ("bladen",))},
                   **{x: antwoorden for x in (ord("a"), ord("A"), ("antwoorden",))}}
        while k := self.s.lijst_lezer(self.kr, regels, knoppen, toetsen):
            openen.toon(k)
