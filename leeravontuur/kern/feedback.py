"""Opmerkingen van het kind of van ouder/leraar: met F12 overal, en via "Zeg het ons".

Sinds 1.0.2 staat een opmerking in de opslag (tabel `opmerkingen`) met haar **context**: waar het kind was, wat er
op het scherm stond, en (in een oefening) het onderwerp, de vraag, het antwoord en het klad. Zo is een melding later
te koppelen aan een oefening. Er wordt niets vanzelf verstuurd: ouder/leraar beslist (werk/afgewerkt/verkoopklaar.md).
De oude opmerkingen in `feedback.txt` blijven leesbaar. Bewaren mag nooit crashen.
"""

import platform

from .. import VERSIE
from . import klok, paden

MAX_REGELS = 40      # zoveel regels van het scherm gaan mee
MAX_BREEDTE = 120    # en zo breed
MAX_TEKST = 500      # zo lang mag een opmerking zijn

# wat het kind kan melden (F12): (id, label, uitleg). De ids staan in de opslag: nooit hernoemen.
FOUT = "fout"
SOORTEN = [("leuk", "Leuk!", "dit vind ik goed"), ("moeilijk", "Te moeilijk", "ik snap het niet"),
           ("makkelijk", "Te makkelijk", "dit kan ik al"),
           (FOUT, "Er klopt iets niet", "de vraag of het antwoord is fout"),
           ("kan_niet", "Dit kan ik niet doen", "het lukt niet, of het scherm hapert"),
           ("anders", "Iets anders", "een idee of een vraag")]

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


def soort_label(soort):
    """Het label van een soort melding, of "" (een opmerking van vóór 1.2.0 heeft er geen)."""
    return next((naam for id_, naam, _ in SOORTEN if id_ == soort), "")


def bewaar_melding(opslag, tekst, context_, kind_id=None, naam="", bron="kind"):
    """Een opmerking met context in de opslag. Geeft True als het gelukt is; een fout geeft False, nooit een crash.
    Koos het kind een soort (context_["melding"]), dan mag de tekst leeg zijn."""
    tekst = " ".join((tekst or "").split())[:MAX_TEKST] or soort_label((context_ or {}).get("melding"))
    if not tekst or opslag is None:
        return False
    try:
        return opslag.opmerking_toevoegen(kind_id, naam or "?", bron, tekst, context_ or {}, VERSIE) is not None
    except Exception:  # noqa: BLE001 (een melding mag het programma nooit doen stoppen)
        return False


_OUD = "feedback_txt"  # in `algemeen`: "<tijdstip> <status>" van de laatste oude opmerking die afgehandeld is


def _oud_afgehandeld(opslag):
    """(tijdstip, status): de oude opmerkingen tot en met dan zijn verstuurd of opzijgezet."""
    try:
        tot, status = (opslag.algemeen(_OUD) or "").split(" ")
        return tot, status
    except Exception:  # noqa: BLE001 (nog niets afgehandeld, of geen opslag)
        return "", "nieuw"


def wis(naam):
    """De oude opmerkingen van dit kind uit feedback.txt (bij "Alles van dit kind wissen"). False als het niet lukte."""
    try:
        if not pad().exists():
            return True
        regels = pad().read_text(encoding="utf-8", errors="replace").splitlines()
        blijft = [r for r in regels if r.split("\t")[1:2] != [naam]]
        if blijft != regels:
            pad().write_text("".join(r + "\n" for r in blijft), encoding="utf-8")
        return True
    except OSError:
        return False


def alle(opslag):
    """Alle opmerkingen, nieuwste eerst: die uit de opslag (met context) en de oude uit feedback.txt."""
    uit = []
    try:
        uit = opslag.opmerkingen() if opslag is not None else []
    except Exception:  # noqa: BLE001
        uit = []
    tot, status = _oud_afgehandeld(opslag)
    oud = [{"id": None, "tijdstip": r["tijdstip"], "naam": r["naam"], "bron": "kind", "tekst": r["tekst"],
            "context": {"waar": r["waar"], "versie": r["versie"]}, "versie": r["versie"],
            "status": status if r["tijdstip"] <= tot else "nieuw",
            "notitie": ""} for r in lees()]
    return sorted(uit + oud, key=lambda r: r["tijdstip"], reverse=True)


