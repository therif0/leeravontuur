"""Rekenen met inzicht (werk/wiskunde, W3 · 0.48): handig rekenen, bewerkingen begrijpen en delen met rest.

Geen eigen onderwerpen: het zijn soorten vragen bij de onderwerpen van Hoofdrekenen, door elkaar met de andere
(de regel "inpassen, niet verspreiden" van de ontwikkelaar). Hier staan de makers, de uitleg, de tips en de diagnose;
hoofdrekenen.py kiest de soort en stuurt door.

- Maal- en deeltafels: delen met rest (`rest`), de namen product en quotiënt (`namen`), de rekenvolgorde
  (`volgorde`, vanaf L5 met haakjes) en welke bewerking past bij een kort verhaal (`verhaal`).
- Optellen en aftrekken: schakelen (25 + 38 + 75), het verschil blijft gelijk (83 − 29 = 84 − 30), de namen som en
  verschil, het verhaal, en "welke berekening geeft hetzelfde?" (`welke_manier`).
- Slim × en :: × 5 = × 10 : 2, × 25, × 0,5 … (`maal_handig`), schakelen (4 × 17 × 25) en `welke_manier`.
"""

import json
import re
from decimal import Decimal
from fractions import Fraction

from ..getal import fmt, fmt_groot
from ..klad import oplossing_van
from ..modellen import meerkeuze
from ..onderwerp import Vraag
from ..werkwijze import hoofdletter
from .vraagstukken import MAP

D = Decimal
VERHALEN = json.loads((MAP / "bewerkingsverhalen.json").read_text(encoding="utf-8"))
NAMEN = json.loads((MAP / "werelden.json").read_text(encoding="utf-8"))["namen"]
OPS = ("+", "−", "×", ":")

TAFEL_SOORTEN = ("rest", "namen", "volgorde", "verhaal")
PLUSMIN_SOORTEN = ("schakelen", "gelijk_verschil", "namen", "verhaal", "welke_manier")
SPLITS_SOORTEN = ("maal_handig", "schakelen", "welke_manier")

DENKFOUTEN = {"rest_te_groot": "bij delen met rest een rest die groter is dan de deler",
              "rest_vergeten": "bij delen met rest de rest vergeten",
              "naam_verward": "som, verschil, product of quotiënt verward",
              "rekenvolgorde": "van links naar rechts gerekend in plaats van eerst × en :",
              "haakjes_vergeten": "niet eerst uitgerekend wat tussen haakjes staat",
              "verhaal_bewerking": "de verkeerde bewerking gekozen bij een verhaal",
              "gelijk_verschil_kant": "bij 'het verschil blijft gelijk' de getallen niet evenveel veranderd",
              "handig_deling_vergeten": "bij × 5, × 25 of × 50 vergeten te delen na × 10 of × 100",
              "maal_klein_omgekeerd": "bij × 0,5 of × 0,25 groter gemaakt in plaats van kleiner",
              "welke_manier_fout": "een berekening gekozen die niet hetzelfde geeft"}

UITLEG_OP = {"+": "Er komt iets bij: optellen.",
             "−": "Er gaat iets af, of je zoekt wat overblijft: aftrekken.",
             "×": "Groepjes van evenveel: vermenigvuldigen.",
             ":": "Eerlijk verdelen, of groepjes maken: delen."}
NAAM_OP = {"som": ("+", "de som van {a} en {b}", "een optelling"),
           "verschil": ("−", "het verschil tussen {a} en {b}", "een aftrekking"),
           "product": ("×", "het product van {a} en {b}", "een vermenigvuldiging"),
           "quotiënt": (":", "het quotiënt van {a} en {b}", "een deling")}
HANDIG = {"5": (10, 2, "× 5 = × 10 en dan : 2"), "50": (100, 2, "× 50 = × 100 en dan : 2"),
          "25": (100, 4, "× 25 = × 100 en dan : 4"), "0.5": (1, 2, "× 0,5 = de helft nemen (: 2)"),
          "0.25": (1, 4, "× 0,25 = een kwart nemen (: 4)")}


