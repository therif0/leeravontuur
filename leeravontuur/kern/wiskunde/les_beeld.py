"""Kijk en Probeer bij figuren, het rooster, hoeken, de schatkaart, spiegelen, het honderdveld en Breuken zien (kern/beeld_les.py)."""

import math

from ..beeld_les import beeld_van
from ..getal import fmt
from ..kaart_les import bouw, woord
from ..les import met_gat as _r, met_keuze as _k
from ..modellen import KOLOMLETTERS, Breukbalk, Breukbalken, Grondplan, Honderdveld, Kaart, Rasterveld, fmt_geheel, raster_vakjes

JA_NEE = "ja", "nee"


def _keuze(voor, v, uitleg):
    """Het antwoord van een meerkeuzevraag."""
    return _k(voor, v.antwoord, "", uitleg, v.model.opties)


def _ja_nee(voor, ja, uitleg):
    return _k(voor, JA_NEE[not ja], "", uitleg, JA_NEE)


# ---- figuren --------------------------------------------------------------------------------------------------------

FIGUREN = dict(
    lessen={"benoemen": ("Welke figuur is dit?", "zijden en hoeken"), "wie": ("Wie ben ik?", "ik heb 3 zijden …"), "lijnen": ("Evenwijdig of loodrecht", "∥ en ⊥"),
            "ruimte": ("Ribben, zijvlakken, hoekpunten", "een kubus"), "grondplan": ("Een grondplan", "hoeveel blokjes?"),
            "aanzicht": ("Van voren gezien", "de hoogste toren"), "aanzicht_rechts": ("Van rechts gezien", "de hoogste toren")},
    steun={"benoemen": "Tel de zijden. Kijk dan naar de hoeken, en welke zijden even lang zijn.",
           "wie": "Hoeveel zijden zijn het? Wat is er bijzonder aan de zijden of de hoeken?",
           "lijnen": "Verleng de lijnen in gedachten. Komen ze ooit samen? Maken ze dan een rechte hoek?",
           "ruimte": "Wat is het grondvlak? Tel eerst onderaan, dan bovenaan, en dan wat ertussen zit.",
           "grondplan": "Een getal is een toren van zoveel blokjes. Tel rij per rij.",
           "aanzicht": "Kijk kolom per kolom. Welke toren is de hoogste?",
           "aanzicht_rechts": "Kijk rij per rij. Welke toren is de hoogste?",
           "ontvouwing": "Kies één vlak als bodem en vouw de rest omhoog. Komt elk vlak op een eigen plaats?"})
# (zijden, rechte hoeken, hoeveel even lange zijden, hoeveel paar evenwijdige zijden)
VLAK = {"vierkant": (4, "4", "alle 4"), "rechthoek": (4, "4", "niet alle 4"), "ruit": (4, "geen", "alle 4"),
        "parallellogram": (4, "geen", "niet alle 4", "2 paar"), "trapezium": (4, "geen", "niet alle 4", "1 paar"),
        "rechthoekige driehoek": (3, "1"), "gelijkbenige driehoek": (3, "geen", "2"), "gelijkzijdige driehoek": (3, "geen", "alle 3"),
        "vijfhoek": (5,), "zeshoek": (6,)}
RECHT, PAREN = ("geen", "1", "4"), ("1 paar", "2 paar")
LANG = {3: ("2", "alle 3"), 4: ("alle 4", "niet alle 4")}
GRONDVLAK = {"kubus": (4, True), "balk": (4, True), "piramide met een vierkant grondvlak": (4, False), "driezijdig prisma": (3, True),
             "driezijdige piramide": (3, False)}      # (zijden van het grondvlak, zit er bovenaan nog zo een?)
RIJEN = {2: ("achteraan", "vooraan"), 3: ("achteraan", "midden", "vooraan")}


