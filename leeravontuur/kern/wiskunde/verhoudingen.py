"""Vraagstukken › Verhoudingen (W4, 0.49): de verhoudingstabel aanvullen (bouwsteen B4, de invultabel), de regel van
drie, recht of omgekeerd evenredig, gelijke verhoudingen (2 : 5 = 6 : ?) en verhoudingsgewijs vergelijken.
"""

from decimal import Decimal
from typing import NamedTuple

from ..getal import fmt, lees_getal
from ..klad import oplossing_van
from ..modellen import Invultabel, invul_tekst, invul_waarden, meerkeuze
from ..onderwerp import Onderwerp, Vraag
from ..werkwijze import hoofdletter
from .les_regels import MetRegels
from .procenten import geld
from .vraagstukken import _naam

D = Decimal

SOORTEN = ("tabel", "regel_van_drie", "soort_evenredig", "gelijke_verhouding", "relatief")
KEUZE = ("soort_evenredig", "relatief")  # meerkeuze: geen klad


class Tabel(NamedTuple):
    """Een verhoudingstabel. De koppen zijn kort (de tabel moet in het vak passen). `hoogste` is verplicht: hoeveel er onder hoogstens bij 1
    boven hoort (€ 4 voor een schrift, geen € 9)."""
    boven: str
    onder: str
    eenheid: str
    hoogste: int


class Drie(NamedTuple):
    """Een zin voor de regel van drie: zin met {a} {x}, vraag met {b}, eenheid van het antwoord, 1 en meer in de uitleg. Verplicht: `per`
    (wat bij 1 kan horen) en `hoogste` (het grootste aantal dat nog echt kan: niemand fietst 12 uur)."""
    zin: str
    vraag: str
    eenheid: str
    een_meer: tuple
    per: list
    hoogste: int


TABELLEN = [Tabel("pakjes", "koekjes", "", 9), Tabel("schriften", "prijs (€)", "euro", 4), Tabel("minuten", "liter", "liter", 9),
            Tabel("kinderen", "knikkers", "", 9), Tabel("kg appels", "prijs (€)", "euro", 4), Tabel("dozen", "eieren", "", 9)]
KOMMA_PRIJZEN = [D("1.5"), D("2.5"), D("0.5"), D("1.25"), D("0.75"), D("3.5")]
PRIJZEN = [D(k) for k in range(1, 5)] + KOMMA_PRIJZEN

DRIE = [Drie("Voor {a} kg appels betaal je € {x}.", "Hoeveel betaal je voor {b} kg?", "euro", ("kg", "kg"), PRIJZEN, 12),
        Drie("Voor {a} schriften betaal je € {x}.", "Hoeveel betaal je voor {b} schriften?", "euro",
             ("schrift", "schriften"), PRIJZEN, 12),
        Drie("Voor {a} personen heb je {x} g bloem nodig.", "Hoeveel gram bloem heb je nodig voor {b} personen?", "g",
             ("persoon", "personen"), [D(k) for k in (25, 50, 75, 100, 125)], 12),
        Drie("{wie} fietst {x} km in {a} uur (altijd even snel).", "Hoeveel km fietst {wie} in {b} uur?", "km",
             ("uur", "uur"), [D(k) for k in (12, 14, 15, 16, 18, 20)], 6),
        Drie("{a} liter limonade kost € {x}.", "Hoeveel kost {b} liter?", "euro", ("liter", "liter"), PRIJZEN, 12)]

RECHT, OMGEKEERD, GEEN = ("recht evenredig (2 keer meer → 2 keer meer)",
                          "omgekeerd evenredig (2 keer meer → 2 keer minder)",
                          "niet evenredig")
SITUATIES = {
    RECHT: ["het aantal schriften dat je koopt en de prijs die je betaalt",
            "het aantal personen en de hoeveelheid bloem in een recept",
            "hoe lang je fietst (altijd even snel) en hoe ver je komt",
            "het aantal pakjes koekjes en het aantal koekjes"],
    OMGEKEERD: ["het aantal schilders en de tijd om dezelfde muur te schilderen",
                "hoe snel een auto rijdt en de tijd voor dezelfde rit",
                "het aantal kinderen dat een zak snoep deelt en wat elk kind krijgt",
                "het aantal kranen dat een zwembad vult en de tijd tot het vol is"],
    GEEN: ["je leeftijd en je lengte",
           "je schoenmaat en je punten voor wiskunde",
           "de temperatuur buiten en het aantal leerlingen in de klas",
           "het aantal bladzijden van een boek en de prijs van het boek"],
}

