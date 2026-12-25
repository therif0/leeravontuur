"""Cijferen: optellen, aftrekken en vermenigvuldigen onder elkaar in een rooster (met onthouden-rij),
en de staartdeling stap voor stap (deel, vermenigvuldig, trek af, haal neer).
"""

import re
from decimal import Decimal

from ..getal import decimalen, fmt, fmt_groot, lees_getal
from ..modellen import Rooster, Staartdeling, Stap, meerkeuze
from ..onderwerp import Onderwerp, Vraag
from .getallen import AFK, NAAM, _getal
from .les_regels import MetRegels

D = Decimal


def _cijfers(x):
    """{macht: cijfer} van |x|, bv. 12,5 → {1: 1, 0: 2, -1: 5}."""
    tekst = format(abs(D(x)).normalize(), "f")
    geheel, _, na = tekst.partition(".")
    uit = {len(geheel) - 1 - i: int(c) for i, c in enumerate(geheel)}
    uit.update({-1 - i: int(c) for i, c in enumerate(na)})
    if geheel == "0" and na:
        uit.pop(0, None)
        uit[0] = 0
    return uit


def _decimalen(x):
    return decimalen(D(x))


def _geheel_lengte(x):
    return len(format(abs(D(x)).normalize(), "f").partition(".")[0])


def _kol(k):
    return AFK.get(k, f"10^{k}")


def _som_tekst(cijfers, onth):
    """'7 + 5 + 1 (onthouden)'."""
    delen = [str(c) for c in cijfers] + ([f"{onth} (onthouden)"] if onth else [])
    return " + ".join(delen)


SPIEKBRIEF = [
    ("CIJFEREN ONDER ELKAAR", "accent"),
    ("  Zet eenheden onder eenheden, komma onder komma.", ""),
    ("  Begin rechts, bij de kleinste plaats, en werk naar links.", ""),
    ("", ""),
    ("OPTELLEN", "accent"),
    ("  Is een kolom samen 10 of meer? Schrijf de eenheden, onthoud de tientallen.", ""),
    ("  7 + 5 = 12: schrijf 2, onthoud 1 (bovenaan in de kolom links).", ""),
    ("", ""),
    ("AFTREKKEN", "accent"),
    ("  Is het bovenste cijfer te klein? Leen 1 bij de kolom links (die wordt 1 kleiner).", ""),
    ("  Nooit 'de kleinste van de grootste': 2 − 7 kan niet, dus 12 − 7 = 5.", ""),
    ("", ""),
    ("VERMENIGVULDIGEN", "accent"),
    ("  Elk cijfer van het onderste getal geeft een rij. Rij 2 begint met een 0.", ""),
    ("  Tel de rijen op. Komma? Tel alle cijfers na de komma samen.", ""),
    ("", ""),
    ("STAARTDELING", "accent"),
    ("  Deel → vermenigvuldig → trek af → haal neer. En opnieuw.", ""),
    ("  De rest moet altijd kleiner zijn dan de deler.", ""),
    ("  Controle: quotiënt × deler + rest = deeltal.", ""),
]


class _Cijferen(MetRegels, Onderwerp):
    def spiekbrief(self):
        return SPIEKBRIEF

    def les_soorten(self, p):
        return ("natuurlijk",) + (("komma",) if p.get("decimalen") else ())

    def les_parameters(self, p, soort):
        """Een voorbeeld past op één scherm: hoogstens 3 cijfers voor de komma en 2 erna."""
        return {**p, **{k: min(p[k], 3) for k in ("cijfers", "cijfers_a") if k in p}, "decimalen": min(p["decimalen"], 2)}

    def tip(self, v):
        return "Begin rechts. Druk F1 terwijl je in een vakje staat voor hulp bij die kolom."


# ---- Foutenjager (0.48): een uitgewerkte som met één fout; in welke kolom ging het mis? ---------------------

STEUN_FJ = "Reken zelf mee. Waar is jouw cijfer voor het eerst anders?"
DENK_FJ = {"foutenjager_kolom": "bij de Foutenjager niet de eerste kolom gekozen die niet klopt"}


def _kolom_naam(k):
    return f"in de {NAAM[k]} ({AFK[k]})"


def _rij(cijfers, kolommen, teken=" ", na=""):
    return f"  {teken} " + "".join(f"{cijfers[k] if k in cijfers else '':>3}" for k in kolommen) + na


def maak_foutenjager(o, op, a, b, juist, fout, k, soort, wie, uitleg, rng):
    """Een Vraag met invoer "meerkeuze": de som van wie staat erboven, kolom per kolom; k = de eerste kolom (van
    rechts) die niet klopt. De opties zijn de kolommen, van rechts naar links."""
    ca, cb, cf = _cijfers(a), _cijfers(b), _cijfers(fout)
    hoog = max(max(ca), max(cb), max(cf), max(_cijfers(juist)))
    kolommen = list(range(hoog, -1, -1))
    boven = ["    " + "".join(f"{AFK[x]:>3}" for x in kolommen), _rij(ca, kolommen), _rij(cb, kolommen, op),
             "    " + "───" * len(kolommen), _rij(cf, kolommen, " ", f"   ← {wie}")]
    keuzes = sorted(set([k] + [x for x in range(0, hoog + 1)][:4]))[:4]
    if k not in keuzes:
        keuzes = keuzes[:3] + [k]
    opties = [_kolom_naam(x) for x in sorted(keuzes)]
    d = {"soort": "foutenjager", "fout": soort, "a": str(a), "b": str(b), "op": op, "k": k, "wie": wie,
         "juist": str(juist), "gegeven": str(fout), "uitleg": uitleg, "onderwerp": "foutenjager", "klad": "nee"}
    tekst = f"Foutenjager: {wie} rekende {fmt_groot(a)} {op} {fmt_groot(b)} uit. In welke kolom ging het mis?"
    return Vraag(o.id, f"{o.id}:foutenjager:{fmt(a)}{op}{fmt(b)}:{soort}", tekst, invoer="meerkeuze", data=d,
                 **meerkeuze(opties, _kolom_naam(k), boven=boven))


def foutenjager_diagnose(v, gekozen):
    k = next((x for x in NAAM if isinstance(gekozen, str) and gekozen == _kolom_naam(x)), None)
    if k is not None and k < v.data["k"]:
        return "foutenjager_kolom", "Die kolom klopt nog: de fout zit verder naar links."
    return "foutenjager_kolom", "Daar is het al fout, maar het ging eerder mis: kijk meer naar rechts."


