"""De kiesrij (1.76): waar een vraag maar een paar antwoorden heeft (<, = of >, ja of nee, ei of ij …), staan die onder het
antwoordvak, om op te klikken of met ←→ te kiezen. Gedeeld door het gewone antwoordvak (vraag_gewoon.py) en Spelling in
stappen (spellingstappen.py). Welke antwoorden dat zijn, zegt de kern (Onderwerp.kleine_keuze, Stap.keuzes).

Kiezen zet het antwoord in het vak, zoals typen: nagekeken wordt er pas met Enter."""

import curses

from ..kern.werkwijze import KIESRIJ

ACTIE = "kiesrij"                  # de klikzone: (ACTIE, het hoeveelste antwoord)
KNOP = ("←→", "kies", None)        # onderaan, bij de andere knoppen


def _plaatsen(keuzes, breed):
    """[(rij, kolom, " tekst ")]: naast elkaar na "Kies:", en op de volgende rij wat er niet meer bij kan."""
    begin = len(KIESRIJ)
    uit, rij, kolom = [], 0, begin
    for keuze in keuzes:
        tekst = f" {keuze} "
        if kolom > begin and kolom + len(tekst) > breed:
            rij, kolom = rij + 1, begin
        uit.append((rij, kolom, tekst))
        kolom += len(tekst) + 1
    return uit


def kiesrij(s, y, x, breed, keuzes, nu=None):
    """De antwoorden om uit te kiezen; nu = het hoeveelste er in het vak staat. s = None: alleen meten. Geeft de rij eronder."""
    plaatsen = _plaatsen(keuzes, breed)
    if s:
        s.put(y, x, KIESRIJ, "dim")
        for i, (rij, kolom, tekst) in enumerate(plaatsen):
            s.put(y + rij, x + kolom, tekst, "cursor" if i == nu else "knop")
            s.zones.voeg(y + rij, x + kolom, 1, len(tekst), (ACTIE, i))
    return y + plaatsen[-1][0] + 1


def gekozen(k, keuzes, nu=None):
    """Het antwoord dat deze toets of klik kiest, of None als ze daar niet voor is. Staat er nog niets, dan begint → vooraan
    en ← achteraan."""
    if not keuzes:
        return None
    if isinstance(k, tuple) and k[0] == ACTIE:
        return keuzes[k[1]] if k[1] < len(keuzes) else None
    if k == curses.KEY_RIGHT:
        return keuzes[0 if nu is None else (nu + 1) % len(keuzes)]
    if k == curses.KEY_LEFT:
        return keuzes[-1 if nu is None else (nu - 1) % len(keuzes)]
    return None
