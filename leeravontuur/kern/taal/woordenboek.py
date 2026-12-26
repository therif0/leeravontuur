"""Woordenschat › Alfabet en woordenboek (Taal T11, 0.65; werk/taal/klanken-alfabet.md en betekenisrelaties.md).
Zonder curses. Drie soorten vragen:
- orden:     4 woorden in de volgorde van het alfabet zetten (de ordenlijst in een kolom). `gelijk` = hoeveel eerste
             letters de woorden delen: 0 (een andere eerste letter, L3), 1 (L3), 2 (L4), 3 of meer (L5–L6, met een
             woord dat het begin is van een ander: bal, balk);
             een herhaling houdt `gelijk` en kiest andere woorden;
- tussen:    tussen welke twee trefwoorden staat het woord in het woordenboek? (een meerkeuze met 4 paren, op
             alfabet; het woord heeft altijd een trefwoord voor en na zich);
- trefwoord: welk woord zoek je op voor ‘liep’, ‘katten’, ‘huisje’, ‘mooiste’? (kaartjes uit de lijst).
De woorden (inhoud/taal/woordenschat/woordenboek.json) hebben alleen de letters a–z, zonder ij of y: zo ligt de
volgorde altijd vast (sommige woordenboeken zetten ij bij de y).
"""

import functools
import json
import random

from ..getal import rang
from ..kaart_les import met_les
from ..kaartjes import PAD, TEKEN, Kaartjes
from ..modellen import Ordenlijst, meerkeuze, orden_tekst
from ..onderwerp import Vraag
from . import zinnen_les as ZL

LIJST = "taal/woordenschat/woordenboek.json"
GEMAAKT = ("orden", "tussen")   # de soorten die niet uit een kaartje komen


@functools.lru_cache(maxsize=None)
def groepen():
    """De groepen woorden met dezelfde eerste letters (gesorteerd), als tuple."""
    return tuple(json.loads((PAD / LIJST).read_text(encoding="utf-8"))["groepen"])


def waarom(a, b):
    """Waarom a vóór b komt in het alfabet (a < b)."""
    if b.startswith(a):
        return f"‘{a}’ is het begin van ‘{b}’: het kortste woord komt eerst."
    i = next(i for i, (x, y) in enumerate(zip(a, b)) if x != y)
    return f"‘{a}’ voor ‘{b}’: de {rang(i + 1)} letter beslist, {a[i]} komt voor {b[i]}."


def gedeeld(a, b):
    """Hoeveel eerste letters a en b delen."""
    n = 0
    while n < min(len(a), len(b)) and a[n] == b[n]:
        n += 1
    return n


def _woorden(tekst):
    """De woorden van een volgorde: "bal / bank / beer" en "bal, bank, beer" zijn gelijk."""
    return [w for w in (tekst or "").replace(",", " ").replace(TEKEN, " ").lower().split()]


DENKFOUTEN = {
    "wb_eerste_letter": "de eerste letter niet gevolgd bij alfabetisch ordenen",
    "wb_volgende_letter": "bij gelijke eerste letters niet naar de volgende letter gekeken",
    "wb_kort_eerst": "een woord dat het begin is van een ander woord (bal, balk) niet eerst gezet",
    "wb_tussen": "niet gezien tussen welke 2 trefwoorden een woord in het alfabet past",
    "wb_meervoud": "het meervoud opgezocht in plaats van het enkelvoud",
    "wb_verkleinwoord": "het verkleinwoord opgezocht in plaats van het woord zonder -je",
    "wb_werkwoord": "een vervoegde vorm opgezocht in plaats van het hele werkwoord",
    "wb_trap": "een vergelijking (groter, grootst) opgezocht in plaats van de gewone vorm",
    "wb_andere_vorm": "een andere vorm van het woord gekozen in plaats van het trefwoord",
}
TEKST = {
    "wb_eerste_letter": "Kijk naar de eerste letter van elk woord: welke komt eerst in het alfabet?",
    "wb_volgende_letter": "De eerste letters zijn gelijk. Zoek de eerste letter die verschilt en vergelijk die.",
    "wb_kort_eerst": "Is een woord het begin van een ander woord? Dan komt het kortste woord eerst.",
    "wb_tussen": "Je woord komt ná het eerste trefwoord en vóór het tweede. Vergelijk letter per letter.",
    "wb_meervoud": "Dat is het meervoud. In het woordenboek staat een naamwoord in het enkelvoud.",
    "wb_verkleinwoord": "Dat is het verkleinwoord. In het woordenboek staat het woord zonder -je, -tje, -pje of -etje.",
    "wb_werkwoord": "Dat is een vorm van het werkwoord. In het woordenboek staat het hele werkwoord.",
    "wb_trap": "Dat woord vergelijkt (-er, -st). In het woordenboek staat de gewone vorm.",
    "wb_andere_vorm": "Dat is ook een vorm van dat woord, maar niet de vorm die in het woordenboek staat.",
}


