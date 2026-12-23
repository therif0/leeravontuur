"""Frans › Van buiten leren (F8, 0.73; werk/afgewerkt/frans/cultuur.md, docs/plan.md D2.4). Zonder curses.

Een tekstje (een versje, een liedje, een gesprek) leer je van buiten doordat er stap voor stap meer woorden
wegvallen. Bij elke vraag staat de hele tekst er, met gaten; één gat is aan de beurt ([?]) en dat woord typ je
(het Franse antwoordvak: accenten, "Bijna!", de tweede kans). De stap komt uit de leerlijn (Hoe moeilijk?):
  1 = om de 5 woorden een gat · 2 = om de 3 · 3 = om de 2 · 4 = van elk woord alleen de eerste letter · 5 = niets.
Welke woorden wegvallen, hangt af van het gat dat aan de beurt is: zo is er geen vast patroon om te onthouden.

Een onderwerp per tekst (inhoud/frans/van_buiten.json), en Mijn eigen tekst: die zet de ouder klaar (Ouder/leraar ›
Kinderen › kind); het scherm geeft ze door met zet_eigen() (zoals de ASCII-modus, kern/taal/spelling.py). De
herhaalbak onthoudt een gat als "uh/<tekst>/<woord>"; bij de eigen tekst hoort er een vingerafdruk bij, zodat een
veranderde tekst nooit een verkeerd gat geeft.
"""

import hashlib
import json
import re
from functools import lru_cache
from pathlib import Path

from ..modellen import Tekstje
from ..onderwerp import Onderwerp, Vraag
from . import accenten as A
from . import consignes as C
from . import taalniveau as T
from .woordenschat import DENKFOUTEN as DENKFOUTEN_WOORDEN, JAAR_NAAM, accenten_tellen

PAD = Path(__file__).resolve().parent.parent.parent / "inhoud" / "frans" / "van_buiten.json"
MAX_REGELS = 7      # zoveel regels heeft een tekst hoogstens (de ouder kan er niet meer klaarzetten): dan past de
#                     hele hint (é = e' …) nog onder de tekst in het kleinste venster
MAX_LENGTE = 40     # zoveel tekens heeft een regel hoogstens
STAPPEN = {1: 5, 2: 3, 3: 2}   # stap -> om de hoeveel woorden een gat
GAT = "____"
VRAAG = "[?]"
PREFIX = "uh"
LEESTEKENS = "-–—.,;:!?\"'’‘«»()…"

DENKFOUTEN = {
    "fr_accent": DENKFOUTEN_WOORDEN["fr_accent"],
    "uh_buur": "typt het woord dat ervoor of erna staat",
    "uh_elders": "typt een woord dat ergens anders in de tekst staat",
    "uh_letter": "het juiste woord, met één letter fout",
}
TEKST = {   # elk op één regel (≤ 54 tekens): onder een tekst van 8 regels is er maar één regel voor de melding
    "fr_accent": "Bijna! Kijk naar de accenten (é è ê à ç).",
    "uh_buur": "Dat woord staat er vlak naast. Zeg de zin zacht op.",
    "uh_elders": "Dat woord staat elders in de tekst. Welk hoort hier?",
    "uh_letter": "Bijna! Eén letter klopt niet.",
}
TIPS = ["Zeg de tekst zacht op, van het begin tot aan het gat [?].",
        "Kijk naar de woorden rond [?]. Welk woord maakt de zin af?"]
TIP_LETTER = "De eerste letter staat er al. Welk woord uit de tekst begint zo?"
ZO_LEER_JE = [
    ("ZO LEER JE EEN TEKST VAN BUITEN", "accent"),
    ("  1. Lees de tekst een paar keer hardop.", ""),
    ("  2. Begin met Makkelijk: er vallen weinig woorden weg.", ""),
    ("  3. Gaat het goed? Kies dan een moeilijker niveau.", ""),
    ("  4. Op Heel moeilijk: de eerste letters, of niets meer.", ""),
    ("  5. Zeg de tekst op zonder te kijken.", ""),
]
EIGEN = {"titel": "", "regels": []}   # de tekst die de ouder klaarzette, voor het kind dat nu oefent


def schoon(regels):
    """De regels van een tekst zoals we ze bewaren: zonder lege regels of spaties op het einde, hoogstens
    MAX_REGELS regels van hoogstens MAX_LENGTE tekens."""
    uit = [" ".join(r.split())[:MAX_LENGTE] for r in regels]
    return [r for r in uit if r][:MAX_REGELS]


def zet_eigen(titel, regels):
    """De eigen tekst van het kind dat nu oefent (het scherm zet ze bij het kiezen van een kind)."""
    EIGEN["titel"] = (titel or "").strip()
    EIGEN["regels"] = schoon(regels or [])


