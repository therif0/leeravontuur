"""Getallenrelaties (W8, 0.53): een getal uitdrukken in andere getallen, zoals het werkblad "Structuur van 2500, 5000,
7500 en 10 000" (Kompas 4): "7500 is _ keer 2500", "8000 is het dubbel van _", "6000 is _ H meer dan 2500", en de spin
(één getal, omschrijvingen met een leeg vakje, in de invultabel).

Een structuur is (u25, u20, grootste): de veelvouden van u25 (2500, 5000, 7500, 10 000) en van u20 (2000, 4000 …) tot
en met het grootste getal. De leerlijn geeft per leerjaar de structuren (Plaatswaarde, parameter `relaties`).
Alleen data en logica, geen curses.
"""

from decimal import Decimal
from fractions import Fraction

from ..getal import fmt, fmt_breuk, fmt_groot
from ..modellen import Invultabel, invul_tekst, invul_waarden

D = Decimal

PLAATS_AFK = [(6, "M"), (5, "HD"), (4, "TD"), (3, "D"), (2, "H"), (1, "T"), (0, "E")]
PLAATS_NAAM = {"M": "miljoenen", "HD": "honderdduizendtallen", "TD": "tienduizendtallen", "D": "duizendtallen",
               "H": "honderdtallen", "T": "tientallen", "E": "eenheden"}
VORMEN = ("keer", "dubbel", "helft", "breuk", "plaats_uit", "plaats_terug", "hoeveel_plaats", "samen", "meer_dan_keer")


def structuren(p):
    """De structuren van dit leerjaar als [(u25, u20, grootste)] (Decimals)."""
    return [tuple(D(str(x)) for x in s) for s in p.get("relaties") or [[250, 200, 1000]]]


def _veelvouden(s):
    u25, u20, top = s
    return sorted({u25 * k for k in range(1, int(top / u25) + 1)} | {u20 * k for k in range(1, int(top / u20) + 1)})


def _in_plaats(verschil):
    """Een verschil als "25 H" of "8 D": de grootste plaats waar het een geheel getal van 2 tot 99 is (zoals op het
    werkblad; 1 000 wordt 10 H, niet 1 D). None als dat niet lukt (een kommagetal, of te klein)."""
    for k, afk in PLAATS_AFK:
        n = verschil / D(10) ** k
        if n == n.to_integral_value() and 2 <= n <= 99 and k >= 1:
            return int(n), k, afk
    return None


def g(x):
    return fmt_groot(x)


def maak(rng, p, soort):
    """(tekst, antwoord, invoer, model, data) voor een vraag van de soort "relatie", "spin" of "stap"."""
    s = rng.choice(structuren(p))
    if soort == "spin":
        return _spin(rng, s)
    if soort == "stap":
        return _stap(rng, p)
    for _ in range(200):
        uit = _relatie(rng, s, rng.choice(VORMEN))
        if uit:
            return uit
    return _relatie(rng, s, "keer")


