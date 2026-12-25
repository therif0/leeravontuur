"""Kijk en Probeer bij de tafels, het cijferen en de verhoudingen: de regels per onderwerp (zie les_regels.py; werk/leerstof.md, fase 5c)."""

from decimal import Decimal as D

from ..getal import fmt, fmt_groot as g
from ..les import met_gat as _r, met_keuze as _k
from ..modellen import PLAATSWAARDEN

AFK = {k: a for k, _, a in PLAATSWAARDEN}


# ---- tafels ----------------------------------------------------------------------------------------------------

def _tafel(v):
    d = v.data
    if d["soort"] == "rest":
        n, deler, q, r = (d[k] for k in ("n", "tafel", "q", "r"))
        return [_r(f"de tafel van {deler}, zo dicht mogelijk bij {n}: _", "Zoek het grootste getal van de tafel dat er nog in past. Niet erover!", q * deler),
                _r(f"{q * deler} : {deler} = _", "Hoeveel keer is dat?", q),
                _r(f"{n} : {deler} = {q} rest _", "Wat blijft er over? De rest is altijd kleiner dan de deler.", r)]
    if d["soort"] == "volgorde":
        x, op, y = d["eerst"]
        eerst = f"{x} {op} {y}"
        haakjes = "(" in d["tekst"]
        rest = d["tekst"].replace(f"({eerst})" if haakjes else eerst, str(d["tussen"]), 1)
        return [_r(f"{eerst} = _", "Eerst wat tussen haakjes staat." if haakjes else "Eerst maal en gedeeld door, dan pas plus en min.", d["tussen"]),
                _r(f"{rest} = _", "Zet die uitkomst op haar plaats en reken verder.", fmt(v.antwoord))]
    a, b = d["a"], d["b"]
    t, m = abs(a), abs(b)
    min_erbij = a < 0 or b < 0
    slot = lambda som, uit: [_r(f"{som} = _", "Nu het teken: plus en min samen geven min, 2 keer min geeft plus.", g(D(uit)))] if min_erbij else []   # noqa: E731
    if d["delen"]:
        return [_r(f"{t} × _ = {g(D(t * m))}", "Delen is omgekeerd vermenigvuldigen. Maal hoeveel is dat?", m)] + slot(v.tekst.rstrip(" ="), b)
    return _keten(t, m, d["veelvoud"]) + slot(v.tekst.rstrip(" ="), a * b)


