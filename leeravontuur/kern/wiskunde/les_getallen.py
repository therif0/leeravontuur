"""Kijk en Probeer bij Getallen: de regels per onderwerp (zie les_regels.py; werk/leerstof.md, fase 5c)."""

from decimal import Decimal as D

from ..getal import fmt, fmt_breuk, fmt_groot as g
from ..getalwoorden import in_woorden, romeins
from ..les import Keuzeregel, met_gat as _r, met_keuze as _k
from ..modellen import PLAATSWAARDEN

TEKENS, JA_NEE = ("<", ">", "="), ("ja", "nee")
NAAM, AFK = {k: n for k, n, _ in PLAATSWAARDEN}, {k: a for k, _, a in PLAATSWAARDEN}


def _waarde(cijfer, k):
    return D(cijfer).scaleb(k)


def _som(getallen, uit, uitleg):
    return _r(f"{' + '.join(map(g, getallen))} = _", uitleg, g(uit))


# ---- plaatswaarde ----------------------------------------------------------------------------------------------

def _op_plaats(v):
    """Elk cijfer met zijn plaats: 5 391 = 5 D + 3 H + 9 T + 1 E."""
    d = v.data
    getal, k = D(d["getal"]), d["k"]
    cijfers = {kk: int(abs(getal).scaleb(-kk)) % 10 for kk in range(d["cijfers"] - 1, -d["dec"] - 1, -1)}
    if d["soort"] == "cijfer":
        delen = [f"{'_' if kk == k else c} {AFK[kk]}" for kk, c in cijfers.items()]
        return [_r(f"{g(getal)} = {' + '.join(delen)}", "Geef elk cijfer zijn plaats. Begin bij de eenheden: E, dan T, H, D naar links.", cijfers[k])]
    buren = sorted((kk for kk in (k + 1, k, k - 1) if kk in AFK), reverse=True)
    return [_k(f"de {cijfers[k]} staat bij de ", NAAM[k], "", "Tel de plaatsen vanaf de eenheden.", [NAAM[kk] for kk in buren]),
            _r(f"{cijfers[k]} × {g(_waarde(1, k))} = _", "Het cijfer maal de waarde van zijn plaats.", g(v.antwoord))]


def _samenstellen(v):
    delen = {k: c for k, c in v.data["delen"]}
    plaatsen = range(max(delen), min(0, min(delen)) - 1, -1)
    gat = next((k for k in plaatsen if k not in delen), max(delen))
    return [_r(" + ".join(f"{'_' if k == gat else delen.get(k, 0)} {AFK[k]}" for k in plaatsen),
               "Zet alles op volgorde, van groot naar klein. Ontbreekt er een plaats? Dan komt er een 0.", delen.get(gat, 0)),
            _r("het getal is _", "Lees de cijfers van links naar rechts.", g(v.antwoord))]


def _herstructureren(v):
    delen = v.data["delen"]
    return [_r(f"{c} {AFK[k]} = _", "Hoeveel is dat waard? Meer dan 9 mag hier." if c > 9 else "Hoeveel is dat waard?", g(_waarde(c, k)))
            for k, c in delen] + [_som([_waarde(c, k) for k, c in delen], v.antwoord, "Tel alles samen.")]