def figuren(v, _p):
    d, s = v.data, v.data["soort"]
    if s in ("benoemen", "wie"):
        zijden, *rest = VLAK[d["figuur"]]
        uit = [_r("zijden: _", "Tel ze één voor één. Begin in een hoek." if s == "benoemen" else "Zoek het getal bij zijden of hoeken: er zijn er evenveel.", zijden)]
        if s == "benoemen" and rest:
            uit.append(_k("rechte hoeken: ", rest[0], "", "Past de hoek van een blad erin?", RECHT))
            uit += [_k("even lange zijden: ", rest[1], "", "Vergelijk de zijden met elkaar.", LANG[zijden])] if rest[1:] else []
            uit += [_k("evenwijdige zijden: ", rest[2], "", "Welke zijden lopen naast elkaar, zonder ooit te snijden?", PAREN)] if rest[2:] else []
        return [*uit, _keuze("het is een ", v, "Bij welke naam past alles wat je vond?")]
    if s == "lijnen":
        snijden = not v.antwoord.startswith("evenwijdig")
        hoek = [_ja_nee("een rechte hoek: ", v.antwoord.startswith("loodrecht"), "Past de hoek van een blad er juist in?")] if snijden else []
        return [_ja_nee("ze snijden elkaar: ", snijden, "Trek de lijnen verder door, zo ver je wil. Komen ze samen?"), *hoek,
                _keuze("dus: ", v, "Nooit samen = evenwijdig. Een rechte hoek = loodrecht.")]
    if s == "ruimte":
        return _ruimte(d["figuur"], d["wat"])
    torens = d["getallen"]
    if s == "grondplan":
        rijen = [_r(f"rij {i}: {' + '.join(map(str, rij[:-1]))} + _", "Welk getal staat achteraan in die rij?", rij[-1]) for i, rij in enumerate(torens, 1)]
        return [*rijen, _r(" + ".join(str(sum(rij)) for rij in torens) + " = _", "Tel de rijen samen.", v.antwoord)]
    if s == "aanzicht":
        return [_r(f"kolom {i}: _ hoog", "Een hoge toren verbergt de lage. Zoek de hoogste in die kolom.", max(k)) for i, k in enumerate(zip(*torens), 1)]
    return [_r(f"{naam}: _ hoog", "Een hoge toren verbergt de lage. Zoek de hoogste in die rij.", max(rij)) for naam, rij in zip(RIJEN[len(torens)], torens)]


def _ruimte(figuur, wat):
    n, prisma = GRONDVLAK[figuur]
    bodem = _r("het grondvlak heeft _ zijden", "Hoeveel zijden heeft het vlak waar de figuur op staat?", n)
    if wat == "zijvlakken":
        ander = _r("onder en boven samen: _", "Tel het grondvlak en het vlak bovenaan.", 2) if prisma else _r("onder: _", "Bovenaan is er alleen een punt.", 1)
        return [bodem, _r("vlakken rondom: _", "Op elke zijde van het grondvlak staat één vlak.", n), ander,
                _r(f"{n} + {2 if prisma else 1} = _", "Tel ze samen.", n + (2 if prisma else 1))]
    if wat == "hoekpunten":
        ander = _r("bovenaan: _", "Bovenaan is er hetzelfde vlak als onderaan." if prisma else "Bovenaan komt alles samen in de top.", n if prisma else 1)
        return [bodem, _r("hoekpunten onderaan: _", "Een vlak heeft evenveel hoeken als zijden.", n), ander,
                _r(f"{n} + {n if prisma else 1} = _", "Tel ze samen.", n + (n if prisma else 1))]
    if prisma:
        return [bodem, _r(f"ribben: onder {n}, boven {n}, rechtop _", "Uit elke hoek onderaan gaat er één ribbe omhoog.", n), _r(f"{n} + {n} + {n} = _", "Tel ze samen.", 3 * n)]
    return [bodem, _r(f"ribben: onder {n}, naar de top _", "Uit elke hoek onderaan gaat er één ribbe naar de top.", n), _r(f"{n} + {n} = _", "Tel ze samen.", 2 * n)]


def beeld_figuren(v):
    d = v.data
    if d["soort"].startswith("aanzicht"):
        plan = Grondplan(d["getallen"])
        return plan, plan
    return beeld_van(v)


# ---- oppervlakte en omtrek op het rooster ---------------------------------------------------------------------------

