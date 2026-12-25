"""Procenten: het honderdveld (aflezen en kleuren), procent ↔ breuk ↔ kommagetal, procent van een getal
(met de procentstrook) en korting, btw en procentuele verandering.
"""

import math
from decimal import Decimal
from fractions import Fraction

from ..beeld_les import met_beeld
from ..getal import GetypteBreuk, fmt, lees_getal, telt
from ..klad import oplossing_van
from ..les import Draai, dichtste
from ..modellen import Honderdveld, Procentstrook
from ..onderwerp import Onderwerp, Vraag
from ..tekeningen.delen import Batterij, Prijskaartje
from . import les_beeld as LES
from .les_regels import MetRegels

D = Decimal
F = Fraction
HONDERDSTE = "honderdste", "honderdsten"


def geld(x):
    """Een bedrag: 24 → '24', 24,2 → '24,20'."""
    x = D(x)
    return fmt(x) if x == x.to_integral_value() else f"{x.quantize(D('0.01')):f}".replace(".", ",")


SPIEKBRIEF = [
    ("PROCENT = PER HONDERD", "accent"),
    ("  35 % = 35 van de 100 = 35/100 = 0,35", ""),
    ("", ""),
    ("HANDIG OM TE KENNEN", "accent"),
    ("  100 % = alles      50 % = 1/2      25 % = 1/4      75 % = 3/4", ""),
    ("  20 % = 1/5         10 % = 1/10     5 % = 1/20      1 % = 1/100", ""),
    ("", ""),
    ("PROCENT VAN EEN GETAL", "accent"),
    ("  20 % van 80: 10 % = 80 : 10 = 8, dus 20 % = 2 × 8 = 16.", ""),
    ("  25 % van 80: 1/4 van 80 = 80 : 4 = 20.", ""),
    ("  Hoeveel % is 12 van 48? 12/48 = 1/4 = 25 %.", ""),
    ("", ""),
    ("KORTING EN BTW", "accent"),
    ("  Korting: nieuwe prijs = prijs − het procent van de prijs.", ""),
    ("  € 240 met 25 % korting: 25 % van 240 = 60, je betaalt 240 − 60 = € 180.", ""),
    ("  Btw: prijs met btw = prijs + het procent van de prijs (6 % of 21 %).", ""),
]

PER_HONDERD = "Procent is per honderd: maal 100."


def deel_regels(p, totaal):
    """p % van totaal als klad-regels, met dezelfde handige strategie als deel_uitleg."""
    deel, t = D(totaal) * D(p) / 100, D(totaal)
    if p == 50:
        return [f"{fmt(t)} : 2 = {fmt(deel)}"]
    if p == 25:
        return [f"{fmt(t)} : 4 = {fmt(deel)}"]
    if p == 75:
        return [f"{fmt(t)} : 4 = {fmt(t / 4)}", f"3 × {fmt(t / 4)} = {fmt(deel)}"]
    if p == 10:
        return [f"{fmt(t)} : 10 = {fmt(deel)}"]
    if p == 1:
        return [f"{fmt(t)} : 100 = {fmt(deel)}"]
    if p == 5:
        return [f"{fmt(t)} : 10 = {fmt(t / 10)}", f"{fmt(t / 10)} : 2 = {fmt(deel)}"]
    if p % 10 == 0:
        return [f"{fmt(t)} : 10 = {fmt(t / 10)}", f"{p // 10} × {fmt(t / 10)} = {fmt(deel)}"]
    return [f"{fmt(t)} : 100 = {fmt(t / 100)}", f"{p} × {fmt(t / 100)} = {fmt(deel)}"]


def deel_waarom(p):
    """Wat er in elke regel van deel_regels gebeurt, zonder de getallen van de som."""
    if p in (50, 25, 10, 1):
        return [f"{p} % is {'de helft' if p == 50 else 'een vierde' if p == 25 else 'een tiende' if p == 10 else 'een honderdste'}."]
    if p == 75:
        return ["Zoek eerst 25 %: dat is een vierde.", "75 % is drie van die vierden."]
    if p == 5:
        return ["Zoek eerst 10 %: dat is een tiende.", "5 % is de helft van 10 %."]
    if p % 10 == 0:
        return ["Zoek eerst 10 %: dat is een tiende.", f"In {p} % past 10 % {p // 10} keer."]
    return ["Zoek eerst 1 %: dat is een honderdste.", f"In {p} % past 1 % {p} keer."]