# verhoudingsgewijs: (groep 1, groep 2, zin met {g} {a} {n}, vraag, "evenveel"); samen hoogstens 2 regels
RELATIEF = [("kamp A", "kamp B", "{g}: {a} meisjes, {n} kinderen.", "Waar zijn verhoudingsgewijs meer meisjes?",
             "evenveel"),
            ("Lies", "Omar", "{g}: {a} keer raak op {n} schoten.", "Wie schoot verhoudingsgewijs het best?",
             "even goed"),
            ("zak A", "zak B", "{g}: {a} rode op {n} snoepjes.", "Waar zijn er verhoudingsgewijs meer rode?",
             "evenveel")]
RELATIEF_N = [12, 16, 20, 24, 25, 30, 40, 50]
RELATIEF_PCT = [20, 25, 40, 50, 60, 75, 80]

SPIEKBRIEF = [
    ("VERHOUDINGSTABEL", "accent"),
    ("  In elke kolom hoort onder = boven × hetzelfde getal.", ""),
    ("  schriften   1   3   5        Hier: onder = boven × 2.", ""),
    ("  prijs (€)   2   6  10", ""),
    ("  Van kolom naar kolom: × of : (nooit + of −).", ""),
    ("", ""),
    ("REGEL VAN DRIE", "accent"),
    ("  Eerst naar 1, dan naar het gevraagde.", ""),
    ("  4 kg = € 6  →  1 kg = 6 : 4 = € 1,50  →  6 kg = 6 × 1,50 = € 9", ""),
    ("", ""),
    ("RECHT OF OMGEKEERD EVENREDIG", "accent"),
    ("  recht: 2 keer meer → 2 keer meer (schriften en prijs)", ""),
    ("  omgekeerd: 2 keer meer → 2 keer minder (schilders en tijd)", ""),
    ("", ""),
    ("GELIJKE VERHOUDINGEN", "accent"),
    ("  2 : 5 = 6 : 15   (links en rechts allebei × 3)", ""),
    ("", ""),
    ("VERHOUDINGSGEWIJS VERGELIJKEN", "accent"),
    ("  Maak er een procent van: 12 van de 24 = 50 %, 10 van de 16 = 62,5 %.", ""),
]


def _getal(x, eenheid=""):
    return f"€ {geld(x)}" if eenheid == "euro" else f"{fmt(x)}" + (f" {eenheid}" if eenheid else "")