def heeft_woorden(regels):
    return bool(woorden(tuple(regels)))


def vingerafdruk(regels):
    return hashlib.sha1("\n".join(regels).encode("utf-8")).hexdigest()[:6]


@lru_cache(maxsize=None)
def teksten():
    return tuple(json.loads(PAD.read_text(encoding="utf-8"))["teksten"])


@lru_cache(maxsize=64)
def woorden(regels):
    """De woorden die een gat kunnen worden: [(regel, begin, einde, het woord)], in de volgorde van de tekst.
    Een woord = een stuk tussen spaties, zonder de leestekens ervoor en erna (dormez-vous?, s'il, J'ai);
    een stuk zonder letters (een streepje voor een gesprek) wordt nooit een gat."""
    uit = []
    for r, regel in enumerate(regels):
        for m in re.finditer(r"\S+", regel):
            stuk, begin = m.group(), m.start()
            links = len(stuk) - len(stuk.lstrip(LEESTEKENS))
            kern = stuk.strip(LEESTEKENS)
            if any(c.isalpha() for c in kern):
                uit.append((r, begin + links, begin + links + len(kern), kern))
    return tuple(uit)


def gaten(aantal, gevraagd, stap):
    """Welke woorden een gat zijn bij deze stap, met het woord `gevraagd` erbij."""
    if stap in STAPPEN:
        n = STAPPEN[stap]
        return {i for i in range(aantal) if i % n == gevraagd % n}
    return set(range(aantal))


def zonder_letters(woord, stap):
    """Hoe een gat eruitziet: ____ (stap 1–3 en 5), of de eerste letter met een streepje per letter (stap 4)."""
    if stap != 4:
        return GAT
    return woord[0] + "".join(c if c in "'’-" else "_" for c in woord[1:])


def met_gaten(regels, gevraagd, stap, ingevuld=False):
    """De tekst als Tekstje: per regel stukken (tekst, soort) met soort "" (gewoon), "gat" of "vraag".
    ingevuld = na het nakijken: op de plaats van [?] staat het woord (in de kleur van de vraag)."""
    ws = woorden(tuple(regels))
    weg = gaten(len(ws), gevraagd, stap)
    per_regel = [[] for _ in regels]
    for i, (r, b, e, w) in enumerate(ws):
        if i in weg:
            per_regel[r].append((b, e, i))
    uit = []
    for r, regel in enumerate(regels):
        stukken, pos = [], 0
        for b, e, i in per_regel[r]:
            if b > pos:
                stukken.append((regel[pos:b], ""))
            if i == gevraagd:
                stukken.append((ws[i][3] if ingevuld else "[" + (ws[i][3][0] if stap == 4 else "") + "?]", "vraag"))
            else:
                stukken.append((zonder_letters(ws[i][3], stap), "gat"))
            pos = e
        if pos < len(regel):
            stukken.append((regel[pos:], ""))
        uit.append(stukken)
    return uit


def een_letter_anders(a, b):
    """Verschillen a en b in precies één letter (een letter anders, te veel of te weinig)?"""
    if a == b or abs(len(a) - len(b)) > 1 or min(len(a), len(b)) < 3:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    kort, lang = sorted((a, b), key=len)
    return any(lang[:i] + lang[i + 1:] == kort for i in range(len(lang)))


