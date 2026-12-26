"""Data, kans en logica (W6, 0.51): het tiende domein van Wiskunde.

- Tabellen en grafieken: een staafdiagram, een lijndiagram en een tabel aflezen; de mediaan (vanaf L6).
- Kans: zeker, mogelijk of onmogelijk; wat heeft de grootste kans; de kans als breuk.
- Sorteren en logica: waar hoort een getal in een Venndiagram, welk getal hoort er niet bij, wie is de grootste.
"""

import math
from decimal import Decimal
from fractions import Fraction
from typing import NamedTuple

from ..beeld_les import beeld_van, met_beeld, zonder_regels
from ..getal import met_eenheid, telt
from ..modellen import Diagram, Rasterveld, Tabel, meerkeuze, raster_tekst
from ..onderwerp import Onderwerp, Vraag
from . import les_data as LES

D = Decimal

# ---- Tabellen en grafieken --------------------------------------------------------------------------------------

DAGEN = ["ma", "di", "wo", "do", "vr"]


class Grafiek(NamedTuple):
    """Waarover een staaf- of lijndiagram gaat. `hoogste_stap` is verplicht: het grootste streepje op de as dat nog echt kan. Een staaf
    of een punt is hoogstens 8 streepjes hoog, dus met 5 wordt het hoogstens 40 °C."""
    titel: str
    labels: list
    eenheid: str
    hoogste_stap: int
    waarde: str
    meeste: str
    verschil: str


STAVEN = [
    Grafiek("Gelezen boeken per dag", DAGEN, "boeken", 10, "Hoeveel boeken las de klas op {a}?",
            "Op welke dag las de klas de meeste boeken?", "Hoeveel boeken meer las de klas op {a} dan op {b}?"),
    Grafiek("Met de fiets naar school", DAGEN, "kinderen", 50, "Hoeveel kinderen kwamen op {a} met de fiets?",
            "Op welke dag kwamen de meeste kinderen met de fiets?", "Hoeveel kinderen meer fietsten er op {a} dan op {b}?"),
    Grafiek("Lievelingsfruit op school", ["appel", "peer", "banaan", "kiwi"], "kinderen", 50,
            "Hoeveel kinderen kozen {a}?", "Welk fruit kozen de meeste kinderen?",
            "Hoeveel kinderen meer kozen {a} dan {b}?"),
    Grafiek("Punten op de quiz", ["A", "B", "C", "D", "E"], "punten", 50, "Hoeveel punten haalde team {a}?",
            "Welk team haalde de meeste punten?", "Hoeveel punten meer haalde team {a} dan team {b}?"),
]
LIJNEN = [
    Grafiek("Temperatuur (°C)", ["8u", "10u", "12u", "14u", "16u"], "°C", 5, "Hoe warm was het om {a}?",
            "Wanneer was het het warmst?", "Hoeveel graden warmer was het om {a} dan om {b}?"),
    Grafiek("Lengte van de plant (cm)", ["w1", "w2", "w3", "w4", "w5"], "cm", 20, "Hoe lang was de plant in week {n}?",
            "In welke week was de plant het langst?", "Hoeveel cm groeide de plant van week {n_b} tot week {n}?"),
    Grafiek("Bezoekers van het zwembad", DAGEN, "bezoekers", 100, "Hoeveel bezoekers kwamen er op {a}?",
            "Op welke dag kwamen de meeste bezoekers?", "Hoeveel bezoekers meer kwamen er op {a} dan op {b}?"),
]


def _met_stap(rijen, stappen, rng):
    """Een onderwerp voor het diagram en een streepje op de as dat erbij past."""
    rij, stap = rng.choice(rijen), rng.choice(stappen)
    if stap > rij.hoogste_stap:
        rij = rng.choice([r for r in rijen if stap <= r.hoogste_stap])
    return rij, stap


MAKEN_RIJEN = 8  # zelf een staafdiagram (0.54): hoogstens 8 vakjes hoog, past in het vak Vraag in het kleinste venster
KLASSEN = ["5A", "5B", "5C"]
SPORTEN = ["lopen", "springen", "werpen"]
VOLUIT = {"ma": "maandag", "di": "dinsdag", "wo": "woensdag", "do": "donderdag", "vr": "vrijdag"}
MEDIAAN = ["De punten van {n} kinderen op een toets", "Zoveel minuten lazen {n} kinderen gisteren",
           "Zoveel doelpunten maakte de ploeg in {n} matchen"]

# ---- Kans -------------------------------------------------------------------------------------------------------

KLEUREN = ["rode", "blauwe", "groene", "gele"]
ZEKER, MOGELIJK, ONMOGELIJK = "zeker", "mogelijk", "onmogelijk"
EVEN_VEEL = "evenveel kans"
DOBBELSTEEN = [("een 6", 1), ("een even getal", 3), ("meer dan 4", 2), ("minder dan 3", 2), ("een 1 of een 2", 2),
               ("een oneven getal", 3), ("een getal kleiner dan 7", 6)]

