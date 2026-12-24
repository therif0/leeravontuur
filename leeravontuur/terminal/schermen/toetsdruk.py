"""Een toets op papier (kern/toetsen/papier.py): de toets, de verbetersleutel, of allebei."""

from ...kern.blad import BladFout
from ...kern.paden import documenten_map
from ...kern.toetsen import papier as PP
from ...kern.toetsen import publicatie as PB
from ...papier import openen, pagina
from . import toetsbouwer as TB
from .afdrukken import zoek_logo
from .toetsverslag import mag_bewaren

WAT = {pagina.TOETS: ("De toets", "voor de kinderen, zonder antwoorden"),
       pagina.SLEUTEL: ("De verbetersleutel", "alleen voor de leraar: de antwoorden, de punten en de stappen"),
       pagina.ALLEBEI: ("De toets en de sleutel", "in 1 bestand: kijk goed welke bladen je uitdeelt")}


def afdrukken(app, kr, p):
    kr, groot, k = [*kr, "Afdrukken"], False, 0
    while True:
        k = app.s.menu(kr, f"{PB.naam(p)}  ·  ID {p.id}", [*WAT.values(), ("Letters", "groot" if groot else "gewoon")], start=k,
                       koppen={0: "", len(WAT): ""}, info=["Dezelfde vragen, nummers en punten als op het scherm. Het opent in de browser (A4).",
                                                           *zoek_logo(app)[1]])
        if k is None:
            return p
        if k == len(WAT):
            groot = not groot
        else:
            maak(app, kr, p, list(WAT)[k], groot)


def maak(app, kr, p, wat, groot):
    if not mag_bewaren(app, kr):
        return
    logo, over_logo = zoek_logo(app)
    try:
        pad = openen.bewaar(documenten_map(), f"{wat}-{p.id}", pagina.toets(PP.maak(p), wat, groot, logo))
    except BladFout as e:
        return TB.zeg(app, kr, ["✘ Deze toets kan niet op papier.", "", str(e)])
    except OSError as e:
        return TB.zeg(app, kr, [f"✘ Bewaren lukte niet: {e.strerror or e}"])
    open_ = openen.toon(pad)
    TB.zeg(app, kr, [f"✔ {WAT[wat][0]}: {'je browser opent. Druk daar af met Ctrl+P, of bewaar als pdf.' if open_ else 'klaar. Open dit bestand in een browser:'}",
                     "", str(pad), "", *([] if wat == pagina.TOETS else ["! De verbetersleutel toont alle antwoorden. Wis het bestand als kinderen deze computer gebruiken.", ""]),
                     *(r for r in over_logo if r[0] == "!")])