def deel_uitleg(p, totaal):
    """Hoe je p % van totaal uitrekent, met een handige strategie."""
    deel = D(totaal) * D(p) / 100
    t = fmt(D(totaal))
    if p == 50:
        return f"50 % is de helft: {t} : 2 = {fmt(deel)}."
    if p == 25:
        return f"25 % is een vierde: {t} : 4 = {fmt(deel)}."
    if p == 75:
        return f"25 % = {t} : 4 = {fmt(D(totaal) / 4)}, dus 75 % = 3 × {fmt(D(totaal) / 4)} = {fmt(deel)}."
    if p == 10:
        return f"10 % is een tiende: {t} : 10 = {fmt(deel)}."
    if p == 1:
        return f"1 % is een honderdste: {t} : 100 = {fmt(deel)}."
    if p == 5:
        return f"10 % = {fmt(D(totaal) / 10)}, dus 5 % is de helft daarvan: {fmt(deel)}."
    if p % 10 == 0:
        return f"10 % = {t} : 10 = {fmt(D(totaal) / 10)}, dus {p} % = {p // 10} × {fmt(D(totaal) / 10)} = {fmt(deel)}."
    return f"1 % = {t} : 100 = {fmt(D(totaal) / 100)}, dus {p} % = {p} × {fmt(D(totaal) / 100)} = {fmt(deel)}."


class _Procenten(MetRegels, Onderwerp):
    gestapeld = True
    vast = ("soort",)

    def spiekbrief(self):
        return SPIEKBRIEF

    def lees(self, tekst):
        return lees_getal((tekst or "").replace("%", "").replace("€", ""))


# ---- het honderdveld -------------------------------------------------------------------------------------

@met_beeld(**LES.VELD, regels=LES.veld, beeld=LES.beeld_veld, kort=[*SPIEKBRIEF[:1], ("  Procent betekent: van de 100.", ""), *SPIEKBRIEF[2:6]])
class Veld(_Procenten):
    id = "wiskunde.procenten.honderdveld"
    naam = "Het honderdveld"
    spiek_kop = "PROCENT = PER HONDERD"
    omschrijving = "procent = per honderd: aflezen en kleuren"
    denkfouten = {"wit_geteld": "de witte vakjes geteld in plaats van de gekleurde",
                  "kommagetal_ipv_procent": "een kommagetal gegeven in plaats van een percentage"}

    def maak_met(self, p, rng, data=None):
        soort = self.soort(p, rng, data)
        d = {"soort": soort, "onderwerp": soort}
        if soort == "kleuren_breuk":
            t, n = rng.choice([(1, 2), (1, 4), (3, 4), (1, 5), (2, 5), (3, 5), (4, 5), (1, 10), (3, 10), (7, 10),
                               (1, 20), (3, 20), (1, 25), (1, 50)])
            pct = 100 * t // n
            d.update(t=t, n=n, pct=pct)
            return Vraag(self.id, f"{self.id}:kleuren_breuk:{t}/{n}", f"Kleur {t}/{n} van het honderdveld.", D(pct),
                         data=d, invoer="veld", model=Honderdveld(), verwacht_tekst=f"{pct} vakjes ({pct} %)")
        pct = rng.randint(1, 19) * 5 if p["vijfvouden"] else rng.randint(3, 97)
        d["pct"] = pct
        if soort == "kleuren":
            return Vraag(self.id, f"{self.id}:kleuren:{pct}", f"Kleur {pct} % van het honderdveld.", D(pct), data=d,
                         invoer="veld", model=Honderdveld(), verwacht_tekst=f"{pct} vakjes")
        return Vraag(self.id, f"{self.id}:aflezen:{pct}", "Welk percentage is gekleurd?", D(pct), eenheid="%",
                     data=d, model=Honderdveld(set(range(pct))), verwacht_tekst=f"{pct} %")

    def uitleg(self, v):
        d = v.data
        pct = d["pct"]
        rijen, rest = divmod(pct, 10)
        regels = []
        if d["soort"] == "kleuren_breuk":
            regels.append(f"{d['t']}/{d['n']} = {pct}/100 (teller en noemer × {100 // d['n']}) = {pct} %.")
        regels.append(f"{pct} % = {pct} van de 100 vakjes = {rijen} volle rij{'en' if rijen != 1 else ''} "
                      f"(× 10)" + (f" en nog {rest} vakje{'s' if rest != 1 else ''}." if rest else "."))
        return regels

    def tip(self, v):
        return "Het veld heeft 100 vakjes. Eén rij is 10 vakjes = 10 %."

    def diagnose(self, v, getal):
        if getal is None or getal == v.antwoord:
            return None
        pct = v.data["pct"]
        if getal == 100 - pct:
            return "wit_geteld", "Je telde de witte vakjes. Gevraagd zijn de gekleurde."
        if getal == D(pct) / 100:
            return "kommagetal_ipv_procent", f"{fmt(D(pct) / 100)} is juist als kommagetal. Hoeveel is dat van 100 vakjes?"
        return None


