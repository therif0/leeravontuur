"""Breuken en procenten: de chocoladereep, de lange balk, de batterij en het prijskaartje."""

import math
from decimal import Decimal
from fractions import Fraction

from ..getal import fmt
from .basis import LEEG, Tekening

class Reep(Tekening):
    """1/2 + 1/3 = twee repen chocolade, allebei gebroken in 6 blokjes. De blokjes veranderen niet van grootte, dus de 6 blijft."""
    film = {2: 2}

    def __init__(self, x, y):
        self.x, self.y = x, y
        self.noemer = math.lcm(x.denominator, y.denominator)
        self.kolommen = max(x.denominator, y.denominator)
        self.rijen = self.noemer // self.kolommen
        self.m, self.n = int(x * self.noemer), int(y * self.noemer)
        self.bw = max(1, (21 - self.kolommen) // self.kolommen)
        self.bh = (0, 5, 3, 2, 1, 1)[self.rijen]
        self.gaten = {1: 0 if y.denominator == self.noemer else 1}     # de reep die het kind zelf omzet
        self.denkfouten = {2: self._tellers_en_noemers()}

    @classmethod
    def voor(cls, x, y):
        b, d = x.denominator, y.denominator
        kan = 0 < x < 1 and 0 < y < 1 and b != d and max(b, d) <= 10 and math.lcm(b, d) // max(b, d) <= 5
        return cls(x, y) if kan else None

    def uitleg(self, stap):
        n = self.noemer
        blok = lambda k: f"{k} blokje{'' if k == 1 else 's'}"   # noqa: E731
        return ["Twee even grote repen, maar anders gebroken. De stukken zijn niet even groot. Zo kan je ze niet samen tellen.",
                f"Breek allebei de repen in {n} gelijke blokjes. Er komt niets bij: {self.x} wordt {blok(self.m)}, "
                f"en {self.y} wordt {blok(self.n)}.",
                f"Leg de blokjes samen: {self.m} + {self.n} = {self.m + self.n}. Een blokje blijft even groot. Daarom blijft {n} staan.",
                "Vereenvoudigen: je neemt blokjes samen in grotere stukken. Er is evenveel chocolade als daarnet."][stap]

    def hint(self, stap):
        return ["", f"Breek allebei de repen in {self.noemer} gelijke blokjes. Hoeveel blokjes is de {('eerste', 'tweede')[self.gaten[1]]} reep dan?",
                "Leg de blokjes samen. Een blokje blijft even groot. Wat gebeurt er dan met de noemer?", ""][stap]

    def delen(self, stap):
        (a, b), (c, d) = self.x.as_integer_ratio(), self.y.as_integer_ratio()
        if stap == 1:
            eerste, tweede = [(self.m, "m"), (self.noemer, "L")], [(self.n, "n"), (self.noemer, "K")]
            return [*eerste, (None, "n K")] if self.gaten[1] else [(None, "m L"), *tweede]
        return [(a, "a"), (b, "b"), (c, "c"), (d, "d")] if stap == 0 else [(None, "s")]

    def _tellers_en_noemers(self):
        return Fraction(self.x.numerator + self.y.numerator, self.x.denominator + self.y.denominator)

    def fout_uitleg(self, _stap):
        return (f"Kijk hoe lang dat is: korter dan {max(self.x, self.y)}, en die had je al. Je deed er iets bij. Dan kan het niet minder "
                "worden.")

    @staticmethod
    def _breuk(g, x, breed, y, teller, noemer, kleur, delen):
        """delen = (het deel van de teller, het deel van de noemer)."""
        g.midden(x, breed, y + 1, "─" * max(len(str(teller)), len(str(noemer))))
        for rij, getal, k, deel in ((y, teller, kleur, delen[0]), (y + 2, noemer, "wit", delen[1])):
            with g.deel(deel):
                g.midden(x, breed, rij, getal, k)

    def _tablet(self, g, x, y, stof, groep, delen):
        """Eén reep. stof(i) = (teken, kleur) van blokje i, groep(i) = bij welk stuk het hoort: in een stuk is er geen breuklijn.
        delen = (het deel van de chocolade, het deel van de hele reep)."""
        k_, r_, bw, bh = self.kolommen, self.rijen, self.bw, self.bh
        for r in range(r_):
            for k in range(k_):
                i, x0, y0 = r * k_ + k, x + k * (bw + 1), y + r * (bh + 1)
                rechts = k + 1 < k_ and groep(i) == groep(i + 1)
                onder = r + 1 < r_ and groep(i) == groep(i + k_)
                with g.deel(delen[1] if stof(i) == LEEG else " ".join(delen)):
                    g.vak(x0, y0, bw, bh, *stof(i))
                    if rechts:
                        g.vak(x0 + bw, y0, 1, bh, *stof(i))
                    if onder:
                        g.vak(x0, y0 + bh, bw, 1, *stof(i))
                    if rechts and onder and groep(i) == groep(i + k_ + 1):
                        g.vak(x0 + bw, y0 + bh, 1, 1, *stof(i))

    def _stuk(self, noemer):
        """Welk stuk van de ongebroken reep: kolommen voor de grootste noemer, stukken van een rij voor de andere."""
        return (lambda i: i % self.kolommen) if noemer == self.kolommen else (lambda i: i // (self.noemer // noemer))

    def teken(self, g, stap, klaar, zoek):
        melk, puur, n = ("█", "melk"), ("▒", "puur"), self.noemer
        w, h = self.kolommen * (self.bw + 1) - 1, self.rijen * (self.bh + 1) - 1
        y = max(0, (10 - h) // 2)
        yb, plek = max(y + h, 10), [v + (20 - w) // 2 for v in (1, 23, 45)]
        som = self.m + self.n
        vol = lambda i: melk if i < self.m else puur if i < som else LEEG   # noqa: E731
        elk = lambda i: i                                                    # noqa: E731
        stap = min(stap, 2)          # de regel met vereenvoudigen: hetzelfde beeld
        if stap == 2 and klaar and not zoek and som > n:      # meer dan 1 reep
            x1, x2 = 32 - w, 35
            self._tablet(g, x1, y, vol, elk, ("s", ""))
            self._tablet(g, x2, y, lambda i: vol(i + n), elk, ("s", ""))
            self._breuk(g, x1, x2 + w - x1, yb, som, n, "wit", ("s", "s"))
            return
        leeg = stap == 2 and klaar and not zoek
        for nr, (breuk, aantal, kleur) in enumerate(((self.x, self.m, melk), (self.y, self.n, puur))):
            stuk, dicht = self._stuk(breuk.denominator), stap == 1 and zoek and nr == self.gaten[1]
            heel = stap == 0 or dicht
            delen = ((("a", "b"), ("c", "d")), (("m", "L"), ("n", "K")), (("", ""), ("", "")))[stap][nr]
            self._tablet(g, plek[nr], y, lambda i, s=stuk, b=breuk, k=kleur: k if not leeg and s(i) < b.numerator else LEEG,
                         stuk if heel else elk, delen)
            boven, onder = (breuk.numerator, breuk.denominator) if stap == 0 else ("?" if dicht else aantal, n)
            self._breuk(g, plek[nr], w, yb, boven, onder, kleur[1], delen)
        g.zet(21, y + h // 2, "+")
        if stap == 2:
            g.zet(43, y + h // 2, "=")
            if zoek:
                g.doek(45, y, 20, h)
                self._breuk(g, 45, 20, yb, "?", "?", "wit", ("", ""))
            else:
                self._tablet(g, plek[2], y, vol if klaar else lambda i: LEEG, elk, ("s", ""))
                if klaar:
                    self._breuk(g, plek[2], w, yb, som, n, "wit", ("s", "s"))

    def teken_fout(self, g, _stap):
        breed, groot, klein = 52, max(self.x, self.y), self._tellers_en_noemers()
        l1 = round(breed * groot)
        l2 = min(l1 - 1, round(breed * klein))
        teller, noemer = self.x.numerator + self.y.numerator, self.x.denominator + self.y.denominator
        for y, tekst, lang, stof in ((2, groot, l1, ("█", "melk") if self.x > self.y else ("▒", "puur")),
                                     (7, f"{teller}/{noemer}", l2, ("▒", "oranje"))):
            g.zet(1, y + 1, tekst)
            g.vak(8, y, lang, 3, *stof)
            g.vak(8 + lang, y, breed - lang, 3, *LEEG)
        for y, teken in ((5, "│"), (6, "│"), (10, "▲")):
            g.zet(7 + l1, y, teken)


def weg(pct):
    """Zo rekent het programma pct % uit: (in hoeveel gelijke stukken, hoeveel ervan). 5 % is de helft van 1 stuk van 10."""
    if pct % 25 == 0:
        return (2, 1) if pct == 50 else (4, pct // 25)
    return (10, pct // 10) if pct % 10 == 0 else (10, 1) if pct == 5 else (100, pct)


def _stukken(g, y, breed, hoog, n, stof, x=0):
    """n gelijke stukken naast elkaar, met 1 kolom ertussen. stof(i) = (teken, kleur, delen)."""
    b = (breed - n + 1) // n
    for i in range(n):
        teken, kleur, delen = stof(i)
        with g.deel(delen):
            g.vak(x + i * (b + 1), y, b, hoog, teken, kleur)


def _blokjes(g, x, y, van, tot, stap, stof):
    """Blokjes van 1 %: groepjes van 10, elk 2 kolommen van 5."""
    for i in range(van, tot):
        teken, kleur, delen = stof(i)
        with g.deel(delen):
            g.zet(x + i // 10 * stap + (2 if i % 10 > 4 else 0), y + i % 5, teken, kleur)


class Balk(Tekening):
    """2/7 van 56: de reep van de breuken, nu met 56 erop. Ze breekt in 7 stukken van 8, en 2 ervan zijn voor jou."""

    def __init__(self, k, n, geheel):
        self.k, self.n, self.geheel, self.stuk = k, n, geheel, geheel // n
        self.film = {2: 2} if k > 1 else {}
        self.denkfouten = {2: self.stuk} if k > 1 else {}        # gestopt na het delen

    @classmethod
    def voor(cls, k, n, geheel):
        return cls(k, n, geheel) if 0 < k < n and 2 <= n <= 10 and geheel % n == 0 and geheel <= 1000 else None

    def delen(self, stap):
        if self.k == 1:
            return [[(1, "k"), (self.n, "n"), (self.geheel, "N")], [(self.geheel, "N"), (None, "n")], [(None, "r")]][stap]
        return [[(self.k, "k"), (self.n, "n"), (self.geheel, "N")], [(self.geheel, "N"), (self.n, "n"), (None, "q")],
                [(self.k, "k"), (self.stuk, "q"), (None, "r")]][stap]

    def uitleg(self, stap):
        k, n, q = self.k, self.n, self.stuk
        eerst = f"De hele balk is {self.geheel}. Hij heeft {n} gelijke stukken. Je wil er {k if k > 1 else 'één'}."
        if k == 1:
            return [eerst, f"Breek de balk in {n} gelijke stukken.", f"In één stuk zit {q}. Je wou er maar één, dus je bent klaar."][stap]
        return [eerst, f"In elk stuk zit {q}. Maar je bent er nog niet: je wil er {k}.", f"{k} stukken van {q}, dat is {k * q}."][stap]

    def hint(self, stap):
        if self.k == 1:
            return ["", "Je wil één van de gelijke stukken. In hoeveel stukken breek je de balk?", "Hoeveel zit er in één stuk?"][stap]
        return ["", f"Breek de balk in {self.n} gelijke stukken. Hoeveel zit er in één stuk?", f"Eén stuk is {self.stuk}. Je wil er {self.k}."][stap]

    def fout_uitleg(self, _stap):
        mis = self.k - 1
        return f"{self.stuk} is één stuk. Je wou er {self.k}. Er {f'ontbreken er nog {mis}' if mis > 1 else 'ontbreekt er nog één'} (▒)."

    def teken(self, g, stap, beeld, zoek):
        self._balk(g, stap, beeld, zoek)

    def teken_fout(self, g, _stap):
        self._balk(g, "fout", 9, False)

    def _balk(self, g, stap, beeld, zoek):
        k, n, breed, fout = self.k, self.n, 65, stap == "fout"
        b = (breed - n + 1) // n
        with g.deel("N"):
            g.haak(0, n * (b + 1) - 1, 0, self.geheel)
        if k == 1 and stap == 1 and zoek:
            g.doek(0, 2, breed, 5)
            return
        vol = stap == 0 or stap == 2 and (zoek or beeld)

        def stof(i):
            if fout and i < k:
                return ("▒", "puur", "") if i else ("█", "melk", "")
            return ("█", "melk", "k r n N") if vol and i < k else (*LEEG, "n N")
        _stukken(g, 2, breed, 5, n, stof)
        for i in range(n):
            x, mijn = i * (b + 1), " k" if i < k else ""
            if stap == 0:
                with g.deel("n" + mijn):
                    g.midden(x, b, 7, i + 1, "grijs")
            elif k > 1 and not (fout and i):
                with g.deel("q" + mijn):
                    g.midden(x, b, 9, "?" if zoek and stap == 1 else self.stuk, "wit" if mijn else "grijs")
        if stap != 0:
            with g.deel("n"):
                g.zet(0, 7, f"{n} gelijke stukken", "grijs")
        if fout:
            g.haak(0, b, 11, self.stuk)
        elif stap == 2 and (beeld or zoek):
            with g.deel("r"):
                g.haak(0, k * (b + 1) - 1, 11, "?" if zoek else k * self.stuk)


class Batterij(Tekening):
    """20 % van 135: een batterij van 10 cellen. Eén cel is 10 %, dus 2 cellen gaan aan. Bij 25 % zijn er 4 cellen, bij 4 % 100 blokjes."""

    def __init__(self, pct, geheel):
        self.pct, self.geheel = pct, geheel
        self.n, self.k = weg(pct)
        self.half = pct == 5
        self.stuk, self.deel_ = Decimal(geheel) / self.n, Decimal(geheel) * pct / 100
        self.cel = 100 // self.n
        self.een = self.k == 1 and not self.half and self.n < 100       # meteen klaar na het delen
        self.wat = "blokjes" if self.n == 100 else "cellen"
        self.film = {} if self.een else {2: 2}
        self.denkfouten = {} if pct == 10 else {2: round(Fraction(geheel, pct), 2)}          # delen door het percentage

    @staticmethod
    def _rond(kolommen):
        """Een stuk van een balk in hele kolommen: minstens één, en een half telt mee."""
        return max(1, int(kolommen + .5))

    @classmethod
    def voor(cls, pct, geheel):
        t = cls(pct, geheel) if 1 < pct < 100 and geheel < 10000 else None
        return t if t and len(fmt(t.stuk)) <= 6 else None

    def delen(self, stap):
        n, q = self.n, fmt(self.stuk)
        eerst = [(self.pct, "P"), (self.geheel, "N")]
        if self.een:
            return [eerst, [(self.geheel, "N"), (None, "n")], [(None, "r")]][stap]
        return [eerst, [(self.geheel, "N"), (n, "n"), (None, "q")],
                [(q, "q"), (2, "w"), (None, "r")] if self.half else [(self.k, "k"), (q, "q"), (None, "r")]][stap]

    def uitleg(self, stap):
        n, q, r, p = self.n, fmt(self.stuk), fmt(self.deel_), self.pct
        eerst = f"De volle batterij is {self.geheel}. Dat is 100 %. Hoeveel zit erin bij {p} %?"
        if self.een:
            return [eerst, f"{p} % past {n} keer in 100 %. Dus: {n} gelijke cellen.", f"In één cel zit {r}. Dat is {p} %."][stap]
        return [eerst, f"De batterij heeft {n} gelijke {self.wat} van {self.cel} %. In één zit {q}.",
                f"5 % is een halve cel, dus de helft van {q}." if self.half else f"{p} % is {self.k} van die {self.wat}."][stap]

    def hint(self, stap):
        if self.een:
            return ["", f"100 % is de volle batterij. Hoeveel keer past {self.pct} % daarin?", "Hoeveel zit er in één cel?"][stap]
        return ["", f"{self.n} gelijke {self.wat}. Hoeveel zit er in één?",
                "Eén cel is 10 %. Je wil 5 %." if self.half else f"Eén is {self.cel} %. Hoeveel heb je er nodig voor {self.pct} %?"][stap]

    def fout_uitleg(self, _stap):
        return f"Delen door {self.pct} geeft één van {self.pct} gelijke stukken. Dat is iets anders dan {self.pct} van de 100."

    def teken_fout(self, g, _stap):
        for y, lang, stof, wie, wat, onder in ((1, self._rond(self.pct / 2), ("█", "geel"), f"{self.pct} van", "de 100", f"{self.pct} %"),
                                               (7, self._rond(50 / self.pct), ("▒", "oranje"), "één van", f"de {self.pct}",
                                                f"{self.geheel} : {self.pct}")):
            g.vak(0, y, lang, 3, *stof)
            g.vak(lang, y, 50 - lang, 3, *LEEG)
            g.zet(52, y, wie)
            g.zet(52, y + 1, wat)
            g.zet(0, y + 4, onder, stof[1])

    def teken(self, g, stap, beeld, zoek):
        n, k, breed = self.n, self.k, 59
        with g.deel("N"):
            g.zet(0, 1, "┌" + "─" * 61 + "┐")
            g.zet(0, 7, "└" + "─" * 61 + "┘")
            for j in range(2, 7):
                g.zet(0, j, "│")
                g.zet(62, j, "│")
            g.vak(63, 3, 2, 3, "█", "wit")
            g.midden(0, 63, 0, f"100 % = {self.geheel}")
        if self.een and stap == 1 and zoek:
            g.doek(1, 2, 61, 5)
            return
        aan = stap == 0 or stap == 2 and (zoek or beeld)
        if n == 100 and stap == 0:
            g.vak(2, 2, breed, 5, *LEEG)
            with g.deel("P"):
                g.vak(2, 2, self._rond(breed * self.pct / 100), 5, "█", "geel")
        elif n == 100:
            _blokjes(g, 3, 2, 0, 100, 6, lambda i: ("■", "geel", "k r n") if i < k and aan else ("□", "grijs" if i else "wit", "n" if i else "q n"))
        else:
            _stukken(g, 2, breed, 5, n, lambda i: ("█", "geel", "P k r n" + ("" if i else " q")) if aan and i < k and not self.half else
                     (*LEEG, "n" if i else "n q"), x=2)
            if self.half and aan:
                g.vak(2, 2, 5, 5, " ", "wit")
                with g.deel("P r n w"):
                    g.vak(2, 2, 2, 5, "█", "geel")
                with g.deel("n w"):
                    g.vak(5, 2, 2, 5, *LEEG)
        if stap == 0:
            with g.deel("P"):
                g.zet(1, 12, f"{self.pct} % = ?", "geel")
            return
        stukken = f"{n} {self.wat} van {self.cel} %"
        with g.deel("n"):
            g.zet(63 - len(stukken), 8, stukken, "grijs")
        if not self.een:
            with g.deel("q"):
                g.zet(1, 9, f"{self.cel} % = {'?' if stap == 1 and zoek else fmt(self.stuk)}")
            if stap == 2:
                with g.deel("w k"):
                    g.zet(1, 10, "in 2 helften" if self.half else f"{k} keer", "grijs")
        if stap == 2 and aan:
            with g.deel("r"):
                g.zet(1, 12, f"{self.pct} % = {'?' if zoek else fmt(self.deel_)}", "geel")


class Prijskaartje(Tekening):
    """€ 270 met 20 % korting: de schaar knipt 2 van de 10 stukken van het kaartje. Btw wordt er net aan geplakt."""

    def __init__(self, prijs, pct, btw):
        self.prijs, self.pct, self.btw = prijs, pct, btw
        self.n, self.k = (100, pct) if btw else weg(pct)
        self.stuk, self.verschil = Decimal(prijs) / self.n, Decimal(prijs) * pct / 100
        self.betaal = prijs + self.verschil if btw else prijs - self.verschil
        self.cel = 100 // self.n
        self.een = self.k == 1 and self.n < 100
        self.wat = "blokjes" if self.n == 100 else "stukken"
        self.eind = 2 if self.een else 3
        self.film = {self.eind: 2 if btw else 3}
        self.denkfouten = {} if self.verschil == self.betaal else {self.eind: self.verschil}      # de korting of de btw zelf

    @classmethod
    def voor(cls, prijs, pct, btw):
        kan = pct <= 21 if btw else 5 < pct < 100
        t = cls(prijs, pct, btw) if kan and 0 < prijs < 10000 else None
        return t if t and len(fmt(t.stuk)) <= 6 else None

    def delen(self, stap):
        n, k, q, d = self.n, self.k, fmt(self.stuk), fmt(self.verschil)
        eerst, slot = [(self.prijs, "N"), (self.pct, "P")], [(self.prijs, "N"), (d, "d"), (None, "r")]
        if self.een:
            return [eerst, [(self.prijs, "N"), (n, "n"), (None, "d")], slot][stap]
        return [eerst, [(self.prijs, "N"), (n, "n"), (None, "q")], [(k, "k"), (q, "q"), (None, "d")], slot][stap]

    def uitleg(self, stap):
        n, k, p, d, r = self.n, self.k, self.pct, fmt(self.verschil), fmt(self.betaal)
        if self.btw:
            return [f"Er wordt {p} % aan het prijskaartje geplakt. Hoeveel betaal je dan?", f"Elk blokje is 1 %. Dat is {fmt(self.stuk)}.",
                    f"De btw is {d}. Dat is nog niet de prijs.", f"Prijs en btw samen: je betaalt {r}."][stap]
        uit = [f"Er wordt {p} % van het prijskaartje geknipt. Hoeveel betaal je nog?"]
        if self.een:
            uit += [f"{p} % is één van de {n} gelijke stukken: {d}. Dat is de korting, nog niet de prijs."]
        else:
            uit += [f"Elk {'blokje' if n == 100 else 'stuk'} is {self.cel} %. Dat is {fmt(self.stuk)}.",
                    f"{k} {self.wat}: de korting is {d}. Dat is nog niet de prijs."]
        return [*uit, f"De korting valt eraf. Wat blijft hangen, betaal je: {r}."][stap]

    def hint(self, stap):
        if stap == self.eind:
            return "Plak de btw aan de prijs. Hoeveel betaal je?" if self.btw else "Knip de korting eraf. Hoeveel blijft er hangen?"
        if self.een:
            return ["", f"{self.pct} % is één van de {self.n} gelijke stukken. Hoeveel is dat?"][stap]
        return ["", f"Verdeel de prijs in {self.n} gelijke {self.wat}. Hoeveel is er één?",
                f"{self.pct} % {'btw' if self.btw else 'korting'}: dat zijn {self.k} {self.wat} van {fmt(self.stuk)}."][stap]

    def fout_uitleg(self, _stap):
        if self.btw:
            return f"{fmt(self.verschil)} is alleen de btw. Je betaalt ook nog het kaartje zelf."
        return f"{fmt(self.verschil)} is het stuk dat eraf valt. Je betaalt wat er nog hangt."

    def teken(self, g, stap, beeld, zoek):
        beeld = 0 if zoek else min(beeld, 2)
        (self._plak if self.btw else self._knip)(g, stap, beeld, zoek, stap == self.eind, False)
        if not self.een and stap in (1, 2):
            with g.deel("q"):
                g.zet(0, 8, f"{self.cel} % = {'?' if zoek and stap == 1 else fmt(self.stuk)}")
        if stap == 1:
            with g.deel("n"):
                g.zet(0, 12, f"{self.n} {self.wat} van {self.cel} %", "grijs")

    def teken_fout(self, g, stap):
        (self._plak if self.btw else self._knip)(g, stap, 2, False, True, True)

    def _plak(self, g, stap, beeld, zoek, eind, fout):
        los = eind and beeld == 0
        x = 52 if los else 51
        with g.deel("N r"):
            g.haak(0, 48, 0, self.prijs)
        _blokjes(g, 0, 2, 0, 100, 5, lambda i: ("■", "melk", "N r n" + ("" if i else " q")))
        if stap != 1:
            _blokjes(g, x, 2, 0, self.pct, 5, lambda i: ("□", "oranje", "P k d r"))
            with g.deel("P d"):
                g.zet(x, 0, f"+ {self.pct} %" if stap == 0 else "+ ?" if stap == 2 and zoek else f"+ {fmt(self.verschil)}", "oranje")
        if stap == 2:
            with g.deel("k"):
                g.zet(x, 8, f"{self.k} keer", "grijs")
        if eind:
            if not los:
                for j in range(2, 7):
                    g.zet(49, j, "┄")
            if fout:
                g.zet(x, 8, "↑ alleen dit")
            elif beeld or zoek:
                with g.deel("r"):
                    g.haak(0, x + (13 if self.pct > 10 else 3), 9, "?" if zoek else fmt(self.betaal))

    def _knip(self, g, stap, beeld, zoek, eind, fout):
        n, k = self.n, self.k
        fijn, blijft = n == 100, n - k
        b = (64 - n + 1) // n
        x = blijft // 10 * 5 + (2 if blijft % 10 > 4 else 0) if fijn else blijft * (b + 1)       # hier knipt de schaar
        einde = 48 if fijn else n * (b + 1) - 1
        with g.deel("N"):
            g.haak(0, einde, 0, self.prijs)

        def stuk(i):
            eerste = "" if i else " q"
            if i < blijft or stap == 1 and not self.een:
                return "■" if fijn else "█", "melk", "N n r" + eerste
            return "□" if fijn else "▒", "oranje", "N n P k d" + eerste

        def rij(y, van, tot):
            if fijn:
                _blokjes(g, 0, y, van, tot, 5, stuk)
                return
            for i in range(van, tot):
                teken, kleur, delen = stuk(i)
                with g.deel(delen):
                    g.vak(i * (b + 1), y, b, 4, teken, kleur)
        rij(2, 0, blijft)
        rij((2, 5, 8)[beeld] if eind else 2, blijft, n)
        if stap == 0:
            with g.deel("P"):
                g.haak(x, einde - x, 7, f"{self.pct} %", "oranje")
        elif stap == self.eind - 1:
            with g.deel("d"):
                g.haak(x, einde - x, 7, "?" if zoek else fmt(self.verschil), "oranje")
            with g.deel("k"):
                g.zet(max(x, 18), 9, f"{k} {'stuk' if k == 1 else self.wat}", "grijs")
        elif eind:
            xs = max(0, x - 2)
            if beeld < 2:
                g.zet(xs, 0, "○ ○")
                g.zet(xs, 1, "╲ ╱")
            with g.deel("d"):
                kort = fmt(self.verschil)
                if beeld == 0:
                    g.haak(x, einde - x, 7, kort, "oranje")
                elif beeld == 2:
                    g.zet(max(0, x - len(kort) - 3), 9, f"− {kort}", "oranje")
            if fout or zoek or beeld == 2:
                with g.deel("r"):
                    g.haak(0, max(3, x - 1), 7, "?" if fout or zoek else fmt(self.betaal))
