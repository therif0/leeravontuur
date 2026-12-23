"""Hoelang het kind per dag in de winkel en de kast mag blijven (1.23.2, een idee van het testkind). Zonder curses.

- De tijd van de winkel en de kast telt samen, per dag. Bewaard in `algemeen` ("winkeltijd:<kind>:dag" = "JJJJ-MM-DD <seconden>").
- Wat niet telt (een aankoop, het berichtvak van F12), slaat de terminal over met `sla_over`.
- Wat het kind heeft of spaart, verandert nooit door de tijd.
"""

import math
import time

from . import klok

KEUZES = (0, 3, 5, 10, 15)   # minuten per dag (0 = geen grens)
STANDAARD = 5
GESLOTEN = ["Je tijd in de winkel en de kast is op.", "Morgen gaan ze weer open. Je punten blijven staan."]


def keuze_tekst(minuten):
    return f"{minuten} minuten per dag" if minuten else "geen grens"


def _sleutel(kind_id):
    return f"winkeltijd:{kind_id}:dag"


def gebruikt(opslag, kind_id):
    """Hoeveel seconden het kind vandaag al in de winkel en de kast was."""
    dag, _, seconden = (opslag.algemeen(_sleutel(kind_id)) or "").partition(" ")
    return int(seconden) if dag == klok.dag() and seconden.isdecimal() else 0


def is_op(opslag, kind_id, inst):
    return bool(inst.winkeltijd) and gebruikt(opslag, kind_id) >= inst.winkeltijd * 60


class Winkeltijd:
    """De tijd van één bezoek; `loopt` telt mee zolang het bezoek duurt."""

    def __init__(self, opslag, kind_id, minuten, loopt=time.monotonic):
        self.opslag, self.kind_id, self.grens = opslag, kind_id, minuten * 60
        self.al, self.loopt, self.begin = gebruikt(opslag, kind_id), loopt, loopt()

    @property
    def over(self):
        """Hoeveel seconden er nog zijn."""
        return max(0, self.grens - self.al - (self.loopt() - self.begin))

    @property
    def op(self):
        return self.over <= 0

    def tik(self):
        """De tijd loopt vanzelf (`over`); bewaren gebeurt per minuut."""

    def sla_over(self, seconden):
        self.begin += seconden

    def bewaar(self):
        self.opslag.zet_algemeen(_sleutel(self.kind_id), f"{klok.dag()} {math.ceil(self.grens - self.over)}")

    def tekst(self):
        """Voor de titelbalk; de laatste minuut zegt dat het kind moet kiezen."""
        nog = math.ceil(self.over / 60)
        return "nog 1 minuut: maak je keuze" if nog <= 1 else f"nog {nog} min"
