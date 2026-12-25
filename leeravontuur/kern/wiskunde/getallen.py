"""Getallen: plaatswaarde, afronden, deelbaarheid (en delers, veelvouden, priemgetallen, ggd, kgv) en de
getallenlijn (aflezen, aanduiden met inzoomen, sprongen, thermometer met negatieve getallen).
"""

import math
from decimal import ROUND_HALF_UP, Decimal

from fractions import Fraction

from ..getal import fmt, fmt_breuk, fmt_groot
from ..getalwoorden import ROMEINS, in_woorden, romeins
from ..modellen import PLAATSWAARDEN, Getallenlijn, Ordenlijst, meerkeuze, orden_tekst
from ..onderwerp import Onderwerp, Vraag, teken_klopt
from . import figuurpatronen, relaties
from .les_regels import MetRegels

D = Decimal

PLAATSEN = PLAATSWAARDEN  # (macht van 10, naam, afkorting): één lijst, in kern/modellen.py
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


class _Getallen(MetRegels, Onderwerp):
    def spiekbrief(self):
        return SPIEKBRIEF


# ---- plaatswaarde ----------------------------------------------------------------------

LEES_SOORTEN = ("schrijven", "lezen", "herstructureren", "miljoen", "romeins")
RELATIE_SOORTEN = ("relatie", "spin", "stap")
LEES_TIPS = {
    "schrijven": "Schrijf eerst de miljoenen, dan de duizendtallen, dan de rest. Een lege plaats krijgt een 0.",
    "lezen": "Lees het getal per groepje van drie cijfers: eerst de duizenden, dan de rest.",
    "herstructureren": "10 eenheden = 1 tiental, 10 tientallen = 1 honderdtal: schuif door naar links.",
    "miljoen": "1 miljoen = 1 000 000 (6 nullen), 1 miljard = 1 000 000 000 (9 nullen).",
    "romeins": "I = 1, V = 5, X = 10, L = 50, C = 100, D = 500, M = 1000. Een kleiner teken vóór een groter: aftrekken.",
}


RELATIE_LES = {"relatie": ("Keer, meer en minder", "7 500 is … keer 2 500"), "stap": ("Een stap meer of minder", "8 T minder dan 410")}
RELATIE_STEUN = {"relatie": "Is het getal dat je zoekt groter of kleiner? Reken je met keer, of met meer en minder?",
                 "spin": "Elke regel moet het getal in het midden geven. Is het lege getal dan groter of kleiner?",
                 "stap": "Hoeveel is 1 H, 1 T of 1 D? Is het getal dat je zoekt groter of kleiner?"}


def _met_nullen(rng, cijfers):
    """Een natuurlijk getal met `cijfers` cijfers en liefst nullen ertussen (daar zit de denkfout: 4 070)."""
    tekst = str(rng.randint(1, 9)) + "".join(str(rng.randint(1, 9)) if rng.random() < 0.45 else "0"
                                           for _ in range(cijfers - 1))
    return int(tekst)


