"""Kijk en Probeer bij De klok (kern/beeld_les.py). Dit bestand kent klok.py niet: `KlokLes` krijgt mee hoe je een tijd schrijft en zegt."""

from ..beeld_les import beeld_van
from ..les import met_gat as _r, met_keuze as _k
from ..modellen import Wijzerklok

LESSEN = {"lezen": ("De klok lezen", "10.44 u"), "zetten": ("De klok zetten", "10.20 u"), "woorden_naar": ("Van woorden naar cijfers", "vijf over tien"),
          "naar_woorden": ("Van cijfers naar woorden", "3.50 u"), "anker": ("Het vaste punt", "tien over half acht"),
          "24uur": ("24 uur", "10.02 + 12 u"), "later": ("Later", "+ 45 min"), "vroeger": ("Vroeger", "− 45 min"), "dagdeel": ("Het dagdeel", "1.40 u")}
STEUN = {"lezen": "Eerst de korte wijzer: het uur. Dan de lange: tel per 5, en dan de streepjes.",
         "zetten": "De lange wijzer = de minuten. De korte schuift mee: na een half uur staat hij tussen 2 getallen.",
         "woorden_naar": "Welk vast punt hoor je: een uur of een half uur? Komt er iets bij, of gaat er iets af?",
         "naar_woorden": "Welk vast punt is het dichtst: het uur, het half uur of het volgende uur?",
         "anker": "Hoor je half? Dan is het vaste punt een half uur. Half vier is een half uur vóór vier.",
         "24uur": "Is het na de middag? Dan tel je 12 bij het uur. De minuten blijven.",
         "later": "Hoeveel minuten is het tot het volle uur? Wat blijft er dan nog over?",
         "vroeger": "Hoeveel minuten ga je terug tot het volle uur? Wat blijft er dan nog over?",
         "dagdeel": "Een dag heeft 4 stukken van 6 uur: nacht, morgen, middag en avond."}
KORT = ("3.", "8.50", "9.10")     # zo beginnen de voorbeelden op het blad


