"""Meetkunde: oppervlakte en omtrek op het cm²-rooster, formules (ook cirkel en volume), hoeken, coördinaten
(de schatkaart en het assenstelsel) en schaal.
"""

import hashlib
import re
from decimal import Decimal

from ..beeld_les import beeld_van, met_beeld, stukken
from ..getal import fmt, fmt_groot, lees_getal
from ..klad import oplossing_van
from ..les import Draai, dichtste
from ..modellen import KOLOMLETTERS, Figuur, Hoek, Kaart, Ordenlijst, fmt_geheel, meerkeuze, orden_tekst
from ..onderwerp import Onderwerp, Vraag
from ..tekeningen.meten import Harmonica
from ..tekeningen.vormen import Driehoek, Parallellogram
from ..werkwijze import ander_voorbeeld
from . import les_beeld as LES

D = Decimal
PI = D("3.14")


# twee spiekbrieven: oppervlakte en formules (in het menu bij Meten), en hoeken, coördinaten en schaal (Meetkunde)
SPIEKBRIEF_OPPERVLAKTE = [
    ("OPPERVLAKTE EN OMTREK", "accent"),
    ("  Oppervlakte = hoeveel vakjes van 1 cm² erin passen (cm²).", ""),
    ("  Omtrek = de lengte van de rand rondom (cm).", ""),
    ("", ""),
    ("FORMULES", "accent"),
    ("  rechthoek    opp = l × b             omtrek = 2 × (l + b)", ""),
    ("  vierkant     opp = z × z             omtrek = 4 × z", ""),
    ("  driehoek     opp = b × h : 2", ""),
    ("  parallellogram  opp = b × h          trapezium  opp = (B + b) × h : 2", ""),
    ("  cirkel       omtrek = 2 × π × r      opp = π × r × r", ""),
    ("               (π ≈ 3,14; straal r = de helft van de diameter d)", ""),
    ("  balk         volume = l × b × h      kubus  volume = z × z × z", ""),
    ("  ruit         opp = D × d : 2 (de diagonalen)", ""),
    ("  regelmatige veelhoek   omtrek = aantal zijden × zijde", ""),
    ("  balk         opp = 2 × (l × b + l × h + b × h)", ""),
    ("  kubus        opp = 6 × z × z", ""),
    ("  cilinder     volume = π × r × r × h", ""),
]

SPIEKBRIEF_MEETKUNDE = [
    ("HOEKEN", "accent"),
    ("  scherp: kleiner dan 90°    recht = 90°    stomp: tussen 90° en 180°", ""),
    ("  gestrekt = 180° (een rechte lijn)    vol = 360° (helemaal rond)", ""),
    ("  De 3 hoeken van een driehoek zijn samen 180°. Nevenhoeken samen: 180°.", ""),
    ("  Hoeken samenstellen = de graden optellen: 2 rechte hoeken = 180°.", ""),
    ("", ""),
    ("COÖRDINATEN", "accent"),
    ("  Schatkaart: eerst de letter (kolom), dan het getal (rij): C4.", ""),
    ("  Rij 1 staat onderaan.", ""),
    ("  Assenstelsel: eerst x (horizontaal), dan y (verticaal): (3, −2).", ""),
    ("  Een route: zet je vinger op de start en tel de vakjes (→ ← ↑ ↓).", ""),
    ("", ""),
    ("SCHAAL", "accent"),
    ("  1 : 1000 betekent: 1 cm op de kaart is 1000 cm (10 m) in het echt.", ""),
    ("  Kaart → echt: × de schaal.   Echt → kaart: : de schaal.", ""),
    ("  Let op de eenheden: 100 cm = 1 m, 100 000 cm = 1 km.", ""),
]


class _Meetkunde(Onderwerp):
    vast = ("soort",)

    def spiekbrief(self):
        return SPIEKBRIEF_MEETKUNDE


# ---- oppervlakte en omtrek op het rooster ------------------------------------------------------------------

def maak_figuur(vorm, p, rng):
    """Een figuur op een rooster van p['rijen'] × p['kolommen'] vakjes."""
    rijen, kolommen = p["rijen"], p["kolommen"]
    if vorm == "driehoek":  # rechthoekige driehoek met twee gelijke zijden, schuine kant door halve vakjes
        n = rng.randint(3, min(rijen, kolommen))
        r0, k0 = rng.randint(0, rijen - n), rng.randint(0, kolommen - n)
        vakjes = {(r0 + i, k0 + j) for i in range(n) for j in range(i)}
        return Figuur(rijen, kolommen, vakjes, {(r0 + i, k0 + i) for i in range(n)})
    b, h = rng.randint(2, kolommen), rng.randint(2, rijen)
    if vorm != "rechthoek":
        b, h = max(b, 3), max(h, 3)
    r0, k0 = rng.randint(0, rijen - h), rng.randint(0, kolommen - b)
    vakjes = {(r0 + i, k0 + j) for i in range(h) for j in range(b)}
    if vorm == "L":  # een hoek eruit
        hb, hh = rng.randint(1, b - 1), rng.randint(1, h - 1)
        boven, links = rng.random() < 0.5, rng.random() < 0.5
        rs = range(r0, r0 + hh) if boven else range(r0 + h - hh, r0 + h)
        ks = range(k0, k0 + hb) if links else range(k0 + b - hb, k0 + b)
        vakjes -= {(r, k) for r in rs for k in ks}
    elif vorm == "trap":  # elke rij (van onder naar boven) een stukje korter
        vakjes = set()
        breedte = b
        for i in range(h):
            vakjes |= {(r0 + h - 1 - i, k0 + j) for j in range(breedte)}
            breedte = max(1, breedte - rng.randint(1, 2))
    return Figuur(rijen, kolommen, vakjes)


@met_beeld(**LES.ROOSTER, regels=LES.rooster, beeld=beeld_van, kort=stukken(SPIEKBRIEF_OPPERVLAKTE, "OPPERVLAKTE EN OMTREK"), wat="figuur")
class Rooster(_Meetkunde):
    id = "wiskunde.meetkunde.rooster"
    naam = "Oppervlakte en omtrek"
    spiek_kop = "OPPERVLAKTE EN OMTREK"
    omschrijving = "tel de vakjes en de randjes op het rooster"
    vast = ("soort", "vorm")
    denkfouten = {"omtrek_oppervlakte": "omtrek en oppervlakte verwisseld",
                  "binnenranden": "ook de randjes binnenin de figuur geteld",
                  "halve_als_hele": "halve vakjes als hele geteld",
                  "halve_vergeten": "de halve vakjes vergeten"}

    def spiekbrief(self):
        return SPIEKBRIEF_OPPERVLAKTE

    def maak_met(self, p, rng, data=None):
        vorm = data["vorm"] if data and "vorm" in data else rng.choice(p["vormen"])
        soort = "oppervlakte" if vorm == "driehoek" else self.soort(p, rng, data)
        fig = maak_figuur(vorm, p, rng)
        while vorm != "driehoek" and fig.omtrek() == fig.oppervlakte():  # anders zie je niet wat er verwisseld is
            fig = maak_figuur(vorm, p, rng)
        d = {"soort": soort, "vorm": vorm, "onderwerp": soort, "vol": len(fig.vakjes), "half": len(fig.halve)}
        vorm_id = hashlib.sha1(repr((sorted(fig.vakjes), sorted(fig.halve))).encode()).hexdigest()[:10]
        sleutel = f"{self.id}:{soort}:{vorm}:{vorm_id}"
        if soort == "oppervlakte":
            return Vraag(self.id, sleutel, "Hoe groot is de oppervlakte van de figuur?", fig.oppervlakte(),
                         eenheid="cm²", data=d, model=fig)
        d.update(omtrek=fig.omtrek(), binnen=fig.binnenranden())
        return Vraag(self.id, sleutel, "Hoe groot is de omtrek van de figuur?", D(fig.omtrek()), eenheid="cm",
                     data=d, model=fig, model_na=Figuur(fig.rijen, fig.kolommen, fig.vakjes, rand=True))

    def uitleg(self, v):
        d = v.data
        if d["soort"] == "omtrek":
            return ["De omtrek is de rand rondom: tel elk randje van 1 cm (ze zijn aangeduid).",
                    f"Rondom zijn er {d['omtrek']} randjes: de omtrek is {d['omtrek']} cm."]
        if d["half"]:
            return [f"{d['vol']} hele vakjes en {d['half']} halve vakjes. 2 halve = 1 heel vakje.",
                    f"{d['vol']} + ({d['half']} : 2) = {d['vol']} + {fmt(D(d['half']) / 2)} = {fmt(v.antwoord)} cm²."]
        return [f"Tel de gekleurde vakjes: {d['vol']} vakjes van 1 cm², dus {d['vol']} cm².",
                "Tip: tel per rij en tel de rijen samen."]

    def tip(self, v):
        if v.data["soort"] == "omtrek":
            return "Omtrek = de randjes rondom (in cm). Begin in een hoek en ga de rand rond."
        if v.data["half"]:
            return "Twee halve vakjes samen zijn één heel vakje."
        return "Oppervlakte = hoeveel vakjes van 1 cm² er gekleurd zijn."

    def diagnose(self, v, getal):
        if getal is None or getal == v.antwoord:
            return None
        d = v.data
        if d["soort"] == "omtrek":
            if getal == d["vol"]:
                return "omtrek_oppervlakte", "Je telde de vakjes: dat is de oppervlakte. De omtrek zijn de randjes rondom."
            if d["binnen"] and getal == d["omtrek"] + d["binnen"]:
                return "binnenranden", "Je telde ook de randjes binnenin. De omtrek is alleen de rand rondom."
            return None
        if d["half"]:
            if getal == d["vol"] + d["half"]:
                return "halve_als_hele", "Je telde de halve vakjes als hele. Twee halve = één heel vakje."
            if getal == d["vol"]:
                return "halve_vergeten", "Je vergat de halve vakjes. Twee halve = één heel vakje."
            return None
        fig = v.model
        if getal == fig.omtrek():
            return "omtrek_oppervlakte", "Je telde de randjes: dat is de omtrek. De oppervlakte zijn de vakjes."
        return None


