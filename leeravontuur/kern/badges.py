"""Badges (1.6.0, werk/afgewerkt/motivatie.md): iets wat het kind verdient, niet koopt, en nooit verliest. Zonder curses.

- De lijst staat in inhoud/badges.json. Bijna alles telt het programma uit wat er al bewaard is (de antwoorden, de dagdoelen), dus wat
  het kind vroeger deed, telt ook. Enkel wat daar niet in staat, krijgt een teller (`tel`): afgemaakte reeksen en uitdagingen.
- Verdiend = `badge:<kind>:<id>` in `algemeen`, met de dag. Zo blijft een badge, ook als ouder/leraar later iets verandert.
- De laatste badge is er voor wie alle andere heeft. Haar doel telt zichzelf: komt er een badge bij, dan gaat het mee omhoog. Wie ze al
  had, houdt ze.
- Bij sommige badges hoort een item voor de avatar dat niet te koop is: het ligt meteen in de kast.
"""

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from . import avatar as A
from . import klok, regelmaat
from .vaardigheden import VAKKEN

BESTAND = Path(__file__).resolve().parent.parent / "inhoud" / "badges.json"
BADGE, TELLER = "badge", "teller"                     # het begin van de sleutels in `algemeen`
REEKSEN, WACHTTE, UITDAGING = "reeksen", "wachtte", "uitdaging"   # de tellers
MIN_VAK = 10          # zoveel vragen maken een vak "geoefend"
MIN_BEHEERST = 20     # zoveel antwoorden (en 85 % juist, kern/voor_jou.py) maken een domein "onder de knie"
MIN_REEKS = 5         # zoveel antwoorden in een sessie van vóór 1.6.0 tellen als een afgemaakte reeks (een korte leestekst)
MIN_UITDAGING = 10    # zoveel antwoorden in een uitdaging (ook Snelrekenen) maken ze "gedaan"
BALK = 3              # zoveel badges toont het hoofdmenu
BLOKKEN = 10
LAATSTE = "alle"       # de laatste badge: alle andere verdiend


@dataclass(frozen=True)
class Badge:
    id: str
    soort: str
    naam: str
    wat: str
    doel: int
    item: tuple = None      # (laag, sleutel) van de avatar
    ook: tuple = None       # nog een item erbij (de laars krijgt haar eigen kleur)

    @property
    def item_naam(self):
        return " + ".join(A.opties(laag)[sleutel] for laag, sleutel in self.items)

    @property
    def items(self):
        return [i for i in (self.item, self.ook) if i]


@dataclass(frozen=True)
class Stand:
    badge: Badge
    aantal: int
    dag: str = ""           # verdiend op die dag, "" = nog niet

    @property
    def deel(self):
        return min(self.aantal, self.badge.doel) / self.badge.doel


@lru_cache(maxsize=1)
def alle():
    d = json.loads(BESTAND.read_text(encoding="utf-8"))
    anderen = sum(b["id"] != LAATSTE for s in d["soorten"] for b in s["badges"])
    return tuple(Badge(b["id"], s["naam"], b["naam"], b["wat"], anderen if b["id"] == LAATSTE else b["doel"], tuple(b["item"]) if b.get("item") else None,
                       tuple(b["ook"]) if b.get("ook") else None)
                 for s in d["soorten"] for b in s["badges"])


# ---- tellen ----------------------------------------------------------------------------------

def _teller(opslag, kind_id, wat):
    waarde = opslag.algemeen(f"{TELLER}:{kind_id}:{wat}")
    if waarde is not None:
        return int(waarde)
    return opslag.volle_sessies(kind_id, MIN_REEKS) if wat == REEKSEN else 0


def tel(opslag, kind_id, wat):
    """Eén erbij. De reeksen van vóór 1.6.0 komen uit de sessies; daarin staat de reeks van nu ook al."""
    sleutel = f"{TELLER}:{kind_id}:{wat}"
    eerste = opslag.algemeen(sleutel) is None
    n = _teller(opslag, kind_id, wat)
    opslag.zet_algemeen(sleutel, str(max(1, n) if eerste else n + 1))


def reeks_af(opslag, kind_id, in_een_keer):
    """Een volle reeks is af (kern/lopend.py)."""
    tel(opslag, kind_id, REEKSEN)
    if not in_een_keer:
        tel(opslag, kind_id, WACHTTE)


def _dagen(opslag, kind_id, inst):
    """Dagen met een gehaald dagdoel. Zonder dagdoel (uit, of van vóór 1.4.0) telt een dag van 20 minuten oefenen."""
    klaar = opslag.punten_dagen(kind_id, regelmaat.DAG, "", klok.dag())
    sinds = inst.dagdoel_sinds if inst.dagdoel else ""
    tijd = opslag.oefentijd(kind_id, "", klok.dag(), regelmaat.MAX_MS)
    return len(klaar | {d for d, ms in tijd.items() if ms >= regelmaat.STANDAARD * 60000 and (not sinds or d < sinds)})


def _vakken(opslag, kind_id):
    n = {}
    for vaardigheid, (aantal, _) in opslag.telling_per_vaardigheid(kind_id, "").items():
        vak = vaardigheid.split(".")[0]
        n[vak] = n.get(vak, 0) + aantal
    return sum(n.get(v, 0) >= MIN_VAK for v in VAKKEN)