class Verhoudingen(MetRegels, Onderwerp):
    id = "wiskunde.vraagstukken.verhoudingen"
    les = {"tabel": ("De verhoudingstabel", "1 → 2, 3 → 6"), "regel_van_drie": ("De regel van drie", "4 kg = € 6, en 6 kg?"),
           "gelijke_verhouding": ("Gelijke verhoudingen", "2 : 5 = 6 : ?"), "soort_evenredig": ("Recht of omgekeerd", "schilders en tijd"),
           "relatief": ("Verhoudingsgewijs", "12 van de 24")}
    steun = {"tabel": "Welke kolom is helemaal ingevuld? Maal hoeveel is het van boven naar onder?",
             "regel_van_drie": "Hoeveel is het voor 1? En dan voor het gevraagde aantal?",
             "gelijke_verhouding": "Welk paar ken je helemaal? Maal hoeveel is het van links naar rechts?",
             "soort_evenredig": "Het ene wordt 2 keer groter. Wat gebeurt er met het andere?",
             "relatief": "Hoeveel is dat op 100?"}
    naam = "Verhoudingen"
    spiek_kop = "VERHOUDINGSTABEL"
    omschrijving = "verhoudingstabel, regel van drie, recht en omgekeerd evenredig"
    denkfouten = {"vh_optellen": "bij een verhouding opgeteld in plaats van vermenigvuldigd",
                  "vh_omgekeerd": "recht en omgekeerd evenredig verwisseld (gedeeld waar het maal moest, of omgekeerd)"}
    klad = "ja"
    vast = ("soort",)

    def les_vraag(self, v):
        """Bij de tabel horen haar 2 rijen, met een ? in elk leeg vakje."""
        if v.data["soort"] != "tabel":
            return super().les_vraag(v)
        return "     ".join(f"{kop}: " + " · ".join("?" if cel is None else cel for cel in rij) for kop, rij in zip(v.model.koppen, v.model.rijen))

    # ---- de verhoudingstabel (invultabel) ----------------------------------------------------------------------
    def _tabel(self, p, rng):
        boven, onder, eenheid, hoogste = rng.choice(TABELLEN)
        komma = eenheid == "euro" and rng.random() < p.get("komma", 0)
        r = rng.choice(KOMMA_PRIJZEN) if komma else D(rng.randint(2, hoogste))
        u = 1 if komma else rng.choice([1, 1, 2, 3])
        maal = sorted(rng.sample([1, 2, 3, 4, 5, 6, 10], 4))
        tops = [D(u * m) for m in maal]
        bodems = [t * r for t in tops]
        n_leeg = rng.choice([2, 3])
        kolommen = rng.sample(range(1, 4), n_leeg)  # de eerste kolom staat er helemaal
        leeg = {k: rng.choice([0, 1]) if p.get("terug") else 1 for k in kolommen}
        if 0 not in leeg.values() and p.get("terug") and rng.random() < 0.5:
            leeg[kolommen[0]] = 0  # ook eens boven invullen (terugrekenen: delen)
        prijs = geld if eenheid == "euro" else fmt
        rijen = [[None if leeg.get(k) == 0 else fmt(t) for k, t in enumerate(tops)],
                 [None if leeg.get(k) == 1 else prijs(b) for k, b in enumerate(bodems)]]
        model = Invultabel([boven, onder], rijen)
        leeg = [(tops[k], fmt) if rij == 0 else (bodems[k], prijs) for rij, k in model.lege()]
        d = {"soort": "tabel", "koppen": [boven, onder], "boven": [str(t) for t in tops],
             "onder": [str(b) for b in bodems], "r": str(r), "leeg": [[rij, k] for rij, k in model.lege()],
             "onderwerp": "tabel", "klad": "nee"}
        tekst = "Vul de verhoudingstabel aan."
        return Vraag(self.id, f"{self.id}:tabel:{boven}:{'/'.join(map(fmt, tops))}x{fmt(r)}:"
                              f"{'/'.join(f'{a}{b}' for a, b in model.lege())}",
                     tekst, invul_tekst([fmt(x) for x, _ in leeg]), invoer="invultabel", model=model, data=d,
                     verwacht_tekst=invul_tekst([hoe(x) for x, hoe in leeg]))

    # ---- de regel van drie --------------------------------------------------------------------------------------
    def _regel_van_drie(self, p, rng):
        zin, vraag, eenheid, (een, meer), per_een, hoogste = rng.choice(DRIE)
        a = rng.randint(2, min(8, hoogste))
        b = rng.choice([n for n in range(2, hoogste + 1) if n != a and n % a])  # niet gewoon een veelvoud: via 1
        per = rng.choice(per_een)
        x, antwoord = per * a, per * b
        wie = _naam(rng)
        tekst = f"{zin} {vraag}".format(a=a, b=b, x=geld(x) if eenheid == "euro" else fmt(x), wie=wie)
        d = {"soort": "regel_van_drie", "a": a, "b": b, "x": str(x), "per": str(per), "eenheid": eenheid,
             "een": een, "meer": meer, "onderwerp": "regel_van_drie"}
        return Vraag(self.id, f"{self.id}:regel_van_drie:{a}:{fmt(x)}:{b}", tekst, antwoord, eenheid=eenheid,
                     data=d, verwacht_tekst=f"{geld(antwoord)} euro" if eenheid == "euro" else "")

    # ---- recht of omgekeerd evenredig (meerkeuze) ---------------------------------------------------------------
    def _soort_evenredig(self, p, rng):
        juist = rng.choice([RECHT, OMGEKEERD, GEEN])
        situatie = rng.choice(SITUATIES[juist])
        d = {"soort": "soort_evenredig", "situatie": situatie, "juist": juist, "onderwerp": "soort_evenredig",
             "klad": "nee"}
        return Vraag(self.id, f"{self.id}:soort_evenredig:{situatie}", f"Welk verband is er tussen {situatie}?",
                     invoer="meerkeuze", data=d, **meerkeuze([RECHT, OMGEKEERD, GEEN], juist))

    # ---- gelijke verhoudingen -----------------------------------------------------------------------------------
    def _gelijke_verhouding(self, p, rng):
        while True:
            a, b = rng.randint(1, 9), rng.randint(2, 12)
            if a != b and _ggd(a, b) == 1:
                break
        k = rng.randint(2, 6)
        getallen = [a, b, a * k, b * k]
        gat = rng.choice([1, 3, 3, 2])  # meestal het laatste getal
        teksten = [str(g) if i != gat else "?" for i, g in enumerate(getallen)]
        d = {"soort": "gelijke_verhouding", "getallen": getallen, "gat": gat, "k": k,
             "onderwerp": "gelijke_verhouding"}
        tekst = f"Vul aan: {teksten[0]} : {teksten[1]} = {teksten[2]} : {teksten[3]}"
        return Vraag(self.id, f"{self.id}:gelijke_verhouding:{'/'.join(teksten)}", tekst, D(getallen[gat]), data=d)

    # ---- verhoudingsgewijs vergelijken (meerkeuze) --------------------------------------------------------------
    def _relatief(self, p, rng):
        g1, g2, zin, vraag, gelijk = rng.choice(RELATIEF)
        for _ in range(500):
            n1, n2 = rng.sample(RELATIEF_N, 2)
            p1, p2 = rng.choice(RELATIEF_PCT), rng.choice(RELATIEF_PCT)
            a1, a2 = D(n1 * p1) / 100, D(n2 * p2) / 100
            if a1 != int(a1) or a2 != int(a2):
                continue
            val = rng.random()
            if val < 0.15 and p1 == p2 and a1 != a2:
                break  # evenveel, ook al zijn het andere aantallen
            if val >= 0.15 and p1 != p2 and (a1 > a2) == (p1 < p2):
                break  # de valkuil: meer, maar verhoudingsgewijs minder
        juist = gelijk if p1 == p2 else g1 if p1 > p2 else g2
        tekst = " ".join([hoofdletter(zin.format(g=g1, a=int(a1), n=n1)), hoofdletter(zin.format(g=g2, a=int(a2), n=n2)), vraag])
        d = {"soort": "relatief", "groepen": [g1, g2], "a": [int(a1), int(a2)], "n": [n1, n2], "pct": [p1, p2],
             "onderwerp": "relatief", "klad": "nee"}
        return Vraag(self.id, f"{self.id}:relatief:{int(a1)}/{n1}:{int(a2)}/{n2}:{g1}", tekst, invoer="meerkeuze",
                     data=d, **meerkeuze([g1, g2, gelijk], juist))

    # ---- nakijken en uitleg -------------------------------------------------------------------------------------
    def lees(self, tekst):
        return super().lees((tekst or "").replace("€", "").strip())

    def diagnose(self, v, getal):
        if getal is None or getal == v.antwoord:
            return None
        d, s = v.data, v.data["soort"]
        if s == "tabel":
            return self._diagnose_tabel(v, getal)
        if s == "regel_van_drie":
            a, b, x = d["a"], d["b"], D(d["x"])
            if getal == x + (b - a):
                erbij = f"Je telde {b - a} bij." if b > a else f"Je trok {a - b} af."
                return "vh_optellen", f"{erbij} Zo werkt het hier niet: reken eerst uit voor 1, en dan × {b}."
            if getal == x * a / b:
                return "vh_omgekeerd", (f"{b} is meer dan {a}: het antwoord moet groter worden, niet kleiner." if b > a else
                                        f"{b} is minder dan {a}: het antwoord moet kleiner worden, niet groter.")
            return None
        if s == "gelijke_verhouding":
            g, gat = d["getallen"], d["gat"]
            j = gat ^ 1  # het getal ernaast; i ^ 2 = hetzelfde getal aan de andere kant van =
            if getal == g[gat ^ 2] + g[j] - g[j ^ 2]:  # het verschil overgenomen in plaats van de factor
                return "vh_optellen", "Bij gelijke verhoudingen vermenigvuldig je links en rechts met hetzelfde getal."
            return None
        if s == "soort_evenredig":
            if {getal, v.antwoord} == {RECHT, OMGEKEERD}:
                return "vh_omgekeerd", ("Recht: 2 keer meer geeft 2 keer meer. Omgekeerd: 2 keer meer geeft 2 keer "
                                        "minder.")
            return None
        return None

    def _diagnose_tabel(self, v, getal):
        d = v.data
        juist, gegeven = invul_waarden(v.antwoord), invul_waarden(getal)
        if len(gegeven) != len(juist):
            return None
        tops, bodems, r = [D(t) for t in d["boven"]], [D(b) for b in d["onder"]], D(d["r"])
        optel = omgekeerd = False
        for (rij, k), g, j in zip(d["leeg"], gegeven, juist):
            if g == j:
                continue
            g = lees_getal(g)
            if g is None:
                continue
            if rij == 1:
                optel |= g == bodems[0] + (tops[k] - tops[0])
                omgekeerd |= g == tops[k] / r
            else:
                optel |= g == tops[0] + (bodems[k] - bodems[0])
                omgekeerd |= g == bodems[k] * r
        if optel:
            return "vh_optellen", "In een verhoudingstabel tel je niet op: je doet in elke kolom × of : hetzelfde getal."
        if omgekeerd:
            return "vh_omgekeerd", f"Van boven naar onder is het × {fmt(r)}, van onder naar boven : {fmt(r)}."
        return None

    def uitleg(self, v):
        d, s = v.data, v.data["soort"]
        if s == "tabel":
            r, prijs = D(d["r"]), geld if "€" in d["koppen"][1] else fmt
            uit = [f"In elke kolom is onder = boven × {prijs(r)} (eerste kolom: {fmt(D(d['boven'][0]))} × {prijs(r)} = "
                   f"{prijs(D(d['onder'][0]))})."]
            for rij, k in d["leeg"]:
                t, b = D(d["boven"][k]), D(d["onder"][k])
                uit.append(f"{fmt(t)} × {prijs(r)} = {prijs(b)}" if rij == 1 else f"{prijs(b)} : {prijs(r)} = {fmt(t)}")
            return [uit[0], "   ".join(uit[1:])]
        if s == "regel_van_drie":
            a, b, x, per, e = d["a"], d["b"], D(d["x"]), D(d["per"]), d["eenheid"]
            een, meer = d.get("een", ""), d.get("meer", "")
            return [f"Eerst naar 1 {een}: {_getal(x, e)} : {a} = {_getal(per, e)}.",
                    f"Dan naar {b} {meer}: {b} × {_getal(per, e)} = {_getal(v.antwoord, e)}."]
        if s == "gelijke_verhouding":
            g, k = d["getallen"], d["k"]
            return [f"{g[0]} × {k} = {g[2]} en {g[1]} × {k} = {g[3]}: links en rechts × {k}.",
                    f"{g[0]} : {g[1]} = {g[2]} : {g[3]}"]
        if s == "soort_evenredig":
            uitleg = {RECHT: "Neemt het ene 2 keer toe, dan het andere ook 2 keer: recht evenredig.",
                      OMGEKEERD: "Neemt het ene 2 keer toe, dan wordt het andere 2 keer kleiner: omgekeerd evenredig.",
                      GEEN: "Het ene hangt niet op een vaste manier af van het andere: niet evenredig."}
            return [uitleg[d["juist"]]]
        g, a, n, pct = d["groepen"], d["a"], d["n"], d["pct"]
        return [f"{hoofdletter(g[0])}: {a[0]} van de {n[0]} = {pct[0]} %. {hoofdletter(g[1])}: {a[1]} van de {n[1]} = {pct[1]} %.",
                "Kijk niet naar het aantal, maar naar het deel van het geheel (de breuk of het procent)."]

    def oplossing(self, v):
        d, s = v.data, v.data["soort"]
        if s == "regel_van_drie":
            return oplossing_van(f"{fmt(D(d['x']))} : {d['a']} = {fmt(D(d['per']))}",
                                 f"{fmt(D(d['per']))} × {d['b']} = {fmt(v.antwoord)}")
        if s == "gelijke_verhouding":
            g, gat, k = d["getallen"], d["gat"], d["k"]
            if gat in (2, 3):
                bekend = 0 if gat == 3 else 1
                return oplossing_van(f"{g[bekend + 2]} : {g[bekend]} = {k}", f"{g[gat - 2]} × {k} = {g[gat]}")
            bekend = 2 if gat == 1 else 3
            return oplossing_van(f"{g[bekend]} : {g[bekend - 2]} = {k}", f"{g[gat + 2]} : {k} = {g[gat]}")
        return None

    def tip(self, v):
        s = v.data["soort"]
        if s == "tabel":
            return "Kijk naar de eerste kolom: met welk getal moet je boven vermenigvuldigen om onder te krijgen?"
        if s == "regel_van_drie":
            return "Reken eerst uit hoeveel het is voor 1 (delen), dan voor het gevraagde aantal (vermenigvuldigen)."
        if s == "gelijke_verhouding":
            return "Met welk getal vermenigvuldig je links om rechts te krijgen? Doe dat ook met het andere getal."
        if s == "soort_evenredig":
            return "Stel je voor dat het ene 2 keer zo groot wordt. Wat gebeurt er dan met het andere?"
        return "Maak van elk een procent (of een breuk) en vergelijk die."

    def spiekbrief(self):
        return SPIEKBRIEF

    def kop_op_spiekbrief(self, v):
        return {"tabel": "VERHOUDINGSTABEL", "regel_van_drie": "REGEL VAN DRIE",
                "soort_evenredig": "RECHT OF OMGEKEERD EVENREDIG", "gelijke_verhouding": "GELIJKE VERHOUDINGEN",
                "relatief": "VERHOUDINGSGEWIJS VERGELIJKEN"}.get(v.data.get("soort"), self.spiek_kop)


def _ggd(a, b):
    while b:
        a, b = b, a % b
    return a


VERHOUDINGEN = Verhoudingen()