ROOSTER = dict(
    lessen={"oppervlakte": ("De oppervlakte tellen", "vakjes"), "omtrek": ("De omtrek tellen", "randjes")},
    steun={"oppervlakte": "Oppervlakte = de vakjes binnenin. Tel per rij.", "omtrek": "Omtrek = de rand rondom. Welke randjes liggen aan de buitenkant?"})


def rooster(v, _p):
    d, fig = v.data, v.model
    per_rij = [n for r in range(fig.rijen) if (n := sum(rij == r for rij, _ in fig.vakjes))]
    if d["soort"] == "omtrek":
        plat = sum((r + dr, k) not in fig.vakjes for r, k in fig.vakjes for dr in (1, -1))
        return [_r("boven en onder samen: _", "Tel alle randjes die plat liggen, aan de buitenkant.", plat),
                _r("links en rechts samen: _", "Tel alle randjes die rechtop staan, aan de buitenkant.", d["omtrek"] - plat),
                _r(f"{plat} + {d['omtrek'] - plat} = _", "Samen is dat één keer rondom.", d["omtrek"])]
    if d["half"]:
        helft = fmt(v.antwoord - d["vol"])
        return [_r("hele vakjes: _", "Tel alleen de vakjes die helemaal gekleurd zijn.", d["vol"]), _r("halve vakjes: _", "Die liggen aan de schuine kant.", d["half"]),
                _r(f"{d['half']} : 2 = _", "2 halve zijn samen 1 heel vakje.", helft), _r(f"{d['vol']} + {helft} = _", "Tel ze samen.", fmt(v.antwoord))]
    if len(set(per_rij)) == 1:
        return [_r("vakjes in één rij: _", "Tel de bovenste rij.", per_rij[0]), _r("zoveel rijen: _", "Tel van boven naar onder.", len(per_rij)),
                _r(f"{len(per_rij)} × {per_rij[0]} = _", "Elke rij heeft evenveel vakjes.", d["vol"])]
    return [_r("per rij: " + " + ".join(map(str, per_rij[:-1])) + " + _", "Tel rij per rij, van boven naar onder. Hoeveel in de laatste?", per_rij[-1]),
            _r("samen: _", "Tel de rijen samen.", d["vol"])]


# ---- hoeken -----------------------------------------------------------------------------------------------------------

HOEKEN = dict(
    lessen={"vergelijk": ("Vergelijken met een rechte hoek", "<, > of ="), "tekening": ("Wat voor hoek is dit?", "op een tekening"),
            "graden": ("Wat voor hoek is het?", "135°"), "ordenen": ("Hoeken ordenen", "20° < 90° < 140°"),
            "samenstellen": ("Hoeken samenstellen", "90° + 45°"), "driehoek": ("De hoeken van een driehoek", "samen 180°"),
            "nevenhoek": ("Nevenhoeken", "samen 180°")},
    steun={"vergelijk": "Leg in gedachten de hoek van een blad op de tekening. Past ze erin of steekt ze uit?",
           "tekening": "Leg in gedachten de hoek van een blad op de tekening. Is ze kleiner, even groot of groter?",
           "graden": "Een rechte hoek is 90°, een rechte lijn is 180°. Waar ligt deze hoek?",
           "ordenen": "Hoe meer graden, hoe groter de hoek.", "samenstellen": "Hoeken tegen elkaar leggen = de graden optellen.",
           "driehoek": "De 3 hoeken van een driehoek zijn samen 180°.", "nevenhoek": "Nevenhoeken vormen samen een rechte lijn: 180°."})
TEGEN_BLAD = {-1: "kleiner", 0: "even groot", 1: "groter"}
GROOTTE = {"scherp": "kleiner dan 90°", "recht": "juist 90°", "stomp": "tussen 90° en 180°", "gestrekt": "juist 180°", "vol": "juist 360°"}


