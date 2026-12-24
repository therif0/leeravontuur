"""Tekeningen bij een voorbeeld in de Leerstof (werk/leerstof.md): één tekening per regel, op een raster van 66 × 14 tekens.

Een tekening is een recept: ze volgt de getallen van de vraag. Lukt dat niet (te groot, of iets wat ze nog niet kan), dan geeft
`voor` None en staan de regels er zonder tekening. Elk vakje is (teken, kleur, achtergrond) met de naam van een kleur; de terminal
kiest de kleur zelf. Kleur is nooit het enige verschil: elke soort heeft ook een eigen teken.

De 4 recepten (meeuwen, chocoladereep, urentrein, knippen en schuiven) zijn ontworpen met Claude Design."""

import math
from fractions import Fraction

B, H = 66, 14
KLEUREN = ("geel", "oranje", "wit", "grijs", "donker", "blauw", "groen", "melk", "puur", "zwart")
VOL, DEKKEND, LEEG_ = ("█", "geel"), ("▒", "blauw"), ("░", "donker")


class Raster:
    def __init__(self):
        self.vakjes = [[(" ", None, None)] * B for _ in range(H)]

    def zet(self, x, y, tekst, kleur="wit", achter=None):
        for i, teken in enumerate(str(tekst)):
            if 0 <= y < H and 0 <= x + i < B:
                self.vakjes[y][x + i] = teken, kleur, achter

    def midden(self, x, breed, y, tekst, kleur="wit"):
        self.zet(x + (breed - len(str(tekst))) // 2, y, tekst, kleur)

    def vak(self, x, y, breed, hoog, teken, kleur):
        for j in range(hoog):
            self.zet(x, y + j, teken * breed, kleur)

    def doek(self, x, y, breed, hoog):
        """Hieronder zit wat het kind zoekt. Even groot bij elk antwoord: er valt niets af te lezen of te tellen."""
        self.vak(x, y, breed, hoog, *LEEG_)
        self.zet(x + breed // 2 - 1, y + hoog // 2, " ? ")

    def pixels(self, px, stof):
        """Een laag van 66 × 28 vierkante pixels ({(x, y): soort}): twee per vakje, met ▀ en ▄."""
        for y in range(H):
            for x in range(B):
                boven, onder = px.get((x, 2 * y)), px.get((x, 2 * y + 1))
                if boven and boven == onder:
                    self.zet(x, y, *stof[boven])
                elif boven:
                    self.zet(x, y, "▀", stof[boven][1], stof[onder][1] if onder else None)
                elif onder:
                    self.zet(x, y, "▄", stof[onder][1])

    def tekst(self):
        return "\n".join("".join(v[0] for v in rij).rstrip() for rij in self.vakjes)


class Tekening:
    """`stap` = het nummer van de regel (0 = de vraag). Een regel kan uit 2 beelden bestaan, die na elkaar komen."""
    twee_beelden = ()     # de stappen met 2 beelden
    gaten = {}            # stap: het hoeveelste getal van die regel de tekening verbergt (en het kind dus zoekt); anders het laatste

    def beelden(self, stap):
        return 2 if stap in self.twee_beelden else 1

    def raster(self, stap, beeld=1, zoek=False):
        """De tekening bij deze regel. zoek = het kind zoekt het getal nog: het is er niet uit af te lezen."""
        g = Raster()
        self.teken(g, stap, bool(beeld) or self.beelden(stap) == 1, zoek)
        return g

    def fout_raster(self):
        """De tekening bij de denkfout van dit onderwerp."""
        g = Raster()
        self.teken_fout(g)
        return g

    def hint(self, stap):
        """Wat er bij Probeer staat vóór het getal er is, of niets: dan de gewone uitleg van de regel."""
        return ""

    def is_denkfout(self, stap, waarde):
        return False


# ---- splitsen bij : --------------------------------------------------------------------------------------

class Meeuwen(Tekening):
    """91 : 7 = 7 meeuwen die 91 frietjes delen in 2 rondes. Een buikje is pas vol (●) na de tweede ronde."""
    twee_beelden = (2,)
    gaten = {1: -2}       # = 70 : 7 + [21] : 7

    def __init__(self, a, d):
        self.a, self.d, self.q = a, d, a // d
        self.t, self.e = self.q // 10 * 10, self.q % 10
        self.vorm = "los" if self.q * 2 + 4 <= 56 else "dicht" if self.q + 5 <= 56 else "zak"

    @classmethod
    def voor(cls, a, d):
        q = a // d
        return cls(a, d) if 3 <= d <= 9 and a % d == 0 and 10 < q < 140 and q % 10 else None

    def uitleg(self, stap):
        return [f"{self.d} meeuwen, {self.a} frietjes. Ze willen allemaal evenveel.",
                f"{self.a} is lastig. Snij de berg in twee stukken die wel lukken: {self.t * self.d} en {self.e * self.d}.",
                f"Eerste ronde: elk {self.t}. Maar de buikjes zijn nog leeg (○). Tweede ronde: elk nog {self.e}. Nu pas zijn ze vol (●).",
                f"{self.t} en {self.e}: elke meeuw heeft {self.q} frietjes."][stap]

    def hint(self, stap):
        return ["", f"{self.a} is lastig. Snij de berg in twee stukken die wel lukken. Hoeveel ligt er onder het doek?",
                f"Eerste ronde: elk {self.t}. Maar de buikjes zijn nog leeg (○). Hoeveel krijgt elke meeuw in de tweede ronde?",
                "Hoeveel frietjes heeft elke meeuw nu samen?"][stap]

    def is_denkfout(self, stap, waarde):
        return stap == 3 and waarde == self.t

    def fout_uitleg(self):
        return f"Dan heb je alleen de eerste ronde gedaan. Er liggen nog {self.e * self.d} frietjes. Daar wachten ze op."

    def _rij(self, n, teken):
        if self.vorm == "zak" and n >= 10:
            return " ".join(["██"] * (n // 10))
        return ("" if self.vorm == "dicht" else " ").join(teken * n)

    def _meeuwen(self, g, vol):
        for i in range(self.d):
            g.zet(0, 3 + i, f"╲{'●' if vol else '○'}▶")
        if self.vorm == "zak":
            g.zet(1, 13, "██ = een zak van 10", "grijs")

    def _blok(self, g, x, rij, kleur):
        for i in range(self.d):
            g.zet(x, 3 + i, rij, kleur)

    def teken(self, g, stap, klaar, zoek):
        d, t, e = self.d, self.t, self.e
        tien, rest, brug = self._rij(t, "■"), self._rij(e, "□"), "" if self.vorm == "dicht" else " "
        breed, dicht = len(tien + brug + rest), 5
        self._meeuwen(g, stap == 3 or stap == 2 and klaar and not zoek)
        if stap == 0:
            g.zet(1, 1, f"{d} meeuwen")
            self._blok(g, 65 - breed, tien + brug + self._rij(e, "■"), "geel")
            g.midden(65 - breed, breed, 1, self.a, "geel")
        elif stap == 1:
            wr = min(13, 55 - len(tien)) if zoek else len(rest)
            xr = 65 - wr
            xt = xr - 5 - len(tien)
            self._blok(g, xt, tien, "geel")
            g.midden(xt, len(tien), 1, t * d, "geel")
            if zoek:
                g.doek(xr, 3, wr, d)
                g.midden(xr, wr, 1, "?", "oranje")
            else:
                self._blok(g, xr, rest, "oranje")
                g.midden(xr - 1, wr + 2, 1, e * d, "oranje")
            for i in range(-1, d + 1):
                g.zet(xr - 3, 3 + i, "┄", "grijs")
        elif stap == 2:
            self._blok(g, dicht, tien, "geel")
            g.midden(dicht, len(tien), 1, t, "geel")
            x = dicht + len(tien) + 3
            if zoek:
                g.doek(x, 3, 7, d)
                g.midden(x, 7, 1, "?", "oranje")
            elif klaar:
                self._blok(g, x, rest, "oranje")
                g.midden(x - 1, len(rest) + 2, 1, e, "oranje")
                g.zet(x - 2, 1, "+")
            else:
                self._wachtend(g, rest)
        else:
            w = 26 if zoek else breed
            if zoek:
                g.doek(dicht, 3, w, d)
            else:
                self._blok(g, dicht, tien, "geel")
                self._blok(g, dicht + len(tien + brug), rest, "oranje")
            g.zet(dicht, 1, "├" + "─" * (w - 2) + "┤", "grijs")
            g.midden(dicht, w, 1, f" {'?' if zoek else self.q} ")

    def _wachtend(self, g, rest):
        self._blok(g, 65 - len(rest), rest, "oranje")
        g.midden(64 - len(rest), len(rest) + 2, 1, self.e * self.d, "oranje")

    def teken_fout(self, g):
        tien = self._rij(self.t, "■")
        self._meeuwen(g, False)
        self._blok(g, 5, tien, "geel")
        g.midden(5, len(tien), 1, self.t, "geel")
        self._wachtend(g, self._rij(self.e, "□"))


# ---- breuken optellen -------------------------------------------------------------------------------------

class Reep(Tekening):
    """1/2 + 1/3 = twee repen chocolade, allebei gebroken in 6 blokjes. De blokjes veranderen niet van grootte, dus de 6 blijft."""
    twee_beelden = (2,)

    def __init__(self, x, y):
        self.x, self.y = x, y
        self.noemer = math.lcm(x.denominator, y.denominator)
        self.kolommen = max(x.denominator, y.denominator)
        self.rijen = self.noemer // self.kolommen
        self.m, self.n = int(x * self.noemer), int(y * self.noemer)
        self.bw = max(1, (21 - self.kolommen) // self.kolommen)
        self.bh = (0, 5, 3, 2, 1, 1)[self.rijen]
        self.gaten = {1: 0 if y.denominator == self.noemer else 1}     # de reep die het kind zelf omzet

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

    def is_denkfout(self, stap, waarde):
        return stap == 2 and waarde == self._tellers_en_noemers()

    def _tellers_en_noemers(self):
        return Fraction(self.x.numerator + self.y.numerator, self.x.denominator + self.y.denominator)

    def fout_uitleg(self):
        return (f"Kijk hoe lang dat is: korter dan {max(self.x, self.y)}, en die had je al. Je deed er iets bij. Dan kan het niet minder "
                "worden.")

    @staticmethod
    def _breuk(g, x, breed, y, teller, noemer, kleur):
        g.midden(x, breed, y, teller, kleur)
        g.midden(x, breed, y + 1, "─" * max(len(str(teller)), len(str(noemer))))
        g.midden(x, breed, y + 2, noemer)

    def _tablet(self, g, x, y, stof, groep):
        """Eén reep. stof(i) = (teken, kleur) van blokje i, groep(i) = bij welk stuk het hoort: in een stuk is er geen breuklijn."""
        k_, r_, bw, bh = self.kolommen, self.rijen, self.bw, self.bh
        for r in range(r_):
            for k in range(k_):
                i, x0, y0 = r * k_ + k, x + k * (bw + 1), y + r * (bh + 1)
                rechts = k + 1 < k_ and groep(i) == groep(i + 1)
                onder = r + 1 < r_ and groep(i) == groep(i + k_)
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
        vol = lambda i: melk if i < self.m else puur if i < som else LEEG_   # noqa: E731
        elk = lambda i: i                                                    # noqa: E731
        stap = min(stap, 2)          # de regel met vereenvoudigen: hetzelfde beeld
        if stap == 2 and klaar and not zoek and som > n:      # meer dan 1 reep
            x1, x2 = 32 - w, 35
            self._tablet(g, x1, y, vol, elk)
            self._tablet(g, x2, y, lambda i: vol(i + n), elk)
            self._breuk(g, x1, x2 + w - x1, yb, som, n, "wit")
            return
        leeg = stap == 2 and klaar and not zoek
        for nr, (breuk, aantal, kleur) in enumerate(((self.x, self.m, melk), (self.y, self.n, puur))):
            stuk, dicht = self._stuk(breuk.denominator), stap == 1 and zoek and nr == self.gaten[1]
            heel = stap == 0 or dicht
            self._tablet(g, plek[nr], y, lambda i, s=stuk, b=breuk, k=kleur: k if not leeg and s(i) < b.numerator else LEEG_,
                         stuk if heel else elk)
            boven, onder = (breuk.numerator, breuk.denominator) if stap == 0 else ("?" if dicht else aantal, n)
            self._breuk(g, plek[nr], w, yb, boven, onder, kleur[1])
        g.zet(21, y + h // 2, "+")
        if stap == 2:
            g.zet(43, y + h // 2, "=")
            if zoek:
                g.doek(45, y, 20, h)
                self._breuk(g, 45, 20, yb, "?", "?", "wit")
            else:
                self._tablet(g, plek[2], y, vol if klaar else lambda i: LEEG_, elk)
                if klaar:
                    self._breuk(g, plek[2], w, yb, som, n, "wit")

    def teken_fout(self, g):
        breed, groot, klein = 52, max(self.x, self.y), self._tellers_en_noemers()
        l1 = round(breed * groot)
        l2 = min(l1 - 1, round(breed * klein))
        teller, noemer = self.x.numerator + self.y.numerator, self.x.denominator + self.y.denominator
        for y, tekst, lang, stof in ((2, groot, l1, ("█", "melk") if self.x > self.y else ("▒", "puur")),
                                     (7, f"{teller}/{noemer}", l2, ("▒", "oranje"))):
            g.zet(1, y + 1, tekst)
            g.vak(8, y, lang, 3, *stof)
            g.vak(8 + lang, y, breed - lang, 3, *LEEG_)
        for y, teken in ((5, "│"), (6, "│"), (10, "▲")):
            g.zet(7 + l1, y, teken)


# ---- tijdsduur --------------------------------------------------------------------------------------------

def _uur(m):
    return f"{m // 60 % 24}.{m % 60:02d} u"


def _duur(m):
    u, r = divmod(m, 60)
    return f"{u} u {r} min" if u and r else f"{u} u" if u else f"{r} min"


class Trein(Tekening):
    """Van 9.45 u tot 11.10 u: elk uur is een wagon met precies 60 plaatsen, één per minuut."""
    twee_beelden = (3,)
    gaten = {1: 1, 2: 1}  # 9.45 u + [15] min = 10.00 u

    def __init__(self, begin, eind):
        self.s, self.e = begin, eind
        self.v = -(-begin // 60) * 60      # het volle uur
        self.m1, self.m2, self.t = self.v - begin, eind - self.v, eind - begin

    @classmethod
    def voor(cls, begin, duur):
        """Alleen een duur die over een vol uur springt, en niet op een vol uur begint."""
        return cls(begin, begin + duur) if begin % 60 and -(-begin // 60) * 60 < begin + duur else None

    def uitleg(self, stap):
        u, r = divmod(self.m2, 60)
        if not u:
            verder = f"In de volgende wagon heb je er nog {self.m2} nodig."
        else:
            verder = f"Dan {'een volle wagon' if u == 1 else f'{u} volle wagons'}: {u * 60} minuten."
            verder += f" En nog {r} in de wagon erna: samen {self.m2}." if r else ""
        samen = f"Schuif iedereen samen: {self.t} minuten. "
        samen += (f"Na 60 is een wagon vol, dus {self.t} min = {_duur(self.t)}." if self.t >= 60 else
                  "De wagon is niet vol. Het is dus minder dan een uur.")
        return ["Elke wagon is een uur en heeft precies 60 plaatsen. Eén plaats is één minuut. Hoeveel plaatsen (□) heb je nodig?",
                f"Maak eerst de wagon vol waarin je zit. Van {_uur(self.s)} tot {_uur(self.v)} zijn dat {self.m1} plaatsen.",
                verder, samen][stap]

    def hint(self, stap):
        return ["", "Maak eerst de wagon vol waarin je zit. Hoeveel plaatsen zijn er nog tot het volle uur?",
                f"Hoeveel plaatsen heb je daarna nog nodig, tot {_uur(self.e)}?", "Schuif iedereen samen. Hoeveel minuten is het in het totaal?"][stap]

    def is_denkfout(self, stap, waarde):
        honderd = lambda m: m // 60 * 100 + m % 60     # 9.45 u → 945, alsof een uur 100 minuten heeft   # noqa: E731
        return stap == 3 and waarde == honderd(self.e) - honderd(self.s)

    def fout_uitleg(self):
        return "Een wagon heeft maar 60 plaatsen. Na 60 begint een nieuw uur. Die 40 extra plaatsen (┄) bestaan niet."

    @staticmethod
    def _wagon(g, x, plaats, onder="", telt="", kleur="wit"):
        g.zet(x, 3, "┌" + "─" * 12 + "┐")
        g.zet(x, 9, "└─●" + "─" * 8 + "●─┘")
        for j in range(5):
            g.zet(x, 4 + j, "│")
            g.zet(x + 13, 4 + j, "│")
            for k in range(12):
                g.zet(x + 1 + k, 4 + j, *plaats(k * 5 + j))
        g.midden(x, 14, 10, onder, "grijs")
        g.midden(x, 14, 12, telt, kleur)

    @staticmethod
    def _rij(n):
        """[(uur, aantal uren, x)]: hoogstens 4 wagons. Zijn er meer, dan worden de volle uren in het midden samen één wagon."""
        wagons = [(i, 1) for i in range(n)] if n <= 4 else [(0, 1), (1, n - 2), (n - 1, 1)]
        x0 = (B - (len(wagons) * 15 - 1)) // 2
        return [(i, k, x0 + 15 * nr) for nr, (i, k) in enumerate(wagons)]

    @staticmethod
    def _koppel(g, rij):
        for _, _, x in rij[:-1]:
            g.zet(x + 14, 8, "─")

    def teken(self, g, stap, klaar, zoek):
        if stap == 3 and klaar and not zoek:
            return self._samen(g)
        s, e, v, vrij = self.s, self.e, self.v, ("□", "grijs")
        h0 = s // 60
        rij = self._rij(-(-e // 60) - h0)
        doek1, doek2 = zoek and stap == 1, zoek and stap == 2
        for i, k, x in rij:
            van, eerste = (h0 + i) * 60, i == 0

            def plaats(q, van=van):
                m = van + q
                if m < s or m >= e:
                    return LEEG_
                return (VOL if stap >= 1 else vrij) if m < v else (DEKKEND if stap >= 2 else vrij)
            dicht = doek1 if eerste else doek2
            aantal = (min(van + 60, e) - max(van, s)) * k
            toon = not dicht and stap >= (1 if eerste else 2)
            self._wagon(g, x, plaats, f"× {k}" if k > 1 else f"{(h0 + i) % 24} u", aantal if toon else "", "geel" if eerste else "blauw")
            if dicht:
                g.doek(x + 1, 4, 12, 5)
        self._koppel(g, rij)
        x1, x2, ts, te = rij[0][2], rij[-1][2], _uur(s), _uur(e)
        p1, p2 = x1 + 1 + s % 60 // 5, x2 + 1 + e % 60 // 5 if e % 60 else x2 + 13
        l1, l2 = (max(0, min(B - len(t), p - 3)) for t, p in ((ts, p1), (te, p2)))
        if doek1:
            g.zet(x1 + 4, 1, ts, "oranje")
        else:
            g.zet(l1, 1, ts, "oranje")
            g.zet(p1, 2, "▼", "oranje")
        if doek2:
            g.zet(x2 + 4, 0, te, "oranje")
        else:
            g.zet(l2, 0 if l2 < l1 + len(ts) + 1 else 1, te, "oranje")
            g.zet(p2, 2, "▼", "oranje")
        if stap == 3 and zoek:
            g.midden(0, B, 13, f"{self.m1} + {self.m2} = ?")

    def _samen(self, g):
        rij = self._rij(-(-self.t // 60))
        for i, k, x in rij:
            van = i * 60
            hier = min(60, self.t - van)
            self._wagon(g, x, lambda q, van=van: VOL if van + q < self.m1 else DEKKEND if van + q < self.t else LEEG_,
                        f"× {k}" if k > 1 else "1 uur" if hier == 60 else "", k * 60 if k > 1 else hier)
        self._koppel(g, rij)
        g.midden(0, B, 1, f"{self.t} min" + (f" = {_duur(self.t)}" if self.t >= 60 else ""))

    def teken_fout(self, g):
        self._wagon(g, 8, lambda q: VOL, "1 uur", "60", "geel")
        for y in range(3, 10):
            g.zet(22, y, "┄" * 9, "grijs" if y in (3, 9) else "donker")
        g.midden(22, 8, 12, "40", "grijs")
        g.zet(33, 6, "← bestaat niet")


# ---- oppervlakte -------------------------------------------------------------------------------------------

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
        g.pixels(px, self.STOF)

    def _snede(self, g, x, tot):
        """Een lege lijn recht naar beneden, langs de hoogte."""
        for y in range(tot):
            g.zet(self.X0 + x, y, " ")

    def _maten(self, g, b, h, x=0, toon_h=None):
        w, r, x0 = b * self.t, -(-h * self.t // 2), self.X0 + x * self.t
        g.zet(x0, r, "├" + "─" * (w - 2) + "┤", "grijs")
        g.midden(x0, w, r, f" {b} ", "geel")
        for i in range(r):
            g.zet(self.X0 - 3, i, "┬" if i == 0 else "┴" if i == r - 1 else "│", "grijs")
        g.zet(self.X0 - 4 - len(str(toon_h or h)), r // 2, toon_h or h, "geel")

    def _tel_rijen(self, g, b, h, x):
        for r in range(h):
            g.zet(self.X0 + x * self.t + 2, int((r + .5) * self.t / 2), (r + 1) * b, "wit" if r == h - 1 else "grijs")


class Driehoek(Knip):
    """De ": 2" is het stuk naast de driehoek. Daarna klapt de punt open naar beneden, en passen er hele tegels."""
    twee_beelden = (3,)
    gaten = {2: 0}        # = [24] : 2

    def __init__(self, b, h):
        self.b, self.h, self.t, self.s = b, h, self._tegel(b, h), b * h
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

    def is_denkfout(self, stap, waarde):
        return stap == 3 and waarde == self.s

    def fout_uitleg(self):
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
        elif stap == 2:
            self._vul(g, b, h, self._met_rechthoek, not zoek)
            self._maten(g, b, h)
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
            if not zoek and t >= 4:
                self._nummers(g, h // 2)
            g.zet(self.X0 + b * t + 2, h * t // 8, "?" if zoek else self.s // 2)

    def _nummers(self, g, h):
        for r in range(h):
            for k in range(self.b):
                n, y = r * self.b + k + 1, int((r * self.t + (self.t - 2) / 2) / 2)
                g.zet(self.X0 + k * self.t + max(0, (self.t - 1 - len(str(n))) // 2), y, n, "zwart", "groen")

    def teken_fout(self, g):
        self.teken(g, 2, True, False)


class Parallellogram(Knip):
    """De scheve punt links schuift naar rechts: het wordt een gewone rechthoek."""
    twee_beelden = (1,)

    def __init__(self, b, h, top):
        self.b, self.h, self.top, self.t = b, h, top, self._tegel(b + top, h)

    @classmethod
    def _past(cls, b, h):
        top = min(2, b - 1)
        return cls(b, h, top) if cls._tegel(b + top, h) >= 3 else None

    def uitleg(self, stap):
        return ["Een scheve rechthoek. Hoeveel tegels passen erin?",
                "Knip links de scheve punt af en schuif hem naar rechts. Hij past precies. Er is niets weg en niets bij.",
                f"Nu is het een gewone rechthoek: {self.h} rijen van {self.b}."][stap]

    def hint(self, stap):
        return ["", "Knip links de scheve punt af en schuif hem naar rechts. Hoe hoog is de rechthoek dan? Meet recht naar boven.",
                "Nu is het een gewone rechthoek. Hoeveel tegels passen erin?"][stap]

    def teken(self, g, stap, klaar, zoek):
        b, h, top, t, totaal = self.b, self.h, self.top, self.t, self.b + self.top
        links = lambda y: top * (1 - y / h)      # noqa: E731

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
            if stap and not zoek:
                g.zet(self.X0 + totaal * t + 1, h * t // 4, "→")
        else:
            self._vul(g, totaal, h, recht, stap == 2 and not zoek)
            self._maten(g, b, h, top)
            if stap == 2 and not zoek:
                self._tel_rijen(g, b, h, totaal)
