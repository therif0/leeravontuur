"""Meten in het echt (W5, 0.50): een verticale schaal aflezen (bouwsteen B6: thermometer, maatbeker, weegschaal),
referentiematen (hoe zwaar is een appel?), de juiste eenheid kiezen en bruto, netto en tarra.

Geen eigen menu-item: de vragen komen tussen de vragen van Meten › Maten gemengd (MatenMetEcht hieronder). De
antwoorden staan onder de eigen vaardigheid `wiskunde.meten.echt`, zodat herhalen en Gemengd ze gewoon kennen.
"""

from decimal import Decimal

from ..getal import fmt, lees_getal
from ..klad import oplossing_van
from ..modellen import Meetschaal, meerkeuze
from ..onderwerp import Onderwerp, Vraag
from . import eenheden as E

D = Decimal

SOORTEN = ("aflezen", "referentie", "eenheid_kiezen", "bruto_netto")
KEUZE = ("referentie", "eenheid_kiezen")

# de schalen per toestel: (van, tot, stap, getal bij elke, eenheid, wat nodig is: "" / "negatief" / "komma");
# hoogstens 9 streepjes, zodat de schaal in het vak Vraag past
SCHALEN = {
    "thermometer": [(0, 40, 5, 10, "°C", ""), (10, 26, 2, 10, "°C", ""), (-10, 30, 5, 10, "°C", "negatief"),
                    (-8, 8, 2, 4, "°C", "negatief")],
    "maatbeker": [(0, 400, 50, 100, "ml", ""), (0, 800, 100, 200, "ml", ""), (0, 2, "0.25", 1, "l", "komma")],
    "weegschaal": [(0, 800, 100, 200, "g", ""), (0, 2000, 250, 500, "g", ""), (0, 4, "0.5", 1, "kg", "komma")],
}
AFLEZEN = {"thermometer": "Hoeveel graden wijst de thermometer aan?",
           "maatbeker": "Hoeveel water zit er in de maatbeker?",
           "weegschaal": "Hoeveel weegt het pakje op de weegschaal?"}

# referentiematen: (vraag, juist, 3 foute opties)
REFERENTIES = [
    ("Hoe zwaar is een appel ongeveer?", "200 g", ("2 g", "2 kg", "20 kg")),
    ("Hoe zwaar is een pak suiker?", "1 kg", ("10 g", "10 kg", "100 kg")),
    ("Hoeveel water past er in een emmer?", "10 l", ("10 ml", "1 dl", "100 l")),
    ("Hoeveel siroop gaat er in een koffielepel?", "5 ml", ("5 l", "5 dl", "50 cl")),
    ("Hoe hoog is een deur?", "2 m", ("2 dm", "20 cm", "20 m")),
    ("Hoe lang is een nieuw potlood?", "18 cm", ("18 mm", "18 dm", "18 m")),
    ("Hoe zwaar is een volwassen man ongeveer?", "80 kg", ("8 kg", "800 g", "800 kg")),
    ("Hoe lang is een voetbalveld?", "100 m", ("100 cm", "10 m", "10 km")),
    ("Hoe warm is het buiten op een hete zomerdag?", "30 °C", ("3 °C", "80 °C", "300 °C")),
    ("Hoeveel drank zit er in een blikje frisdrank?", "33 cl", ("33 ml", "33 l", "3 l")),
    ("Hoe dik is een euromunt?", "2 mm", ("2 cm", "2 dm", "20 cm")),
    ("Hoe zwaar is een blad papier?", "5 g", ("5 kg", "500 g", "50 kg")),
    ("Hoe warm is het water van een warm bad?", "37 °C", ("7 °C", "90 °C", "370 °C")),
    ("Hoe ver wandel je ongeveer in een uur?", "5 km", ("5 m", "50 m", "50 km")),
]

# de eenheid kiezen: (wat je meet, juist, de opties)
LENGTES, MASSAS, INHOUDEN = ("km", "m", "cm", "mm"), ("kg", "g", "km", "l"), ("l", "ml", "m", "kg")
EENHEID_KIEZEN = [
    ("de afstand van Brussel naar Gent", "km", LENGTES),
    ("de lengte van je schrift", "cm", LENGTES),
    ("de lengte van een zwembad", "m", LENGTES),
    ("de lengte van een mier", "mm", LENGTES),
    ("het gewicht van een zak aardappelen", "kg", MASSAS),
    ("het gewicht van een brief", "g", MASSAS),
    ("hoeveel water er in een emmer gaat", "l", INHOUDEN),
    ("een lepel hoestsiroop", "ml", INHOUDEN),
]