# ---- formules ----------------------------------------------------------------------------------------------

FIGUREN = {  # figuur: (naam, wat, eenheid)
    "rechthoek_opp": ("rechthoek", "oppervlakte", "cm²"), "rechthoek_omtrek": ("rechthoek", "omtrek", "cm"),
    "vierkant_opp": ("vierkant", "oppervlakte", "cm²"), "vierkant_omtrek": ("vierkant", "omtrek", "cm"),
    "driehoek_opp": ("driehoek", "oppervlakte", "cm²"), "parallellogram_opp": ("parallellogram", "oppervlakte", "cm²"),
    "trapezium_opp": ("trapezium", "oppervlakte", "cm²"), "cirkel_omtrek": ("cirkel", "omtrek", "cm"),
    "cirkel_opp": ("cirkel", "oppervlakte", "cm²"), "balk_volume": ("balk", "volume", "cm³"),
    "kubus_volume": ("kubus", "volume", "cm³"),
    # 0.50: ruit, regelmatige veelhoek, oppervlakte van balk en kubus, cilinder
    "ruit_opp": ("ruit", "oppervlakte", "cm²"), "veelhoek_omtrek": ("veelhoek", "omtrek", "cm"),
    "balk_opp": ("balk", "oppervlakte", "cm²"), "kubus_opp": ("kubus", "oppervlakte", "cm²"),
    "cilinder_volume": ("cilinder", "volume", "cm³")}
# figuur: (wat er gegeven is, [(maat, kleinste, grootste)]). Grootste leeg = het maximum van het leerjaar; een andere maat = kleiner dan die
GEGEVEN = {
    "rechthoek": ("Een rechthoek is {l} cm lang en {b} cm breed.", [("l", 3, None), ("b", 2, "l")]),
    "vierkant": ("Een vierkant heeft zijden van {z} cm.", [("z", 2, None)]),
    "kubus": ("Een kubus heeft zijden van {z} cm.", [("z", 2, 10)]),
    "driehoek": ("Een driehoek heeft een basis van {b} cm en een hoogte van {h} cm.", [("b", 2, None), ("h", 2, None)]),
    "parallellogram": ("Een parallellogram heeft een basis van {b} cm en een hoogte van {h} cm.", [("b", 2, None), ("h", 2, None)]),
    "trapezium": ("Een trapezium: grote basis {B} cm, kleine basis {b} cm, hoogte {h} cm.", [("B", 4, None), ("b", 2, "B"), ("h", 2, None)]),
    "ruit": ("Een ruit heeft diagonalen van {D} cm en {d} cm.", [("D", 4, None), ("d", 2, "D")]),
    "veelhoek": ("Een regelmatige {n} heeft zijden van {z} cm.", [("z", 2, None)]),
    "balk": ("Een balk is {l} cm lang, {b} cm breed en {h} cm hoog.", [("l", 2, 12), ("b", 2, 10), ("h", 2, 10)]),
    "cirkel": ("Een cirkel heeft een {straal} van {r} cm. Neem π = 3,14.", [("r", 1, 10)]),
    "cilinder": ("Een cilinder heeft een straal van {r} cm en een hoogte van {h} cm. Neem π = 3,14.", [("r", 1, 5), ("h", 2, 10)])}
HEEL = ("cirkel", "cilinder")      # met π erbij zijn halve centimeters te lastig
MATEN = ("l", "b", "h", "z", "B", "r", "D", "d", "n")  # de maten in de data van een vraag
LIDWOORD = {"oppervlakte": "de oppervlakte", "omtrek": "de omtrek", "volume": "het volume"}
VEELHOEKEN = {5: "vijfhoek", 6: "zeshoek", 8: "achthoek", 10: "tienhoek"}
# de formule in woorden (meerkeuze "Hoe bereken je …?")
WOORDEN = {
    "rechthoek_opp": "lengte × breedte", "rechthoek_omtrek": "2 × (lengte + breedte)",
    "vierkant_opp": "zijde × zijde", "vierkant_omtrek": "4 × zijde",
    "driehoek_opp": "basis × hoogte : 2", "parallellogram_opp": "basis × hoogte",
    "trapezium_opp": "(grote basis + kleine basis) × hoogte : 2", "cirkel_omtrek": "2 × π × straal",
    "cirkel_opp": "π × straal × straal", "balk_volume": "lengte × breedte × hoogte",
    "kubus_volume": "zijde × zijde × zijde", "ruit_opp": "grote diagonaal × kleine diagonaal : 2",
    "veelhoek_omtrek": "aantal zijden × zijde", "balk_opp": "2 × (l × b + l × h + b × h)",
    "kubus_opp": "6 × zijde × zijde", "cilinder_volume": "π × straal × straal × hoogte"}


def _uitgerekend(som):
    """Een formule met getallen, stap voor stap: '2 × (4 + 2)' → '2 × (4 + 2) = 2 × 6 = 12'. Eerst tussen haakjes, dan × en : van
    links naar rechts."""
    keten, getal = [som], lambda t: D(t.replace(",", "."))
    while m := re.search(r"\(([^)]+)\)", som):
        som = som.replace(m[0], fmt(sum(getal(x) for x in m[1].split(" + "))))
        keten.append(som)
    while len(delen := som.split(" ")) > 1:
        a, op, b, *rest = delen
        som = " ".join([fmt(getal(a) * getal(b) if op == "×" else getal(a) / getal(b)), *rest])
        keten.append(som)
    return " = ".join(keten)


