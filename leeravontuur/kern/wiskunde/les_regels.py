"""Kijk en Probeer bij rekenen waar de uitwerking geen ketting van sommen is (werk/leerstof.md, fase 5c).

Per onderwerp (id) een functie vraag → de regels onder de vraag. Een regel heeft één gat: een getal, of een keuze uit een paar
woorden of tekens. De uitleg staat er bij Probeer al vóór het kind iets invult: ze verklapt het gat dus niet.
Een onderwerp doet mee met `MetRegels`, `les` en `steun`."""

import math
from decimal import Decimal as D

from ..getal import fmt, fmt_groot
from ..les import Regel, met_gat as _r, met_keuze as _k, vraagtekst
from . import les_bewerkingen, les_getallen

TEKENS = "<", ">", "="
VORM = "vorm", "richting", "vraag", "delen", "veelvoud", "terug", "na"   # wat er in v.data zegt hoe de vraag in elkaar zit


class MetRegels:
    """Mengklasse: de regels van een voorbeeld komen uit deze module (of uit oplossing(v) als het onderwerp er niet in staat)."""

    def les_regels(self, v, p):
        maak = REGELS.get(self.id)
        return [Regel(self.les_vraag(v)), *maak(v)] if maak else None

    def les_vraag(self, v):
        """De vraag boven het voorbeeld."""
        return vraagtekst(v)

    def les_vorm(self, v):
        d = v.data
        return (*(w for w in map(d.get, VORM) if not isinstance(w, list)), "vormen" in d)


# ---- breuken ---------------------------------------------------------------------------------------------------

def _herkennen(v):
    d = v.data
    if d["soort"] == "geheel":
        t, n, m = d["t"], d["n"], d["m"]
        return ([_r(f"{t * m} : {t} = §", "Zoek eerst één stuk: deel door de teller.", m)] if t > 1 else []) + [
            _r(f"{n} × {m} = §", "Het geheel is alle stukken samen: maal de noemer.", n * m)]
    if d["soort"] == "onecht":
        n, heel, r = d["n"], d["heel"], d["r"]
        if d["richting"] == "naar_gemengd":
            return [_r(f"{heel * n + r}/{n} = {heel * n}/{n} + §", "Haal er alle hele stukken uit. Wat blijft er over?", f"{r}/{n}"),
                    _r(f"{heel * n}/{n} = §", "Hoeveel gehelen zijn dat? Deel de teller door de noemer.", heel),
                    _r(f"{heel} + {r}/{n} = §", "Zet de gehelen vooraan en de rest erachter.", f"{heel} {r}/{n}")]
        return [_r(f"{heel} = §/{n}", "Maak van de gehelen een breuk: gehelen maal noemer.", f"{heel * n}"),
                _r(f"{heel * n}/{n} + {r}/{n} = §", "Tel de tellers op. De noemer blijft.", f"{heel * n + r}/{n}")]
    a, b = d["a"], d["b"]
    return [_r(f"boven de streep: §", "Wat verdeel je? Dat is de teller.", a),
            _r(f"onder de streep: §", "In hoeveel delen verdeel je? Dat is de noemer.", b),
            _r(f"{a} : {b} = §", "Een breuk is een deling.", f"{a}/{b}")]


def _gelijkwaardig(v):
    t, n, f = (v.data[k] for k in "tnf")
    if v.data["soort"] == "aanvullen":
        ken, zoek = (n, t) if v.data["vraag"] == "teller" else (t, n)
        wat = ("noemers", "teller") if v.data["vraag"] == "teller" else ("tellers", "noemer")
        return [_r(f"{ken} × § = {ken * f}", f"Je kent de twee {wat[0]}. Maal hoeveel is dat?", f, ),
                _r(f"{zoek} × {f} = §", f"Doe met de {wat[1]} precies hetzelfde.", zoek * f)]
    return [_r(f"{t * f} en {n * f} zijn allebei deelbaar door §", "Zoek het grootste getal dat in allebei past.", f),
            _r(f"{t * f} : {f} = §", "Deel de teller door dat getal.", t),
            _r(f"{n * f} : {f} = §", "Deel ook de noemer door dat getal.", n),
            _r(f"{t * f}/{n * f} = §", "Schrijf de nieuwe breuk.", f"{t}/{n}")]


