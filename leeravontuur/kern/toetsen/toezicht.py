"""Toezicht op een toets: de tijd, de redenen, en wat er dicht is zolang een toets onderbroken is.

De toetstijd staat stil tijdens een pauze of een onderbreking. Ze loopt met de monotone klok van de computer: het uur
verzetten geeft geen extra tijd. Elke HARTSLAG seconden wordt bewaard dat het kind nog bezig is (afname.leeft); viel het
programma stil, dan is dat het laatste teken van leven."""

import json
import math
import time
from datetime import datetime, timedelta

from .. import klok
from . import afname as AF

ANDERE = "andere"
REDENEN = ("klas voorbereiden", "te laat", "ziek geweest", "technisch probleem", ANDERE)
REDENEN_PAUZE = ("toilet", "even rust", ANDERE)
KLOK_VOOR = timedelta(days=1)   # ligt het laatste teken van leven verder dan dit in de toekomst, dan liep de klok voor: het telt niet
OPEN_NA = timedelta(days=7)     # zo lang na het laatste teken van leven blijven Leerstof en de onderwerpen dicht
MELDING_BIJ = 5                 # minuten: één rustige melding
SLIEP = 30                      # seconden zonder dat het programma liep: de computer sliep, dat telt niet als toetstijd


class Toetsklok:
    """De wekker van een toets (terminal/scherm.met_wekker): de tijd die het kind al gebruikte, en de limiet."""

    def __init__(self, afname):
        self.afname, self.sinds = afname, time.monotonic()

    def tik(self):
        nu = time.monotonic()
        voorbij, self.sinds = nu - self.sinds, nu
        if voorbij > SLIEP:
            self.afname.sliep(voorbij)
        else:
            self.afname.leeft(voorbij)

    @property
    def over(self):
        """Hoeveel seconden er nog zijn, of None zonder limiet."""
        return None if self.afname.limiet is None else max(0, self.afname.limiet * 60 - self.afname.gebruikt)

    @property
    def op(self):
        return self.over is not None and self.over <= 0

    @property
    def bijna_om(self):
        """De ene melding: één minuut lang, als er nog 5 minuten zijn. Bij een korte toets niet meteen in het begin."""
        return (self.over is not None and self.afname.limiet > 2 * MELDING_BIJ
                and (MELDING_BIJ - 1) * 60 < self.over <= MELDING_BIJ * 60)

    def tekst(self):
        """Voor de titelbalk, in hele minuten ("" zonder limiet, of als het kind de tijd verbergt)."""
        return "" if self.over is None or not self.afname.toon_tijd else f"nog {math.ceil(self.over / 60)} min"

    def sla_over(self, seconden):
        self.sinds += seconden

    def bewaar(self):
        self.afname.leeft(0, meteen=True)


# ---- zolang een toets niet af is ------------------------------------------------------------------------------

def onderbroken(opslag, kind_id, nu=None):
    """[(vaardigheid, menu-id)] van elke toets die dit kind begon en die nog niet af is: die onderwerpen en Leerstof zijn dicht in
    het gewone programma. Na OPEN_NA gaan ze vanzelf open; de toets blijft onderbroken."""
    uit = []
    for _, tekst in opslag.algemeen_met(f"{AF.AFNAME}:{kind_id}:"):
        try:
            d = json.loads(tekst)
            if d["staat"] == AF.BEZIG and -KLOK_VOOR < (nu or klok.nu()) - datetime.fromisoformat(d["leven"]) < OPEN_NA:
                uit += [tuple(o) for o in d["onderwerpen"]]
        except (ValueError, KeyError, TypeError):   # vreemde gegevens houden niets dicht
            continue
    return uit