class Formules(_Meetkunde):
    id = "wiskunde.meetkunde.formules"
    naam = "Formules"
    spiek_kop = "FORMULES"
    omschrijving = "oppervlakte, omtrek en volume uitrekenen"
    vast = ("soort",)
    denkfouten = {"deel_door_2_vergeten": "vergeten te delen door 2",
                  "omtrek_ipv_opp": "de omtrek berekend in plaats van de oppervlakte",
                  "opp_ipv_omtrek": "de oppervlakte berekend in plaats van de omtrek",
                  "maar_2_zijden": "maar 2 zijden opgeteld voor de omtrek",
                  "straal_diameter": "straal en diameter verwisseld",
                  "volume_ipv_opp": "het volume berekend in plaats van de oppervlakte",
                  "een_zijvlak": "maar één zijvlak berekend (een kubus heeft er 6)"}

    def spiekbrief(self):
        return SPIEKBRIEF_OPPERVLAKTE

    def maak_met(self, p, rng, data=None):
        soort = self.soort(p, rng, data)
        if soort == "formule_woorden":
            return self._woorden(p, rng)
        fig, d = FIGUREN[soort][0], {}
        if fig == "veelhoek":
            d["n"] = rng.choice(list(VEELHOEKEN))
        for k, laag, _ in GEGEVEN[fig][1]:
            hoog = self._grootste(fig, k, d, p)
            half = p["komma"] and fig not in HEEL and rng.random() < 0.3
            d[k] = str(D(rng.randint(laag * 2, hoog * 2)) / 2 if half else D(rng.randint(laag, hoog)))
        if fig in HEEL:
            d["diameter"] = fig == "cirkel" and rng.random() < 0.5
        return self._vraag(soort, d)

    @staticmethod
    def _grootste(fig, k, d, p):
        """De grootste waarde van deze maat, bij de maten die er al zijn."""
        laag, hoog = next(x[1:] for x in GEGEVEN[fig][1] if x[0] == k)
        return max(laag, int(D(d[hoog])) - 1) if isinstance(hoog, str) else hoog or p["max"]

    def _vraag(self, soort, maten):
        fig, wat, eenheid = FIGUREN[soort]
        d = {"soort": soort, "onderwerp": soort, **maten}
        vol = {k: fmt(D(w)) for k, w in maten.items() if k in MATEN}
        if fig == "veelhoek":
            vol["n"] = VEELHOEKEN[d["n"]]
        if fig == "cirkel":
            vol.update(straal="diameter", r=fmt(2 * D(d["r"]))) if d["diameter"] else vol.update(straal="straal")
        tekst = GEGEVEN[fig][0].format(**vol)
        antwoord = self.bereken(soort, d)
        maten = "x".join(f"{k}{d[k]}" for k in MATEN if k in d)
        return Vraag(self.id, f"{self.id}:{soort}:{maten}{'d' if d.get('diameter') else ''}", f"{tekst} Wat is {LIDWOORD[wat]}?",
                     antwoord, eenheid=eenheid, data=d)

    def _woorden(self, p, rng):
        """Hoe bereken je de oppervlakte van een driehoek? (de formule in woorden kiezen)"""
        kan = [s for s in p["soorten"] if s in WOORDEN]
        soort = rng.choice(kan)
        fig, wat, _ = FIGUREN[soort]
        naam = "regelmatige veelhoek" if fig == "veelhoek" else fig
        fout = [w for s, w in WOORDEN.items() if s != soort and w != WOORDEN[soort]]
        ook = [WOORDEN[s] for s in kan if s != soort and FIGUREN[s][0] == fig]  # van dezelfde figuur: de valkuil
        opties = list(dict.fromkeys([WOORDEN[soort]] + ook + rng.sample(fout, 6)))[:4]
        d = {"soort": "formule_woorden", "figuur": soort, "onderwerp": "formule_woorden", "klad": "nee"}
        return Vraag(self.id, f"{self.id}:formule_woorden:{soort}", f"Hoe bereken je {LIDWOORD[wat]} van een {naam}?",
                     invoer="meerkeuze", data=d, **meerkeuze(opties, WOORDEN[soort], rng))

    @staticmethod
    def bereken(soort, d):
        g = {k: D(w) for k, w in d.items() if k in MATEN}
        return {
            "rechthoek_opp": lambda: g["l"] * g["b"], "rechthoek_omtrek": lambda: 2 * (g["l"] + g["b"]),
            "vierkant_opp": lambda: g["z"] * g["z"], "vierkant_omtrek": lambda: 4 * g["z"],
            "driehoek_opp": lambda: g["b"] * g["h"] / 2, "parallellogram_opp": lambda: g["b"] * g["h"],
            "trapezium_opp": lambda: (g["B"] + g["b"]) * g["h"] / 2, "cirkel_omtrek": lambda: 2 * PI * g["r"],
            "cirkel_opp": lambda: PI * g["r"] * g["r"], "balk_volume": lambda: g["l"] * g["b"] * g["h"],
            "kubus_volume": lambda: g["z"] ** 3,
            "ruit_opp": lambda: g["D"] * g["d"] / 2, "veelhoek_omtrek": lambda: g["n"] * g["z"],
            "balk_opp": lambda: 2 * (g["l"] * g["b"] + g["l"] * g["h"] + g["b"] * g["h"]),
            "kubus_opp": lambda: 6 * g["z"] * g["z"], "cilinder_volume": lambda: PI * g["r"] * g["r"] * g["h"],
        }[soort]()

    ZOEK = {"rechthoek_omtrek": "wat gebeurt er met de omtrek als een zijde 1 cm langer wordt?",
            "vierkant_omtrek": "wat gebeurt er met de omtrek als de zijde 1 cm langer wordt?",
            "rechthoek_opp": "vind 2 rechthoeken met dezelfde oppervlakte.",
            "vierkant_opp": "wat gebeurt er met de oppervlakte als de zijde 2 keer zo lang wordt?",
            "driehoek_opp": "vind 2 driehoeken met dezelfde oppervlakte.",
            "parallellogram_opp": "vind 2 parallellogrammen met dezelfde oppervlakte.",
            "ruit_opp": "vind 2 ruiten met dezelfde oppervlakte.",
            "trapezium_opp": "wat gebeurt er met de oppervlakte als de hoogte 2 keer zo groot wordt?",
            "veelhoek_omtrek": "vind 2 veelhoeken met dezelfde omtrek.",
            "cirkel_omtrek": "wat gebeurt er met de omtrek als de cirkel 2 keer zo breed wordt?",
            "cirkel_opp": "wat gebeurt er met de oppervlakte als de cirkel 2 keer zo breed wordt?",
            "balk_volume": "vind 2 balken met hetzelfde volume.",
            "kubus_volume": "wat gebeurt er met het volume als de zijde 2 keer zo lang wordt?",
            "cilinder_volume": "wat helpt meer, de straal of de hoogte 2 keer zo groot?",
            "balk_opp": "wanneer zijn alle zijvlakken even groot?",
            "kubus_opp": "wat gebeurt er met de oppervlakte als de zijde 2 keer zo lang wordt?"}

    def les_speel(self, v, p):
        s = v.data["soort"]
        if s not in self.ZOEK:
            return None
        fig, maten = FIGUREN[s][0], {k: w for k, w in v.data.items() if k not in ("soort", "onderwerp")}
        draaien = [Draai(list(VEELHOEKEN), maten["n"], lambda w: self._vraag(s, {**maten, "n": w}), VEELHOEKEN[maten["n"]])] if fig == "veelhoek" else []
        deel = 2 if p["komma"] and fig not in HEEL else 1       # ook halve centimeters

        def verander(k, w):
            """Wat kleiner moet zijn dan deze maat, wordt mee kleiner als het niet meer past."""
            d = {**maten, k: str(w)}
            for x, _, hoog in GEGEVEN[fig][1]:
                if hoog == k:
                    d[x] = str(min(D(d[x]), D(self._grootste(fig, x, d, p))))
            return self._vraag(s, d)
        for k, laag, _ in GEGEVEN[fig][1]:
            waarden = [D(n) / deel for n in range(laag * deel, self._grootste(fig, k, maten, p) * deel + 1)]
            nu = D(maten[k])
            draaien.append(Draai(waarden, nu, lambda w, k=k: verander(k, w), fmt(2 * nu) if maten.get("diameter") else ""))
        return f"Zoek eens: {self.ZOEK[s]}", draaien

    les = {("rechthoek_omtrek", "vierkant_omtrek"): ("Rechthoek en vierkant: omtrek", "rondom"),
           ("rechthoek_opp", "vierkant_opp"): ("Rechthoek en vierkant: oppervlakte", "alles binnenin"),
           "driehoek_opp": ("Driehoek", "oppervlakte"),
           ("parallellogram_opp", "ruit_opp"): ("Parallellogram en ruit", "oppervlakte"),
           "trapezium_opp": ("Trapezium", "oppervlakte"),
           "veelhoek_omtrek": ("Regelmatige veelhoek", "omtrek"),
           ("cirkel_omtrek", "cirkel_opp"): ("Cirkel", "omtrek en oppervlakte"),
           ("balk_volume", "kubus_volume", "cilinder_volume"): ("Balk, kubus en cilinder: volume", "wat erin past"),
           ("balk_opp", "kubus_opp"): ("Balk en kubus: oppervlakte", "alle zijvlakken samen")}
    steun = {"rechthoek_omtrek": "De omtrek is één keer helemaal rond. Welke zijden kom je tegen?",
             "vierkant_omtrek": "De omtrek is één keer helemaal rond. Hoeveel zijden kom je tegen?",
             "rechthoek_opp": "Hoeveel vakjes liggen er in één rij? Hoeveel rijen zijn er?",
             "vierkant_opp": "Hoeveel vakjes liggen er in één rij? Hoeveel rijen zijn er?",
             "driehoek_opp": "Een driehoek is de helft van een andere figuur. Welke?",
             "parallellogram_opp": "Knip een stuk af en schuif het naar de andere kant. Welke figuur krijg je?",
             "ruit_opp": "Teken een rechthoek rond de ruit. Welk deel ervan is de ruit?",
             "trapezium_opp": "Leg 2 dezelfde trapeziums tegen elkaar. Welke figuur krijg je?",
             "veelhoek_omtrek": "Alle zijden zijn even lang. Hoeveel zijn er?",
             "cirkel_omtrek": "Welke formule is de omtrek, en welke de oppervlakte? Kijk of je de straal of de diameter kreeg.",
             "cirkel_opp": "Welke formule is de omtrek, en welke de oppervlakte? Kijk of je de straal of de diameter kreeg.",
             "balk_volume": "Hoeveel blokjes liggen er in één laag? Hoeveel lagen zijn er?",
             "kubus_volume": "Hoeveel blokjes liggen er in één laag? Hoeveel lagen zijn er?",
             "cilinder_volume": "Reken eerst de cirkel onderaan uit. Wat doe je dan met de hoogte?",
             "balk_opp": "Tel alle zijvlakken. Welke zijn even groot?",
             "kubus_opp": "Hoeveel zijvlakken heeft een kubus? Ze zijn allemaal even groot.",
             "formule_woorden": "Denk aan de figuur: tel je vakjes binnenin, of ga je er één keer rond?"}

    les_getekend = ("driehoek_opp", "parallellogram_opp")

    def les_tekening(self, v):
        recept = Driehoek if v.data["soort"] == "driehoek_opp" else Parallellogram
        return recept.voor(D(v.data["b"]), D(v.data["h"]))

    def les_uitleg(self, v, regels):
        s = v.data["soort"]
        formule = f"{FIGUREN[s][1].capitalize()} = {WOORDEN[s]}."
        for cijfer, woord in ((" : 2", ", en dan de helft"), ("2 ×", "twee keer"), ("4 ×", "vier keer de"), ("6 ×", "zes keer")):
            formule = formule.replace(cijfer, woord)     # in woorden: het cijfer is wat het kind zelf invult
        if s == "balk_opp":
            begin = ["Een zijvlak: lengte × breedte.", "Nog een zijvlak: lengte × hoogte.", "En het derde: breedte × hoogte.",
                     "Elk zijvlak is er twee keer: aan de andere kant zit er nog zo een."]
        elif not v.data.get("diameter"):
            begin = [formule]
        else:
            begin = ["De straal is de helft van de diameter.", formule]
        tussen = ["Reken eerst uit wat tussen haakjes staat." if "(" in vorige else "Reken van links naar rechts."
                  for vorige in regels[len(begin) - 1:-2]]
        return begin + tussen

    klad = "ja"

    def oplossing(self, v):
        if v.data["soort"] == "formule_woorden":
            return None
        d, s = v.data, v.data["soort"]
        f = {k: fmt(D(w)) for k, w in d.items() if k in MATEN}
        if s == "balk_opp":
            vlakken = [D(d["l"]) * D(d["b"]), D(d["l"]) * D(d["h"]), D(d["b"]) * D(d["h"])]
            return oplossing_van(f"{f['l']} × {f['b']} = {fmt(vlakken[0])}", f"{f['l']} × {f['h']} = {fmt(vlakken[1])}",
                                 f"{f['b']} × {f['h']} = {fmt(vlakken[2])}",
                                 _uitgerekend(f"2 × ({fmt(vlakken[0])} + {fmt(vlakken[1])} + {fmt(vlakken[2])})"))
        regel = {
            "ruit_opp": f"{f.get('D')} × {f.get('d')} : 2",
            "veelhoek_omtrek": f"{f.get('n')} × {f.get('z')}",
            "kubus_opp": f"6 × {f.get('z')} × {f.get('z')}",
            "cilinder_volume": f"3,14 × {f.get('r')} × {f.get('r')} × {f.get('h')}",
            "rechthoek_opp": f"{f.get('l')} × {f.get('b')}",
            "rechthoek_omtrek": f"2 × ({f.get('l')} + {f.get('b')})",
            "vierkant_opp": f"{f.get('z')} × {f.get('z')}",
            "vierkant_omtrek": f"4 × {f.get('z')}",
            "driehoek_opp": f"{f.get('b')} × {f.get('h')} : 2",
            "parallellogram_opp": f"{f.get('b')} × {f.get('h')}",
            "trapezium_opp": f"({f.get('B')} + {f.get('b')}) × {f.get('h')} : 2",
            "cirkel_omtrek": f"2 × 3,14 × {f.get('r')}",
            "cirkel_opp": f"3,14 × {f.get('r')} × {f.get('r')}",
            "balk_volume": f"{f.get('l')} × {f.get('b')} × {f.get('h')}",
            "kubus_volume": f"{f.get('z')} × {f.get('z')} × {f.get('z')}",
        }[s]
        straal = f"{fmt(2 * D(d['r']))} : 2 = {f['r']}" if s.startswith("cirkel") and d.get("diameter") else ""
        return oplossing_van(straal, _uitgerekend(regel))

    def lees(self, tekst):
        return lees_getal(tekst)

    def uitleg(self, v):
        if v.data["soort"] == "formule_woorden":
            s = v.data["figuur"]
            fig, wat, _ = FIGUREN[s]
            return [f"{wat.capitalize()} van een {'regelmatige veelhoek' if fig == 'veelhoek' else fig} = {WOORDEN[s]}."]
        d, s, a = v.data, v.data["soort"], fmt(v.antwoord)
        f = {k: fmt(D(w)) for k, w in d.items() if k in MATEN}
        eenheid = v.eenheid
        regels = {
            "ruit_opp": f"Oppervlakte = D × d : 2 = {f.get('D')} × {f.get('d')} : 2 = {a} {eenheid}",
            "veelhoek_omtrek": f"Omtrek = {f.get('n')} zijden × {f.get('z')} = {a} {eenheid}",
            "balk_opp": f"Oppervlakte = 2 × (l × b + l × h + b × h) = 2 × ({f.get('l')} × {f.get('b')} + "
                        f"{f.get('l')} × {f.get('h')} + {f.get('b')} × {f.get('h')}) = {a} {eenheid}",
            "kubus_opp": f"Oppervlakte = 6 zijvlakken × z × z = 6 × {f.get('z')} × {f.get('z')} = {a} {eenheid}",
            "cilinder_volume": f"Volume = grondvlak × hoogte = 3,14 × {f.get('r')} × {f.get('r')} × {f.get('h')} = "
                               f"{a} {eenheid}",
            "rechthoek_opp": f"Oppervlakte = lengte × breedte = {f.get('l')} × {f.get('b')} = {a} {eenheid}",
            "rechthoek_omtrek": f"Omtrek = 2 × (lengte + breedte) = 2 × ({f.get('l')} + {f.get('b')}) = {a} {eenheid}",
            "vierkant_opp": f"Oppervlakte = zijde × zijde = {f.get('z')} × {f.get('z')} = {a} {eenheid}",
            "vierkant_omtrek": f"Omtrek = 4 × zijde = 4 × {f.get('z')} = {a} {eenheid}",
            "driehoek_opp": f"Oppervlakte = basis × hoogte : 2 = {f.get('b')} × {f.get('h')} : 2 = {a} {eenheid}",
            "parallellogram_opp": f"Oppervlakte = basis × hoogte = {f.get('b')} × {f.get('h')} = {a} {eenheid}",
            "trapezium_opp": f"Oppervlakte = (B + b) × h : 2 = ({f.get('B')} + {f.get('b')}) × {f.get('h')} : 2 = {a} {eenheid}",
            "cirkel_omtrek": f"Omtrek = 2 × π × straal = 2 × 3,14 × {f.get('r')} = {a} {eenheid}",
            "cirkel_opp": f"Oppervlakte = π × straal × straal = 3,14 × {f.get('r')} × {f.get('r')} = {a} {eenheid}",
            "balk_volume": f"Volume = l × b × h = {f.get('l')} × {f.get('b')} × {f.get('h')} = {a} {eenheid}",
            "kubus_volume": f"Volume = z × z × z = {f.get('z')} × {f.get('z')} × {f.get('z')} = {a} {eenheid}",
        }
        uit = [regels[s]]
        if s.startswith("cirkel") and d["diameter"]:
            uit.insert(0, f"Eerst de straal: de helft van de diameter, {fmt(2 * D(d['r']))} : 2 = {f['r']} cm.")
        elif s == "driehoek_opp":
            uit.append("Een driehoek is de helft van een parallellogram met dezelfde basis en hoogte: daarom : 2.")
        elif s == "trapezium_opp":
            uit.append("Twee dezelfde trapeziums vormen samen een parallellogram: daarom : 2.")
        elif s == "ruit_opp":
            uit.append("Een ruit is de helft van de rechthoek rond haar diagonalen: daarom : 2.")
        elif s == "balk_opp":
            uit.append("Een balk heeft 6 zijvlakken: telkens 2 dezelfde.")
        return uit

    def tip(self, v):
        s = v.data["soort"]
        if s == "formule_woorden":
            return "Denk aan een tekening: wat vermenigvuldig je, en moet je daarna nog delen?"
        if s in ("balk_opp", "kubus_opp"):
            return "De oppervlakte van een balk of kubus = alle zijvlakken samen (er zijn er 6)."
        if s == "ruit_opp":
            return "Ruit: grote diagonaal × kleine diagonaal : 2."
        if s == "veelhoek_omtrek":
            return "Een regelmatige veelhoek heeft zijden die even lang zijn: tel ze en vermenigvuldig."
        if s == "cilinder_volume":
            return "Volume van een cilinder = grondvlak (een cirkel: π × r × r) × hoogte."
        if s.startswith(("cirkel", "cilinder")):
            return "Straal = de helft van de diameter. Omtrek = 2 × π × r, oppervlakte = π × r × r."
        return {"driehoek_opp": "Driehoek: basis × hoogte, en dan : 2.",
                "trapezium_opp": "Trapezium: (grote basis + kleine basis) × hoogte : 2.",
                "rechthoek_omtrek": "Omtrek = alle 4 zijden samen.",
                "vierkant_omtrek": "Omtrek = alle 4 zijden samen.",
                "balk_volume": "Volume = hoeveel blokjes erin passen: lengte × breedte × hoogte.",
                "kubus_volume": "Volume = hoeveel blokjes erin passen: zijde × zijde × zijde.",
                "parallellogram_opp": "Een parallellogram kan je tot een rechthoek verleggen: basis × hoogte."}.get(
            s, "Oppervlakte = hoeveel vakjes er op één rij passen × hoeveel rijen er zijn.")

    def diagnose(self, v, getal):
        if getal is None or getal == v.antwoord:
            return None
        d, s = v.data, v.data["soort"]
        if s == "formule_woorden":
            return None
        if s == "balk_opp" and getal == self.bereken("balk_volume", d):
            return "volume_ipv_opp", "Dat is het volume. De oppervlakte = alle zijvlakken samen."
        if s == "kubus_opp" and getal == D(d["z"]) ** 2:
            return "een_zijvlak", "Dat is maar één zijvlak. Een kubus heeft er 6."
        if s in ("driehoek_opp", "trapezium_opp", "ruit_opp") and getal == 2 * v.antwoord:
            return "deel_door_2_vergeten", "Je vergat te delen door 2."
        if s.startswith(("rechthoek", "vierkant")):
            ander = s.replace("_opp", "_X").replace("_omtrek", "_opp").replace("_X", "_omtrek")
            if getal == self.bereken(ander, d):
                if s.endswith("_opp"):
                    return "omtrek_ipv_opp", "Dat is de omtrek (de rand). De oppervlakte is lengte × breedte."
                return "opp_ipv_omtrek", "Dat is de oppervlakte. De omtrek is de rand: alle zijden samen."
            if s == "rechthoek_omtrek" and getal == v.antwoord / 2:
                return "maar_2_zijden", "Een rechthoek heeft 4 zijden: 2 lengtes en 2 breedtes."
        if s.startswith("cirkel"):
            if d["diameter"] and getal == v.antwoord * (2 if s == "cirkel_omtrek" else 4):
                return "straal_diameter", "Je rekende met de diameter. De straal is de helft van de diameter."
            if not d["diameter"] and getal == v.antwoord / (2 if s == "cirkel_omtrek" else 4):
                return "straal_diameter", "Je nam de helft van de straal. De straal gebruik je zoals hij is."
        return None


