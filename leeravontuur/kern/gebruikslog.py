"""Het gebruikslog: blijft een kind het programma gebruiken, en welke onderwerpen opent het? (werk/afgewerkt/gebruikslog.md)

Een lokaal bestand in de datamap, `gebruikslog.jsonl`: één regel JSON per gebeurtenis, er komt alleen bij. Er gaat nooit
iets over het internet, en er staan geen namen, antwoorden of scores in: alleen het tijdstip, het willekeurige id van
het kind en het id van het onderwerp.

    start      het kind is gekozen           onderwerp  het kind opent een onderwerp (id uit het leerplan)
    bezig      er wordt getypt of geklikt    einde      het kind stopt gewoon

`bezig` komt hoogstens één keer per minuut: sluit het venster zomaar, dan is de duur toch bekend. De duur staat niet
in het bestand; `overzicht` rekent ze uit, en een stilte van meer dan PAUZE telt niet mee.

Schrijven mag nooit een fout geven: lukt het niet, dan merkt het kind niets.
"""

import json
import os
import shutil
from datetime import datetime, timedelta

from . import klok, paden

BESTAND = "gebruikslog.jsonl"
FORMAAT = 1
BEZIG = 60                      # seconden: zo vaak hoogstens een regel "bezig"
PAUZE = timedelta(minutes=5)    # een langere stilte telt niet mee in de duur
DAGEN = 30                      # zo ver kijkt het overzicht terug
START, ONDERWERP, IS_BEZIG, EINDE = "start", "onderwerp", "bezig", "einde"
SOORTEN = (START, ONDERWERP, IS_BEZIG, EINDE)


def pad():
    return paden.data_map() / BESTAND


class Log:
    """Het log van het kind dat nu bezig is. Zonder kind (of met een demokind) doet elke functie niets."""

    def __init__(self):
        self.kind = None
        self._laatst = None

    def begin(self, kind_id):
        """Een kind begint. Was er nog een ander bezig, dan eindigt dat eerst. None = niet loggen (een demokind)."""
        if self.kind == kind_id:
            return
        self.einde()
        self.kind = kind_id
        self._schrijf(START, v=FORMAAT)

    def onderwerp(self, id_):
        self._schrijf(ONDERWERP, id=str(id_))

    def bezig(self):
        """Bij elke toets of klik; schrijft hoogstens één regel per BEZIG seconden."""
        if self.kind is None:
            return
        try:
            if self._laatst is None or abs((klok.nu() - self._laatst).total_seconds()) >= BEZIG:
                self._schrijf(IS_BEZIG)
        except Exception:  # noqa: BLE001 (het log mag een oefening nooit storen)
            pass

    def einde(self):
        self._schrijf(EINDE)
        self.kind = self._laatst = None

    def _schrijf(self, wat, **meer):
        if self.kind is None:
            return False
        try:
            nu = self._laatst = klok.nu()  # ook als het schrijven mislukt: niet bij elke toets opnieuw proberen
            regel = json.dumps({"tijd": klok.iso(nu), "kind": self.kind, "wat": wat, **meer}, ensure_ascii=False)
            p = pad()
            p.parent.mkdir(parents=True, exist_ok=True)
            with p.open("ab+") as f:
                f.write((_nieuwe_regel(f) + regel + "\n").encode("utf-8"))
            return True
        except Exception:  # noqa: BLE001 (een volle schijf, geen rechten …: het kind merkt niets)
            return False


def _nieuwe_regel(f):
    """"\\n" als de laatste regel halverwege afbrak (bv. een stroompanne), anders ""."""
    if f.seek(0, os.SEEK_END) == 0:
        return ""
    f.seek(-1, os.SEEK_END)
    return "" if f.read(1) == b"\n" else "\n"


# ---- lezen ------------------------------------------------------------------------------

def lees():
    """Alle geldige gebeurtenissen, in de volgorde van het bestand. Een afgebroken of vreemde regel wordt overgeslagen."""
    try:
        regels = pad().read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []
    return [g for g in map(_gebeurtenis, regels) if g]


def _gebeurtenis(regel):
    try:
        d = json.loads(regel)
        if d["wat"] not in SOORTEN or not isinstance(d["kind"], str):
            return None
        tijd = datetime.fromisoformat(d["tijd"])
        if tijd.tzinfo is None or (d["wat"] == ONDERWERP and not isinstance(d["id"], str)):
            return None
        return {**d, "tijd": tijd}
    except (ValueError, KeyError, TypeError):
        return None