# ---- Sorteren en logica -----------------------------------------------------------------------------------------

KENMERKEN = {
    "even": lambda n: n % 2 == 0,
    "oneven": lambda n: n % 2 == 1,
    "deelbaar door 3": lambda n: n % 3 == 0,
    "deelbaar door 5": lambda n: n % 5 == 0,
    "een veelvoud van 4": lambda n: n % 4 == 0,
    "deelbaar door 10": lambda n: n % 10 == 0,
    "groter dan 30": lambda n: n > 30,
}
NIET_SAMEN = {frozenset({"even", "oneven"}), frozenset({"even", "een veelvoud van 4"}),
              frozenset({"deelbaar door 5", "deelbaar door 10"}), frozenset({"oneven", "een veelvoud van 4"}),
              frozenset({"oneven", "deelbaar door 10"}), frozenset({"even", "deelbaar door 10"})}
VAKKEN = ["in A, niet in B", "in B, niet in A", "in A en in B (het midden)", "buiten A en B"]
VENN = [" ┌───────────────┐",
        " │   A   ┌───────┼───────┐",
        " │       │ A en B│   B   │",
        " │       └───────┼───────┘",
        " └───────────────┘   buiten"]
# buitenbeentje: de kenmerken die een groep kunnen maken (en die we nakijken: geen tweede juist antwoord)
# Wat een kind ook kan zien bij "Welk getal hoort er niet bij?": dan mag een ander getal daardoor niet alleen staan.
OOK_TE_ZIEN = [*(lambda n, k=k: n % k == 0 for k in range(2, 11)), *(lambda n, c=c: len(str(n)) == c for c in (1, 2, 3, 4)),
               lambda n: n % 11 == 0, lambda n: math.isqrt(n) ** 2 == n]
GROEPEN = ["even", "oneven", "deelbaar door 3", "deelbaar door 5", "een veelvoud van 4", "deelbaar door 10"]
NAMEN = ["Lies", "Tom", "Ann", "Sam", "Noor", "Daan", "Emma", "Wout"]
VERGELIJK = [("groter", "het grootst", "het kleinst"), ("ouder", "het oudst", "het jongst"),
             ("sneller", "het snelst", "het traagst")]


SPIEK_GRAFIEKEN = [
    ("GRAFIEKEN", "accent"),
    ("  Lees eerst de titel en wat één streepje op de as waard is.", ""),
    ("  Staafdiagram: hoe hoger de staaf, hoe meer.", ""),
    ("  Lijndiagram: elk punt is een waarde; zo zie je hoe iets verandert.", ""),
    ("  Tabel: zoek de rij en de kolom; waar ze kruisen, staat het getal.", ""),
    ("  Zelf een staafdiagram: getal : één vakje = zoveel vakjes hoog vanaf de as.", ""),
    ("", ""),
    ("MEDIAAN", "accent"),
    ("  Zet de getallen in volgorde; de mediaan is het middelste getal.", ""),
    ("  3, 5, 8, 9, 12 → mediaan 8", ""),
    ("  Twee middelste? Tel ze op en deel door 2: 3, 5, 9, 12 → (5 + 9) : 2 = 7", ""),
]