# ---- hoeken ------------------------------------------------------------------------------------------------

SOORTEN_HOEK = ["scherp", "recht", "stomp", "gestrekt", "vol"]
BIJVOEGLIJK = {"scherp": "scherpe", "recht": "rechte", "stomp": "stompe", "gestrekt": "gestrekte", "vol": "volle"}


@met_beeld(**LES.HOEKEN, regels=LES.hoeken, beeld=lambda v: beeld_van(v) if isinstance(v.model, Hoek) else None,
           kort=stukken(SPIEKBRIEF_MEETKUNDE, "HOEKEN"), wat="hoek")
class Hoeken(_Meetkunde):
    id = "wiskunde.meetkunde.hoeken"
    naam = "Hoeken"
    spiek_kop = "HOEKEN"
    omschrijving = "scherp, recht, stomp; vergelijken, ordenen, samenstellen; de hoeken van een driehoek"
    denkfouten = {"stomp_scherp": "scherp en stomp verwisseld",
                  "hoekensom": "de som van de hoeken in een driehoek is 180°",
                  "nevenhoek": "nevenhoeken zijn samen 180°",
                  "hoek_vergelijk_omgekeerd": "kleiner en groter dan een rechte hoek verwisseld",
                  "omgekeerd_geordend": "de hoeken in de omgekeerde volgorde gezet",
                  "samenstellen_afgetrokken": "bij hoeken samenstellen afgetrokken in plaats van opgeteld"}

    def regels_bij(self, v):
        return {"driehoek": ("De 3 hoeken",), "nevenhoek": ("De 3 hoeken",),
                "samenstellen": ("scherp", "gestrekt", "Hoeken samenstellen")}.get(v.data["soort"], ("scherp", "gestrekt"))

    def maak_met(self, p, rng, data=None):
        soort = self.soort(p, rng, data)
        d = {"soort": soort, "onderwerp": soort}
        if soort in ("vergelijk", "ordenen", "samenstellen"):
            return getattr(self, "_" + soort)(p, rng, d)
        if soort in ("tekening", "graden"):
            soorten = p["hoeken"]
            welke = rng.choice(soorten if soort == "graden" else [h for h in soorten if h != "vol"])
            graden = {"scherp": rng.choice([20, 30, 40, 45, 50, 60] if soort == "tekening" else range(5, 90, 5)),
                      "recht": 90,
                      "stomp": rng.choice([120, 130, 135, 145, 150] if soort == "tekening" else range(95, 180, 5)),
                      "gestrekt": 180, "vol": 360}[welke]
            d["graden"] = graden
            if soort == "tekening":
                return Vraag(self.id, f"{self.id}:tekening:{graden}", "Wat voor hoek is dit?", welke, data=d,
                             invoer="woord", model=Hoek(graden))
            return Vraag(self.id, f"{self.id}:graden:{graden}", f"Een hoek van {graden}°: wat voor hoek is dat?",
                         welke, data=d, invoer="woord")
        if soort == "driehoek":
            a = rng.randrange(20, 120, 5)
            b = rng.randrange(20, 160 - a, 5)
            d.update(a=a, b=b)
            return Vraag(self.id, f"{self.id}:driehoek:{a}:{b}",
                         f"In een driehoek zijn twee hoeken {a}° en {b}°. Hoe groot is de derde hoek?",
                         D(180 - a - b), eenheid="°", data=d)
        a = rng.randrange(15, 170, 5)
        d.update(a=a)
        return Vraag(self.id, f"{self.id}:nevenhoek:{a}",
                     f"Twee nevenhoeken (samen een gestrekte hoek): de ene is {a}°. Hoe groot is de andere?",
                     D(180 - a), eenheid="°", data=d)

    # ---- W7 (0.52): vergelijken met een rechte hoek, ordenen en samenstellen --------------------------------------
    def _vergelijk(self, p, rng, d):
        """Een getekende hoek: kleiner dan, even groot als of groter dan een rechte hoek? (L3: zonder graden)"""
        welke = rng.choice([h for h in p["hoeken"] if h in ("scherp", "recht", "stomp")])
        graden = {"scherp": rng.choice([20, 30, 40, 45, 50, 60]), "recht": 90,
                  "stomp": rng.choice([120, 130, 135, 145, 150])}[welke]
        d.update(graden=graden, met_graden="graden" in p["soorten"])
        return Vraag(self.id, f"{self.id}:vergelijk:{graden}", "Deze hoek  …  een rechte hoek",
                     {"scherp": "<", "recht": "=", "stomp": ">"}[welke], data=d, invoer="vergelijk", model=Hoek(graden))

    def _ordenen(self, p, rng, d):
        """4 hoeken in graden van klein naar groot (de ordenlijst, B2); vanaf L5 ook gestrekt en vol."""
        kan = list(range(10, 180, 5))
        graden = set()
        if "gestrekt" in p["hoeken"] and rng.random() < 0.5:
            graden.add(rng.choice([h for h in (180, 360) if h != 360 or "vol" in p["hoeken"]]))
        while len(graden) < 4:
            g = rng.choice(kan)
            if all(abs(g - h) >= 10 for h in graden):
                graden.add(g)
        teksten = [f"{g}°" for g in graden]
        rng.shuffle(teksten)
        d.update(graden=sorted(graden), teken="<")
        return Vraag(self.id, f"{self.id}:ordenen:{'/'.join(teksten)}", "Zet de hoeken van klein naar groot.",
                     orden_tekst([f"{g}°" for g in sorted(graden)], "<"), data=d, invoer="orden",
                     model=Ordenlijst(teksten, "<"))

    def _samenstellen(self, p, rng, d):
        """Twee hoeken tegen elkaar: in L3 wat voor hoek (zonder graden), vanaf L4 hoe groot samen."""
        if "graden" not in p["soorten"]:
            kan = [(tekst, juist) for tekst, juist in SAMEN_ZONDER_GRADEN if juist in p["hoeken"]]
            i = rng.randrange(len(kan))
            d.update(nr=SAMEN_ZONDER_GRADEN.index(kan[i]))
            return Vraag(self.id, f"{self.id}:samenstellen:w{d['nr']}",
                         f"Je legt {kan[i][0]} tegen elkaar. Wat voor hoek krijg je samen?", kan[i][1], data=d,
                         invoer="woord")
        groot = 360 if "vol" in p["hoeken"] else 180
        a = rng.choice([90, 90, 45, 30, 60, 120, 135, 150, 15, 75])
        b = rng.choice([g for g in (90, 45, 30, 60, 15, 20, 40, 50, 120) if a + g <= groot and g != a or g == 90 == a])
        d.update(a=a, b=b)
        return Vraag(self.id, f"{self.id}:samenstellen:{a}:{b}",
                     f"Je legt een hoek van {a}° en een hoek van {b}° tegen elkaar. Hoe groot is de hoek samen?",
                     D(a + b), eenheid="°", data=d)

    def kleine_keuze(self, v):
        """De soorten hoeken van dit leerjaar (een oude vraag kan er een van een ander jaar vragen: dan allemaal)."""
        if v.invoer != "woord":
            return super().kleine_keuze(v)
        soorten = (self.parameters(v.leerjaar) or {}).get("hoeken", ())
        return tuple(soorten if v.antwoord in soorten else SOORTEN_HOEK)

    def lees_vraag(self, v, tekst):
        if v.invoer == "woord":
            t = re.sub(r"\s*hoek$", "", (tekst or "").strip().lower())
            t = {b: h for h, b in BIJVOEGLIJK.items()}.get(t, t)  # 'scherpe' → 'scherp'
            return t if t in SOORTEN_HOEK else None
        if v.invoer in ("vergelijk", "orden"):
            return super().lees_vraag(v, tekst)
        return lees_getal((tekst or "").replace("°", ""))

    def uitleg(self, v):
        d, s = v.data, v.data["soort"]
        if s == "vergelijk":
            g = d["graden"]
            hoe = {"<": "kleiner dan", "=": "even groot als", ">": "groter dan"}[v.antwoord]
            naam = {"<": "scherpe", "=": "rechte", ">": "stompe"}[v.antwoord]
            maat = f" Ze is {g}°, een rechte hoek 90°." if d.get("met_graden") else ""
            return [f"Deze hoek is {hoe} een rechte hoek (de hoek van een blad): een {naam} hoek.{maat}"]
        if s == "ordenen":
            return ["Vergelijk de graden: hoe meer graden, hoe groter de hoek (90° = recht, 180° = gestrekt)."]
        if s == "samenstellen":
            if "a" in d:
                return [f"Hoeken samenstellen = de graden optellen: {d['a']}° + {d['b']}° = {fmt(v.antwoord)}°."]
            return [SAMEN_UITLEG[d["nr"]]]
        if s in ("tekening", "graden"):
            g = d["graden"]
            waarom = {"scherp": "kleiner dan 90° (kleiner dan een rechte hoek)", "recht": "precies 90° (zoals de hoek van een blad)",
                      "stomp": "tussen 90° en 180° (groter dan een rechte hoek)",
                      "gestrekt": "precies 180° (een rechte lijn)", "vol": "360°: helemaal rond"}[v.antwoord]
            return [f"Deze hoek is {g}°: {waarom}.", f"Dat is een {BIJVOEGLIJK[v.antwoord]} hoek."]
        if s == "driehoek":
            return ["De 3 hoeken van een driehoek zijn samen 180°.",
                    f"180° − {d['a']}° − {d['b']}° = {fmt(v.antwoord)}°."]
        return ["Nevenhoeken vormen samen een gestrekte hoek: 180°.", f"180° − {d['a']}° = {fmt(v.antwoord)}°."]

    def tip(self, v):
        s = v.data["soort"]
        if s == "vergelijk":
            return "Leg in gedachten de hoek van een blad erop. Past de hoek erin (kleiner) of steekt ze uit (groter)?"
        if s == "ordenen":
            return "Zoek eerst de kleinste hoek: die heeft de minste graden."
        if s == "samenstellen":
            return ("Hoeken tegen elkaar leggen = de graden optellen." if "a" in v.data else
                    "Een rechte hoek is de hoek van een blad. Twee rechte hoeken samen vormen een rechte lijn.")
        if s in ("tekening", "graden"):
            return "Vergelijk met een rechte hoek (90°, de hoek van een blad): kleiner = scherp, groter = stomp."
        if s == "driehoek":
            return "De hoeken van een driehoek zijn samen 180°."
        return "Twee nevenhoeken zijn samen 180°."

    def diagnose(self, v, getal):
        if getal is None or getal == v.antwoord:
            return None
        d, s = v.data, v.data["soort"]
        if s == "vergelijk" and {getal, v.antwoord} == {"<", ">"}:
            return "hoek_vergelijk_omgekeerd", ("Omgekeerd: < betekent kleiner dan. Past de hoek in de hoek van een "
                                                "blad, dan is ze kleiner.")
        if s == "ordenen":
            if getal == orden_tekst(list(reversed(v.antwoord.split(" < "))), "<"):
                return "omgekeerd_geordend", "Je zette ze van groot naar klein. Begin met de kleinste hoek."
            return None
        if s == "samenstellen" and "a" in d and getal == D(abs(d["a"] - d["b"])):
            return "samenstellen_afgetrokken", "Je trok af. Hoeken tegen elkaar leggen = de graden optellen."
        if s in ("tekening", "graden") and {getal, v.antwoord} == {"scherp", "stomp"}:
            return "stomp_scherp", "Scherp en stomp verwisseld: scherp is kleiner dan 90°, stomp groter."
        if s == "driehoek" and getal in (D(360 - d["a"] - d["b"]), D(d["a"] + d["b"])):
            return "hoekensom", "De 3 hoeken van een driehoek zijn samen 180°: trek de twee hoeken af van 180°."
        if s == "nevenhoek" and getal in (D(360 - d["a"]), D(90 - d["a"])):
            return "nevenhoek", "Nevenhoeken zijn samen 180° (een gestrekte hoek)."
        return None


