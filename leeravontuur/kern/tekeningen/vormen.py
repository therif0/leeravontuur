"""Oppervlakte: elke figuur wordt geknipt tot ze een rechthoek is, want daarin kan je de tegels tellen."""

from .basis import Tekening


class Knip(Tekening):
    """Een figuur wordt geknipt tot ze een rechthoek is: daarin kan je de tegels tellen."""
    STOF = {"figuur": ("█", "groen"), "ernaast": ("▒", "blauw")}
    X0 = 12

    @staticmethod
    def _tegel(b, h):
        return min(6, 48 // b, 24 // h)

    @classmethod
    def voor(cls, b, h):
        """b en h zijn gehele getallen, en de figuur past in de tekening."""
        if b != int(b) or h != int(h) or not (3 <= b <= 12 and 2 <= h <= 8):
            return None
        return cls._past(int(b), int(h))

    def _vul(self, g, b, h, soort, tegels=False):
        """soort(x, y) = "figuur", "ernaast" of niets, met x en y in tegels. tegels = met lijnen ertussen."""
        t, px = self.t, {}
        for y in range(h * t):
            for x in range(b * t):
                if tegels and (x % t == t - 1 and x < b * t - 1 or y % t == t - 1 and y < h * t - 1):
                    continue
                wat = soort((x + .5) / t, (y + .5) / t)
                if wat:
                    px[self.X0 + x, y] = wat
        g.pixels(px, self.STOF, {"figuur": "S r", "ernaast": "S w"})

    def _snede(self, g, x, tot):
        """Een lege lijn recht naar beneden, langs de hoogte."""
        for y in range(tot):
            g.zet(self.X0 + x, y, " ")

    def _maten(self, g, b, h, x=0, toon_h=None):
        w, r, x0 = b * self.t, -(-h * self.t // 2), self.X0 + x * self.t
        with g.deel("b"):
            g.zet(x0, r, "├" + "─" * (w - 2) + "┤", "grijs")
            g.midden(x0, w, r, f" {b} ", "geel")
        with g.deel("h"):
            for i in range(r):
                g.zet(self.X0 - 3, i, "┬" if i == 0 else "┴" if i == r - 1 else "│", "grijs")
            g.zet(self.X0 - 4 - len(str(toon_h or h)), r // 2, toon_h or h, "geel")

    def _tel_rijen(self, g, b, h, x):
        with g.deel("S"):
            for r in range(h):
                g.zet(self.X0 + x * self.t + 2, int((r + .5) * self.t / 2), (r + 1) * b, "wit" if r == h - 1 else "grijs")


class Driehoek(Knip):
    """De ": 2" is het stuk naast de driehoek. Daarna klapt de punt open naar beneden, en passen er hele tegels."""
    film = {3: 2}
    gaten = {2: 0}        # = [24] : 2

    def __init__(self, b, h):
        self.b, self.h, self.t, self.s = b, h, self._tegel(b, h), b * h
        self.denkfouten = {3: self.s}              # niet gehalveerd
        self.top = (7 * b + 3 * h) % (b + 1)       # elke driehoek een andere top

    @classmethod
    def _past(cls, b, h):
        return cls(b, h) if h % 2 == 0 and cls._tegel(b, h) >= 3 else None   # een oneven hoogte klapt niet open tot hele tegels

    def uitleg(self, stap):
        b, h, s = self.b, self.h, self.s
        return ["Hoeveel tegels passen er in deze driehoek? Tellen lukt niet: langs de schuine kanten zijn ze kapot.",
                "Zet er een rechthoek rond. Elk stuk ernaast (▒) is even groot als het stuk driehoek ertegenaan. De driehoek is dus de helft.",
                f"In de rechthoek passen wel hele tegels: {h} rijen van {b}, dat is {s}.",
                f"Knip de driehoek door en klap de punt open naar beneden. Nu kan je ze tellen: {s // 2} hele tegels."][stap]

    def hint(self, stap):
        return ["", "Zet er in gedachten een rechthoek rond. Welk deel van de rechthoek is de driehoek?",
                f"Hoeveel hele tegels passen er in de rechthoek? {self.h} rijen van {self.b}.",
                "Knip de driehoek door en klap de punt open naar beneden. Hoeveel tegels zijn er nu?"][stap]

    def delen(self, stap):
        return [[(self.b, "b"), (self.h, "h")], [(self.b, "b"), (self.h, "h"), (None, "w")], [(None, "S"), (2, "w")], [(None, "r")]][stap]

    def fout_uitleg(self, _stap):
        return f"{self.s} is de hele rechthoek, met de stukken ernaast (▒) erbij. Jouw driehoek is daar de helft van."

    def _in(self, x, y):
        return self.top * (1 - y / self.h) < x < self.top + (self.b - self.top) * y / self.h

    def _alleen(self, x, y):
        return "figuur" if self._in(x, y) else None

    def _met_rechthoek(self, x, y):
        return "figuur" if self._in(x, y) else "ernaast"

    def teken(self, g, stap, klaar, zoek):
        b, h, t, top = self.b, self.h, self.t, self.top
        hoogte = h * t // 2
        if stap == 0 or stap == 1 and zoek:
            self._vul(g, b, h, self._alleen)
            self._maten(g, b, h)
        elif stap == 1:
            self._vul(g, b, h, self._met_rechthoek)
            if 0 < top < b:
                self._snede(g, top * t, hoogte)
            self._maten(g, b, h)
            self._helften(g)
        elif stap == 2:
            self._vul(g, b, h, self._met_rechthoek, not zoek)
            self._maten(g, b, h)
            self._helften(g)
            if not zoek:
                self._tel_rijen(g, b, h, b)
        elif not klaar and not zoek:
            self._vul(g, b, h, lambda x, y: None if int(y * t) == h * t // 2 else self._alleen(x, y))
            if 0 < top < b:
                self._snede(g, top * t, h * t // 4)
            self._maten(g, b, h)
        else:
            self._vul(g, b, h // 2, lambda x, y: "figuur", not zoek)
            self._maten(g, b, h // 2)
            with g.deel("r"):
                if not zoek and t >= 4:
                    self._nummers(g, h // 2)
                g.zet(self.X0 + b * t + 2, h * t // 8, "?" if zoek else self.s // 2)

    def _helften(self, g):
        with g.deel("w"):
            g.zet(self.X0, 13, "2 gelijke helften")

    def _nummers(self, g, h):
        for r in range(h):
            for k in range(self.b):
                n, y = r * self.b + k + 1, int((r * self.t + (self.t - 2) / 2) / 2)
                g.zet(self.X0 + k * self.t + max(0, (self.t - 1 - len(str(n))) // 2), y, n, "zwart", "groen")

    def teken_fout(self, g, _stap):
        self.teken(g, 2, True, False)


class Parallellogram(Knip):
    """De scheve punt links schuift naar rechts: het wordt een gewone rechthoek. De schuine kant is altijd 5: alleen met 3 en 4 komt ze op een
    heel getal uit, en dan klopt de tekening van de denkfout (basis × schuine kant)."""
    film = {1: 2}
    SCHUIN = 5

    def __init__(self, b, h):
        self.b, self.h, self.top = b, h, 7 - h
        self.t = self._tegel(b + self.top, h)
        self.denkfouten = {2: b * self.SCHUIN}

    @classmethod
    def _past(cls, b, h):
        return cls(b, h) if h in (3, 4) and b > 7 - h and cls._tegel(b + 7 - h, h) >= 3 else None

    def delen(self, stap):
        return [[(self.b, "b"), (self.h, "h")], [(self.b, "b"), (None, "h")], [(None, "S")]][stap]

    def uitleg(self, stap):
        return ["Een scheve rechthoek. Hoeveel tegels passen erin?",
                "Knip links de scheve punt af en schuif hem naar rechts. Hij past precies. Er is niets weg en niets bij.",
                f"Nu is het een gewone rechthoek: {self.h} rijen van {self.b}."][stap]

    def hint(self, stap):
        return ["", "Welke maat heb je nodig: langs de schuine kant, of recht naar boven?",
                "Nu is het een gewone rechthoek. Hoeveel tegels passen erin?"][stap]

    def fout_uitleg(self, _stap):
        return f"{self.SCHUIN} is de schuine kant. De bovenste rij{'en' if self.h == 3 else ''} (▒) {'horen' if self.h == 3 else 'hoort'} er niet bij: " \
               f"recht naar boven is het {self.h}."

    def teken_fout(self, g, _stap):
        b, h, hoog = self.b, self.h, self.SCHUIN
        t = min(self.t, 24 // hoog)
        g.pixels({(self.X0 + x, y): "ernaast" if y // t < hoog - h else "figuur" for y in range(hoog * t) for x in range(b * t)
                  if x % t != t - 1 and y % t != t - 1}, self.STOF)
        x, midden = self.X0 + b * t + 2, -(-hoog * t // 4)
        g.zet(x, 1, "↑")
        g.zet(x, midden, h, "geel")
        g.zet(self.X0 - 5, midden, hoog)
        g.zet(self.X0, -(-hoog * t // 2), f"{hoog} hoog? De figuur stopt na {h} rijen.")

    def teken(self, g, stap, klaar, zoek):
        b, h, top, t, totaal = self.b, self.h, self.top, self.t, self.b + self.top

        def links(y):
            return top * (1 - y / h)

        def scheef(x, y):
            if not links(y) < x < b + links(y):
                return None
            return "ernaast" if stap == 1 and x < top else "figuur"

        def recht(x, y):
            return None if x < top else "figuur" if x < b + links(y) else "ernaast"
        if stap == 0 or stap == 1 and (zoek or not klaar):
            self._vul(g, totaal, h, scheef)
            if stap == 1:
                self._snede(g, top * t, -(-h * t // 2))
            self._maten(g, b, h, toon_h="?" if stap and zoek else None)
            g.zet(self.X0 + int((b + top / 2) * t) + 2, -(-h * t // 4), self.SCHUIN)
            if stap and not zoek:
                g.zet(self.X0 + totaal * t + 1, h * t // 4, "→")
        else:
            self._vul(g, totaal, h, recht, stap == 2 and not zoek)
            self._maten(g, b, h, top)
            if stap == 2 and not zoek:
                self._tel_rijen(g, b, h, totaal)