# bruto, netto en tarra: (wat, eenheid, netto's, tarra's)
VERPAKT = [("een doos koekjes", "g", [250, 300, 400, 500], [20, 25, 40, 50]),
           ("een pot choco", "g", [400, 600, 750], [150, 200, 250]),
           ("een zak aardappelen", "kg", [5, 10, 25], ["0.1", "0.2", "0.5"]),
           ("een fles water", "g", [500, 1000, 1500], [30, 40, 50])]
GEVRAAGD = {"netto": "Hoeveel weegt de inhoud (netto)?", "bruto": "Hoeveel weegt alles samen (bruto)?",
            "tarra": "Hoeveel weegt de verpakking (tarra)?"}

SPIEKBRIEF = [
    ("METEN IN HET ECHT", "accent"),
    ("  Aflezen: kijk eerst hoeveel één streepje waard is.", ""),
    ("  Van 0 tot 100 in 4 stapjes: één streepje = 100 : 4 = 25.", ""),
    ("  Onder 0 °C: de getallen worden naar onder groter (−5 is kouder dan −2).", ""),
    ("", ""),
    ("WEETJES OM TE SCHATTEN", "accent"),
    ("  een appel ± 200 g      een pak suiker 1 kg", ""),
    ("  een deur ± 2 m         een emmer ± 10 l", ""),
    ("  een koffielepel 5 ml   een blikje 33 cl", ""),
    ("", ""),
    ("BRUTO, NETTO EN TARRA", "accent"),
    ("  bruto = alles samen    netto = de inhoud", ""),
    ("  tarra = de verpakking", ""),
    ("  bruto = netto + tarra       netto = bruto − tarra", ""),
]


def _hoeveelheid(x, eenheid):
    return f"{fmt(x)} {eenheid}"