def hoeken(v, p):
    d, s = v.data, v.data["soort"]
    soorten = [h for h in GROOTTE if h in p["hoeken"]]
    if s in ("vergelijk", "tekening"):
        g = d["graden"]
        blad = _k("naast de hoek van een blad: ", TEGEN_BLAD[(g > 90) - (g < 90)], "", "Een blad heeft een rechte hoek. Vergelijk de opening.", TEGEN_BLAD.values())
        if s == "vergelijk":
            return [blad, _k("deze hoek ", v.antwoord, " een rechte hoek", "De spits van het teken wijst naar de kleinste.", "<>=")]
        lijn = [_ja_nee("ze is een rechte lijn: ", g == 180, "Liggen de 2 benen in elkaars verlengde?")] if g > 90 and "gestrekt" in soorten else []
        return [blad, *lijn, _k("de hoek is ", v.antwoord, "", "Scherp < recht < stomp < gestrekt.", [h for h in soorten if h != "vol"])]
    if s == "graden":
        return [_k(f"{d['graden']}° is ", GROOTTE[v.antwoord], "", "Vergelijk met een rechte hoek en met een rechte lijn.", [GROOTTE[h] for h in soorten]),
                _k("de hoek is ", v.antwoord, "", "Scherp < recht < stomp < gestrekt.", soorten)]
    if s == "ordenen":
        return bouw([f"{g}°" for g in d["graden"]], [("Hoe minder graden, hoe kleiner de hoek.", "Welke hoek heeft nu de minste graden?")] * 4, tussen=" < ")
    if s == "samenstellen" and "a" not in d:
        return [_k("samen: ", v.antwoord, "", "2 rechte hoeken zijn een rechte lijn, en 4 gaan helemaal rond.", soorten)]
    if s == "samenstellen":
        return [_r(f"{d['a']}° + {d['b']}° = _", "Leg je ze tegen elkaar, dan tel je de graden op.", v.antwoord)]
    samen = _r("samen zijn ze _°", "Hoeveel graden heeft een rechte lijn?", 180)
    if s == "nevenhoek":
        return [samen, _r(f"180° − {d['a']}° = _", "Trek af wat je al kent.", v.antwoord)]
    ken = d["a"] + d["b"]
    return [_r("de 3 hoeken samen: _", "Dat is bij elke driehoek hetzelfde: evenveel als een rechte lijn.", 180), _r(f"{d['a']}° + {d['b']}° = _", "Tel op wat je al kent.", ken),
            _r(f"180° − {ken}° = _", "Wat overblijft, is de derde hoek.", v.antwoord)]


# ---- de schatkaart en het assenstelsel ----------------------------------------------------------------------------------

COORDINATEN = dict(
    lessen={"aflezen": ("Waar ligt de schat?", "C4"), "aanduiden": ("Een plek zoeken", "D1"), "route": ("Een route op de kaart", "→ 3, ↓ 2"),
            "assen_aflezen": ("Een punt aflezen", "(−2, 0)"), "assen_aanduiden": ("Een punt zoeken", "(3, 0)"),
            "assen_route": ("Een route met x en y", "← 1, ↑ 3")},
    steun={"aflezen": "Ga eerst recht naar onder: welke letter? Ga dan recht naar links: welk getal?",
           "aanduiden": "Zoek eerst de letter onderaan. Ga dan omhoog tot het juiste getal.",
           "route": "Eerst opzij: tel de letters. Dan omhoog of omlaag: tel de rijen.",
           "assen_aflezen": "Eerst x: hoe ver opzij van de 0? Dan y: hoe ver omhoog of omlaag?",
           "assen_aanduiden": "Start in het midden. Eerst x opzij, dan y omhoog of omlaag.",
           "assen_route": "Opzij verandert x. Omhoog of omlaag verandert y."})


def _zijkant(n, plus, min_):
    """3 → "3 naar rechts", met de keuzes."""
    if not n:
        return "blijf op 0", ("blijf op 0", f"1 {plus}", f"1 {min_}")
    return f"{abs(n)} {plus if n > 0 else min_}", (f"{abs(n)} {plus}", f"{abs(n)} {min_}")


