"""Een datum kiezen (werk/afgewerkt/datum-invoer.md, #105): bovenaan het vak met het patroon ../../...., eronder de kalender van
een maand. Typen, pijltjes, PgUp/PgDn en een klik op een dag doen hetzelfde als in de kern (kern/datumveld.py)."""

import curses

from ...kern import datumveld as DV
from ..scherm import BACKSPACE, ENTER, ENTER_TOETS, ESC, teken_van

X, VELD_Y, KAL_Y = 4, 2, 4  # de vraag en het vak (rij 2), de kalender vanaf rij 4
KAL_X = X + 5               # de kalender iets ingesprongen; de haakjes van de gekozen dag staan in de tussenruimte
PIJLEN = {curses.KEY_LEFT: -1, curses.KEY_RIGHT: 1, curses.KEY_UP: -7, curses.KEY_DOWN: 7}


def kies_datum(s, kruimel, vraag, vandaag, begin=None, geoefend=None):
    """Geeft de gekozen datum, of None bij Esc. geoefend(jaar, maand) = de dagen waarop geoefend werd (gekleurd)."""
    veld = DV.DatumVeld(vandaag, begin)
    knoppen = [("Enter", "ok", ENTER_TOETS), ("PgUp", "vorige maand", curses.KEY_PPAGE),
               ("PgDn", "volgende maand", curses.KEY_NPAGE), ("Esc", "terug", ESC)]
    fout = None
    while True:
        if s.te_klein():
            continue
        s.nieuw(kruimel, knoppen)
        teken(s, veld, vraag, fout, geoefend)
        k = s.toets()
        fout = None
        if k == ESC:
            s.cursor(False)
            return None
        if k in ENTER:
            fout = veld.fout()
            if fout is None:
                s.cursor(False)
                return veld.datum()
        elif k in BACKSPACE:
            veld.terug()
        elif k in PIJLEN:
            veld.schuif(PIJLEN[k])
        elif k == curses.KEY_PPAGE:
            veld.blader(-1)
        elif k == curses.KEY_NPAGE:
            veld.blader(1)
        elif isinstance(k, tuple) and k[0] == "dag":
            veld.kies_dag(k[1])
        else:
            veld.typ(teken_van(k))


def teken(s, veld, vraag, fout, geoefend):
    s.put(VELD_Y, X, vraag, "bold")
    vx = X + len(vraag) + 3
    s.tekstvak(VELD_Y, vx, veld.tekst(), len(DV.PATROON), "veld")
    jaar, maand = veld.maand
    s.put(KAL_Y, KAL_X, veld.kop(), "accent")
    s.put(KAL_Y + 1, KAL_X, DV.DAGEN_KOP, "dim")
    gekleurd = set(geoefend(jaar, maand)) if geoefend else set()
    gekozen = veld.gekozen
    for dag, (week, kol) in DV.kalender_plekken(jaar, maand).items():
        y, x = KAL_Y + 2 + week, KAL_X + kol
        d = (jaar, maand, dag)
        rol = "goedvak" if dag in gekleurd else "accent" if d == veld.vandaag.timetuple()[:3] else ""
        s.put(y, x, f"{dag:2d}", rol)
        if gekozen is not None and d == (gekozen.year, gekozen.month, gekozen.day):
            s.put(y, x - 1, "[", "bold")
            s.put(y, x + 2, "]", "bold")
        s.zones.voeg(y, x, 1, 2, ("dag", dag))
    y = KAL_Y + 9
    s.put(y, X, DV.UITLEG, "dim")
    if geoefend:
        s.put(y + 1, X, DV.GEOEFEND, "dim")
    if fout:
        s.put(y + 3, X, fout, "fout")
    s.cursor(True, VELD_Y, vx + 1 + veld.cursor())
