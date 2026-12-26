"""Wat er in het startvenster te kiezen valt, wat er gekozen is (zevenmijl.ini), en de argumenten die daaruit volgen. Voor Linux; Windows doet
hetzelfde in C# (startvenster/Zevenmijl.cs). Allebei lezen ze inhoud/startvenster.json, en bewaren ze hetzelfde soort ini."""

import json
import os
from pathlib import Path

from . import klok
from .opslag import BESTAND
from .paden import data_map

INHOUD = Path(__file__).resolve().parents[1] / "inhoud"
SYSTEEM = "linux"
GROOT, KLEIN = "120x40", "120x30"
GROOT_VANAF = (1180, 840)     # zo breed en hoog moet het scherm zijn (zonder schaling), zoals in C#


class Start:
    def __init__(self, ini=None):
        gegevens = json.loads((INHOUD / "startvenster.json").read_text(encoding="utf-8"))
        self.momenten = gegevens["momenten"]
        self.adres_voorwaarden = gegevens["adres_voorwaarden"]
        self.instellingen = [i for i in gegevens["instellingen"] if i.get("systeem", SYSTEEM) == SYSTEEM]
        self.teksten = {**gegevens["teksten"], **gegevens["teksten_linux"]}
        self.ini = ini or data_map() / "zevenmijl.ini"
        self.standaard()
        self._lees()

    def standaard(self):
        self.gekozen = {i["id"]: i["keuzes"][0] for i in self.instellingen}

    def beeld(self):
        """(het beeld bovenaan, de kleur van de lucht) voor dit moment van de dag."""
        nu = [m for m in self.momenten if m["vanaf"] <= klok.nu().hour][-1]
        return INHOUD / "startvenster" / f"{nu['beeld']}.png", nu["lucht"]

    def kies(self, id_, keuze):
        self.gekozen[id_] = keuze
        self.bewaar()

    def _lees(self):
        """Een onbekende of foute regel telt niet: dan blijft de standaard."""
        try:
            regels = self.ini.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError):
            return
        keuzes = {i["id"]: {k["id"]: k for k in i["keuzes"]} for i in self.instellingen}
        for regel in regels:
            id_, _, waarde = (d.strip() for d in regel.partition("="))
            if waarde in keuzes.get(id_, {}):
                self.gekozen[id_] = keuzes[id_][waarde]

    def bewaar(self):
        try:
            self.ini.parent.mkdir(parents=True, exist_ok=True)
            self.ini.write_text("\n".join(["[start]", *(f"{i} = {k['id']}" for i, k in self.gekozen.items())]) + "\n", encoding="utf-8")
        except OSError:
            pass          # starten gaat voor

    def maat(self, scherm=None):
        """De maat van het venster: gekozen, of de grootste die op het scherm (breed, hoog) past."""
        id_ = self.gekozen["venster"]["id"]
        if id_ != "automatisch":
            return id_
        return GROOT if scherm and all(s >= g for s, g in zip(scherm, GROOT_VANAF)) else KLEIN

    def argumenten(self, maat, extra=()):
        return [a for i, k in self.gekozen.items() if i != "venster" for a in k["argumenten"]] + ["--venster", maat, *extra]


def accounts():
    """[(naam, map)]: de gegevens van elke gebruiker van deze computer. Een beheerder is soms een andere dan die van het gezin."""
    import pwd
    uit = {data_map(): ""}
    for p in pwd.getpwall():
        uit[Path(p.pw_dir) / ".local" / "share" / "leeravontuur"] = p.pw_gecos.split(",")[0] or p.pw_name
    return [(naam or os.environ.get("SUDO_USER") or str(map_), map_) for map_, naam in uit.items() if (map_ / BESTAND).is_file()]