def _keten(t, m, veelvoud):
    """t × m vanuit een tafel die het kind al kent."""
    if veelvoud and m % 10 == 0:
        return [_r(f"{t} × {m // 10} = _", "Laat de 0 even weg.", t * m // 10), _r(f"{t * m // 10} × 10 = _", "Zet de 0 er weer bij.", g(D(t * m)))]
    if 10 in (t, m) or 1 in (t, m):
        return [_r(f"{t} × {m} = _", "Maal 10: er komt een 0 bij. Maal 1: het blijft hetzelfde.", t * m)]
    if 9 in (t, m):
        n = m if t == 9 else t
        return [_r(f"{n} × 10 = _", "Maal 9 is bijna maal 10.", 10 * n), _r(f"{10 * n} − {n} = _", "Dat is één keer te veel.", 9 * n)]
    if 5 in (t, m):
        n = m if t == 5 else t
        return [_r(f"{n} × 10 = _", "Maal 5 is de helft van maal 10.", 10 * n), _r(f"{10 * n} : 2 = _", "Neem de helft.", 5 * n)]
    if {t, m} & {2, 4, 8}:
        keer = next(x for x in (m, t) if x in (2, 4, 8))
        x = t * m // keer
        uit = []
        while keer > 1:
            uit.append(_r(f"{x} + {x} = _", "Maal 2 is het dubbel." if not uit else "En nog eens het dubbel.", 2 * x))
            x, keer = 2 * x, keer // 2
        return uit
    return [_r(f"{t} × {m - 1} = _", "Neem eerst één keer minder.", t * (m - 1)), _r(f"{t * (m - 1)} + {t} = _", "En nu die ene keer erbij.", t * m)]


# ---- cijferen --------------------------------------------------------------------------------------------------

def _optellen(v):
    from .cijferen import _cijfers, optel_kolommen
    termen = [D(t) for t in v.data["termen"]]
    cijfers = [_cijfers(t) for t in termen]
    uit = []
    for k, eigen, onth, som, _, _ in optel_kolommen(termen):
        if eigen:       # een kolom met alleen wat je onthield, staat al in de uitkomst
            uitleg = "Wat je onthield, tel je mee." if onth else "Boven de 9? Schrijf het laatste cijfer en onthoud het andere." if som > 9 else "Tel de kolom op."
            uit.append(_r(f"{AFK[k]}: {' + '.join(str(c.get(k, 0)) for c in cijfers)}{f' + {onth}' if onth else ''} = _",
                          uitleg if uit else f"Begin rechts. {uitleg}", som))
    return uit + [_r(f"{' + '.join(map(g, termen))} = _", "Schrijf van elke kolom het laatste cijfer, en van de linkse kolom alles.", g(v.antwoord))]


def _aftrekken(v):
    from .cijferen import aftrek_kolommen
    a, b = D(v.data["a"]), D(v.data["b"])
    uit = []
    for k, boven, onder, leen, leent, schrijf in aftrek_kolommen(a, b):
        nu = boven - leen
        delen = [] if uit else ["Begin rechts."]
        if leen:
            delen.append(f"Je leende hier 1: de {boven} is nu {nu}." if nu >= 0 else "Je leende hier 1 bij een 0.")
        delen.append(f"{nu} − {onder} kan niet: leen 1 links." if leent and nu >= 0 else "Leen daarvoor 1 links." if leent else "Trek af.")
        uit.append(_r(f"{AFK[k]}: {nu + 10 * leent} − {onder} = _", " ".join(delen), schrijf))
    return uit + [_r(f"{g(a)} − {g(b)} = _", "Zet de cijfers naast elkaar, van links naar rechts.", g(v.antwoord))]


def _vermenigvuldigen(v):
    from .cijferen import maal_rij, zonder_komma
    A, B, dec = zonder_komma(v.data)
    if B < 10:
        uit = []
        for _, c, onth, prod, _, over in maal_rij(A, B, 0):
            if c is not None:
                uitleg = "Tel erbij wat je onthield." if onth else "Boven de 9? Schrijf het laatste cijfer en onthoud het andere." if over else "Doe zo verder naar links."
                uit.append(_r(f"{c} × {B}{f' + {onth}' if onth else ''} = _", uitleg if uit else f"Begin rechts. {uitleg}", prod))
        uit.append(_r(f"{g(D(A))} × {B} = _", "Zet de cijfers naast elkaar, van links naar rechts.", g(D(A * B))))
    else:
        rijen = [(int(c) * 10 ** r, A * int(c) * 10 ** r) for r, c in enumerate(reversed(str(B)))]
        uit = [_r(f"rij {i}: {g(D(A))} × {x} = _", "Eerst met de eenheden." if i == 1 else "Dan met de tientallen: deze rij begint met een 0.", g(D(rij)))
               for i, (x, rij) in enumerate(rijen, 1)]
        uit.append(_r(f"{' + '.join(g(D(rij)) for _, rij in rijen)} = _", "Tel de rijen op.", g(D(A * B))))
    if dec:
        uit += [_r("cijfers na de komma, in de 2 getallen samen: _", "Je rekende zonder komma. Zet ze nu terug.", dec),
                _r(f"{fmt(D(v.data['a']))} × {fmt(D(v.data['b']))} = _", "Tel zoveel cijfers van rechts en zet daar de komma.", fmt(v.antwoord))]
    return uit


def _delen(v):
    deler, uit, begin = v.data["deler"], [], "Begin links."
    for s in v.model.stappen:
        if s.soort == "deel":
            cur = int(s.vraag.split(" in ")[1].rstrip("?"))
            uit.append(_r(f"{deler} in {cur}: _ keer", f"{begin} Hoeveel keer past de deler erin?", s.antwoord))
            q = s.antwoord
        elif s.soort == "min":
            uit.append(_r(f"{cur} − {q} × {deler} = _", "Maal, en trek af. Wat blijft er over?", s.antwoord))
        elif s.soort == "neer":
            begin = f"Haal het volgende cijfer neer: nu heb je {s.antwoord}."
    rest = f" rest {v.data['rest']}" if v.data["rest"] else ""
    return uit + [_r(f"{fmt(D(v.data['deeltal']))} : {deler} = _{rest}", "Zet de cijfers van het quotiënt naast elkaar." + (
        " Haalde je een cijfer na de komma neer? Dan komt daar ook een komma." if v.data["dec"] else ""), fmt(v.antwoord))]


# ---- verhoudingen ----------------------------------------------------------------------------------------------

def _verhoudingen(v):
    from .verhoudingen import GEEN, OMGEKEERD, RECHT
    d, s = v.data, v.data["soort"]
    if s == "tabel":
        r, boven, onder = D(d["r"]), [D(x) for x in d["boven"]], [D(x) for x in d["onder"]]
        return [_r(f"{fmt(onder[0])} : {fmt(boven[0])} = _", "Neem de kolom die helemaal ingevuld is. Maal hoeveel is het van boven naar onder?", fmt(r))] + [
            _r(f"{fmt(boven[k])} × {fmt(r)} = _", "Van boven naar onder: maal datzelfde getal.", fmt(onder[k])) if rij else
            _r(f"{fmt(onder[k])} : {fmt(r)} = _", "Van onder naar boven: gedeeld door datzelfde getal.", fmt(boven[k])) for rij, k in d["leeg"]]
    if s == "regel_van_drie":
        a, b, x, per = d["a"], d["b"], D(d["x"]), D(d["per"])
        return [_r(f"{fmt(x)} : {a} = _", "Reken eerst uit hoeveel het is voor 1.", fmt(per)),
                _r(f"{b} × {fmt(per)} = _", "En dan voor het aantal dat gevraagd is.", fmt(v.antwoord))]
    if s == "gelijke_verhouding":
        getallen, gat, k = d["getallen"], d["gat"], d["k"]
        ken = gat ^ 1            # het getal naast het gat: van dat paar ken je links en rechts
        paar = sorted((ken, ken ^ 2))
        slot = f"{getallen[gat ^ 2]} × {k} = _" if gat > 1 else f"{getallen[gat ^ 2]} : {k} = _"
        return [_r(f"{getallen[paar[0]]} × _ = {getallen[paar[1]]}", "Neem het paar dat je helemaal kent. Maal hoeveel is het van links naar rechts?", k),
                _r(slot, "Doe hetzelfde met het andere paar. Naar rechts is maal, naar links is gedeeld door.", getallen[gat])]
    if s == "soort_evenredig":
        wat = {RECHT: "2 keer meer", OMGEKEERD: "2 keer minder", GEEN: "dat weet je niet"}
        naam = {x: x.partition(" (")[0] for x in wat}
        return [_k("het ene wordt 2 keer groter. En het andere? ", wat[d["juist"]], "", "Stel het je voor met echte getallen.", wat.values()),
                _k("dus: ", naam[d["juist"]], "", "Allebei meer is recht. Het ene meer en het andere minder is omgekeerd.", naam.values())]
    return [_r(f"{groep}: {a} van de {n} = _ %", "Hoeveel is dat op 100?", pct) for groep, a, n, pct in zip(d["groepen"], d["a"], d["n"], d["pct"])] + [
        _k("dus: ", v.antwoord, "", "Vergelijk de procenten, niet de aantallen.", v.model.opties)]


REGELS = {
    "wiskunde.hoofdrekenen.tafels": _tafel,
    "wiskunde.cijferen.optellen": _optellen,
    "wiskunde.cijferen.aftrekken": _aftrekken,
    "wiskunde.cijferen.vermenigvuldigen": _vermenigvuldigen,
    "wiskunde.cijferen.delen": _delen,
    "wiskunde.vraagstukken.verhoudingen": _verhoudingen,
}