def _vergelijken(v):
    a, b, c, e = (v.data[k] for k in "abcd")
    slot = lambda uitleg: _k(f"{a}/{b} ", v.antwoord, f" {c}/{e}", uitleg, TEKENS)   # noqa: E731
    if b == e:
        return [_k(f"{a} ", v.antwoord, f" {c}", "De noemers zijn gelijk, dus de stukken ook. Vergelijk de tellers.", TEKENS),
                slot("Zo staat het ook tussen de breuken.")]
    if a == c:
        return [_k(f"1/{b} ", ">" if b < e else "<", f" 1/{e}", "Welk stuk is het grootst? In hoe meer stukken je deelt, hoe kleiner elk stuk.", TEKENS),
                slot("Je neemt evenveel stukken. De grootste stukken winnen.")]
    k = math.lcm(b, e)
    return [_r(f"{t}/{n} = §/{k}", "Maak de noemers gelijk. Doe met de teller hetzelfde.", t * k // n)
            for t, n in ((a, b), (c, e)) if n != k] + [slot("Vergelijk nu de tellers van de gelijknamige breuken.")]


def _macht(komma):
    return 10 ** max(1, -komma.normalize().as_tuple().exponent)


def _kommagetal(v):
    t, n = v.data["t"], v.data["n"]
    komma = D(t) / D(n)
    m = _macht(komma)
    teller = t * m // n
    if v.data["soort"] == "naar_komma":
        return ([] if n == m else [_r(f"{t}/{n} = §/{m}", "Maak van de noemer 10, 100 of 1000. Doe met de teller hetzelfde.", teller)]) + [
            _r(f"{teller}/{m} = §", "Zoveel nullen in de noemer, zoveel cijfers na de komma.", fmt(komma))]
    tienden = "Eén cijfer na de komma: tienden. Twee: honderdsten. Drie: duizendsten."
    if n == m:
        return [_r(f"{fmt(komma)} = §", tienden, f"{t}/{n}")]
    return [_r(f"{fmt(komma)} = §/{m}", tienden, teller),
            _r(f"{teller}/{m} = §", "Vereenvoudig: deel teller en noemer door hetzelfde getal.", f"{t}/{n}")]


# ---- procenten -------------------------------------------------------------------------------------------------

def _omzetten(v):
    d, pct = v.data, D(v.data["pct"])
    t, n, p, soort = d["t"], d["n"], fmt(pct), d["soort"]
    honderd, komma = f"{p}/100", fmt(pct / 100)
    if soort in ("breuk_naar_procent", "breuk_naar_komma"):
        begin = [] if n == 100 else [_r(f"{t}/{n} = §/100", "Maak de noemer 100. Doe met de teller hetzelfde.", p)]
    elif soort in ("komma_naar_procent", "komma_naar_breuk"):
        begin = [_r(f"{komma} = §/100", "Hoeveel honderdsten zijn dat? Kijk naar twee cijfers na de komma.", p)]
    else:
        begin = [_r(f"{p} % = §", "Procent is per honderd.", honderd)]
    if soort.endswith("procent"):
        return begin + [_r(f"{honderd} = § %", "Zoveel op de honderd is zoveel procent.", p)]
    if soort.endswith("komma"):
        return begin + [_r(f"{honderd} = §", "Honderdsten: twee cijfers na de komma.", komma)]
    return begin + ([] if n == 100 else [_r(f"{honderd} = §", "Vereenvoudig: deel teller en noemer door hetzelfde getal.", f"{t}/{n}")])


# ---- hoofdrekenen ----------------------------------------------------------------------------------------------

def maaldeel_soort(op, m):
    """maal of deel met 10, 100, 1000; klein = met 0,1, 0,01, 0,001."""
    return "klein" if D(m) < 1 else "maal" if op == "×" else "deel"


def _maaldeel10(v):
    g, m, op = D(v.data["getal"]), D(v.data["m"]), v.data["op"]
    if m >= 1:
        nullen, groter = len(str(int(m))) - 1, op == "×"
        begin = _r(f"nullen in {fmt(m)}: §", "Zoveel nullen, zoveel plaatsen schuift de komma.", nullen)
    else:
        omgekeerd, groter = 1 / m, op == ":"
        begin = _r(f"{op} {fmt(m)} is hetzelfde als {':' if op == '×' else '×'} §",
                   "Maal wordt gedeeld door, en omgekeerd. Tel de cijfers na de komma: zoveel nullen.", fmt(omgekeerd))
    return [begin, _k("de komma schuift naar ", "rechts" if groter else "links", "",
                      "Wordt het getal groter (naar rechts) of kleiner (naar links)?", ("links", "rechts")),
            _r(f"{fmt(g)} {op} {fmt(m)} = §", "Schuif de komma. Is er geen cijfer meer? Zet een 0.", fmt(v.antwoord))]


# ---- getallen --------------------------------------------------------------------------------------------------

def _afronden(v):
    g, k, naam = D(v.data["getal"]), v.data["k"], v.data["onderwerp"]
    rechts = int(abs(g).scaleb(1 - k)) % 10
    return [_r(f"rechts van de {naam} staat een §", "Kijk alleen naar het cijfer net rechts van de plaats waarop je afrondt.", rechts),
            _k("dus ik rond af naar ", "boven" if rechts >= 5 else "beneden", "", "0, 1, 2, 3 of 4: naar beneden. 5, 6, 7, 8 of 9: naar boven.",
               ("beneden", "boven")),
            _r(f"{fmt_groot(g)} ≈ §", "Alles rechts van die plaats valt weg of wordt 0.", fmt_groot(v.antwoord))]


REGELS = {
    **les_getallen.REGELS, **les_bewerkingen.REGELS,
    "wiskunde.breuken.herkennen": _herkennen,
    "wiskunde.breuken.gelijkwaardig": _gelijkwaardig,
    "wiskunde.breuken.vergelijken": _vergelijken,
    "wiskunde.breuken.kommagetal": _kommagetal,
    "wiskunde.procenten.omzetten": _omzetten,
    "wiskunde.hoofdrekenen.maaldeel10": _maaldeel10,
    "wiskunde.getallen.afronden": _afronden,
}