class KlokLes:
    def __init__(self, klok12, klok_tekst, duur_tekst, woorden, dagdelen):
        self.klok12, self.klok_tekst, self.duur, self.woorden, self.dagdelen = klok12, klok_tekst, duur_tekst, woorden, dagdelen

    def __call__(self, v, _p):
        s = v.data["soort"]
        return getattr(self, "_" + {"later": "schuif", "vroeger": "schuif", "24uur": "uur24"}.get(s, s))(v)

    def _tijd(self, voor, t, uitleg, tekst=None):
        """Een regel met een gat voor een tijd."""
        return _r(f"{voor}_ u", uitleg, (tekst or self.klok12)(t).removesuffix(" u"))

    @staticmethod
    def _delen(t):
        """(het uur op de klok, de minuten, het volgende uur)"""
        u, m = divmod(int(t) % 720, 60)
        return u or 12, m, u + 1

    def _lezen(self, v):
        t = v.data["t"]
        u, m, _ = self._delen(t)
        c, rest = divmod(m, 5)
        uit = [_r("de korte wijzer: _ uur", "Staat hij tussen 2 getallen? Neem het getal waar hij al voorbij is.", u)]
        if c:
            uit += [_r("de lange wijzer is bij _", "Neem het getal waar hij op staat, of net voorbij is.", c),
                    _r(f"{c} × 5 = _", "Tussen 2 getallen zitten 5 minuten.", 5 * c)]
        if rest:
            uit.append(_r("streepjes daarna: _" if c else "streepjes na de 12: _", "Tel de streepjes tot aan de lange wijzer.", rest))
            uit += [_r(f"{5 * c} + {rest} = _", "Tel de minuten samen.", m)] if c else []
        if not m:
            uit.append(_r("minuten na het uur: _", "De lange wijzer staat op de 12. Hoeveel minuten zijn er al voorbij?", 0))
        return [*uit, self._tijd("het is ", t, "Schrijf het uur, een punt en de minuten (altijd 2 cijfers).")]

    def _zetten(self, v):
        t = v.data["t"]
        u, m, straks = self._delen(t)
        vorig = u - 1 or 12
        uit = [_r("het uur: _", "Is het half, of iets rond half? Dan is het volgende uur nog niet begonnen.", u),
               _r("de minuten: _", "Hoeveel minuten zijn er voorbij sinds het uur?", m)]
        if not m:
            uit.append(_r("de lange wijzer op de _", "Waar staat hij bij een vol uur?", 12))
        elif m % 5:
            uit.append(_r(f"de lange wijzer: {m % 5} na de _", "Tel per 5. Bij welk getal zit je er net onder?", m // 5 or 12))
        else:
            uit.append(_r(f"{m} : 5 = _", "Op dat getal zet je de lange wijzer: tussen 2 getallen zitten 5 minuten.", m // 5))
        plek = f"op {u}" if not m else f"tussen {u} en {straks}"
        return [*uit, _k("de korte wijzer ", plek, "", "Bij een vol uur staat hij juist op het getal. Daarna schuift hij mee.",
                         (f"op {u}", f"tussen {u} en {straks}", f"tussen {vorig} en {u}"))]

    @staticmethod
    def _anker_van(t):
        u, m = divmod(t, 60)
        return u * 60 + (30 if 20 <= m <= 40 else 0 if m < 20 else 60)

    def _woorden_naar(self, v):
        t = v.data["t"]
        a = self._anker_van(t)
        uit = [self._tijd("het vaste punt: ", a, "Hoor je half? Dat is een half uur vóór dat uur.")]
        return uit + ([self._van_punt(t, a), self._tijd("het is ", t, "Tel vanaf het vaste punt.")] if t != a else [])

    @staticmethod
    def _van_punt(t, a):
        d = abs(t - a)
        return _k("dan ", f"{d} minuten {'erbij' if t > a else 'eraf'}", "", "Over = erbij. Voor = eraf. Een kwart is 15 minuten.",
                  [f"{n} minuten {w}" for n in sorted({5, d}) for w in ("erbij", "eraf")])

    def _naar_woorden(self, v):
        t = v.data["t"]
        a = self._anker_van(t)
        zeg = lambda x: self.woorden(x % 720)  # noqa: E731
        opties = list(dict.fromkeys([zeg(t), zeg(2 * a - t), zeg(t + 60), zeg(t - 60)]))
        uit = [self._tijd("dichtbij: ", a, "Zoek het dichtste vaste punt: het hele uur, het half uur of het volgende uur.")]
        uit += [self._van_punt(t, a)] if t != a else []
        return [*uit, _k("je zegt: ", zeg(t), "", "Half vier is een half uur vóór vier.", sorted(opties))]

    def _anker(self, v):
        half = v.data["anker"] % 60 == 30
        return [_k("je hoort ", "half" if half else "geen half", "", "Lees de woorden nog eens.", ("half", "geen half")),
                _k("het vaste punt: ", v.antwoord, "", "Met half: een half uur vóór dat uur. Zonder half: het uur zelf.", v.model.opties)]

    def _uur24(self, v):
        t = v.data["t"]
        u, m = divmod(t, 60)
        if u == 12:
            return []
        return [self._tijd("op de klok: ", t, "Lees eerst de korte wijzer, dan de lange."), _r(f"{u - 12} + 12 = _", "Na de middag tel je 12 bij het uur.", u),
                self._tijd("je schrijft ", t, "De minuten blijven zoals ze zijn.", self.klok_tekst)]

    def _schuif(self, v):
        b, du, later = v.data["begin"], v.data["duur"], v.data["soort"] == "later"
        stap, op, eind = (-b % 60 if later else b % 60), "+−"[not later], int(v.antwoord)
        zeg, als = self.klok_tekst, lambda voor, t, uitleg: self._tijd(voor, t, uitleg, self.klok_tekst)
        if not 0 < stap < du:
            vraag = _k("je start op een vol uur: ", "nee" if stap else "ja", "", "Zijn de minuten 00?", ("ja", "nee"))
            return [vraag, als(f"{zeg(b)} {op} {self.duur(du)} = ", eind, "Je komt niet voorbij een vol uur." if stap else "Eerst de uren, dan de minuten.")]
        vol, rest = (b + stap if later else b - stap), du - stap
        uit = [_r(f"{self.duur(du)} = _ min", "Een uur is 60 minuten.", du)] if du >= 60 else []
        return [*uit, _r(f"van {zeg(b)} {'tot' if later else 'terug tot'} {zeg(vol)}: _ min", "Tel eerst tot het volle uur.", stap),
                _r(f"{du} − {stap} = _ min over", "Trek af wat je al gebruikt hebt.", rest),
                als(f"{zeg(vol)} {op} {self.duur(rest)} = ", eind, "Reken vanaf het volle uur.")]

    def _dagdeel(self, v):
        t = v.data["t"]
        stukken = [f"{van} u en {tot} u" for van, tot, _ in self.dagdelen]
        nr = next(i for i, (van, tot, _) in enumerate(self.dagdelen) if van <= t // 60 < tot)
        return [_k("tussen ", stukken[nr], "", "Kijk alleen naar het uur.", stukken),
                _k("dat is ", v.antwoord, "", "0 u is middernacht. 12 u is de middag. Welk stuk is dit?", v.model.opties)]


def beeld(v):
    return beeld_van(v, Wijzerklok(int(v.antwoord) % 720) if v.data["soort"] in ("zetten", "later", "vroeger") else None)