@met_les(**ZL.WOORDENBOEK, stappen=ZL.woordenboek, wat="woorden")
class Woordenboek(Kaartjes):
    """Taal › Woordenschat › Alfabet en woordenboek. Het groepje voor herhaling: "wb/orden", "wb/tussen" of
    "wb/<id van een kaartje>"."""
    id = "taal.woordenschat.woordenboek"
    naam = "Alfabet en woordenboek"
    omschrijving = "alfabetisch ordenen, tussen welke trefwoorden, het trefwoord"
    lijst_pad = LIJST
    prefix = "wb"
    denkfouten = DENKFOUTEN
    DENKFOUT_TEKST = TEKST
    vast = ("gelijk",)   # een herhaling: dezelfde moeilijkheid, andere woorden (de juiste volgorde zag het kind al)
    TIPS = {
        "orden": ["Zeg het alfabet op: a b c d e f g h i j k l m n o p q r s t u v w x y z.",
                  "Zijn de eerste letters gelijk? Kijk dan naar de tweede letter, dan de derde …"],
        "tussen": ["Je woord moet in het alfabet tussen de twee trefwoorden passen.",
                   "Vergelijk je woord eerst met het eerste trefwoord, dan met het tweede."],
        "trefwoord": ["In het woordenboek staat elk woord maar één keer, in zijn gewone vorm.",
                      "Een naamwoord: het enkelvoud, zonder -je. Een werkwoord: het hele werkwoord. "
                      "Een vergelijking: de gewone vorm."],
    }
    KOP = {"orden": "ALFABETISCH ORDENEN", "tussen": "HET WOORDENBOEK",
           "trefwoord": "HET TREFWOORD (zo staat een woord in het woordenboek)"}
    SPIEKBRIEF = [
        ("Alfabet en woordenboek", "accent"),
        ("", ""),
        ("ALFABETISCH ORDENEN", "accent"),
        ("  a b c d e f g h i j k l m n o p q r s t u v w x y z", ""),
        ("  Kijk naar de 1ste letter. Gelijk? Dan de 2de letter, enz.", ""),
        ("    aap, arm, auto: a = a, dan p, r, u.", "dim"),
        ("  Is een woord het begin van een ander? Het kortste eerst:", ""),
        ("    hand, handdoek", "dim"),
        ("", ""),
        ("HET WOORDENBOEK", "accent"),
        ("  Bovenaan elke bladzijde: het eerste en het laatste woord.", ""),
        ("  Zoek de twee trefwoorden waar jouw woord tussen past.", ""),
        ("", ""),
        ("HET TREFWOORD (zo staat een woord in het woordenboek)", "accent"),
        ("  meervoud → enkelvoud              stoelen → stoel", ""),
        ("  verkleinwoord → zonder -je        glaasje → glas", ""),
        ("  werkwoord → het hele werkwoord    riep → roepen", ""),
        ("  vergelijking → de gewone vorm     hoogste → hoog", ""),
    ]

    def tekst(self, k):
        """De vraag bij een kaartje (trefwoord); de zin uit de lijst staat erboven."""
        return f"Welk woord zoek je op in het woordenboek voor ‘{k['woord']}’?"

    # ---- kiezen ------------------------------------------------------------------------------------------------
    def kies_onderwerp(self, gewichten, p, rng):
        groepen_, w = [], []
        for s in p["soorten"]:
            if s in GEMAAKT:
                groepen_.append(f"wb/{s}")
                w.append(gewichten.get(f"wb/{s}", 1.0))
            elif s == "trefwoord":   # alle kaartjes samen wegen zoveel als één andere soort
                ks = self.kaartjes(p)
                totaal = sum(self.gewicht(k, p) for k in ks) or 1.0
                for k in ks:
                    groepen_.append(f"wb/{k['id']}")
                    w.append(gewichten.get(f"wb/{k['id']}", 1.0) * self.gewicht(k, p) / totaal)
        return {"onderwerp": rng.choices(groepen_, weights=w, k=1)[0]}

    def maak_met(self, p, rng, data=None):
        data = data or {}
        groep = data.get("onderwerp") or ""
        soort = groep.partition("/")[2]
        if soort not in p["soorten"] and not (groep.startswith("wb/") and self.kaartje(soort)):
            soort = rng.choice(list(p["soorten"]))
        gelijk = data.get("gelijk")
        if not (isinstance(gelijk, int) and 0 <= gelijk <= 4):
            gelijk = rng.choice(p["gelijk"])
        if soort == "orden":
            return self.orden(p, rng, gelijk)
        if soort == "tussen":
            return self.tussen(p, rng, gelijk)
        if soort == "trefwoord":
            data = {}
        return super().maak_met(p, rng, data)

    def _woorden_van(self, p, rng, gelijk, aantal):
        """aantal woorden die precies `gelijk` eerste letters delen (0: een andere eerste letter), uit dit leerjaar."""
        gs = [g for g in groepen() if g["leerjaar"] <= p["max_leerjaar"]]
        if gelijk == 0:
            eerste = [g for g in gs if len(g["letters"]) == 1]
            return [rng.choice(g["woorden"]) for g in rng.sample(eerste, aantal)]
        passend = [g for g in gs if len(g["letters"]) == gelijk and len(g["woorden"]) >= aantal] or \
                  [g for g in gs if len(g["woorden"]) >= aantal]
        return rng.sample(rng.choice(passend)["woorden"], aantal)

    def orden(self, p, rng, gelijk):
        juist = sorted(self._woorden_van(p, rng, gelijk, 4))
        items = list(juist)
        while items == juist:
            rng.shuffle(items)
        d = {"onderwerp": "wb/orden", "soort": "orden", "woorden": juist, "gelijk": gelijk}
        tekst = "Zet de woorden in de volgorde van het alfabet, zoals in het woordenboek."
        return Vraag(self.id, f"{self.id}:wb/orden:{'/'.join(juist)}", tekst, orden_tekst(juist, TEKEN), "", d,
                     invoer="orden", model=Ordenlijst(items, TEKEN, kolom=True, toon_juist=True))

    def tussen(self, p, rng, gelijk):
        woorden = sorted(self._woorden_van(p, rng, gelijk, 6))
        doel = woorden[rng.randrange(1, 5)]   # altijd een trefwoord vóór en na het woord
        trefwoorden = [w for w in woorden if w != doel]
        bladzijden = [f"{a} – {b}" for a, b in zip(trefwoorden, trefwoorden[1:])]
        i = woorden.index(doel)
        d = {"onderwerp": "wb/tussen", "soort": "tussen", "woorden": woorden, "doel": doel, "gelijk": gelijk}
        tekst = f"In het woordenboek: tussen welke twee trefwoorden staat ‘{doel}’?"
        return Vraag(self.id, f"{self.id}:wb/tussen:{doel}:{'/'.join(woorden)}", tekst, bladzijden[i - 1], "", d,
                     invoer="meerkeuze", **{k: v for k, v in meerkeuze(bladzijden, bladzijden[i - 1]).items()
                                            if k != "antwoord"})

    def onderwerp_van_sleutel(self, sleutel):
        delen = sleutel.split(":")
        if len(delen) >= 3 and delen[0] == self.id and delen[1] in ("wb/orden", "wb/tussen"):
            return delen[1]
        return super().onderwerp_van_sleutel(sleutel)

    # ---- nakijken ----------------------------------------------------------------------------------------------
    def nakijken(self, v, getal):
        if v.data["soort"] == "orden":
            return _woorden(getal) == v.data["woorden"]
        return super().nakijken(v, getal)

    def diagnose(self, v, getal):
        soort = v.data["soort"]
        if soort == "orden":
            code = self.orden_fout(v.data["woorden"], _woorden(getal))
            return (code, TEKST[code]) if code else None
        if soort == "tussen":
            return ("wb_tussen", TEKST["wb_tussen"]) if getal and getal != v.antwoord else None
        return super().diagnose(v, getal)

    @staticmethod
    def orden_fout(juist, gekozen):
        """De denkfout bij de eerste plaats waar de volgorde niet klopt."""
        if sorted(gekozen) != sorted(juist) or gekozen == juist:
            return None
        i = next(i for i, (a, b) in enumerate(zip(gekozen, juist)) if a != b)
        a, b = gekozen[i], juist[i]   # a staat te vroeg: b hoort er
        if a.startswith(b) or b.startswith(a):
            return "wb_kort_eerst"
        return "wb_volgende_letter" if gedeeld(a, b) else "wb_eerste_letter"

    def uitleg(self, v):
        soort = v.data["soort"]
        if soort == "orden":
            ws = v.data["woorden"]
            a, b = max(zip(ws, ws[1:]), key=lambda ab: gedeeld(*ab))   # het moeilijkste paar
            return [f"Zo staan ze in het alfabet: {', '.join(ws)}.", waarom(a, b)]
        if soort == "tussen":
            ws, doel = v.data["woorden"], v.data["doel"]
            i = ws.index(doel)
            a, b = ws[i - 1], ws[i + 1]
            return [f"‘{doel}’ komt na ‘{a}’ en voor ‘{b}’: tussen {a} en {b}.", waarom(a, doel),
                    waarom(doel, b)]
        return super().uitleg(v)

    def tips(self, v):
        return list(self.TIPS.get(v.data["soort"], []))

    def kop_op_spiekbrief(self, v):
        return self.KOP.get(v.data.get("soort"))

    def k(self, v):
        return self.kaartje(v.data.get("id"))

    def les_kaartje(self, v, p):
        """Ordenen en tussen worden gemaakt: die vragen hebben geen kaartje."""
        soort = v.data["soort"]
        if soort not in GEMAAKT:
            return super().les_kaartje(v, p)
        ws = v.data["woorden"]
        if soort == "orden":
            return {"soort": soort, "juist": ws, "waarom": [waarom(a, b) for a, b in zip(ws, ws[1:])]}
        i, doel = ws.index(v.data["doel"]), v.data["doel"]
        return {"soort": soort, "woord": doel, "eerste": ws[i - 1], "gelijk": gedeeld(ws[i - 1], doel), "waarom": [waarom(ws[i - 1], doel)]}


WOORDENBOEK = Woordenboek()
_ = random   # de rng komt altijd van buiten (Onderwerp.maak)