# L3: hoeken samenstellen zonder graden (W7, 0.52): (wat je tegen elkaar legt, wat voor hoek het samen is)
SAMEN_ZONDER_GRADEN = [("twee halve rechte hoeken", "recht"), ("een rechte hoek en een scherpe hoek", "stomp"),
                       ("twee rechte hoeken", "gestrekt"), ("vier rechte hoeken", "vol")]
SAMEN_UITLEG = ["Twee halve rechte hoeken samen vormen precies één rechte hoek.",
                "Een rechte hoek met nog een stukje erbij is groter dan recht (maar kleiner dan een rechte lijn): stomp.",
                "Twee rechte hoeken samen vormen een rechte lijn: een gestrekte hoek (180°).",
                "Vier rechte hoeken samen gaan helemaal rond: een volle hoek (360°)."]


# ---- coördinaten: de schatkaart ------------------------------------------------------------------------------

def lees_coord(kaart, tekst):
    """'C4', 'c 4', '(C, 4)' op de schatkaart, '(3, -2)' of '3 -2' in een assenstelsel → (x, y) of None."""
    t = (tekst or "").strip().upper().replace("−", "-")
    if kaart.assen:
        m = re.fullmatch(r"\(?\s*(-?\d+)\s*[,; ]\s*(-?\d+)\s*\)?", t)
        if not m:
            return None
        x, y = int(m.group(1)), int(m.group(2))
    else:
        m = re.fullmatch(r"\(?\s*([A-Z])\s*[,; ]?\s*(\d+)\s*\)?", t)
        if not m:
            return None
        x, y = KOLOMLETTERS.find(m.group(1)) + 1, int(m.group(2))
    return (x, y) if x in kaart.xs() and y in kaart.ys() else None