FJ_TIP = "Reken zelf, van rechts naar links, kolom per kolom. Waar staat het eerste verschil?"
FJ_STAP_TIP = ("Reken elke regel zelf na, van boven naar onder. De eerste regel die niet klopt, is de fout. "
               "Negenproef: tel de cijfers van elk getal op tot je één cijfer hebt; × of : met die cijfers moet "
               "kloppen.")
DENK_FJ_STAP = {"foutenjager_stap": "bij de Foutenjager niet de eerste regel gekozen die niet klopt"}


def maak_foutenjager_stappen(o, som, regels, k, soort, wie, uitleg):
    """W8 (0.53): de Foutenjager bij × en : (een uitwerking regel per regel, één regel is fout; de regels erna
    rekenen netjes verder met die fout). De opties zijn de regels; k = de index van de eerste foute regel."""
    d = {"soort": "foutenjager", "fout": soort, "k": k, "wie": wie, "regels": regels, "uitleg": uitleg,
         "onderwerp": "foutenjager", "klad": "nee", "stappen": True}
    tekst = f"Foutenjager: {wie} rekende {som} uit. In welke regel ging het mis?"
    return Vraag(o.id, f"{o.id}:foutenjager:{som.replace(' ', '')}:{soort}", tekst, invoer="meerkeuze", data=d,
                 **meerkeuze(regels, regels[k]))


def foutenjager_stap_diagnose(v, gekozen):
    if gekozen not in v.data["regels"]:
        return None
    if v.data["regels"].index(gekozen) < v.data["k"]:
        return "foutenjager_stap", "Die regel klopt nog. Reken de regels eronder na."
    return "foutenjager_stap", "Die regel is goed gerekend met wat erboven staat: de fout zit hoger."


def _negen(n):
    """De negenproef: de cijfersom tot één cijfer (9 telt als 0)."""
    return int(n) % 9


def _carries_maal(a, c):
    """De kolommen (macht k) waar je bij a × c iets onthoudt, met wat je onthoudt: [(k, onthouden)]."""
    uit, onth = [], 0
    for k, cijfer in enumerate(reversed(str(a))):
        p = int(cijfer) * c + onth
        onth = p // 10
        if onth and k + 1 < len(str(a)):
            uit.append((k + 1, onth))
    return uit


def foutenjager_maal(o, p, rng):
    """A × B (B met 2 cijfers): rij 1, rij 2 (opgeschoven), de som. Eén fout: de 0 vergeten in rij 2, het
    onthouden vergeten in rij 1, of het onthouden vergeten bij het optellen."""
    for _ in range(200):
        A = int(_getal(rng, rng.randint(2, max(2, p["cijfers_a"])), 0, verschillend=False))
        B = rng.randint(12, 98)
        if B % 10 == 0:
            continue
        e, t = B % 10, B // 10
        r1, r2 = A * e, A * t * 10
        soort = rng.choice(["fj_nul", "fj_onthouden_maal", "fj_optellen"])
        wie = _wie(rng)
        if soort == "fj_nul":
            f1, f2 = r1, r2 // 10
            k = 1
        elif soort == "fj_onthouden_maal":
            carries = _carries_maal(A, e)
            if not carries:
                continue
            kk, c = rng.choice(carries)
            f1, f2 = r1 - c * 10 ** kk, r2
            k = 0
        else:
            onth = [kk for kk in range(1, len(str(r1 + r2)))
                    if (r1 % 10 ** kk + r2 % 10 ** kk) >= 10 ** kk]
            if not onth:
                continue
            f1, f2 = r1, r2
            k = 2
        som = f1 + f2 - (10 ** rng.choice(onth) if soort == "fj_optellen" else 0)
        regels = [f"{fmt_groot(D(A))} × {e} = {fmt_groot(D(f1))}", f"{fmt_groot(D(A))} × {t * 10} = {fmt_groot(D(f2))}",
                  f"{fmt_groot(D(f1))} + {fmt_groot(D(f2))} = {fmt_groot(D(som))}"]
        if len(set(regels)) < 3 or som == A * B:
            continue
        juist = [f"{fmt_groot(D(A))} × {e} = {fmt_groot(D(r1))}", f"{fmt_groot(D(A))} × {t * 10} = {fmt_groot(D(r2))}",
                 f"{fmt_groot(D(r1))} + {fmt_groot(D(r2))} = {fmt_groot(D(A * B))}"]
        uitleg = [f"Juist is: {juist[k]}.", {"fj_nul": f"{wie} vergat de 0: × {t * 10} is × {t} en een 0 erachter.",
                                            "fj_onthouden_maal": f"{wie} vergat te onthouden.",
                                            "fj_optellen": f"{wie} vergat te onthouden bij het optellen."}[soort],
                  f"Negenproef: {fmt_groot(D(A))} → {_negen(A)}, {B} → {_negen(B)}, {_negen(A)} × {_negen(B)} → "
                  f"{_negen(_negen(A) * _negen(B))}; {fmt_groot(D(som))} → {_negen(som)}"
                  + (": klopt niet." if _negen(som) != _negen(A * B) else " (de negenproef ziet deze fout niet).")]
        return maak_foutenjager_stappen(o, f"{fmt_groot(D(A))} × {B}", regels, k, soort, wie, uitleg)
    return None