def reken(a, op, b):
    a, b = Fraction(a), Fraction(b)
    return {"+": a + b, "−": a - b, "×": a * b, ":": a / b}[op]


def waarde(uitdrukking):
    """De waarde van een berekening zoals "254 + 100 − 2" of "(3 + 4) × 5" (alleen wat deze module zelf maakt)."""
    t = uitdrukking.replace("×", "*").replace("−", "-").replace(":", "/")
    if not re.fullmatch(r"[\d+\-*/() ]+", t):
        raise ValueError(uitdrukking)
    tokens = re.findall(r"\d+|[+\-*/()]", t)
    return _som(tokens, 0)[0]


def _som(tok, i):
    x, i = _product(tok, i)
    while i < len(tok) and tok[i] in "+-":
        op = tok[i]
        y, i = _product(tok, i + 1)
        x = x + y if op == "+" else x - y
    return x, i


def _product(tok, i):
    x, i = _factor(tok, i)
    while i < len(tok) and tok[i] in "*/":
        op = tok[i]
        y, i = _factor(tok, i + 1)
        x = x * y if op == "*" else x / y
    return x, i


def _factor(tok, i):
    if tok[i] == "(":
        x, i = _som(tok, i + 1)
        return x, i + 1
    return Fraction(int(tok[i])), i + 1


def _getal(x):
    return D(x.numerator) / D(x.denominator) if isinstance(x, Fraction) else D(x)


# ---- delen met rest ------------------------------------------------------------------------------

REST = re.compile(r"^\s*(\d+)\s*(?:r|rest)\s*(\d+)\s*$", re.IGNORECASE)


def lees_rest(tekst):
    """"7 r 1", "7 rest 1" of "7R1" → "7 rest 1"; een getal alleen ("7") → "7 rest 0"."""
    t = (tekst or "").strip()
    m = REST.match(t)
    if m:
        return f"{int(m.group(1))} rest {int(m.group(2))}"
    return f"{int(t)} rest 0" if t.isdigit() else None


def _rest_delen(tekst):
    m = REST.match(tekst or "")
    return (int(m.group(1)), int(m.group(2))) if m else (None, None)


def maak_rest(oid, tafels, max_factor, rng, tafel=None):
    deler = tafel if tafel and tafel > 1 else rng.choice([t for t in tafels if t > 1])
    q, r = rng.randint(1, max_factor), rng.randint(1, deler - 1)
    n = q * deler + r
    d = {"soort": "rest", "tafel": deler, "n": n, "q": q, "r": r, "onderwerp": "rest"}
    return Vraag(oid, f"{oid}:rest:{n}:{deler}", f"{n} : {deler} =", f"{q} rest {r}", data=d, invoer="rest")


def uitleg_rest(d):
    n, deler, q, r = d["n"], d["tafel"], d["q"], d["r"]
    return [f"In de tafel van {deler}: {q} × {deler} = {q * deler} (zo dicht mogelijk bij {n}, niet erover).",
            f"{n} − {q * deler} = {r}: dat is de rest. Dus {n} : {deler} = {q} rest {r}."]


def diagnose_rest(d, gegeven):
    q, r = _rest_delen(gegeven)
    if q is None:
        return None
    deler = d["tafel"]
    if r >= deler:
        return "rest_te_groot", f"De rest moet kleiner zijn dan {deler}: dan kan er nog een groepje bij."
    if r == 0 and q == d["q"]:
        return "rest_vergeten", f"Er blijft nog iets over: schrijf ook de rest, bv. {q} r … (Enter)."
    return None


# ---- de namen: som, verschil, product, quotiënt -------------------------------------------------