@met_beeld(**LES.COORDINATEN, regels=LES.coordinaten, beeld=LES.beeld_coordinaten, kort=stukken(SPIEKBRIEF_MEETKUNDE, "COÖRDINATEN"), wat="plek")
class Coordinaten(_Meetkunde):
    id = "wiskunde.meetkunde.coordinaten"
    naam = "Schatkaart"
    spiek_kop = "COÖRDINATEN"

    def regels_bij(self, v):
        s = v.data["soort"]
        return (("Assenstelsel",) if s.startswith("assen") else ("Schatkaart", "Rij 1")) + (("Een route",) if s.endswith("route") else ())
    omschrijving = "coördinaten: waar ligt de schat?"
    denkfouten = {"coord_omgewisseld": "kolom en rij (x en y) omgewisseld",
                  "rij_van_boven": "de rijen van boven geteld in plaats van van onder",
                  "route_verwisseld": "bij een route de stappen naar rechts en omhoog verwisseld",
                  "route_richting": "bij een route de verkeerde richting gegaan (links in plaats van rechts …)"}

    def maak_kaart(self, soort, p):
        if soort.startswith("assen"):
            return Kaart(assen=p["assen"])
        return Kaart(p["kolommen"], p["rijen"])

    def maak_met(self, p, rng, data=None):
        soort = self.soort(p, rng, data)
        kaart = self.maak_kaart(soort, p)
        x, y = rng.choice(kaart.xs()), rng.choice(kaart.ys())
        naam = kaart.naam(x, y)
        d = {"soort": soort, "onderwerp": soort, "x": x, "y": y}
        if soort.endswith("route"):
            return self._route(kaart, soort, rng, d)
        if soort.endswith("aflezen"):
            kaart.punten = {(x, y): "✦"}
            vraag = ("Welke coördinaat heeft de schat ✦? Typ bv. (2, −3)" if kaart.assen else
                     "Waar ligt de schat ✦? Typ bv. C4")
            return Vraag(self.id, f"{self.id}:{soort}:{naam}", ander_voorbeeld(vraag, naam), naam, data=d, model=kaart, invoer="plek")
        vraag = f"Zet een kruisje op {naam}." if not kaart.assen else f"Zet een kruisje op het punt {naam}."
        return Vraag(self.id, f"{self.id}:{soort}:{naam}", vraag, naam, data=d, model=kaart, invoer="coord")

    def _route(self, kaart, soort, rng, d):
        """W7 (0.52): een route volgen. Start op een plek, ga zoveel naar rechts (links) en omhoog (omlaag): zet een
        kruisje waar je uitkomt. De start staat op de kaart (S)."""
        xs, ys = kaart.xs(), kaart.ys()
        while True:
            sx, sy = rng.choice(xs), rng.choice(ys)
            dx, dy = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]), rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
            if not kaart.assen and dx < 0 and dy < 0 and rng.random() < 0.5:
                continue  # meer vragen naar rechts en omhoog
            if sx + dx in xs and sy + dy in ys and (sx + dy, sy + dx) != (sx + dx, sy + dy):
                break
        kaart.punten = {(sx, sy): ("S", "accent")}
        d.update(x=sx + dx, y=sy + dy, sx=sx, sy=sy, dx=dx, dy=dy)
        stappen = (f"{abs(dx)} naar {'rechts' if dx > 0 else 'links'} en "
                   f"{abs(dy)} {'omhoog' if dy > 0 else 'omlaag'}")
        naam, start = kaart.naam(sx + dx, sy + dy), kaart.naam(sx, sy)
        tekst = f"Start bij S {'in' if kaart.assen else 'op'} {start}. Ga {stappen}. Zet een kruisje waar je uitkomt."
        return Vraag(self.id, f"{self.id}:{soort}:{start}:{dx}:{dy}", tekst, naam, data=d, model=kaart, invoer="coord")

    def lees_vraag(self, v, tekst):
        punt = lees_coord(v.model, tekst)
        return v.model.naam(*punt) if punt else None

    def uitleg(self, v):
        d, kaart = v.data, v.model
        if "dx" in d:
            dx, dy = d["dx"], d["dy"]
            return [f"Vanuit {kaart.naam(d['sx'], d['sy'])}: eerst {abs(dx)} naar {'rechts' if dx > 0 else 'links'}, "
                    f"dan {abs(dy)} {'omhoog' if dy > 0 else 'omlaag'}.",
                    f"Je komt uit op {v.antwoord}."]
        if kaart.assen:
            return [f"Eerst x (naar rechts of links): {fmt_geheel(d['x'])}, dan y (naar boven of onder): "
                    f"{fmt_geheel(d['y'])}.", f"Het punt is {v.antwoord}. Eerst door de gang, dan de trap op!"]
        return [f"Eerst de kolom (de letter onderaan): {v.antwoord[0]}, dan de rij (het getal links): {d['y']}.",
                f"{'De schat ligt' if v.data['soort'].endswith('aflezen') else 'Het kruisje komt'} op {v.antwoord}. Rij 1 staat onderaan."]

    def tip(self, v):
        if "dx" in v.data:
            return "Zet je vinger op S en tel de vakjes: eerst naar rechts of links, dan omhoog of omlaag."
        if v.model.assen:
            return "Eerst x (horizontaal, naar rechts +), dan y (verticaal, naar boven +)."
        return "Eerst de letter (kolom, onderaan), dan het getal (rij, links). Rij 1 staat onderaan."

    def diagnose(self, v, getal):
        if getal is None or getal == v.antwoord:
            return None
        kaart, d = v.model, v.data
        punt = lees_coord(kaart, getal)
        if punt is None:
            return None
        if "dx" in d:  # de route
            if punt == (d["sx"] + d["dy"], d["sy"] + d["dx"]):
                return "route_verwisseld", "Je wisselde de stappen om: eerst naar rechts of links, dan omhoog of omlaag."
            if punt == (d["sx"] - d["dx"], d["sy"] + d["dy"]) or punt == (d["sx"] + d["dx"], d["sy"] - d["dy"]):
                return "route_richting", "Eén richting klopt niet: rechts is →, links is ←, omhoog is ↑, omlaag is ↓."
            return None
        if punt == (d["y"], d["x"]):
            return "coord_omgewisseld", ("Je wisselde x en y om. Eerst x (horizontaal), dan y (verticaal)."
                                         if kaart.assen else "Je wisselde kolom en rij om. Eerst de letter, dan het getal.")
        if not kaart.assen and punt == (d["x"], kaart.rijen + 1 - d["y"]):
            return "rij_van_boven", "Je telde de rijen van boven. Rij 1 staat onderaan."
        return None


