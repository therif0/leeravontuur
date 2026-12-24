"""Tijd, geld, snelheid en schaal: de urentrein, de komma als muur, twee linialen en de harmonica."""

from decimal import Decimal

from ..getal import fmt
from .basis import B, LEEG, Tekening

VOL, DEKKEND = ("█", "geel"), ("▒", "blauw")


def _uur(m):
    return f"{m // 60 % 24}.{m % 60:02d} u"


def _duur(m):
    u, r = divmod(m, 60)
    return f"{u} u {r} min" if u and r else f"{u} u" if u else f"{r} min"


class Trein(Tekening):
    """Van 9.45 u tot 11.10 u: elk uur is een wagon met precies 60 plaatsen, één per minuut."""
    film = {3: 2}
    gaten = {1: 1, 2: 1}  # 9.45 u + [15] min = 10.00 u

    def __init__(self, begin, eind):
        self.s, self.e = begin, eind
        self.v = -(-begin // 60) * 60      # het volle uur
        self.m1, self.m2, self.t = self.v - begin, eind - self.v, eind - begin
        honderd = [m // 60 * 100 + m % 60 for m in (begin, eind)]     # 9.45 u wordt 945, alsof een uur 100 minuten heeft
        self.denkfouten = {3: honderd[1] - honderd[0]}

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

    def delen(self, stap):
        s, v, e = _uur(self.s), _uur(self.v), _uur(self.e)
        return [[(s, "s"), (e, "e")], [(s, "s"), (None, "x"), (v, "v")], [(v, "v"), (None, "y"), (e, "e")],
                [(self.m1, "x"), (self.m2, "y"), (None, "z")]][stap]

    def fout_uitleg(self, _stap):
        return "Een wagon heeft maar 60 plaatsen. Na 60 begint een nieuw uur. Die 40 extra plaatsen (┄) bestaan niet."

    @staticmethod
    def _wagon(g, x, plaats, onder="", telt="", kleur="wit", deel="z"):
        g.zet(x, 3, "┌" + "─" * 12 + "┐")
        g.zet(x, 9, "└─●" + "─" * 8 + "●─┘")
        for j in range(5):
            g.zet(x, 4 + j, "│")
            g.zet(x + 13, 4 + j, "│")
            for k in range(12):
                stof = plaats(k * 5 + j)
                with g.deel({VOL: "x z", DEKKEND: "y z"}.get(stof, "")):
                    g.zet(x + 1 + k, 4 + j, *stof)
        g.midden(x, 14, 10, onder, "grijs")
        with g.deel(deel):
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
                    return LEEG
                return (VOL if stap >= 1 else vrij) if m < v else (DEKKEND if stap >= 2 else vrij)
            dicht = doek1 if eerste else doek2
            aantal = (min(van + 60, e) - max(van, s)) * k
            toon = not dicht and stap >= (1 if eerste else 2)
            self._wagon(g, x, plaats, f"× {k}" if k > 1 else f"{(h0 + i) % 24} u", aantal if toon else "", "geel" if eerste else "blauw",
                        "x" if eerste else "y")
            if eerste:
                with g.deel("v"):
                    g.vak(x + 13, 4, 1, 5, "│", "wit")
            if dicht:
                g.doek(x + 1, 4, 12, 5)
        self._koppel(g, rij)
        x1, x2, ts, te = rij[0][2], rij[-1][2], _uur(s), _uur(e)
        p1, p2 = x1 + 1 + s % 60 // 5, x2 + 1 + e % 60 // 5 if e % 60 else x2 + 13
        l1, l2 = (max(0, min(B - len(t), p - 3)) for t, p in ((ts, p1), (te, p2)))
        for deel, tekst, dicht, midden, links, rij_, pijl in (("s", ts, doek1, (x1 + 4, 1), l1, 1, p1),
                                                              ("e", te, doek2, (x2 + 4, 0), l2, 0 if l2 < l1 + len(ts) + 1 else 1, p2)):
            with g.deel(deel):
                g.zet(*(midden if dicht else (links, rij_)), tekst, "oranje")
                if not dicht:
                    g.zet(pijl, 2, "▼", "oranje")
        if stap == 3 and zoek:
            g.midden(0, B, 13, f"{self.m1} + {self.m2} = ?")

    def _samen(self, g):
        rij = self._rij(-(-self.t // 60))
        for i, k, x in rij:
            van = i * 60
            hier = min(60, self.t - van)
            self._wagon(g, x, lambda q, van=van: VOL if van + q < self.m1 else DEKKEND if van + q < self.t else LEEG,
                        f"× {k}" if k > 1 else "1 uur" if hier == 60 else "", k * 60 if k > 1 else hier)
        self._koppel(g, rij)
        with g.deel("z"):
            g.midden(0, B, 1, f"{self.t} min" + (f" = {_duur(self.t)}" if self.t >= 60 else ""))
        som, tweede = f"{self.m1} + {self.m2}", str(self.m2)
        x = (B - len(som)) // 2
        g.zet(x, 13, som)
        with g.deel("x"):
            g.zet(x, 13, self.m1, "geel")
        with g.deel("y"):
            g.zet(x + len(som) - len(tweede), 13, tweede, "blauw")

    def teken_fout(self, g, _stap):
        self._wagon(g, 8, lambda q: VOL, "1 uur", "60", "geel")
        for y in range(3, 10):
            g.zet(22, y, "┄" * 9, "grijs" if y in (3, 9) else "donker")
        g.midden(22, 8, 12, "40", "grijs")
        g.zet(33, 6, "← bestaat niet")


VRUCHT = {"appel": "●", "peer": "▲", "banaan": "◀", "kiwi": "■", "sinaasappel": "○"}


def _prijs(cent):
    return f"€ {cent // 100},{cent % 100:02d}"


class Muur(Tekening):
    """3 appels van € 0,65: de komma is een muur. Rechts is plaats tot 99 cent; elke 100 cent klimt eroverheen als 1 euro."""
    film = {1: 3, 2: 3, 3: 2}
    MUUR, CENT = 24, 27

    def __init__(self, soorten):
        """soorten = 2 keer (aantal, cent per stuk, enkelvoud, meervoud)."""
        self.soorten = soorten
        self.cent = [n * c for n, c, _, _ in soorten]
        self.samen = sum(self.cent)
        self.denkfouten = {i: Decimal(c) / 1000 for i, c in enumerate(self.cent, 1) if c >= 100}     # 195 cent wordt 0,195

    @classmethod
    def voor(cls, *soorten):
        kan = all(2 <= n <= 6 and 5 <= c < 100 and c % 5 == 0 for n, c, _, _ in soorten)
        return cls([(n, int(c), een, meer) for n, c, een, meer in soorten]) if kan else None

    @staticmethod
    def _euro(cent):
        return fmt(Decimal(cent) / 100)

    def delen(self, stap):
        (na, pa, _, _), (nb, pb, _, _) = self.soorten
        a, b = self.cent
        return [[(_prijs(pa), "p"), (_prijs(pb), "q"), (na, "a"), (nb, "b")], [(na, "a"), (self._euro(pa), "p"), (None, "A")],
                [(nb, "b"), (self._euro(pb), "q"), (None, "B")], [(self._euro(a), "A"), (self._euro(b), "B"), (None, "S")]][stap]

    def uitleg(self, stap):
        if not stap:
            return "De muur is de komma. Links liggen euro's, rechts centen."
        if stap < 3:
            c = self.cent[stap - 1]
            keer = f"{c // 100} keer" if c >= 200 else "Eén keer"
            wat = f"{keer} 100 cent klimt over de muur als euro." if c >= 100 else "Dat is geen 100, dus alles blijft rechts van de muur."
            return f"{c} cent. {wat} Er staat nu {_prijs(c)}."
        a, b = (c % 100 for c in self.cent)
        wat = ": weer 100 cent over de muur." if a + b >= 100 else ". Dat past nog achter de muur."
        return f"{a} + {b} = {a + b} cent{wat} Op een prijskaartje staat {_prijs(self.samen)}."

    def hint(self, stap):
        if stap == 3:
            return "Euro's bij euro's, centen bij centen. Passen de centen samen nog achter de muur?"
        n, c, _, _ = self.soorten[stap - 1]
        return f"Tel eerst de centen: {n} keer {c}. Elke 100 cent wordt een euro. Die gaat links van de muur." if stap else ""

    def fout_uitleg(self, stap):
        return f"{self.cent[stap - 1]} cent past niet achter de muur: daar is plaats tot 99. Elke volle rij van 100 cent moet erover, als euro."

    def _cent(self, g, y, cent, teken, kleur, van=0):
        """Eén blokje is 5 cent, een volle rij van 20 is 100 cent."""
        for k in range(van // 5, (van + cent) // 5):
            g.zet(self.CENT + k + (k > 9), y, teken, kleur)

    def _rijen(self, g, cent, kleur, pijl=True):
        for i in range(0, cent, 100):
            self._cent(g, 2 + i // 100, min(100, cent - i), "■", kleur)
            if pijl and cent - i >= 100:
                g.zet(self.CENT + 23, 2 + i // 100, "← 100 cent")

    @staticmethod
    def _euros(g, n, x=2):
        for i in range(n):
            g.zet(x + (11 if i > 5 else 0), 2 + i % 6, "● 1 euro", "geel")

    def _som(self, g, cent):
        """€ 1,95 onderaan, met de komma onder de muur. None = het kind zoekt het nog."""
        m, euro = self.MUUR, "?" if cent is None else str(cent // 100)
        g.zet(m - len(euro), 11, euro)
        g.zet(m, 11, ",")
        g.zet(m + 1, 11, "?" if cent is None else f"{cent % 100:02d}")
        if cent is not None:
            g.zet(m - len(euro) - 2, 11, "€")

    def _wand(self, g):
        g.vak(self.MUUR, 1, 1, 9, "█", "wit")
        g.zet(2, 0, "euro", "grijs")
        g.zet(self.CENT, 0, "cent", "grijs")
        g.zet(self.CENT + 29, 12, "■ = 5 cent", "grijs")

    def teken_fout(self, g, stap):
        cent = self.cent[stap - 1]
        self._wand(g)
        self._rijen(g, cent, ("groen", "oranje")[stap - 1])
        g.zet(self.MUUR - 1, 11, "0,")
        g.zet(self.MUUR + 1, 11, cent, "oranje")

    def teken(self, g, stap, beeld, zoek):
        if stap == 0:
            for x, (n, c, een, _), dn, dp, kleur in zip((4, 38), self.soorten, "ab", "pq", ("groen", "geel")):
                for i in range(n):
                    with g.deel(dn):
                        g.zet(x, 2 + i * 2, f"{VRUCHT.get(een, '●')} {een}", kleur)
                    with g.deel(dp):
                        g.zet(x + 14, 2 + i * 2, _prijs(c))
            return
        self._wand(g)
        if stap < 3:
            self._soort(g, stap - 1, beeld, zoek)
        else:
            self._samen(g, beeld, zoek)

    def _soort(self, g, nr, beeld, zoek):
        (n, c, _, _), cent, kleur = self.soorten[nr], self.cent[nr], ("groen", "oranje")[nr]
        dn, dp, som = "ab"[nr], "pq"[nr], "AB"[nr]
        if zoek or beeld == 0:
            for i in range(n):
                with g.deel(dn + " " + dp):
                    self._cent(g, 2 + i, c, "■", kleur)
                with g.deel(dp):
                    g.zet(self.CENT + 23, 2 + i, c)
            with g.deel(dn):
                g.zet(self.CENT, 9, f"{n} rijen", "grijs")
            if zoek:
                self._som(g, None)
        elif beeld == 1:
            self._rijen(g, cent, kleur)
        else:
            with g.deel(som):
                self._euros(g, cent // 100)
                self._cent(g, 2, cent % 100, "■", kleur)
                self._som(g, cent)
            with g.deel(dn):
                g.zet(self.CENT, 9, f"{n} keer", "grijs")
            with g.deel(dp):
                g.zet(self.CENT + 8, 9, f"{c} cent", "grijs")

    def _samen(self, g, beeld, zoek):
        klaar, breed = beeld and not zoek, max(len(meer) for _, _, _, meer in self.soorten)
        for i, (cent, (_, _, _, meer), kleur) in enumerate(zip(self.cent, self.soorten, ("groen", "oranje"))):
            with g.deel("AB"[i]):
                naam = f"{meer.ljust(breed)} {self._euro(cent)}"
                g.zet(min(self.CENT + 23, B - len(naam)), 4 + i, naam, kleur)
                if not klaar:
                    self._euros(g, cent // 100, 2 + 11 * i)
                    self._cent(g, 2 + i, cent % 100, "■□"[i], kleur)
        if not klaar:
            if zoek:
                self._som(g, None)
            return
        a, b = (c % 100 for c in self.cent)
        with g.deel("S"):
            self._euros(g, self.samen // 100)
            if a + b >= 100:
                self._cent(g, 2, self.samen % 100, "□", "oranje")
            else:
                self._cent(g, 2, a, "■", "groen")
                self._cent(g, 2, b, "□", "oranje", a)
            self._som(g, self.samen)


REIZIGER = {"Een auto": (" ██ ", "●──●"), "Een trein": ("███▶", "●●●●"), "Een fietser": (" ●┐ ", "○─┴○"), "Een wandelaar": (" ●  ", " ╱╲ ")}


class Linialen(Tekening):
    """16 km/u, 1 u 30 min lang: een balk van tijd boven een weg. Halverwege de tijd ben je halverwege de weg."""
    film = {2: 3}
    UUR = 20              # zoveel kolommen is een uur

    def __init__(self, v, minuten, wie):
        self.v, self.m, self.wie = v, minuten, wie
        self.uren, self.half = divmod(minuten, 60)
        self.tijd = Decimal(minuten) / 60
        self.km = v * self.tijd
        self.denkfouten = {2: v * minuten} if self.half else {}         # de minuten als uren gebruikt

    @classmethod
    def voor(cls, v, minuten, wie):
        return cls(v, minuten, wie) if minuten in (60, 90, 120, 150, 180) and v < 1000 else None

    def delen(self, stap):
        v, h = self.v, fmt(self.tijd)
        if self.half:
            return [[(v, "v"), (f"{self.uren} u 30 min", "m")], [(self.m, "m"), (60, "u"), (None, "h")], [(v, "v"), (h, "h"), (None, "d")]][stap]
        return [[(v, "v"), (h, "h")], [(v, "v"), (None, "h")], [(None, "d")]][stap]

    def uitleg(self, stap):
        v, u, h, km = self.v, self.uren, fmt(self.tijd), fmt(self.km)
        eerst = f"Bovenaan loopt de tijd, onderaan de weg. In elk uur gaat het {v} km vooruit."
        if self.half:
            heel = "Een vol uur" if u == 1 else f"{u} volle uren"
            return [eerst, f"60 minuten is een uur, 30 minuten is een half uur. Samen {h} uur.",
                    f"{heel} en een half uur: {u * v} + {fmt(Decimal(v) / 2)} = {km} km."][stap]
        return [eerst, f"{h} uur, dus {h} keer {v} km." if u > 1 else f"Eén uur, dus één keer {v} km.",
                f"Aan het einde van de tijd ben je ook aan het einde van de weg: {km} km."][stap]

    def hint(self, stap):
        if self.half:
            return ["", f"De snelheid is per uur. Zet dus eerst de minuten om in uren. Hoeveel keer past 60 in {self.m}?",
                    f"In een uur {self.v} km, in een half uur de helft daarvan."][stap]
        return ["", f"In elk uur {self.v} km. Hoeveel keer is dat?", "Hoe ver ben je dan?"][stap]

    def fout_uitleg(self, _stap):
        return f"Dan zou het {self.m} uur duren. Dat is meer dan {self.m // 24} dagen. Het waren {self.m} minuten."

    def _balk(self, g, y, delen="", eerste=""):
        for i in range(self.uren + bool(self.half)):
            with g.deel(delen + ("" if i else eerste)):
                g.vak(i * self.UUR, y, (self.UUR if i < self.uren else self.UUR // 2) - 1, 2, "█", "geel")

    def teken_fout(self, g, _stap):
        self._balk(g, 2)
        g.zet(0, 1, f"{self.m} minuten", "geel")
        g.zet(0, 6, f"{self.m} uur", "oranje")
        g.vak(0, 7, 60, 2, "▒", "oranje")
        g.vak(60, 7, 1, 2, "┄┄┄┄┄▶", "oranje")
        g.zet(0, 10, "en dan nog veel verder dan dit scherm")

    def teken(self, g, stap, beeld, zoek):
        uur, eind, half = self.UUR, int(self.tijd * self.UUR), self.half
        if stap == 1 and zoek and not half:
            g.doek(0, 1, 60, 3)
            g.zet(0, 7, "─" * 60, "grijs")
            with g.deel("v"):
                g.haak(0, uur, 8, f"{self.v} km", "blauw")
            return
        if half:
            tijd = (f"{self.uren} u 30 min", f"{self.m} min", f"{fmt(self.tijd)} uur")[stap]
        else:
            tijd = f"{self.uren} uur"
        with g.deel("m" if half and stap < 2 else "h"):
            g.haak(0, eind, 0, tijd, "geel")
        self._balk(g, 1, "m" if stap == 1 and half else "m h", " u")
        for i in range(self.uren + bool(half)):
            heel = i < self.uren
            with g.deel("m" if i else "m u"):
                g.midden(i * uur, (uur if heel else uur // 2) - 1, 3, ("60 min" if half else "1 uur") if heel else "30 min", "grijs")
        if half and stap == 1:
            with g.deel("h"):
                g.zet(0, 5, f"{self.m} min = {'?' if zoek else fmt(self.tijd)} uur")
            return
        g.zet(0, 7, "─" * eind, "grijs")
        g.zet(eind - 1, 4, "│", "grijs")
        with g.deel("v"):
            for i in range(self.uren):
                g.haak(i * uur, uur, 8, f"{self.v} km", "blauw")
            if half:
                g.haak(self.uren * uur, uur // 2, 8, "helft", "blauw")
        x = (0, eind // 2 - 2, eind - 5)[min(beeld, 2)] if stap == 2 and not zoek else 0
        for j, rij in enumerate(REIZIGER.get(self.wie, REIZIGER["Een auto"])):
            g.zet(x, 5 + j, rij)
        if stap == 2 and (zoek or beeld >= 2):
            with g.deel("d"):
                g.haak(0, eind, 11, f"{'?' if zoek else fmt(self.km)} km")


class Harmonica(Tekening):
    """Schaal 1 : 200: elke cm op de kaart is een dichte harmonica. Trek ze open, en elke 100 cm klikt samen tot 1 meter."""
    film = {0: 3, 2: 2}

    def __init__(self, schaal, cm):
        self.schaal, self.cm = schaal, cm
        self.echt = schaal * cm
        self.meter = self.echt // 100
        self.denkfouten = {2: self.echt}         # de cm nooit samengepakt tot meter

    @classmethod
    def voor(cls, schaal, cm):
        return cls(schaal, cm) if schaal % 100 == 0 and schaal <= 2000 and 2 <= cm <= 12 else None

    def delen(self, stap):
        return [[(1, "e"), (self.schaal, "s"), (self.cm, "c")], [(self.cm, "c"), (self.schaal, "s"), (None, "T")], [(self.echt, "T"), (None, "m")]][stap]

    def uitleg(self, stap):
        return [f"Elke cm op de kaart is een dichte harmonica. Trek je hem open, dan is hij in het echt {self.schaal} cm lang.",
                f"{self.cm} harmonica's van {self.schaal} cm: samen {self.echt} cm.",
                f"Elke 100 cm klikt samen tot 1 meter (│). Dat zijn er {self.meter}."][stap]

    def hint(self, stap):
        return ["", "Trek ze allemaal open. Hoeveel cm is dat samen?", f"100 cm is 1 meter. Hoeveel keer zit 100 in {self.echt}?"][stap]

    def fout_uitleg(self, _stap):
        return f"{self.echt} is het aantal centimeter. Voor 1 meter heb je er 100 nodig."

    def teken_fout(self, g, _stap):
        g.zet(0, 1, "1 cm")
        g.zet(8, 1, "│", "geel")
        g.zet(0, 4, "1 m")
        g.vak(8, 4, 50, 2, "│", "geel")
        g.zet(8, 6, "= 100 cm")
        g.zet(0, 9, f"{self.echt} cm = {self.meter} m")
        g.zet(0, 11, f"{self.echt} m is 100 keer zo ver.", "oranje")

    def _kaart(self, g):
        for i in range(self.cm):
            with g.deel("c" if i else "c e"):
                g.vak(i * 5, 1, 4, 2, "█", "blauw")

    def _open(self, g, breed):
        for i in range(self.cm if breed == 2 else 1):
            g.zet(i * 5, 4 if breed == 2 else 6, "╱╲" * breed, "geel")
            g.zet(i * 5, 5 if breed == 2 else 7, "╲╱" * breed, "geel")

    def teken(self, g, stap, beeld, zoek):
        if stap == 0:
            self._kaart(g)
            with g.deel("c"):
                g.zet(0, 0, f"{self.cm} cm op de kaart", "blauw")
            with g.deel("e"):
                g.zet(0, 3, "1 cm")
            g.zet(0, 5, "trek één cm open:", "grijs")
            with g.deel("s"):
                if beeld:
                    self._open(g, 10 if beeld == 1 else 30)
                else:
                    g.vak(0, 6, 4, 2, "│", "geel")
                if beeld >= 2:
                    g.haak(0, 60, 9, f"{self.schaal} cm in het echt", "geel")
        elif stap == 1:
            self._kaart(g)
            with g.deel("c"):
                g.zet(0, 0, f"{self.cm} keer", "blauw")
            with g.deel("s"):
                self._open(g, 2)
                for i in range(self.cm):
                    g.zet(i * 5, 6, self.schaal, "geel")
            with g.deel("T"):
                g.haak(0, max(9, self.cm * 5 - 1), 8, "?" if zoek else self.echt)
            g.zet(0, 10, "alles in cm", "grijs")
        else:
            with g.deel("T"):
                g.zet(0, 0, f"{self.echt} cm", "geel")
            g.zet(0, 1, "100 cm = 1 m", "grijs")
            if zoek:
                g.doek(0, 3, 65, 7)
                g.zet(0, 12, "? m")
            elif not beeld:
                self._open(g, 2)
            else:
                with g.deel("m"):
                    for i in range(self.meter):
                        k = i % 60
                        g.zet(k + k // 10, 3 + i // 60 * 2, "│")
                    g.zet(0, 12, f"{self.meter} m")
                if self.meter > 20:
                    g.zet(10, 12, "tussen 2 openingen staan er 10", "grijs")
