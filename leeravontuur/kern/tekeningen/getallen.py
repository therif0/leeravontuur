"""Hoofdrekenen: de meeuwen (splitsen), de kikker (compenseren) en de staven (helft en dubbel)."""

from decimal import Decimal

from ..getal import fmt
from .basis import B, Tekening


class Meeuwen(Tekening):
    """91 : 7 = 7 meeuwen die 91 frietjes delen in 2 rondes. Een buikje is pas vol (●) na de tweede ronde."""
    film = {2: 2}
    speel = 1             # de berg in twee stukken
    gaten = {1: -2}       # = 70 : 7 + [21] : 7

    def __init__(self, a, d):
        self.a, self.d, self.q = a, d, a // d
        self.t, self.e = self.q // 10 * 10, self.q % 10
        self.denkfouten = {3: self.t}      # alleen de eerste ronde
        self.vorm = "los" if self.q * 2 + 4 <= 56 else "dicht" if self.q + 5 <= 56 else "zak"

    @classmethod
    def voor(cls, a, d):
        q = a // d
        return cls(a, d) if 3 <= d <= 9 and a % d == 0 and 10 < q < 140 and q % 10 else None

    def delen(self, stap):
        return [[(self.a, "a"), (self.d, "d")], [(self.t * self.d, "T"), (self.d, "d"), (None, "E")], [(self.t, "t"), (None, "e")],
                [(None, "q")]][stap]

    def uitleg(self, stap):
        return [f"{self.d} meeuwen, {self.a} frietjes. Ze willen allemaal evenveel.",
                f"{self.a} is lastig. Snij de berg in twee stukken die wel lukken: {self.t * self.d} en {self.e * self.d}.",
                f"Eerste ronde: elk {self.t}. Maar de buikjes zijn nog leeg (○). Tweede ronde: elk nog {self.e}. Nu pas zijn ze vol (●).",
                f"{self.t} en {self.e}: elke meeuw heeft {self.q} frietjes."][stap]

    def hint(self, stap):
        return ["", f"{self.a} is lastig. Snij de berg in twee stukken die wel lukken. Hoeveel ligt er onder het doek?",
                f"Eerste ronde: elk {self.t}. Maar de buikjes zijn nog leeg (○). Hoeveel krijgt elke meeuw in de tweede ronde?",
                "Hoeveel frietjes heeft elke meeuw nu samen?"][stap]

    def fout_uitleg(self, _stap):
        return f"Dan heb je alleen de eerste ronde gedaan. Er liggen nog {self.e * self.d} frietjes. Daar wachten ze op."

    def _rij(self, n, teken):
        if self.vorm == "zak" and n >= 10:
            return " ".join(["██"] * (n // 10))
        return ("" if self.vorm == "dicht" else " ").join(teken * n)

    def _meeuwen(self, g, vol):
        with g.deel("d"):
            for i in range(self.d):
                g.zet(0, 3 + i, f"╲{'●' if vol else '○'}▶")

    def _blok(self, g, deel, x, rij, kleur, kop, rand=0):
        """De frietjes van alle meeuwen, met het getal erboven."""
        with g.deel(deel):
            for i in range(self.d):
                g.zet(x, 3 + i, rij, kleur)
            g.midden(x - rand, len(rij) + 2 * rand, 1, kop, kleur)

    def teken(self, g, stap, klaar, zoek):
        d, t, e = self.d, self.t, self.e
        tien, rest, brug = self._rij(t, "■"), self._rij(e, "□"), "" if self.vorm == "dicht" else " "
        breed, dicht = len(tien + brug + rest), 5
        if self.vorm == "zak" and not (stap == 3 and zoek):
            g.zet(1, 13, "██ = een zak van 10", "grijs")
        self._meeuwen(g, stap == 3 or stap == 2 and klaar and not zoek)
        if stap == 0:
            with g.deel("d"):
                g.zet(1, 1, f"{d} meeuwen")
            self._blok(g, "a", 65 - breed, tien + brug + self._rij(e, "■"), "geel", self.a)
        elif stap == 1:
            wr = min(13, 55 - len(tien)) if zoek else len(rest)
            xr = 65 - wr
            self._blok(g, "T", xr - 5 - len(tien), tien, "geel", t * d)
            if zoek:
                g.doek(xr, 3, wr, d)
                g.midden(xr, wr, 1, "?", "oranje")
            else:
                self._blok(g, "E", xr, rest, "oranje", e * d, 1)
            for i in range(-1, d + 1):
                g.zet(xr - 3, 3 + i, "┄", "grijs")
        elif stap == 2:
            self._blok(g, "t", dicht, tien, "geel", t)
            x = dicht + len(tien) + 3
            if zoek:
                g.doek(x, 3, 7, d)
                g.midden(x, 7, 1, "?", "oranje")
            elif klaar:
                self._blok(g, "e", x, rest, "oranje", e, 1)
                g.zet(x - 2, 1, "+")
            else:
                self._blok(g, "e", 65 - len(rest), rest, "oranje", e * d, 1)
        else:
            w = 26 if zoek else breed
            if zoek:
                g.doek(dicht, 3, w, d)
            else:
                self._blok(g, "q", dicht, tien, "geel", "")
                self._blok(g, "q", dicht + len(tien + brug), rest, "oranje", "")
            with g.deel("q"):
                g.haak(dicht, w, 1, "?" if zoek else self.q)

    def teken_fout(self, g, _stap):
        rest = self._rij(self.e, "□")
        self._meeuwen(g, False)
        self._blok(g, "", 5, self._rij(self.t, "■"), "geel", self.t)
        self._blok(g, "", 65 - len(rest), rest, "oranje", self.e * self.d, 1)


class Kikker(Tekening):
    """347 + 99: de kikker maakt alleen ronde sprongen. Hij springt 100, komt één te ver neer, en springt dat stukje terug."""
    film = {1: 3, 2: 3}

    def __init__(self, a, b, rond, plus):
        self.a, self.b, self.rond, self.te_ver, self.plus = a, b, rond, rond - b, plus
        self.kant = 1 if plus else -1
        self.neer, self.juist, self.mis = (a + self.kant * x for x in (rond, b, rond + self.te_ver))
        self.heen, self.terug = ("+", "−") if plus else ("−", "+")
        self.denkfouten = {2: self.mis} if self.mis > 0 else {}

    @classmethod
    def voor(cls, a, b, rond, plus):
        a, b, rond = Decimal(a), Decimal(b), Decimal(rond)
        kan = rond > b > 0 and (plus or a > rond) and max(len(fmt(x)) for x in (a, a + rond, a - rond, a + b, a - b)) <= 9
        return cls(a, b, rond, plus) if kan else None

    def delen(self, stap):
        a, b, rond, neer, te_ver = (fmt(x) for x in (self.a, self.b, self.rond, self.neer, self.te_ver))
        return [[(a, "a"), (b, "b")], [(a, "a"), (rond, "R"), (None, "M")], [(neer, "M"), (te_ver, "k"), (None, "C")]][stap]

    def uitleg(self, stap):
        verder, terug = ("vooruit", "terug") if self.plus else ("achteruit", "vooruit")
        return [f"{fmt(self.b)} is een lastige sprong. Deze kikker maakt alleen ronde sprongen.",
                f"{fmt(self.rond)} springt makkelijk. Hij komt neer op {fmt(self.neer)}. Maar dat is {fmt(self.te_ver)} te ver.",
                f"Te ver {verder}, dus een klein sprongetje {terug}: {fmt(self.juist)}."][stap]

    def hint(self, stap):
        return ["", f"De kikker springt {fmt(self.rond)} {'vooruit' if self.plus else 'achteruit'}. Waar komt hij neer?",
                f"Hij sprong {fmt(self.te_ver)} te ver. Dus nu {fmt(self.te_ver)} {'terug' if self.plus else 'vooruit'}."][stap]

    def fout_uitleg(self, _stap):
        return f"Je was al {fmt(self.te_ver)} te ver. Zo kom je nog verder van {fmt(self.juist)}. Spring de andere kant op."

    def teken(self, g, stap, beeld, zoek):
        self._weg(g, stap, 0 if zoek else beeld, zoek)

    def teken_fout(self, g, _stap):
        self._weg(g, "fout", 2, False)

    def _weg(self, g, stap, beeld, zoek):
        fout, er = stap == "fout", beeld >= 2 and not zoek
        xs, xc, xm, xf = (x if self.plus else B - 1 - x for x in ((5, 25, 42, 60) if fout else (5, 38, 59, 0)))
        g.zet(0, 9, "─" * B, "grijs")
        for a, b, toon in ((xs, xc, True), (xc, xm, stap != 0), (xm, xf, fout)):
            if toon:
                g.midden(min(a, b), abs(a - b) + 1, 9, "┄┄┄", "grijs")
        g.zet(0, 13, "┄ = hier is een stuk van de weg weggelaten", "grijs")

        def plek(deel, x, tekst, kleur):
            tekst = tekst if tekst == "?" else fmt(tekst)
            with g.deel(deel):
                g.zet(x, 9, "┴")
                g.zet(max(0, min(B - len(tekst), x - len(tekst) // 2)), 10, tekst, kleur)

        def kikker(x, y):
            g.zet(x - 1, y, "●─●", "groen")
            g.zet(x - 1, y + 1, "╱█╲", "groen")

        def boog(deel, a, b, y, tekst, kleur, lijn="─"):
            links, rechts = min(a, b), max(a, b)
            with g.deel(deel):
                g.zet(links, y, "┌" + lijn * (rechts - links - 1) + "┐", kleur)
                for j in range(y + 1, 6):
                    g.zet(a, j, "│", kleur)
                    g.zet(b, j, "│", kleur)
                g.zet(b, 6, "▼", kleur)
                g.midden(links, rechts - links + 1, y, f" {tekst} ", kleur)
        if stap != 0:
            boog("R", xs, xm, 0, f"{self.heen} {fmt(self.rond)}", "geel")
        plek("a", xs, self.a, "wit")
        if stap == 0:
            boog("b", xs, xc, 3, f"{self.heen} {fmt(self.b)}", "grijs", "┄")
            plek("", xc, "?", "wit")
            kikker(xs, 7)
        elif stap == 1:
            plek("M", xm, self.neer if er else "?", "geel")
            kikker(*(((xs + xm) // 2, 2) if beeld == 1 else (xm if er else xs, 7)))
        elif stap == 2:
            plek("M", xm, self.neer, "geel")
            boog("k", xm - 3 * self.kant, xc, 3, f"{self.terug} {fmt(self.te_ver)}", "oranje")
            plek("C", xc, self.juist if er else "?", "groen")
            kikker(*(((xc + xm) // 2, 5) if beeld == 1 else (xc if er else xm, 7)))
        else:
            plek("", xm, self.neer, "geel")
            boog("", xm + 3 * self.kant, xf, 3, f"{self.heen} {fmt(self.te_ver)}", "oranje")
            plek("", xf, self.mis, "oranje")
            plek("", xc, self.juist, "groen")
            kikker(xf, 7)


def _staven(g, x, y, n):
    for i in range(n):
        g.zet(x + i % 10 * 3, y + i // 10, "██", "geel")


def _stukjes(g, x, y, n):
    for i in range(n):
        g.zet(x + i % 10 * 2, y + i // 10, "□", "oranje")


class Helft(Tekening):
    """De helft van 76: 7 staven van 10 gaan over 2 borden. De zevende staaf heeft geen vriendje, dus die breekt in 10 stukjes."""
    gaten = {2: -2}       # = 140 : 2 + [19] : 2

    def __init__(self, a):
        self.a, self.staven, self.los = a, a // 10, a % 10
        self.over = self.staven % 2                     # één staaf heeft geen vriendje
        self.paren = self.staven - self.over
        self.rest = a - self.paren * 10
        self.film = {2: 3, 3: 2} if self.over else {3: 2}
        self.denkfouten = {4: self._half(self.paren * 10 + self.los)} if self.over else {}     # de staaf van 10 vergeten

    @staticmethod
    def _half(n):
        return Decimal(n) / 2

    @classmethod
    def voor(cls, a):
        return cls(int(a)) if a == int(a) and 20 < a < 1000 and a % 20 else None

    def delen(self, stap):
        return [[(self.a, "a")], [(self.a, "a"), (None, "w")], [(self.paren * 10, "E"), (None, "r")], [(self.paren * 5, "e"), (None, "h")],
                [(None, "z")]][stap]

    def uitleg(self, stap):
        rest, half = self.rest, fmt(self._half(self.rest))
        if self.over:
            breek = "Eén staaf heeft geen vriendje. Breek hem in 10 losse stukjes." + (f" Met die {self.los} erbij heb je er {rest}." if self.los else "")
        else:
            breek = f"De staven gaan in paren. Er {'blijven' if rest > 1 else 'blijft'} {rest} {'losse stukjes' if rest > 1 else 'los stukje'} over."
        if rest % 2:
            deel = (f"Elk bord krijgt {rest // 2} stukjes. " if rest > 1 else "") + f"Het laatste breekt in 2: elk nog een half (0,5). Dat is {half}."
        else:
            deel = f"Elk bord krijgt {half} {'losse stukjes' if rest > 2 else 'los stukje'}."
        return ["Een staaf (██) is 10. Een los stukje (□) is 1.", "De helft: eerlijk verdelen over 2 borden.", breek, deel,
                f"Op elk bord ligt evenveel: {fmt(self._half(self.a))}."][stap]

    def hint(self, stap):
        over = "Eén staaf blijft over: breek hem. Hoeveel losse stukjes heb je dan?" if self.over else "Wat blijft er over?"
        return ["", "De helft nemen: over hoeveel borden verdeel je dan?", f"{self.paren * 10} lukt in hele staven. {over}",
                "De staven zijn verdeeld. Verdeel nu wat er los ligt.", "Kijk naar één bord. Hoeveel ligt erop?"][stap]

    def fout_uitleg(self, _stap):
        return "Er ligt nog een hele staaf van 10 tussen de borden. Breek hem en verdeel hem ook."

    @staticmethod
    def _bord(g, x, y, breed, hoog):
        g.zet(x, y, "┌" + "─" * (breed - 2) + "┐", "grijs")
        g.zet(x, y + hoog - 1, "└" + "─" * (breed - 2) + "┘", "grijs")
        for j in range(1, hoog - 1):
            g.zet(x, y + j, "│", "grijs")
            g.zet(x + breed - 1, y + j, "│", "grijs")

    def teken(self, g, stap, beeld, zoek):
        if stap <= 1:
            with g.deel("a"):
                g.zet(2, 0, self.a)
                _staven(g, 2, 1, self.staven)
                _stukjes(g, 2, 2 + -(-self.staven // 10), self.los)
            if stap and zoek:
                g.doek(35, 1, 29, 12)
            elif stap:
                with g.deel("w"):
                    for i in (0, 1):
                        self._bord(g, 35, 1 + i * 6, 29, 5)
                        g.midden(35, 29, 3 + i * 6, f"bord {i + 1}")
        elif stap == 2:
            with g.deel("E"):
                g.zet(2, 0, self.paren * 10, "geel")
                _staven(g, 2, 1, self.paren)
            if zoek:
                g.zet(36, 0, "?", "oranje")
                g.doek(36, 2, 28, 5)
            elif self.over and beeld < 2:
                g.zet(36, 0, "10 breekt" if beeld else "10 blijft over")
                g.zet(36, 2, "█  █" if beeld else "██", "geel")
                _stukjes(g, 36, 4, self.los)
            else:
                with g.deel("r"):
                    g.zet(36, 0, self.rest, "oranje")
                    if self.over:
                        _stukjes(g, 36, 2, 10)
                    _stukjes(g, 36, 4 if self.over else 2, self.los)
        else:
            self._borden(g, stap, beeld, zoek, self.rest)

    def teken_fout(self, g, _stap):
        self._borden(g, "fout", 9, False, self.los)
        g.midden(0, B, 11, "██", "geel")
        g.midden(0, B, 12, "nog 10")

    def _borden(self, g, stap, beeld, zoek, stukjes):
        onder = 2 + -(-self.paren // 20)
        for i, x in enumerate((0, 35)):
            self._bord(g, x, 0, 31, 9)
            if stap == 4:
                with g.deel("z"):
                    g.haak(x, 31, 10, "?" if zoek else fmt(self._half(self.a)))
                if zoek:
                    g.doek(x + 1, 1, 29, 7)
                    continue
            with g.deel("e z"):
                _staven(g, x + 1, 1, self.paren // 2)
            if stap == 3:
                with g.deel("e"):
                    g.zet(x + 1, 10, self.paren * 5, "geel")
                g.zet(x + 6, 10, "+")
                with g.deel("h"):
                    g.zet(x + 8, 10, "?" if zoek or not beeld else fmt(self._half(stukjes)), "oranje")
            if stap == 3 and zoek:
                g.doek(x + 1, onder, 29, 1)
            elif stap != 3 or beeld:
                with g.deel("h z"):
                    _stukjes(g, x + 1, onder, stukjes // 2)
                    if stukjes % 2:
                        g.zet(x + 1 + stukjes // 2 * 2, onder, "▶" if i else "◀", "oranje")
        if stap == 3 and not beeld and not zoek:
            _stukjes(g, 24, 12, stukjes)
        elif stap != "fout" and stukjes % 2 and not zoek:
            g.zet(0, 13, "◀ en ▶ zijn samen één stukje", "grijs")


class Dubbel(Tekening):
    """Het dubbel van 165: leg hetzelfde 2 keer neer, en tel dan per soort samen: blokken, staven en stukjes."""
    gaten = {1: 0}        # [2] × 165

    def __init__(self, a):
        self.a, self.h, self.t, self.e = a, a // 100, a // 10 % 10, a % 10

    @classmethod
    def voor(cls, a):
        return cls(int(a)) if a == int(a) and 11 <= a < 500 and a % 10 and a // 10 % 10 else None

    def delen(self, stap):
        def soorten(keer):
            return [*([(self.h * 100 * keer, "H")] if self.h else []), (self.t * 10 * keer, "t"), (None, "o")]
        return [[(self.a, "a")], [(None, "w"), (self.a, "a")], soorten(1), soorten(2), [(None, "z")]][stap]

    def uitleg(self, stap):
        return ["Een blok is 100, een staaf is 10, een los stukje (□) is 1." if self.h else "Een staaf is 10, een los stukje (□) is 1.",
                "Het dubbel is 2 keer hetzelfde.", f"Verdubbel elke soort apart: {'de blokken, ' if self.h else ''}de staven en de stukjes.",
                "Tel per soort de 2 rijen samen.", f"Alles samen is {self.a * 2}."][stap]

    def hint(self, stap):
        return ["", "Het dubbel: hoeveel keer leg je het neer?", "Verdubbel elke soort apart. Hoeveel losse stukjes had je?",
                "En nu de losse stukjes van de 2 rijen samen.", "Tel alles samen. Begin met het grootste."][stap]

    def teken(self, g, stap, _beeld, zoek):
        xh, xt, xo = 6, 28 if self.h else 12, 48 if self.h else 36

        def rij(y):
            with g.deel("H z"):
                for i in range(self.h):
                    g.vak(xh + i * 5, y, 4, 3, "█", "blauw")
            with g.deel("t z"):
                for i in range(self.t):
                    g.vak(xt + i * 2, y, 1, 3, "█", "geel")
            with g.deel("o z"):
                _stukjes(g, xo, y + 1, self.e)

        def kop(y, keer):
            for deel, x, n, kleur in (("H", xh, self.h * 100, "blauw"), ("t", xt, self.t * 10, "geel"), ("o", xo, self.e, "oranje")):
                if n:
                    with g.deel(deel):
                        g.zet(x, y, "?" if zoek and deel == "o" else n * keer, kleur)
        with g.deel("a"):
            rij(2)
            if stap <= 1:
                g.midden(0, B, 0, self.a)
        if stap == 1 and zoek:
            g.doek(4, 6, 62, 4)
        elif stap:
            with g.deel("w"):
                rij(6)
                if stap == 1:
                    g.zet(1, 3, "1")
                    g.zet(1, 7, "2")
        if stap == 2:
            kop(0, 1)
        elif stap == 3:
            kop(10, 2)
        elif stap == 4:
            with g.deel("z"):
                g.haak(xh, 60, 12, "?" if zoek else self.a * 2)
        if zoek and stap in (2, 3):
            g.doek(xo, 2, 18, 7)
