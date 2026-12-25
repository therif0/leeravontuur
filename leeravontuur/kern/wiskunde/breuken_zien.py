"""Wiskunde › Breuken › Breuken zien (1.20; werk/afgewerkt/wiskunde/breuken.md, deel C). Zonder curses.

Het kind ziet een breuk als een deel van een geheel, vóór het ermee rekent: de breukenmuur (`muur`), elk stuk van een
balk in kleinere stukken snijden (`snijden`), snijden tot je kan optellen of aftrekken (`som`), en "waarom?" bij twee
balken (`waarom`). De foute keuzes bij "waarom?" zijn trucs en misverstanden, geen willekeurige zinnen.
"""

import math
from fractions import Fraction

from ..beeld_les import met_beeld, stukken, zonder_regels
from ..getal import GetypteBreuk, lees_breuk
from ..modellen import Breukbalk, Breukbalken, Snijbalken, meerkeuze
from ..onderwerp import Vraag
from . import les_beeld as LES
from .breuken import BALK_MAX, SPIEKBRIEF, _Breuken

F = Fraction
NAMEN = {2: "halven", 3: "derden", 4: "vierden", 5: "vijfden", 6: "zesden", 7: "zevenden", 8: "achtsten",
         9: "negenden", 10: "tienden", 12: "twaalfden", 14: "veertienden", 15: "vijftienden", 16: "zestienden",
         18: "achttienden", 20: "twintigsten"}
WAAROM = ("gelijk", "noemer", "rest", "optellen", "gelijknamig", "helft")


@met_beeld(**LES.BREUKEN, regels=lambda v, _p: LES.breuken_zien(v, NAMEN), beeld=LES.beeld_breuken,
           kort=zonder_regels(stukken(SPIEKBRIEF, "BREUKEN ZIEN"), "1/3 ", "3/9 "), wat="breuken")