@met_beeld(**LES.GRAFIEKEN, regels=LES.grafieken, beeld=LES.beeld_grafieken, kort=zonder_regels(SPIEK_GRAFIEKEN, "3, 5, 8", "Twee middelste"))
class Grafieken(Onderwerp):
    id = "wiskunde.data.grafieken"
    naam = "Tabellen en grafieken"
    spiek_kop = "GRAFIEKEN"
    omschrijving = "staafdiagram, lijndiagram en tabel aflezen; de mediaan"
    denkfouten = {"data_buur": "de waarde van de staaf of het punt ernaast afgelezen",
                  "data_streepje": "een streepje op de as verkeerd geteld",
                  "mediaan_niet_geordend": "het middelste getal genomen zonder eerst te ordenen",
                  "maken_stap": "zelf een staafdiagram: elk vakje als 1 geteld (niet als één streepje van de as)",
                  "maken_boven": "zelf een staafdiagram: de staven van boven naar onder gekleurd"}
    vast = ("soort",)

    def _diagram(self, p, rng, soort):
        rij, stap = _met_stap(STAVEN if soort == "staaf" else LIJNEN, p["stappen"], rng)
        titel, labels, eenheid, _, t_waarde, t_meeste, t_verschil = rij
        n = len(labels)
        vraag = rng.choice(p["vragen"])
        groeit = titel.startswith("Lengte")  # de plant groeit: elke week langer
        if vraag == "samen" and soort == "lijn":  # temperaturen of lengtes tel je niet op
            vraag = "verschil"
        if vraag == "meeste" and groeit:
            vraag = "waarde"
        hoogst = 8 if vraag != "meeste" else 5 if p["label_elke"] == 1 else 4
        while True:
            waarden = [stap * rng.randint(1, hoogst) for _ in range(n)]
            if groeit:
                waarden.sort()
            if waarden.count(max(waarden)) == 1 and len(set(waarden)) > 2:
                break
        m = Diagram(soort, labels, waarden, stap, p["label_elke"], titel)
        i, j = rng.sample(range(n), 2)
        if groeit:  # van week j (vroeger) tot week i (later)
            i, j = max(i, j), min(i, j)
        elif waarden[i] < waarden[j]:
            i, j = j, i
        if vraag == "verschil" and waarden[i] == waarden[j]:
            vraag = "waarde"
        a, b = VOLUIT.get(labels[i], labels[i]), VOLUIT.get(labels[j], labels[j])
        velden = {"a": a, "b": b, "n": i + 1, "n_b": j + 1}
        d = {"soort": soort, "onderwerp": f"{soort}_{vraag}", "vraag": vraag, "waarden": waarden, "labels": labels,
             "i": i, "j": j, "stap": stap}
        sleutel = f"{self.id}:{soort}_{vraag}:{'_'.join(map(str, waarden))}_{i}_{j}"
        if vraag == "meeste":  # het diagram staat boven de opties (zonder titel: zo past alles in het kleinste venster)
            juist = labels[waarden.index(max(waarden))]
            andere = rng.sample([lab for lab in labels if lab != juist], min(3, n - 1))
            opties = [lab for lab in labels if lab in andere or lab == juist]
            d["klad"] = "nee"
            return Vraag(self.id, sleutel, t_meeste, invoer="meerkeuze", data=d,
                         **meerkeuze(opties, juist, boven=[*m.regels(met_titel=False), ""]))
        if vraag == "verschil":
            return Vraag(self.id, sleutel, t_verschil.format(**velden), D(waarden[i] - waarden[j]), eenheid, data=d,
                         model=m)
        if vraag == "samen":
            return Vraag(self.id, sleutel, f"Tel alles op: hoeveel {eenheid} in totaal?", D(sum(waarden)), eenheid, data=d,
                         model=m)
        return Vraag(self.id, sleutel, t_waarde.format(**velden), D(waarden[i]), eenheid, data=d, model=m)

    def _staaf(self, p, rng):
        return self._diagram(p, rng, "staaf")

    def _maken(self, p, rng):
        """W9 (0.54): zelf een staafdiagram maken op het rasterveld. De gegevens staan in de vraag; elk vakje is één
        streepje van de as (stap); het kind kleurt elke staaf van onder naar boven. Alleen labels van 2 tekens (de
        dagen, de teams): die passen onder een kolom."""
        rij, stap = _met_stap([r for r in STAVEN if all(len(x) <= 2 for x in r.labels)], p["stappen"], rng)
        titel, labels, eenheid = rij.titel, rij.labels, rij.eenheid
        while True:
            hoogtes = [rng.randint(1, MAKEN_RIJEN) for _ in labels]
            if len(set(hoogtes)) > 2:
                break
        waarden = [stap * h for h in hoogtes]
        juist = _staven(hoogtes)
        d = {"soort": "maken", "onderwerp": "maken", "waarden": waarden, "labels": labels, "stap": stap, "klad": "nee",
             "start": [MAKEN_RIJEN - 1, 0], "titel": titel}
        gegevens = ", ".join(f"{a} {w}" for a, w in zip(labels, waarden))
        return Vraag(self.id, f"{self.id}:maken:{'_'.join(map(str, waarden))}",
                     f"{titel}: {gegevens}. Kleur de staven. Eén vakje = {met_eenheid(stap, eenheid)}.",
                     raster_tekst(juist), data=d, invoer="raster",
                     model=Rasterveld(MAKEN_RIJEN, len(labels), onder=list(labels)),
                     verwacht_tekst=f"de groene vakjes (rij,kolom: {raster_tekst(juist)})")

    def _lijn(self, p, rng):
        return self._diagram(p, rng, "lijn")

    def _tabel(self, p, rng):
        stap = rng.choice(p["stappen"])
        while True:  # in elke kolom minstens twee verschillende getallen (voor een vraag "hoeveel meer")
            rijen = [[k, *[stap * rng.randint(1, 9) for _ in SPORTEN]] for k in KLASSEN]
            if all(len({rij[c] for rij in rijen}) > 1 for c in range(1, len(SPORTEN) + 1)):
                break
        m = Tabel(["klas", *SPORTEN], rijen)
        vraag = rng.choice([v for v in p["vragen"] if v != "meeste"] or ["waarde"])
        r, k = rng.randrange(len(KLASSEN)), rng.randrange(len(SPORTEN))
        d = {"soort": "tabel", "onderwerp": f"tabel_{vraag}", "vraag": vraag, "rijen": rijen, "r": r, "k": k}
        klas, sport = KLASSEN[r], SPORTEN[k]
        sleutel = f"{self.id}:tabel_{vraag}:{'_'.join(str(c) for rij in rijen for c in rij[1:])}_{r}_{k}"
        if vraag == "samen":
            return Vraag(self.id, sleutel, f"Sportdag. Hoeveel punten haalde klas {klas} samen?",
                         D(sum(rijen[r][1:])), "punten", data=d, model=m)
        if vraag == "verschil":
            r2 = rng.choice([x for x in range(len(KLASSEN)) if rijen[x][k + 1] != rijen[r][k + 1]])
            if rijen[r2][k + 1] > rijen[r][k + 1]:
                r, r2 = r2, r
            d.update(r=r, r2=r2)
            return Vraag(self.id, sleutel + f"_{r2}",
                         f"Sportdag. Hoeveel punten meer haalde {KLASSEN[r]} dan {KLASSEN[r2]} bij {sport}?",
                         D(rijen[r][k + 1] - rijen[r2][k + 1]), "punten", data=d, model=m)
        d["vraag"], d["onderwerp"] = "waarde", "tabel_waarde"
        return Vraag(self.id, sleutel, f"Sportdag. Hoeveel punten haalde klas {klas} bij {sport}?",
                     D(rijen[r][k + 1]), "punten", data=d, model=m)

    def _mediaan(self, p, rng):
        n = rng.choice(p["mediaan_aantal"])
        getallen = [rng.randint(2, 20) for _ in range(n)]
        while getallen == sorted(getallen):
            rng.shuffle(getallen)
        geordend = sorted(getallen)
        mediaan = D(geordend[n // 2]) if n % 2 else (D(geordend[n // 2 - 1]) + D(geordend[n // 2])) / 2
        zin = rng.choice(MEDIAAN).format(n=n)
        d = {"soort": "mediaan", "onderwerp": "mediaan", "getallen": getallen}
        return Vraag(self.id, f"{self.id}:mediaan:{'_'.join(map(str, getallen))}",
                     f"{zin}: {', '.join(map(str, getallen))}. Wat is de mediaan?", mediaan, data=d)

    def diagnose(self, v, gegeven):
        if gegeven is None or gegeven == v.antwoord:
            return None
        d, s = v.data, v.data["soort"]
        if s == "maken":
            hoogtes = [w // d["stap"] for w in d["waarden"]]
            if d["stap"] > 1 and gegeven == raster_tekst(_staven([min(w, MAKEN_RIJEN) for w in d["waarden"]])):
                return "maken_stap", f"Eén vakje is {d['stap']}: deel elk getal door {d['stap']} om te weten hoe hoog."
            if gegeven == raster_tekst({(MAKEN_RIJEN - 1 - r, k) for r, k in _staven(hoogtes)}):
                return "maken_boven", "Een staaf begint onderaan (bij 0) en gaat naar boven."
            return None
        if s == "mediaan":
            g = d["getallen"]
            if len(g) % 2 and gegeven == D(g[len(g) // 2]):
                return "mediaan_niet_geordend", "Je nam het middelste getal, maar zet de getallen eerst in volgorde."
            return None
        if s in ("staaf", "lijn") and d["vraag"] == "waarde":
            i, w = d["i"], d["waarden"]
            if any(0 <= x < len(w) and gegeven == D(w[x]) for x in (i - 1, i + 1)):
                return "data_buur", "Dat is de waarde ernaast. Volg met je vinger recht naar boven vanaf het label."
            if gegeven in (v.antwoord - d["stap"], v.antwoord + d["stap"]):
                return "data_streepje", f"Eén streepje is {d['stap']}. Tel de streepjes nog eens vanaf 0."
        return None

    def uitleg(self, v):
        d, s = v.data, v.data["soort"]
        if s == "maken":
            st = d["stap"]
            if st == 1:
                return ["Groen = de staven: elke staaf is zo hoog als het getal, van onder naar boven."]
            voorbeeld = f"{d['labels'][0]} {d['waarden'][0]} : {st} = {telt(d['waarden'][0] // st, 'vakje', 'vakjes')} hoog"
            return [f"Eén vakje = {st}: deel elk getal door {st}. Bijvoorbeeld {voorbeeld}."]
        if s == "mediaan":
            g = sorted(d["getallen"])
            if len(g) % 2:
                return [f"In volgorde: {', '.join(map(str, g))}. Het middelste getal is {v.verwacht}."]
            a, b = g[len(g) // 2 - 1], g[len(g) // 2]
            return [f"In volgorde: {', '.join(map(str, g))}.", f"Er zijn 2 middelste: ({a} + {b}) : 2 = {v.verwacht}."]
        if s == "tabel":
            if d["vraag"] == "samen":
                rij = d["rijen"][d["r"]][1:]
                return [f"Tel de rij van {KLASSEN[d['r']]} op: {' + '.join(map(str, rij))} = {v.verwacht}."]
            return [f"Zoek de rij van de klas en de kolom van de sport: waar ze kruisen staat het antwoord ({v.verwacht})."]
        w, lab = d["waarden"], d["labels"]
        rij = ", ".join(f"{a} {b}" for a, b in zip(lab, w))
        if d["vraag"] == "meeste":
            return [f"De hoogste {'staaf' if s == 'staaf' else 'punt'} staat bij {v.antwoord}.", f"Afgelezen: {rij}."]
        if d["vraag"] == "verschil":
            return [f"{w[d['i']]} − {w[d['j']]} = {v.verwacht}.", f"Afgelezen: {rij}."]
        if d["vraag"] == "samen":
            return [f"{' + '.join(map(str, w))} = {v.verwacht}."]
        return [f"Bij {lab[d['i']]} staat de {'staaf' if s == 'staaf' else 'punt'} op {w[d['i']]}.",
                f"Eén streepje op de as = {d['stap']}."]

    def tip(self, v):
        s = v.data["soort"]
        if s == "mediaan":
            return "De mediaan: zet de getallen in volgorde van klein naar groot en neem het middelste."
        if s == "tabel":
            return "Zoek eerst de juiste rij, dan de juiste kolom. Waar ze kruisen, staat het getal."
        if s == "maken":
            return (f"Hoeveel vakjes hoog? Deel elk getal door {v.data['stap']}. Kleur dan van onderaan naar boven."
                    if v.data["stap"] > 1 else "Elke staaf is zo hoog als het getal: kleur van onderaan naar boven.")
        return f"Kijk eerst hoeveel één streepje op de as waard is (hier {v.data['stap']})."

    def spiekbrief(self):
        return SPIEK_GRAFIEKEN

    def kop_op_spiekbrief(self, v):
        return "MEDIAAN" if v.data.get("soort") == "mediaan" else self.spiek_kop


def _staven(hoogtes):
    """De vakjes van een staafdiagram op het rasterveld: elke staaf van onderaan zo hoog als zijn getal."""
    return {(MAKEN_RIJEN - 1 - r, k) for k, h in enumerate(hoogtes) for r in range(h)}


def _zak(aantallen):
    """{"rode": 3, "blauwe": 2} → "3 rode, 2 blauwe knikkers"."""
    delen = [f"{n} {k}" for k, n in aantallen.items() if n]
    tekst = delen[0] if len(delen) == 1 else ", ".join(delen[:-1]) + " en " + delen[-1]
    laatste = [n for n in aantallen.values() if n][-1]
    return tekst + (" knikker" if laatste == 1 else " knikkers")


def _zit(aantallen):
    """"In een zak zit 1 groene knikker", maar "zitten 2 rode knikkers"."""
    return "zit" if sum(aantallen.values()) == 1 else "zitten"


TREKKEN = 20  # de kans-simulatie (W9, 0.54): zo vaak trekt de computer een knikker (en legt ze terug)


def turven(n):
    """n als turven: groepjes van vijf (vier streepjes en een schuine), bv. 12 → "||||╱ ||||╱ ||"."""
    return " ".join(["||||╱"] * (n // 5) + (["|" * (n % 5)] if n % 5 else [])) or "-"


def _vijf(r):
    """Een zak met r rode en 5 − r blauwe knikkers, als tekst."""
    return f"{r} rode en {5 - r} blauwe"


SPIEK_KANS = [
    ("KANS", "accent"),
    ("  zeker: het gebeurt altijd · onmogelijk: het kan niet gebeuren", ""),
    ("  mogelijk: het kan gebeuren, maar niet altijd", ""),
    ("  De grootste kans: de kleur waarvan er het meest in de zak zitten.", ""),
    ("", ""),
    ("DE KANS ALS BREUK", "accent"),
    ("  De kans = wat je wil / alle mogelijkheden", ""),
    ("  3 rode en 2 blauwe knikkers: de kans op rood = 3/5", ""),
    ("  Een dobbelsteen: de kans op een 6 = 1/6", ""),
    ("", ""),
    ("EEN EXPERIMENT", "accent"),
    ("  Hoe vaker je trekt, hoe dichter je bij de kans komt.", ""),
    ("  3 rode van 5 → bij 20 keer trekken ongeveer 12 keer rood.", ""),
]


@met_beeld(**LES.KANS, regels=LES.kans, beeld=beeld_van, kort=zonder_regels(SPIEK_KANS, "3 rode", "Een dobbelsteen"))
class Kans(Onderwerp):
    id = "wiskunde.data.kans"
    naam = "Kans"
    spiek_kop = "KANS"
    omschrijving = "zeker, mogelijk of onmogelijk; de kans als breuk"
    denkfouten = {"kans_deel_deel": "de gunstige gedeeld door de andere in plaats van door alle",
                  "kans_omgekeerd": "de kans op het andere genomen",
                  "kans_experiment_omgekeerd": "bij een experiment de kleuren omgedraaid"}
    vast = ("soort",)

    def kop_op_spiekbrief(self, v):
        return {"breuk": "DE KANS ALS BREUK", "experiment": "EEN EXPERIMENT"}.get(v.data["soort"], self.spiek_kop)

    def regels_bij(self, v):
        return ("De grootste kans",) if v.data["soort"] == "vergelijk" else ("zeker", "mogelijk") if v.data["soort"] == "zeker" else ()

    def _zakje(self, rng, kleuren, mx):
        gekozen = rng.sample(KLEUREN, kleuren)
        return {k: rng.randint(1, mx) for k in KLEUREN if k in gekozen}

    def _zeker(self, p, rng):
        zak = self._zakje(rng, rng.choice([1, 2, 2, 3]), p["max_knikkers"])
        kleur = rng.choice(KLEUREN)
        juist = ONMOGELIJK if kleur not in zak else ZEKER if len(zak) == 1 else MOGELIJK
        d = {"soort": "zeker", "onderwerp": "zeker", "klad": "nee", "zak": zak, "kleur": kleur}
        return Vraag(self.id, f"{self.id}:zeker:{'_'.join(f'{k}{n}' for k, n in zak.items())}_{kleur}",
                     f"In een zak {_zit(zak)} {_zak(zak)}. Je neemt er blind één. Een {kleur} knikker is …",
                     invoer="meerkeuze", data=d, **meerkeuze([ZEKER, MOGELIJK, ONMOGELIJK], juist))

    def _vergelijk(self, p, rng):
        zak = self._zakje(rng, rng.choice([2, 3]), p["max_knikkers"])
        hoogste = max(zak.values())
        top = [k for k, n in zak.items() if n == hoogste]
        juist = top[0] if len(top) == 1 else EVEN_VEEL
        opties = [f"een {k}" for k in zak] + [EVEN_VEEL]
        juist = f"een {juist}" if juist != EVEN_VEEL else juist
        d = {"soort": "vergelijk", "onderwerp": "vergelijk", "klad": "nee", "zak": zak}
        return Vraag(self.id, f"{self.id}:vergelijk:{'_'.join(f'{k}{n}' for k, n in zak.items())}",
                     f"In een zak {_zit(zak)} {_zak(zak)}. Je neemt er blind één. Wat heeft de grootste kans?",
                     invoer="meerkeuze", data=d, **meerkeuze(opties, juist))

    def _breuk(self, p, rng):
        if p.get("dobbelsteen") and rng.random() < 0.4:
            wat, gunstig = rng.choice(DOBBELSTEEN)
            d = {"soort": "breuk", "onderwerp": "breuk_dobbelsteen", "gunstig": gunstig, "alle": 6}
            return Vraag(self.id, f"{self.id}:breuk:dobbelsteen_{wat.replace(' ', '_')}",
                         f"Je gooit met een dobbelsteen (1 tot 6). Hoe groot is de kans op {wat}?",
                         Fraction(gunstig, 6), data=d, invoer="breuk", verwacht_tekst=f"{gunstig}/6")
        zak = self._zakje(rng, rng.choice([2, 3]), p["max_knikkers"])
        kleur = rng.choice(list(zak))
        alle = sum(zak.values())
        d = {"soort": "breuk", "onderwerp": "breuk_zak", "gunstig": zak[kleur], "alle": alle, "zak": zak,
             "kleur": kleur}
        return Vraag(self.id, f"{self.id}:breuk:{'_'.join(f'{k}{n}' for k, n in zak.items())}_{kleur}",
                     f"In een zak {_zit(zak)} {_zak(zak)}. Hoe groot is de kans op een {kleur} knikker?",
                     Fraction(zak[kleur], alle), data=d, invoer="breuk", verwacht_tekst=f"{zak[kleur]}/{alle}")

    def _experiment(self, p, rng):
        """W9 (0.54): de kans-simulatie als beeld. De computer trekt 20 keer een knikker uit een zak van 5 (en legt
        ze terug); de uitkomsten staan als turven boven de vraag. Welke zak was het het waarschijnlijkst?"""
        for _ in range(500):
            kandidaten = sorted(rng.sample([1, 2, 3, 4], 3))
            r = rng.choice(kandidaten)
            rood = sum(rng.random() < r / 5 for _ in range(TREKKEN))
            kans = {c: (c / 5) ** rood * (1 - c / 5) ** (TREKKEN - rood) for c in kandidaten}
            beste = max(kans, key=kans.get)
            tweede = max(w for c, w in kans.items() if c != beste)
            if beste == r and kans[r] > 3 * tweede:  # duidelijk genoeg: de echte zak is ook de waarschijnlijkste
                break
        r = beste  # (nooit nodig in de praktijk) het antwoord is altijd de waarschijnlijkste zak
        opties = [_vijf(c) for c in kandidaten]
        boven = [f"De computer trok {TREKKEN} keer (telkens terugleggen):",
                 f"  rode    {turven(rood)}", f"  blauwe  {turven(TREKKEN - rood)}", ""]
        d = {"soort": "experiment", "onderwerp": "experiment", "klad": "nee", "rood": rood, "r": r,
             "kandidaten": kandidaten}
        return Vraag(self.id, f"{self.id}:experiment:{'_'.join(map(str, kandidaten))}_{rood}",
                     "In een zak zitten 5 knikkers. Welke zak was het het waarschijnlijkst? Tel de turven.",
                     invoer="meerkeuze", data=d, **meerkeuze(opties, _vijf(r), boven=boven))

    def diagnose(self, v, gegeven):
        if v.data["soort"] == "experiment" and gegeven is not None and gegeven != v.antwoord:
            r = v.data["r"]
            if 5 - r != r and 5 - r in v.data["kandidaten"] and gegeven == _vijf(5 - r):
                return "kans_experiment_omgekeerd", "Kijk welke kleur het vaakst kwam: daar zitten er de meeste van."
            return None
        if gegeven is None or gegeven == v.antwoord or v.data["soort"] != "breuk":
            return None
        g, a = v.data["gunstig"], v.data["alle"]
        if g < a and gegeven == Fraction(g, a - g):
            return "kans_deel_deel", f"Deel door alle mogelijkheden ({a}), niet door de andere ({a - g})."
        if gegeven == 1 - v.antwoord:
            return "kans_omgekeerd", "Dat is de kans dat het níét gebeurt. Tel wat je wél wil."
        return None

    def uitleg(self, v):
        d, s = v.data, v.data["soort"]
        if s == "zeker":
            if v.antwoord == ONMOGELIJK:
                return [f"Er zit geen {d['kleur']} knikker in de zak: onmogelijk."]
            if v.antwoord == ZEKER:
                return [f"Alle knikkers zijn {d['kleur'][:-1]}: zeker."]
            return ["Er zitten ook andere kleuren in de zak: het kan, maar het moet niet. Mogelijk."]
        if s == "vergelijk":
            if v.antwoord == EVEN_VEEL:
                return ["Van de meeste kleuren zitten er evenveel in de zak: evenveel kans."]
            return [f"Van die kleur zitten er de meeste in de zak: {v.antwoord} knikker heeft de grootste kans."]
        if s == "experiment":
            return [f"Rood kwam {d['rood']} van de {TREKKEN} keer. Met {d['r']} rode van de 5 verwacht je ongeveer "
                    f"{TREKKEN * d['r'] // 5} keer rood: dat ligt het dichtst bij."]
        return [f"{d['gunstig']} van de {d['alle']} mogelijkheden zijn goed: de kans is {d['gunstig']}/{d['alle']}."]

    def tip(self, v):
        s = v.data["soort"]
        if s == "zeker":
            return "Zeker = het gebeurt altijd. Onmogelijk = het kan niet. Mogelijk = het kan, maar niet altijd."
        if s == "vergelijk":
            return "Van welke kleur zitten er de meeste in de zak?"
        if s == "experiment":
            return "Tel de turven (||||╱ = 5). Kwam rood ongeveer 1, 2, 3 of 4 keer op 5? Zo is de zak ongeveer."
        return "Tel hoeveel mogelijkheden je wil (boven de streep) en hoeveel er in totaal zijn (onder de streep)."

    def spiekbrief(self):
        return SPIEK_KANS


def _venn_vak(n, a, b):
    in_a, in_b = KENMERKEN[a](n), KENMERKEN[b](n)
    return VAKKEN[0] if in_a and not in_b else VAKKEN[1] if in_b and not in_a else VAKKEN[2] if in_a else VAKKEN[3]


SPIEK_LOGICA = [
    ("SORTEREN", "accent"),
    ("  Venndiagram: in A en in B = het midden waar ze overlappen", ""),
    ("  past het bij geen van beide: buiten de cirkels", ""),
    ("  even: 2, 4, 6 ... · oneven: 1, 3, 5 ... · veelvoud van 4: 4, 8, 12 ...", ""),
    ("", ""),
    ("REDENEREN", "accent"),
    ("  Zet de namen op een rij: Lies > Tom en Tom > Ann, dus Lies > Ann.", ""),
]


@met_beeld(**LES.LOGICA, regels=lambda v, _p: LES.logica(v, KENMERKEN), beeld=beeld_van, kort=zonder_regels(SPIEK_LOGICA, "Zet de namen") + [("  Zet de namen op een rij, van meest naar minst.", "")])
class Logica(Onderwerp):
    id = "wiskunde.data.logica"
    naam = "Sorteren en logica"
    spiek_kop = "SORTEREN"
    omschrijving = "Venndiagram, welk getal hoort er niet bij, redeneren"
    denkfouten = {"venn_een_kenmerk": "maar naar één kenmerk gekeken"}

    def kop_op_spiekbrief(self, v):
        return "REDENEREN" if v.data["soort"] == "redeneren" else self.spiek_kop

    def regels_bij(self, v):
        return ("even:",) if v.data["soort"] == "buitenbeentje" else ()
    vast = ("soort",)

    def _venn(self, p, rng):
        while True:
            a, b = rng.sample(sorted(KENMERKEN), 2)
            if frozenset({a, b}) not in NIET_SAMEN:
                break
        vak = rng.choice(VAKKEN)  # eerst het vak, dan een getal dat er past: elk vak komt even vaak
        kan = [n for n in range(1, p["max"] + 1) if _venn_vak(n, a, b) == vak]
        n = rng.choice(kan) if kan else rng.randint(1, p["max"])
        d = {"soort": "venn", "onderwerp": "venn", "klad": "nee", "a": a, "b": b, "n": n}
        boven = [*VENN, f" A = {a} · B = {b}", ""]
        return Vraag(self.id, f"{self.id}:venn:{a.replace(' ', '_')}-{b.replace(' ', '_')}-{n}",
                     f"Waar hoort het getal {n} in het Venndiagram?", invoer="meerkeuze", data=d,
                     **meerkeuze(VAKKEN, _venn_vak(n, a, b), boven=boven))

    @staticmethod
    def _alleen(kenmerk, getallen):
        """Het getal dat door dit kenmerk alleen staat (3 wel en 1 niet, of omgekeerd), of None."""
        wel = [n for n in getallen if kenmerk(n)]
        niet = [n for n in getallen if n not in wel]
        return wel[0] if len(wel) == 1 else niet[0] if len(niet) == 1 else None

    def _buitenbeentje(self, p, rng):
        while True:
            groep = rng.choice(GROEPEN)
            ja = [n for n in range(2, p["max"] + 1) if KENMERKEN[groep](n)]
            nee = [n for n in range(2, p["max"] + 1) if not KENMERKEN[groep](n)]
            getallen = rng.sample(ja, 3) + [rng.choice(nee)]
            ander = getallen[3]
            if all(self._alleen(k, getallen) in (None, ander) for k in OOK_TE_ZIEN):
                break
        opties = sorted(map(str, getallen), key=int)
        d = {"soort": "buitenbeentje", "onderwerp": "buitenbeentje", "klad": "nee", "groep": groep}
        return Vraag(self.id, f"{self.id}:buitenbeentje:{'_'.join(opties)}", "Welk getal hoort er niet bij?",
                     invoer="meerkeuze", data=d, **meerkeuze(opties, str(ander)))

    def _redeneren(self, p, rng):
        n = p["personen"]
        namen = rng.sample(NAMEN, n)  # van groot naar klein
        meer, grootst, kleinst = rng.choice(VERGELIJK)
        zinnen = [f"{namen[i]} is {meer} dan {namen[i + 1]}." for i in range(n - 1)]
        rng.shuffle(zinnen)
        vraag_grootst = rng.random() < 0.5
        juist = namen[0] if vraag_grootst else namen[-1]
        d = {"soort": "redeneren", "onderwerp": "redeneren", "klad": "nee", "namen": namen, "meer": meer}
        wie = grootst if vraag_grootst else kleinst
        return Vraag(self.id, f"{self.id}:redeneren:{'_'.join(namen)}_{meer}_{int(vraag_grootst)}",
                     f"Lees de zinnen. Wie is {wie}?", invoer="meerkeuze", data=d,
                     **meerkeuze(sorted(namen)[:4] if juist in sorted(namen)[:4] else
                                 sorted([juist, *[x for x in sorted(namen) if x != juist][:3]]), juist,
                                 boven=[*(f"  {z}" for z in zinnen), ""]))

    def diagnose(self, v, gegeven):
        d = v.data
        if d["soort"] == "venn" and gegeven != v.antwoord and v.antwoord == VAKKEN[2] and gegeven in VAKKEN[:2]:
            return "venn_een_kenmerk", f"{d['n']} is {d['a']} én {d['b']}: dan hoort het in het midden."
        return None

    def uitleg(self, v):
        d, s = v.data, v.data["soort"]
        if s == "venn":
            a = "wel" if KENMERKEN[d["a"]](d["n"]) else "niet"
            b = "wel" if KENMERKEN[d["b"]](d["n"]) else "niet"
            return [f"{d['n']} is {a} {d['a']} en {b} {d['b']}: {v.antwoord}."]
        if s == "buitenbeentje":
            return [f"De andere getallen zijn {d['groep']}; {v.antwoord} niet."]
        return [f"Van groot naar klein ({d['meer']}): {' > '.join(d['namen'])}."]

    def tip(self, v):
        s = v.data["soort"]
        if s == "venn":
            return "Kijk naar elk kenmerk apart: past het getal bij A? Past het bij B? Bij allebei: het midden."
        if s == "buitenbeentje":
            return "Zoek wat 3 getallen gemeen hebben: even, oneven, een veelvoud van ...?"
        return "Zet de namen op een rij, van groot naar klein, zin per zin."

    def spiekbrief(self):
        return SPIEK_LOGICA


GRAFIEKEN = Grafieken()
KANS = Kans()
LOGICA = Logica()