def maak_namen(oid, namen, rng, groot=100, op_vast=None):
    namen = [n for n in namen if op_vast is None or NAAM_OP[n][0] == op_vast] or list(namen)
    naam = rng.choice(namen)
    op, zin, _ = NAAM_OP[naam]
    if op in "+−":
        a = rng.randint(max(20, groot // 10), max(30, groot // 2))
        b = rng.randint(5, a - 1)
    elif op == "×":
        a, b = rng.randint(2, 9), rng.randint(3, 12)
    else:
        b = rng.randint(2, 9)
        a = b * rng.randint(2, 10)
    d = {"soort": "namen", "naam": naam, "op": op, "a": a, "b": b, "onderwerp": "namen", "klad": "nee"}
    zin = zin.format(a=fmt_groot(D(a)), b=fmt_groot(D(b)))
    return Vraag(oid, f"{oid}:namen:{naam}:{a}:{b}", f"Hoeveel is {zin}?", _getal(reken(a, op, b)), data=d)


def uitleg_namen(d):
    op, zin, wat = NAAM_OP[d["naam"]]
    a, b = d["a"], d["b"]
    zin = zin.format(a=fmt_groot(D(a)), b=fmt_groot(D(b)))
    return [f"{hoofdletter(zin)} is de uitkomst van {wat}: {fmt_groot(D(a))} {op} {fmt_groot(D(b))} = "
            f"{fmt_groot(_getal(reken(a, op, b)))}.",
            "som = +   verschil = −   product = ×   quotiënt = :"]


def diagnose_namen(d, getal):
    a, b, op = d["a"], d["b"], d["op"]
    for ander in OPS:
        if ander != op and getal == _getal(reken(a, ander, b)) and (ander != ":" or a % b == 0):
            _, _, wat = NAAM_OP[d["naam"]]
            return "naam_verward", f"{d['naam'].capitalize()} is de uitkomst van {wat} ({op}), niet van {ander}."
    return None


# ---- de rekenvolgorde ----------------------------------------------------------------------------------

def maak_volgorde(oid, haakjes, rng):
    vormen = ["a+b×c", "a−b×c", "a+b:c"] + (["(a+b)×c", "a×(b−c)", "(a−b):c"] if haakjes else [])
    for _ in range(100):
        vorm = rng.choice(vormen)
        a, b, c = rng.randint(2, 20), rng.randint(2, 9), rng.randint(2, 9)
        if vorm == "a+b×c":
            tekst, eerst, juist, naief = f"{a} + {b} × {c}", (b, "×", c), a + b * c, (a + b) * c
        elif vorm == "a−b×c":
            a = b * c + rng.randint(1, 20)
            tekst, eerst, juist, naief = f"{a} − {b} × {c}", (b, "×", c), a - b * c, (a - b) * c
        elif vorm == "a+b:c":
            b = c * rng.randint(2, 9)
            tekst, eerst, juist, naief = f"{a} + {b} : {c}", (b, ":", c), a + b // c, Fraction(a + b, c)
        elif vorm == "(a+b)×c":
            tekst, eerst, juist, naief = f"({a} + {b}) × {c}", (a, "+", b), (a + b) * c, a + b * c
        elif vorm == "a×(b−c)":
            b = c + rng.randint(1, 8)
            a = rng.randint(2, 9)
            tekst, eerst, juist, naief = f"{a} × ({b} − {c})", (b, "−", c), a * (b - c), a * b - c
        else:
            b = rng.randint(2, 20)
            a = b + c * rng.randint(2, 9)
            tekst, eerst, juist, naief = f"({a} − {b}) : {c}", (a, "−", b), (a - b) // c, a - Fraction(b, c)
        if juist != naief:
            break
    x, op, y = eerst
    tussen = int(reken(x, op, y))
    d = {"soort": "volgorde", "vorm": vorm, "tekst": tekst, "eerst": [x, op, y], "tussen": tussen,
         "naief": str(naief), "onderwerp": "volgorde"}
    return Vraag(oid, f"{oid}:volgorde:{tekst}", f"{tekst} =", D(juist), data=d)


def oplossing_volgorde(d, antwoord):
    x, op, y = d["eerst"]
    rest = d["tekst"].replace(f"({x} {op} {y})", str(d["tussen"])).replace(f"{x} {op} {y}", str(d["tussen"]), 1)
    return oplossing_van(f"{x} {op} {y} = {d['tussen']}", f"{rest} = {fmt(antwoord)}")


def uitleg_volgorde(d, antwoord):
    x, op, y = d["eerst"]
    rest = d["tekst"].replace(f"({x} {op} {y})", str(d["tussen"])).replace(f"{x} {op} {y}", str(d["tussen"]), 1)
    regel = "Eerst wat tussen haakjes staat." if "(" in d["tekst"] else "Eerst × en :, dan pas + en −."
    return [regel, f"{x} {op} {y} = {d['tussen']}, dan {rest} = {fmt(antwoord)}."]


def diagnose_volgorde(d, getal):
    if getal == _getal(Fraction(d["naief"])):
        if "(" in d["tekst"]:
            return "haakjes_vergeten", "Wat tussen haakjes staat, reken je eerst."
        return "rekenvolgorde", "Je rekende van links naar rechts. Eerst × en :, dan pas + en −."
    return None


# ---- welke bewerking past bij het verhaal? ------------------------------------------------------------

def maak_verhaal(oid, ops, rng, op_vast=None):
    op = op_vast if op_vast in ops else rng.choice(ops)
    if op in "+−":
        a = rng.randint(20, 95)
        b = rng.randint(3, min(19, a - 1))
    elif op == "×":
        a, b = rng.randint(2, 9), rng.randint(2, 9)
    else:
        b = rng.randint(2, 9)
        a = b * rng.randint(2, 9)
    i = rng.randrange(len(VERHALEN[op]))
    zin = VERHALEN[op][i].format(wie=rng.choice(NAMEN), a=a, b=b)
    d = {"soort": "verhaal", "op": op, "a": a, "b": b, "verhaal": i, "onderwerp": "verhaal", "klad": "nee"}
    return Vraag(oid, f"{oid}:verhaal:{op}:{i}:{a}:{b}", f"Welke bewerking past?  {zin}", invoer="meerkeuze", data=d,
                 **meerkeuze([f"{a} {o} {b}" for o in OPS], f"{a} {op} {b}"))


def diagnose_verhaal(d, gekozen):
    return "verhaal_bewerking", "Lees nog eens: komt er iets bij, gaat er iets af, zijn het groepjes van evenveel, " \
                                "of wordt er verdeeld?"


# ---- handig optellen en aftrekken ---------------------------------------------------------------------

def maak_schakelen_plus(oid, rng):
    x = rng.choice([n for n in range(11, 90) if n % 10])
    y, m = 100 - x, rng.randint(11, 99)
    return vraag_schakelen_plus(oid, [x, m, y] if rng.random() < 0.5 else [y, m, x], (x, y))


def vraag_schakelen_plus(oid, getallen, paar):
    d = {"soort": "schakelen", "strategie": "schakelen", "op": "+", "getallen": getallen, "paar": list(paar),
         "onderwerp": "plus schakelen"}
    tekst = " + ".join(map(str, getallen))
    return Vraag(oid, f"{oid}:plus schakelen:{tekst}", f"{tekst} =", D(sum(getallen)), data=d)


VERSCHIL_ROND = (30, 40, 50, 60, 70, 80, 90, 100, 200)


def maak_gelijk_verschil(oid, rng):
    c = rng.choice([1, 1, 2])
    b = rng.choice(VERSCHIL_ROND) - c
    return vraag_gelijk_verschil(oid, rng.choice(gelijk_verschil_eerste(b)), b, c)


def gelijk_verschil_eerste(b):
    """Wat er vóór − b past."""
    return range(b + 11, b + 151)


def vraag_gelijk_verschil(oid, a, b, c):
    d = {"soort": "gelijk_verschil", "strategie": "gelijk_verschil", "op": "−", "a": a, "b": b, "c": c,
         "onderwerp": "min gelijk_verschil"}
    return Vraag(oid, f"{oid}:min gelijk_verschil:{a}-{b}", f"Het verschil blijft gelijk: {a} − {b} = {a + c} − …",
                 D(b + c), data=d)


def maak_welke_plusmin(oid, rng, op_vast=None):
    op = op_vast if op_vast in ("+", "−") else rng.choice("+−")
    for _ in range(50):
        c, rond = rng.choice([1, 2]), rng.choice([100, 200, 50])
        n, a = rond - c, rng.randint(120, 499)
        if op == "−" and a < n:         # nooit onder 0
            continue
        if op == "+":
            juist = f"{a} + {rond} − {c}"
            fout = [f"{a} + {rond} + {c}", f"{a} − {rond} + {c}", f"{a - c} + {rond} + {c}"]
        else:
            juist = f"{a} − {rond} + {c}"
            fout = [f"{a} − {rond} − {c}", f"{a} + {rond} − {c}", f"{a + c} − {rond} + {c}"]
        if _verschillend(juist, fout, reken(a, op, n)):
            break
    d = {"soort": "welke_manier", "strategie": "welke_manier", "op": op, "a": a, "n": n, "rond": rond, "c": c,
         "onderwerp": f"{'plus' if op == '+' else 'min'} welke_manier", "klad": "nee"}
    return Vraag(oid, f"{oid}:{d['onderwerp']}:{a}{op}{n}", f"Welke berekening geeft hetzelfde als {a} {op} {n}?",
                 invoer="meerkeuze", data=d, **meerkeuze([juist] + fout, juist, rng))


def _verschillend(juist, fout, verwacht):
    waarden = [waarde(juist)] + [waarde(f) for f in fout]
    return waarden[0] == verwacht and len(set(waarden)) == len(waarden)


def oplossing_plusmin(d, antwoord):
    s = d["strategie"]
    if s == "schakelen":
        x, y = d["paar"]
        m = sum(d["getallen"]) - x - y
        return oplossing_van(f"{x} + {y} = {x + y}", f"{x + y} + {m} = {fmt(antwoord)}")
    if s == "gelijk_verschil":
        return oplossing_van(f"{d['b']} + {d['c']} = {d['b'] + d['c']}")
    if s == "namen" and d["op"] in "+−":
        return oplossing_van(f"{d['a']} {d['op']} {d['b']} = {fmt(antwoord)}")
    return None


def uitleg_plusmin(d, antwoord):
    s = d["strategie"]
    if s == "schakelen":
        x, y = d["paar"]
        m = sum(d["getallen"]) - x - y
        return [f"Schakelen: tel eerst {x} + {y} = 100 (een rond getal).", f"100 + {m} = {fmt(antwoord)}."]
    if s == "gelijk_verschil":
        a, b, c = d["a"], d["b"], d["c"]
        return [f"{a} wordt {a + c} (+ {c}), dus {b} wordt ook + {c}: {b + c}.",
                f"{a + c} − {b + c} = {a - b}: makkelijk, want {b + c} is rond."]
    if s == "namen":
        return uitleg_namen(d)
    if s == "verhaal":
        return [UITLEG_OP[d["op"]], f"{d['a']} {d['op']} {d['b']}"]
    return uitleg_welke(d)


def uitleg_welke(d):
    a, n, rond, c, op = d["a"], d["n"], d["rond"], d["c"], d["op"]
    if op == "×":
        return [f"{n} is {c} minder dan {rond}: reken {rond} × {a}, en neem er {c} × {a} af.",
                f"{rond} × {a} − {c} × {a} = {rond * a} − {c * a} = {n * a}"]
    if op == "+":
        return [f"{n} is bijna {rond}: tel {rond} erbij, en neem er dan {c} af (je telde {c} te veel).",
                f"{a} + {rond} − {c} = {a + n}"]
    return [f"{n} is bijna {rond}: neem {rond} weg, en tel er dan {c} bij (je nam {c} te veel weg).",
            f"{a} − {rond} + {c} = {a - n}"]


def tip_plusmin(d):
    return {"schakelen": "Welke twee getallen geven samen een rond getal? Tel die eerst op.",
            "gelijk_verschil": "Maak allebei de getallen evenveel groter (of kleiner): het verschil blijft gelijk.",
            "namen": "som = +, verschil = −, product = ×, quotiënt = :",
            "verhaal": "Komt er iets bij (+), gaat er iets af (−), zijn het groepjes (×) of verdeel je (:)?",
            "welke_manier": "Reken elke berekening ruw na. Compenseren: te veel erbij? Dan er weer iets af."}[d["strategie"]]


def diagnose_plusmin(d, getal):
    s = d["strategie"]
    if s == "gelijk_verschil":
        a, b, c = d["a"], d["b"], d["c"]
        if getal == b - c:
            return "gelijk_verschil_kant", f"Maak allebei evenveel groter: {a} wordt {a + c}, dus {b} wordt {b + c}."
        if getal == a - b:
            return None
    if s == "namen":
        return diagnose_namen(d, getal)
    if s == "verhaal":
        return diagnose_verhaal(d, getal)
    if s == "welke_manier":
        return "welke_manier_fout", "Reken die berekening na: ze geeft niet hetzelfde."
    return None


# ---- slim × en : ---------------------------------------------------------------------------------------

def handige_getallen(f):
    """De getallen die je met deze handige factor vermenigvuldigt: ze komen uit bij het delen."""
    m, k, _ = HANDIG[f]
    return tuple(a for a in (k * i for i in range(3, 50 if m > 1 else 100)) if m == 1 or a % 10)


def maak_maal_handig(oid, factoren, rng):
    f = rng.choice(factoren)
    m, k, _ = HANDIG[f]
    a = k * rng.randint(3, 49 if m > 1 else 99)
    if m > 1 and a % 10 == 0:
        a += k
    return vraag_maal_handig(oid, a, f)


def vraag_maal_handig(oid, a, f):
    d = {"soort": "maal_handig", "a": a, "f": f, "onderwerp": "maal_handig", "klad": "ja"}
    return Vraag(oid, f"{oid}:maal_handig:{a}x{f}", f"{a} × {fmt(D(f))} =", D(a) * D(f), data=d)


def oplossing_maal_handig(d, antwoord):
    a, (m, k, _) = d["a"], HANDIG[d["f"]]
    if m > 1:
        return oplossing_van(f"{a} × {m} = {a * m}", f"{a * m} : {k} = {fmt(antwoord)}")
    return oplossing_van(f"{a} : {k} = {fmt(antwoord)}")


def uitleg_maal_handig(d, antwoord):
    a, (m, k, regel) = d["a"], HANDIG[d["f"]]
    if m > 1:
        return [regel + ".", f"{a} × {m} = {a * m}, en {a * m} : {k} = {fmt(antwoord)}."]
    return [regel + ".", f"{a} : {k} = {fmt(antwoord)}."]


def diagnose_maal_handig(d, getal):
    a, (m, k, _) = d["a"], HANDIG[d["f"]]
    if m > 1 and getal == a * m:
        return "handig_deling_vergeten", f"Je vergat nog te delen: {HANDIG[d['f']][2]}."
    if m == 1 and getal in (a * k, a * 10 // k if a * 10 % k == 0 else None):
        return "maal_klein_omgekeerd", f"× {fmt(D(d['f']))} maakt kleiner: neem {'de helft' if k == 2 else 'een kwart'}."
    return None


RONDE_PAREN = [(2, 5), (4, 25), (5, 20), (2, 50), (4, 5)]
SCHAKEL_MIDDEN = tuple(n for n in range(6, 50) if n % 10)


def maak_schakelen_maal(oid, rng):
    x, y = rng.choice(RONDE_PAREN)
    m = rng.choice(SCHAKEL_MIDDEN)
    return vraag_schakelen_maal(oid, [x, m, y] if rng.random() < 0.5 else [y, m, x], (x, y))


def vraag_schakelen_maal(oid, getallen, paar):
    (x, y), m = paar, getallen[1]
    d = {"soort": "schakelen", "getallen": getallen, "paar": [x, y], "onderwerp": "schakelen", "klad": "ja"}
    tekst = " × ".join(map(str, getallen))
    return Vraag(oid, f"{oid}:schakelen:{tekst}", f"{tekst} =", D(x * y * m), data=d)


def maak_welke_maal(oid, rng):
    for _ in range(50):
        c, rond, a = rng.choice([1, 2]), rng.choice([100, 50, 20]), rng.randint(3, 9)
        n = rond - c
        juist = f"{rond} × {a} − {c} × {a}"
        fout = [f"{rond} × {a} − {c}", f"{rond} × {a} + {c} × {a}", f"{rond - 10} × {a} + {10 - c}"]
        if _verschillend(juist, fout, n * a):
            break
    d = {"soort": "welke_manier", "op": "×", "a": a, "n": n, "rond": rond, "c": c, "onderwerp": "welke_manier",
         "klad": "nee"}
    return Vraag(oid, f"{oid}:welke_manier:{n}x{a}", f"Welke berekening geeft hetzelfde als {n} × {a}?",
                 invoer="meerkeuze", data=d, **meerkeuze([juist] + fout, juist, rng))


def oplossing_splits(d, antwoord):
    if d["soort"] == "maal_handig":
        return oplossing_maal_handig(d, antwoord)
    if d["soort"] == "schakelen":
        x, y = d["paar"]
        m = d["getallen"][1]
        return oplossing_van(f"{x} × {y} = {x * y}", f"{x * y} × {m} = {fmt(antwoord)}")
    return None


def uitleg_splits(d, antwoord):
    if d["soort"] == "maal_handig":
        return uitleg_maal_handig(d, antwoord)
    if d["soort"] == "schakelen":
        x, y = d["paar"]
        m = d["getallen"][1]
        return [f"Schakelen: reken eerst {x} × {y} = {x * y} (een rond getal).", f"{x * y} × {m} = {fmt(antwoord)}."]
    return uitleg_welke(d)


def tip_splits(d):
    if d["soort"] == "maal_handig":
        return HANDIG[d["f"]][2] + "."
    if d["soort"] == "schakelen":
        return "Welke twee getallen geven samen een rond getal (10, 100)? Vermenigvuldig die eerst."
    return "Reken elke berekening na. 99 × 7 = 100 × 7, en dan 1 × 7 eraf."


def diagnose_splits(d, getal):
    if d["soort"] == "maal_handig":
        return diagnose_maal_handig(d, getal)
    if d["soort"] == "welke_manier":
        return "welke_manier_fout", "Reken die berekening na: ze geeft niet hetzelfde."
    return None


SPIEKBRIEF = [
    ("HANDIG REKENEN", "accent"),
    ("  Schakelen: 25 + 38 + 75 = 25 + 75 + 38 = 100 + 38   ·   4 × 17 × 25 = 100 × 17", ""),
    ("  Het verschil blijft gelijk: 83 − 29 = 84 − 30 = 54 (allebei + 1)", ""),
    ("  × 5 = × 10 : 2   × 50 = × 100 : 2   × 25 = × 100 : 4   × 0,5 = : 2   × 0,25 = : 4", ""),
    ("", ""),
    ("BEWERKINGEN", "accent"),
    ("  som (+) · verschil (−) · product (×) · quotiënt (:)", ""),
    ("  Eerst wat tussen haakjes staat, dan × en :, dan + en −:  3 + 4 × 5 = 3 + 20 = 23", ""),
    ("  Delen met rest: 29 : 4 = 7 rest 1, want 7 × 4 = 28 en 29 − 28 = 1. De rest < de deler.", ""),
]
