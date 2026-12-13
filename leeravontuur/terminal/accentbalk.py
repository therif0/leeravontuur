"""Frans (F1, 0.66): de rij letters met een accent onder een antwoordvak, om op te klikken. Gedeeld door het gewone
antwoordvak (vraag_gewoon.py), de stappenhulp (werkwoord.py, F3) en de Franse tabel (invultabel.py, F3)."""

from ..kern.frans import accenten as FA
from ..kern.werkwijze import ACCENT_KLIK


def accentbalk(s, y, x, breed, meten=False):
    """De letters met een accent, om op te klikken. Een klik is ("teken", "é"): hetzelfde als die letter typen
    (scherm.teken_van). Geeft de rij eronder."""
    s.put(y, x, ACCENT_KLIK[:breed], "dim")
    for i, ch in enumerate(FA.ACCENTEN):
        cx = x + len(ACCENT_KLIK) + 2 * i
        if cx >= x + breed:
            break
        s.put(y, cx, ch, "accent2")
        if not meten:
            s.zones.voeg(y, cx, 1, 2, ("teken", ch))
    return y + 1