# ---- procent, breuk en kommagetal -----------------------------------------------------------------------------

NETTE_BREUKEN = [(1, 2), (1, 4), (3, 4), (1, 5), (2, 5), (3, 5), (4, 5), (1, 10), (3, 10), (7, 10), (9, 10),
                 (1, 20), (3, 20), (1, 25), (1, 50), (1, 100)]


PARAAT = [(1, 2), (1, 4), (3, 4), (1, 5), (1, 10), (1, 100)]   # paraat vanaf het 4de (Op.stap)
PARAAT_SOORTEN = ("breuk_naar_procent", "procent_naar_breuk", "komma_naar_procent", "procent_naar_komma",
                  "breuk_naar_komma", "komma_naar_breuk")


class Omzetten(_Procenten):
    id = "wiskunde.procenten.omzetten"
    naam = "Procent, breuk en kommagetal"
    spiek_kop = "HANDIG OM TE KENNEN"
    omschrijving = "25 % = 1/4 = 0,25"
    les = {"breuk_naar_procent": ("Van breuk naar procent", "2/5 = 40 %"), "procent_naar_breuk": ("Van procent naar breuk", "40 % = 2/5"),
           "komma_naar_procent": ("Van kommagetal naar procent", "0,35 = 35 %"),
           "procent_naar_komma": ("Van procent naar kommagetal", "35 % = 0,35")}
    steun = {"breuk_naar_procent": "Hoeveel is dat op de honderd? Maak de noemer 100.",
             "procent_naar_breuk": "Procent is per honderd. Kan de breuk daarna eenvoudiger?",
             "komma_naar_procent": "Hoeveel honderdsten zijn dat?",
             "procent_naar_komma": "Procent is per honderd: honderdsten. Hoeveel cijfers staan er na de komma?"}
    denkfouten = {"komma_procent": "kommagetal en procent: de komma 2 plaatsen verkeerd",
                  "niet_vereenvoudigd": "niet volledig vereenvoudigd",
                  "cijfers_overnemen": "de cijfers van de breuk overgenomen (1/4 = 14 %)"}

    def kop_op_spiekbrief(self, v):
        return "PROCENT = PER HONDERD" if v.data["soort"] in ("komma_naar_procent", "procent_naar_komma") else self.spiek_kop

    vast = ("soort", "paraat")

    def maak_met(self, p, rng, data=None):
        if data and data.get("paraat"):
            return self._paraat(rng, data)
        soort = self.soort(p, rng, data)
        t, n = rng.choice(NETTE_BREUKEN)
        pct = D(100 * t) / n
        d = {"soort": soort, "t": t, "n": n, "pct": str(pct), "onderwerp": soort}
        if soort == "procent_naar_breuk":
            return Vraag(self.id, f"{self.id}:{soort}:{fmt(pct)}", f"{fmt(pct)} % = ?  (als breuk, zo eenvoudig "
                         "mogelijk)", F(t, n), data={**d, "vereenvoudigd": True}, invoer="breuk")
        if soort == "breuk_naar_procent":
            return Vraag(self.id, f"{self.id}:{soort}:{t}/{n}", f"{t}/{n} = ?", pct, eenheid="%", data=d)
        komma = pct / 100
        if soort == "komma_naar_procent":
            return Vraag(self.id, f"{self.id}:{soort}:{fmt(komma)}", f"{fmt(komma)} = ?", pct, eenheid="%", data=d)
        return Vraag(self.id, f"{self.id}:{soort}:{fmt(pct)}", f"{fmt(pct)} % = ?  (als kommagetal)", komma, data=d)

    def _paraat(self, rng, data):
        """Paraat (Snelrekenen, 60 s of 20 sommen): de zes breuken die je vanbuiten kent, in alle richtingen. De
        vraag zegt zelf wat je typt (het snelrekenscherm toont geen eenheid)."""
        t, n = (data["t"], data["n"]) if "t" in data and "n" in data else rng.choice(PARAAT)
        soort = data.get("soort") if data.get("soort") in PARAAT_SOORTEN else rng.choice(PARAAT_SOORTEN)
        pct = D(100 * t) / n
        komma = pct / 100
        d = {"soort": soort, "t": t, "n": n, "pct": str(pct), "onderwerp": soort, "paraat": True}
        breuk = {"invoer": "breuk", "data": {**d, "vereenvoudigd": True}}
        tekst, antwoord, extra = {
            "breuk_naar_procent": (f"{t}/{n} = ? %", pct, {"eenheid": "%", "data": d}),
            "procent_naar_breuk": (f"{fmt(pct)} % = ? (breuk)", F(t, n), breuk),
            "komma_naar_procent": (f"{fmt(komma)} = ? %", pct, {"eenheid": "%", "data": d}),
            "procent_naar_komma": (f"{fmt(pct)} % = ? (kommagetal)", komma, {"data": d}),
            "breuk_naar_komma": (f"{t}/{n} = ? (kommagetal)", komma, {"data": d}),
            "komma_naar_breuk": (f"{fmt(komma)} = ? (breuk)", F(t, n), breuk)}[soort]
        return Vraag(self.id, f"{self.id}:paraat:{soort}:{t}/{n}", tekst, antwoord, **extra)

    def uitleg(self, v):
        d = v.data
        t, n, pct = d["t"], d["n"], D(d["pct"])
        honderdsten = f"{fmt(pct)}/100"
        s = d["soort"]
        if s == "breuk_naar_komma":
            return [f"Maak de noemer 100: {t}/{n} = {honderdsten} = {fmt(pct / 100)}."]
        if s == "komma_naar_breuk":
            return [f"{fmt(pct / 100)} = {honderdsten}.", f"Vereenvoudig: {honderdsten} = {t}/{n}."]
        if s == "procent_naar_breuk":
            return [f"{fmt(pct)} % = {honderdsten}.", f"Vereenvoudig: {honderdsten} = {t}/{n}."]
        if s == "breuk_naar_procent" and n == 100:
            return [f"{t}/100 = {telt(t, *HONDERDSTE)} = {t} %."]
        if s == "breuk_naar_procent":
            return [f"Maak de noemer 100: {t}/{n} = {t}×{100 // n} / {n}×{100 // n} = {honderdsten} = {fmt(pct)} %."]
        if s == "komma_naar_procent":
            return [f"{fmt(pct / 100)} = {telt(pct, *HONDERDSTE)} = {fmt(pct)} %.", "Kommagetal → procent: × 100."]
        return [f"{fmt(pct)} % = {telt(pct, *HONDERDSTE)} = {fmt(pct / 100)}.", "Procent → kommagetal: : 100."]

    def tip(self, v):
        return "Procent betekent 'per honderd': 35 % = 35/100 = 0,35."

    def diagnose(self, v, getal):
        if isinstance(getal, GetypteBreuk):
            if getal.waarde == v.antwoord and not getal.eenvoudigst:
                return "niet_vereenvoudigd", f"{getal} is juist, maar kan nog eenvoudiger."
            return None
        if getal is None or getal == v.antwoord:
            return None
        t, n = v.data["t"], v.data["n"]
        if v.data["soort"] in ("breuk_naar_procent", "breuk_naar_komma") and \
                getal in (D(f"{t}{n}"), D(f"0.{t}{n}"), D(f"{t}.{n}")):
            return "cijfers_overnemen", f"{t}/{n} betekent {t} : {n}. Maak de noemer 100."
        if getal in (v.antwoord * 100, v.antwoord / 100, v.antwoord * 10, v.antwoord / 10):
            return "komma_procent", "Let op de komma. Procent is altijd per 100: hoeveel honderdsten zijn het?"
        return None