def _buren_van(n):
    """Getallen die erop lijken (een 0 meer of minder, een cijfer verschoven): de foute keuzes bij "lezen"."""
    tekst, uit = str(n), set()
    uit.add(n * 10)
    if n % 10 == 0:
        uit.add(n // 10)
    for i in range(1, len(tekst)):
        if tekst[i] == "0" and tekst[i - 1] != "0":
            uit.add(int(tekst[:i - 1] + "0" + tekst[i - 1] + tekst[i + 1:]))  # het cijfer een plaats naar rechts
        if tekst[i] != "0" and tekst[i - 1] == "0":
            uit.add(int(tekst[:i - 1] + tekst[i] + "0" + tekst[i + 1:]))
    if "0" in tekst[1:]:
        uit.add(int(tekst.replace("0", "", 1)))
    uit.discard(n)
    return sorted(uit)


def _woordvorm(tekst):
    """Een getal in woorden zonder spaties en koppeltekens (die zijn vergevingsgezind: "twee duizend" telt)."""
    return "".join(c for c in (tekst or "").lower() if c.isalnum()).replace("één", "een").replace("ë", "e")


def lees_getalwoord(tekst, juist):
    """Leest een getal in woorden: de juiste schrijfwijze als het (op spaties en koppeltekens na) klopt, anders de
    getypte tekst (voor de diagnose). None als er niets staat."""
    t = " ".join((tekst or "").lower().split())
    if not t:
        return None
    return juist if _woordvorm(t) == _woordvorm(juist) else t


def _aaneen(delen):
    """Wat er staat als je de stukken gewoon achter elkaar schrijft (4 H + 13 T + 5 E → 4135): de denkfout."""
    per_plaats = dict(delen)
    return D("".join(str(per_plaats.get(k, 0)) for k in range(max(per_plaats), -1, -1)))


class Plaatswaarde(_Getallen):
    id = "wiskunde.getallen.plaatswaarde"
    naam = "Plaatswaarde"
    spiek_kop = "PLAATSWAARDE"
    omschrijving = "elk cijfer, lezen en schrijven, miljoen"
    les = {("cijfer", "waarde"): ("Plaats en waarde", "de 4 in 8 043"),
           ("samenstellen", "herstructureren"): ("Een getal samenstellen", "4 H + 13 T + 5 E"),
           ("schrijven", "lezen"): ("Getallen in woorden", "4 070 = vierduizend zeventig"),
           "miljoen": ("Miljoen en miljard", "2,5 miljoen"), "romeins": ("Romeinse cijfers", "XIV = 14"), **RELATIE_LES}
    steun = {"cijfer": "Welke plaats vraagt men? Tel vanaf de eenheden.",
             "waarde": "Op welke plaats staat dat cijfer? Hoeveel is 1 op die plaats waard?",
             "samenstellen": "Staan ze op volgorde? Ontbreekt er een plaats?",
             "herstructureren": "Hoeveel is elk stuk waard? Tel ze dan samen.",
             "schrijven": "Welke stukken hoor je: miljoen, duizend, de rest? Hoeveel cijfers komen er na de duizend?",
             "lezen": "Verdeel het getal in groepjes van 3 cijfers. Welke 0 zeg je niet?",
             "miljoen": "Hoeveel nullen heeft een miljoen? En een miljard?",
             "romeins": "Staat er een kleiner teken vóór een groter? Wat doe je dan?", **RELATIE_STEUN}
    denkfouten = {"cijfer_ipv_waarde": "het cijfer gegeven in plaats van zijn waarde",
                  "verkeerde_plaats": "een plaats ernaast gekeken",
                  "nul_vergeten": "een 0 vergeten op een lege plaats",
                  "herstructureren_overdracht": "bij herstructureren de 10 niet doorgeschoven",
                  "getalwoord_cijfers": "een getal in woorden gevraagd, in cijfers geschreven",
                  **relaties.DENKFOUTEN}
    vast = ("soort",)

    def kop_op_spiekbrief(self, v):
        return relaties.kop(v) or self.spiek_kop

    def les_parameters(self, p, soort):
        return {**p, "max_cijfers": min(p["max_cijfers"], 6), "decimalen": min(p["decimalen"], 2)}

    def maak_met(self, p, rng, data=None):
        soort = data["soort"] if data and data.get("soort") in p["soorten"] else rng.choice(p["soorten"])
        if soort in LEES_SOORTEN:
            return self.maak_lezen(soort, p, rng)
        if soort in RELATIE_SOORTEN:  # W8 (0.53): getallenrelaties, zoals het werkblad "Structuur van 2500 …"
            tekst, antwoord, invoer, model, d = relaties.maak(rng, p, soort)
            d.update(soort=soort, onderwerp=soort)
            if soort == "spin":
                d["klad"] = "nee"
            sleutel = f"{self.id}:{soort}:{d['vorm']}:{tekst}"
            extra = {"invoer": invoer} if invoer else {"verwacht_tekst": fmt_groot(antwoord)}
            return Vraag(self.id, sleutel, tekst, antwoord, model=model, data=d, **extra)
        cijfers = rng.randint(max(2, p["max_cijfers"] - 2), p["max_cijfers"])
        dec = rng.randint(0, p["decimalen"])
        g = _getal(rng, cijfers, dec)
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
        if len(tekst) > 86:  # zo past de vraag op 2 regels (heel lange getallen met kommagetal: een ander getal)
            return self.maak_met(p, rng, {"soort": soort})
        d["delen"] = delen
        return Vraag(self.id, f"{self.id}:samenstellen:{fmt(g)}", f"Schrijf als getal: {tekst} =", g, data=d)

    def uitleg(self, v):
        d = v.data
        if d["soort"] in LEES_SOORTEN:
            return self.uitleg_lezen(v)
        if d["soort"] in RELATIE_SOORTEN:
            return relaties.uitleg(v)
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
        if v.data["soort"] in LEES_SOORTEN:
            return LEES_TIPS[v.data["soort"]]
        if v.data["soort"] in RELATIE_SOORTEN:
            return relaties.tip(v)
        return "Tel vanaf de komma (of vanaf rechts): E, T, H, D, TD … en na de komma t, h, d."

    def diagnose(self, v, getal):
        if getal is None or getal == v.antwoord:
            return None
        d = v.data
        if d["soort"] in LEES_SOORTEN:
            return self.diagnose_lezen(v, getal)
        if d["soort"] in RELATIE_SOORTEN:
            return relaties.diagnose(v, getal)
        g, k = D(d["getal"]), d["k"]
        if d["soort"] == "waarde" and getal == _cijfer_op(g, k):
            return "cijfer_ipv_waarde", "Je gaf het cijfer. Gevraagd is wat het waard is: denk aan zijn plaats."
        if d["soort"] == "cijfer" and getal in (_cijfer_op(g, k + 1), _cijfer_op(g, k - 1)):
            return "verkeerde_plaats", "Dat cijfer staat één plaats ernaast. Tel de plaatsen nog eens."
        return None

    def maak_lezen(self, soort, p, rng):
        d = {"soort": soort, "onderwerp": soort}
        if soort == "schrijven":  # woorden → cijfers
            for _ in range(50):
                n = _met_nullen(rng, rng.randint(3, min(7, p["max_cijfers"])))
                if len(in_woorden(n)) <= 70:
                    break
            d["getal"] = n
            return Vraag(self.id, f"{self.id}:schrijven:{n}", f"Schrijf in cijfers: {in_woorden(n)}", D(n), data=d)
        if soort == "lezen" and p.get("lezen_typen"):  # W8 (0.53): op Moeilijk het getal in woorden typen (B7)
            for _ in range(50):
                n = _met_nullen(rng, rng.randint(3, min(6, p["max_cijfers"])))
                if len(in_woorden(n)) <= 44:
                    break
            d.update(getal=n, typen=True)
            return Vraag(self.id, f"{self.id}:lezen:{n}", f"Schrijf in woorden: {fmt_groot(D(n))}", in_woorden(n),
                         data=d, invoer="getalwoord")
        if soort == "lezen":  # cijfers → woorden: kiezen
            for _ in range(50):
                n = _met_nullen(rng, rng.randint(3, min(5, p["max_cijfers"])))
                buren = [b for b in _buren_van(n) if len(in_woorden(b)) <= 44]
                if len(buren) >= 3 and len(in_woorden(n)) <= 44:
                    break
            d["getal"] = n
            opties = [in_woorden(n)] + [in_woorden(b) for b in rng.sample(buren, 3)]
            return Vraag(self.id, f"{self.id}:lezen:{n}", f"Hoe lees je {fmt_groot(D(n))}?", data=d,
                         invoer="meerkeuze", **meerkeuze(opties, in_woorden(n), rng))
        if soort == "herstructureren":  # 4 H + 13 T + 5 E
            for _ in range(50):
                n = rng.randint(100, 10 ** min(4, p["max_cijfers"]) - 1)
                cijfers = [int(c) for c in str(n)]  # van links (hoogste plaats) naar rechts
                plekken = [i for i in range(len(cijfers) - 1) if cijfers[i] > 0]
                if not plekken:
                    continue
                i = rng.choice(plekken)
                cijfers[i] -= 1
                cijfers[i + 1] += 10
                hoogste = len(cijfers) - 1
                delen = [(hoogste - j, c) for j, c in enumerate(cijfers) if c]
                if _aaneen(delen) != n:  # 10 H + 2 T + 6 E: achter elkaar geschreven al juist, dan leert het niets
                    break
            d.update(getal=n, delen=delen)
            tekst = " + ".join(f"{c} {AFK[k]}" for k, c in delen)
            return Vraag(self.id, f"{self.id}:herstructureren:{tekst}", f"Schrijf als getal: {tekst} =", D(n),
                         data=d)
        if soort == "miljoen":
            woord, macht = ("miljard", 9) if p["max_cijfers"] >= 10 and rng.random() < 0.4 else ("miljoen", 6)
            x = D(rng.choice([rng.randint(2, 99) * 10 + 5, rng.randint(11, 99) * 10, rng.randint(101, 999)])) / 100
            x = x.normalize()
            getal = (x * D(10) ** macht).quantize(D(1))
            d.update(x=str(x), woord=woord, macht=macht)
            if rng.random() < 0.5:
                return Vraag(self.id, f"{self.id}:miljoen:{fmt(x)}{woord}", f"{fmt(x)} {woord} = … (in cijfers)",
                             getal, data=d)
            return Vraag(self.id, f"{self.id}:miljoen:{fmt(getal)}", f"{fmt_groot(getal)} = … {woord}", x,
                         eenheid=woord, data=dict(d, terug=True))
        n = rng.randint(1, 100) if rng.random() < 0.7 else rng.randint(1900, 2030)  # romeins
        d["getal"] = n
        return Vraag(self.id, f"{self.id}:romeins:{n}", f"Hoeveel is {romeins(n)}?", D(n), data=d)

    def uitleg_lezen(self, v):
        d = v.data
        s = d["soort"]
        if s in ("schrijven", "lezen"):
            n = d["getal"]
            return [f"{fmt_groot(D(n))} = {in_woorden(n)}",
                    "Lees per groepje van drie cijfers; een lege plaats is een 0 (die zeg je niet)."]
        if s == "herstructureren":
            return [" + ".join(f"{c} {AFK[k]} = {fmt_groot(D(c) * D(10) ** k)}" for k, c in d["delen"]),
                    f"Samen: {fmt_groot(v.antwoord)}. Meer dan 9 op een plaats? Schuif 10 door naar links."]
        if s == "miljoen":
            x, macht = D(d["x"]), d["macht"]
            return [f"1 {d['woord']} = {fmt_groot(D(10) ** macht)}",
                    f"{fmt(x)} {d['woord']} = {fmt(x)} × {fmt_groot(D(10) ** macht)} = {fmt_groot(x * D(10) ** macht)}"]
        n = d["getal"]
        delen = []
        rest = n
        for waarde, teken in ROMEINS:
            while rest >= waarde:
                delen.append(f"{teken} = {waarde}")
                rest -= waarde
        return [f"{romeins(n)}: " + ", ".join(delen), f"Samen: {n}."]

    def lees_vraag(self, v, tekst):
        if v.invoer == "getalwoord":
            return lees_getalwoord(tekst, v.antwoord)
        return super().lees_vraag(v, tekst)

    def diagnose_lezen(self, v, getal):
        d = v.data
        if d.get("typen") and isinstance(getal, str):
            if any(c.isdigit() for c in getal):
                return "getalwoord_cijfers", "Schrijf het getal in woorden, met letters."
            buur = next((b for b in _buren_van(d["getal"]) if _woordvorm(in_woorden(b)) == _woordvorm(getal)), None)
            if buur is not None:
                return "nul_vergeten", (f"Dat is {fmt_groot(D(buur))}. Tel de plaatsen: een 0 zeg je niet, maar hij "
                                        "telt.")
            return None
        if d["soort"] in ("schrijven", "herstructureren") and isinstance(getal, Decimal):
            juist, kind = str(int(v.antwoord)), str(int(getal)) if getal == getal.to_integral_value() else ""
            if d["soort"] == "schrijven" and kind and len(kind) < len(juist) and juist.replace("0", "") == kind.replace("0", ""):
                return "nul_vergeten", "Je vergat een 0. Een plaats zonder cijfer krijgt een 0: tel de plaatsen."
            if d["soort"] == "herstructureren" and getal == _aaneen(d["delen"]):  # 4 H + 13 T + 5 E → 4135
                return ("herstructureren_overdracht", "Meer dan 9 op een plaats past niet: 13 T = 1 H en 3 T. "
                            "Schuif de 10 door naar links.")
        if d["soort"] == "lezen":
            gekozen = next((n for n in [d["getal"], *_buren_van(d["getal"])] if in_woorden(n) == getal), None)
            if gekozen is not None and len(str(gekozen)) != len(str(d["getal"])):
                return "nul_vergeten", "Tel de cijfers: hoeveel plaatsen heeft het getal? Een 0 zeg je niet, maar hij telt."
        return None


# ---- afronden ------------------------------------------------------------------------------

class Afronden(_Getallen):
    id = "wiskunde.getallen.afronden"
    naam = "Afronden"
    spiek_kop = "AFRONDEN"
    omschrijving = "op tientallen, honderdtallen … en tienden"
    denkfouten = {"afgekapt": "afgekapt in plaats van afgerond", "verkeerde_plaats_afronden": "op de verkeerde plaats afgerond"}
    vast = ("k",)
    les = {"afronden": ("Afronden", "5 876 ≈ 5 900")}
    steun = {"afronden": "Welk cijfer staat net rechts van de plaats waarop je afrondt? Is het 5 of meer?"}

    def les_soort(self, v):
        return "afronden"

    def les_soorten(self, p):
        return ("afronden",)

    def maak_met(self, p, rng, data=None):
        k = data["k"] if data and "k" in data else rng.choice(p["plaatsen"])
        cijfers = max(k + 2, rng.randint(2, p["max_cijfers"])) if k >= 0 else rng.randint(1, 3)
        dec = max(0, -k + 1) if k <= 0 else rng.randint(0, p["decimalen"])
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
    les = {"deelbaar": ("Deelbaar door …", "517 door 3"), "rest": ("De rest met het kenmerk", "717 : 9"), "delers": ("Alle delers zoeken", "delers van 24"),
           "priem": ("Priemgetallen", "17"), "ggd": ("Grootste gemene deler", "van 24 en 18"), "kgv": ("Kleinste gemeen veelvoud", "van 4 en 6")}
    steun = {"deelbaar": "Kijk je bij deze deler naar de laatste cijfers, of naar de som van de cijfers?",
             "rest": "Welk stuk van het getal telt bij deze deler? Welke rest geeft dat stuk?",
             "delers": "Zoek per 2: welke 2 getallen geven samen dit getal? Begin bij 1.",
             "priem": "Past er een getal in tussen 1 en het getal zelf? Probeer 2, 3, 5 en 7.",
             "ggd": "Welke delers hebben ze samen? Welke is de grootste?",
             "kgv": "Neem de tafel van het grootste getal. Welk getal zit ook in de andere tafel?"}
    denkfouten = {"kenmerk": "het kenmerk van deelbaarheid verkeerd toegepast"}
    vast = ("soort", "deler")

    def les_vorm(self, v):
        return v.data.get("deler")

    def regels_bij(self, v):
        s = v.data["soort"]
        if s in ("deelbaar", "rest"):
            return (f"{v.data['deler']}:",)
        return {"priem": ("Priemgetal",), "ggd": ("ggd",), "kgv": ("ggd",)}.get(s, ())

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
        if soort == "rest":  # de rest met het kenmerk (vanaf het 4de): 4 735 : 9 → 4 + 7 + 3 + 5 = 19 → rest 1
            deler = data["deler"] if data and data.get("deler") in REST_KENMERK else \
                rng.choice([x for x in p["delers"] if x in REST_KENMERK])
            n = rng.randint(max(p["max"] // 20, 11), p["max"])
            d.update(deler=deler, n=n, onderwerp=f"rest bij {deler}")
            return Vraag(self.id, f"{self.id}:rest:{deler}:{n}", f"Wat is de rest als je {fmt_groot(D(n))} deelt door "
                         f"{deler}? Gebruik het kenmerk.", D(n % deler), data=d)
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
            slot = f"rest {n % deler}, dus nee" if n % deler else "zonder rest, dus ja"
            regels.append(f"{fmt_groot(D(n))} : {deler} = {fmt_groot(D(n // deler))} {slot}.")
            return regels
        if s == "rest":
            return _uitleg_rest(d["n"], d["deler"])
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
        if v.data["soort"] == "rest":
            return REST_KENMERK[v.data["deler"]] + "."
        return {"priem": "Een priemgetal heeft precies 2 delers: 1 en zichzelf.",
                "delers": "Zoek de delers in paren: 1 × 24, 2 × 12, 3 × 8 …",
                "ggd": "Schrijf de delers van allebei op en zoek de grootste die ze samen hebben.",
                "kgv": "Schrijf de veelvouden van allebei op en zoek het kleinste dat ze samen hebben."}[v.data["soort"]]

    def diagnose(self, v, getal):
        if getal is None or getal == v.antwoord or v.data["soort"] not in ("deelbaar", "rest"):
            return None
        if v.data["soort"] == "rest":
            return "kenmerk", f"Gebruik het kenmerk: {REST_KENMERK[v.data['deler']].lower()}."
        return "kenmerk", f"Gebruik het kenmerk: {REGELS[v.data['deler']]}."

    def onderwerp_van_sleutel(self, sleutel):
        delen = sleutel.split(":")
        if len(delen) < 3 or delen[0] != self.id:
            return None
        if delen[1] == "rest":
            return f"rest bij {delen[2]}"
        return f"deelbaar door {delen[2]}" if delen[1] == "deelbaar" else delen[1]


REST_KENMERK = {2: "Kijk naar het laatste cijfer", 5: "Kijk naar het laatste cijfer",
                10: "De rest is het laatste cijfer", 4: "Kijk naar de laatste twee cijfers",
                25: "Kijk naar de laatste twee cijfers", 100: "De rest is het getal van de laatste twee cijfers",
                3: "Tel de cijfers op en kijk naar de rest van die som", 9: "Tel de cijfers op en kijk naar de rest van die som"}


def _uitleg_rest(n, deler):
    r = n % deler
    if deler in (3, 9):
        som = sum(int(c) for c in str(n))
        return [f"Tel de cijfers op: {' + '.join(str(n))} = {som}.",
                f"{som} : {deler} geeft rest {som % deler}: dat is ook de rest van {fmt_groot(D(n))} : {deler}."]
    if deler in (2, 5, 10):
        laatste = n % 10
        return [f"Alleen het laatste cijfer telt: {laatste}.", f"{laatste} : {deler} geeft rest {r}."]
    laatste = n % 100
    return [f"Alleen de laatste twee cijfers tellen: {laatste}.", f"{laatste} : {deler} geeft rest {r}."]


# ---- vergelijken en ordenen: soorten van de getallenlijn (0.46, met de bouwstenen B1 meerkeuze, B2 ordenlijst en B3
# ≤ ≥; de ontwikkelaar: wat bij een bestaand onderwerp past, komt erbij als soort vraag) -----------------------------------------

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


# breuk, procent en kommagetal door elkaar (0.49, vanaf het 5de): nette breuken met een kort kommagetal
DOOR_ELKAAR = sorted({Fraction(t, n) for n in (2, 4, 5, 8, 10, 20, 25) for t in range(1, 2 * n)
                      if Fraction(t, n) < Fraction(3, 2)})
VORMEN = ("breuk", "procent", "komma")


def in_vorm(f, vorm):
    """Een nette breuk als breuk (3/8), procent (37,5 %) of kommagetal (0,375)."""
    w = D(f.numerator) / D(f.denominator)
    return fmt_breuk(f) if vorm == "breuk" else f"{fmt(w * 100)} %" if vorm == "procent" else fmt(w)


def _door_elkaar(rng, k, gelijk=False):
    """k verschillende waarden (of 2 gelijke, in een andere vorm), elk in een vorm; minstens twee vormen."""
    for _ in range(100):
        waarden = rng.sample(DOOR_ELKAAR, k) if not gelijk else [rng.choice(DOOR_ELKAAR)] * 2
        vormen = [rng.choice(VORMEN if f < 1 and f.denominator in (2, 4, 5, 8, 10) else VORMEN[1:]) for f in waarden]
        teksten = [in_vorm(f, vm) for f, vm in zip(waarden, vormen)]
        if len(set(vormen)) >= 2 and len(set(teksten)) == k and all(len(t) <= 7 for t in teksten):
            return [D(f.numerator) / D(f.denominator) for f in waarden], teksten
    return [D(1) / 2, D(3) / 4][:k], ["1/2", "0,75"][:k]


TEL_SOORTEN = ("rij", "voor_na", "afstand", "patroon", "figuur")  # tellen met sprongen, net voor of na, afstand,
# patronen; figuurpatronen op het rasterveld (0.54, figuurpatronen.py)
PATRONEN = ("maal", "groei", "afwissel")  # × 2 (of 3), een sprong die telkens groter wordt, om beurten + en −


class _TelSoorten:
    """Tellen op de getallenlijn (C1, 0.47): een getallenrij (wat komt erna, wat ontbreekt?), net voor of net na een
    getal (ook in tienden), en de afstand tussen twee getallen (ook over nul)."""

    def maak_tellen(self, soort, p, rng):
        d = {"soort": soort, "onderwerp": soort}
        if soort == "figuur":
            return figuurpatronen.maak(self.id, p, rng, d)
        if soort == "rij":
            stappen = [2, 5, 10, 25, 50, 100] + ([D("0.1"), 250, 500] if p["decimalen"] else []) + \
                ([D("0.25"), D("0.01"), 1000] if p["decimalen"] >= 2 else [])
            stap = D(rng.choice(stappen))
            terug = rng.random() < 0.35
            onder_nul = p["negatief"] and terug and stap >= 1 and rng.random() < 0.6
            if onder_nul:
                begin = stap * rng.randint(1, 3)
            else:
                begin = stap * rng.randint(4 if terug else 0, max(5, min(int(p["max"] / stap) // 2, 200)))
            rij = [begin + (-stap if terug else stap) * i for i in range(5)]
            gat = 4 if rng.random() < 0.6 else rng.randint(1, 3)
            d.update(rij=[str(x) for x in rij], gat=gat, stap=str(stap), terug=terug)
            tekst = " · ".join("…" if i == gat else fmt_groot(x) for i, x in enumerate(rij))
            vraag = "Wat komt erna?" if gat == 4 else "Welk getal ontbreekt?"
            return Vraag(self.id, f"{self.id}:rij:{fmt(rij[0])}:{fmt(stap)}:{gat}", f"{vraag}  {tekst}",
                         rij[gat].normalize(), data=d)
        if soort == "patroon":
            vorm = rng.choice(PATRONEN)
            if vorm == "maal":
                f = rng.choice([2, 2, 3] + ([10] if p["max"] >= 100000 else []))
                b = rng.randint(1, 6 if f < 10 else 9)
                rij = [b * f ** i for i in range(5)]
                d.update(f=f)
            elif vorm == "groei":
                s, b = rng.randint(1, 3), rng.randint(1, 20)
                rij = [b + s * i * (i + 1) // 2 for i in range(5)]  # + s, + 2s, + 3s, + 4s
                d.update(s=s)
            else:
                plus, min_ = rng.randint(3, 10), rng.randint(1, 5)
                min_ = min(min_, plus - 1)
                b = rng.randint(0, 30)
                rij = [b]
                for i in range(4):
                    rij.append(rij[-1] + (plus if i % 2 == 0 else -min_))
                d.update(plus=plus, min=min_)
            gat = 4 if rng.random() < 0.7 else rng.randint(1, 3)
            d.update(vorm=vorm, rij=[str(x) for x in rij], gat=gat)
            tekst = " · ".join("…" if i == gat else fmt_groot(D(x)) for i, x in enumerate(rij))
            vraag = "Wat komt erna?" if gat == 4 else "Welk getal ontbreekt?"
            return Vraag(self.id, f"{self.id}:patroon:{vorm}:{':'.join(map(str, rij[:3]))}:{gat}", f"{vraag}  {tekst}",
                         D(rij[gat]), data=d)
        if soort == "voor_na":
            na = rng.random() < 0.5
            if p["decimalen"] and rng.random() < 0.4:  # tellen in tienden: net na 2,9 is 3, net vóór 4 is 3,9
                stap, wat = D("0.1"), "in tienden"
                g = D(rng.randint(0, 9)) + D("0.9") if na else D(rng.randint(1, 9))
            else:
                stap, wat = D(1), ""
                ronde = [m * k for m in (10, 100, 1000, 10000) for k in range(1, 10) if m * k <= p["max"]]
                g = D(rng.choice(ronde))
                if na and rng.random() < 0.4:
                    g -= 1  # net na 999 is 1 000
            antwoord = (g + stap if na else g - stap).normalize()
            d.update(g=str(g), na=na, stap=str(stap))
            tekst = f"Welk getal komt net {'na' if na else 'vóór'} {fmt_groot(g)}" + (f" ({wat})?" if wat else "?")
            return Vraag(self.id, f"{self.id}:voor_na:{fmt(g)}:{'na' if na else 'voor'}:{fmt(stap)}", tekst, antwoord,
                         data=d)
        grens = rng.choice([8, 12])  # afstand, met een getallenlijn erbij (hoogstens 31 streepjes: past op het scherm)
        a = rng.randint(-grens + 1, -1)
        b = rng.randint(1, grens - 1) if rng.random() < 0.7 else rng.randint(-grens + 1, grens - 1)
        if a == b:
            b = a + rng.randint(2, 6)
        a, b = sorted((a, b))
        d.update(a=a, b=b)
        van, tot = (a - 2) // 5 * 5, -(-(b + 2) // 5) * 5
        lijn = Getallenlijn(D(van), D(tot), D(1), label_elke=5, markeringen={D(a): "A", D(b): "B"})
        return Vraag(self.id, f"{self.id}:afstand:{a}:{b}", f"Hoe ver liggen A ({fmt(D(a))}) en B ({fmt(D(b))}) uit "
                     "elkaar?", D(b - a), data=d, model=lijn)

    def uitleg_tellen(self, v):
        d = v.data
        if d["soort"] == "figuur":
            return figuurpatronen.uitleg(v)
        if d["soort"] == "patroon":
            rij = " · ".join(fmt_groot(D(x)) for x in d["rij"])
            if d["vorm"] == "maal":
                return [f"Elke keer × {d['f']}: het verschil blijft niet gelijk.", rij]
            if d["vorm"] == "groei":
                s = d["s"]
                return [f"De sprong wordt telkens groter: + {s}, + {2 * s}, + {3 * s}, + {4 * s}.", rij]
            return [f"Om beurten + {d['plus']} en − {d['min']}.", rij]
        if d["soort"] == "rij":
            stap = D(d["stap"])
            return [f"Elke keer {'−' if d['terug'] else '+'} {fmt(stap)}.",
                    " · ".join(fmt_groot(D(x)) for x in d["rij"])]
        if d["soort"] == "voor_na":
            g, stap = D(d["g"]), D(d["stap"])
            return [f"{fmt_groot(g)} {'+' if d['na'] else '−'} {fmt(stap)} = {fmt_groot(v.antwoord)}",
                    "Net na = 1 stap verder; net vóór = 1 stap terug."]
        a, b = d["a"], d["b"]
        if a < 0 < b:
            return [f"Van {fmt(D(a))} tot 0 is {-a}, van 0 tot {b} is {b}.", f"Samen: {-a} + {b} = {b - a}."]
        return [f"Tel de sprongen van {fmt(D(a))} tot {fmt(D(b))}: {b - a}."]

    def tip_tellen(self, v):
        s = v.data["soort"]
        if s == "figuur":
            return figuurpatronen.tip(v)
        if s == "rij":
            return "Hoeveel komt er telkens bij (of gaat er af)? Kijk naar twee getallen naast elkaar."
        if s == "patroon":
            return "Kijk naar het verschil tussen twee buren. Blijft het niet gelijk? Misschien is het telkens ×, of " \
                   "groeit de sprong."
        if s == "voor_na":
            return "Net na: één stap verder tellen. Net vóór: één stap terug. Let op bij de 9 (en de 0)."
        return "Tel van het ene getal tot 0, en van 0 tot het andere getal."

    def diagnose_tellen(self, v, getal):
        d = v.data
        if d["soort"] == "figuur":
            return figuurpatronen.diagnose(v, getal)
        if getal is None or getal == v.antwoord:
            return None
        if d["soort"] == "afstand" and d["a"] < 0 < d["b"] and getal == d["b"] + d["a"]:
            return "afstand_over_nul", "Over nul tel je beide stukken samen: van A tot 0 en van 0 tot B."
        if d["soort"] == "patroon" and d["vorm"] in ("maal", "groei") and d["gat"] == 4:
            rij = [D(x) for x in d["rij"]]
            if getal == rij[3] + (rij[3] - rij[2]):
                return "patroon_vaste_sprong", "De sprong blijft hier niet gelijk: kijk hoe hij verandert."
        if d["soort"] == "rij":
            stap = D(d["stap"])
            if getal == v.antwoord + 2 * stap * (1 if d["terug"] else -1) or \
                    (d["gat"] == 4 and getal == D(d["rij"][3]) + (stap if d["terug"] else -stap)):
                return "rij_verkeerde_kant", "Kijk of de rij groter of kleiner wordt."
        return None


class _VergelijkSoorten:
    """De vergelijk-soorten voor de getallenlijn (mengklasse)."""

    denkfouten = {"langer_is_groter": "een kommagetal met meer cijfers na de komma groter gevonden",
                  "negatief_omgekeerd": "bij negatieve getallen groter en kleiner omgewisseld",
                  "omgekeerd_geordend": "van groot naar klein gezet in plaats van klein naar groot (of omgekeerd)",
                  "vormen_gelijk": "breuk, procent en kommagetal gelijk gevonden terwijl ze verschillen"}

    def maak_vergelijk(self, soort, p, rng):
        """Een vraag van een vergelijk-soort (VERGELIJK_SOORTEN). ≤ en ≥ mogen waar "klopt" in de leerlijn staat; vanaf
        de negatieve getallen (5de) ook 5 getallen ordenen en van groot naar klein."""
        met_gelijk = "klopt" in p["soorten"]
        if soort in ("vergelijk", "grootste", "orden") and p.get("door_elkaar") and rng.random() < p["door_elkaar"]:
            return self._vergelijk_door_elkaar(soort, met_gelijk, rng)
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

    def _vergelijk_door_elkaar(self, soort, met_gelijk, rng):
        """Breuk, procent en kommagetal door elkaar: welk teken, het grootste (kleinste), of ordenen."""
        if soort == "vergelijk":
            (a, b), (ta, tb) = _door_elkaar(rng, 2, gelijk=rng.random() < 0.25)
            d = {"soort": soort, "a": str(a), "b": str(b), "met_gelijk": met_gelijk, "onderwerp": "door_elkaar",
                 "vormen": [ta, tb]}
            return Vraag(self.id, f"{self.id}:{soort}:{ta}:{tb}", f"{ta}  …  {tb}", _teken(a, b), data=d,
                         invoer="vergelijk")
        waarden, teksten = _door_elkaar(rng, 4)
        paren = sorted(zip(waarden, teksten))
        d = {"soort": soort, "getallen": [str(w) for w in waarden], "vormen": teksten, "onderwerp": "door_elkaar"}
        if soort == "grootste":
            groot = rng.random() < 0.5
            d["groot"] = groot
            return Vraag(self.id, f"{self.id}:{soort}:{'/'.join(teksten)}",
                         f"Welk getal is het {'grootst' if groot else 'kleinst'}?", data=d, invoer="meerkeuze",
                         **meerkeuze(teksten, paren[-1 if groot else 0][1]))
        d["teken"] = "<"
        return Vraag(self.id, f"{self.id}:orden:{'/'.join(teksten)}", "Zet van klein naar groot.",
                     orden_tekst([t for _, t in paren], "<"), data=d, invoer="orden", model=Ordenlijst(teksten, "<"))

    def _uitleg_door_elkaar(self, v):
        waarden, teksten = [D(g) for g in (v.data.get("getallen") or [v.data["a"], v.data["b"]])], v.data["vormen"]
        omzet = [f"{t} = {fmt(w)}" for w, t in zip(waarden, teksten) if t != fmt(w)]
        regels = ["Maak er overal kommagetallen van: " + ", ".join(omzet) + "."]
        if v.data["soort"] == "vergelijk":
            a, b = waarden
            regels.append(f"{fmt(a)} {_teken(a, b)} {fmt(b)}, dus {teksten[0]} {_teken(a, b)} {teksten[1]}.")
        return regels

    def nakijken(self, v, getal):
        if v.data.get("soort") == "vergelijk" and v.data.get("met_gelijk") and getal in ("≤", "≥"):
            return teken_klopt(D(v.data["a"]), D(v.data["b"]), getal)  # 3 ≤ 5 klopt ook
        return super().nakijken(v, getal)

    def tip_vergelijk(self, v):
        soort = v.data.get("soort")
        if "vormen" in v.data:
            return "Maak er eerst allemaal kommagetallen van: 1/4 = 0,25 en 40 % = 0,4."
        if soort == "orden":
            return "Zoek eerst het kleinste getal (of het grootste). Kijk naar het aantal cijfers voor de komma."
        if soort == "klopt":
            return "≤ betekent: kleiner dan of gelijk aan. ≥ betekent: groter dan of gelijk aan."
        return "Vergelijk cijfer per cijfer, van links naar rechts. Kommagetallen: 0,5 = 0,50."

    def uitleg_vergelijk(self, v):
        soort = v.data.get("soort")
        if "vormen" in v.data:
            return self._uitleg_door_elkaar(v)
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
        if "vormen" in v.data:
            if soort == "vergelijk" and v.data["a"] != v.data["b"] and getal == "=":
                return "vormen_gelijk", "Ze zijn niet gelijk. Maak er allebei een kommagetal van."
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

VERGELIJK_KOP = "VERGELIJKEN EN ORDENEN (bij de getallenlijn)"


class GetallenlijnOnderwerp(_TelSoorten, _VergelijkSoorten, _Getallen):
    id = "wiskunde.getallen.getallenlijn"
    naam = "Getallenlijn"
    spiek_kop = "GETALLENLIJN"
    omschrijving = "aflezen, tellen, vergelijken, ordenen"
    denkfouten = {"streepje_ernaast": "één streepje ernaast", "niet_ingezoomd": "niet ver genoeg ingezoomd",
                  "sprong_verkeerde_kant": "de verkeerde kant op gesprongen",
                  "afstand_over_nul": "bij de afstand over nul de stukken afgetrokken in plaats van opgeteld",
                  "rij_verkeerde_kant": "een getallenrij de verkeerde kant op verdergezet",
                  "patroon_vaste_sprong": "een patroon (× 2, een groeiende sprong) verdergezet met een vaste sprong",
                  **figuurpatronen.DENKFOUTEN, **_VergelijkSoorten.denkfouten}
    vast = ("soort",)
    les = {"rij": ("Een getallenrij", "250, 500, 750 …"), "patroon": ("Een patroon", "3, 6, 12, 24 …"), "voor_na": ("Net voor en net na", "net na 999"),
           ("sprong", "temperatuur"): ("Springen, ook over 0", "−3 + 8"), "afstand": ("De afstand over 0", "van −3 tot 5"),
           ("vergelijk", "klopt"): ("Vergelijken", "0,5 > 0,45"), ("grootste", "orden"): ("Op volgorde zetten", "0,45 < 0,5 < 0,6")}
    steun = {"aflezen": "Hoeveel is één streepje waard?", "aanduiden": "Hoeveel is één streepje waard? Ligt het getal tussen 2 streepjes?",
             "sprong": "Ga je naar links of naar rechts? Kom je voorbij 0?", "temperatuur": "Wordt het warmer of kouder? Kom je voorbij 0?",
             "rij": "Hoeveel komt er telkens bij, of gaat er telkens af?", "patroon": "Is de sprong altijd even groot? Hoe verandert ze?",
             "figuur": "Wat komt er bij elke figuur bij?", "voor_na": "Tel je verder of terug? Hoe groot is één stap?",
             "afstand": "Hoe ver is het tot 0? En dan van 0 verder?",
             "vergelijk": "Zijn de getallen even lang? Staan ze in dezelfde vorm?", "klopt": "Welk getal is groter? Wat zegt het streepje onder het teken?",
             "grootste": "Welk getal heeft de meeste cijfers voor de komma? Zijn er mintekens?",
             "orden": "Welk getal komt eerst? En welk daarna?"}
    REGELS_BIJ = {"aflezen": ("Hoeveel is één", "Tussen twee"), "aanduiden": ("Hoeveel is één", "Tussen twee"),
                  "sprong": ("Hoeveel is één", "Onder nul"), "temperatuur": ("Onder nul",), "rij": ("Een getallenrij",),
                  "patroon": ("Een patroon",), "figuur": ("Een patroon",), "voor_na": ("Net na",), "afstand": ("Afstand over nul",)}

    def kop_op_spiekbrief(self, v):
        return VERGELIJK_KOP if v.data["soort"] in VERGELIJK_SOORTEN else self.spiek_kop

    def regels_bij(self, v):
        return self.REGELS_BIJ.get(v.data["soort"], ())

    def les_vraag(self, v):
        """Bij kiezen en ordenen horen de getallen bij de vraag."""
        getallen = v.data.get("vormen") or [fmt_groot(D(x)) for x in v.data.get("getallen", ())]
        return " ".join([super().les_vraag(v), " · ".join(getallen)]) if v.data["soort"] in ("grootste", "orden") else super().les_vraag(v)

    def maak_met(self, p, rng, data=None):
        soort = data["soort"] if data and data.get("soort") in p["soorten"] else rng.choice(p["soorten"])
        if soort in VERGELIJK_SOORTEN:
            return self.maak_vergelijk(soort, p, rng)
        if soort in TEL_SOORTEN:
            return self.maak_tellen(soort, p, rng)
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
        if s in TEL_SOORTEN:
            return self.uitleg_tellen(v)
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
        return ["Warmer = naar boven (naar rechts), kouder = naar beneden (naar links).",
                f"Van {fmt(D(nu))} °C {abs(vers)} graden {'omhoog' if vers > 0 else 'omlaag'}: {fmt(v.antwoord)} °C.",
                "Onder 0 wordt het getal na het minteken groter als het kouder wordt."]

    def tip(self, v):
        s = v.data["soort"]
        if s in VERGELIJK_SOORTEN:
            return self.tip_vergelijk(v)
        if s in TEL_SOORTEN:
            return self.tip_tellen(v)
        if s == "aanduiden":
            return "Beweeg de pijl met ← en →. Ligt het getal tussen twee streepjes? Zoom in met + (en terug met −)."
        if s == "aflezen":
            return "Kijk eerst hoeveel elk streepje waard is."
        return "Teken de sprong in gedachten op de getallenlijn: plus = naar rechts, min = naar links."

    def diagnose(self, v, getal):
        if v.data.get("soort") in VERGELIJK_SOORTEN:
            return self.diagnose_vergelijk(v, getal)
        if v.data.get("soort") in TEL_SOORTEN:
            return self.diagnose_tellen(v, getal)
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


SPIEKBRIEF = [
    ("PLAATSWAARDE", "accent"),
    ("  M  HD  TD  D  H  T  E , t  h  d", "bold"),
    ("  M = miljoenen, HD = honderdduizendtallen, TD = tienduizendtallen,", ""),
    ("  D = duizendtallen, H = honderdtallen, T = tientallen, E = eenheden,", ""),
    ("  t = tienden, h = honderdsten, d = duizendsten", ""),
    ("  Nog groter dan M: TM = tienmiljoenen.", ""),
    ("  In 3 405,7 is de 4 vierhonderd waard (4 H), de 7 zeven tienden (0,7).", ""),
    ("  Lezen per groepje van drie: 4 070 = vierduizend zeventig (de 0 zeg je niet).", ""),
    ("  Aaneen tot duizend, daarna een spatie: tweeduizend vierhonderd, drie miljoen.", ""),
    ("  Herstructureren: 13 T = 1 H + 3 T, dus 4 H + 13 T + 5 E = 535.", ""),
    ("  1 miljoen = 1 000 000 · 1 miljard = 1 000 000 000 · 2,5 miljoen = 2 500 000", ""),
    ("  Romeins: I 1 · V 5 · X 10 · L 50 · C 100 · D 500 · M 1000; IV = 4, XC = 90.", ""),
    ("", ""),
    ("GETALLENKENNIS", "accent"),
    *relaties.SPIEK,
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
    ("  Een getallenrij: kijk wat er telkens bij komt of af gaat (250, 500, 750 …).", ""),
    ("  Een patroon: is het telkens × 2 (3, 6, 12, 24) of groeit de sprong (1, 2, 4, 7, 11)?", ""),
    ("  Net na 999 komt 1 000; net vóór 4 komt 3,9 als je in tienden telt.", ""),
    ("  Afstand over nul: van −3 tot 5 = 3 + 5 = 8.", ""),
    ("", ""),
    (VERGELIJK_KOP, "accent"),
    ("  < kleiner dan · > groter dan · = gelijk aan", "bold"),
    ("  ≤ kleiner dan of gelijk aan (typ <=) · ≥ groter dan of gelijk aan (typ >=)", ""),
    ("  Eerst het aantal cijfers voor de komma, dan cijfer per cijfer van links.", ""),
    ("  Kommagetallen: maak ze even lang. 0,5 = 0,50 en dat is meer dan 0,45.", ""),
    ("  Negatief: hoe verder links op de getallenlijn, hoe kleiner: −5 < −2 < 0.", ""),
    ("  Ordenen: zoek eerst het kleinste, dan het kleinste van wat overblijft …", ""),
]

class Getallenkennis(Plaatswaarde):
    """Alleen de getallenrelaties van Plaatswaarde (de ontwikkelaar, 16/12): "75 000 is … keer 25 000", "… minder dan
    100 000", de spin. Dezelfde vragen, uitleg, tips en denkfouten (relaties.py); Plaatswaarde blijft zoals het is.
    De leerlijn (wiskunde.getallen.getallenkennis) heeft alleen de soorten relatie, spin en stap ("3 T vóór 899", 1.21)."""
    id = "wiskunde.getallen.getallenkennis"
    naam = "Getallenkennis"
    spiek_kop = "GETALLENKENNIS"
    omschrijving = "75 000 is … minder dan 100 000, de spin"
    les, steun = RELATIE_LES, RELATIE_STEUN


PLAATSWAARDE = Plaatswaarde()
GETALLENKENNIS = Getallenkennis()
AFRONDEN = Afronden()
DEELBAARHEID = Deelbaarheid()
GETALLENLIJN = GetallenlijnOnderwerp()
ALLE = [PLAATSWAARDE, GETALLENKENNIS, AFRONDEN, DEELBAARHEID, GETALLENLIJN]
