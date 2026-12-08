"""Getallen: plaatswaarde, afronden, deelbaarheid (en delers, veelvouden, priemgetallen, ggd, kgv) en de
getallenlijn (aflezen, aanduiden met inzoomen, sprongen, thermometer met negatieve getallen).
"""

import math
from decimal import ROUND_HALF_UP, Decimal

from ..getal import fmt, fmt_groot
from ..modellen import Getallenlijn, Ordenlijst, meerkeuze, orden_tekst
from ..onderwerp import Onderwerp, Vraag, teken_klopt

D = Decimal

PLAATSEN = [  # (macht van 10, naam, afkorting)
    (6, "miljoenen", "M"), (5, "honderdduizendtallen", "HD"), (4, "tienduizendtallen", "TD"),
    (3, "duizendtallen", "D"), (2, "honderdtallen", "H"), (1, "tientallen", "T"), (0, "eenheden", "E"),
    (-1, "tienden", "t"), (-2, "honderdsten", "h"), (-3, "duizendsten", "d"),
]
NAAM = {k: n for k, n, _ in PLAATSEN}
AFK = {k: a for k, _, a in PLAATSEN}


def _getal(rng, cijfers, decimalen, verschillend=True):
    """Een getal met `cijfers` cijfers voor de komma en `decimalen` erna (liefst allemaal verschillend)."""
    for _ in range(100):
        tekst = str(rng.randint(1, 9)) + "".join(str(rng.randint(0, 9)) for _ in range(cijfers - 1 + decimalen))
        if not verschillend or len(set(tekst)) == len(tekst) or cijfers + decimalen > 10:
            break
    return D(tekst).scaleb(-decimalen)