def _tellingen(opslag, kind_id, inst, domeinen):
    """{badge-id: hoe je telt}; pas geteld als het nodig is."""
    dagen = lru_cache(maxsize=1)(lambda: _dagen(opslag, kind_id, inst))
    return {
        "dagen10": dagen, "dagen50": dagen, "dagen100": dagen,
        "weken4": lambda: len(opslag.punten_dagen(kind_id, regelmaat.WEEK, "", klok.dag())),
        "reeksen10": lambda: _teller(opslag, kind_id, REEKSEN),
        "reeksen50": lambda: _teller(opslag, kind_id, REEKSEN),
        "wachtte": lambda: _teller(opslag, kind_id, WACHTTE),
        "rechtgezet": lambda: int(opslag.ooit_rechtgezet(kind_id)),
        "herhaal100": lambda: opslag.juist_in_modus(kind_id, "herhaalbak"),
        "beheerst": lambda: sum(d.aantal >= MIN_BEHEERST and d.beheerst for d in domeinen),
        "vakken": lambda: _vakken(opslag, kind_id),
        "uitdaging": lambda: _teller(opslag, kind_id, UITDAGING),
    }


def standen(opslag, kind_id, inst, domeinen):
    """[Stand] van alle badges, in de volgorde van de lijst. domeinen = kern/voor_jou.domeinen."""
    begin = f"{BADGE}:{kind_id}:"
    dagen = {s[len(begin):]: dag for s, dag in opslag.algemeen_met(begin)}
    hoe = _tellingen(opslag, kind_id, inst, domeinen)
    hoe[LAATSTE] = lambda: sum(b.id in dagen for b in alle() if b.id != LAATSTE)
    return [Stand(b, b.doel, dagen[b.id]) if b.id in dagen else Stand(b, hoe[b.id]()) for b in alle()]


def verdien(opslag, kind_id, inst, domeinen):
    """Bewaart wat nu gehaald is, met het item dat erbij hoort. Geeft de nieuwe badges. Een badge telt pas als ze bewaard is: lukt dat niet
    (een volle schijf), dan komt ze later, en niet telkens opnieuw."""
    alles = []
    while nieuw := [s.badge for s in standen(opslag, kind_id, inst, domeinen) if not s.dag and s.aantal >= s.badge.doel]:
        with opslag.samen():
            for b in nieuw:
                opslag.zet_algemeen(f"{BADGE}:{kind_id}:{b.id}", klok.iso())
                for item in b.items:
                    opslag.zet_bezit(kind_id, *item, 0, True)
        bewaard = [b for b in nieuw if opslag.algemeen(f"{BADGE}:{kind_id}:{b.id}")]
        if not bewaard:
            break
        alles += bewaard   # was dit de voorlaatste? dan komt de laatste er meteen bij
    return alles


# ---- wat het kind leest ----------------------------------------------------------------------

def melding(nieuw):
    """De regels voor nieuwe badges. Veel tegelijk (de eerste keer met 1.6.0): één regel."""
    if len(nieuw) > BALK:
        return [f"Met wat je al deed, heb je {len(nieuw)} badges verdiend! Druk op B om ze te zien."]
    return [f"Badge verdiend: {b.naam} ({b.wat})." + (f" In je kast: {b.item_naam}!" if b.item else "") for b in nieuw]


def gehaald(lijst):
    return [s for s in lijst if s.dag]


def volgende(lijst):
    """De badge die het dichtst bij is, of None als ze allemaal gehaald zijn. De laatste niet: die komt vanzelf, na een andere."""
    return max((s for s in lijst if not s.dag and s.badge.id != LAATSTE), key=lambda s: s.deel, default=None)


def meter(s, blokken=BLOKKEN):
    vol = int(s.deel * blokken)
    return "█" * vol + "░" * (blokken - vol)


def balk(lijst):
    """De trofeeënbalk in het hoofdmenu: [(tekst, rol)]."""
    klaar = sorted(gehaald(lijst), key=lambda s: s.dag, reverse=True)
    uit = [(f"BADGES {len(klaar)} van {len(lijst)}", "accent")] + [(f"✔ {s.badge.naam}", "goed") for s in klaar[:BALK]]
    if v := volgende(lijst):
        uit += [("", ""), ("De volgende:", "dim"), (v.badge.naam, ""), (f"{meter(v)} {v.aantal}/{v.badge.doel}", "info")]
    return uit


def scherm(lijst):
    """Het scherm Mijn badges: [(tekst, rol)]."""
    uit = [(f"Je hebt {len(gehaald(lijst))} van de {len(lijst)} badges. Een badge verlies je nooit.", "bold")]
    soort = None
    for s in lijst:
        b = s.badge
        if b.soort != soort:
            soort = b.soort
            uit += [("", ""), (soort, "accent")]
        links = f"{b.naam:<16}{b.wat:<40}"
        item = f"{'in je kast' if s.dag else 'je krijgt'}: {b.item_naam}" if b.item else ""
        if s.dag:
            uit.append((f"  ✔ {links}{klok.datum(s.dag):<21}{item}".rstrip(), "goed"))
        else:
            uit.append((f"  · {links}{meter(s)} {f'{s.aantal}/{b.doel}':<10}{item}".rstrip(), ""))
    return uit