class MetenEcht(Onderwerp):
    id = "wiskunde.meten.echt"
    naam = "Meten in het echt"
    spiek_kop = "METEN IN HET ECHT"
    omschrijving = "aflezen, schatten, de eenheid kiezen, bruto en netto"
    denkfouten = {"echt_streepje": "de streepjes geteld in plaats van te kijken hoeveel één streepje waard is",
                  "echt_min": "onder nul afgelezen alsof het boven nul is",
                  "echt_bruto": "bruto, netto en tarra verwisseld"}
    klad = "ja"
    vast = ("soort",)

    def onderwerp_van_sleutel(self, sleutel):
        delen = sleutel.split(":")
        return delen[1] if len(delen) >= 3 and delen[0] == self.id else None

    def maak_met(self, p, rng, data=None):
        soort = data["soort"] if data and data.get("soort") in p["soorten"] else rng.choice(p["soorten"])
        return getattr(self, "_" + soort)(p, rng)

    # ---- de vragen ---------------------------------------------------------------------------------------------
    def _aflezen(self, p, rng):
        toestel = rng.choice(p["toestellen"])
        kan = [s for s in SCHALEN[toestel] if s[5] == "" or p.get(s[5])]
        van, tot, stap, label, eenheid, _ = rng.choice(kan)
        m = Meetschaal(toestel, D(van), D(tot), D(stap), D(label), None, eenheid)
        streepjes = [w for w in m.streepjes() if w != 0 and w != m.van]
        zonder = [w for w in streepjes if not m.heeft_label(w)]
        m.waarde = rng.choice(zonder if zonder and rng.random() < 0.75 else streepjes)
        d = {"soort": "aflezen", "onderwerp": f"aflezen_{toestel}", "klad": "nee", "toestel": toestel,
             "stap": str(m.stap), "label": str(m.label_elke)}
        return Vraag(self.id, f"{self.id}:aflezen:{toestel}:{fmt(m.van)}_{fmt(m.tot)}_{fmt(m.waarde)}",
                     AFLEZEN[toestel], m.waarde, eenheid=eenheid, data=d, model=m)

    def _referentie(self, p, rng):
        vraag, juist, fout = rng.choice(REFERENTIES)
        d = {"soort": "referentie", "onderwerp": "referentie", "klad": "nee"}
        return Vraag(self.id, f"{self.id}:referentie:{REFERENTIES.index((vraag, juist, fout))}", vraag,
                     invoer="meerkeuze", data=d, **meerkeuze([juist, *fout], juist, rng))

    def _eenheid_kiezen(self, p, rng):
        wat, juist, opties = rng.choice(EENHEID_KIEZEN)
        d = {"soort": "eenheid_kiezen", "onderwerp": "eenheid_kiezen", "klad": "nee", "wat": wat}
        return Vraag(self.id, f"{self.id}:eenheid_kiezen:{juist}_{wat.split()[-1]}",
                     f"Welke eenheid gebruik je voor {wat}?", invoer="meerkeuze", data=d,
                     **meerkeuze(list(opties), juist, rng))

    def _bruto_netto(self, p, rng):
        wat, eenheid, netto_s, tarra_s = rng.choice(VERPAKT)
        netto, tarra = D(rng.choice(netto_s)), D(str(rng.choice(tarra_s)))
        bruto = netto + tarra
        gevraagd = rng.choice(list(GEVRAAGD))
        bekend = {"netto": f"Bruto weegt {wat} {_hoeveelheid(bruto, eenheid)}. De verpakking weegt "
                           f"{_hoeveelheid(tarra, eenheid)}.",
                  "bruto": f"Netto weegt {wat} {_hoeveelheid(netto, eenheid)}. De verpakking weegt "
                           f"{_hoeveelheid(tarra, eenheid)}.",
                  "tarra": f"Bruto weegt {wat} {_hoeveelheid(bruto, eenheid)}. Netto staat er "
                           f"{_hoeveelheid(netto, eenheid)} op."}[gevraagd]
        d = {"soort": "bruto_netto", "onderwerp": f"bruto_netto_{gevraagd}", "gevraagd": gevraagd,
             "bruto": str(bruto), "netto": str(netto), "tarra": str(tarra)}
        antwoord = {"netto": netto, "bruto": bruto, "tarra": tarra}[gevraagd]
        return Vraag(self.id, f"{self.id}:bruto_netto:{gevraagd}_{fmt(bruto)}_{fmt(tarra)}{eenheid}",
                     f"{bekend} {GEVRAAGD[gevraagd]}", antwoord, eenheid=eenheid, data=d)

    # ---- nakijken en uitleg -------------------------------------------------------------------------------------
    def diagnose(self, v, getal):
        if getal is None or getal == v.antwoord:
            return None
        d, s = v.data, v.data["soort"]
        if s == "aflezen":
            m = v.model
            if getal == -v.antwoord and v.antwoord < 0:
                return "echt_min", "Onder 0 tel je naar onder: het is min (−), kouder dan 0 °C."
            basis = max((w for w in m.streepjes() if m.heeft_label(w) and w <= v.antwoord), default=m.van)
            if v.antwoord > 0 and m.stap != 1 and getal == basis + (v.antwoord - basis) / m.stap:
                return "echt_streepje", f"Eén streepje is hier {fmt(m.stap)} waard, niet 1."
            return None
        if s == "bruto_netto":
            bruto, netto, tarra = D(d["bruto"]), D(d["netto"]), D(d["tarra"])
            fout = {"netto": bruto + tarra, "bruto": netto - tarra, "tarra": bruto + netto}[d["gevraagd"]]
            if getal == fout or (d["gevraagd"] != "bruto" and getal == bruto):
                return "echt_bruto", "Bruto = alles samen, netto = de inhoud, tarra = de verpakking."
        return None

    def uitleg(self, v):
        d, s = v.data, v.data["soort"]
        if s == "aflezen":
            m = v.model
            per = m.label_elke / m.stap
            return [f"Tussen twee getallen ({fmt(m.label_elke)} verschil) staan {fmt(per)} stapjes: één streepje = "
                    f"{fmt(m.label_elke)} : {fmt(per)} = {fmt(m.stap)} {m.eenheid}.",
                    f"Het toestel wijst {_hoeveelheid(v.antwoord, m.eenheid)} aan."]
        if s == "referentie":
            return [f"Het juiste antwoord is {v.antwoord}.",
                    "Vergelijk met iets dat je kent: een pak suiker is 1 kg, een deur ongeveer 2 m."]
        if s == "eenheid_kiezen":
            return [f"Voor {d['wat']} gebruik je {v.antwoord}: dan krijg je een handig getal (niet te groot, niet te "
                    "klein)."]
        e = v.eenheid
        bruto, netto, tarra = (_hoeveelheid(D(d[k]), e) for k in ("bruto", "netto", "tarra"))
        return [{"netto": f"Netto = bruto − tarra = {bruto} − {tarra} = {netto}.",
                 "bruto": f"Bruto = netto + tarra = {netto} + {tarra} = {bruto}.",
                 "tarra": f"Tarra = bruto − netto = {bruto} − {netto} = {tarra}."}[d["gevraagd"]]]

    def oplossing(self, v):
        d = v.data
        if d["soort"] != "bruto_netto":
            return None
        b, n, t = (fmt(D(d[k])) for k in ("bruto", "netto", "tarra"))
        return oplossing_van({"netto": f"{b} − {t} = {n}", "bruto": f"{n} + {t} = {b}",
                              "tarra": f"{b} − {n} = {t}"}[d["gevraagd"]])

    def tip(self, v):
        s = v.data["soort"]
        if s == "aflezen":
            return "Hoeveel streepjes staan er tussen twee getallen? Zo weet je hoeveel één streepje waard is."
        if s == "referentie":
            return "Vergelijk met iets dat je kent: een pak suiker = 1 kg, een deur ± 2 m, een emmer ± 10 l."
        if s == "eenheid_kiezen":
            return "Kies de eenheid waarmee je een handig getal krijgt: niet te groot en niet te klein."
        return "Bruto = alles samen (inhoud + verpakking). Netto = alleen de inhoud. Tarra = alleen de verpakking."

    def spiekbrief(self):
        return SPIEKBRIEF

    def kop_op_spiekbrief(self, v):
        return {"referentie": "WEETJES OM TE SCHATTEN", "eenheid_kiezen": "WEETJES OM TE SCHATTEN",
                "bruto_netto": "BRUTO, NETTO EN TARRA"}.get(v.data.get("soort"), self.spiek_kop)