def _relatie(rng, s, vorm):
    u25, u20, top = s
    alle = _veelvouden(s)
    u = rng.choice([u25, u20])
    d = {"vorm": vorm, "u": str(u), "top": str(top)}
    if vorm == "keer":  # 7500 is _ keer 2500
        k = rng.randint(2, int(top / u))
        d.update(x=str(k * u), fout=[str(k * u - u)])
        return f"{g(k * u)} is … keer {g(u)}.", D(k), None, None, d
    if vorm == "dubbel":  # 8000 is het dubbel van _
        y = rng.choice([a for a in alle if 2 * a in alle])
        d.update(x=str(2 * y), fout=[str(4 * y)])
        return f"{g(2 * y)} is het dubbel van …", y, None, None, d
    if vorm == "helft":  # 3000 is de helft van _
        y = rng.choice([a for a in alle if 2 * a in alle])
        d.update(x=str(y), fout=[str(y / 2)])
        return f"{g(y)} is de helft van …", 2 * y, None, None, d
    if vorm == "breuk":  # 2000 is _ van 10 000
        paren = [(a, b) for a in alle for b in alle if b > a and b % a == 0 and 2 <= b / a <= 5]
        if not paren:
            return None
        a, b = rng.choice(paren)
        m = int(b / a)
        d.update(x=str(a), b=str(b), m=m)
        return f"{g(a)} is … van {g(b)}.", Fraction(1, m), "breuk", None, d
    if vorm in ("plaats_uit", "plaats_terug", "hoeveel_plaats"):
        x, t = rng.sample(alle, 2)
        verschil = abs(t - x)
        stuk = _in_plaats(verschil)
        if not stuk:
            return None
        n, k, afk = stuk
        woord = "meer" if t > x else "minder"
        d.update(x=str(x), t=str(t), n=n, k=k, afk=afk, woord=woord)
        if vorm == "plaats_uit":  # 25 H minder dan 10 000 is _
            d["fout"] = [str(x - (t - x)), str(x + (t - x) / 10), str(x + (t - x) * 10)]
            return f"{n} {afk} {woord} dan {g(x)} is …", t, None, None, d
        if vorm == "plaats_terug":  # 7500 is 5 H minder dan _ (de fout op het werkblad: 7000 i.p.v. 8000)
            d["fout"] = [str(t - (x - t)), str(t + (x - t) / 10), str(t + (x - t) * 10)]
            return f"{g(t)} is {n} {afk} {woord} dan …", x, None, None, d
        if t < x:  # 6000 is _ H meer dan 2500: altijd "meer"
            x, t = t, x
            d.update(x=str(x), t=str(t), woord="meer")
        d["fout"] = [str(n * 10), str(D(n) / 10)] if n % 10 == 0 else [str(n * 10)]
        return f"{g(t)} is … {afk} meer dan {g(x)}.", D(n), None, None, d
    if vorm == "samen":  # 2 keer 2500 en 2 keer 2000 is samen _
        a, b = rng.randint(1, 3), rng.randint(1, 3)
        som = a * u25 + b * u20
        if som > top:
            return None
        d.update(a=a, b=b, u25=str(u25), u20=str(u20))
        return f"{a} keer {g(u25)} en {b} keer {g(u20)} is samen …", som, None, None, d
    if vorm == "meer_dan_keer":  # 10 000 is _ meer dan 3 keer 2500
        if top / u < 3:
            return None
        k = rng.randint(2, int(top / u) - 1)
        t = rng.choice([a for a in alle if a > k * u] or [top])
        if t <= k * u:
            return None
        d.update(x=str(t), k=k, fout=[str(t - u), str(t + k * u)])
        return f"{g(t)} is … meer dan {k} keer {g(u)}.", t - k * u, None, None, d
    return None


