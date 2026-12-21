"""Opmerkingen van het kind of van ouder/leraar: met F12 overal, en via "Zeg het ons".

Sinds 1.0.2 staat een opmerking in de opslag (tabel `opmerkingen`) met haar **context**: waar het kind was, wat er
op het scherm stond, en (in een oefening) het onderwerp, de vraag, het antwoord en het klad. Zo is een melding later
te koppelen aan een oefening. Er wordt niets vanzelf verstuurd: ouder/leraar beslist (werk/verkoopklaar.md).
De oude opmerkingen in `feedback.txt` blijven leesbaar. Bewaren mag nooit crashen.
"""

import platform

from .. import VERSIE
from . import klok, paden

MAX_REGELS = 40      # zoveel regels van het scherm gaan mee
MAX_BREEDTE = 120    # en zo breed
MAX_TEKST = 500      # zo lang mag een opmerking zijn

BESTAND = "feedback.txt"


def pad():
    return paden.data_map() / BESTAND


def bewaar(naam, tekst, waar=""):
    """Bewaart één opmerking. Geeft True als het gelukt is."""
    tekst = " ".join((tekst or "").split())
    if not tekst:
        return False
    try:
        p = pad()
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a", encoding="utf-8") as f:
            f.write(f"{klok.iso()}\t{naam or '?'}\t{waar}\t{VERSIE}\t{tekst}\n")
        return True
    except OSError:
        return False


def lees():
    """Alle opmerkingen, nieuwste eerst: [{tijdstip, naam, waar, versie, tekst}]."""
    try:
        regels = pad().read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []
    uit = []
    for regel in regels:
        delen = regel.split("\t")
        if len(delen) == 5:
            uit.append(dict(zip(("tijdstip", "naam", "waar", "versie", "tekst"), delen)))
    return uit[::-1]


def context(waar=(), scherm=(), extra=None, venster=None):
    """De context van een opmerking: waar (het kruimelpad), wat er op het scherm stond (zonder lege regels aan het
    einde), de versie en het systeem, en wat het scherm zelf meegaf (extra: bv. onderwerp, niveau, vraag, klad)."""
    regels = [str(r)[:MAX_BREEDTE].rstrip() for r in list(scherm)[:MAX_REGELS]]
    while regels and not regels[-1]:
        regels.pop()
    uit = {"waar": " › ".join(str(w) for w in waar if w), "scherm": regels, "versie": VERSIE,
           "systeem": f"{platform.system()} {platform.release()}".strip(),
           "python": platform.python_version()}
    if venster:
        uit["venster"] = f"{venster[1]}×{venster[0]}"
    for k, v in (extra or {}).items():
        if v not in (None, "", [], {}):
            uit[k] = v
    return uit


def bewaar_melding(opslag, tekst, context_, kind_id=None, naam="", bron="kind"):
    """Een opmerking met context in de opslag. Geeft True als het gelukt is; een fout geeft False, nooit een crash."""
    tekst = " ".join((tekst or "").split())[:MAX_TEKST]
    if not tekst or opslag is None:
        return False
    try:
        opslag.opmerking_toevoegen(kind_id, naam or "?", bron, tekst, context_ or {}, VERSIE)
        return True
    except Exception:  # noqa: BLE001 (een melding mag het programma nooit doen stoppen)
        return False


def alle(opslag):
    """Alle opmerkingen, nieuwste eerst: die uit de opslag (met context) en de oude uit feedback.txt."""
    uit = []
    try:
        uit = opslag.opmerkingen() if opslag is not None else []
    except Exception:  # noqa: BLE001
        uit = []
    oud = [{"id": None, "tijdstip": r["tijdstip"], "naam": r["naam"], "bron": "kind", "tekst": r["tekst"],
            "context": {"waar": r["waar"], "versie": r["versie"]}, "versie": r["versie"], "status": "nieuw",
            "notitie": ""} for r in lees()]
    return sorted(uit + oud, key=lambda r: r["tijdstip"], reverse=True)
