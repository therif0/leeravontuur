"""Frans (F1–F9, vanaf 0.66; de kaart: werk/frans/README.md): de domeinen en onderwerpen in de volgorde van het menu.

Wat nog niet gebouwd is, staat er al als een domein zonder onderwerpen: in het menu in het grijs ("komt binnenkort").
Frans begint in het 5de leerjaar; de niveaus heten daarom "begin Frans", "5de leerjaar" … (kern/frans/woordenschat.py).
"""

from ...kern.frans import woordenschat as FW
from . import Domein, Onderwerp, Spiekbrief, Vak
from . import modi as M

WOORDENSCHAT = "Woordenschat"


def oefenaar(kern, domein):
    """Een onderwerp van de Oefenaar (reeks en vrij oefenen), met zijn spiekbrief (ook in Leerstof)."""
    modi = {"reeks": M.oefenaar(kern.id, "reeks", domein), "vrij": M.oefenaar(kern.id, "vrij", domein)}
    return Onderwerp(kern.id, kern.naam, modi, Spiekbrief(kern.naam, M.spiek_oefenaar(kern.id)), (kern.id,),
                     "lezen en schrijven, in een zin")


FRANS = Vak("frans", "Frans", (
    Domein("frans.woordenschat", WOORDENSCHAT, tuple(oefenaar(FW.WOORDEN[t], WOORDENSCHAT) for t in FW.THEMAS),
           "woorden per thema, met le en la"),
    Domein("frans.lidwoorden", "Lidwoorden en naamwoorden", (), "le, la, un, une, du; mannelijk en vrouwelijk"),
    Domein("frans.werkwoorden", "Werkwoorden", (), "être, avoir, -er, aller, faire; futur proche, passé composé"),
    Domein("frans.voornaamwoorden", "Voornaamwoorden", (), "je, moi, mon, ce, quel"),
    Domein("frans.zinnen", "Zinnen en vragen", (), "zinnen bouwen, vragen stellen, ne … pas"),
    Domein("frans.lezen", "Lezen en vertalen", (), "korte teksten, vertalen"),
    Domein("frans.cultuur", "Cultuur", (), "Frankrijk, België en de Franstalige wereld"),
    Domein("frans.uit_het_hoofd", "Van buiten leren", (), "een tekstje stap voor stap van buiten"),
), "woorden, werkwoorden, zinnen")