def sessies(kind_id):
    """[{"start", "duur" (timedelta), "onderwerpen" [id]}] van dit kind, oudste eerst."""
    uit, vorige = [], None
    for g in (g for g in lees() if g["kind"] == kind_id):
        if g["wat"] == START or vorige is None:
            uit.append({"start": g["tijd"], "duur": timedelta(0), "onderwerpen": []})
        elif timedelta(0) < g["tijd"] - vorige <= PAUZE:
            uit[-1]["duur"] += g["tijd"] - vorige
        if g["wat"] == ONDERWERP:
            uit[-1]["onderwerpen"].append(g["id"])
        vorige = None if g["wat"] == EINDE else g["tijd"]
    return uit


def overzicht(kind_id, dagen=DAGEN):
    """{"dagen", "keer", "duur", "eerst", "laatst", "onderwerpen" [(id, aantal)]} van de laatste `dagen` dagen, of None
    als dit kind nog niet in het log staat. "eerst" is de eerste keer ooit."""
    alle = sessies(kind_id)
    if not alle:
        return None
    vanaf = klok.nu().date() - timedelta(days=dagen - 1)
    recent = [s for s in alle if s["start"].date() >= vanaf]
    tel = {}
    for s in recent:
        for o in s["onderwerpen"]:
            tel[o] = tel.get(o, 0) + 1
    return {"dagen": len({s["start"].date() for s in recent}), "keer": len(recent),
            "duur": sum((s["duur"] for s in recent), timedelta(0)),
            "eerst": alle[0]["start"].date(), "laatst": alle[-1]["start"].date(),
            "onderwerpen": sorted(tel.items(), key=lambda p: -p[1])}


def duur_tekst(duur):
    minuten = int(duur.total_seconds() // 60)
    if minuten < 1:
        return "minder dan 1 minuut"
    uren, rest = divmod(minuten, 60)
    return (f"{uren} u {rest} min" if rest else f"{uren} u") if uren else f"{minuten} min"


def regels(kind_id, naam, naam_van=str, dagen=DAGEN):
    """Het scherm Gebruik voor ouder/leraar: [(tekst, rol)]. naam_van(id) = de naam van een onderwerp."""
    o = overzicht(kind_id, dagen)
    uit = [(f"GEBRUIK VAN {naam.upper()} (laatste {dagen} dagen)", "accent"), ("", "")]
    if o is None:
        uit.append((f"{naam} staat nog niet in het log. Het begint zodra {naam} het programma gebruikt.", ""))
    else:
        uit += [(f"  Dagen:         {o['dagen']}", ""), (f"  Keer gestart:  {o['keer']}", ""),
                (f"  Samen:         {duur_tekst(o['duur'])}", ""),
                (f"  Eerste keer:   {datum(o['eerst'])}", ""), (f"  Laatste keer:  {datum(o['laatst'])}", ""),
                ("", ""), ("GEOPENDE ONDERWERPEN", "accent"), ("", "")]
        uit += [(f"  {n:>3} ×  {naam_van(id_)}", "") for id_, n in o["onderwerpen"]] or [("  Nog geen.", "dim")]
    return uit + [("", ""), ("Een stilte van meer dan 5 minuten telt niet mee in de tijd.", "dim"),
                  ("Dit staat alleen op deze computer; er wordt niets verstuurd.", "dim")]


def datum(d):
    return f"{d.day}/{d.month}/{d.year}"


# ---- een kopie bewaren, en wissen --------------------------------------------------------

def bewaar_kopie(map_):
    """Een kopie van het hele log (alle kinderen, zonder namen) om zelf te mailen. Het pad, of None als het niet lukte."""
    try:
        map_.mkdir(parents=True, exist_ok=True)
        doel = map_ / f"gebruikslog-{klok.iso()[:16].replace(':', '').replace('T', '-')}.jsonl"
        shutil.copyfile(pad(), doel)
        return doel
    except OSError:
        return None


def wis(kind_id):
    """Alle regels van dit kind weg (bij "Alles van dit kind wissen"). False als het niet lukte."""
    p = pad()
    try:
        if not p.exists():
            return True
        # regel per regel, zodat een regel die we niet kennen (een nieuwere versie) blijft staan
        blijft = [r for r in p.read_text(encoding="utf-8", errors="replace").splitlines() if kind_id not in r]
        tijdelijk = p.with_name(BESTAND + ".nieuw")
        tijdelijk.write_text("".join(r + "\n" for r in blijft), encoding="utf-8", newline="\n")
        os.replace(tijdelijk, p)
        return True
    except OSError:
        return False