class _VanBuiten(Onderwerp):
    """De basis: een subklasse geeft tekst_id(), titel() en regels()."""
    denkfouten = DENKFOUTEN
    leerstof_tijdens_vraag = False   # de spiekbrief is de tekst zelf

    def tekst_id(self):
        raise NotImplementedError

    def titel(self):
        raise NotImplementedError

    def regels(self):
        raise NotImplementedError

    def jaar_naam(self, jaar):
        return JAAR_NAAM.get(jaar) or super().jaar_naam(jaar)

    # ---- de vraag --------------------------------------------------------------------------------------------------
    def groep(self, i):
        return f"{PREFIX}/{self.tekst_id()}/{i}"

    def kies_onderwerp(self, gewichten, p, rng):
        groepen = [self.groep(i) for i in range(len(woorden(tuple(self.regels()))))]
        return {"onderwerp": rng.choices(groepen, weights=[gewichten.get(g, 1.0) for g in groepen], k=1)[0]}

    def onderwerp_van_sleutel(self, sleutel):
        delen = sleutel.split(":", 1)
        return delen[1] if len(delen) == 2 and delen[0] == self.id and delen[1].startswith(PREFIX + "/") else None

    def maak_met(self, p, rng, data=None):
        regels = self.regels()
        ws = woorden(tuple(regels))
        groep = (data or {}).get("onderwerp") or ""
        voor, _, nr = groep.rpartition("/")
        i = int(nr) if voor == f"{PREFIX}/{self.tekst_id()}" and nr.isdigit() and int(nr) < len(ws) else None
        if i is None:
            i = rng.randrange(len(ws))
        stap = int(p.get("stap", 1))
        d = {"onderwerp": self.groep(i), "tekst": self.tekst_id(), "woord": i, "stap": stap, "zin_vraag": True}
        tekst = C.nl("gat")
        v = Vraag(self.id, f"{self.id}:{d['onderwerp']}", tekst, ws[i][3], "", d, invoer="frans",
                  model=Tekstje(self.titel(), met_gaten(regels, i, stap)),
                  model_na=Tekstje(self.titel(), met_gaten(regels, i, stap, ingevuld=True)))
        return T.zet_talen(v, C.fr("gat"))   # alleen de opdracht: de tekst is al Frans (de ontwikkelaar, 16/12)

    def woord(self, v):
        return woorden(tuple(self.regels()))[v.data["woord"]]

    def regel(self, v):
        """De regel met het gat, zonder komma of dubbelpunt op het einde (die staan raar tussen aanhalingstekens)."""
        return self.regels()[self.woord(v)[0]].rstrip(",;:").lstrip("- ")

    # ---- nakijken --------------------------------------------------------------------------------------------------
    def lees_vraag(self, v, tekst):
        return A.normaal(tekst).strip(".,;:!?") or None

    def nakijken(self, v, getal):
        return A.gelijk(getal, v.antwoord, accenten_tellen())

    def diagnose(self, v, getal):
        if not getal or self.nakijken(v, getal):   # een juist antwoord heeft geen denkfout
            return None
        if A.gelijk(getal, v.antwoord, False):
            return "fr_accent", TEKST["fr_accent"]
        ws = woorden(tuple(self.regels()))
        i, typ = v.data["woord"], A.zonder_accent(A.normaal(getal))
        gelijk = [j for j, w in enumerate(ws) if A.zonder_accent(A.normaal(w[3])) == typ]
        if any(abs(j - i) == 1 for j in gelijk):
            return "uh_buur", TEKST["uh_buur"]
        if gelijk:
            return "uh_elders", TEKST["uh_elders"]
        if een_letter_anders(typ, A.zonder_accent(A.normaal(v.antwoord))):
            return "uh_letter", TEKST["uh_letter"]
        return None

    def uitleg(self, v):
        return [f"Zo staat het in de tekst: ‘{self.regel(v)}’"]

    def bij_juist(self, v, getal):
        return [f"‘{self.regel(v)}’"]

    def tips(self, v):
        return TIPS + ([TIP_LETTER] if v.data.get("stap") == 4 else [])

    def tip(self, v):
        return TIPS[0]

    def spiekbrief(self):
        return ([(self.titel(), "accent"), ("", "")] + [("  " + r, "") for r in self.regels()] + [("", "")]
                + ZO_LEER_JE)


class VanBuiten(_VanBuiten):
    """Een tekst uit de lijst (een onderwerp per tekst)."""

    def __init__(self, t):
        self.t = t
        self.id = f"frans.uit_het_hoofd.{t['id']}"
        self.naam = t["titel"]
        self.omschrijving = f"‘{t['titel']}’ stap voor stap van buiten leren"
        super().__init__()

    def tekst_id(self):
        return self.t["id"]

    def titel(self):
        return self.t["titel"]

    def regels(self):
        return self.t["regels"]


class EigenTekst(_VanBuiten):
    """De tekst die de ouder klaarzette. Zonder tekst (of zonder één woord) oefent het kind niets: het menu zegt
    dat de ouder er een kan klaarzetten (terminal/curriculum/modi.py); gebeurt het toch (Herhalen, een test), dan
    komt de eerste tekst uit de lijst, zodat er nooit iets crasht."""
    id = "frans.uit_het_hoofd.eigen"
    naam = "Mijn eigen tekst"
    omschrijving = "een tekst die je ouder of leraar klaarzette, stap voor stap van buiten leren"

    def _tekst(self):
        if heeft_woorden(EIGEN["regels"]):
            return EIGEN["titel"] or self.naam, EIGEN["regels"]
        t = teksten()[0]
        return t["titel"], t["regels"]

    def tekst_id(self):
        return "eigen-" + vingerafdruk(self._tekst()[1])

    def titel(self):
        return self._tekst()[0]

    def regels(self):
        return self._tekst()[1]


TEKSTEN = tuple(VanBuiten(t) for t in teksten())
EIGEN_TEKST = EigenTekst()
ONDERWERPEN = TEKSTEN + (EIGEN_TEKST,)