# ---- procent van een getal ----------------------------------------------------------------------------------

def _stap(pct):
    """Van een veelvoud hiervan is het procent een geheel getal: 25 % → 4."""
    return 100 // math.gcd(pct, 100)


def _veelvouden(stap, laag, hoog):
    """De veelvouden van stap tussen laag en hoog, en altijd minstens het eerste vanaf laag."""
    eerste = -(-laag // stap) * stap
    return range(eerste, max(eerste, hoog) + 1, stap)


GEHEEL_ZINNEN = ["{pct} % is {deel}. Hoeveel is 100 %?",
                 "{pct} % van de kinderen komt met de fiets: dat {zijn} er {deel}. Hoeveel kinderen zijn er?",
                 "Je spaarde al {pct} % van het geld voor {ding}: € {deel}. Hoeveel heb je nodig (in euro)?"]


class ProcentVan(_Procenten):
    id = "wiskunde.procenten.van"
    naam = "Procent van een getal"
    spiek_kop = "PROCENT VAN EEN GETAL"
    omschrijving = "20 % van 80, en hoeveel % is 12 van 48?"
    denkfouten = {"procent_als_antwoord": "het percentage zelf als antwoord gegeven",
                  "gedeeld_door_procent": "door het percentage gedeeld",
                  "rest_berekend": "het andere deel berekend (100 % − …)",
                  "geheel_deel": "bij het geheel zoeken het procent van het deel genomen"}

    def maak_met(self, p, rng, data=None):
        soort = self.soort(p, rng, data)
        pct = rng.choice(p["procenten"])
        # een totaal waarbij het deel een mooi getal is
        stap = _stap(pct)
        totaal = stap * rng.randint(1, max(1, p["max"] // stap))
        while totaal < 10:
            totaal += stap
        return self._vraag(soort, pct, totaal, (data or {}).get("zin", rng.randrange(len(GEHEEL_ZINNEN))) if soort == "geheel" else None)

    def _vraag(self, soort, pct, totaal, zin=None):
        deel = D(totaal) * pct / 100
        d = {"soort": soort, "pct": pct, "totaal": totaal, "onderwerp": soort}
        if soort == "geheel":  # het geheel zoeken (B8): 20 % is 12, hoeveel is 100 %?
            d["zin"] = zin
            return Vraag(self.id, f"{self.id}:geheel:{pct}:{fmt(deel)}",
                         GEHEEL_ZINNEN[zin].format(pct=pct, deel=fmt(deel), ding="een fiets" if totaal >= DINGEN["een fiets"][0] else "een cadeau", zijn="is" if deel == 1 else "zijn"), D(totaal), data=d,
                         model_na=Procentstrook(D(totaal), D(pct), toon_deel=True))
        if soort == "welk_procent":
            return Vraag(self.id, f"{self.id}:welk_procent:{fmt(deel)}/{totaal}",
                         f"Hoeveel procent is {fmt(deel)} van {totaal}?", D(pct), eenheid="%", data=d,
                         model_na=Procentstrook(D(totaal), D(pct), toon_deel=True))
        return Vraag(self.id, f"{self.id}:van:{pct}:{totaal}", f"{pct} % van {totaal} =", deel, data=d,
                     model=Procentstrook(D(totaal), D(pct)), model_na=Procentstrook(D(totaal), D(pct), toon_deel=True))

    def uitleg(self, v):
        pct, totaal = v.data["pct"], v.data["totaal"]
        if v.data["soort"] == "geheel":
            g, deel = math.gcd(pct, 100), D(totaal) * pct / 100
            stuk = deel / (pct // g)
            return [f"{pct} % is {fmt(deel)}." + (f" Dan is {g} % = {fmt(deel)} : {pct // g} = {fmt(stuk)}."
                                                 if g != pct else ""),
                    f"100 % = {100 // g} × {fmt(stuk)} = {totaal}."]
        if v.data["soort"] == "welk_procent":
            deel = D(totaal) * pct / 100
            f = F(deel) / totaal
            return [f"Maak er een breuk van: {fmt(deel)}/{totaal} = {f.numerator}/{f.denominator}.",
                    f"{f.numerator}/{f.denominator} = {pct}/100 = {pct} %."]
        return [deel_uitleg(pct, totaal)]

    def les_speel(self, v, p):
        s, d, procenten = v.data["soort"], v.data, sorted(p["procenten"])
        pct, totaal, zin = d["pct"], d["totaal"], d.get("zin")
        deel = D(totaal) * pct / 100
        totalen = lambda pct: _veelvouden(_stap(pct), 10, p["max"])   # noqa: E731
        maak = lambda pct, totaal: self._vraag(s, pct, int(totaal), zin)   # noqa: E731
        if s == "geheel":       # het deel blijft als het kan: dan verandert het hele getal
            return ("Zoek eens: wat gebeurt er met het hele getal als het procent groter wordt?",
                    [Draai(procenten, pct, lambda w: maak(w, dichtste(totalen(w), deel * 100 / w))),
                     Draai([D(t) * pct / 100 for t in totalen(pct)], deel, lambda w: maak(pct, w * 100 / pct))])
        heel = Draai(totalen(pct), totaal, lambda w: maak(pct, w))
        if s == "welk_procent":
            return ("Zoek eens: vind 2 keer hetzelfde procent, met andere getallen.",
                    [Draai([D(totaal) * x / 100 for x in procenten if totaal % _stap(x) == 0], deel, lambda w: maak(int(w * 100 / totaal), totaal)),
                     heel])
        return ("Zoek eens: vind 2 keer dezelfde uitkomst, met een ander procent.",
                [Draai(procenten, pct, lambda w: maak(w, dichtste(totalen(w), totaal))), heel])

    les = {"van": ("Procent van een getal", "30 % van 80"),
           "geheel": ("Zoek het hele getal", "20 % is 12. Hoeveel is 100 %?"),
           "welk_procent": ("Hoeveel procent is het?", "12 van 48")}
    steun = {"van": "Welk makkelijk procent ken je al? Reken van daar verder.",
             "geheel": "Het geheel is altijd 100 %. Hoeveel keer past het stuk daarin?",
             "welk_procent": "Welk deel van het geheel is het? Zet dat om naar een deel van 100."}

    les_getekend = ("van",)

    def les_tekening(self, v):
        return Batterij.voor(v.data["pct"], v.data["totaal"])

    def les_uitleg(self, v, regels):
        s, pct = v.data["soort"], v.data["pct"]
        if s == "van":
            return deel_waarom(pct)
        if s == "welk_procent":
            return ["Deel het stuk door het geheel.", PER_HONDERD]
        g = math.gcd(pct, 100)
        keer = f"Hoeveel keer past {g} % in 100 %? Zoveel keer neem je dat stuk."
        return [f"Zoek eerst hoeveel {g} % is.", keer] if g != pct else [keer]

    klad = "ja"

    def oplossing(self, v):
        pct, totaal = v.data["pct"], v.data["totaal"]
        if v.data["soort"] == "geheel":
            g, deel = math.gcd(pct, 100), D(totaal) * pct / 100
            stuk = deel / (pct // g)
            return oplossing_van(f"{fmt(deel)} : {pct // g} = {fmt(stuk)}" if g != pct else "",
                                 f"{100 // g} × {fmt(stuk)} = {totaal}")
        if v.data["soort"] == "welk_procent":
            deel = D(totaal) * pct / 100
            return oplossing_van(f"{fmt(deel)} : {totaal} = {fmt(D(pct) / 100)}", f"{fmt(D(pct) / 100)} × 100 = {pct}")
        return oplossing_van(*deel_regels(pct, totaal))

    def tip(self, v):
        if v.data["soort"] == "geheel":
            return "Zoek eerst 10 % (of 5 %, of 25 %). Hoeveel keer past dat in 100 %?"
        if v.data["soort"] == "welk_procent":
            return "Schrijf het als breuk (deel/geheel) en maak de noemer 100."
        return "Begin bij 10 % (: 10) of 1 % (: 100), of gebruik 50 % = de helft en 25 % = een vierde."

    def diagnose(self, v, getal):
        if getal is None or getal == v.antwoord:
            return None
        pct, totaal = v.data["pct"], v.data["totaal"]
        if v.data["soort"] == "welk_procent":
            return None
        if v.data["soort"] == "geheel":
            deel = D(totaal) * pct / 100
            if getal == deel * pct / 100:
                return "geheel_deel", f"{fmt(deel)} is al het deel ({pct} %). Zoek 100 %: het hele getal."
            return None
        if getal == pct:
            return "procent_als_antwoord", f"{pct} is het percentage. Gevraagd is hoeveel {pct} % van {totaal} is."
        if pct and getal == D(totaal) / pct:
            return "gedeeld_door_procent", f"Deel niet door {pct}: deel door 100 (dat is 1 %) en neem dan × {pct}."
        if getal == totaal - v.antwoord:
            return "rest_berekend", f"Dat is {100 - pct} %, het andere deel."
        return None


# ---- korting, btw en procentuele verandering --------------------------------------------------------------------

# wat het kost, van en tot (euro): zo kost een voetbal nooit € 380 en een fiets geen € 10
DINGEN = {"een fiets": (100, 500), "een jas": (30, 200), "een spelcomputer": (150, 500), "een paar schoenen": (30, 200),
          "een tent": (50, 400), "een skateboard": (30, 150), "een gitaar": (80, 500), "een step": (40, 300),
          "een rugzak": (20, 120), "een voetbal": (10, 50)}


def _ding_van(prijs, ding, rng):
    """ding als het zoveel kan kosten, en anders iets anders."""
    kan = [x for x, (van, tot) in DINGEN.items() if van <= prijs <= tot]
    return ding if ding in kan else rng.choice(kan)


class Korting(_Procenten):
    id = "wiskunde.procenten.korting"
    naam = "Korting en btw"
    spiek_kop = "KORTING EN BTW"
    omschrijving = "wat betaal je met korting of met btw?"
    denkfouten = {"alleen_korting": "alleen de korting berekend (niet afgetrokken van de prijs)",
                  "korting_opgeteld": "de korting bij de prijs opgeteld",
                  "btw_vergeten": "de btw niet bij de prijs geteld",
                  "verkeerd_grondgetal": "het procent berekend van het verkeerde bedrag"}

    def maak_met(self, p, rng, data=None):
        soort = self.soort(p, rng, data)
        ding = rng.choice(list(DINGEN))
        if soort == "korting":
            pct = rng.choice([10, 20, 25, 30, 40, 50])
            stap = _stap(pct)
            prijs = stap * rng.randint(max(1, 20 // stap), 400 // stap)
            return self._prijs(soort, pct, prijs, _ding_van(prijs, ding, rng))
        if soort == "btw":
            pct = rng.choice([6, 21])
            prijs = rng.choice([10, 20, 50, 100]) * rng.randint(1, 5) if pct == 21 else 50 * rng.randint(1, 8)
            return self._prijs(soort, pct, prijs, _ding_van(prijs, ding, rng))
        # procentuele verandering (stijging of daling)
        pct = rng.choice([10, 20, 25, 50])
        return self._verandering(soort, pct, _stap(pct) * rng.randint(1, 20), ding)

    def _prijs(self, soort, pct, prijs, ding):
        d = {"soort": soort, "ding": ding, "onderwerp": soort, "pct": pct, "prijs": prijs}
        if soort == "korting":
            nieuw = D(prijs) * (100 - pct) / 100
            return Vraag(self.id, f"{self.id}:korting:{pct}:{prijs}",
                         f"{ding.capitalize()} kost € {prijs}. Je krijgt {pct} % korting. Wat betaal je?", nieuw,
                         eenheid="euro", data=d, model_na=Procentstrook(D(prijs), D(pct), "euro", toon_deel=True),
                         verwacht_tekst=f"{geld(nieuw)} euro")
        nieuw = D(prijs) * (100 + pct) / 100
        return Vraag(self.id, f"{self.id}:btw:{pct}:{prijs}",
                     f"{ding.capitalize()} kost € {prijs} zonder btw. Er komt {pct} % btw bij. Prijs met btw?",
                     nieuw, eenheid="euro", data=d, verwacht_tekst=f"{geld(nieuw)} euro")

    def _verandering(self, soort, pct, oud, ding):
        nieuw = D(oud) * (100 + pct if soort == "stijging" else 100 - pct) / 100
        d = {"soort": soort, "ding": ding, "onderwerp": soort, "pct": pct, "oud": oud, "nieuw": str(nieuw)}
        woord = "duurder" if soort == "stijging" else "goedkoper"
        return Vraag(self.id, f"{self.id}:{soort}:{oud}:{fmt(nieuw)}",
                     f"De prijs gaat van € {oud} naar € {geld(nieuw)}. Hoeveel procent {woord}?", D(pct), eenheid="%",
                     data=d)

    def uitleg(self, v):
        d = v.data
        s = d["soort"]
        if s == "korting":
            korting = D(d["prijs"]) * d["pct"] / 100
            return [deel_uitleg(d["pct"], d["prijs"]).replace(f"= {fmt(korting)}.", f"= € {geld(korting)} korting."),
                    f"Je betaalt € {d['prijs']} − € {geld(korting)} = € {geld(v.antwoord)}."]
        if s == "btw":
            btw = D(d["prijs"]) * d["pct"] / 100
            return [deel_uitleg(d["pct"], d["prijs"]).replace(f"= {fmt(btw)}.", f"= € {geld(btw)} btw."),
                    f"Met btw: € {d['prijs']} + € {geld(btw)} = € {geld(v.antwoord)}."]
        verschil = abs(D(d["nieuw"]) - d["oud"])
        return [f"Het verschil is € {geld(verschil)}. Vergelijk met de oude prijs: {geld(verschil)}/{d['oud']}.",
                f"{geld(verschil)}/{d['oud']} = {d['pct']}/100 = {d['pct']} %."]

    def les_speel(self, v, p):
        s, d, pct = v.data["soort"], v.data, v.data["pct"]
        if s in ("stijging", "daling"):
            oud = d["oud"]
            nieuwe = {D(oud) * (100 + x) / 100: x for x in (-50, -25, -20, -10, 10, 20, 25, 50) if oud % _stap(x) == 0}
            return ("Zoek eens: ga van € 40 naar € 50, en van € 50 naar € 40. Is dat evenveel procent?",
                    [Draai(_veelvouden(_stap(pct), 1, 200), oud, lambda w: self._verandering(s, pct, w, d["ding"])),
                     Draai(list(nieuwe), D(d["nieuw"]), lambda w: self._verandering(
                         "stijging" if nieuwe[w] > 0 else "daling", abs(nieuwe[w]), oud, d["ding"]), geld(D(d["nieuw"])))])
        prijs, (van, tot) = d["prijs"], DINGEN[d["ding"]]      # het ding blijft, dus de prijs blijft er een voor dat ding
        if s == "korting":
            zoek, procenten = "Zoek eens: bij welke korting betaal je de helft? En bij welke drie vierde?", (10, 20, 25, 30, 40, 50)
            prijzen = lambda pct: _veelvouden(_stap(pct), max(20, van), min(400, tot))   # noqa: E731
        else:
            zoek, procenten = "Zoek eens: hoeveel scheelt 6 % of 21 % btw bij dezelfde prijs?", (6, 21)
            prijzen = lambda pct: _veelvouden(50 if pct == 6 else 10, van, tot)   # noqa: E731
        maak = lambda pct, prijs: self._prijs(s, pct, prijs, d["ding"])   # noqa: E731
        return zoek, [Draai(prijzen(pct), prijs, lambda w: maak(pct, w)),
                      Draai(procenten, pct, lambda w: maak(w, dichtste(prijzen(w), prijs)))]

    les = {"korting": ("Korting", "€ 80 met 25 % korting"),
           "btw": ("Btw", "€ 50 zonder btw, 21 % btw"),
           ("stijging", "daling"): ("Hoeveel procent duurder of goedkoper?", "van € 40 naar € 50")}
    steun = {"korting": "Reken eerst de korting uit. Komt ze erbij of gaat ze eraf?",
             "btw": "Reken eerst de btw uit. Komt ze erbij of gaat ze eraf?",
             "stijging": "Hoeveel is het verschil? Vergelijk het met de oude prijs.",
             "daling": "Hoeveel is het verschil? Vergelijk het met de oude prijs."}

    les_getekend = ("korting", "btw")

    def les_tekening(self, v):
        return Prijskaartje.voor(v.data["prijs"], v.data["pct"], v.data["soort"] == "btw")

    def les_uitleg(self, v, regels):
        s = v.data["soort"]
        if s in ("korting", "btw"):
            return [*deel_waarom(v.data["pct"]), "Trek de korting af van de prijs." if s == "korting" else "Tel de btw bij de prijs."]
        return ["Hoeveel verschillen de twee prijzen?", "Vergelijk met de oude prijs: deel daardoor.", PER_HONDERD]

    klad = "ja"

    def oplossing(self, v):
        d, s = v.data, v.data["soort"]
        if s in ("korting", "btw"):
            deel = D(d["prijs"]) * d["pct"] / 100
            return oplossing_van(*deel_regels(d["pct"], d["prijs"]),
                                 f"{d['prijs']} {'−' if s == 'korting' else '+'} {fmt(deel)} = {fmt(v.antwoord)}")
        nieuw, oud = D(d["nieuw"]), D(d["oud"])
        verschil = abs(nieuw - oud)
        return oplossing_van(f"{fmt(max(nieuw, oud))} − {fmt(min(nieuw, oud))} = {fmt(verschil)}",
                             f"{fmt(verschil)} : {fmt(oud)} = {fmt(D(d['pct']) / 100)}",
                             f"{fmt(D(d['pct']) / 100)} × 100 = {d['pct']}")

    def tip(self, v):
        s = v.data["soort"]
        if s == "korting":
            return "Reken eerst uit hoeveel de korting is. Trek dat dan af van de prijs."
        if s == "btw":
            return "Reken eerst uit hoeveel de btw is. Tel dat dan bij de prijs."
        return "Hoeveel is het verschil? Hoeveel procent is dat van de OUDE prijs?"

    def diagnose(self, v, getal):
        if getal is None or getal == v.antwoord:
            return None
        d = v.data
        s = d["soort"]
        if s in ("korting", "btw"):
            deel = D(d["prijs"]) * d["pct"] / 100
            if getal == deel:
                return ("alleen_korting" if s == "korting" else "btw_vergeten",
                        f"€ {geld(deel)} is de {'korting' if s == 'korting' else 'btw'} zelf. "
                        f"{'Trek ze af van' if s == 'korting' else 'Tel ze bij'} de prijs.")
            if s == "korting" and getal == d["prijs"] + deel:
                return "korting_opgeteld", "Korting maakt het goedkoper: aftrekken, niet optellen."
            if s == "btw" and getal == d["prijs"]:
                return "btw_vergeten", "Je vergat de btw bij de prijs te tellen."
            return None
        verschil = abs(D(d["nieuw"]) - d["oud"])
        if getal == (verschil / D(d["nieuw"]) * 100).quantize(D(1)):
            return "verkeerd_grondgetal", "Vergelijk het verschil met de OUDE prijs, niet met de nieuwe."
        return None


VELD = Veld()
OMZETTEN = Omzetten()
PROCENT_VAN = ProcentVan()
KORTING = Korting()
ALLE = [VELD, OMZETTEN, PROCENT_VAN, KORTING]