class BreukenZien(_Breuken):
    id = "wiskunde.breuken.zien"
    naam = "Breuken zien"
    spiek_kop = "BREUKEN ZIEN"
    omschrijving = "de breukenmuur, balken snijden, waarom?"
    denkfouten = {"verkeerde_noemer": "in een ander aantal stukken gesneden dan gevraagd",
                  "stukken_ongelijk": "opgeteld of afgetrokken met stukken die niet even groot zijn",
                  "bijgeteld": "gedacht dat er boven en onder evenveel bij mag komen",
                  "grote_getallen": "gedacht dat grotere getallen een grotere breuk geven"}

    def maak_met(self, p, rng, data=None):
        return getattr(self, "_" + self.soort(p, rng, data))(p, rng, data or {})

    # ---- de breukenmuur ----------------------------------------------------------------------------

    def _muur(self, p, rng, data):
        rijen = p["muur"]
        paren = [(t, n, m) for n in rijen for m in rijen if m != n for t in range(1, n)
                 if t * m % n == 0]
        t, n, m = (data["t"], data["n"], data["m"]) if "m" in data else rng.choice(paren)
        juist = F(t, n)
        andere = sorted({(a, b) for b in rijen if b != n for a in range(1, b) if F(a, b) != juist},
                        key=lambda x: (abs(F(*x) - juist), rng.random()))
        andere = list({F(a, b): (a, b) for a, b in reversed(andere)}.values())[::-1]   # nooit 1/3 en 2/6 samen: die vallen dan allebei af
        goed = f"{t * m // n}/{m}"
        mk = meerkeuze([goed] + [f"{a}/{b}" for a, b in andere[:3]], goed, rng)
        muur = [Breukbalk(b, set(), NAMEN[b]) for b in rijen if b != n]
        mk["model"].balken = Breukbalken([Breukbalk.van(t, n, f"{t}/{n}"), *muur], dicht=True)
        mk["model"].balken_na = Breukbalken([Breukbalk.van(t, n, f"{t}/{n}"), Breukbalk.van(t * m // n, m, goed)])
        d = {"soort": "muur", "t": t, "n": n, "m": m, "onderwerp": "muur"}
        return Vraag(self.id, f"{self.id}:muur:{t}/{n}:{m}", f"Kijk naar de muur. Welke breuk is even lang als {t}/{n}?",
                     data=d, invoer="meerkeuze", **mk)

    # ---- snijden -----------------------------------------------------------------------------------

    def _snijden(self, p, rng, data):
        if "f" in data:
            t, n, f = data["t"], data["n"], data["f"]
        else:
            f = rng.randint(2, p["factor_max"])
            n = rng.choice([x for x in p["noemers"] if x * f <= BALK_MAX and x * f in NAMEN])
            t = rng.choice([x for x in range(1, n) if math.gcd(x, n) == 1])
        d = {"soort": "snijden", "t": t, "n": n, "f": f, "onderwerp": "snijden"}
        return Vraag(self.id, f"{self.id}:snijden:{t}/{n}:{n * f}", f"Snijd {t}/{n} in {NAMEN[n * f]}.", F(t, n), data=d,
                     invoer="snij", model=Snijbalken([Breukbalk.van(t, n)], [0]), verwacht_tekst=f"{t * f}/{n * f}")

    def _som(self, p, rng, data):
        if "n2" in data:
            t1, n1, t2, n2, op = (data[k] for k in ("t1", "n1", "t2", "n2", "op"))
        else:
            t1, n1, t2, n2, op = rng.choice(self.sommen(p))
        k = math.lcm(n1, n2)
        a, b = t1 * k // n1, t2 * k // n2
        uit = a + b if op == "+" else a - b
        d = {"soort": "som", "t1": t1, "n1": n1, "t2": t2, "n2": n2, "op": op, "onderwerp": "som"}
        los = [i for i, n in enumerate((n1, n2)) if n != k]
        wat = "de balk van " + (f"{t1}/{n1}" if los == [0] else f"{t2}/{n2}") if len(los) == 1 else "de balken"
        model = Snijbalken([Breukbalk.van(t1, n1), Breukbalk.van(t2, n2)], los, op,
                           Breukbalk.van(uit, k, f"{a}/{k} {op} {b}/{k} = {uit}/{k}"))
        return Vraag(self.id, f"{self.id}:som:{t1}/{n1}{op}{t2}/{n2}",
                     f"{t1}/{n1} {op} {t2}/{n2}: snijd {wat} tot alle stukken even groot zijn.", F(uit, k), data=d,
                     invoer="snij", model=model, verwacht_tekst=f"{a}/{k} en {b}/{k}")

    def sommen(self, p):
        """Elke (t1, n1, t2, n2, op) van dit leerjaar: de uitkomst past in één balk en is niet 0. Met `beide` moeten soms
        beide balken gesneden worden (1/2 + 1/3); anders is de ene noemer een veelvoud van de andere."""
        uit = []
        for n1 in p["noemers"]:
            for n2 in p["noemers"]:
                k = math.lcm(n1, n2)
                if n1 == n2 or k > BALK_MAX or (k not in (n1, n2) and not p["beide"]):
                    continue
                for t1 in range(1, n1):
                    for t2 in range(1, n2):
                        if math.gcd(t1, n1) == math.gcd(t2, n2) == 1:
                            a, b = F(t1, n1), F(t2, n2)
                            uit += [(t1, n1, t2, n2, "+")] if a + b <= 1 else []
                            uit += [(t1, n1, t2, n2, "−")] if a > b else []
        return uit

    # ---- waarom? -----------------------------------------------------------------------------------

    def _waarom(self, p, rng, data):
        vorm = data.get("vorm") or rng.choice(WAAROM)
        n = data.get("n") or rng.choice([x for x in p["noemers"] if 3 <= x <= 9])
        d = {"soort": "waarom", "vorm": vorm, "n": n, "onderwerp": "waarom"}
        if vorm == "gelijk":
            f = data.get("f") or rng.choice([x for x in (2, 3, 4) if n * x <= BALK_MAX])
            t = data.get("t") or rng.choice([x for x in range(1, n) if math.gcd(x, n) == 1])
            d.update(f=f, t=t)
            balken = [(t, n), (t * f, n * f)]
            tekst = f"{t}/{n} is even lang als {t * f}/{n * f}. Waarom?"
            juist = f"Er zijn {f} keer zoveel stukken, {f} keer zo klein."
            fout = ["Er komt boven en onder evenveel bij, dus er verandert niets.",
                    f"De hele balk van {t * f}/{n * f} is langer gemaakt, zodat het past.", f"Alleen het onderste getal is {f} keer zo groot."]
        elif vorm == "noemer":
            m = data.get("m") or n + rng.randint(1, 3)
            d.update(m=m)
            balken = [(1, n), (1, m)]
            tekst = f"1/{n} is langer dan 1/{m}. Waarom?"
            juist = "Hoe minder stukken, hoe groter elk stuk."
            fout = [f"{m} is een groter getal dan {n}, dus 1/{m} heeft meer.", f"Bij 1/{m} is de hele balk korter.",
                    "De tellers zijn verschillend."]
        elif vorm == "rest":
            m = data.get("m") or n + rng.randint(1, 3)
            d.update(m=m)
            balken = [(m - 1, m), (n - 1, n)]
            tekst = f"{m - 1}/{m} is langer dan {n - 1}/{n}. Waarom?"
            juist = f"Bij {m - 1}/{m} ontbreekt er een kleiner stuk."
            fout = [f"Bij {m - 1}/{m} zijn de stukken groter.", "Een breuk met grotere getallen is altijd groter.",
                    f"Bij {n - 1}/{n} ontbreken er meer stukken."]
        elif vorm == "optellen":
            a = data.get("a") or rng.randint(1, n - 2)
            b = data.get("b") or rng.randint(1, n - 1 - a)
            d.update(a=a, b=b)
            balken = [(a, n), (b, n), (a + b, n)]
            tekst = f"{a}/{n} + {b}/{n} is {a + b}/{n}, en niet {a + b}/{2 * n}. Waarom?"
            juist = f"De stukken blijven {NAMEN[n]}: er komen er alleen bij."
            fout = [f"Er passen geen {2 * n} stukken in een balk, dus dat kan niet.", "Je mag alleen de onderste getallen optellen."]
        elif vorm == "gelijknamig":
            m = data.get("m") or rng.choice([x for x in range(2, n) if n % x and math.lcm(x, n) in NAMEN] or [0])
            if not m or math.lcm(m, n) not in NAMEN:
                n, m = 3, 2
            k = math.lcm(m, n)
            d.update(n=n, m=m)
            balken = [(1, m), (1, n)]
            tekst = f"Voor 1/{m} + 1/{n} maak je eerst {NAMEN[k]}. Waarom?"
            juist = "Dan zijn alle stukken even groot, dus kan je ze tellen."
            fout = ["Dan worden de breuken groter, en dat rekent makkelijker.", "Dan worden de breuken kleiner.",
                    "Dan mag je daarna ook de noemers bij elkaar optellen."]
        else:  # helft: 3/7 is minder dan de helft
            t = data.get("t") or rng.choice([x for x in range(1, n) if 2 * x != n])
            d.update(t=t)
            meer, half = 2 * t > n, f"{n // 2}" if n % 2 == 0 else f"{n // 2},5"
            balken = [(t, n), (1, 2)]
            tekst = f"{t}/{n} is {'meer' if meer else 'minder'} dan de helft. Waarom?"
            juist = f"De helft van {n} is {half}, en {t} is {'meer' if meer else 'minder'}."
            fout = [f"{t} is minder dan {n}."] + (
                [f"{n} is meer dan 2.", f"Bij {t}/{n} zijn de stukken groter dan bij 1/2."] if meer else
                [f"{n} is meer dan 2, dus is de breuk kleiner.", "Een breuk is altijd minder dan de helft."])
        mk = meerkeuze([juist, *fout], juist, rng)
        mk["model"].balken = Breukbalken([Breukbalk.van(t, m, f"{t}/{m}") for t, m in balken], dicht=len(balken) > 2)
        sleutel = ":".join(str(d[k]) for k in ("vorm", "n", "m", "t", "f", "a", "b") if k in d)
        return Vraag(self.id, f"{self.id}:waarom:{sleutel}", tekst, data=d, invoer="meerkeuze", **mk)

    # ---- lezen, nakijken en uitleg -------------------------------------------------------------------

    def lees_vraag(self, v, tekst):
        if v.invoer != "snij":
            return super().lees_vraag(v, tekst)
        breuken = tuple(lees_breuk(x) for x in tekst.split(" en "))
        return None if None in breuken or not all(isinstance(b, GetypteBreuk) for b in breuken) else breuken

    def nakijken(self, v, getal):
        """Snijden verandert nooit hoeveel er gearceerd is: alleen het aantal stukken telt. Bij `som` is elke gelijke
        noemer juist, niet alleen de kleinste."""
        if v.invoer != "snij":
            return super().nakijken(v, getal)
        if not getal:
            return False
        noemers = {b.noemer for b in getal}
        if v.data["soort"] == "som":
            return len(getal) == 2 and len(noemers) == 1
        return noemers == {v.data["n"] * v.data["f"]}

    def uitleg(self, v):
        d = v.data
        if d["soort"] == "snijden":
            t, n, f = d["t"], d["n"], d["f"]
            return [f"{n} × {f} = {n * f}: snijd elk stuk in {f}. {t} {'stuk wordt' if t == 1 else 'stukken worden'} er {t * f}.",
                    f"Het gearceerde deel blijft even lang: {t}/{n} = {t * f}/{n * f}."]
        if d["soort"] == "som":
            k = math.lcm(d["n1"], d["n2"])
            a, b = d["t1"] * k // d["n1"], d["t2"] * k // d["n2"]
            uit = a + b if d["op"] == "+" else a - b
            gelijk = [f"{t}/{n} = {t * k // n}/{k}" for t, n in ((d["t1"], d["n1"]), (d["t2"], d["n2"])) if n != k]
            return [f"Met {NAMEN[k]} zijn alle stukken even groot: {' en '.join(gelijk)}.",
                    f"Nu kan je tellen: {a} {d['op']} {b} = {uit}, dus {uit}/{k}."]
        if d["soort"] == "muur":
            t, n, m = d["t"], d["n"], d["m"]
            f = F(m, n)
            goed = f"{t * m // n}/{m}"
            if f > 1 and f.denominator == 1:
                return [f"Elk stuk van {t}/{n} is even lang als {f} {NAMEN[m]}: {t}/{n} = {goed}."]
            return [f"Volg de lijn aan het einde van {t}/{n} naar beneden: daar eindigt ook {goed}."]
        return self._waarom_uitleg(d)

    @staticmethod
    def _waarom_uitleg(d):
        """Eén zin die verder gaat dan het juiste antwoord (dat staat er al bij)."""
        vorm, n, m = d["vorm"], d["n"], d.get("m")
        if vorm == "gelijk":
            t, f = d["t"], d["f"]
            return [f"Boven en onder keer {f}: {t}/{n} = {t * f}/{n * f}. De gearceerde delen eindigen op dezelfde plaats."]
        if vorm == "noemer":
            return [f"Een taart voor {n} kinderen: elk krijgt een groter stuk dan bij {m} kinderen."]
        if vorm == "rest":
            return ["Hoe kleiner het stuk dat ontbreekt, hoe dichter je bij 1 geheel bent."]
        if vorm == "optellen":
            a, b = d["a"], d["b"]
            return [f"{a} + {b} = {a + b}. De noemer zegt alleen hoe groot de stukken zijn, en dat verandert niet."]
        if vorm == "gelijknamig":
            k = math.lcm(n, m)
            return [f"1/{m} = {k // m}/{k} en 1/{n} = {k // n}/{k}. Samen is dat {k // m + k // n}/{k}."]
        if n % 2 == 0:
            return [f"1/2 is even lang als {n // 2}/{n}."]
        return [f"1/2 ligt tussen {n // 2}/{n} en {n // 2 + 1}/{n}."]

    def tip(self, v):
        s = v.data["soort"]
        if s == "muur":
            return f"Leg je vinger aan het einde van {v.data['t']}/{v.data['n']} en ga recht naar beneden. Waar staat ook een lijn?"
        if s == "snijden":
            return f"Er zijn nu {v.data['n']} stukken. In hoeveel moet je elk stuk snijden om {v.data['n'] * v.data['f']} stukken te krijgen?"
        if s == "som":
            return "Stukken tellen kan pas als ze even groot zijn. Zoek een aantal stukken dat bij beide balken past."
        return "Kijk naar de balken: hoeveel stukken zijn er, en hoe groot is elk stuk?"

    def diagnose(self, v, getal):
        s = v.data["soort"]
        if s == "snijden" and getal and not self.nakijken(v, getal):
            n, f = v.data["n"], v.data["f"]
            return "verkeerde_noemer", f"Je hebt {getal[0].noemer} stukken. {NAMEN[n * f].capitalize()}: dat zijn er {n * f}."
        if s == "som" and getal and not self.nakijken(v, getal):
            return "stukken_ongelijk", "De stukken van de twee balken zijn nog niet even groot."
        if s == "waarom" and isinstance(getal, str) and getal != v.antwoord:
            if "evenveel bij" in getal:
                return "bijgeteld", "Tel je boven en onder iets bij, dan verandert de breuk: 1/2 is niet 2/3."
            if "grotere getallen" in getal or "groter getal" in getal:
                return "grote_getallen", "Grotere getallen geven niet altijd een grotere breuk: 1/8 is kleiner dan 1/2."
        return None


ZIEN = BreukenZien()