def coordinaten(v, _p):
    d, s, kaart = v.data, v.data["soort"], v.model
    x, y = d["x"], d["y"]
    if s == "assen_aanduiden":
        (opzij, a), (hoog, b) = _zijkant(x, "naar rechts", "naar links"), _zijkant(y, "omhoog", "omlaag")
        return [_k("eerst x: ", opzij, "", "x is het eerste getal. Een min wijst naar links.", a), _k("dan y: ", hoog, "", "y is het tweede getal. Een min wijst naar onder.", b)]
    if s == "assen_aflezen":
        uit = [_r("x = _", "Ga recht omhoog of omlaag tot aan de liggende as.", fmt_geheel(x)), _r("y = _", "Ga recht opzij tot aan de staande as.", fmt_geheel(y))]
    elif s == "assen_route":
        som = lambda n, e: f"{fmt_geheel(n)} {'+' if e > 0 else '−'} {abs(e)} = _"  # noqa: E731
        uit = [_r("x: " + som(d["sx"], d["dx"]), "Naar rechts is erbij, naar links is eraf.", fmt_geheel(x)),
               _r("y: " + som(d["sy"], d["dy"]), "Omhoog is erbij, omlaag is eraf.", fmt_geheel(y))]
    elif s == "aanduiden":
        uit = [_r(f"{KOLOMLETTERS[x - 1]} is kolom _", "Tel de letters: A = 1, B = 2, C = 3 …", x), _r("tel van onder: rij _", "Rij 1 staat onderaan. Hoeveel rijen omhoog?", y)]
        return uit
    else:
        uit = [woord("de kolom: ", KOLOMLETTERS[x - 1], "Eerst de letter: die staat onderaan.",
                     f"Tel de letters: start bij {KOLOMLETTERS[d['sx'] - 1]}." if "dx" in d else "Ga recht naar onder. Welke letter staat daar?"),
               _r("de rij: _", f"Tel de rijen: start bij {d['sy']}. Omhoog is erbij, omlaag is eraf." if "dx" in d else "Ga recht naar links. Welk getal staat daar?", y)]
    kan = [(x, y), (y, x), (x, y - 1), (x, y + 1), (x - 1, y), (x + 1, y)]
    namen = list(dict.fromkeys(kaart.naam(a, b) for a, b in kan if a in kaart.xs() and b in kaart.ys()))[:3]
    return [*uit, _k("samen: ", kaart.naam(x, y), "", "Eerst x, dan y." if kaart.assen else "Eerst de letter, dan het getal.", sorted(namen))]


def beeld_coordinaten(v):
    m, d = v.model, v.data
    return m, Kaart(m.kolommen, m.rijen, m.assen, {**m.punten, (d["x"], d["y"]): "✦"})


# ---- spiegelen, verschuiven, draaien --------------------------------------------------------------------------------------

SPIEGELEN = dict(
    lessen={"spiegel_v": ("Spiegelen naar rechts", "even ver van de as"), "spiegel_h": ("Spiegelen naar onder", "even ver van de as"),
            "verschuiven": ("Verschuiven", "3 naar rechts"), "symmetrisch": ("Symmetrisch of niet?", "dichtvouwen"), "draaien": ("Draaien", "een kwartslag")},
    steun={"spiegel_v": "Hoe ver staat het vakje van de as? Zet het even ver aan de andere kant.",
           "spiegel_h": "Hoe ver staat het vakje van de as? Zet het even ver aan de andere kant.",
           "verschuiven": "Kies één vakje en tel de stappen. De rest van de figuur schuift mee.",
           "symmetrisch": "Vouw de figuur in gedachten dicht op de as. Past elk vakje op een ander?",
           "assen": "Op hoeveel manieren kan je de figuur dichtvouwen, zodat de helften juist op elkaar passen?",
           "draaien": "Een hele draai is 360°, en dat zijn 4 kwartslagen. Met de klok mee is naar rechts."})
MEESTE = 3       # zoveel rijen (of kolommen) van de figuur meten