# ---- versturen via ouder/leraar (werk/afgewerkt/verkoopklaar.md, deel B) ---------------------------------------------------
# Het adres staat niet in de openbare repo: het komt uit kern/_contact.py (git-ignored, ADRES = "..."), dat bij het
# bouwen van een uitgave gemaakt wordt. Zonder adres kan ouder/leraar de mail als bestand bewaren en zelf versturen.
try:
    from ._contact import ADRES  # noqa: F401
except ImportError:  # pragma: no cover - zonder bestand: geen adres
    ADRES = ""

MAX_MAILTO = 1800  # zo lang mag een mailto-link ongeveer zijn (anders openen sommige programma's ze niet)


def te_versturen(opmerkingen):
    """De opmerkingen die nog niet verstuurd of opzijgezet zijn (de oude uit feedback.txt tellen mee)."""
    return [m for m in opmerkingen if m.get("status", "nieuw") == "nieuw"]


def mail(opmerkingen, kind_naam=""):
    """(onderwerp, tekst) voor één mail met deze opmerkingen en hun context."""
    onderwerp = f"Leeravontuur {VERSIE}: {len(opmerkingen)} opmerking" + ("en" if len(opmerkingen) != 1 else "")
    delen = [f"Opmerkingen uit Leeravontuur {VERSIE}, doorgestuurd door ouder/leraar.", ""]
    for i, m in enumerate(opmerkingen, 1):
        c = m.get("context") or {}
        delen.append(f"--- {i}. {m.get('tijdstip', '')[:16].replace('T', ' ')} · {m.get('naam', '')}")
        soort = soort_label(c.get("melding"))
        delen.append(m.get("tekst", ""))
        if soort and soort != m.get("tekst"):
            delen.append(f"Soort: {soort}")
        for sleutel, label in (("waar", "Waar"), ("onderwerp", "Onderwerp"), ("vraag", "Vraag"),
                               ("juist", "Juist antwoord"), ("niveau", "Niveau"), ("versie", "Versie"),
                               ("systeem", "Systeem"), ("venster", "Venster")):
            if c.get(sleutel) not in (None, ""):
                delen.append(f"{label}: {c[sleutel]}")
        if m.get("notitie"):
            delen.append(f"Notitie van ouder/leraar: {m['notitie']}")
        if c.get("stappen"):
            delen += ["Zo rekent het programma:", *("  " + r for r in c["stappen"])]
        if c.get("scherm"):
            delen += ["Scherm:", *("  " + r for r in c["scherm"])]
        delen.append("")
    return onderwerp, "\n".join(delen)


def mailto(adres, onderwerp, tekst, maximum=MAX_MAILTO):
    """Een mailto-link; een te lange tekst wordt ingekort met een verwijzing naar het bestand. Geeft (link, ingekort)."""
    from urllib.parse import quote
    ingekort = False
    body = tekst
    while len(quote(body)) > maximum and len(body) > 200:
        body, ingekort = body[: int(len(body) * 0.8)], True
    if ingekort:
        body += "\n\n(… ingekort; het volledige bericht staat in het bestand dat Leeravontuur bewaarde)"
    return f"mailto:{quote(adres)}?subject={quote(onderwerp)}&body={quote(body)}", ingekort


def bewaar_bestand(map_, onderwerp, tekst):
    """De mail als tekstbestand (om zelf te versturen). Geeft het pad, of None als het niet lukte."""
    try:
        map_.mkdir(parents=True, exist_ok=True)
        pad = map_ / f"opmerkingen-{klok.iso()[:16].replace(':', '').replace('T', '-')}.txt"
        pad.write_text(f"{onderwerp}\n\n{tekst}", encoding="utf-8")
        return pad
    except OSError:
        return None


def markeer(opslag, opmerkingen, status):
    """Zet de status van deze opmerkingen. De oude uit feedback.txt hebben geen id: daar onthoudt de opslag tot waar ze
    afgehandeld zijn (ouder/leraar handelt ze altijd allemaal samen af)."""
    oud = [m["tijdstip"] for m in opmerkingen if not m.get("id")]
    if oud:
        opslag.zet_algemeen(_OUD, f"{max(oud)} {status}")
    for m in opmerkingen:
        if m.get("id"):
            try:
                opslag.zet_opmerking(m["id"], status=status)
            except Exception:  # noqa: BLE001
                pass
