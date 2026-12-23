"""Woorden aanduiden in een zin (het scherm: terminal/spellingstappen.py, één stap van de soort "woorden"): wat elk
onderwerp dat dit doet, gemeen heeft. Zonder curses.

Gebruikt door Frans › De -e en de -s (kern/frans/markeerders.py) en Taal › Taaldossier (kern/taal/taaldossier.py). Een
antwoord is een rij posities ("0 1 4"); in het rapport staan de woorden zelf.
"""

from . import spelling as SP
from .zinnen import LT, Woord, Zin


def zin_van(tekst):
    """De Zin om in aan te duiden: elk woord en elk leesteken apart."""
    return Zin([Woord(t, LT if lt else None) for t, lt in SP.stukken(tekst)], [])


def posities(tekst, woorden):
    """De posities van deze woorden in de zin, zoals een antwoord ("0 1 4")."""
    return SP.hl_antwoord(i for i, (t, lt) in enumerate(SP.stukken(tekst)) if not lt and t in woorden)


def posities_samen(tekst, groep):
    """De posities van een woordgroep die aan elkaar staat: van "de lamp" niet ook de "de" van "de hele straat"."""
    ws, groep = [t for t, _ in SP.stukken(tekst)], groep.split()
    begin = next(i for i in range(len(ws)) if ws[i:i + len(groep)] == groep)
    return SP.hl_antwoord(range(begin, begin + len(groep)))


class Aanduiden:
    """Mengklasse voor een onderwerp: lezen, nakijken en tonen van aangeduide woorden."""
    alleen_zin = True              # het werk is de zin zelf
    na_kop = "Zo is het juist:"

    @staticmethod
    def gemerkt(tekst):
        return tekst

    def gegeven_tekst(self, v, getypt):
        """De aangeduide woorden (zo staan ze in het rapport)."""
        return ", ".join(v.model.woorden[i].tekst for i in sorted(SP.hl_posities(getypt)) if i < len(v.model.woorden))

    def diagnose_stap(self, v, stap, antwoord):
        return self.diagnose(v, antwoord)

    def lees_vraag(self, v, tekst):
        """De posities, of de woorden zelf (de verwachte tekst, het rapport)."""
        t = (tekst or "").strip()
        if t and not all(c.isdigit() or c.isspace() for c in t):
            return posities(v.model.tekst, t.replace(",", " ").split()) or None
        return t or None

    def nakijken(self, v, getal):
        return bool(getal) and SP.hl_posities(getal) == SP.hl_posities(v.antwoord)

    @staticmethod
    def te_veel(v, getal):
        """De woorden die het kind te veel aanduidde."""
        ws = v.model.woorden
        return [ws[p].tekst for p in sorted(SP.hl_posities(getal) - SP.hl_posities(v.antwoord)) if p < len(ws)]