def _cijfer_op(getal, k):
    return int(abs(getal).scaleb(-k) // 1 % 10)


class _Getallen(Onderwerp):
    def spiekbrief(self):
        return SPIEKBRIEF


# ---- plaatswaarde ----------------------------------------------------------------------

class Plaatswaarde(_Getallen):
    id = "wiskunde.getallen.plaatswaarde"
    naam = "Plaatswaarde"
    spiek_kop = "PLAATSWAARDE"
    omschrijving = "wat is elk cijfer waard? (E, T, H … t, h)"
    denkfouten = {"cijfer_ipv_waarde": "het cijfer gegeven in plaats van zijn waarde",
                  "verkeerde_plaats": "een plaats ernaast gekeken"}
    vast = ("soort",)

    def maak_met(self, p, rng, data=None):
        cijfers = rng.randint(max(2, p["max_cijfers"] - 2), p["max_cijfers"])
        dec = rng.randint(0, p["decimalen"])
        g = _getal(rng, cijfers, dec)
        soort = data["soort"] if data and "soort" in data else rng.choice(["cijfer", "waarde", "samenstellen"])
        plaatsen = [k for k in range(cijfers - 1, -dec - 1, -1) if _cijfer_op(g, k) != 0]
        k = rng.choice(plaatsen)
        c = _cijfer_op(g, k)
        d = {"soort": soort, "getal": str(g), "k": k, "cijfers": cijfers, "dec": dec, "onderwerp": soort}
        if soort == "cijfer":
            return Vraag(self.id, f"{self.id}:cijfer:{fmt(g)}:{k}",
                         f"Welk cijfer staat bij de {NAAM[k]} in {fmt_groot(g)}?", D(c), data=d)
        if soort == "waarde":  # de bedoelde c valt op: er kunnen er meer in het getal staan (#75)
            begin, getal = f"Hoeveel is de {c} waard in ", fmt_groot(g)
            plekken = [i for i, ch in enumerate(getal) if ch.isdigit()]
            voor_komma = sum(ch.isdigit() for ch in getal.partition(",")[0])
            return Vraag(self.id, f"{self.id}:waarde:{fmt(g)}:{k}", f"{begin}{getal}?", D(c).scaleb(k), data=d,
                         nadruk=(len(begin) + plekken[voor_komma - 1 - k],))
        delen = [(kk, _cijfer_op(g, kk)) for kk in range(cijfers - 1, -dec - 1, -1) if _cijfer_op(g, kk)]
        rng.shuffle(delen)
        tekst = " + ".join(f"{c_} {AFK[kk]}" for kk, c_ in delen)
        d["delen"] = delen
        return Vraag(self.id, f"{self.id}:samenstellen:{fmt(g)}", f"Schrijf als getal: {tekst} =", g, data=d)

    def uitleg(self, v):
        d = v.data
        g, k = D(d["getal"]), d["k"]
        rij = "  ".join(f"{AFK[kk]}:{_cijfer_op(g, kk)}" for kk in range(d["cijfers"] - 1, -d["dec"] - 1, -1))
        if d["soort"] == "cijfer":
            return [f"Zet {fmt_groot(g)} in een tabel: {rij}", f"Bij de {NAAM[k]} staat een {_cijfer_op(g, k)}."]
        if d["soort"] == "waarde":
            c = _cijfer_op(g, k)
            return [f"De {c} staat bij de {NAAM[k]}.",
                    f"Hij is dus {c} × {fmt_groot(D(1).scaleb(k))} = {fmt_groot(v.antwoord)} waard."]
        return ["Zet elk cijfer op zijn plaats (E = eenheden, T = tientallen, H = honderdtallen, D = duizendtallen, "
                "t = tienden, h = honderdsten).", f"Je krijgt: {rij} → {fmt_groot(g)}",
                "Een plaats zonder cijfer krijgt een 0."]

    def tip(self, v):
        return "Tel vanaf de komma (of vanaf rechts): E, T, H, D, TD … en na de komma t, h, d."

    def diagnose(self, v, getal):
        if getal is None or getal == v.antwoord:
            return None
        d = v.data
        g, k = D(d["getal"]), d["k"]
        if d["soort"] == "waarde" and getal == _cijfer_op(g, k):
            return "cijfer_ipv_waarde", "Je gaf het cijfer. Gevraagd is wat het waard is: denk aan zijn plaats."
        if d["soort"] == "cijfer" and getal in (_cijfer_op(g, k + 1), _cijfer_op(g, k - 1)):
            return "verkeerde_plaats", "Dat cijfer staat één plaats ernaast. Tel de plaatsen nog eens."
        return None

    def onderwerp_van_sleutel(self, sleutel):
        delen = sleutel.split(":")
        return delen[1] if len(delen) >= 3 and delen[0] == self.id else None


# ---- afronden ------------------------------------------------------------------------------

class Afronden(_Getallen):
    id = "wiskunde.getallen.afronden"
    naam = "Afronden"
    spiek_kop = "AFRONDEN"
    omschrijving = "op tientallen, honderdtallen … en tienden"
    denkfouten = {"afgekapt": "afgekapt in plaats van afgerond", "verkeerde_plaats_afronden": "op de verkeerde plaats afgerond"}
    vast = ("k",)

    def maak_met(self, p, rng, data=None):
        k = data["k"] if data and "k" in data else rng.choice(p["plaatsen"])
        cijfers = max(k + 2, rng.randint(2, p["max_cijfers"])) if k >= 0 else rng.randint(1, 3)
        dec = max(0, -k + 1) if k < 0 else rng.randint(0, p["decimalen"])
        g = _getal(rng, cijfers, dec, verschillend=False)
        uit = (g.scaleb(-k)).quantize(D(1), rounding=ROUND_HALF_UP).scaleb(k)
        d = {"getal": str(g), "k": k, "onderwerp": NAAM[k]}
        return Vraag(self.id, f"{self.id}:{k}:{fmt(g)}", f"Rond {fmt_groot(g)} af op {NAAM[k]}:", uit.normalize(),
                     data=d)

    def uitleg(self, v):
        g, k = D(v.data["getal"]), v.data["k"]
        rechts = _cijfer_op(g, k - 1)
        omhoog = rechts >= 5
        return [f"Kijk naar het cijfer rechts van de {NAAM[k]}: dat is een {rechts}.",
                f"{rechts} is {'5 of meer: naar boven' if omhoog else 'minder dan 5: naar beneden'} afronden.",
                f"{fmt_groot(g)} ≈ {fmt_groot(v.antwoord)}"]

    def tip(self, v):
        return "Kijk naar het cijfer net rechts van de plaats waarop je afrondt: 0-4 naar beneden, 5-9 naar boven."

    def diagnose(self, v, getal):
        if getal is None or getal == v.antwoord:
            return None
        g, k = D(v.data["getal"]), v.data["k"]
        if getal == (g.scaleb(-k) // 1).scaleb(k):
            return "afgekapt", "Je liet de cijfers gewoon weg (afkappen). Kijk naar het cijfer rechts: is het 5 of meer?"
        for kk in (k - 1, k + 1):
            if getal == g.scaleb(-kk).quantize(D(1), rounding=ROUND_HALF_UP).scaleb(kk):
                return "verkeerde_plaats_afronden", f"Je rondde af op de {NAAM.get(kk, '?')}, niet op de {NAAM[k]}."
        return None

    def onderwerp_van_sleutel(self, sleutel):
        delen = sleutel.split(":")
        if len(delen) < 3 or delen[0] != self.id:
            return None
        try:  # de plaats kan negatief zijn (-1 = op 0,1); een vreemde sleutel: geen crash (#87)
            return NAAM.get(int(delen[1]))
        except ValueError:
            return None


# ---- deelbaarheid, delers, veelvouden ------------------------------------------------------------

REGELS = {
    2: "het laatste cijfer is even (0, 2, 4, 6 of 8)",
    3: "de som van de cijfers is deelbaar door 3",
    4: "het getal gevormd door de laatste twee cijfers is deelbaar door 4",
    5: "het laatste cijfer is 0 of 5",
    6: "het getal is deelbaar door 2 én door 3",
    9: "de som van de cijfers is deelbaar door 9",
    10: "het laatste cijfer is 0",
    25: "het eindigt op 00, 25, 50 of 75",
    100: "het eindigt op 00",
}


def _delers(n):
    return [d for d in range(1, n + 1) if n % d == 0]


def _priem(n):
    return n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1))