# ---- schaal ------------------------------------------------------------------------------------------------

def schaal_tekst(n):
    return f"1 : {fmt(D(n))}"


class Schaal(_Meetkunde):
    id = "wiskunde.meetkunde.schaal"
    naam = "Schaal"
    spiek_kop = "SCHAAL"
    omschrijving = "kaart en werkelijkheid: 1 : 1000"
    denkfouten = {"schaal_niet_omgezet": "cm niet omgezet naar m of km (of omgekeerd)",
                  "schaal_omgekeerd": "gedeeld in plaats van vermenigvuldigd (of omgekeerd)"}

    def maak_met(self, p, rng, data=None):
        soort = self.soort(p, rng, data)
        schaal = rng.choice(p["schalen"])
        return self._vraag(soort, schaal, rng.choice(self.CM))

    CM = range(2, 13)      # zo lang is de weg op de kaart

    def _vraag(self, soort, schaal, cm):
        eenheid, per = ("km", 100000) if schaal >= 50000 else ("m", 100)
        echt = D(cm * schaal) / per  # in m of km
        d = {"soort": soort, "onderwerp": soort, "schaal": schaal, "cm": cm, "eenheid": eenheid, "per": per}
        if soort == "naar_echt":
            return Vraag(self.id, f"{self.id}:naar_echt:{schaal}:{cm}",
                         f"Een kaart heeft schaal {schaal_tekst(schaal)}. Een weg is er {cm} cm lang. "
                         f"Hoe lang is de weg in het echt (in {eenheid})?", echt, eenheid=eenheid, data=d)
        if soort == "naar_kaart":
            return Vraag(self.id, f"{self.id}:naar_kaart:{schaal}:{cm}",
                         f"Een weg is in het echt {fmt(echt)} {eenheid} lang. Hoeveel cm is dat op een kaart met "
                         f"schaal {schaal_tekst(schaal)}?", D(cm), eenheid="cm", data=d)
        return Vraag(self.id, f"{self.id}:schaal_zoeken:{schaal}:{cm}",
                     f"Op een kaart is {cm} cm in het echt {fmt(echt)} {eenheid}. Wat is de schaal? "
                     + ander_voorbeeld("(typ bv. 1:500)", schaal_tekst(schaal)),
                     D(schaal), data=d, verwacht_tekst=schaal_tekst(schaal))

    def les_speel(self, v, p):
        s, schaal, cm, per = (v.data[k] for k in ("soort", "schaal", "cm", "per"))
        schalen, maak = sorted(p["schalen"]), lambda schaal, cm: self._vraag(s, schaal, cm)
        if s == "naar_echt":
            return ("Zoek eens: wat gebeurt er met de weg in het echt als het getal van de schaal 2 keer zo groot wordt?",
                    [Draai(schalen, schaal, lambda w: maak(w, cm)), Draai(self.CM, cm, lambda w: maak(schaal, w))])
        echt = D(cm * schaal) / per
        if s == "naar_kaart":       # de weg in het echt blijft als het kan
            return ("Zoek eens: op welke kaart is dezelfde weg het langst?",
                    [Draai([D(x * schaal) / per for x in self.CM], echt, lambda w: maak(schaal, int(w * per / schaal))),
                     Draai(schalen, schaal, lambda w: maak(w, dichtste(self.CM, D(cm * schaal) / w)))])
        return ("Zoek eens: vind 2 keer dezelfde schaal, met andere getallen.",
                [Draai(self.CM, cm, lambda w: maak(schaal, w)),
                 Draai(schalen, schaal, lambda w: maak(w, cm), fmt(echt))])     # van m naar km: daarom de schaal, niet de weg

    les = {"naar_echt": ("Van de kaart naar het echt", "4 cm op 1 : 200"),
           "naar_kaart": ("Van het echt naar de kaart", "8 m op 1 : 200"),
           "schaal_zoeken": ("Zoek de schaal", "4 cm is in het echt 8 m")}
    steun = {"naar_echt": "Hoeveel is 1 cm op de kaart in het echt? Kijk daarna naar de eenheid.",
             "naar_kaart": "Zet het echt eerst om in cm. Hoeveel keer kleiner is het op de kaart?",
             "schaal_zoeken": "Zet eerst alles om in cm. Hoeveel is dan 1 cm op de kaart?"}

    les_getekend = ("naar_echt",)

    def les_tekening(self, v):
        return Harmonica.voor(v.data["schaal"], v.data["cm"]) if v.data["per"] == 100 else None

    def les_uitleg(self, v, regels):
        d = v.data
        omzetten = f"Zet om naar {'cm' if d['soort'] != 'naar_echt' else d['eenheid']}: 1 {d['eenheid']} is {fmt_groot(D(d['per']))} cm."
        if d["soort"] == "naar_echt":
            return [f"Elke cm op de kaart is {fmt_groot(D(d['schaal']))} cm in het echt: maal.", omzetten]
        if d["soort"] == "naar_kaart":
            return [omzetten, f"Elke {fmt_groot(D(d['schaal']))} cm in het echt is 1 cm op de kaart: gedeeld door."]
        return [omzetten, "Hoeveel cm in het echt is 1 cm op de kaart? Gedeeld door."]

    klad = "ja"

    def oplossing(self, v):
        d = v.data
        n, cm, e = d["schaal"], d["cm"], d["eenheid"]
        echt_cm = cm * n
        echt = fmt(D(echt_cm) / d["per"])
        if d["soort"] == "naar_echt":
            return oplossing_van(f"{cm} × {n} = {echt_cm}", f"{echt_cm} cm = {echt} {e}")
        if d["soort"] == "naar_kaart":
            return oplossing_van(f"{echt} {e} = {echt_cm} cm", f"{echt_cm} : {n} = {cm}")
        return oplossing_van(f"{echt} {e} = {echt_cm} cm", f"{echt_cm} : {cm} = {n}")

    def lees(self, tekst):
        t = (tekst or "").replace(" ", "")
        t = t[2:] if t.startswith("1:") else t
        return lees_getal(t)

    def uitleg(self, v):
        d = v.data
        n, cm, e = d["schaal"], d["cm"], d["eenheid"]
        echt_cm = cm * n
        omzet = f"{fmt(D(echt_cm))} cm = {fmt(D(echt_cm) / d['per'])} {e}"
        if d["soort"] == "naar_echt":
            return [f"{schaal_tekst(n)}: 1 cm op de kaart is {fmt(D(n))} cm in het echt.",
                    f"{cm} × {fmt(D(n))} = {omzet}."]
        if d["soort"] == "naar_kaart":
            return [f"Zet eerst om naar cm: {fmt(D(echt_cm) / d['per'])} {e} = {fmt(D(echt_cm))} cm.",
                    f"Deel door {fmt(D(n))}: {fmt(D(echt_cm))} : {fmt(D(n))} = {cm} cm op de kaart."]
        return [f"Zet om naar cm: {fmt(D(echt_cm) / d['per'])} {e} = {fmt(D(echt_cm))} cm.",
                f"{fmt(D(echt_cm))} : {cm} = {fmt(D(n))}, dus 1 cm op de kaart = {fmt(D(n))} cm: {schaal_tekst(n)}."]

    def tip(self, v):
        schaal = v.data["schaal"]
        if v.data["soort"] == "schaal_zoeken":    # het kind zoekt de schaal: een andere tonen
            schaal = 200 if schaal == 1000 else 1000
        return f"{schaal_tekst(schaal)} betekent: 1 cm op de kaart = {fmt(D(schaal))} cm in het echt."

    def diagnose(self, v, getal):
        if getal is None or getal == v.antwoord:
            return None
        d = v.data
        n, cm, per = D(d["schaal"]), D(d["cm"]), d["per"]
        if d["soort"] == "naar_echt":
            if getal == cm * n:
                return "schaal_niet_omgezet", f"Dat zijn cm. Zet nog om naar {d['eenheid']}."
            if getal in (cm / n, cm / n / per):
                return "schaal_omgekeerd", "Je deelde. In het echt is alles groter: vermenigvuldig met de schaal."
        elif d["soort"] == "naar_kaart":
            if getal == cm / per or getal == cm * per:
                return "schaal_niet_omgezet", f"Zet eerst de {d['eenheid']} om naar cm."
            if getal == cm * n * n:
                return "schaal_omgekeerd", "Op de kaart is alles kleiner: deel door de schaal."
        elif getal in (n / per, n * per):
            return "schaal_niet_omgezet", "Zet eerst alles om naar cm."
        return None


ROOSTER = Rooster()
FORMULES = Formules()
HOEKEN = Hoeken()
COORDINATEN = Coordinaten()
SCHAAL = Schaal()
ALLE = [ROOSTER, FORMULES, HOEKEN, COORDINATEN, SCHAAL]