def spiegelen(v, richtingen):
    d, s = v.data, v.data["soort"]
    if s == "draaien":
        return _draaien(v, richtingen)
    vast = raster_vakjes(d["vast"])
    if s == "symmetrisch":
        ja = v.antwoord == "ja"
        return [_ja_nee("elk vakje heeft een spiegelbeeld: ", ja, "Ga rij per rij. Staat er even ver aan de andere kant ook een vakje?"),
                _ja_nee("de figuur is symmetrisch: ", ja, "Alleen als alles juist op elkaar past.")]
    if s == "verschuiven":
        r, k = min(vast)
        uit = [_r(f"kolom {k + 1} + {d['dk']} = kolom _", "Naar rechts: de kolom verandert, de rij niet.", k + 1 + d["dk"])] if d["dk"] else []
        uit += [_r(f"rij {r + 1} + {d['dr']} = rij _", "Naar onder: de rij verandert, de kolom niet.", r + 1 + d["dr"])] if d["dr"] else []
        return [_r(f"rij {r + 1}, kolom _", "Neem het vakje linksboven. Tel van links.", k + 1), *uit,
                _k("de figuur ", "blijft hetzelfde", "", "Schuiven is niet spiegelen.", ("blijft hetzelfde", "draait om"))]
    m, plat = v.model, s == "spiegel_h"
    naam, as_ = ("kolom", m.as_rij) if plat else ("rij", m.as_kolom)
    ver = {}
    for r, k in vast:
        lijn, plek = (k, r) if plat else (r, k)
        ver[lijn] = min(ver.get(lijn, 99), as_ - plek)
    return [*(_r(f"{naam} {n + 1}: _ van de as", "Neem het vakje het dichtst bij de as. Juist ernaast is 1.", w) for n, w in sorted(ver.items())[:MEESTE]),
            _k("aan de andere kant: ", "even ver", "", "Vouw je dicht, dan moeten de vakjes op elkaar passen.", ("dichter bij de as", "even ver", "verder van de as"))]


def _draaien(v, richtingen):
    d = v.data
    if d.get("graden"):
        n = int(v.antwoord.rstrip("°")) // 90
        return [_r("zoveel kwartslagen: _", "Een halve draai is 2 kwartslagen, een hele is er 4.", n), _r(f"{n} × 90° = _", "Eén kwartslag is een rechte hoek.", v.antwoord.rstrip("°"))]
    kant = -1 if d["stap"] < 0 else 1
    na_1 = richtingen[(d["begin"] + kant) % 4]
    eerst = [_k("na 1 kwartslag wijst hij ", na_1, "", "Een halve draai is 2 kwartslagen.", richtingen)] if abs(d["stap"]) == 2 else [
        _k("hij draait ", ("met", "tegen")[kant < 0], " de klok " + ("mee", "in")[kant < 0], "Naar rechts draaien is zoals de wijzers van de klok.", ("met", "tegen"))]
    return [*eerst, _keuze("hij wijst nu ", v, "Met de klok mee: boven, rechts, onder, links. En dan weer boven.")]


def beeld_spiegelen(v):
    m, s = v.model, v.data["soort"]
    if s not in ("spiegel_v", "spiegel_h", "verschuiven"):
        return beeld_van(v)
    return m, Rasterveld(m.rijen, m.kolommen, m.vast, m.as_kolom, m.as_rij, raster_vakjes(v.antwoord))


# ---- het honderdveld --------------------------------------------------------------------------------------------------------

VELD = dict(
    lessen={"aflezen": ("Hoeveel procent is gekleurd?", "rijen van 10"), "kleuren": ("Een percentage kleuren", "70 %"),
            "kleuren_breuk": ("Een breuk kleuren", "2/5")},
    steun={"aflezen": "Tel de volle rijen: elke rij is 10 %. Tel dan de losse vakjes.", "kleuren": "Procent = van de 100 vakjes. Een rij is er 10.",
           "kleuren_breuk": "Maak van de noemer 100. Doe boven en onder de streep hetzelfde."})


