#!/usr/bin/env python3
"""Licentiesleutels maken: alleen voor Solve It Now (de ontwikkelaar), op zijn eigen computer.

De geheime sleutel staat in een bestand BUITEN de repo (standaard ~/.leeravontuur/geheim.key). Ze komt nooit in de
repo, een chat of een pull request. Wie de geheime sleutel heeft, kan licenties maken.

    python3 tools/licentie_maken.py --nieuw
        maakt één keer een sleutelpaar en toont de publieke sleutel: die komt in leeravontuur/kern/herstel.py
        (PUBLIEKE_SLEUTEL, voor het ontgrendelen) en, als de licenties aangaan, in leeravontuur/kern/licentie.py.
        Een bestaand bestand wordt nooit overschreven.
    python3 tools/licentie_maken.py --klant "Basisschool De Linde" --tot 2027-08-31 [--van 2026-09-01]
                                    [--kinderen 25] [--editie volledig]
        maakt een licentiesleutel (tekst) om aan de klant te geven.
    python3 tools/licentie_maken.py --controleer "LA1-…"
        kijkt een sleutel na met de publieke sleutel bij je geheime sleutel.
    python3 tools/licentie_maken.py --ontgrendel "HV-…"
        maakt de ontgrendelcode (HO1-…) voor de vraagcode die een klant stuurt als het wachtwoord van ouder/leraar
        vergeten is (kern/herstel.py). Stuur de code alleen terug als je weet wie erom vraagt.
"""

import argparse
import os
import secrets
import sys
from datetime import date
from pathlib import Path

WORTEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WORTEL))

from leeravontuur import NAAM  # noqa: E402
from leeravontuur.kern import ed25519, herstel, licentie  # noqa: E402

STANDAARD = Path.home() / ".leeravontuur" / "geheim.key"


def in_repo(pad):
    try:
        pad.resolve().relative_to(WORTEL)
        return True
    except ValueError:
        return False


def lees_geheim(pad):
    try:
        geheim = bytes.fromhex(pad.read_text(encoding="ascii").strip())
    except (OSError, ValueError) as e:
        raise SystemExit(f"Kan de geheime sleutel niet lezen ({pad}): {e}")
    if len(geheim) != 32:
        raise SystemExit(f"{pad} bevat geen geldige geheime sleutel.")
    return geheim


def nieuw(pad):
    if in_repo(pad):
        raise SystemExit("De geheime sleutel mag niet in de repo staan. Kies een plek buiten de map van het programma.")
    if pad.exists():
        raise SystemExit(f"{pad} bestaat al: er wordt niets overschreven.")
    pad.parent.mkdir(parents=True, exist_ok=True)
    geheim = secrets.token_bytes(32)
    pad.write_text(geheim.hex() + "\n", encoding="ascii")
    try:
        os.chmod(pad, 0o600)
    except OSError:
        pass
    print(f"Geheime sleutel bewaard in {pad} (maak een reservekopie op een veilige plek).")
    print("Publieke sleutel (zet deze in leeravontuur/kern/herstel.py als PUBLIEKE_SLEUTEL, en pas als de licenties "
          "aangaan ook in leeravontuur/kern/licentie.py):")
    print(ed25519.publieke_sleutel(geheim).hex())


def main(argv=None):
    p = argparse.ArgumentParser(prog="licentie_maken.py", description=f"Licentiesleutels maken voor {NAAM}.")
    p.add_argument("--sleutel", type=Path, default=STANDAARD, help=f"de geheime sleutel (standaard {STANDAARD})")
    p.add_argument("--nieuw", action="store_true", help="een nieuw sleutelpaar maken")
    p.add_argument("--klant", help="voor wie de licentie is")
    p.add_argument("--van", default=None, help="eerste dag (JJJJ-MM-DD, standaard vandaag)")
    p.add_argument("--tot", help="laatste dag (JJJJ-MM-DD)")
    p.add_argument("--kinderen", type=int, default=0, help="hoogstens zoveel kinderen (0 = geen grens)")
    p.add_argument("--editie", default="volledig")
    p.add_argument("--controleer", metavar="SLEUTEL", help="een licentiesleutel nakijken")
    p.add_argument("--ontgrendel", metavar="VRAAGCODE", help="de ontgrendelcode maken voor een vraagcode (HV-…)")
    a = p.parse_args(argv)
    if a.sleutel and in_repo(a.sleutel):
        raise SystemExit("De geheime sleutel mag niet in de repo staan.")
    if a.nieuw:
        nieuw(a.sleutel)
        return 0
    geheim = lees_geheim(a.sleutel)
    publiek = ed25519.publieke_sleutel(geheim)
    if a.ontgrendel:
        code = herstel.maak_code(geheim, a.ontgrendel)
        if code is None:
            raise SystemExit("Dat is geen geldige vraagcode (HV-…). Kijk na of ze volledig overgenomen is.")
        print(code)
        return 0
    if a.controleer:
        lic = licentie.controleer(a.controleer, publiek=publiek)
        print(licentie.uitleg(lic), f"({lic.reden})")
        return 0 if lic.geldig else 1
    if not a.klant or not a.tot:
        p.error("geef --klant en --tot (of --nieuw, --controleer of --ontgrendel)")
    try:
        van = date.fromisoformat(a.van) if a.van else date.today()
        tot = date.fromisoformat(a.tot)
    except ValueError as e:
        p.error(f"datum: {e}")
    if tot < van:
        p.error("--tot ligt voor --van")
    gegevens = {"v": 1, "id": secrets.token_hex(4), "klant": a.klant, "editie": a.editie, "van": van.isoformat(),
                "tot": tot.isoformat(), "kinderen": a.kinderen}
    sleutel = licentie.maak_sleutel(geheim, gegevens)
    print(sleutel)
    print(f"({a.klant}, {van.isoformat()} tot {tot.isoformat()}, kinderen: {a.kinderen or 'geen grens'}, "
          f"id {gegevens['id']})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
