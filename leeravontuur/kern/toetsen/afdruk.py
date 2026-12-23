"""De vingerafdruk van een vraag: wat het kind ziet en wat juist is, en niet wat alleen het programma nodig heeft.
Anders zou een kleine verandering in de code een toets weigeren die precies hetzelfde bleef. Hier ook de letters
voor een ID."""

import hashlib
import json
import unicodedata

from ..bewaarvorm import MERK, pak
from ..frans import taalniveau

LETTERS = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"  # zonder O, 0, I en 1


def _leeg(x):
    leeg_verpakt = isinstance(x, dict) and x.get(MERK) and x.get("v") == []
    return x is None or x is False or x in ("", [], {}) or bool(leeg_verpakt)


def _kaal(x):
    """Zonder lege velden: krijgt een vraag er in een nieuwe versie een leeg veld bij, dan blijft het dezelfde vraag."""
    if isinstance(x, list):
        return [_kaal(y) for y in x]
    if isinstance(x, dict):
        return {k: _kaal(w) for k, w in x.items() if not _leeg(w)}
    return x


def _zichtbaar(v):
    """Wat het kind ziet en wat juist is, zonder wat alleen het programma nodig heeft."""
    uit = {f: getattr(v, f) for f in ("vaardigheid", "invoer", "tekst", "eenheid", "nadruk", "model", "antwoord",
                                      "verwacht_tekst", "data")}
    if v.taal_fr:   # met F4 ziet het kind ook het Nederlands
        uit["nl"] = v.talen[taalniveau.NL]
    return uit


def van_vraag(v):
    """De vingerafdruk van één vraag."""
    return van_gegevens(_kaal(pak(_zichtbaar(v))))


def van_gegevens(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def letters(tekst, aantal):
    getal = int.from_bytes(hashlib.sha256(tekst.encode()).digest(), "big")
    uit = ""
    for _ in range(aantal):
        getal, rest = divmod(getal, len(LETTERS))
        uit += LETTERS[rest]
    return uit


def nette_titel(titel):
    """Dezelfde titel is dezelfde tekst, hoe hij ook getypt werd (é als één of als twee tekens, dubbele spaties)."""
    return " ".join(unicodedata.normalize("NFC", titel).split())