def veld(v, _p):
    d, pct = v.data, v.data["pct"]
    rijen, los = divmod(pct, 10)
    if d["soort"] == "aflezen":
        return [_r("volle rijen: _", "Tel de rijen die helemaal gekleurd zijn.", rijen), _r(f"{rijen} × 10 = _", "Elke volle rij is 10 vakjes.", 10 * rijen),
                _r("losse vakjes: _", "Tel de gekleurde vakjes in de rij die niet vol is.", los), _r(f"{10 * rijen} + {los} = _ %", "Zoveel van de 100 vakjes.", pct)]
    kleur = [_r("volle rijen: _", "Hoeveel keer zit 10 erin?", rijen), _r("losse vakjes: _", "Wat blijft er over na de volle rijen?", los)]
    if d["soort"] == "kleuren":
        return [_r(f"{pct} % = _ van de 100 vakjes", "Procent betekent: van de 100.", pct), *kleur]
    f = 100 // d["n"]
    return [_r(f"{d['n']} × _ = 100", "Maal hoeveel kom je aan 100 vakjes?", f), _r(f"{d['t']} × {f} = _ vakjes", "Doe met de teller hetzelfde.", pct), *kleur]


def beeld_veld(v):
    vol = Honderdveld(set(range(v.data["pct"])))
    return v.model, vol


# ---- Breuken zien -------------------------------------------------------------------------------------------------------------

BREUKEN = dict(
    lessen={"muur": ("De breukenmuur", "even lang"), "snijden": ("Balken snijden", "1/2 in zesden"), "som": ("Snijden om op te tellen", "3/10 + 2/5")},
    steun={"muur": "Ga van het einde van de balk recht naar onder. Waar eindigt er nog een stuk?",
           "snijden": "In hoeveel stukken moet je elk stuk snijden om aan de nieuwe noemer te komen?",
           "som": "Je kan pas tellen als alle stukken even groot zijn. Welke noemer past bij allebei?",
           "waarom": "Kijk naar de balken. Hoe groot is één stuk, en hoeveel heb je er?"})


def breuken_zien(v, namen):
    d, s = v.data, v.data["soort"]
    if s == "muur":
        t, n, m = d["t"], d["n"], d["m"]
        return [_r(f"zoveel {namen[m]} tot aan de lijn: _", "Tel de stukken in die rij, tot waar de bovenste balk eindigt.", t * m // n),
                _keuze(f"{t}/{n} = ", v, "Even lang betekent: evenveel.")]
    if s == "snijden":
        t, n, f = d["t"], d["n"], d["f"]
        return [_r(f"{n} × _ = {n * f}", "In hoeveel snijd je elk stuk?", f), _r(f"{t} × {f} = _", "Ook elk gearceerd stuk wordt gesneden.", t * f),
                _r(f"{t}/{n} = _", "De nieuwe teller boven, de nieuwe noemer onder.", f"{t * f}/{n * f}")]
    t1, n1, t2, n2, op = (d[k] for k in ("t1", "n1", "t2", "n2", "op"))
    k = math.lcm(n1, n2)
    a, b = t1 * k // n1, t2 * k // n2
    return [_r("de noemer voor allebei: _", f"Zoek het kleinste getal in de tafel van {n1} en in die van {n2}.", k),
            *(_r(f"{t}/{n} = _/{k}", "Maal hoeveel deed je onderaan? Doe boven hetzelfde.", t * k // n) for t, n in ((t1, n1), (t2, n2)) if n != k),
            _r(f"{a}/{k} {op} {b}/{k} = _/{k}", "Nu zijn alle stukken even groot: reken met de tellers.", a + b if op == "+" else a - b)]


def beeld_breuken(v):
    d = v.data
    if d["soort"] == "snijden":
        t, n, f = d["t"], d["n"], d["f"]
        klaar = [Breukbalk.van(t, n, f"{t}/{n}"), Breukbalk.van(t * f, n * f, f"{t * f}/{n * f}")]
        return Breukbalken(klaar[:1]), Breukbalken(klaar)
    if d["soort"] == "som":
        (t1, n1), (t2, n2) = paren = (d["t1"], d["n1"]), (d["t2"], d["n2"])
        k = math.lcm(n1, n2)
        samen = t1 * k // n1 + (t2 * k // n2 if d["op"] == "+" else -(t2 * k // n2))
        gelijk = [Breukbalk.van(t * k // n, k, f"{t * k // n}/{k}") for t, n in paren]
        return Breukbalken([Breukbalk.van(t, n, f"{t}/{n}") for t, n in paren]), Breukbalken([*gelijk, Breukbalk.van(samen, k, f"{samen}/{k}")])
    return beeld_van(v)
