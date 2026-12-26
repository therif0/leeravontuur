"""Breuken: herkennen en arceren op de breukbalk, gelijkwaardig en vereenvoudigen, vergelijken,
optellen en aftrekken, een breuk van een getal (en vermenigvuldigen/delen), breuk en kommagetal.

Antwoorden zijn Fraction (exact). Een getypte breuk wordt gelezen als GetypteBreuk, zodat de vorm telt
waar de vraag de eenvoudigste vorm eist (data["vereenvoudigd"]).
"""

import math
from decimal import Decimal
from fractions import Fraction

from ..getal import GetypteBreuk, fmt, fmt_breuk
from ..klad import oplossing_van
from ..les import Draai, dichtste
from ..modellen import Breukbalk, Breukbalken, Getallenlijn, Groepjes, Rasterveld, raster_tekst
from ..onderwerp import Onderwerp, Vraag
from ..tekeningen.delen import Balk, Reep
from .les_regels import MetRegels

F = Fraction
D = Decimal
BALK_MAX = 20     # meer stukken passen niet mooi op een balk van 80 kolommen


def _kgv(a, b):
    return a * b // math.gcd(a, b)


def _b(f, gemengd=False):
    return fmt_breuk(f, gemengd)


def _kb(f):
    """Een breuk zoals in het klad: 7/4 (een heel getal zonder noemer)."""
    f = F(f)
    return str(f.numerator) if f.denominator == 1 else f"{f.numerator}/{f.denominator}"


VEREENVOUDIG = "Vereenvoudig: deel de teller en de noemer door hetzelfde getal."


def _ketting(*delen):
    """'a = b = c', zonder twee keer hetzelfde na elkaar (3/4 = 3/4)."""
    uit = []
    for d in delen:
        if not uit or uit[-1] != d:
            uit.append(d)
    return " = ".join(uit)


def _waarde(getal):
    """Getypt antwoord → Fraction (of None)."""
    if isinstance(getal, GetypteBreuk):
        return getal.waarde
    if isinstance(getal, Decimal):
        return F(getal)
    return None


def _draai_breuk(breuk, noemers, maak, mag=lambda w: True):
    """Speel in de Leerstof: een Draai voor de teller en een voor de noemer. Alleen breuken in hun eenvoudigste vorm, anders
    staat er iets anders dan het kind koos. mag(breuk) = past ze bij de rest van de vraag?"""
    t, n = breuk.numerator, breuk.denominator
    tellers = lambda n: [t for t in range(1, n) if math.gcd(t, n) == 1 and mag(F(t, n))]   # noqa: E731
    return [Draai(tellers(n), t, lambda w: maak(F(w, n))),
            Draai([x for x in noemers if tellers(x)], n, lambda w: maak(F(dichtste(tellers(w), t), w)))]


def _breuk(rng, noemer_max, eenvoudig=True, echt=True, noemer_min=2):
    """Een breuk t/n (0 < t < n als echt), liefst in de eenvoudigste vorm."""
    for _ in range(100):
        n = rng.randint(noemer_min, noemer_max)
        t = rng.randint(1, n - 1) if echt else rng.randint(1, 2 * n)
        if not eenvoudig or math.gcd(t, n) == 1:
            return t, n
    return 1, 2


def _gelijknamig_tekst(fs):
    """'1/2 = 3/6 en 1/3 = 2/6' (met de kleinste gemeenschappelijke noemer)."""
    k = math.lcm(*(f.denominator for f in fs))
    delen = [f"{_b(f)} = {f.numerator * (k // f.denominator)}/{k}" for f in fs if f.denominator != k]
    return k, " en ".join(delen).replace("-", "−")