def _stap(rng, p):
    """Een gewoon getal en een stap van 1 plaats (Rekentaal, 1.21): "3 T vóór 899 is …" of "869 is 3 T minder dan …". De
    vormen zijn plaats_uit en plaats_terug, dus ook hun uitleg, tip en denkfouten."""
    top = max(t for _, _, t in structuren(p))
    while True:
        x = D(rng.randint(int(top) // 10, int(top)))
        k = rng.choice([k for k, _ in PLAATS_AFK if 1 <= k and D(10) ** k < x])
        n, afk = rng.randint(1, 9), dict(PLAATS_AFK)[k]
        verschil, meer = n * D(10) ** k, rng.random() < 0.5
        t = x + verschil if meer else x - verschil
        if 0 < t <= top:
            break
    woord = "meer" if meer else "minder"
    d = {"u": str(D(10) ** k), "top": str(top), "x": str(x), "t": str(t), "n": n, "k": k, "afk": afk, "woord": woord}
    if rng.random() < 0.7:
        d.update(vorm="plaats_uit", fout=[str(x - (t - x)), str(x + (t - x) / 10), str(x + (t - x) * 10)])
        hoe = rng.choice([f"{woord} dan", "na" if meer else "vóór"])
        return f"{n} {afk} {hoe} {g(x)} is …", t, None, None, d
    d.update(vorm="plaats_terug", fout=[str(t - (x - t)), str(t + (x - t) / 10), str(t + (x - t) * 10)])
    return f"{g(t)} is {n} {afk} {woord} dan …", x, None, None, d


SPIN_VORMEN = ("min_top", "meer_dan", "keer", "plaats_minder", "en_en", "minder_dan_keer", "helft")


def _spin(rng, s):
    """Eén getal in het midden; 4 omschrijvingen met een leeg vakje (… = het vakje)."""
    u25, u20, top = s
    alle = [a for a in _veelvouden(s) if a < top]
    for _ in range(200):
        x = rng.choice(alle)
        rijen = []
        for vorm in rng.sample(SPIN_VORMEN, len(SPIN_VORMEN)):
            r = _spin_rij(rng, s, x, vorm)
            if r and r[0] not in [k for k, _, _ in rijen]:
                rijen.append(r)
            if len(rijen) == 4:
                break
        if len(rijen) == 4:
            tabel = Invultabel([k for k, _, _ in rijen], [[None] for _ in rijen])
            d = {"vorm": "spin", "x": str(x), "rijen": [k for k, _, _ in rijen],
                 "antwoorden": [str(a) for _, a, _ in rijen],
                 "omgedraaid": [str(o) if o is not None else None for _, _, o in rijen]}
            return (f"Vul de spin aan: {g(x)} is …", invul_tekst(fmt(a) for _, a, _ in rijen), "invultabel", tabel,
                    d)
    raise ValueError("geen spin")


def _spin_rij(rng, s, x, vorm):
    """(omschrijving, antwoord, het antwoord als meer en minder omgedraaid zijn, of None)."""
    u25, u20, top = s
    if vorm == "min_top":  # _ minder dan 10 000
        return f"… minder dan {g(top)}", top - x, None
    if vorm == "meer_dan":  # 5000 meer dan _
        kleiner = [a for a in _veelvouden(s) if a < x]
        if not kleiner:
            return None
        a = rng.choice(kleiner)
        return f"{g(x - a)} meer dan …", a, x + (x - a)
    if vorm == "keer":  # 3 keer _
        for u in (u25, u20):
            if x % u == 0 and x / u >= 2:
                return f"{int(x / u)} keer …", u, None
        return None
    if vorm == "plaats_minder":  # 5 H minder dan _ (de fout op het werkblad: 7000 i.p.v. 8000)
        verschil = rng.choice([u25 / 5, u25, u20 / 2])
        stuk = _in_plaats(verschil)
        if not stuk or x + verschil > top:
            return None
        n, k, afk = stuk
        return f"{n} {afk} minder dan …", x + verschil, x - verschil
    if vorm == "en_en":  # 3000 en 3000 en _
        kandidaten = [u20 * j for j in range(1, 4) if 2 * u20 * j < x]
        if not kandidaten:
            return None
        a = rng.choice(kandidaten)
        return f"{g(a)} en {g(a)} en …", x - 2 * a, None
    if vorm == "minder_dan_keer":  # 500 minder dan 4 keer _
        for u in (u20, u25):
            for k in range(2, 6):
                verschil = k * u - x
                if 0 < verschil < u:
                    return f"{g(verschil)} minder dan {k} keer …", u, None
        return None
    if vorm == "helft":  # de helft van _
        return ("de helft van …", 2 * x, None) if 2 * x <= top else None
    return None


# ---- uitleg, tip en diagnose -------------------------------------------------------------------------------------

def uitleg(v):
    d, vorm = v.data, v.data["vorm"]
    if vorm == "spin":
        x = D(d["x"])
        return [f"Elke regel moet {g(x)} worden:"] + [
            f"  {r.replace('…', g(D(a)))} = {g(x)}" for r, a in zip(d["rijen"], d["antwoorden"])][:4]
    u = D(d["u"])
    if vorm == "keer":
        x = D(d["x"])
        return [f"Tel met sprongen van {g(u)}: " + ", ".join(g(u * k) for k in range(1, int(x / u) + 1)) + ".",
                f"Dat zijn {int(x / u)} sprongen: {g(x)} = {int(x / u)} × {g(u)}."]
    if vorm == "dubbel":
        return [f"Het dubbel van … is {g(D(d['x']))}: zoek het getal dat 2 keer in {g(D(d['x']))} past.",
                f"{g(D(d['x']))} : 2 = {g(v.antwoord)}."]
    if vorm == "helft":
        return [f"{g(D(d['x']))} is de helft: het hele getal is 2 keer zo groot.",
                f"2 × {g(D(d['x']))} = {g(v.antwoord)}."]
    if vorm == "breuk":
        return [f"{g(D(d['x']))} past {d['m']} keer in {g(D(d['b']))}.",
                f"Dus is {g(D(d['x']))} {fmt_breuk(v.antwoord)} van {g(D(d['b']))}."]
    if vorm in ("plaats_uit", "plaats_terug", "hoeveel_plaats"):
        n, k, afk, x, t = d["n"], d["k"], d["afk"], D(d["x"]), D(d["t"])
        stap = f"{n} {afk} = {n} × {g(D(10) ** k)} = {g(D(n) * D(10) ** k)}"
        if vorm == "plaats_uit":
            teken = "+" if d["woord"] == "meer" else "−"
            return [stap, f"{g(x)} {teken} {g(D(n) * D(10) ** k)} = {g(t)}."]
        if vorm == "plaats_terug":
            groter = d["woord"] == "minder"
            return [stap, f"{g(t)} is {d['woord']}: het andere getal is dus {'groter' if groter else 'kleiner'}.",
                    f"{g(t)} {'+' if groter else '−'} {g(D(n) * D(10) ** k)} = {g(x)}."]
        return [f"Het verschil: {g(t)} − {g(x)} = {g(t - x)}.",
                f"{g(t - x)} = {n} × {g(D(10) ** k)} = {n} {afk}."]
    if vorm == "samen":
        return [f"Reken elk stuk uit en tel op: {v.tekst.split(' is samen')[0]} = {g(v.antwoord)}."]
    if vorm == "meer_dan_keer":
        x, k = D(d["x"]), d["k"]
        return [f"Eerst {k} keer {g(u)} = {g(k * u)}.", f"Dan het verschil: {g(x)} − {g(k * u)} = {g(v.antwoord)}."]
    return []


def tip(v):
    vorm = v.data["vorm"]
    if vorm == "spin":
        return "Elke regel moet het getal in het midden geven. Lees: … minder dan 10 000 = het getal."
    if vorm == "plaats_terug":
        return "Lees de zin goed: is het getal dat je zoekt groter of kleiner? Zet het op de getallenlijn."
    if vorm in ("plaats_uit", "hoeveel_plaats"):
        return "H = honderdtal (100), D = duizendtal (1 000). 25 H = 25 × 100 = 2 500."
    if vorm == "breuk":
        return "Hoeveel keer past het kleine getal in het grote? 2 keer = de helft (1/2), 4 keer = een vierde (1/4)."
    return "Zet de getallen op de getallenlijn en tel met sprongen."


DENKFOUTEN = {"relatie_omgedraaid": "meer en minder omgedraaid (bij een getallenrelatie)",
              "relatie_plaats": "bij een getallenrelatie H, D of T verward (10 keer te veel of te weinig)",
              "relatie_keer_plus": "bij een getallenrelatie keer en min (of plus) verward",
              "relatie_breuk_omgekeerd": "bij een getallenrelatie het aantal keer gegeven in plaats van de breuk"}


def diagnose(v, getal):
    d, vorm = v.data, v.data["vorm"]
    if getal is None or getal == v.antwoord:
        return None
    if vorm == "spin":
        gegeven = invul_waarden(getal) if isinstance(getal, str) else []
        x = D(d["x"])
        for r, o, gv in zip(d["rijen"], d.get("omgedraaid", []), gegeven):
            if o is not None and gv == fmt(D(o)):
                groter = "minder dan" in r
                return "relatie_omgedraaid", f"Bij \"{r}\" is het getal {'groter' if groter else 'kleiner'} dan {g(x)}."
        return None
    fout = [D(f) for f in d.get("fout", [])]
    if vorm in ("plaats_uit", "plaats_terug") and fout:
        if getal == fout[0]:
            return "relatie_omgedraaid", ("Meer en minder omgedraaid. " +
                                          ("Het getal dat je zoekt is groter." if (vorm == "plaats_terug") ==
                                           (d["woord"] == "minder") else "Het getal dat je zoekt is kleiner."))
        if getal in fout[1:]:
            return "relatie_plaats", f"Kijk naar de plaats: {d['n']} {d['afk']} = {g(D(d['n']) * D(10) ** d['k'])}."
    if vorm == "hoeveel_plaats" and getal in fout:
        return "relatie_plaats", f"Tel in {PLAATS_NAAM[d['afk']]}: {g(D(10) ** d['k'])} = 1 {d['afk']}."
    if vorm == "keer" and getal in fout:
        return "relatie_keer_plus", "Je gaf het verschil. Gevraagd is hoeveel keer: tel de sprongen."
    if vorm == "breuk" and getal == d.get("m"):
        return "relatie_breuk_omgekeerd", (f"Het past {d['m']} keer. Als breuk: 1/{d['m']} van {g(D(d['b']))}.")
    return None


# De leerstof van Getallenkennis (0.99.12): per soort vraag een stuk met een eigen kopje en
# een lege regel ertussen: het vak Leerstof toont het stuk dat bij de vraag hoort (`kop`, 1.4.3).
KOPJES = {"meer_minder": "Meer dan en minder dan: zoek je het grote of het kleine getal?", "verschil": "Hoeveel verschil?",
          "keer": "Keer, dubbel, helft, deel", "spin": "De spin: één getal in het midden, elke poot zegt het anders"}
SPIEK = [
    ("  De plaatsen: T = 10 · H = 100 · D = 1 000 · TD = 10 000 · HD = 100 000", "bold"),
    ("  Tel de nullen: H heeft er 2, D 3, TD 4, HD 5.", ""),
    ("  25 H = 2 500 · 35 D = 35 000 · 4 TD = 40 000 · 5 HD = 500 000", ""),
    ("", ""),
    (KOPJES["meer_minder"], "accent"),
    ("  25 000 minder dan 100 000 is …    100 000 − 25 000 = 75 000 (kleiner)", ""),
    ("  25 000 meer dan 60 000 is …       60 000 + 25 000 = 85 000 (groter)", ""),
    ("  Pas op! Staat \"is\" vooraan? Dan is het net omgekeerd:", ""),
    ("  75 000 is 25 000 minder dan …     75 000 + 25 000 = 100 000 (groter!)", ""),
    ("  60 000 is 35 D meer dan …         60 000 − 35 000 = 25 000 (kleiner!)", ""),
    ("  Vóór = minder, na = meer:  3 T vóór 899 is 899 − 30 = 869", ""),
    ("  Twijfel je? Zet beide getallen op de getallenlijn.", ""),
    ("  Controle: zet je antwoord terug in de zin.", ""),
    ("  75 000 is 25 000 minder dan 100 000? Klopt!", ""),
    ("", ""),
    (KOPJES["verschil"], "accent"),
    ("  100 000 is … TD meer dan 60 000:  100 000 − 60 000 = 40 000 = 4 TD", ""),
    ("", ""),
    (KOPJES["keer"], "accent"),
    ("  75 000 is … keer 25 000:  25 000, 50 000, 75 000 → 3 keer", ""),
    ("  80 000 is het dubbel van …:  80 000 : 2 = 40 000", ""),
    ("  40 000 is de helft van …:  2 × 40 000 = 80 000", ""),
    ("  25 000 is … van 100 000:  het past 4 keer, dus 1/4", ""),
    ("  (past 2 keer = 1/2 · 4 keer = 1/4 · 5 keer = 1/5)", ""),
    ("  2 keer 25 000 en 1 keer 20 000 is samen …:  50 000 + 20 000 = 70 000", ""),
    ("  100 000 is … meer dan 3 keer 25 000:  eerst 3 × 25 000 = 75 000,", ""),
    ("    dan 100 000 − 75 000 = 25 000", ""),
    ("", ""),
    ("Handige getallen om te onthouden", "accent"),
    ("  25 000 + 75 000 = 100 000 · 4 × 25 000 = 100 000", ""),
    ("  20 000 + 80 000 = 100 000 · 5 × 20 000 = 100 000", ""),
    ("  Kleiner: 250 + 750 = 1 000 · 2 500 + 7 500 = 10 000", ""),
    ("  Groter: 250 000 + 750 000 = 1 000 000", ""),
    ("  Met kommagetallen net zo: 0,25 + 0,75 = 1 · 4 × 0,25 = 1 · 5 × 0,2 = 1", ""),
    ("", ""),
    (KOPJES["spin"], "accent"),
    ("  Rond 50 000:  50 000 minder dan 100 000 · 2 keer 25 000", ""),
    ("    de helft van 100 000 · 20 000 en 20 000 en 10 000", ""),
    ("    5 D minder dan 55 000", ""),
    ("  10 000 minder dan 3 keer 20 000:  3 × 20 000 = 60 000,", ""),
    ("    60 000 − 10 000 = 50 000", ""),
    ("  Elke poot moet weer het getal in het midden geven: reken elke poot na.", ""),
]


def kop(v):
    """Het kopje in de leerstof dat bij deze vraag hoort, of None als het geen getallenrelatie is."""
    soort, vorm = v.data.get("soort"), v.data.get("vorm")
    if soort == "spin":
        return KOPJES["spin"]
    if soort not in ("relatie", "stap"):
        return None
    return KOPJES["meer_minder" if vorm in ("plaats_uit", "plaats_terug") else "verschil" if vorm == "hoeveel_plaats" else
                  "keer"]
