"""Frans: een onderwerp uit een nagekeken lijst van kaartjes (F2, 0.67; de basis: kern/kaartjes.py). Zonder curses.

Wat anders is dan bij Taal:
- typen gaat in het Franse antwoordvak (invoer "frans": de letters met een accent om op te klikken, e' wordt é);
- een vergeten of verkeerd accent is "Bijna!" (fr_accent) en een tweede kans; in de ASCII-modus telt het niet;
- in de ASCII-modus valt alleen een kaartje weg waarvan twee keuzes zonder accent gelijk zouden zijn (a en à);
- de niveaus heten "begin Frans, 5de leerjaar", "5de leerjaar" … (Frans begint in het 5de).
"""

from ..kaartjes import Kaartjes, juiste, opties, vorm
from ..taal import spelling as SP
from . import accenten as A
from . import taalniveau as T
from .woordenschat import JAAR_NAAM, TEKST as TEKST_WOORDEN, accenten_tellen


def met_lidwoord(lidwoord, woord):
    """le + chien = le chien, l' + école = l'école."""
    return f"{lidwoord}{woord}" if lidwoord.endswith("'") else f"{lidwoord} {woord}"


def invullen(zin, stuk):
    """De zin met het stuk op de plaats van ___ (l' en d' zonder spatie: de l'eau)."""
    if stuk.endswith("'"):
        return zin.replace("___ ", stuk, 1)
    return zin.replace("___", stuk, 1)


class FransKaartjes(Kaartjes):
    """De basis voor de kaartjes van Frans: een subklasse zet lijst_pad, prefix, DENKFOUT_TEKST … (kern/kaartjes.py)."""

    def jaar_naam(self, jaar):
        return JAAR_NAAM.get(jaar) or super().jaar_naam(jaar)

    def kaartjes(self, p):
        uit = [k for k in self.alle() if k["leerjaar"] <= p["max_leerjaar"] and k["soort"] in p["soorten"]]
        if SP.ZONDER_TEKENS:   # zonder accenten zouden à en a dezelfde keuze zijn
            def botst(k):
                if vorm(k) != "kies":
                    return False
                zonder = [A.zonder_accent(o).lower() for o in opties(k)]
                return len(set(zonder)) < len(zonder)
            uit = [k for k in uit if not botst(k)] or uit
        return uit

    def uitleg(self, v):
        """Zo kan het: op Moeilijk zonder de Nederlandse betekenis (F4 toont ze; taalniveau.zonder_vertaling)."""
        k = self.k(v)
        nl = set()
        for sleutel, x in k.items():
            if "nl" in sleutel:
                nl |= {str(y).strip() for y in (x if isinstance(x, list) else [x])}
        return [T.zonder_vertaling(r, nl) for r in super().uitleg(v)]

    def frans(self, k, v, taal):
        """Frans in het Frans (#180): de vraag v (kaartje k) op Normaal of Moeilijk (taal = taalniveau.NORMAAL of
        MOEILIJK): een tekst of een dict met de velden die anders zijn (taalniveau.zet_talen). None = zoals
        Normaal (bij Moeilijk) of geen Franse vorm (bij Normaal)."""
        return None

    def vraag(self, k, rng):
        v = super().vraag(k, rng)
        if v.invoer == "spelling":   # typen: het Franse antwoordvak
            v.invoer = "frans"
            v.data.pop("vorm", None)
        normaal, moeilijk = self.frans(k, v, T.NORMAAL), self.frans(k, v, T.MOEILIJK)
        if normaal is not None or moeilijk is not None:
            T.zet_talen(v, normaal, moeilijk)
        return v

    def lees_vraag(self, v, tekst):
        if v.invoer == "frans":
            return A.normaal(tekst) or None
        return super().lees_vraag(v, tekst)

    def nakijken(self, v, getal):
        if v.invoer == "frans":
            return any(A.gelijk(getal, x, accenten_tellen()) for x in juiste(self.k(v)))
        return super().nakijken(v, getal)

    def diagnose(self, v, getal):
        k = self.k(v)
        if v.invoer == "frans" and getal:
            if any(A.gelijk(getal, x, False) for x in juiste(k)):
                return "fr_accent", TEKST_WOORDEN["fr_accent"]
            code = next((c for f, c in k.get("fout", {}).items() if A.gelijk(getal, f, False)), None)
            if code and code in self.DENKFOUT_TEKST:
                return code, self.DENKFOUT_TEKST[code]
            return None
        return super().diagnose(v, getal)