def _groepen(n):
    """n in stukken zoals je het leest: 4 070 → 4 000 en 70."""
    return [deel for deel in (n // 10 ** 6 * 10 ** 6, n % 10 ** 6 // 1000 * 1000, n % 1000) if deel]


def _schrijven(v):
    groepen = _groepen(v.data["getal"])
    if len(groepen) == 1:
        return [_r(f"{in_woorden(v.data['getal'])} = _", "Hoor je geen tiental of geen eenheid? Dan staat daar een 0." if groepen[0] < 1000 else
                   "Na de duizend komen altijd 3 cijfers. Hoor je er niets? Dan zijn het nullen.", g(v.antwoord))]
    return [_r(f"{in_woorden(deel)} = _", "Schrijf dit stuk in cijfers.", g(deel)) for deel in groepen] + [
        _som(groepen, v.antwoord, "Zet ze samen. Na de duizend komen altijd 3 cijfers.")]


def _lezen(v):
    from .getallen import _buren_van
    n = v.data["getal"]

    def kies(getal, uitleg):
        buren = [getal, *_buren_van(getal)[:2]]
        return _k(f"{g(getal)} = ", in_woorden(getal), "", uitleg, [in_woorden(b) for b in sorted(buren)])
    groepen = _groepen(n)
    return [kies(deel, "Lees dit stuk alleen.") for deel in groepen if len(groepen) > 1] + [
        kies(n, "Lees per groepje van 3 cijfers. Een 0 zeg je niet.")]


def _miljoen(v):
    d = v.data
    x, een = D(d["x"]), D(10) ** d["macht"]
    begin = _r(f"1 {d['woord']} = _", "Een miljoen heeft 6 nullen, een miljard 9.", g(een))
    if d.get("terug"):
        return [begin, _r(f"{g(x * een)} : {g(een)} = _", "Hoeveel keer past het erin? Schuif de komma naar links.", fmt(x))]
    return [begin, _r(f"{fmt(x)} × {g(een)} = _", "Schuif de komma naar rechts en vul aan met nullen.", g(x * een))]


def _romeins(v):
    n = v.data["getal"]
    delen = [deel for deel in (n // 1000 * 1000, n % 1000 // 100 * 100, n % 100 // 10 * 10, n % 10) if deel]
    if len(delen) == 1:
        return [_r(f"{romeins(n)} = _", "Staat er een kleiner teken vóór een groter? Dan trek je het af.", n)]
    return [_r(f"{romeins(deel)} = _", "Staat er een kleiner teken vóór een groter? Dan trek je het af.", g(deel)) for deel in delen] + [
        _som(delen, D(n), "Tel de stukken samen.")]


def _relatie(v):
    d, vorm = v.data, v.data["vorm"]
    u, x = D(d["u"]), D(d.get("x", 0))
    if vorm == "keer":
        return [_r(f"{g(x)} : {g(u)} = _", "Hoeveel keer past het kleine getal in het grote?", g(v.antwoord))]
    if vorm == "dubbel":
        return [_r(f"{g(x)} : 2 = _", "Je krijgt het dubbel. Het getal dat je zoekt is dus de helft.", g(v.antwoord))]
    if vorm == "helft":
        return [_r(f"{g(x)} × 2 = _", "Je krijgt de helft. Het getal dat je zoekt is dus het dubbel.", g(v.antwoord))]
    if vorm == "breuk":
        return [_r(f"{g(D(d['b']))} : {g(x)} = _", "Hoeveel keer past het kleine getal in het grote?", d["m"]),
                _r(f"{g(x)} is _ van {g(D(d['b']))}", "Past het er 3 keer in? Dan is het één derde.", fmt_breuk(v.antwoord))]
    if vorm in ("plaats_uit", "plaats_terug", "hoeveel_plaats"):
        n, k, afk, t = d["n"], d["k"], d["afk"], D(d["t"])
        verschil, een = _waarde(n, k), _waarde(1, k)
        if vorm == "hoeveel_plaats":
            return [_r(f"{g(t)} − {g(x)} = _", "Zoek eerst het verschil.", g(verschil)),
                    _r(f"{g(verschil)} : {g(een)} = _", f"1 {afk} is {g(een)}. Hoeveel keer past dat in het verschil?", n)]
        begin = _r(f"{n} {afk} = _", f"1 {afk} is {g(een)}." if n > 1 else "Hoeveel is dat waard?", g(verschil))
        if vorm == "plaats_uit":
            meer = d["woord"] == "meer"
            return [begin, _r(f"{g(x)} {'+' if meer else '−'} {g(verschil)} = _", "Meer (of na) is erbij, minder (of vóór) is eraf.", g(t))]
        groter = d["woord"] == "minder"
        return [begin, _k("het getal dat je zoekt is ", "groter" if groter else "kleiner", "",
                          f"{g(t)} is {d['woord']}. Wat is het andere getal dan?", ("groter", "kleiner")),
                _r(f"{g(t)} {'+' if groter else '−'} {g(verschil)} = _", "Groter is erbij, kleiner is eraf.", g(x))]
    if vorm == "samen":
        a, b, u25, u20 = d["a"], d["b"], D(d["u25"]), D(d["u20"])
        return [_r(f"{a} × {g(u25)} = _", "Reken elk stuk apart uit.", g(a * u25)), _r(f"{b} × {g(u20)} = _", "Nu het tweede stuk.", g(b * u20)),
                _som([a * u25, b * u20], v.antwoord, "Tel de 2 stukken samen.")]
    k = d["k"]     # meer_dan_keer
    return [_r(f"{k} × {g(u)} = _", "Reken eerst het stuk met keer uit.", g(k * u)),
            _r(f"{g(x)} − {g(k * u)} = _", "Hoeveel meer is het? Zoek het verschil.", g(v.antwoord))]


PLAATS = {"cijfer": _op_plaats, "waarde": _op_plaats, "samenstellen": _samenstellen, "herstructureren": _herstructureren, "schrijven": _schrijven,
          "lezen": _lezen, "miljoen": _miljoen, "romeins": _romeins, "relatie": _relatie, "stap": _relatie}


# ---- deelbaarheid ----------------------------------------------------------------------------------------------

def _kenmerk(n, deler):
    """De regels die het kenmerk toepassen, tot en met het getal dat telt (de som, of de laatste cijfers)."""
    if deler in (3, 6, 9):
        som = sum(map(int, str(n)))
        return som, _r(f"{' + '.join(str(n))} = _", "Tel de cijfers op.", som)
    if deler in (2, 5, 10):
        return n % 10, _r(f"het laatste cijfer van {g(D(n))} is _", "Alleen het laatste cijfer telt.", n % 10)
    return n % 100, _r(f"de laatste 2 cijfers van {g(D(n))} zijn _", "Alleen de laatste 2 cijfers tellen.", str(n)[-2:])


def _deelbaarheid(v):
    d, s = v.data, v.data["soort"]
    if s == "deelbaar":
        n, deler = d["n"], d["deler"]
        telt, regel = _kenmerk(n, deler)
        slot = _k(f"{g(D(n))} is deelbaar door {deler}: ", v.antwoord, "", {
            2: "Is dat cijfer 0, 2, 4, 6 of 8?", 5: "Is dat cijfer 0 of 5?", 10: "Is dat cijfer 0?", 100: "Zijn dat 2 nullen?",
            25: "Is dat 00, 25, 50 of 75?", 6: "Het moet allebei kloppen: even, én de som deelbaar door 3."}.get(deler, "Is er geen rest?"), JA_NEE)
        if deler == 6:
            return [_k(f"{n % 10} is ", "oneven" if n % 2 else "even", "", "Kijk eerst naar het laatste cijfer: deelbaar door 2?", ("even", "oneven")),
                    regel, _r(f"{telt} : 3 geeft rest _", "Is de som deelbaar door 3?", telt % 3), slot]
        return [regel] + ([_r(f"{telt} : {deler} geeft rest _", "Deel dat getal.", telt % deler)] if deler in (3, 4, 9) else []) + [slot]
    if s == "rest":
        telt, regel = _kenmerk(d["n"], d["deler"])
        return [regel, _r(f"{telt} : {d['deler']} geeft rest _", "Dat is ook de rest van het hele getal.", telt % d["deler"])]
    if s == "priem":
        n = d["n"]
        kleinste = next(x for x in range(2, n + 1) if n % x == 0)
        return [_r(f"het kleinste getal na 1 dat past in {n}, is _", "Probeer 2, 3, 5 en 7. Past er geen enkel? Dan is het het getal zelf.", kleinste),
                _k(f"{n} is een priemgetal: ", v.antwoord, "", "Een priemgetal kan je alleen delen door 1 en door zichzelf.", JA_NEE)]
    if s == "delers":
        n = d["n"]
        paren = [(a, n // a) for a in range(1, n + 1) if n % a == 0 and a * a <= n]
        return [_r(f"{n} = {a} × _", "Zoek de delers per 2." if a == 1 else "Zoek het volgende paar.", b) for a, b in paren] + [
            _r("zoveel verschillende getallen: _", "Tel alle getallen van de paren. Staat er 2 keer hetzelfde? Dat telt 1 keer.", g(v.antwoord))]
    klein, groot = sorted((d["a"], d["b"]))
    if s == "ggd":
        def rij(n):
            delers = [x for x in range(1, n + 1) if n % x == 0]
            gat = max(1, len(delers) - 2)
            return _r(f"delers van {n}: " + ", ".join("_" if i == gat else str(x) for i, x in enumerate(delers)), "Schrijf alle delers op.", delers[gat])
        return [rij(klein), rij(groot), _r("het grootste getal dat in allebei de rijen staat: _", "Begin achteraan in de kortste rij.", g(v.antwoord))]
    return [_r(f"veelvouden van {groot}: {groot}, _, {3 * groot}, {4 * groot} …", "Neem de tafel van het grootste getal.", 2 * groot),
            _r(f"het eerste dat ook deelbaar is door {klein}: _", "Loop de rij af. Vind je het nog niet? Doe dan verder.", g(v.antwoord))]


# ---- de getallenlijn -------------------------------------------------------------------------------------------

def _springen(v):
    d = v.data
    van, sprong = (d["nu"], d["verschil"]) if d["soort"] == "temperatuur" else (d["a"], d["sprong"])
    naar, op = van + sprong, "+" if sprong > 0 else "−"
    kanten = ("omlaag", "omhoog") if d["soort"] == "temperatuur" else ("naar links", "naar rechts")
    uit = [_k("ik ga ", kanten[sprong > 0], "", "Kouder is omlaag, warmer is omhoog." if d["soort"] == "temperatuur" else "Min is naar links, plus is naar rechts.", kanten)]
    if van * naar < 0:
        uit += [_r(f"van {g(D(van))} tot 0 is _", "Ga eerst tot 0.", abs(van)),
                _r(f"{abs(sprong)} − {abs(van)} = _", "Hoeveel moet je dan nog verder?", abs(naar))]
    return uit + [_r(f"{g(D(van))} {op} {abs(sprong)} = _", "Waar kom je uit? Links van 0 staat er een min voor.", g(D(naar)))]


def _afstand(v):
    a, b = v.data["a"], v.data["b"]
    if a < 0 < b:
        return [_r(f"van {g(D(a))} tot 0 is _", "Tel eerst tot 0.", -a), _r(f"van 0 tot {b} is _", "En dan van 0 verder.", b),
                _som([D(-a), D(b)], v.antwoord, "Tel de 2 stukken samen.")]
    return [_r(f"van {g(D(a))} tot {g(D(b))} is _", "Tel de sprongen van 1.", b - a)]


def _bekende_sprongen(v):
    """De getallen van de rij, en de plaatsen i waar i en i + 1 er allebei staan."""
    rij, gat = [D(x) for x in v.data["rij"]], v.data["gat"]
    return rij, gat, [i for i in range(4) if gat not in (i, i + 1)]


def _sprong(rij, i, uitleg):
    stap = rij[i + 1] - rij[i]
    return _r(f"van {g(rij[i])} naar {g(rij[i + 1])}: {'+' if stap > 0 else '−'} _", uitleg, g(abs(stap)))


def _rij(v):
    rij, gat, bekend = _bekende_sprongen(v)
    stap = rij[1] - rij[0]
    return [_sprong(rij, bekend[0], "Neem 2 getallen naast elkaar. Hoeveel komt erbij, of gaat eraf?"),
            _r(f"{g(rij[gat - 1])} {'+' if stap > 0 else '−'} {g(abs(stap))} = _", "Doe dezelfde sprong bij het getal vóór het gat.", g(rij[gat]))]


def _patroon(v):
    d = v.data
    rij, gat, bekend = _bekende_sprongen(v)
    i, j = bekend[:2]
    uit = [_sprong(rij, i, "Bekijk de eerste sprong."), _sprong(rij, j, "Bekijk nog een sprong. Is ze even groot?")]
    vorige = rij[gat - 1]
    if d["vorm"] == "maal":
        eerste = f"+ {g(rij[i + 1] - rij[i])}"
        return uit + [_k("elke keer ", f"× {d['f']}", "", "De sprong blijft niet gelijk. Kan het een maal zijn?", (eerste, f"× {d['f']}")),
                      _r(f"{g(vorige)} × {d['f']} = _", "Doe dat met het getal vóór het gat.", g(rij[gat]))]
    stap = rij[gat] - vorige
    wat = ("De sprong wordt telkens evenveel groter. Hoe groot is ze bij het gat?" if d["vorm"] == "groei" else
           "Er zijn 2 sprongen, om beurten. Welke komt er bij het gat?")
    return uit + [_r(f"de sprong bij het gat: {'+' if stap > 0 else '−'} _", wat, g(abs(stap))),
                  _r(f"{g(vorige)} {'+' if stap > 0 else '−'} {g(abs(stap))} = _", "Spring van het getal vóór het gat.", g(rij[gat]))]


def _voor_na(v):
    d = v.data
    kanten = "1 stap terug", "1 stap verder"
    return [_k(f"net {'na' if d['na'] else 'vóór'} is ", kanten[d["na"]], "", "Kijk in welke richting je telt.", kanten),
            _r(f"{g(D(d['g']))} {'+' if d['na'] else '−'} {fmt(D(d['stap']))} = _", "Tel die ene stap.", g(v.antwoord))]


def _na_de_komma(x):
    return max(0, -x.normalize().as_tuple().exponent)


def _even_lang(waarden):
    """Kommagetallen met evenveel cijfers na de komma: 0,5 = 0,50."""
    lang = max(map(_na_de_komma, waarden))
    return [_r(f"{g(w)} = _", "Maak de getallen even lang: zet er nullen achter.", _aangevuld(w, lang)) for w in dict.fromkeys(waarden) if _na_de_komma(w) < lang]


def _aangevuld(w, lang):
    tekst = g(w)
    return tekst + ("" if "," in tekst else ",") + "0" * (lang - _na_de_komma(w))


def _omgezet(d, waarden):
    """Breuk en procent als kommagetal."""
    return [_r(f"{t} = _", "Maak er een kommagetal van.", fmt(w)) for w, t in zip(waarden, d["vormen"]) if t != fmt(w)]


WAAR = "Staan er mintekens? Verder naar links is kleiner."
CIJFERS = "Meer cijfers voor de komma is groter. Evenveel? Vergelijk dan van links naar rechts."


def _vergelijk(v):
    d = v.data
    a, b = D(d["a"]), D(d["b"])
    ta, tb = d.get("vormen") or (g(a), g(b))
    begin = _omgezet(d, (a, b)) if "vormen" in d else _even_lang((a, b)) if a > 0 and b > 0 else []
    teken = "<" if a < b else ">" if a > b else "="
    uit = begin + [_k(f"{ta} ", teken, f" {tb}", WAAR if a < 0 or b < 0 else "Vergelijk nu de getallen." if begin else CIJFERS, TEKENS)]
    if d["soort"] == "klopt":
        uit.append(_k(f"{ta} {d['teken']} {tb} klopt: ", v.antwoord, "", "≤ klopt bij kleiner en bij gelijk. ≥ klopt bij groter en bij gelijk.", JA_NEE))
    return uit


def _ordenen(v):
    d = v.data
    waarden = [D(x) for x in d["getallen"]]
    teksten = d.get("vormen") or [g(w) for w in waarden]
    begin = _omgezet(d, waarden) if "vormen" in d else []
    uitleg = WAAR if min(waarden) < 0 else "Vergelijk nu de kommagetallen." if begin else CIJFERS
    if d["soort"] == "grootste":
        return begin + [_k(f"het {'grootste' if d['groot'] else 'kleinste'} is ", v.antwoord, "", uitleg, teksten)]
    omlaag = d["teken"] == ">"
    paren, uit = sorted(zip(waarden, teksten), reverse=omlaag), []
    for i, (_, tekst) in enumerate(paren[:2 if begin else -1]):
        over = [t for t in teksten if t not in [p[1] for p in paren[:i]]]
        uit.append(_k(f"het {'grootste' if omlaag else 'kleinste'} is " if not i else "daarna komt ", tekst, "",
                      uitleg if not i else "Zoek opnieuw, bij wat er overblijft.", over))
    return begin + uit + [Keuzeregel(v.antwoord, "Zo gaat het verder tot het laatste.", (len(v.antwoord) - len(paren[-1][1]), len(v.antwoord)),
                                     "Zo gaat het verder tot het laatste.", tuple(teksten))]


LIJN = {"sprong": _springen, "temperatuur": _springen, "afstand": _afstand, "rij": _rij, "patroon": _patroon, "voor_na": _voor_na,
        "vergelijk": _vergelijk, "klopt": _vergelijk, "grootste": _ordenen, "orden": _ordenen}


def _per_soort(tabel):
    return lambda v: tabel[v.data["soort"]](v)


REGELS = {
    "wiskunde.getallen.plaatswaarde": _per_soort(PLAATS),
    "wiskunde.getallen.getallenkennis": _per_soort(PLAATS),
    "wiskunde.getallen.deelbaarheid": _deelbaarheid,
    "wiskunde.getallen.getallenlijn": _per_soort(LIJN),
}