def foutenjager_deel(o, p, rng):
    """Een staartdeling door een getal van 1 cijfer, stap per stap, en de uitkomst. Eén fout: te weinig keer
    genomen (de rest is groter dan de deler), of de 0 in het quotiënt vergeten."""
    for _ in range(300):
        deler = rng.randint(3, 9)
        q = rng.randint(100, 999 if p["cijfers"] <= 3 else 2999)
        soort = rng.choice(["fj_nul", "fj_rest_te_groot"])
        qs = str(q)
        if soort == "fj_nul":
            if "0" not in qs[1:]:
                q = int(qs[0] + "0" + qs[2:]) if len(qs) > 2 else q
                qs = str(q)
            if "0" not in qs[1:]:
                continue
        deeltal = q * deler
        if len(str(deeltal)) > max(4, p["cijfers"]):
            continue
        # de stappen zoals op papier: telkens het volgende cijfer erbij
        cijfers, stappen, cur, i = str(deeltal), [], 0, 0
        while i < len(cijfers):
            cur = cur * 10 + int(cijfers[i])
            i += 1
            if not stappen and cur < deler and i < len(cijfers):
                continue
            stappen.append([cur, cur // deler, cur % deler])
            cur = cur % deler
        wie = _wie(rng)
        rest_eind = 0
        if soort == "fj_rest_te_groot":  # de laatste stap: 1 keer te weinig, de rest is groter dan de deler
            if stappen[-1][1] < 1:
                continue
            stappen[-1][1] -= 1
            stappen[-1][2] += deler
            rest_eind = stappen[-1][2]
            k = len(stappen) - 1
            uitkomst = "".join(str(qq) for _, qq, _ in stappen)
        else:
            uitkomst = "".join(str(qq) for _, qq, _ in stappen if qq) or "0"
            k = len(stappen)
        regels = [f"{c} : {deler} = {qq}, rest {r}" for c, qq, r in stappen] + \
                 [f"Uitkomst: {fmt_groot(D(int(uitkomst)))}" + (f" rest {rest_eind}" if rest_eind else "")]
        if len(regels) > 4 or len(set(regels)) < len(regels) or int(uitkomst) == q:
            continue
        if soort == "fj_nul":
            waarom = f"{wie} vergat de 0: gaat de deler er 0 keer in, dan schrijf je een 0 in de uitkomst."
        else:
            waarom = (f"{wie} nam te weinig keer: de rest ({rest_eind}) is niet kleiner dan de deler ({deler}). "
                      "De rest moet altijd kleiner zijn dan de deler.")
        uitleg = [f"De juiste uitkomst is {fmt_groot(D(q))}.", waarom]
        return maak_foutenjager_stappen(o, f"{fmt_groot(D(deeltal))} : {deler}", regels, k, soort, wie, uitleg)
    return None


def _wie(rng):
    from .vraagstukken import NAMEN
    return rng.choice(NAMEN)


# ---- optellen ----------------------------------------------------------------------------------------

def optel_kolommen(getallen):
    """Per kolom (van rechts naar links): (macht, cijfers, onthouden_in, som, schrijf, onthouden_uit)."""
    cs = [_cijfers(g) for g in getallen]
    laagste = min(min(c) for c in cs)
    hoogste = max(max(c) for c in cs)
    uit, onth, k = [], 0, laagste
    while k <= hoogste or onth:
        cijfers = [c[k] for c in cs if k in c]
        som = sum(cijfers) + onth
        uit.append((k, cijfers, onth, som, som % 10, som // 10))
        onth = som // 10
        k += 1
    return uit


class _MetFoutenjager(_Cijferen):
    """Optellen en Aftrekken: ook de foutenjager, en het onderdeel is de soort getallen."""

    def tip(self, v):
        return FJ_TIP if v.data.get("soort") == "foutenjager" else super().tip(v)

    def onderwerp_van_sleutel(self, sleutel):
        if not sleutel.startswith(self.id + ":"):
            return None
        return "kommagetallen" if "," in sleutel else "natuurlijke getallen"


class Optellen(_MetFoutenjager):
    id = "wiskunde.cijferen.optellen"
    naam = "Cijferend optellen"
    spiek_kop = "OPTELLEN"
    omschrijving = "onder elkaar, met onthouden; Foutenjager"
    les = {"natuurlijk": ("Met onthouden", "478 + 256"), "komma": ("Met een komma", "4,7 + 2,56")}
    steun = {"natuurlijk": "Begin rechts. Is het 10 of meer? Wat schrijf je, en wat onthoud je?",
             "komma": "Staan de komma's onder elkaar? Wat doe je met een lege plaats?", "foutenjager": STEUN_FJ}
    denkfouten = {"onthouden_vergeten": "onthouden vergeten bij het optellen", **DENK_FJ}
    vast = ("soort",)

    def maak_met(self, p, rng, data=None):
        soort = data["soort"] if data and "soort" in data else \
            "foutenjager" if p["foutenjager"] and rng.random() < p["foutenjager"] else \
            ("komma" if p["decimalen"] and rng.random() < 0.5 else "natuurlijk")
        if soort == "foutenjager":
            return self._foutenjager(p, rng)
        dec = max(1, p["decimalen"]) if soort == "komma" else 0
        termen = rng.randint(2, p["termen"])
        for _ in range(60):
            getallen = [_getal(rng, rng.randint(max(1, p["cijfers"] - 2), p["cijfers"]), rng.randint(0, dec),
                               verschillend=False).normalize() for _ in range(termen)]
            if dec and not any(_decimalen(g) for g in getallen):
                continue
            if sum(o[5] for o in optel_kolommen(getallen)) >= 1:
                break
        getallen.sort(reverse=True)
        som = sum(getallen)
        rechts = max(_decimalen(g) for g in getallen)
        breedte = max(_geheel_lengte(g) for g in getallen) + 1 + rechts
        teksten = [fmt(g) for g in getallen]
        model = Rooster("+", teksten, breedte, rechts, verwacht=[fmt(som)])
        d = {"op": "+", "termen": [str(g) for g in getallen], "soort": soort,
             "onderwerp": "kommagetallen" if soort == "komma" else "natuurlijke getallen"}
        return Vraag(self.id, f"{self.id}:{'+'.join(teksten)}", " + ".join(teksten) + " =", som, data=d,
                     invoer="rooster", model=model)

    def _foutenjager(self, p, rng):
        """Een optelling met het onthouden vergeten in één kolom."""
        for _ in range(100):
            a = _getal(rng, p["cijfers"], 0, verschillend=False)
            b = _getal(rng, rng.randint(max(2, p["cijfers"] - 1), p["cijfers"]), 0, verschillend=False)
            kols = [kol for kol in optel_kolommen([a, b]) if kol[2] and kol[0] > 0]
            if kols:
                break
        k, cijfers, onth, som, schrijf, _ = rng.choice(kols)
        juist, fout, wie = a + b, a + b - D(10) ** k, _wie(rng)
        uitleg = [f"{AFK[k]}: {_som_tekst(cijfers, onth)} = {som}. {wie} vergat de onthouden {onth}.",
                  f"Juist is {fmt_groot(juist)}."]
        return maak_foutenjager(self, "+", max(a, b), min(a, b), juist, fout, k, "fj_onthouden", wie, uitleg, rng)

    def getallen(self, v):
        return [D(t) for t in v.data["termen"]]

    def uitleg(self, v):
        if v.data.get("soort") == "foutenjager":
            return list(v.data["uitleg"])
        regels = ["Begin rechts en tel elke kolom op:"]
        for k, cijfers, onth, som, schrijf, uit in optel_kolommen(self.getallen(v)):
            deel = _som_tekst(cijfers, onth)
            regels.append(f"  {_kol(k)}: {deel} = {som}" + (f" → schrijf {schrijf}, onthoud {uit}" if uit else ""))
        if len(regels) > 6:  # niet te lang op het scherm: de kolommen met onthouden zijn het belangrijkst
            regels = regels[:1] + [r for r in regels[1:] if "onthoud" in r][:4]
        regels.append(f"Samen: {v.verwacht}.")
        return regels

    def diagnose(self, v, getal):
        if getal is None or getal == v.antwoord:
            return None
        if v.data.get("soort") == "foutenjager":
            return foutenjager_diagnose(v, getal)
        kols = optel_kolommen(self.getallen(v))
        zonder = sum(D(sum(cijfers) % 10).scaleb(k) for k, cijfers, *_ in kols)
        if getal == zonder:
            return "onthouden_vergeten", "Je vergat wat je moest onthouden. Schrijf het bovenaan in de kolom links."
        gegeven, verwacht = _cijfers(getal), _cijfers(v.antwoord)
        verschil = [k for k in set(gegeven) | set(verwacht) if gegeven.get(k, 0) != verwacht.get(k, 0)]
        onth_in = {k: o for k, _, o, *_ in kols}
        if verschil and all(onth_in.get(k) and gegeven.get(k, 0) == (verwacht.get(k, 0) - 1) % 10 for k in verschil):
            return "onthouden_vergeten", "In een kolom vergat je het getal dat je moest onthouden (+1)."
        return None

    def kolom_hulp(self, v, rij, kolom):
        k = v.model.macht(kolom)
        for kk, cijfers, onth, som, schrijf, uit in optel_kolommen(self.getallen(v)):
            if kk == k:
                deel = _som_tekst(cijfers, onth)
                if len(cijfers) + bool(onth) == 1:
                    return f"Kolom {_kol(k)}: hier staat alleen {deel}, dus schrijf {schrijf}."
                return (f"Kolom {_kol(k)}: {deel} = {som}: schrijf {schrijf}" +
                        (f" en onthoud {uit} (zet die {uit} bovenaan in de kolom links)." if uit else "."))
        return "In deze kolom komt niets: daar staan geen cijfers en je hoeft niets meer te onthouden."


# ---- aftrekken ---------------------------------------------------------------------------------------

def aftrek_kolommen(a, b):
    """Per kolom (van rechts naar links): (macht, boven, onder, geleend_in, leent, schrijf)."""
    ca, cb = _cijfers(a), _cijfers(b)
    laagste = min(min(ca), min(cb))
    uit, leen = [], 0
    for k in range(laagste, max(ca) + 1):
        boven, onder = ca.get(k, 0), cb.get(k, 0)
        nu = boven - leen
        leent = 1 if nu < onder else 0
        uit.append((k, boven, onder, leen, leent, nu + 10 * leent - onder))
        leen = leent
    return uit


def _aftrek_met_fout(a, b, k, soort):
    """De uitkomst van a − b met één fout in kolom k: de kleinste van de grootste (zonder lenen), of wel lenen maar
    de kolom links niet 1 kleiner maken."""
    ca, cb = _cijfers(a), _cijfers(b)
    uit, leen = D(0), 0
    for x in range(0, max(ca) + 1):
        nu, onder = ca.get(x, 0) - leen, cb.get(x, 0)
        if x == k and soort == "fj_kleinste" and nu < onder:
            schrijf, leen = onder - nu, 0
        elif nu < onder:
            schrijf, leen = nu + 10 - onder, 0 if (x == k and soort == "fj_lenen") else 1
        else:
            schrijf, leen = nu - onder, 0
        uit += D(schrijf) * D(10) ** x
    return uit


class Aftrekken(_MetFoutenjager):
    id = "wiskunde.cijferen.aftrekken"
    naam = "Cijferend aftrekken"
    spiek_kop = "AFTREKKEN"
    omschrijving = "onder elkaar, met lenen; Foutenjager"
    les = {"natuurlijk": ("Met lenen", "452 − 178"), "komma": ("Met een komma", "5,2 − 1,75")}
    steun = {"natuurlijk": "Begin rechts. Is het bovenste cijfer groot genoeg? Bij wie leen je dan?",
             "komma": "Staan de komma's onder elkaar? Wat doe je met een lege plaats?", "foutenjager": STEUN_FJ}
    denkfouten = {"kleinste_van_grootste": "per kolom de kleinste van de grootste afgetrokken",
                  "lenen_vergeten": "geleend, maar de kolom links niet 1 kleiner gemaakt", **DENK_FJ}
    vast = ("soort",)

    def maak_met(self, p, rng, data=None):
        soort = data["soort"] if data and "soort" in data else \
            "foutenjager" if p["foutenjager"] and rng.random() < p["foutenjager"] else \
            ("komma" if p["decimalen"] and rng.random() < 0.5 else "natuurlijk")
        if soort == "foutenjager":
            return self._foutenjager(p, rng)
        dec = max(1, p["decimalen"]) if soort == "komma" else 0
        for _ in range(60):
            a = _getal(rng, rng.randint(max(2, p["cijfers"] - 1), p["cijfers"]), rng.randint(0, dec),
                       verschillend=False).normalize()
            b = _getal(rng, rng.randint(max(1, _geheel_lengte(a) - 2), _geheel_lengte(a)), rng.randint(0, dec),
                       verschillend=False).normalize()
            if b >= a or (dec and not (_decimalen(a) or _decimalen(b))):
                continue
            if sum(o[4] for o in aftrek_kolommen(a, b)) >= 1:
                break
        rechts = max(_decimalen(a), _decimalen(b))
        breedte = _geheel_lengte(a) + rechts
        teksten = [fmt(a), fmt(b)]
        model = Rooster("−", teksten, breedte, rechts, verwacht=[fmt(a - b)])
        d = {"op": "−", "a": str(a), "b": str(b), "soort": soort,
             "onderwerp": "kommagetallen" if soort == "komma" else "natuurlijke getallen"}
        return Vraag(self.id, f"{self.id}:{teksten[0]}-{teksten[1]}", f"{teksten[0]} − {teksten[1]} =", a - b, data=d,
                     invoer="rooster", model=model)

    def _foutenjager(self, p, rng):
        """Een aftrekking met één fout: de kleinste van de grootste, of lenen zonder de kolom links kleiner te maken."""
        for _ in range(200):
            a = _getal(rng, p["cijfers"], 0, verschillend=False)
            b = _getal(rng, rng.randint(max(2, p["cijfers"] - 1), p["cijfers"]), 0, verschillend=False)
            if b >= a:
                continue
            kols = aftrek_kolommen(a, b)
            ca = _cijfers(a)  # geen kolom met een 0 die zelf al uitgeleend werd: dat wordt te moeilijk om uit te leggen
            lenend = [kol for kol in kols if kol[4] and kol[0] + 1 <= max(ca) and kol[1] - kol[3] >= 0
                      and ca.get(kol[0] + 1, 0) >= 1]
            if lenend:
                break
        soort, wie = rng.choice(["fj_kleinste", "fj_lenen"]), _wie(rng)
        if soort == "fj_kleinste":  # 11 − 6 en 6 − 1 geven allebei 5: daar is de fout niet te zien
            lenend = [kol for kol in lenend if kol[2] - (kol[1] - kol[3]) != kol[5]] or lenend
            if lenend[0][2] - (lenend[0][1] - lenend[0][3]) == lenend[0][5]:
                soort = "fj_lenen"
        k, boven, onder, leen, _, schrijf = rng.choice(lenend)
        fout = _aftrek_met_fout(a, b, k, soort)
        if soort == "fj_kleinste":
            nu = boven - leen
            eerst = f"de {boven} werd {nu} (er werd 1 geleend), en " if leen else ""
            uitleg = [f"{AFK[k]}: {eerst}{nu} − {onder} kan niet. {wie} deed {onder} − {nu}.",
                      f"Leen 1: {nu + 10} − {onder} = {schrijf}. Juist is {fmt_groot(a - b)}."]
        else:
            k = k + 1
            uitleg = [f"{AFK[k]}: {wie} leende hier 1, maar maakte de {_cijfers(a).get(k, 0)} niet 1 kleiner.",
                      f"Juist is {fmt_groot(a - b)}."]
        return maak_foutenjager(self, "−", a, b, a - b, fout, k, soort, wie, uitleg, rng)

    def ab(self, v):
        return D(v.data["a"]), D(v.data["b"])

    def uitleg(self, v):
        if v.data.get("soort") == "foutenjager":
            return list(v.data["uitleg"])
        regels = ["Begin rechts. Is het bovenste cijfer te klein, leen dan 1 bij de kolom links:"]
        for k, boven, onder, leen, leent, schrijf in aftrek_kolommen(*self.ab(v)):
            if leent:
                waarom = f"{boven - leen} − {onder} kan niet" if boven >= leen else "van 0 kan je niets uitlenen"
                regels.append(f"  {_kol(k)}: {waarom} → leen: "
                              f"{boven - leen + 10} − {onder} = {schrijf}")
        regels.append(f"Uitkomst: {v.verwacht}. Controle: {v.verwacht} + {fmt(self.ab(v)[1])} = {fmt(self.ab(v)[0])}.")
        return regels[:6]

    def diagnose(self, v, getal):
        if getal is None or getal == v.antwoord:
            return None
        if v.data.get("soort") == "foutenjager":
            return foutenjager_diagnose(v, getal)
        kols = aftrek_kolommen(*self.ab(v))
        if getal == sum(D(abs(boven - onder)).scaleb(k) for k, boven, onder, *_ in kols):
            return ("kleinste_van_grootste", "Je trok telkens de kleinste van de grootste af. Is het bovenste cijfer "
                    "kleiner, dan moet je lenen bij de kolom links.")
        if getal == sum(D((boven - onder) % 10).scaleb(k) for k, boven, onder, *_ in kols):
            return "lenen_vergeten", "Je leende wel, maar vergat de kolom links daarna 1 kleiner te maken."
        return None

    def kolom_hulp(self, v, rij, kolom):
        k = v.model.macht(kolom)
        for kk, boven, onder, leen, leent, schrijf in aftrek_kolommen(*self.ab(v)):
            if kk == k:
                begin = f"Kolom {_kol(k)}: " + (f"de {boven} werd {boven - 1} (je leende er 1). " if leen else "")
                nu = boven - leen
                if leent:
                    return begin + f"{nu} − {onder} kan niet: leen 1 bij de kolom links. {nu + 10} − {onder} = {schrijf}."
                return begin + f"{nu} − {onder} = {schrijf}."
        return "In deze kolom komt niets."


# ---- vermenigvuldigen --------------------------------------------------------------------------------

def maal_rij(A, cijfer, r):
    """Per kolom van rechts naar links voor A × cijfer, r plaatsen opgeschoven:
    (macht, cijfer van A of None, onthouden_in, product, schrijf, onthouden_uit)."""
    uit = [(k, None, 0, 0, 0, 0) for k in range(r)]
    onth = 0
    for i, c in enumerate(reversed(str(A))):
        prod = int(c) * cijfer + onth
        uit.append((i + r, int(c), onth, prod, prod % 10, prod // 10))
        onth = prod // 10
    if onth:
        uit.append((len(str(A)) + r, None, onth, onth, onth, 0))
    return uit


def zonder_komma(d):
    """(A, B, cijfers na de komma samen) van een × met data d: 1,47 × 2,3 → 147, 23, 3."""
    a, b = D(d["a"]), D(d["b"])
    return int(a.scaleb(_decimalen(a))), int(b.scaleb(_decimalen(b))), _decimalen(a) + _decimalen(b)


class Vermenigvuldigen(_Cijferen):
    id = "wiskunde.cijferen.vermenigvuldigen"
    naam = "Cijferend vermenigvuldigen"
    spiek_kop = "VERMENIGVULDIGEN"
    omschrijving = "onder elkaar, ook met 2 cijfers en kommagetallen"
    les = {"natuurlijk": ("Zonder komma", "147 × 23"), "komma": ("Met een komma", "1,47 × 2,3")}
    steun = {"natuurlijk": "Begin rechts. Wat schrijf je, en wat onthoud je? Hoe begint de tweede rij?",
             "komma": "Reken eerst zonder komma. Hoeveel cijfers na de komma zijn er samen?", "foutenjager": STEUN_FJ}
    denkfouten = {"niet_opgeschoven": "de tweede rij niet opgeschoven (de 0 vergeten)",
                  "komma_product": "de komma op de verkeerde plaats in het product", **DENK_FJ_STAP}
    vast = ("soort",)

    def maak_met(self, p, rng, data=None):
        soort = data["soort"] if data and "soort" in data else \
            "foutenjager" if p.get("foutenjager") and rng.random() < p["foutenjager"] else \
            ("komma" if p["decimalen"] and rng.random() < 0.4 else "natuurlijk")
        if soort == "foutenjager":  # W8 (0.53): de Foutenjager bij × (in welke regel ging het mis?)
            return foutenjager_maal(self, p, rng)
        cb = rng.randint(1, p["cijfers_b"])
        ca = rng.randint(max(2, p["cijfers_a"] - 1), p["cijfers_a"])
        A = int(_getal(rng, ca, 0, verschillend=False))
        B = int("".join(str(rng.randint(2, 9)) for _ in range(cb)))
        da = db = 0
        if soort == "komma":
            totaal = rng.randint(1, max(1, p["decimalen"]))
            da = rng.randint(0, min(totaal, ca - 1)) if ca > 1 else 0
            db = min(totaal - da, cb - 1 if cb > 1 else 0) if totaal - da else 0
            if da + db == 0:
                da = 1
        a, b = D(A).scaleb(-da), D(B).scaleb(-db)
        ta, tb = fmt(a), fmt(b)
        if A % 10 == 0 and da:  # een kommagetal mag niet op een 0 eindigen
            A += 1
            a = D(A).scaleb(-da)
            ta = fmt(a)
        rijen = [str(A * int(c) * 10 ** r) for r, c in enumerate(reversed(str(B)))]
        invul = ([f"rij {i + 1}" for i in range(len(rijen))] if len(rijen) > 1 else []) + ["uitkomst"]
        verwacht = (rijen if len(rijen) > 1 else []) + [fmt(a * b)]
        model = Rooster("×", [ta, tb], len(str(A)) + len(str(B)), 0, invul, verwacht, komma_zelf=True)
        d = {"op": "×", "a": str(a), "b": str(b), "soort": soort,
             "onderwerp": "kommagetallen" if soort == "komma" else f"× {cb} cijfer{'s' if cb > 1 else ''}"}
        return Vraag(self.id, f"{self.id}:{ta}x{tb}", f"{ta} × {tb} =", a * b, data=d, invoer="rooster", model=model)

    def ABr(self, v):
        return zonder_komma(v.data)

    def tip(self, v):
        return FJ_STAP_TIP if v.data.get("soort") == "foutenjager" else super().tip(v)

    def uitleg(self, v):
        if v.data.get("soort") == "foutenjager":
            return list(v.data["uitleg"])
        A, B, dec = self.ABr(v)
        regels = []
        if B >= 10:
            for r, c in enumerate(reversed(str(B))):
                regels.append(f"Rij {r + 1}: {A} × {c}" + (f" {NAAM[r]}" if r else "") +
                              f" = {A * int(c) * 10 ** r}" + (f" (begin met {'een 0' if r == 1 else str(r) + ' nullen'})"
                                                              if r else ""))
            regels.append(f"Tel de rijen op: {A * B}.")
        else:
            regels.append(f"{A} × {B} = {A * B} (begin rechts, onthoud wat boven de 10 komt).")
        if dec:
            regels.append(f"Cijfers na de komma: {_decimalen(D(v.data['a']))} + {_decimalen(D(v.data['b']))} = {dec}, "
                          f"dus {v.verwacht}.")
        return regels

    def diagnose(self, v, getal):
        if getal is None or getal == v.antwoord:
            return None
        if v.data.get("soort") == "foutenjager":
            return foutenjager_stap_diagnose(v, getal)
        A, B, dec = self.ABr(v)
        for j in range(-5, 6):
            if j and getal.scaleb(j) == v.antwoord:
                return ("komma_product", f"De cijfers zijn juist, maar de komma niet. Tel de cijfers na de komma "
                        f"in beide getallen samen: {dec}.")
        if B >= 10 and getal == D(sum(A * int(c) for c in str(B))).scaleb(-dec):
            return "niet_opgeschoven", "Je vergat de tweede rij op te schuiven: begin die rij met een 0."
        return None

    def kolom_hulp(self, v, rij, kolom):
        A, B, dec = self.ABr(v)
        k = v.model.breedte - 1 - kolom
        rijen = list(reversed(str(B)))
        laatste = len(v.model.invul) - 1
        if rij == laatste and len(rijen) > 1:
            delen = [A * int(c) * 10 ** r for r, c in enumerate(rijen)]
            kols = optel_kolommen(delen)
            for kk, cijfers, onth, som, schrijf, uit in kols:
                if kk == k:
                    deel = _som_tekst(cijfers, onth)
                    tekst = f"Tel de rijen op. Deze kolom: {deel} = {som}: schrijf {schrijf}" + \
                            (f", onthoud {uit}." if uit else ".")
                    break
            else:
                tekst = "Tel de rijen op. In deze kolom komt niets."
            if dec:
                tekst += f" Daarna de komma: {dec} cijfer{'s' if dec > 1 else ''} na de komma (toets ,)."
            return tekst
        r = 0 if rij == -1 or rij == laatste else rij
        c = int(rijen[r])
        for kk, cijfer, onth, prod, schrijf, uit in maal_rij(A, c, r):
            if kk == k:
                if cijfer is None and not onth:
                    return f"Schrijf hier een 0: je rekent nu × {c} {NAAM[r]}, dus alles schuift {r} plaats op."
                if cijfer is None:
                    return f"Schrijf hier de {onth} die je nog onthouden had."
                tekst = f"{cijfer} × {c}" + (f" + {onth} (onthouden)" if onth else "") + f" = {prod}: schrijf {schrijf}"
                tekst += f", onthoud {uit}." if uit else "."
                if rij == laatste and dec:
                    tekst += f" Op het einde de komma: {dec} cijfer{'s' if dec > 1 else ''} na de komma (toets ,)."
                return tekst
        return "In deze kolom komt niets."

    # ---- hulp op Makkelijk en Normaal (#19) ----------------------------------------------------
    # Makkelijk: rij 2 schuift vanzelf op, de aanpak staat onder het rooster en de onthouden-rij wordt nagekeken voor
    # de uitkomst. Makkelijk en Normaal: F1 zegt het als een rij die je al afwerkte een redeneringsfout heeft.

    def aanpak(self, v):
        """De hint onder het rooster op Makkelijk (alleen als er meer rijen zijn)."""
        return ("Onthoud: eerst × de eenheden, dan × de tientallen · Daarna tel je de twee uitkomsten op."
                if self.ABr(v)[1] >= 10 else "")

    def opschuiven(self, rij):
        """De melding als rij 2 (of verder) vanzelf opschuift op Makkelijk."""
        return f"Rij {rij + 1}: je rekent nu × de {NAAM[rij]}, dus alles schuift {rij} plaats op. De 0 staat er al."

    def onthouden_fout(self, v, onth):
        """De kolommen van de onthouden-rij {kolom: cijfer} met een cijfer dat bij geen enkele rij klopt: niet bij een
        maalrij en niet bij het optellen van de rijen (er is maar één onthouden-rij). Een 0 is nooit fout."""
        A, B, _ = self.ABr(v)
        br = v.model.breedte
        mag = {}
        delen = [(A, int(c), r) for r, c in enumerate(reversed(str(B)))]
        kols = [k for d in delen for k in maal_rij(*d)]
        if len(delen) > 1:
            kols += optel_kolommen([a * c * 10 ** r for a, c, r in delen])
        for k, _, onth_in, *_ in kols:
            if onth_in:
                mag.setdefault(br - 1 - k, set()).add(str(onth_in))
        return {kol for kol, cijfer in onth.items() if cijfer != "0" and cijfer not in mag.get(kol, set())}

    def rij_klopt(self, v, rij, cellen):
        """Klopt een maalrij {kolom: cijfer}? Een leeg vakje telt als 0 (opgeschoven zonder 0 te schrijven)."""
        waarde = sum(int(c) * 10 ** (v.model.breedte - 1 - k) for k, c in cellen.items())
        return waarde == int(v.model.verwacht[rij])

    def redeneringsfout(self, v, rij):
        """Wat F1 zegt als een afgewerkte rij niet klopt (niet waar de fout zit: hij zoekt zelf)."""
        A, B, _ = self.ABr(v)
        c = str(B)[-1 - rij]
        return f"Hé, je hebt een redeneringsfout in rij {rij + 1} ({A} × {c}" + (f" {NAAM[rij]}" if rij else "") + ")."

    def onderwerp_van_sleutel(self, sleutel):
        if not sleutel.startswith(self.id + ":"):
            return None
        if "," in sleutel:
            return "kommagetallen"
        b = sleutel.rsplit("x", 1)[-1]
        return f"× {len(b)} cijfer{'s' if len(b) > 1 else ''}"


# ---- staartdeling ------------------------------------------------------------------------------------

def staart_stappen(deeltal, deler, decimalen):
    """Bouwt de stappen van deeltal : deler (deeltal als Decimal; het quotiënt krijgt hoogstens `decimalen`
    decimalen, of meer als het deeltal er zelf meer heeft). Geeft (getoond deeltal, stappen, quotiënt, rest)."""
    eigen = _decimalen(deeltal)
    na = max(eigen, decimalen)
    geheel, _, deci = format(deeltal.quantize(D(1).scaleb(-na)), "f").partition(".")
    cijfers = geheel + deci
    k = len(geheel)
    stappen = []
    p, cur = 0, int(cijfers[0])
    while cur < deler and p + 1 < k:  # eerste stuk: zo weinig cijfers als nodig
        p += 1
        cur = cur * 10 + int(cijfers[p])
    while True:
        q = cur // deler
        if deler < 10:
            tip = f"Zoek in de tafel van {deler}: welk veelvoud past net in {cur}?"
        else:
            rond = (deler + 5) // 10 * 10
            tip = (f"Schat: {deler} is ongeveer {rond}. Hoeveel keer gaat {rond} in {cur}? "
                   f"Controleer daarna met {deler}.")
        stappen.append(Stap("deel", f"Hoeveel keer gaat {deler} in {cur}?", q, tip, p, p == k))
        rest = cur
        if q:
            stappen.append(Stap("maal", f"{q} × {deler} =", q * deler, f"Reken {q} × {deler}.", p))
            rest = cur - q * deler
            stappen.append(Stap("min", f"{cur} − {q * deler} =", rest, f"Trek af: {cur} − {q * deler}.", p))
        if p + 1 >= len(cijfers) or (rest == 0 and p + 1 >= k + eigen):
            break
        p += 1
        cur = rest * 10 + int(cijfers[p])
        extra = " (na de komma: ook een komma in de uitkomst)" if p == k else ""
        stappen.append(Stap("neer", f"Haal de {cijfers[p]} neer{extra}. Welk getal krijg je?", cur,
                            f"Zet de {cijfers[p]} achter de {rest}: dat geeft {cur}.", p))
    na_komma = max(0, p + 1 - k)
    getoond = geheel + ("," + deci[:na_komma] if na_komma else "")
    quotient = D(int(cijfers[:p + 1]) // deler).scaleb(-na_komma)
    return getoond, stappen, quotient, rest


def staart_fout(stap, gegeven, deler):
    """(code, uitleg) voor een fout antwoord op een stap."""
    if stap.soort == "deel":
        cur = int(stap.vraag.split(" in ")[1].rstrip("?"))
        if gegeven * deler > cur:
            return "staart_te_veel", f"{gegeven} × {deler} = {gegeven * deler}, dat is meer dan {cur}: te veel."
        return ("staart_te_weinig", f"Met {gegeven} hou je {cur - gegeven * deler} over, en dat is {deler} of meer: "
                "de deler past er nog eens in.")
    if stap.soort == "maal":
        return "staart_maal", f"Kijk de vermenigvuldiging na: {stap.vraag} {stap.antwoord}."
    if stap.soort == "min":
        return "staart_min", f"Kijk de aftrekking na: {stap.vraag} {stap.antwoord}."
    return "staart_neer", stap.tip


class Delen(_Cijferen):
    id = "wiskunde.cijferen.delen"
    naam = "Staartdeling"
    lang = True
    spiek_kop = "STAARTDELING"
    omschrijving = "stap voor stap: deel, maal, min, neer"
    les = {("rest", "opgaand"): ("Stap voor stap", "174 : 3"), "komma": ("Verder na de komma", "17 : 2 = 8,5")}
    _STEUN = "Deel, maal, min, haal neer. Is de rest kleiner dan de deler?"
    steun = {"rest": _STEUN, "opgaand": _STEUN, "komma": "Deel, maal, min, haal neer. Wanneer zet je de komma in de uitkomst?",
             "foutenjager": STEUN_FJ}
    denkfouten = {"staart_te_veel": "bij de staartdeling te veel keer geschat",
                  "staart_te_weinig": "bij de staartdeling te weinig keer geschat (rest te groot)",
                  "staart_maal": "een maalfout in de staartdeling", "staart_min": "een aftrekfout in de staartdeling",
                  "staart_neer": "verkeerd neergehaald in de staartdeling", **DENK_FJ_STAP}
    vast = ("soort",)

    def maak_met(self, p, rng, data=None):
        if (data or {}).get("soort") == "foutenjager" or (
                not (data and "soort" in data) and p.get("foutenjager") and rng.random() < p["foutenjager"]):
            return foutenjager_deel(self, p, rng)  # W8 (0.53): de Foutenjager bij de staartdeling
        soorten = ["rest" if p["rest"] else "opgaand"] + (["komma"] if p["decimalen"] else [])
        soort = data["soort"] if data and "soort" in data else rng.choice(soorten)
        lo = 10 ** (p["deler_cijfers"] - 1)
        deler = rng.randint(max(2, lo), 10 * lo - 1)
        while deler % 10 == 0 or deler in (10, 11):
            deler = rng.randint(max(2, lo), 10 * lo - 1)
        if soort == "komma":
            dec = rng.randint(1, max(1, p["decimalen"]))
            for _ in range(50):
                q = D(rng.randint(10 ** (p["cijfers"] - 1) // deler + 1, 10 ** p["cijfers"] // deler)) + D(rng.randint(1, 10 ** dec - 1)).scaleb(-dec)
                deeltal = (q * deler).normalize()
                if _decimalen(q) == dec:
                    break
        else:
            lo_d = max(deler * 2, 10 ** (p["cijfers"] - 1))
            deeltal = D(rng.randint(lo_d, 10 ** p["cijfers"] - 1))
            if soort == "opgaand" or not p["rest"]:
                deeltal = D(int(deeltal) - int(deeltal) % deler)
            dec = 0
        getoond, stappen, quotient, rest = staart_stappen(deeltal, deler, dec)
        model = Staartdeling(getoond, deler, stappen, rest)
        toon = fmt(quotient) + (f" rest {rest}" if rest and not dec else "")
        d = {"deeltal": str(deeltal), "deler": deler, "dec": dec, "rest": rest if not dec else 0, "soort": soort,
             "onderwerp": {"rest": "met rest", "opgaand": "zonder rest", "komma": "kommagetal"}[soort]}
        return Vraag(self.id, f"{self.id}:{fmt(deeltal)}:{deler}", f"{fmt(deeltal)} : {deler} =", quotient, data=d,
                     invoer="staart", model=model, verwacht_tekst=toon)

    def les_soorten(self, p):
        return ("rest" if p["rest"] else "opgaand",) + (("komma",) if p["decimalen"] else ())

    def les_parameters(self, p, soort):
        """Hoogstens 3 cijfers in het quotiënt: meer stappen passen niet op één scherm."""
        return {**p, "cijfers": 2 if soort == "komma" else 3, "decimalen": min(p["decimalen"], 1)}

    def stap_fout(self, v, stap, gegeven):
        return staart_fout(stap, gegeven, v.model.deler)

    # ---- op papier (Moeilijk en Heel moeilijk, #17 S2) ------------------------------------------------------
    def papier_nakijken(self, v, rijen, qcijfers, komma):
        """Het kind is klaar (Enter). Geeft (getypt antwoord, getal of None, diagnose of None), of (None, melding)
        als er nog geen quotiënt staat. Juist = het quotiënt klopt en een rest staat onderaan; tussenfouten bij een
        juiste uitkomst tellen niet (de ontwikkelaar, 7/12)."""
        m = v.model
        nk = m.nakijken_papier(rijen, qcijfers, komma)
        if nk["uitkomst"] is None:
            return None, "Er staat een gat in je quotiënt."
        if not nk["uitkomst"]:
            return None, "Schrijf eerst het quotiënt: rechts, onder de deler."
        getal = lees_getal(nk["uitkomst"])
        met_rest = bool(m.rest) and not v.data.get("dec")
        tekst = nk["uitkomst"] + (f" rest {nk['rest']}" if met_rest and nk["rest"] is not None else "")
        rest_goed = not met_rest or nk["rest"] == m.rest
        if getal == v.antwoord and rest_goed:
            return tekst, getal, None
        return tekst, (getal if rest_goed else None), self.papier_diagnose(v, nk, getal == v.antwoord)

    def papier_diagnose(self, v, nk, uitkomst_goed):
        """Waar het misging: de eerste foute plaats op papier (beslissing 3 van de ontwikkelaar); geen tussenregels = None."""
        f, deler = nk["fout"], v.model.deler
        if not nk["regels"]:
            return None if not uitkomst_goed else (None, "Schrijf de rest onderaan: wat blijft er over?")
        if f and f["stand"] == "leeg":
            return None, f"Je eerste fout zit bij regel {f['rij']}: daar ontbreekt iets."
        if f and f["soort"] == "q":
            code = "staart_te_veel" if f.get("gegeven", 0) > f["waarde"] else "staart_te_weinig"
            return code, f"Je eerste fout zit in het quotiënt: hoeveel keer gaat {deler} in {f['cur']}?"
        if f and f["soort"] == "maal":
            return "staart_maal", f"Je eerste fout zit bij {f['q']} × {deler} (regel {f['rij']})."
        if f and f["soort"] == "min":
            return "staart_min", f"Je eerste fout zit bij {f['cur']} − {f['product']} (regel {f['rij']})."
        if f:
            return ("staart_neer", f"Je eerste fout zit bij het neerhalen van de {f['cijfer']} (regel {f['rij']}): "
                    "kijk naar de stippellijn.")
        if nk["te_vroeg"]:
            return None, "Je tussenregels kloppen, maar ze stoppen te vroeg. Schrijf elke stap op."
        if uitkomst_goed:
            return None, "Schrijf de rest onderaan: wat blijft er over?"
        return None, "Je tussenregels kloppen. Kijk het quotiënt na (ook de komma)."

    def papier_hulp(self, v, rijen, qcijfers, komma):
        """F1 op papier: alleen in welk blok een redeneringsfout zit (zoals bij ×, #19); anders de gewone tip."""
        f = v.model.nakijken_papier(rijen, qcijfers, komma)["fout"]
        if f:
            b = f["blok"]
            return f"Hé, je hebt een redeneringsfout in blok {b} (regel {2 * b - 1} en {2 * b})."
        return self.tip(v)

    def lees(self, tekst):
        m = re.match(r"\s*([-−]?[\d.,]+)", tekst or "")
        return lees_getal(m.group(1)) if m else None

    def uitleg(self, v):
        d = v.data
        if d.get("soort") == "foutenjager":
            return list(d["uitleg"])
        q = v.antwoord
        regels = [f"{fmt(D(d['deeltal']))} : {d['deler']} = {v.verwacht}"]
        controle = f"{fmt(q)} × {d['deler']}" + (f" + {d['rest']}" if d["rest"] else "")
        regels.append(f"Controle: {controle} = {fmt(q * d['deler'] + d['rest'])}.")
        return regels

    def tip(self, v):
        if v.data.get("soort") == "foutenjager":
            return FJ_STAP_TIP
        return "Deel → vermenigvuldig → trek af → haal neer. De rest moet kleiner zijn dan de deler."

    def diagnose(self, v, getal):
        if v.data.get("soort") == "foutenjager" and getal is not None and getal != v.antwoord:
            return foutenjager_stap_diagnose(v, getal)
        return super().diagnose(v, getal)

    def onderwerp_van_sleutel(self, sleutel):
        if not sleutel.startswith(self.id + ":"):
            return None
        return "kommagetal" if "," in sleutel else "staartdeling"


OPTELLEN = Optellen()
AFTREKKEN = Aftrekken()
VERMENIGVULDIGEN = Vermenigvuldigen()
DELEN = Delen()
ALLE = [OPTELLEN, AFTREKKEN, VERMENIGVULDIGEN, DELEN]