class Deelbaarheid(_Getallen):
    id = "wiskunde.getallen.deelbaarheid"
    naam = "Deelbaarheid"
    spiek_kop = "DEELBAAR DOOR …"
    omschrijving = "kenmerken, delers, priemgetallen, ggd, kgv"
    denkfouten = {"kenmerk": "het kenmerk van deelbaarheid verkeerd toegepast"}
    vast = ("soort", "deler")

    def maak_met(self, p, rng, data=None):
        soort = data["soort"] if data and "soort" in data else rng.choice(p["soorten"])
        d = {"soort": soort, "onderwerp": soort}
        if soort == "deelbaar":
            deler = data["deler"] if data and "deler" in data else rng.choice(p["delers"])
            n = rng.randint(p["max"] // 20, p["max"])
            if rng.random() < 0.5:
                n -= n % deler  # een veelvoud
            n = max(n, deler)
            d.update(deler=deler, n=n, onderwerp=f"deelbaar door {deler}")
            return Vraag(self.id, f"{self.id}:deelbaar:{deler}:{n}", f"Is {fmt_groot(D(n))} deelbaar door {deler}? "
                         "(ja of nee)", "ja" if n % deler == 0 else "nee", data=d, invoer="janee")
        if soort == "priem":
            n = rng.randint(2, 100)
            d["n"] = n
            return Vraag(self.id, f"{self.id}:priem:{n}", f"Is {n} een priemgetal? (ja of nee)",
                         "ja" if _priem(n) else "nee", data=d, invoer="janee")
        if soort == "delers":
            n = rng.choice([12, 16, 18, 20, 24, 28, 30, 32, 36, 40, 42, 45, 48, 50, 60])
            d["n"] = n
            return Vraag(self.id, f"{self.id}:delers:{n}", f"Hoeveel delers heeft {n}?", D(len(_delers(n))), data=d)
        a, b = rng.sample([2, 3, 4, 5, 6, 8, 9, 10, 12, 14, 15, 16, 18, 20, 24, 30], 2)
        d.update(a=a, b=b)
        if soort == "ggd":
            return Vraag(self.id, f"{self.id}:ggd:{a}:{b}", f"Wat is de grootste gemene deler van {a} en {b}?",
                         D(math.gcd(a, b)), data=d)
        return Vraag(self.id, f"{self.id}:kgv:{a}:{b}", f"Wat is het kleinste gemeen veelvoud van {a} en {b}?",
                     D(a * b // math.gcd(a, b)), data=d)

    def uitleg(self, v):
        d = v.data
        s = d["soort"]
        if s == "deelbaar":
            n, deler = d["n"], d["deler"]
            regels = [f"Deelbaar door {deler}: {REGELS[deler]}."]
            if deler in (3, 6, 9):
                som, door = sum(int(c) for c in str(n)), 9 if deler == 9 else 3
                regels.append(f"{' + '.join(str(n))} = {som}, en {som} is {'' if som % door == 0 else 'niet '}"
                              f"deelbaar door {door}.")
            regels.append(f"{fmt_groot(D(n))} : {deler} = {fmt(D(n) / deler)}, dus {'ja' if n % deler == 0 else 'nee'}.")
            return regels
        if s == "priem":
            n = d["n"]
            if _priem(n):
                return [f"{n} is alleen deelbaar door 1 en door {n} zelf: een priemgetal."]
            kleinste = next(x for x in range(2, n + 1) if n % x == 0)
            return [f"{n} = {kleinste} × {n // kleinste}, dus {n} heeft meer delers dan 1 en zichzelf: geen priemgetal."
                    if n > 1 else "1 is geen priemgetal."]
        if s == "delers":
            ds = _delers(d["n"])
            return [f"De delers van {d['n']}: {', '.join(map(str, ds))}.", f"Dat zijn er {len(ds)}.",
                    "Zoek ze in paren: 1 × …, 2 × …, 3 × … zo vind je ze allemaal."]
        a, b = d["a"], d["b"]
        if s == "ggd":
            return [f"Delers van {a}: {', '.join(map(str, _delers(a)))}", f"Delers van {b}: {', '.join(map(str, _delers(b)))}",
                    f"De grootste die in allebei zit: {math.gcd(a, b)}."]
        veelvouden_a = [a * i for i in range(1, 11)]
        return [f"Veelvouden van {a}: {', '.join(map(str, veelvouden_a[:8]))} …",
                f"Veelvouden van {b}: {', '.join(str(b * i) for i in range(1, 9))} …",
                f"Het kleinste dat in allebei zit: {a * b // math.gcd(a, b)}."]

    def tip(self, v):
        if v.data["soort"] == "deelbaar":
            return f"Kenmerk: {REGELS[v.data['deler']]}."
        return {"priem": "Een priemgetal heeft precies 2 delers: 1 en zichzelf.",
                "delers": "Zoek de delers in paren: 1 × 24, 2 × 12, 3 × 8 …",
                "ggd": "Schrijf de delers van allebei op en zoek de grootste die ze samen hebben.",
                "kgv": "Schrijf de veelvouden van allebei op en zoek het kleinste dat ze samen hebben."}[v.data["soort"]]

    def diagnose(self, v, getal):
        if getal is None or getal == v.antwoord or v.data["soort"] != "deelbaar":
            return None
        return "kenmerk", f"Gebruik het kenmerk: {REGELS[v.data['deler']]}."

    def onderwerp_van_sleutel(self, sleutel):
        delen = sleutel.split(":")
        if len(delen) < 3 or delen[0] != self.id:
            return None
        return f"deelbaar door {delen[2]}" if delen[1] == "deelbaar" else delen[1]


# ---- vergelijken en ordenen: soorten van de getallenlijn (0.46, met de bouwstenen B1 meerkeuze, B2 ordenlijst en B3
# ≤ ≥; de vader: wat bij een bestaand onderwerp past, komt erbij als soort vraag) -----------------------------------------

VERGELIJK_SOORTEN = ("vergelijk", "klopt", "grootste", "orden")  # klopt (≤ en ≥) vanaf het 4de leerjaar


def _cijfers(g):
    """Het aantal cijfers na de komma."""
    return max(0, -g.normalize().as_tuple().exponent)


def _buur(rng, g, p, komma=True):
    """Een getal dat op g lijkt (een denkval): twee cijfers gewisseld, één cijfer anders, of een cijfer na de komma
    meer of minder (0,5 en 0,45)."""
    tekst = format(abs(g), "f")
    soort = rng.choice(["wissel", "cijfer", "komma"] if komma else ["wissel", "cijfer"])
    cijfers = [i for i, c in enumerate(tekst) if c.isdigit()]
    if soort == "wissel" and len(cijfers) >= 2:
        i = rng.randrange(len(cijfers) - 1)
        a, b = cijfers[i], cijfers[i + 1]
        lijst = list(tekst)
        lijst[a], lijst[b] = lijst[b], lijst[a]
        tekst = "".join(lijst)
    elif soort == "komma":
        if "." in tekst and len(tekst.split(".")[1]) > 1 and rng.random() < 0.5:
            tekst = tekst[:-1]
        elif _cijfers(D(tekst)) < p["decimalen"]:
            tekst = (tekst if "." in tekst else tekst + ".") + str(rng.randint(1, 9))
        else:
            tekst = tekst[:-1]
    else:
        i = rng.choice(cijfers)
        c = int(tekst[i])
        nieuw = (c + rng.choice([-1, 1])) % 10 if i != cijfers[0] else max(1, min(9, c + rng.choice([-1, 1])))
        tekst = tekst[:i] + str(nieuw) + tekst[i + 1:]
    uit = D(tekst.rstrip(".")) if tekst.strip(".") else D(0)
    return -uit if g < 0 else uit


def _reeks(rng, p, n, max_cijfers=None):
    """n verschillende getallen die op elkaar lijken (allemaal even groot ongeveer), of (vanaf 5) negatieve getallen
    rond nul. max_cijfers: hoogstens zoveel cijfers voor de komma (een ordenlijst moet op één rij passen)."""
    if p.get("negatief") and rng.random() < 0.35:
        grens = rng.choice([10, 20, 50])
        uit = set()
        while len(uit) < n:
            uit.add(D(rng.randint(-grens, grens)))
        return [g for g in rng.sample(sorted(uit), n)]
    for _ in range(50):
        hoogst = min(len(str(p["max"])) - 1, max_cijfers or 99)
        cijfers = rng.randint(max(2, hoogst - 2), hoogst)
        dec = rng.randint(0, p["decimalen"])
        if dec and cijfers > 3:
            cijfers = rng.randint(1, 3)  # kommagetallen: het gaat om de cijfers na de komma
        basis = _getal(rng, cijfers, dec, verschillend=False)
        uit = {basis.normalize()}
        for _ in range(40):
            if len(uit) >= n:
                break
            b = _buur(rng, rng.choice(sorted(uit)), p, komma=dec > 0)
            if b > 0:
                uit.add(b.normalize())
        if len(uit) >= n:
            lijst = sorted(uit)
            rng.shuffle(lijst)
            return lijst[:n]
    return [D(i) for i in rng.sample(range(1, 100), n)]


def _teken(a, b):
    return "<" if a < b else (">" if a > b else "=")


class _VergelijkSoorten:
    """De vergelijk-soorten voor de getallenlijn (mengklasse)."""

    denkfouten = {"langer_is_groter": "een kommagetal met meer cijfers na de komma groter gevonden",
                  "negatief_omgekeerd": "bij negatieve getallen groter en kleiner omgewisseld",
                  "omgekeerd_geordend": "van groot naar klein gezet in plaats van klein naar groot (of omgekeerd)"}

    def maak_vergelijk(self, soort, p, rng):
        """Een vraag van een vergelijk-soort (VERGELIJK_SOORTEN). ≤ en ≥ mogen waar "klopt" in de leerlijn staat; vanaf
        de negatieve getallen (5de) ook 5 getallen ordenen en van groot naar klein."""
        met_gelijk = "klopt" in p["soorten"]
        if soort == "vergelijk":
            a, b = _reeks(rng, p, 2) if rng.random() < 0.85 else [_reeks(rng, p, 1)[0]] * 2
            d = {"soort": soort, "a": str(a), "b": str(b), "met_gelijk": met_gelijk, "onderwerp": soort}
            return Vraag(self.id, f"{self.id}:{soort}:{fmt(a)}:{fmt(b)}", f"{fmt_groot(a)}  …  {fmt_groot(b)}",
                         _teken(a, b), data=d, invoer="vergelijk")
        if soort == "klopt":
            a, b = _reeks(rng, p, 2) if rng.random() < 0.85 else [_reeks(rng, p, 1)[0]] * 2
            waar = a == b or rng.random() < 0.5  # evenveel ja als nee (gelijk = altijd ja)
            teken = ("≤" if a <= b else "≥") if waar else ("≥" if a < b else "≤")
            d = {"soort": soort, "a": str(a), "b": str(b), "teken": teken, "onderwerp": soort}
            return Vraag(self.id, f"{self.id}:{soort}:{fmt(a)}{teken}{fmt(b)}",
                         f"Klopt het? {fmt_groot(a)} {teken} {fmt_groot(b)}", "ja" if teken_klopt(a, b, teken) else "nee",
                         data=d, invoer="janee")
        getallen = _reeks(rng, p, 5 if p["negatief"] else 4, 6) if soort == "orden" else _reeks(rng, p, 4)
        teksten = [fmt_groot(g) for g in getallen]
        if soort == "grootste":
            groot = rng.random() < 0.5
            juist = fmt_groot(max(getallen) if groot else min(getallen))
            d = {"soort": soort, "getallen": [str(g) for g in getallen], "groot": groot, "onderwerp": soort}
            return Vraag(self.id, f"{self.id}:{soort}:{'/'.join(teksten)}",
                         f"Welk getal is het {'grootst' if groot else 'kleinst'}?", data=d, invoer="meerkeuze",
                         **meerkeuze(teksten, juist))
        teken = ">" if p["negatief"] and rng.random() < 0.3 else "<"
        juist = [fmt_groot(g) for g in sorted(getallen, reverse=teken == ">")]
        d = {"soort": "orden", "getallen": [str(g) for g in getallen], "teken": teken, "onderwerp": "orden"}
        richting = "van groot naar klein" if teken == ">" else "van klein naar groot"
        return Vraag(self.id, f"{self.id}:orden:{'/'.join(teksten)}", f"Zet {richting}.", orden_tekst(juist, teken),
                     data=d, invoer="orden", model=Ordenlijst(teksten, teken))

    def nakijken(self, v, getal):
        if v.data.get("soort") == "vergelijk" and v.data.get("met_gelijk") and getal in ("≤", "≥"):
            return teken_klopt(D(v.data["a"]), D(v.data["b"]), getal)  # 3 ≤ 5 klopt ook
        return super().nakijken(v, getal)

    def tip_vergelijk(self, v):
        soort = v.data.get("soort")
        if soort == "orden":
            return "Zoek eerst het kleinste getal (of het grootste). Kijk naar het aantal cijfers voor de komma."
        if soort == "klopt":
            return "≤ betekent: kleiner dan of gelijk aan. ≥ betekent: groter dan of gelijk aan."
        return "Vergelijk cijfer per cijfer, van links naar rechts. Kommagetallen: 0,5 = 0,50."

    def uitleg_vergelijk(self, v):
        soort = v.data.get("soort")
        if soort == "vergelijk":
            a, b = D(v.data["a"]), D(v.data["b"])
            return [f"{fmt_groot(a)} {_teken(a, b)} {fmt_groot(b)}", self._waarom(a, b)]
        if soort == "klopt":
            a, b = D(v.data["a"]), D(v.data["b"])
            return [f"{fmt_groot(a)} {_teken(a, b)} {fmt_groot(b)}, dus {fmt_groot(a)} {v.data['teken']} "
                    f"{fmt_groot(b)} {'klopt' if v.antwoord == 'ja' else 'klopt niet'}.",
                    "≤ klopt bij < en bij =; ≥ klopt bij > en bij =."]
        getallen = sorted(D(g) for g in v.data["getallen"])
        return [self._waarom(getallen[0], getallen[-1])]  # de juiste volgorde staat al in de kop

    def _waarom(self, a, b):
        if a < 0 or b < 0:
            return "Negatieve getallen: hoe verder van nul, hoe kleiner (−5 < −2)."
        if _cijfers(a) != _cijfers(b):
            return "Maak de kommagetallen even lang: 0,5 = 0,50. Meer cijfers na de komma is niet groter."
        return "Kijk eerst naar het aantal cijfers, dan cijfer per cijfer van links."

    def diagnose_vergelijk(self, v, getal):
        soort = v.data.get("soort")
        if getal is None or self.nakijken(v, getal):
            return None
        if soort == "vergelijk" and getal in ("<", ">"):
            a, b = D(v.data["a"]), D(v.data["b"])
            if a < 0 and b < 0:
                return "negatief_omgekeerd", "Bij negatieve getallen is het omgekeerd: −5 is kleiner dan −2."
            if _cijfers(a) != _cijfers(b) and teken_klopt(_cijfers(a), _cijfers(b), getal):
                return "langer_is_groter", "Meer cijfers na de komma is niet groter. Maak ze even lang: 0,5 = 0,50."
        if soort == "grootste":
            getallen = [D(g) for g in v.data["getallen"]]
            gekozen = next((g for g in getallen if fmt_groot(g) == getal), None)
            if gekozen is not None and gekozen > 0 and _cijfers(gekozen) == max(_cijfers(g) for g in getallen) \
                    and _cijfers(gekozen) > min(_cijfers(g) for g in getallen) and v.data.get("groot"):
                return "langer_is_groter", "Meer cijfers na de komma is niet groter. Maak ze even lang: 0,5 = 0,50."
        if soort == "orden":
            omgekeerd = orden_tekst(list(reversed(v.antwoord.split(f" {v.data['teken']} "))), v.data["teken"])
            if getal == omgekeerd:
                return "omgekeerd_geordend", "Je zette ze in de omgekeerde volgorde. Lees de opdracht nog eens."
        return None



# ---- de getallenlijn ----------------------------------------------------------------------------

class GetallenlijnOnderwerp(_VergelijkSoorten, _Getallen):
    id = "wiskunde.getallen.getallenlijn"
    naam = "Getallenlijn"
    spiek_kop = "GETALLENLIJN"
    omschrijving = "aflezen, sprongen, vergelijken, ordenen"
    denkfouten = {"streepje_ernaast": "één streepje ernaast", "niet_ingezoomd": "niet ver genoeg ingezoomd",
                  "sprong_verkeerde_kant": "de verkeerde kant op gesprongen", **_VergelijkSoorten.denkfouten}
    vast = ("soort",)

    def maak_met(self, p, rng, data=None):
        soort = data["soort"] if data and data.get("soort") in p["soorten"] else rng.choice(p["soorten"])
        if soort in VERGELIJK_SOORTEN:
            return self.maak_vergelijk(soort, p, rng)
        dec = p["decimalen"]
        d = {"soort": soort, "onderwerp": soort}
        if soort in ("aflezen", "aanduiden"):
            if dec and rng.random() < 0.7:
                stap = D(1).scaleb(-rng.randint(1, dec))
                van = D(rng.randint(0, 9)) * stap * 10 if stap < D("0.1") else D(rng.randint(0, 9))
            else:
                stap = D(rng.choice([1, 10, 100])) if p["max"] >= 1000 else D(rng.choice([1, 10]))
                van = D(rng.randint(0, max(0, p["max"] // int(stap) // 10 - 1))) * stap * 10
                if p["negatief"] and rng.random() < 0.4:
                    van = -stap * 5
            lijn = Getallenlijn(van, van + stap * 10, stap, label_elke=5)
            if soort == "aflezen":
                waarde = van + stap * rng.randint(1, 9)
                lijn.pijl = waarde
                d.update(waarde=str(waarde), stap=str(stap))
                return Vraag(self.id, f"{self.id}:aflezen:{fmt(van)}:{fmt(waarde)}",
                             "Welk getal staat bij de pijl ▼ ?", waarde, data=d, model=lijn)
            # aanduiden: soms tussen twee streepjes (dan moet het kind inzoomen)
            minste = D(1).scaleb(-dec)
            fijner = stap / 10 if stap / 10 >= minste and rng.random() < 0.5 else stap
            stukken = int(10 * stap / fijner)  # niet op een streepje met een getal eronder (te makkelijk)
            waarde = van + fijner * rng.choice([i for i in range(1, stukken) if fijner * i / stap % 5])
            d.update(waarde=str(waarde), stap=str(stap), fijn=str(fijner), minste=str(minste))
            return Vraag(self.id, f"{self.id}:aanduiden:{fmt(waarde)}", f"Duid {fmt(waarde)} aan op de getallenlijn.",
                         waarde, data=d, invoer="lijn", model=lijn)
        if soort == "sprong":
            grens = 10 if p["max"] <= 100 else 20
            a = rng.randint(-grens + 2, grens - 2) if p["negatief"] else rng.randint(0, grens - 2)
            sprong = rng.randint(2, grens // 2) * rng.choice([1, -1])
            if not p["negatief"]:
                sprong = abs(sprong) if a + abs(sprong) <= grens else -min(abs(sprong), a)
            b = a + sprong
            d.update(a=a, sprong=sprong)
            van = (min(a, b) - 2) // 5 * 5 if p["negatief"] else max(0, (min(a, b) - 2) // 5 * 5)
            tot = -(-(max(a, b) + 2) // 5) * 5
            lijn = Getallenlijn(D(van), D(tot), D(1), label_elke=5, markeringen={D(a): "start"})
            op = "+" if sprong >= 0 else "−"
            return Vraag(self.id, f"{self.id}:sprong:{a}{op}{abs(sprong)}", f"{fmt(D(a))} {op} {abs(sprong)} =",
                         D(b), data=d, model=lijn)
        # temperatuur (thermometer)
        nu = rng.randint(-10, 8)
        verschil = rng.randint(2, 9) * rng.choice([1, -1])
        d.update(nu=nu, verschil=verschil)
        lijn = Getallenlijn(D(-15), D(15), D(1), label_elke=5, eenheid="°C", vulling=D(nu), markeringen={D(nu): "nu"})
        wat = f"{verschil} graden warmer" if verschil > 0 else f"{-verschil} graden kouder"
        return Vraag(self.id, f"{self.id}:temperatuur:{nu}:{verschil}",
                     f"Het is {fmt(D(nu))} °C. Het wordt {wat}. Hoeveel °C is het dan?", D(nu + verschil),
                     eenheid="°C", data=d, model=lijn)

    def uitleg(self, v):
        d = v.data
        s = d["soort"]
        if s in VERGELIJK_SOORTEN:
            return self.uitleg_vergelijk(v)
        if s == "aflezen":
            return [f"Elk streepje is {fmt(D(d['stap']))} verder.", f"Tel vanaf {fmt(v.model.van)}: de pijl staat bij "
                    f"{fmt(v.antwoord)}."]
        if s == "aanduiden":
            regels = [f"De streepjes liggen {fmt(D(d['stap']))} uit elkaar."]
            if D(d["fijn"]) < D(d["stap"]):
                onder = (v.antwoord // D(d["stap"])) * D(d["stap"])
                regels.append(f"{fmt(v.antwoord)} ligt tussen {fmt(onder)} en {fmt(onder + D(d['stap']))}: "
                              f"zoom daar in met + (elk nieuw streepje is {fmt(D(d['fijn']))}).")
            regels.append(f"Zet de pijl op {fmt(v.antwoord)} en druk Enter.")
            return regels
        if s == "sprong":
            a, sp = d["a"], d["sprong"]
            richting = "rechts" if sp > 0 else "links"
            tussen = ", ".join(fmt(D(a + i * (1 if sp > 0 else -1))) for i in range(1, abs(sp) + 1))
            return [f"Start bij {fmt(D(a))} en spring {abs(sp)} naar {richting}: {tussen}.", f"Je komt uit bij {fmt(v.antwoord)}."]
        nu, vers = d["nu"], d["verschil"]
        return [f"Warmer = naar boven (naar rechts), kouder = naar beneden (naar links).",
                f"Van {fmt(D(nu))} °C {abs(vers)} graden {'omhoog' if vers > 0 else 'omlaag'}: {fmt(v.antwoord)} °C.",
                "Onder 0 wordt het getal na het minteken groter als het kouder wordt."]

    def tip(self, v):
        s = v.data["soort"]
        if s in VERGELIJK_SOORTEN:
            return self.tip_vergelijk(v)
        if s == "aanduiden":
            return "Beweeg de pijl met ← en →. Ligt het getal tussen twee streepjes? Zoom in met + (en terug met −)."
        if s == "aflezen":
            return "Kijk eerst hoeveel elk streepje waard is."
        return "Teken de sprong in gedachten op de getallenlijn: plus = naar rechts, min = naar links."

    def diagnose(self, v, getal):
        if v.data.get("soort") in VERGELIJK_SOORTEN:
            return self.diagnose_vergelijk(v, getal)
        if getal is None or getal == v.antwoord:
            return None
        d = v.data
        if d["soort"] == "aanduiden":
            if D(d["fijn"]) < D(d["stap"]) and abs(getal - v.antwoord) < D(d["stap"]) and \
                    getal % D(d["stap"]) == 0:
                return "niet_ingezoomd", "Je stond bij het dichtstbijzijnde grote streepje. Zoom in met + om preciezer te zijn."
            if abs(getal - v.antwoord) in (D(d["fijn"]), D(d["stap"])):
                return "streepje_ernaast", "Bijna! Je stond één streepje ernaast."
        if d["soort"] == "sprong" and getal == d["a"] - d["sprong"]:
            return "sprong_verkeerde_kant", "Je sprong de verkeerde kant op: plus = naar rechts, min = naar links."
        if d["soort"] == "temperatuur" and getal == d["nu"] - d["verschil"]:
            return "sprong_verkeerde_kant", "Warmer is naar boven (hoger getal), kouder naar beneden."
        return None

    def onderwerp_van_sleutel(self, sleutel):
        delen = sleutel.split(":")
        return delen[1] if len(delen) >= 3 and delen[0] == self.id else None


SPIEKBRIEF = [
    ("PLAATSWAARDE", "accent"),
    ("  M  HD  TD  D  H  T  E , t  h  d", "bold"),
    ("  M = miljoenen, HD = honderdduizendtallen, TD = tienduizendtallen,", ""),
    ("  D = duizendtallen, H = honderdtallen, T = tientallen, E = eenheden,", ""),
    ("  t = tienden, h = honderdsten, d = duizendsten", ""),
    ("  Nog groter dan M: TM = tienmiljoenen.", ""),
    ("  In 3 405,7 is de 4 vierhonderd waard (4 H), de 7 zeven tienden (0,7).", ""),
    ("", ""),
    ("AFRONDEN", "accent"),
    ("  Kijk naar het cijfer rechts: 0-4 naar beneden, 5-9 naar boven.", ""),
    ("  3 467 op honderdtallen: rechts van de 4 staat een 6, dus 3 500.", ""),
    ("", ""),
    ("DEELBAAR DOOR …", "accent"),
    *((f"  {d:>3}: {r}", "") for d, r in REGELS.items()),
    ("  Priemgetal: precies 2 delers (1 en zichzelf): 2, 3, 5, 7, 11, 13, 17 …", ""),
    ("  ggd = grootste gemene deler, kgv = kleinste gemeen veelvoud.", ""),
    ("", ""),
    ("GETALLENLIJN", "accent"),
    ("  Hoeveel is één streepje waard? Plus = naar rechts, min = naar links.", ""),
    ("  Tussen twee streepjes? Zoom in met +: 10 kleinere streepjes.", ""),
    ("  Onder nul: −5 is kouder (kleiner) dan −2. Hoe verder links, hoe kleiner.", ""),
    ("", ""),
    ("VERGELIJKEN EN ORDENEN (bij de getallenlijn)", "accent"),
    ("  < kleiner dan · > groter dan · = gelijk aan", "bold"),
    ("  ≤ kleiner dan of gelijk aan (typ <=) · ≥ groter dan of gelijk aan (typ >=)", ""),
    ("  Eerst het aantal cijfers voor de komma, dan cijfer per cijfer van links.", ""),
    ("  Kommagetallen: maak ze even lang. 0,5 = 0,50 en dat is meer dan 0,45.", ""),
    ("  Negatief: hoe verder links op de getallenlijn, hoe kleiner: −5 < −2 < 0.", ""),
    ("  Ordenen: zoek eerst het kleinste, dan het kleinste van wat overblijft …", ""),
]

PLAATSWAARDE = Plaatswaarde()
AFRONDEN = Afronden()
DEELBAARHEID = Deelbaarheid()
GETALLENLIJN = GetallenlijnOnderwerp()
ALLE = [PLAATSWAARDE, AFRONDEN, DEELBAARHEID, GETALLENLIJN]