def balken_gelijknamig(fs):
    """Balken voor de breuken fs, allemaal met de gemeenschappelijke noemer (als die op een balk past). Een breuk mag ook
    een paar (teller, noemer) zijn: zo blijft 2/8 op de balk 2/8, zoals in de vraag (een Fraction wordt vanzelf 1/4)."""
    paren = [(f.numerator, f.denominator, _b(f)) if isinstance(f, F) else (*f, f"{f[0]}/{f[1]}") for f in fs]
    k = math.lcm(*(n for _, n, _ in paren))
    if k > BALK_MAX or any(t < 0 or t > n for t, n, _ in paren):
        return None
    return Breukbalken([Breukbalk.van(t * (k // n), k, naam + (f" = {t * (k // n)}/{k}" if n != k else ""))
                        for t, n, naam in paren])


BREUK_MEER = "WAT EEN BREUK NOG ZEGT"
SPIEKBRIEF = [
    ("DE BREUKBALK", "accent"),
    ("  3/4: de noemer (4) zegt in hoeveel gelijke stukken je verdeelt,", ""),
    ("  de teller (3) hoeveel stukken je neemt.   ███│███│███│░░░", ""),
    ("", ""),
    (BREUK_MEER, "accent"),
    ("  Het geheel zoeken: 2/3 is 40. Dan is 1/3 = 40 : 2 = 20 en 3/3 = 3 × 20 = 60.", ""),
    ("  Getallenlijn: de stukjes van 0 tot 1 = de noemer, van 0 tot de pijl = de teller.", ""),
    ("  Meer dan 1 geheel: 1 = 2/2, dus 11/2 = 10/2 + 1/2 = 5 1/2.", ""),
    ("  Een breuk is een deling: 4 liter in 9 flessen = 4 : 9 = 4/9 liter per fles.", ""),
    ("", ""),
    ("BREUKEN ZIEN", "accent"),
    ("  1/3  ███████████│░░░░░░░░░░░│░░░░░░░░░░░   Snijd elk stuk in 3: 3 keer zoveel stukken,", ""),
    ("  3/9  ███│███│███│░░░│░░░│░░░│░░░│░░░│░░░   maar 3 keer zo klein. Even lang!", ""),
    ("  Optellen of aftrekken kan pas als alle stukken even groot zijn.", ""),
    ("", ""),
    ("GELIJKWAARDIG EN VEREENVOUDIGEN", "accent"),
    ("  Teller en noemer × of : hetzelfde getal: 1/2 = 2/4 = 4/8.", ""),
    ("  Vereenvoudigen: deel door de grootste gemene deler. 18/24 → : 6 → 3/4.", ""),
    ("", ""),
    ("VERGELIJKEN EN OPTELLEN", "accent"),
    ("  Zelfde noemer? Vergelijk/tel de tellers. De noemer blijft!", ""),
    ("  Andere noemers? Eerst gelijknamig maken: 1/2 + 1/3 = 3/6 + 2/6 = 5/6.", ""),
    ("  Zelfde teller? Hoe groter de noemer, hoe kleiner de stukken: 1/3 > 1/5.", ""),
    ("", ""),
    ("BREUK VAN EEN GETAL", "accent"),
    ("  2/3 van 12: eerst : 3 (= 4), dan × 2 → 8.", ""),
    ("  Breuk × breuk: teller × teller en noemer × noemer.", ""),
    ("  Delen door een breuk: vermenigvuldigen met het omgekeerde.", ""),
    ("", ""),
    ("BREUK EN KOMMAGETAL", "accent"),
    ("  1/2 = 0,5   1/4 = 0,25   3/4 = 0,75   1/5 = 0,2   1/10 = 0,1   1/100 = 0,01", ""),
]


RASTER_RIJEN, RASTER_KOLOMMEN = 6, 8  # breuk × breuk op het rasterveld (W9): de noemers, past in het kleinste venster
HERKEN_NIEUW = ("geheel", "getallenas", "onecht", "deling")
GEHEEL_ZINNEN = ["{b} van de leden van de club zijn {deel} meisjes. Hoeveel leden heeft de club?",
                 "{b} van een strook is {deel} cm. Hoe lang is de hele strook (in cm)?",
                 "{b} van de knikkers zijn rood: dat zijn er {deel}. Hoeveel knikkers zijn er in totaal?",
                 "Je las al {b} van je boek: dat zijn {deel} bladzijden. Hoeveel bladzijden heeft het boek?"]
DELING_ZINNEN = ["{a} {pizzas} eerlijk verdeeld onder {b} kinderen. Hoeveel pizza krijgt elk kind?",
                 "{a} liter limonade wordt eerlijk verdeeld over {b} flessen. Hoeveel liter in elke fles?"]


class _Breuken(MetRegels, Onderwerp):
    gestapeld = True
    vast = ("soort",)

    def spiekbrief(self):
        return SPIEKBRIEF

    def niet_vereenvoudigd(self, v, getal):
        if isinstance(getal, GetypteBreuk) and getal.waarde == v.antwoord and not getal.eenvoudigst:
            g = math.gcd(getal.teller, getal.noemer)
            return ("niet_vereenvoudigd", f"{getal} is juist, maar kan nog eenvoudiger: deel teller en noemer "
                    f"door {g}.")
        return None


# ---- herkennen en arceren ------------------------------------------------------------------------

class Herkennen(_Breuken):
    id = "wiskunde.breuken.herkennen"
    naam = "Breuken herkennen"
    spiek_kop = "DE BREUKBALK"
    omschrijving = "welke breuk is gearceerd? zelf arceren"
    les = {"geheel": ("Het geheel zoeken", "2/3 is 40"), "onecht": ("Meer dan 1 geheel", "11/2 = 5 1/2"),
           "deling": ("Een breuk is een deling", "4 : 9 = 4/9")}
    steun = {"aflezen": "Hoeveel gelijke stukken zijn er samen? Hoeveel zijn er gearceerd?",
             "arceren": "De noemer: hoeveel stukken zijn er samen? De teller: hoeveel arceer je er?",
             "geheel": "Hoeveel is één stuk? Hoeveel stukken zitten er in het geheel?",
             "getallenas": "In hoeveel stukjes is één geheel verdeeld? Hoeveel stukjes staat de pijl na 0?",
             "onecht": "Hoeveel stukken heb je nodig voor één geheel?",
             "deling": "Wat verdeel je? In hoeveel delen?"}
    denkfouten = {"teller_noemer_omgewisseld": "teller en noemer omgewisseld",
                  "ongearceerd_geteld": "de stukken die niet gearceerd zijn geteld",
                  "deel_tegen_deel": "gearceerd tegen niet-gearceerd vergeleken (in plaats van tegen het geheel)",
                  "geheel_deel": "bij het geheel zoeken de breuk van het deel genomen",
                  "geheel_half": "bij het geheel zoeken alleen het stuk van 1 deel (1/n) gezocht",
                  "noemer_hele_lijn": "op de getallenlijn de streepjes van de hele lijn als noemer geteld",
                  "niet_gemengd": "een onechte breuk niet als gemengd getal geschreven (of omgekeerd)",
                  "deling_omgekeerd": "bij een breuk als deling teller en noemer omgewisseld"}

    def kop_op_spiekbrief(self, v):
        return BREUK_MEER if v.data["soort"] in HERKEN_NIEUW else self.spiek_kop

    def regels_bij(self, v):
        return {"geheel": ("Het geheel",), "getallenas": ("Getallenlijn",), "onecht": ("Meer dan 1",),
                "deling": ("Een breuk is",)}.get(v.data["soort"], ())

    def maak_met(self, p, rng, data=None):
        soort = self.soort(p, rng, data)
        if soort in HERKEN_NIEUW:
            return getattr(self, "_" + soort)(p, rng, data or {})
        n = rng.choice(p["noemers"])
        t = rng.randint(1, n - 1)
        d = {"soort": soort, "t": t, "n": n, "onderwerp": soort}
        if soort == "aflezen":
            balk = Breukbalk(n, set(rng.sample(range(n), t)))
            return Vraag(self.id, f"{self.id}:aflezen:{t}/{n}", "Welke breuk is gearceerd?", F(t, n), data=d,
                         invoer="breuk", model=balk, verwacht_tekst=f"{t}/{n}")
        d["noemer_vast"] = True
        return Vraag(self.id, f"{self.id}:arceren:{t}/{n}", f"Arceer {t}/{n} van de balk.", F(t, n), data=d,
                     invoer="balk", model=Breukbalk(n), verwacht_tekst=f"{t}/{n}")

    # ---- het geheel zoeken (B8), op de getallenlijn, onechte breuken, een breuk als deling ----

    def _geheel(self, p, rng, data):
        n = data.get("n") or rng.choice([x for x in p["noemers"] if x <= 10])
        t = data.get("t") or rng.randint(1, n - 1)
        while math.gcd(t, n) != 1:
            t = rng.randint(1, n - 1)
        m = data.get("m") or rng.randint(2, 12)
        zin = data.get("zin", rng.randrange(len(GEHEEL_ZINNEN)))
        deel, geheel = t * m, n * m
        d = {"soort": "geheel", "t": t, "n": n, "m": m, "zin": zin, "onderwerp": "geheel", "klad": "ja"}
        tekst = GEHEEL_ZINNEN[zin].format(b=f"{t}/{n}", deel=deel)
        return Vraag(self.id, f"{self.id}:geheel:{t}/{n}={deel}", tekst, D(geheel), data=d,
                     model=Breukbalk.van(t, n, f"{t}/{n} = {deel}"),
                     model_na=Breukbalk.van(n, n, f"{n}/{n} = {geheel}"))

    def _getallenas(self, p, rng, data):
        n = data.get("n") or rng.choice([x for x in p["noemers"] if x <= 8])
        tot = data.get("tot") or (3 if n <= 4 else 2)
        t = data.get("t") or rng.choice([x for x in range(1, n * tot) if math.gcd(x, n) == 1])
        d = {"soort": "getallenas", "t": t, "n": n, "tot": tot, "onderwerp": "getallenas"}
        lijn = Getallenlijn(F(0), F(tot), F(1, n), label_elke=n, pijl=F(t, n))
        f = F(t, n)
        return Vraag(self.id, f"{self.id}:getallenas:{t}/{n}", "Welke breuk staat bij de pijl?", f, data=d,
                     invoer="breuk", model=lijn, verwacht_tekst=_b(f))

    def _onecht(self, p, rng, data):
        n = data.get("n") or rng.choice([x for x in p["noemers"] if x <= 12])
        heel = data.get("heel") or rng.randint(1, 4)
        r = data.get("r") or rng.choice([x for x in range(1, n) if math.gcd(x, n) == 1])
        richting = data.get("richting") or rng.choice(["naar_gemengd", "naar_onecht"])
        f = heel + F(r, n)
        d = {"soort": "onecht", "n": n, "heel": heel, "r": r, "richting": richting, "onderwerp": "onecht"}
        t = heel * n + r
        if richting == "naar_gemengd":
            return Vraag(self.id, f"{self.id}:onecht:{t}/{n}", f"{t}/{n} = ?  (als gemengd getal)", f, data=d,
                         invoer="breuk", verwacht_tekst=f"{heel} {r}/{n}",
                         model_na=Breukbalken([Breukbalk.van(n, n, "1")] * heel + [Breukbalk.van(r, n, f"{r}/{n}")])
                         if n <= BALK_MAX and heel <= 3 else None)
        return Vraag(self.id, f"{self.id}:onecht:{heel} {r}/{n}", f"{heel} {r}/{n} = ?  (als onechte breuk)", f,
                     data=d, invoer="breuk", verwacht_tekst=f"{t}/{n}")

    def _deling(self, p, rng, data):
        b = data.get("b") or rng.randint(2, 8)
        a = data.get("a") or rng.randint(1, 2 * b)
        while a % b == 0:
            a = rng.randint(1, 2 * b)
        zin = data.get("zin", rng.randrange(len(DELING_ZINNEN) + 1))
        d = {"soort": "deling", "a": a, "b": b, "zin": zin, "onderwerp": "deling"}
        f = F(a, b)
        if zin == len(DELING_ZINNEN):
            tekst = f"{a} : {b} = ?  (als breuk)"
        else:
            tekst = DELING_ZINNEN[zin].format(a=a, b=b, pizzas="pizza wordt" if a == 1 else "pizza's worden")
        return Vraag(self.id, f"{self.id}:deling:{a}:{b}:{zin}", tekst, f, data=d, invoer="breuk",
                     verwacht_tekst=f"{a}/{b}")

    def nakijken(self, v, getal):
        if v.data.get("soort") == "onecht" and isinstance(getal, GetypteBreuk) and getal.waarde == v.antwoord:
            if v.data["richting"] == "naar_gemengd":
                return getal.geheel > 0 and getal.teller < getal.noemer
            return getal.geheel == 0
        return super().nakijken(v, getal)

    def uitleg(self, v):
        s = v.data["soort"]
        if s == "geheel":
            t, n, m = v.data["t"], v.data["n"], v.data["m"]
            regels = [f"{t}/{n} is {t * m}." + (f" Dan is 1/{n} = {t * m} : {t} = {m}." if t > 1 else "")]
            return regels + [f"Het geheel is {n}/{n} = {n} × {m} = {n * m}."]
        if s == "getallenas":
            t, n = v.data["t"], v.data["n"]
            return [f"Van 0 tot 1 zijn er {n} gelijke stukken: de noemer is {n}.",
                    f"De pijl staat {t} {'stukje' if t == 1 else 'stukjes'} na 0: {t}/{n}" + (f" = {_b(F(t, n), True)}." if t > n else ".")]
        if s == "onecht":
            n, heel, r = v.data["n"], v.data["heel"], v.data["r"]
            return [f"1 geheel = {n}/{n}, dus {heel} = {heel * n}/{n}.",
                    f"{heel * n}/{n} + {r}/{n} = {heel * n + r}/{n} = {heel} {r}/{n}."]
        if s == "deling":
            a, b = v.data["a"], v.data["b"]
            f = F(a, b)
            anders = [x for x in dict.fromkeys((_b(f), _b(f, True))) if x != f"{a}/{b}"]
            return [f"Een breuk is een deling: {a} : {b} = " + " = ".join([f"{a}/{b}"] + anders) + ".",
                    "Wat je verdeelt, staat boven de streep (de teller)."]
        t, n = v.data["t"], v.data["n"]
        return [f"De balk is verdeeld in {n} gelijke stukken: de noemer is {n}.",
                f"{t} {'stuk is' if t == 1 else 'stukken zijn'} gearceerd: de teller is {t}. Dus {t}/{n}."]

    def tip(self, v):
        s = v.data["soort"]
        if s == "geheel":
            return f"Zoek eerst hoeveel 1/{v.data['n']} is. Dan weet je ook {v.data['n']}/{v.data['n']}."
        if s == "getallenas":
            return "Tel de stukjes tussen 0 en 1: dat is de noemer. Tel dan de stukjes van 0 tot de pijl."
        if s == "onecht":
            return f"Eén geheel is {v.data['n']}/{v.data['n']}."
        if s == "deling":
            return "Een breuk is een deling: " + ("2 : 5 = 2/5." if v.antwoord == Fraction(3, 4) else "3 : 4 = 3/4.")
        return "Tel eerst alle stukken (de noemer), dan de gearceerde stukken (de teller)."

    def oplossing(self, v):
        if v.data.get("soort") != "geheel":
            return None
        t, n, m = v.data["t"], v.data["n"], v.data["m"]
        return oplossing_van(f"{t * m} : {t} = {m}" if t > 1 else "", f"{n} × {m} = {n * m}")

    def diagnose(self, v, getal):
        s = v.data["soort"]
        if s == "geheel":
            t, n, m = v.data["t"], v.data["n"], v.data["m"]
            if not isinstance(getal, Decimal) or getal == n * m:
                return None
            if getal == F(t * m * t, n):
                return "geheel_deel", f"{t * m} is al het deel. Zoek eerst 1/{n}, dan {n}/{n}."
            if t > 1 and getal == m:
                return "geheel_half", f"{m} is 1/{n}. Het geheel is {n}/{n}: neem er {n}."
            return None
        if s == "onecht":
            if isinstance(getal, GetypteBreuk) and getal.waarde == v.antwoord:
                return ("niet_gemengd", "Juist, maar schrijf het als gemengd getal: eerst de gehelen, dan de rest."
                        if v.data["richting"] == "naar_gemengd" else
                        "Juist, maar schrijf het als één breuk (zonder gehelen).")
            return None
        w = _waarde(getal)
        if w is None or w == v.antwoord:
            return None
        if s == "getallenas":
            if w == F(v.data["t"], v.data["n"] * v.data["tot"]):
                return ("noemer_hele_lijn", f"De noemer is het aantal stukjes van 0 tot 1 ({v.data['n']}), niet van "
                        "de hele lijn.")
            return None
        if s == "deling":
            if w == F(v.data["b"], v.data["a"]):
                return "deling_omgekeerd", f"Wat je verdeelt ({v.data['a']}) komt boven de streep."
            return None
        t, n = v.data["t"], v.data["n"]
        if w == F(n - t, n):
            return "ongearceerd_geteld", "Je telde de stukken die NIET gearceerd zijn."
        if t and w == F(n, t):
            return "teller_noemer_omgewisseld", "Teller en noemer staan omgekeerd: de noemer (onder) = alle stukken."
        if n - t and w == F(t, n - t):
            return "deel_tegen_deel", f"De noemer is het aantal stukken van de hele balk ({n}), niet alleen de witte."
        return None


# ---- gelijkwaardig en vereenvoudigen ---------------------------------------------------------------

class Gelijkwaardig(_Breuken):
    id = "wiskunde.breuken.gelijkwaardig"
    naam = "Gelijkwaardig en vereenvoudigen"
    spiek_kop = "GELIJKWAARDIG EN VEREENVOUDIGEN"
    omschrijving = "2/3 = ?/12, vereenvoudigen, met de balk"
    les = {"aanvullen": ("Aanvullen", "2/3 = ?/12"), "vereenvoudigen": ("Vereenvoudigen", "18/24 = 3/4")}
    steun = {"aanvullen": "Maal hoeveel is er gedaan? Doe boven en onder de streep hetzelfde.",
             "vereenvoudigen": "Door welk getal kan je teller en noemer allebei delen? Kan het daarna nog eens?",
             "balk": "In hoeveel kleinere stukken wordt elk stuk gesneden?"}
    denkfouten = {"niet_vereenvoudigd": "niet volledig vereenvoudigd",
                  "alleen_teller": "alleen de teller (of alleen de noemer) veranderd",
                  "opgeteld_ipv_vermenigvuldigd": "bij teller en noemer iets opgeteld in plaats van vermenigvuldigd"}

    def maak_met(self, p, rng, data=None):
        soort = self.soort(p, rng, data)
        f = rng.randint(2, p["factor_max"])
        t, n = _breuk(rng, max(2, p["noemer_max"] // f))
        d = {"soort": soort, "t": t, "n": n, "f": f, "onderwerp": soort}
        voor, na = Breukbalk.van(t * f, n * f, f"{t * f}/{n * f}"), Breukbalk.van(t, n, f"{t}/{n}")
        balken = Breukbalken([voor, na]) if n * f <= BALK_MAX else None
        if soort == "aanvullen":
            if rng.random() < 0.5:
                return Vraag(self.id, f"{self.id}:aanvullen:{t}/{n}={t * f}/?", f"{t}/{n} = {t * f}/?  (noemer?)",
                             D(n * f), data={**d, "vraag": "noemer"}, model_na=balken)
            return Vraag(self.id, f"{self.id}:aanvullen:{t}/{n}=?/{n * f}", f"{t}/{n} = ?/{n * f}  (teller?)",
                         D(t * f), data={**d, "vraag": "teller"}, model_na=balken)
        if soort == "vereenvoudigen":
            return Vraag(self.id, f"{self.id}:vereenvoudigen:{t * f}/{n * f}",
                         f"Vereenvoudig {t * f}/{n * f} zo ver mogelijk:", F(t, n),
                         data={**d, "vereenvoudigd": True}, invoer="breuk", model_na=balken)
        # met de balk: toon t/n met een fijnere noemer
        if n * f > BALK_MAX:
            f = max(2, BALK_MAX // n)
            d["f"] = f
        return Vraag(self.id, f"{self.id}:balk:{t}/{n}:{n * f}",
                     f"Toon {t}/{n} met {n * f} stukken (↑↓ noemer, arceer, Enter):", F(t, n),
                     data={**d, "noemer": n * f}, invoer="balk", model=Breukbalk(n),
                     verwacht_tekst=f"{t * f}/{n * f}")

    def nakijken(self, v, getal):
        if v.data["soort"] == "balk":
            return isinstance(getal, GetypteBreuk) and getal.noemer == v.data["noemer"] and getal.waarde == v.antwoord
        return super().nakijken(v, getal)

    def uitleg(self, v):
        t, n, f = v.data["t"], v.data["n"], v.data["f"]
        s = v.data["soort"]
        if s == "aanvullen":
            return [f"Kijk naar wat je weet: {n * f if v.data['vraag'] == 'teller' else t * f} = "
                    f"{n if v.data['vraag'] == 'teller' else t} × {f}.",
                    f"Doe met de andere hetzelfde: {t}/{n} = {t}×{f} / {n}×{f} = {t * f}/{n * f}."]
        if s == "vereenvoudigen":
            return [f"De grootste gemene deler van {t * f} en {n * f} is {math.gcd(t * f, n * f)}.",
                    f"{t * f} : {f} = {t} en {n * f} : {f} = {n}, dus {t}/{n}.",
                    "Dezelfde hoeveelheid, maar grotere stukken."]
        f = v.data["noemer"] // n
        return [f"Zet de noemer op {n * f}: elk stuk van {t}/{n} wordt {f} kleinere stukken.",
                f"Arceer {t} × {f} = {t * f} stukken: {t}/{n} = {t * f}/{n * f}."]

    def tip(self, v):
        if v.data["soort"] == "vereenvoudigen":
            return "Zoek een getal waardoor teller én noemer deelbaar zijn. Kan het daarna nog eens?"
        return "Wat je met de noemer doet, doe je ook met de teller (en omgekeerd)."

    def diagnose(self, v, getal):
        d = self.niet_vereenvoudigd(v, getal)
        if d:
            return d
        t, n, f = v.data["t"], v.data["n"], v.data["f"]
        s = v.data["soort"]
        if s == "aanvullen" and isinstance(getal, Decimal):
            if v.data["vraag"] == "teller" and getal == t + (n * f - n):
                return "opgeteld_ipv_vermenigvuldigd", f"Je telde {n * f - n} bij. De noemer werd × {f}, dus de teller ook."
            if v.data["vraag"] == "noemer" and getal == n + (t * f - t):
                return "opgeteld_ipv_vermenigvuldigd", f"Je telde {t * f - t} bij. De teller werd × {f}, dus de noemer ook."
        if s == "vereenvoudigen" and isinstance(getal, GetypteBreuk):
            if getal.waarde in (F(t, n * f), F(t * f, n)):
                return "alleen_teller", "Deel teller én noemer door hetzelfde getal, niet alleen één van de twee."
        if s == "balk" and isinstance(getal, GetypteBreuk) and getal.waarde == v.antwoord:
            return "alleen_teller", f"{getal} is evenveel, maar gebruik {v.data['noemer']} stukken (↑↓ verandert de noemer)."
        return None


# ---- vergelijken ------------------------------------------------------------------------------------

class Vergelijken(_Breuken):
    id = "wiskunde.breuken.vergelijken"
    naam = "Breuken vergelijken"
    spiek_kop = "VERGELIJKEN EN OPTELLEN"
    omschrijving = "groter, kleiner of gelijk? (<, > of =)"
    les = {"gelijknamig": ("Zelfde noemer", "3/8 en 5/8"), "gelijke_teller": ("Zelfde teller", "1/3 en 1/5"),
           "ongelijknamig": ("Andere noemers", "1/2 en 3/5")}
    steun = {"gelijknamig": "De stukken zijn even groot. Van welke breuk heb je er het meest?",
             "gelijke_teller": "Je hebt evenveel stukken. Welke stukken zijn het grootst?",
             "ongelijknamig": "Zijn de stukken even groot? Zo niet, maak eerst de noemers gelijk."}
    denkfouten = {"grotere_noemer_groter": "gedacht dat een grotere noemer een grotere breuk geeft",
                  "alleen_tellers": "alleen de tellers vergeleken bij verschillende noemers"}

    def maak_met(self, p, rng, data=None):
        soort = self.soort(p, rng, data)
        nm = p["noemer_max"]
        for _ in range(100):
            if soort == "gelijknamig":
                n = rng.randint(3, nm)
                a, c = rng.sample(range(1, n), 2)
                b = d_ = n
            elif soort == "gelijke_teller":
                a = c = rng.randint(1, 4)
                b, d_ = rng.sample(range(a + 1, nm + 1), 2)
            else:
                a, b = _breuk(rng, nm)
                if rng.random() < 0.2:  # soms gelijkwaardig
                    k = rng.randint(2, 3)
                    c, d_ = a * k, b * k
                else:
                    c, d_ = _breuk(rng, nm)
                if b == d_ or a == c or _kgv(b, d_) > 60:
                    continue
            if (a, b) != (c, d_):
                break
        x, y = F(a, b), F(c, d_)
        antw = "<" if x < y else ">" if x > y else "="
        d = {"soort": soort, "a": a, "b": b, "c": c, "d": d_, "onderwerp": soort}
        return Vraag(self.id, f"{self.id}:{soort}:{a}/{b}?{c}/{d_}", f"{a}/{b}  ?  {c}/{d_}     Typ <, > of =", antw,
                     data=d, invoer="vergelijk", model_na=balken_gelijknamig([(a, b), (c, d_)]) or
                     (Breukbalken([Breukbalk.van(a, b, f"{a}/{b}"), Breukbalk.van(c, d_, f"{c}/{d_}")])
                      if max(b, d_) <= BALK_MAX else None))

    def uitleg(self, v):
        a, b, c, d = (v.data[k] for k in "abcd")
        if b == d:
            return [f"Zelfde noemer ({b}): vergelijk de tellers. {a} {v.antwoord} {c}, dus {a}/{b} {v.antwoord} {c}/{d}."]
        if a == c:
            zelfde = "Zelfde teller: hoe groter de noemer, hoe kleiner de stukken."
            if a == 1:   # 1/5 < 1/4 is dan al de uitkomst
                return [zelfde, f"{max(b, d)} is de grootste noemer: 1/{max(b, d)} is het kleinst. {a}/{b} {v.antwoord} {c}/{d}."]
            return [zelfde,
                    f"1/{b} {'>' if b < d else '<'} 1/{d}, dus {a}/{b} {v.antwoord} {c}/{d}."]
        k = _kgv(b, d)
        tekst = " en ".join(f"{t}/{n} = {t * k // n}/{k}" for t, n in ((a, b), (c, d)) if n != k)
        return [f"Maak gelijknamig (noemer {k}): {tekst}.",
                f"Vergelijk de tellers: {a * k // b} {v.antwoord} {c * k // d}, dus {a}/{b} {v.antwoord} {c}/{d}."]

    def tip(self, v):
        return "Zelfde noemer? Kijk naar de tellers. Anders: maak eerst gelijknamig."

    def diagnose(self, v, getal):
        if getal is None or getal == v.antwoord:
            return None
        a, b, c, d = (v.data[k] for k in "abcd")
        if a == c and getal == ("<" if b < d else ">"):
            return ("grotere_noemer_groter", f"Een grotere noemer betekent kleinere stukken: 1/{max(b, d)} is kleiner "
                    f"dan 1/{min(b, d)}.")
        if b != d and a != c and getal == ("<" if a < c else ">" if a > c else "="):
            return "alleen_tellers", "Je vergeleek alleen de tellers. Met andere noemers moet je eerst gelijknamig maken."
        return None


# ---- optellen en aftrekken ----------------------------------------------------------------------------

class Optellen(_Breuken):
    id = "wiskunde.breuken.optellen"
    naam = "Optellen en aftrekken"
    spiek_kop = "VERGELIJKEN EN OPTELLEN"
    omschrijving = "gelijknamig, ongelijknamig, gemengde getallen"
    denkfouten = {"tellers_en_noemers": "tellers én noemers opgeteld (1/2 + 1/3 = 2/5)",
                  "niet_gelijknamig": "niet gelijknamig gemaakt (tellers opgeteld, één noemer gehouden)",
                  "plus_min_verwisseld": "opgeteld in plaats van afgetrokken (of omgekeerd)",
                  "omgedraaid": "bij aftrekken de tweede breuk min de eerste gedaan"}

    def maak_met(self, p, rng, data=None):
        soort = self.soort(p, rng, data)
        nm = p["noemer_max"]
        op = rng.choice(["+", "−"])
        for _ in range(200):
            if soort == "gelijknamig":
                n = rng.randint(3, nm)
                a, c = rng.randint(1, n - 1), rng.randint(1, n - 1)
                if op == "−" and a < c:
                    a, c = c, a
                x, y = F(a, n), F(c, n)
            elif soort == "ongelijknamig":
                if p["kgv"]:
                    (a, b), (c, d) = _breuk(rng, nm), _breuk(rng, nm)
                else:
                    a, b = _breuk(rng, max(2, nm // 2))
                    d = b * rng.randint(2, max(2, nm // b))
                    c = rng.randint(1, d - 1)
                    if rng.random() < 0.5:
                        a, b, c, d = c, d, a, b
                x, y = F(a, b), F(c, d)
                if x.denominator == y.denominator or _kgv(x.denominator, y.denominator) > 3 * nm:
                    continue
            elif soort == "gemengd":
                x = rng.randint(1, 3) + F(*_breuk(rng, min(nm, 8)))
                y = rng.randint(1, 3) + F(*_breuk(rng, min(nm, 8)))
            else:  # negatief
                x = F(*_breuk(rng, min(nm, 10))) * rng.choice([1, -1])
                y = F(*_breuk(rng, min(nm, 10)))
            if soort != "negatief" and op == "−" and x < y:
                x, y = y, x
            if x == y and op == "−":
                continue
            break
        return self._som(soort, op, x, y, p, n if soort == "gelijknamig" else None)

    def _som(self, soort, op, x, y, p, n=None):
        """n = de noemer van een gelijknamige som: die staat er zoals ze is, niet vereenvoudigd (2/6 + 3/6)."""
        uit = x + y if op == "+" else x - y
        gemengd = soort == "gemengd"
        tx, ty = _b(x, gemengd), _b(y, gemengd)
        d = {"soort": soort, "x": str(x), "y": str(y), "op": op, "onderwerp": soort,
             "vereenvoudigd": p["vereenvoudigd"]}
        if n:
            tx, ty = f"{x * n}/{n}", f"{y * n}/{n}"
            d["n"] = n
        tekst = f"{tx} {op} {ty} ="
        return Vraag(self.id, f"{self.id}:{soort}:{tx}{op}{ty}", tekst, uit, data=d, invoer="breuk",
                     verwacht_tekst=_b(uit, gemengd or abs(uit) > 1) if uit.denominator != 1 else _b(uit),
                     model_na=balken_gelijknamig([(int(x * n), n), (int(y * n), n), uit] if n else [x, y, uit])
                     if 0 <= uit <= 1 and x >= 0 and y >= 0 else None)

    def les_speel(self, v, p):
        s, op, (x, y), nm = v.data["soort"], v.data["op"], self.xy(v), p["noemer_max"]
        plus = op == "+"
        if s == "gelijknamig":
            n = v.data["n"]
            a, c = int(x * n), int(y * n)
            maak = lambda a, c, n: self._som(s, op, F(a, n), F(c, n), p, n)   # noqa: E731

            def met_noemer(n):      # bij − blijft de eerste teller de grootste
                teller = min(a, n - 1)
                return maak(teller, min(c, n - 1 if plus else teller - 1), n)
            noemer = Draai(range(3, nm + 1), n, met_noemer)
            return ("Zoek eens: wat gebeurt er met de uitkomst als je alleen de noemer verandert?",
                    [Draai(range(1 if plus else 2, n), a, lambda w: maak(w, c if plus else min(c, w - 1), n)), noemer,
                     Draai(range(1, n if plus else n - 1), c, lambda w: maak(a if plus else max(a, w + 1), w, n)), noemer])
        if s == "ongelijknamig":
            grens = 3 * nm if p["kgv"] else nm      # niet te grote nieuwe noemers
            noemers = lambda ander: [n for n in range(2, nm + 1) if n != ander and _kgv(n, ander) <= grens]   # noqa: E731
            return ("Zoek eens: wanneer is de nieuwe noemer gewoon de grootste van de 2 noemers?",
                    [*_draai_breuk(x, noemers(y.denominator), lambda w: self._som(s, op, w, y, p), lambda w: plus or w > y),
                     *_draai_breuk(y, noemers(x.denominator), lambda w: self._som(s, op, x, w, p), lambda w: plus or w < x)])
        if s != "gemengd":
            return None
        draaien, noemers = [], range(2, min(nm, 8) + 1)
        for getal, maak, mag in ((x, lambda w: self._som(s, op, w, y, p), lambda w: plus or w > y),
                                 (y, lambda w: self._som(s, op, x, w, p), lambda w: plus or w < x)):
            helen, rest = divmod(getal, 1)
            draaien += [Draai([h for h in (1, 2, 3) if mag(h + rest)], helen, lambda w, maak=maak, rest=rest: maak(w + rest)),
                        *_draai_breuk(rest, noemers, lambda w, maak=maak, helen=helen: maak(helen + w),
                                      lambda w, mag=mag, helen=helen: mag(helen + w))]
        return "Zoek eens: wanneer is de uitkomst een heel getal?", draaien

    def xy(self, v):
        return F(v.data["x"]), F(v.data["y"])

    les = {"gelijknamig": ("Zelfde noemer", "2/7 + 3/7"),
           "ongelijknamig": ("Andere noemer", "1/2 + 1/3"),
           "gemengd": ("Met helen erbij", "3 1/3 − 1 1/3")}
    steun = {"gelijknamig": "De noemers zijn gelijk. Wat doe je met de tellers, en wat blijft er staan?",
             "ongelijknamig": "Zijn de noemers gelijk? Zoek anders een getal dat in de tafel van allebei zit.",
             "gemengd": "Zet eerst de helen om in stukken. Maak dan de noemers gelijk.",
             "negatief": "Maak eerst de noemers gelijk. Kom je onder nul, dan komt er een minteken voor."}

    les_getekend = ("ongelijknamig",)

    def les_tekening(self, v):
        return Reep.voor(*self.xy(v)) if v.data["op"] == "+" else None

    def les_uitleg(self, v, regels):
        uit, vorige = [], ""
        for i, tekst in enumerate(regels):
            if " + " in tekst or " − " in tekst:   # nog een bewerking: herschrijven
                uit.append("Zet de helen om in stukken: helen × noemer, en dan de teller erbij." if v.data["soort"] == "gemengd" and not i else
                           "Maak de noemers gelijk. Zoek een getal dat in de tafel van allebei de noemers zit.")
            else:
                uit.append(VEREENVOUDIG if vorige == "som" else ("Zelfde noemer: tel de tellers op." if v.data["op"] == "+" else
                           "Zelfde noemer: trek de tellers af.") + " De noemer blijft.")
                vorige = "som"
        return uit

    klad = "ja"

    def oplossing(self, v):
        x, y = self.xy(v)
        op = v.data["op"]
        n = v.data.get("n") or (x.denominator if x.denominator == y.denominator else
                                x.denominator * y.denominator // math.gcd(x.denominator, y.denominator))
        tx, ty = int(x * n), int(y * n)
        som = tx + ty if op == "+" else tx - ty
        if "n" in v.data or x.denominator == y.denominator:
            return oplossing_van(_ketting(f"{tx}/{n} {op} {ty}/{n}", f"{som}/{n}", _kb(v.antwoord)))
        return oplossing_van(_ketting(f"{_kb(x)} {op} {_kb(y)}", f"{tx}/{n} {op} {ty}/{n}", f"{som}/{n}",
                                      _kb(v.antwoord)))

    def uitleg(self, v):
        x, y = self.xy(v)
        op = v.data["op"]
        regels = []
        if "n" in v.data or x.denominator == y.denominator:
            k = v.data.get("n", x.denominator)
            regels.append(f"Zelfde noemer: {'tel de tellers op' if op == '+' else 'trek de tellers af'}, de noemer "
                          f"({k}) blijft.")
        else:
            k, tekst = _gelijknamig_tekst([x, y])
            regels.append(f"Maak eerst gelijknamig (noemer {k}): {tekst}.")
        tx, ty = x * k, y * k
        uit = v.antwoord
        van, bij, som = (f"{n}/{k}".replace("-", "−") for n in (tx, ty, tx + ty if op == "+" else tx - ty))
        regels.append(f"{van} {op} {bij} = {som}" + (f" = {v.verwacht}" if v.verwacht != som else "") + ".")
        if uit.denominator != k and v.data.get("vereenvoudigd"):
            regels.append("Vereenvoudig op het einde zo ver mogelijk.")
        return regels

    def tip(self, v):
        x, y = self.xy(v)
        if "n" in v.data or x.denominator == y.denominator:
            return "Zelfde noemer: werk alleen met de tellers. De noemer blijft hetzelfde!"
        return f"Maak eerst gelijknamig. Zoek een getal dat in de tafel van {x.denominator} en van {y.denominator} zit."

    def diagnose(self, v, getal):
        w = _waarde(getal)
        if w is None:
            return None
        d = self.niet_vereenvoudigd(v, getal)
        if d:
            return d
        if w == v.antwoord:
            return None
        x, y = self.xy(v)
        plus = v.data["op"] == "+"
        if w == (x - y if plus else x + y):
            return "plus_min_verwisseld", f"Kijk naar het teken: hier moet je {'optellen' if plus else 'aftrekken'}."
        if not plus and x != y and w == y - x:
            return "omgedraaid", "Begin bij de eerste breuk en trek de tweede ervan af."
        if isinstance(getal, GetypteBreuk) and not getal.geheel and x.denominator + y.denominator and \
                getal.noemer == (x.denominator + y.denominator if plus else abs(x.denominator - y.denominator)):
            return ("tellers_en_noemers", "Je telde (of trok) ook de noemers op. De noemer zegt hoe groot de stukken "
                    "zijn: die blijft hetzelfde als de breuken gelijknamig zijn.")
        if "n" not in v.data and x.denominator != y.denominator:
            for k in (x.denominator, y.denominator):
                t = x.numerator + y.numerator if plus else x.numerator - y.numerator
                if w == F(t, k):
                    return "niet_gelijknamig", "Je telde de tellers samen zonder eerst gelijknamig te maken."
        return None


# ---- breuk van een getal, vermenigvuldigen en delen -------------------------------------------------------

class BreukVan(_Breuken):
    id = "wiskunde.breuken.van"
    naam = "Breuk van een getal"
    spiek_kop = "BREUK VAN EEN GETAL"
    omschrijving = "2/3 van 12, × en : met breuken"
    denkfouten = {"alleen_gedeeld": "alleen door de noemer gedeeld (de teller vergeten)",
                  "omgekeerd_breuk": "door de teller gedeeld en met de noemer vermenigvuldigd",
                  "noemer_ook_maal": "bij een breuk × getal ook de noemer vermenigvuldigd",
                  "niet_omgekeerd": "bij delen door een breuk niet met het omgekeerde vermenigvuldigd",
                  "raster_hele_rij": "breuk × breuk op het rooster: hele rijen gekleurd (ook rechts van de lijn)",
                  "raster_rest": "breuk × breuk op het rooster: het andere deel van de rijen gekleurd"}

    def maak_met(self, p, rng, data=None):
        soort = self.soort(p, rng, data)
        nm = p["noemer_max"]
        d = {"soort": soort, "onderwerp": soort, "vereenvoudigd": True}
        if soort == "van":
            n = rng.randint(2, min(nm, 10))
            t = 1 if p["stambreuk"] else rng.randint(1, n - 1)
            if math.gcd(t, n) != 1:
                t = 1
            m = rng.randint(2, max(2, p["max"] // n))
            return self._van(t, n, n * m)
        if soort == "maal_raster":
            return self._maal_raster(rng, d)
        if soort == "maal_nat":
            y = F(*_breuk(rng, nm))
            x = F(rng.randint(2, 9))
        elif soort == "deel_nat":
            x, y = F(*_breuk(rng, nm)), F(rng.randint(2, 6))
        elif soort == "nat_deel":  # een natuurlijk getal : een breuk (hoeveel keer past 1/4 in 3?)
            x, y = F(rng.randint(2, 6)), F(*_breuk(rng, min(nm, 8)))
        else:  # maal_breuk, deel_breuk
            x, y = F(*_breuk(rng, nm)), F(*_breuk(rng, nm))
        return self._bewerking(soort, x, y)

    def _van(self, t, n, g):
        d = {"soort": "van", "onderwerp": "van", "vereenvoudigd": True, "t": t, "n": n, "g": g}
        return Vraag(self.id, f"{self.id}:van:{t}/{n}:{g}", f"{t}/{n} van {g} =", D(t * g // n), data=d,
                     model=Groepjes(g, n), model_na=Groepjes(g, n, t))

    def _bewerking(self, soort, x, y):
        maal = soort.startswith("maal")
        tekst, uit = f"{_b(x)} {'×' if maal else ':'} {_b(y)} =", x * y if maal else x / y
        d = {"soort": soort, "onderwerp": soort, "vereenvoudigd": True, "x": str(x), "y": str(y)}
        return Vraag(self.id, f"{self.id}:{soort}:{tekst}", tekst, uit, data=d, invoer="breuk",
                     verwacht_tekst=_b(uit, abs(uit) > 1))

    def les_speel(self, v, p):
        s, d, nm = v.data["soort"], v.data, p["noemer_max"]
        if s == "van":
            t, n, g, stam = d["t"], d["n"], d["g"], p["stambreuk"]
            gehelen = lambda n: range(2 * n, max(2, p["max"] // n) * n + 1, n)   # noqa: E731
            breuk = _draai_breuk(F(t, n), range(2, min(nm, 10) + 1), lambda w: self._van(
                w.numerator, w.denominator, dichtste(gehelen(w.denominator), g)), lambda w: not stam or w.numerator == 1)
            geheel = Draai(gehelen(n), g, lambda w: self._van(t, n, w))
            if stam:                # de teller is altijd 1
                return "Zoek eens: in hoeveel stukken wordt het getal verdeeld? Welk getal zegt dat?", [breuk[1], geheel]
            return "Zoek eens: wat verandert er als je de teller verandert? En als je de noemer verandert?", [*breuk, geheel]
        zoek = {"maal_nat": "wanneer is de uitkomst een heel getal?",
                "maal_breuk": "is de uitkomst ooit groter dan de eerste breuk?",
                "deel_nat": "wat gebeurt er met de noemer als je door een groter getal deelt?",
                "nat_deel": "is de uitkomst ooit kleiner dan het eerste getal?",
                "deel_breuk": "wanneer is de uitkomst groter dan 1, en wanneer kleiner?"}.get(s)
        if not zoek:
            return None
        x, y = F(d["x"]), F(d["y"])
        noemers, draaien = range(2, (min(nm, 8) if s == "nat_deel" else nm) + 1), []
        for getal, maak in (x, lambda w: self._bewerking(s, F(w), y)), (y, lambda w: self._bewerking(s, x, F(w))):
            draaien += ([Draai(range(2, 10 if s == "maal_nat" else 7), int(getal), maak)] if getal.denominator == 1 else
                        _draai_breuk(getal, noemers, maak))
        return f"Zoek eens: {zoek}", draaien

    def _maal_raster(self, rng, d):
        """W9 (0.54): breuk × breuk op het rasterveld. De kolommen links van de stippellijn zijn de tweede breuk
        (c/n2); het kind kleurt daarvan de bovenste a van de n1 rijen (de eerste breuk). Het gekleurde stuk is het
        product: a·c van de n1·n2 vakjes."""
        a, n1 = _breuk(rng, RASTER_RIJEN)
        c, n2 = _breuk(rng, RASTER_KOLOMMEN, noemer_min=3)
        juist = {(r, k) for r in range(a) for k in range(c)}
        d.update(soort="maal_raster", onderwerp="maal_raster", x=str(F(a, n1)), y=str(F(c, n2)), start=[0, 0],
                 klad="nee")
        tekst = (f"{a}/{n1} × {c}/{n2}: links van de stippellijn is {c}/{n2}. Kleur daarvan {a}/{n1}: de bovenste "
                 f"{'rij' if a == 1 else 'rijen'}.")
        return Vraag(self.id, f"{self.id}:maal_raster:{a}/{n1}x{c}/{n2}", tekst, raster_tekst(juist), data=d,
                     invoer="raster", model=Rasterveld(n1, n2, set(), c, None),
                     verwacht_tekst=f"de groene vakjes (rij,kolom: {raster_tekst(juist)})")

    def _raster_uitleg(self, v):
        x, y = F(v.data["x"]), F(v.data["y"])
        a, n1, c, n2 = x.numerator, x.denominator, y.numerator, y.denominator
        uit = F(a * c, n1 * n2)
        return [f"Groen: {a} van de {n1} rijen, links van de lijn. Dat {'is' if a * c == 1 else 'zijn'} {a * c} van de {n1 * n2} vakjes.",
                f"{_b(x)} × {_b(y)} = {a * c}/{n1 * n2}" + (f" = {_b(uit)}." if uit.denominator != n1 * n2 else ".")]

    def uitleg(self, v):
        d = v.data
        s = d["soort"]
        if s == "maal_raster":
            return self._raster_uitleg(v)
        if s == "van":
            t, n, g = d["t"], d["n"], d["g"]
            regels = [f"Verdeel {g} in {n} gelijke groepjes: {g} : {n} = {g // n}."]
            if t > 1:
                regels.append(f"Neem er {t}: {t} × {g // n} = {t * g // n}.")
            return regels
        x, y = F(d["x"]), F(d["y"])
        if s == "maal_nat":
            return [f"Vermenigvuldig alleen de teller: {x.numerator} × {y.numerator} = {x.numerator * y.numerator}. "
                    f"De noemer ({y.denominator}) blijft: {x.numerator * y.numerator}/{y.denominator}"
                    + (f" = {v.verwacht}." if v.verwacht != f"{x.numerator * y.numerator}/{y.denominator}" else ".")]
        if s == "maal_breuk":
            return [f"Teller × teller en noemer × noemer: {x.numerator}×{y.numerator} / {x.denominator}×{y.denominator}"
                    f" = {x.numerator * y.numerator}/{x.denominator * y.denominator}" +
                    (f" = {v.verwacht}." if F(x.numerator * y.numerator, x.denominator * y.denominator).denominator
                     != x.denominator * y.denominator else ".")]
        if s == "deel_nat":
            tekst = f"{x.numerator}/{x.denominator * y.numerator}"
            return [f"Delen door {y.numerator} = de noemer × {y.numerator}: {tekst}" +
                    (f" = {v.verwacht}." if tekst != v.verwacht else ".")]
        regels = [f"Delen door {_b(y)} = vermenigvuldigen met het omgekeerde ({y.denominator}/{y.numerator}).",
                  f"{_b(x)} × {y.denominator}/{y.numerator} = {v.verwacht}."]
        if s == "nat_deel" and y.numerator == 1:
            regels.insert(0, f"Hoeveel keer past {_b(y)} in {_b(x)}? In 1 past {_b(y)} {y.denominator} keer.")
        return regels

    les = {"van": ("Een breuk van een getal", "3/4 van 20"),
           "maal_nat": ("Een getal × een breuk", "3 × 2/7"),
           "maal_breuk": ("Een breuk × een breuk", "2/3 × 4/5"),
           "deel_nat": ("Een breuk : een getal", "3/4 : 2"),
           "nat_deel": ("Een getal : een breuk", "4 : 2/3"),
           "deel_breuk": ("Een breuk : een breuk", "3/4 : 2/5")}
    steun = {"van": "In hoeveel gelijke stukken verdeel je? Hoeveel van die stukken neem je?",
             "maal_raster": "Waar de 2 breuken elkaar kruisen, ligt het antwoord.",
             "maal_nat": "Je neemt dezelfde breuk een paar keer. Verandert dan de teller of de noemer?",
             "maal_breuk": "Teller met teller, noemer met noemer. Kan het daarna eenvoudiger?",
             "deel_nat": "Je verdeelt een stuk in kleinere stukken. Wat gebeurt er dan met de noemer?",
             "nat_deel": "Delen door een breuk is maal het omgekeerde. Welke breuk draai je om?",
             "deel_breuk": "Delen door een breuk is maal het omgekeerde. Welke breuk draai je om?"}

    les_getekend = ("van",)

    def les_tekening(self, v):
        return Balk.voor(v.data["t"], v.data["n"], v.data["g"])

    def les_uitleg(self, v, regels):
        s = v.data["soort"]
        if s == "van":
            return ["De noemer zegt in hoeveel gelijke delen je verdeelt.", "De teller zegt hoeveel delen je neemt." if v.data["t"] > 1 else ""]
        begin = {"maal_nat": ["Vermenigvuldig alleen de teller. De noemer blijft."],
                 "maal_breuk": ["Teller × teller, en noemer × noemer."],
                 "deel_nat": ["De stukken worden kleiner: vermenigvuldig de noemer."]}.get(
            s, ["Delen door een breuk = maal het omgekeerde. Draai de tweede breuk om.", "Teller × teller, en noemer × noemer."])
        return [*begin, *[VEREENVOUDIG] * (len(regels) - len(begin))]

    klad = "ja"

    def oplossing(self, v):
        d, s = v.data, v.data["soort"]
        if s == "maal_raster":
            return None
        if s == "van":
            t, n, g = d["t"], d["n"], d["g"]
            return oplossing_van(f"{g} : {n} = {g // n}", f"{t} × {g // n} = {t * g // n}" if t > 1 else "")
        x, y, uit = F(d["x"]), F(d["y"]), F(v.antwoord)
        if s == "maal_nat":
            k = x.numerator
            return oplossing_van(_ketting(f"{k} × {_kb(y)}", f"{k * y.numerator}/{y.denominator}", _kb(uit)))
        if s == "maal_breuk":
            return oplossing_van(_ketting(f"{_kb(x)} × {_kb(y)}",
                                          f"{x.numerator * y.numerator}/{x.denominator * y.denominator}", _kb(uit)))
        if s == "deel_nat":
            k = y.numerator
            return oplossing_van(_ketting(f"{_kb(x)} : {k}", f"{x.numerator}/{x.denominator * k}", _kb(uit)))
        return oplossing_van(_ketting(f"{_kb(x)} : {_kb(y)}", f"{_kb(x)} × {y.denominator}/{y.numerator}",
                                      f"{x.numerator * y.denominator}/{x.denominator * y.numerator}", _kb(uit)))

    def tip(self, v):
        return {"van": "Eerst delen door de noemer, dan vermenigvuldigen met de teller.",
                "maal_nat": "Getal × breuk: vermenigvuldig de teller, de noemer blijft.",
                "maal_breuk": "Teller × teller, noemer × noemer. Vereenvoudig op het einde.",
                "maal_raster": "Elke rij is één deel van de noemer: kleur zoveel rijen als de teller, alleen links "
                               "van de stippellijn.",
                "deel_nat": "Een breuk delen door een getal: vermenigvuldig de noemer met dat getal.",
                "deel_breuk": "Delen door een breuk = vermenigvuldigen met het omgekeerde.",
                "nat_deel": "Hoeveel keer past de breuk in het getal? Of: vermenigvuldig met het omgekeerde."}[
            v.data["soort"]]

    def diagnose(self, v, getal):
        if v.data["soort"] == "maal_raster":
            return self._raster_diagnose(v, getal)
        d = self.niet_vereenvoudigd(v, getal)
        if d:
            return d
        w = _waarde(getal)
        if w is None or w == v.antwoord:
            return None
        s = v.data["soort"]
        if s == "van":
            t, n, g = v.data["t"], v.data["n"], v.data["g"]
            if t > 1 and w == g // n:
                return "alleen_gedeeld", f"Je deelde door {n}, maar vergat daarna × {t} te doen."
            if w == F(g * n, t):
                return "omgekeerd_breuk", f"Omgekeerd: eerst : {n} (de noemer), dan × {t} (de teller)."
            return None
        x, y = F(v.data["x"]), F(v.data["y"])
        if s == "maal_nat" and isinstance(getal, GetypteBreuk) and \
                getal.noemer == y.denominator * x.numerator:
            return "noemer_ook_maal", "Bij getal × breuk wordt alleen de teller vermenigvuldigd."
        if s == "nat_deel" and w == x * y:
            return ("niet_omgekeerd", f"Hoeveel keer past {_b(y)} in {_b(x)}? Dat is meer dan {_b(x)}: vermenigvuldig "
                    "met het omgekeerde.")
        if s == "deel_breuk" and w == x * y:
            return "niet_omgekeerd", "Je vermenigvuldigde gewoon. Bij delen door een breuk keer je ze eerst om."
        return None

    def _raster_diagnose(self, v, getal):
        if not isinstance(getal, str) or getal == v.antwoord:
            return None
        x, y = F(v.data["x"]), F(v.data["y"])
        a, n1, c, n2 = x.numerator, x.denominator, y.numerator, y.denominator
        if getal == raster_tekst({(r, k) for r in range(a) for k in range(n2)}):
            return "raster_hele_rij", f"Kleur alleen links van de stippellijn: daar is {_b(y)}, en je zoekt {_b(x)} daarvan."
        if getal == raster_tekst({(r, k) for r in range(n1 - a, n1) for k in range(c)}) or \
                getal == raster_tekst({(r, k) for r in range(n1 - a) for k in range(c)}):
            return "raster_rest", f"Kleur de bovenste {a} {'rij' if a == 1 else 'rijen'}: elke rij is 1/{n1}."
        return None


# ---- breuk en kommagetal ----------------------------------------------------------------------------------

class Kommagetal(_Breuken):
    id = "wiskunde.breuken.kommagetal"
    naam = "Breuk en kommagetal"
    spiek_kop = "BREUK EN KOMMAGETAL"
    omschrijving = "3/4 = 0,75 en 0,6 = 3/5"
    les = {"naar_komma": ("Van breuk naar kommagetal", "3/4 = 0,75"), "naar_breuk": ("Van kommagetal naar breuk", "0,6 = 3/5")}
    steun = {"naar_komma": "Kan je van de noemer 10, 100 of 1000 maken?",
             "naar_breuk": "Tienden, honderdsten of duizendsten? Kan het daarna eenvoudiger?"}
    denkfouten = {"breuk_als_komma": "de breuk gelezen als kommagetal (3/4 = 3,4)",
                  "tiende_honderdste": "tienden en honderdsten verwisseld"}

    def maak_met(self, p, rng, data=None):
        soort = self.soort(p, rng, data)
        n = rng.choice(p["noemers"])
        t = rng.randint(1, n - 1)
        while math.gcd(t, n) != 1:
            t = rng.randint(1, n - 1)
        komma = D(t) / D(n)
        d = {"soort": soort, "t": t, "n": n, "onderwerp": soort, "vereenvoudigd": True}
        if soort == "naar_komma":
            return Vraag(self.id, f"{self.id}:naar_komma:{t}/{n}", f"{t}/{n} = ?  (als kommagetal)", komma, data=d)
        return Vraag(self.id, f"{self.id}:naar_breuk:{fmt(komma)}",
                     f"{fmt(komma)} = ?  (als breuk, zo eenvoudig mogelijk)", F(t, n), data=d, invoer="breuk")

    def uitleg(self, v):
        t, n = v.data["t"], v.data["n"]
        komma = D(t) / D(n)
        dec = max(1, -komma.normalize().as_tuple().exponent)
        macht = 10 ** dec
        noem = {10: "tienden", 100: "honderdsten", 1000: "duizendsten"}[macht]
        if t * macht // n == 1:
            noem = noem[:-1] if macht == 10 else noem[:-1]
        if v.data["soort"] == "naar_komma":
            return [f"Maak een noemer 10, 100 of 1000: {t}/{n} = {t * macht // n}/{macht}.",
                    f"{t * macht // n} {noem} = {fmt(komma)}."]
        regels = [f"{fmt(komma)} = {t * macht // n} {noem} = {t * macht // n}/{macht}."]
        if n != macht:  # 97/100 is al zo eenvoudig mogelijk: geen "Vereenvoudig: 97/100 = 97/100"
            regels.append(f"Vereenvoudig: {t * macht // n}/{macht} = {t}/{n}.")
        return regels

    def tip(self, v):
        if Fraction(v.antwoord) == Fraction(1, 4):
            return "Denk aan tienden en honderdsten: 0,75 = 75/100. En 3/4 = 75/100."
        return "Denk aan tienden en honderdsten: 0,25 = 25/100. En 1/4 = 25/100."

    def diagnose(self, v, getal):
        d = self.niet_vereenvoudigd(v, getal)
        if d:
            return d
        w = _waarde(getal)
        if w is None or w == F(v.antwoord):
            return None
        t, n = v.data["t"], v.data["n"]
        if v.data["soort"] == "naar_komma" and getal == D(f"{t}.{n}"):
            return "breuk_als_komma", "Een breukstreep is geen komma: 3/4 betekent 3 : 4."
        if w in (F(v.antwoord) * 10, F(v.antwoord) / 10):
            return "tiende_honderdste", "Let op tienden (0,1) en honderdsten (0,01)."
        return None


HERKENNEN = Herkennen()
GELIJKWAARDIG = Gelijkwaardig()
VERGELIJKEN = Vergelijken()
OPTELLEN = Optellen()
BREUK_VAN = BreukVan()
KOMMAGETAL = Kommagetal()
ALLE = [HERKENNEN, GELIJKWAARDIG, VERGELIJKEN, OPTELLEN, BREUK_VAN, KOMMAGETAL]