ECHT = MetenEcht()


class MatenMetEcht(E.Maten):
    """Maten gemengd: de eenheden omzetten, en af en toe (1 op 4) een vraag van Meten in het echt. Elke methode
    met een vraag gaat naar het onderwerp van die vraag; de antwoorden komen onder hun eigen vaardigheid."""
    KANS = 0.25

    def __init__(self, eenheden=None, rng=None):
        super().__init__(eenheden)
        import random
        self.rng = rng or random

    @staticmethod
    def is_echt(v):
        return getattr(v, "vaardigheid", None) == ECHT.id

    def vaardigheid_van(self, v):
        return ECHT.id if self.is_echt(v) else self.id

    def maak(self, leerjaar, vermijd=(), gewichten=None):
        if ECHT.aangeboden(leerjaar) and self.rng.random() < self.KANS:
            return ECHT.maak(leerjaar, vermijd, rng=self.rng)
        return super().maak(leerjaar, vermijd, gewichten)

    def maak_herhaling(self, data, leerjaar, vermijd=()):
        if data.get("vaardigheid") == ECHT.id:
            return ECHT.maak_herhaling({k: w for k, w in data.items() if k != "vaardigheid"}, leerjaar, vermijd)
        return super().maak_herhaling(data, leerjaar, vermijd)

    def herhaal_data(self, v):
        return {**ECHT.herhaal_data(v), "vaardigheid": ECHT.id} if self.is_echt(v) else super().herhaal_data(v)

    def onderwerp(self, v):
        return ECHT.onderwerp(v) if self.is_echt(v) else super().onderwerp(v)

    def onderwerp_van_sleutel(self, sleutel):
        return ECHT.onderwerp_van_sleutel(sleutel) if sleutel.startswith(ECHT.id + ":") else \
            E.onderwerp_van_sleutel(sleutel)

    def spiekbrief(self):
        return E.spiekbrief() + [("", "")] + SPIEKBRIEF


def _naar_vraag(naam, alleen_echt=False):
    """Een methode met een vraag als eerste argument: naar Meten in het echt of naar Maten (die zijn statisch).
    alleen_echt: Maten heeft de methode niet (een omzetting gaat langs het eigen invoer-object)."""
    def methode(self, v, *args):
        if self.is_echt(v) or alleen_echt:
            return getattr(ECHT, naam)(v, *args)
        return getattr(E.Maten, naam)(v, *args)
    methode.__name__ = naam
    return methode


for _naam in ("nakijken", "lees_vraag", "diagnose", "diagnose_rijen", "uitleg", "kop_op_spiekbrief", "klad_voor"):
    setattr(MatenMetEcht, _naam, _naar_vraag(_naam))
for _naam in ("tip", "tips", "oplossing_of_niets", "klad_klaar"):
    setattr(MatenMetEcht, _naam, _naar_vraag(_naam, alleen_echt=True))
