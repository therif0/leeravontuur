"""Kijkt elk woord van de inhoud na met een woordenboek, zodat een fout woord (leerlinkje) nooit in een oefening komt.

    python3 tools/woordcontrole.py --nl <woordenboek> --fr <woordenboek>            toont de onbekende woorden
    python3 tools/woordcontrole.py --nl … --fr … --goed <bestand.json> <woord>…    keurt woorden van één bestand goed

Nodig: hunspell, en een woordenboek per taal (`npm install dictionary-nl dictionary-fr`; geef het pad op zonder .dic, dus
…/dictionary-nl/index). Een onbekend woord is niet altijd fout (een naam, een afkorting): lees het, verbeter het of keur het goed.

De uitkomst staat in `woordcontrole.json`: per bestand een vingerafdruk van de woorden en de goedgekeurde woorden. Verandert de
inhoud, dan klopt de vingerafdruk niet meer en wordt `tests/test_woordcontrole.py` rood tot dit script opnieuw gedraaid is.
De test zelf heeft geen woordenboek nodig.
"""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

INHOUD = Path(__file__).resolve().parent.parent / "leeravontuur" / "inhoud"
UITKOMST = Path(__file__).resolve().with_suffix(".json")
NIET = ("leerlijnen",)  # alleen instellingen en ids
# geen tekst voor het kind (ids, bronnen in het Engels), of met opzet fout geschreven
ALLEEN = {"avatar/onderdelen.json": {"naam"}}  # de rest zijn pixels en kleuren
OVERSLAAN = {"id", "bron_feiten", "extra", "afleiders", "fout", "fouten"}
WOORD = re.compile(r"[^\W\d_]+(?:['’-][^\W\d_]+)*")
NEP = "xqzxqz"  # moet hunspell altijd melden: zo weten we dat het echt nakeek
GAT = re.compile(r"\[([^][|]*)\|[^][]*\]")  # prett[ig|ug]: het eerste is juist
CODE = re.compile(r"\w*_\w*|[a-z]+\d+|\{[^}]*\}")  # sommen_1, ts01, {naam}


def bestanden():
    """De inhoud met woorden: {naam vanaf inhoud/: pad}."""
    namen = {p.relative_to(INHOUD).as_posix(): p for p in sorted(INHOUD.rglob("*.json"))}
    return {n: p for n, p in namen.items() if not n.startswith(NIET)}


def woorden(pad):
    """{woord: de tekst waarin het voor het eerst staat}."""
    gevonden = {}
    alleen = ALLEEN.get(pad.relative_to(INHOUD).as_posix())

    def loop(x, telt=not alleen):
        if isinstance(x, dict):
            for sleutel, waarde in x.items():
                if sleutel not in OVERSLAAN and not sleutel.startswith("_"):
                    loop(waarde, not alleen or sleutel in alleen)
        elif isinstance(x, list):
            for y in x:
                loop(y, telt)
        elif isinstance(x, str) and telt:
            for w in WOORD.findall(CODE.sub(" ", GAT.sub(r"\1", x))):
                gevonden.setdefault(w, x)

    data = json.loads(pad.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data.pop("uitleg", None)  # bovenaan een bestand: uitleg voor wie aan de code werkt
    loop(data)
    return gevonden


def vingerafdruk(gevonden):
    return hashlib.sha256("\n".join(sorted(gevonden)).encode()).hexdigest()[:16]


def onbekend(woorden, woordenboeken):
    """De woorden die in geen enkel woordenboek staan."""
    uit = subprocess.run(["hunspell", "-d", ",".join(woordenboeken), "-i", "utf-8", "-l"], text=True, encoding="utf-8",
                         input="".join(f"{w}\n" for w in [*sorted(woorden), NEP]), capture_output=True, check=True).stdout.split()
    if NEP not in uit or not set(uit) <= {*woorden, NEP}:
        raise SystemExit("hunspell gaf een vreemd antwoord: klopt het pad van het woordenboek?")
    return set(uit) - {NEP}


def main(args=None):
    p = argparse.ArgumentParser(description="Kijkt elk woord van de inhoud na met een woordenboek.")
    p.add_argument("--nl", required=True)
    p.add_argument("--fr", required=True)
    p.add_argument("--goed", nargs="+", metavar=("BESTAND", "WOORD"), help="keur woorden van dit bestand goed")
    a = p.parse_args(args)
    vorige = json.loads(UITKOMST.read_text(encoding="utf-8")) if UITKOMST.exists() else {}
    inhoud = {naam: woorden(pad) for naam, pad in bestanden().items()}
    # een Frans bestand heeft ook Nederlandse zinnen: daar mag een woord in een van de twee staan
    vreemd_nl, vreemd_fr = (onbekend({w for naam, g in inhoud.items() if naam.startswith("frans/") == frans for w in g}, boeken)
                            for frans, boeken in ((False, [a.nl]), (True, [a.nl, a.fr])))
    nieuw, fouten = {}, 0
    for naam, gevonden in inhoud.items():
        goed = set(vorige.get(naam, {}).get("goed", ()))
        if a.goed and a.goed[0] == naam:
            goed |= set(a.goed[1:])
        vreemd = set(gevonden) & (vreemd_fr if naam.startswith("frans/") else vreemd_nl)
        slecht = [w for w in gevonden if w in vreemd and w not in goed]
        for w in slecht:
            print(f"{naam}: {w}  ({gevonden[w][:90]})")
        fouten += len(slecht)
        # een bestand met een onbekend woord krijgt geen vingerafdruk: de test blijft dan rood
        nieuw[naam] = {"vingerafdruk": "" if slecht else vingerafdruk(gevonden), "goed": sorted(goed & vreemd)}
    UITKOMST.write_text(json.dumps(nieuw, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{fouten} onbekende woorden." if fouten else "Alle woorden zijn nagekeken.")
    return 1 if fouten else 0


if __name__ == "__main__":
    sys.exit(main())
