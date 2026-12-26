"""Tijd, geld en snelheid: grootheden die niet (alleen) met de eenhedentabel werken.

Tijd rekent met 60 (niet met 100): daar gaat het vaak mis, en daar zoekt de diagnose naar.
Een tijdsduur typt het kind als '2 u 15 min', een tijdstip als '11.15 u'.
"""

import re
from decimal import Decimal

from ..getal import fmt, lees_getal, met_eenheid, rang
from ..klad import oplossing_van
from ..les import Draai, dichtste
from ..modellen import Invultabel, invul_tekst, invul_waarden, meerkeuze
from ..onderwerp import Onderwerp, Vraag
from ..tekeningen.meten import Linialen, Muur, Trein
from .procenten import geld

D = Decimal


def duur_tekst(minuten):
    """95 → '1 u 35 min', 120 → '2 u', 45 → '45 min'."""
    u, m = divmod(int(minuten), 60)
    if u and m:
        return f"{u} u {m} min"
    return f"{u} u" if u else f"{m} min"


def klok_tekst(minuten):
    """Een tijdstip in minuten na middernacht → '9.05 u'."""
    u, m = divmod(int(minuten) % (24 * 60), 60)
    return f"{u}.{m:02d} u"


def lees_duur(tekst):
    """'2 u 15 min', '2u15', '2 uur', '45 min' → minuten (Decimal). Met uren moeten de minuten onder 60 blijven;
    zonder uren mag het niet meer dan 59 minuten zijn (anders schreef het kind de vraag gewoon over)."""
    t = (tekst or "").strip().lower()
    m = re.fullmatch(r"(?:(\d+)\s*(?:uur|u)\s*)?(?:(\d+)\s*(?:minuten|min|m)?)?", t)
    if not t or not m or (m.group(1) is None and m.group(2) is None):
        return None
    minuten = int(m.group(2) or 0)
    if minuten > 59:
        return None
    return D(int(m.group(1) or 0) * 60 + minuten)


def lees_klok(tekst):
    """'11.15 u', '11:15', '11 u 15', '11u15', '1115', '9.05', '11 u' → minuten na middernacht (Decimal) of None."""
    t = (tekst or "").strip().lower().replace(" ", "")
    m = re.fullmatch(r"(\d{1,2})(?:[.:h]|u)?(\d{2})u?", t)
    u, minuten = (int(m.group(1)), int(m.group(2))) if m else (None, 0)
    if not m and (m := re.fullmatch(r"(\d{1,2})u?", t)):
        u = int(m.group(1))
    if u is None or u > 23 or minuten > 59:
        return None
    return D(u * 60 + minuten)


def klok_cijfers(tekst):
    """Wat een digitaal klokje toont terwijl het kind een tijdstip typt (#21): 4 tekens (uur, uur, min, min),
    '_' = nog leeg, ' ' = geen cijfer. '16.1' → '161_', '9.45' en '945' → ' 945', '' → '____'.
    None als het geen tijdstip kan worden ('abc', '12345')."""
    t = (tekst or "").strip().lower().replace(" ", "")
    if t.endswith("u"):
        t = t[:-1]
    if m := re.fullmatch(r"(\d{0,2})[.:hu](\d{0,2})", t):
        uur, minuten = m.groups()
        return (uur.rjust(2) if uur else "__") + minuten.ljust(2, "_")
    if not re.fullmatch(r"\d{0,4}", t):
        return None
    return (" " + t) if len(t) == 3 else t.ljust(4, "_")


class _Grootheid(Onderwerp):
    vast = ("soort",)
    klad = "ja"

    def spiekbrief(self):
        return SPIEKBRIEF

    def lees(self, tekst):
        return lees_getal((tekst or "").replace("€", "").strip())


# ---- tijd ------------------------------------------------------------------------------------------------

OMREKENEN = [  # (groot, groot meervoud, klein, factor)
    ("u", "u", "min", 60), ("min", "min", "s", 60), ("dag", "dagen", "u", 24), ("week", "weken", "dagen", 7),
    ("jaar", "jaar", "maanden", 12)]


DAGEN = ["maandag", "dinsdag", "woensdag", "donderdag", "vrijdag", "zaterdag", "zondag"]
MAANDEN = [("januari", 31), ("februari", 28), ("maart", 31), ("april", 30), ("mei", 31), ("juni", 30),
           ("juli", 31), ("augustus", 31), ("september", 30), ("oktober", 31), ("november", 30), ("december", 31)]
KALENDER = ("weekdag", "kalender", "eeuw")  # geen klad bij weekdag en eeuw


def eeuw(jaar):
    """1302 → 14, 1300 → 13 (de 13de eeuw loopt van 1201 tot 1300)."""
    return (jaar - 1) // 100 + 1


class Tijd(_Grootheid):
    id = "wiskunde.eenheden.tijd"
    naam = "Tijd"
    spiek_kop = "TIJD"

    def kop_op_spiekbrief(self, v):
        return "KALENDER" if v.data.get("soort") in KALENDER else self.spiek_kop
    omschrijving = "uren, minuten, seconden en tijdsduur"
    denkfouten = {"tijd_met_100": "met 100 gerekend in plaats van met 60",
                  "tijd_uur_vergeten": "60 minuten niet omgezet in een uur",
                  "tijd_verkeerde_kant": "vermenigvuldigd in plaats van gedeeld (of omgekeerd)",
                  "tijd_eeuw": "de eeuw gelijk genomen aan de honderdtallen (1302 ligt in de 14de eeuw, niet de 13de)",
                  "tijd_maand_30": "gerekend alsof elke maand 30 dagen heeft"}

    def maak_met(self, p, rng, data=None):
        soort = self.soort(p, rng, data)
        d = {"soort": soort, "onderwerp": soort}
        stap = p["stap"]
        if soort in KALENDER:
            return getattr(self, "_" + soort)(rng, d)
        if soort == "omrekenen":
            i, n = rng.randrange(p["omrekenen"]), rng.randint(2, 9)
            return self._omrekenen(i, n, rng.choice(["naar_klein", "naar_groot"]))
        if soort in ("gemengd_naar", "naar_gemengd"):
            return self._gemengd(soort, rng.randint(1, 4), rng.randrange(stap, 60, stap))
        begin = rng.choice(self._begin(p))
        return self._van_tot(soort, begin, rng.choice(self._duren(p)))

    # tijdsduur of eindtijdstip, met tijdstippen overdag
    @staticmethod
    def _begin(p):
        return range(7 * 60, 17 * 60, max(p["stap"], 5))

    @staticmethod
    def _duren(p):
        stap = max(p["stap"], 5)
        return range(2 * stap, p["max_duur"] + 1, stap)

    def _omrekenen(self, i, n, richting):
        groot, mv, klein, f = OMREKENEN[i]
        d = {"soort": "omrekenen", "onderwerp": "omrekenen", "i": i, "n": n, "richting": richting}
        if richting == "naar_klein":
            return Vraag(self.id, f"{self.id}:omrekenen:{n}{groot}>{klein}", f"{n} {mv} = ? {klein}",
                         D(n * f), eenheid=klein, data=d)
        return Vraag(self.id, f"{self.id}:omrekenen:{n * f}{klein}>{groot}", f"{n * f} {klein} = ? {mv}",
                     D(n), eenheid=mv, data=d)

    def _gemengd(self, soort, u, m):
        totaal = u * 60 + m
        d = {"soort": soort, "onderwerp": soort, "u": u, "m": m}
        if soort == "gemengd_naar":
            return Vraag(self.id, f"{self.id}:gemengd_naar:{u}u{m}", f"{u} u {m} min = ? min", D(totaal),
                         eenheid="min", data=d)
        return Vraag(self.id, f"{self.id}:naar_gemengd:{totaal}", f"{totaal} min = ? u ? min", D(totaal),
                     data=d, invoer="duur", verwacht_tekst=duur_tekst(totaal))

    def _van_tot(self, soort, begin, duur):
        d = {"soort": soort, "onderwerp": soort, "begin": begin, "duur": duur}
        if soort == "duur":
            return Vraag(self.id, f"{self.id}:duur:{begin}+{duur}",
                         f"Van {klok_tekst(begin)} tot {klok_tekst(begin + duur)}: hoeveel minuten is dat?", D(duur),
                         eenheid="min", data=d)
        return Vraag(self.id, f"{self.id}:eindtijd:{begin}+{duur}",
                     f"Je vertrekt om {klok_tekst(begin)}. De rit duurt {duur_tekst(duur)}. Hoe laat kom je aan?",
                     D(begin + duur), data=d, invoer="klok", verwacht_tekst=klok_tekst(begin + duur))

    def _weekdag(self, rng, d):
        """Vandaag is het dinsdag. Welke dag is het over 10 dagen? (kies)"""
        start, n = rng.randrange(7), rng.choice([2, 3, 4, 5, 8, 9, 10, 12, 14, 15, 20, 21])
        j = (start + n) % 7
        fout = [x for x in ((j - 1) % 7, (j + 1) % 7, start, (j + 2) % 7) if x != j]
        opties = [DAGEN[j]] + [DAGEN[x] for x in dict.fromkeys(fout)][:3]
        d.update(start=start, n=n, klad="nee")
        return Vraag(self.id, f"{self.id}:weekdag:{start}+{n}",
                     f"Vandaag is het {DAGEN[start]}. Welke dag is het over {n} dagen?", invoer="meerkeuze", data=d,
                     **meerkeuze(opties, DAGEN[j], rng))

    def _kalender(self, rng, _d):
        """Hoeveel dagen van 25 maart tot 3 april? Over het einde van de maand heen."""
        m = rng.randrange(12)
        dag1 = rng.choice(self._einde(m))
        return self._dagen(m, dag1, rng.randint(1, 12))

    @staticmethod
    def _einde(m):
        """De laatste dagen van de maand, zonder de allerlaatste."""
        return range(MAANDEN[m][1] - 9, MAANDEN[m][1])

    def _dagen(self, m, dag1, dag2):
        naam, lengte = MAANDEN[m]
        d = {"soort": "kalender", "onderwerp": "kalender"}
        volgende = MAANDEN[(m + 1) % 12][0]
        d.update(m=m, dag1=dag1, dag2=dag2)
        return Vraag(self.id, f"{self.id}:kalender:{dag1}{naam}>{dag2}",
                     f"Hoeveel dagen is het van {dag1} {naam} tot {dag2} {volgende}?", D(lengte - dag1 + dag2),
                     eenheid="dagen", data=d)

    def _eeuw(self, rng, d):
        """In welke eeuw ligt het jaar 1302? (soms een rond honderdtal: 1300 ligt in de 13de eeuw)"""
        jaar = rng.randrange(1000, 2001, 100) if rng.random() < 0.2 else rng.randint(101, 2025)
        d.update(jaar=jaar, klad="nee")
        return Vraag(self.id, f"{self.id}:eeuw:{jaar}", f"In welke eeuw ligt het jaar {jaar}?", D(eeuw(jaar)),
                     eenheid="eeuw", data=d, verwacht_tekst=f"de {rang(eeuw(jaar))} eeuw")

    def lees_vraag(self, v, tekst):
        if v.invoer == "meerkeuze":
            return super().lees_vraag(v, tekst)
        if v.data.get("soort") == "eeuw":  # "14", "14de" of "de 14de eeuw"
            m = re.search(r"\d+", tekst or "")
            return D(m.group()) if m else None
        if v.invoer == "duur":
            return lees_duur(tekst)
        if v.invoer == "klok":
            return lees_klok(tekst)
        return self.lees(tekst)

    def uitleg(self, v):
        d = v.data
        s = d["soort"]
        if s == "weekdag":
            weken, rest = divmod(d["n"], 7)
            stuk = f"{d['n']} dagen = {weken} {'week' if weken == 1 else 'weken'} en {rest} dag{'en' if rest != 1 else ''}"
            return [f"{stuk}. Na een hele week is het weer {DAGEN[d['start']]}.",
                    f"Nog {rest} dag{'en' if rest != 1 else ''} verder: {DAGEN[(d['start'] + d['n']) % 7]}."]
        if s == "kalender":
            naam, lengte = MAANDEN[d["m"]]
            return [f"{naam.capitalize()} heeft {lengte} dagen: van {d['dag1']} tot {lengte} {naam} is "
                    f"{met_eenheid(lengte - d['dag1'], 'dagen')}.", f"Dan nog {d['dag2']}: {lengte - d['dag1']} + {d['dag2']} = "
                    f"{v.verwacht}."]
        if s == "eeuw":
            j, e = d["jaar"], eeuw(d["jaar"])
            return [f"De {rang(e)} eeuw loopt van {(e - 1) * 100 + 1} tot {e * 100}.",
                    f"Dus {j} ligt in de {rang(e)} eeuw" + (" (een rond honderdtal hoort nog bij de eeuw ervoor)."
                                                         if j % 100 == 0 else f": {j // 100} + 1 = {e}.")]
        if s == "omrekenen":
            groot, mv, klein, f = OMREKENEN[d["i"]]
            if d["richting"] == "naar_klein":
                return [f"1 {groot} = {f} {klein}, dus {d['n']} {mv} = {d['n']} × {f} = {d['n'] * f} {klein}."]
            return [f"1 {groot} = {f} {klein}, dus deel door {f}: {d['n'] * f} : {f} = {d['n']} {mv}."]
        if s == "gemengd_naar":
            return [f"{d['u']} u = {d['u']} × 60 = {d['u'] * 60} min.", f"{d['u'] * 60} + {d['m']} = {v.antwoord} min."]
        if s == "naar_gemengd":
            u, m = divmod(int(v.antwoord), 60)
            return [f"Hoeveel keer past 60 min erin? {u} × 60 = {u * 60}.",
                    f"Er blijft {m} min over: {duur_tekst(v.antwoord)}."]
        b, du = d["begin"], d["duur"]
        tot_uur = (60 - b % 60) % 60
        if s == "duur":
            if 0 < tot_uur < du:
                return [f"Tel in stapjes: van {klok_tekst(b)} tot {klok_tekst(b + tot_uur)} is {tot_uur} min,",
                        f"dan nog tot {klok_tekst(b + du)}: samen {du} min ({duur_tekst(du)})."]
            ook = f" ({duur_tekst(du)})" if du >= 60 else ""   # 80 min (1 u 20 min), maar geen 30 min (30 min)
            return [f"Van {klok_tekst(b)} tot {klok_tekst(b + du)} is {du} min{ook}."]
        return [f"{klok_tekst(b)} + {duur_tekst(du)}: tel eerst de uren, dan de minuten.",
                f"Je komt aan om {klok_tekst(b + du)}. Na 59 minuten komt er een uur bij."]

    les = {"omrekenen": ("Tijd omzetten", "3 u = ? min"),
           ("gemengd_naar", "naar_gemengd"): ("Uren en minuten", "1 u 45 min = ? min"),
           "duur": ("Hoelang duurt het?", "van 9.45 u tot 11.10 u"),
           "eindtijd": ("Hoe laat is het dan?", "9.45 u, en 50 min later"),
           "kalender": ("Dagen tellen", "van 25 maart tot 3 april")}
    steun = {"omrekenen": "Naar een kleinere eenheid: maal. Naar een grotere: gedeeld door.",
             "gemengd_naar": "Zet eerst de uren om in minuten. Wat komt er nog bij?",
             "naar_gemengd": "Hoeveel volle uren zitten erin? Wat blijft er over?",
             "duur": "Ga eerst naar het volgende volle uur, en dan verder.",
             "eindtijd": "Ga eerst naar het volgende volle uur. Hoeveel moet er dan nog bij?",
             "kalender": "Tel eerst tot het einde van de maand, en dan verder in de volgende.",
             "weekdag": "Na een volle week is het weer dezelfde dag. Hoeveel dagen blijven er over?",
             "eeuw": "De eerste eeuw liep tot en met het jaar 100. Tel zo verder."}

    def les_speel(self, v, p):
        d, s = v.data, v.data["soort"]
        if s == "omrekenen":
            i, n, richting = d["i"], d["n"], d["richting"]
            f = 1 if richting == "naar_klein" else OMREKENEN[i][3]
            return ("Zoek eens: met welk getal reken je altijd, ook als je het getal verandert?",
                    [Draai(range(2 * f, 10 * f, f), n * f, lambda w: self._omrekenen(i, w // f, richting))])
        if s == "gemengd_naar":
            u, m = d["u"], d["m"]
            return ("Zoek eens: wat gebeurt er met de uitkomst als er één uur bij komt?",
                    [Draai(range(1, 5), u, lambda w: self._gemengd(s, w, m)),
                     Draai(range(p["stap"], 60, p["stap"]), m, lambda w: self._gemengd(s, u, w))])
        if s == "naar_gemengd":
            return ("Zoek eens: wanneer komt er een uur bij?",
                    [Draai([u * 60 + m for u in range(1, 5) for m in range(p["stap"], 60, p["stap"])], d["u"] * 60 + d["m"],
                           lambda w: self._gemengd(s, *divmod(w, 60)))])
        if s == "kalender":
            m, dag1, dag2 = d["m"], d["dag1"], d["dag2"]
            return ("Zoek eens: verander de maand. Wanneer wordt de uitkomst anders?",
                    [Draai(self._einde(m), dag1, lambda w: self._dagen(m, w, dag2)),
                     Draai(range(12), m, lambda w: self._dagen(w, dichtste(self._einde(w), dag1), dag2), MAANDEN[m][0]),
                     Draai(range(1, 13), dag2, lambda w: self._dagen(m, dag1, w))])
        if s not in ("duur", "eindtijd"):
            return None
        begin, duur, duren = d["begin"], d["duur"], self._duren(p)
        if s == "eindtijd":
            return ("Zoek eens: wanneer verandert het uur, en wanneer veranderen alleen de minuten?",
                    [Draai(self._begin(p), begin, lambda w: self._van_tot(s, w, duur), klok_tekst(begin)),
                     Draai(duren, duur, lambda w: self._van_tot(s, begin, w), duur_tekst(duur))])
        return ("Zoek eens: wanneer duurt het precies een uur?",    # het andere tijdstip blijft als het kan
                [Draai(self._begin(p), begin, lambda w: self._van_tot(s, w, dichtste(duren, begin + duur - w)), klok_tekst(begin)),
                 Draai([begin + x for x in duren], begin + duur, lambda w: self._van_tot(s, begin, w - begin), klok_tekst(begin + duur))])

    les_getekend = ("duur",)

    def les_tekening(self, v):
        return Trein.voor(v.data["begin"], v.data["duur"])

    def les_uitleg(self, v, regels):
        d, s = v.data, v.data["soort"]
        if s == "omrekenen":
            groot, _, klein, _ = OMREKENEN[d["i"]]
            return [f"Hoeveel {klein} zijn er in 1 {groot}? " + ("Naar iets kleiners: maal." if d["richting"] == "naar_klein" else
                                                                "Naar iets groters: gedeeld door.")]
        if s == "gemengd_naar":
            return ["Zet eerst de uren om: in elk uur zitten 60 minuten.", "Tel de losse minuten erbij."]
        if s == "naar_gemengd":
            return ["Hoeveel keer past 60 minuten erin? De rest zijn losse minuten.", f"Kijk na: het klopt. Het is dus {duur_tekst(v.antwoord)}."]
        if s == "kalender":
            naam, lengte = MAANDEN[d["m"]]
            return [f"{naam.capitalize()} heeft {lengte} dagen. Tel eerst tot het einde van de maand.", "Tel de dagen van de nieuwe maand erbij."]
        if regels[1].startswith("="):   # geen sprong over een vol uur
            return ["Hoeveel minuten liggen er tussen de twee uren?" if s == "duur" else "Tel de minuten erbij. In een uur zitten 60 minuten."]
        sprong = "Spring eerst naar het volle uur."
        if s == "duur":
            return [sprong, "Hoeveel minuten is het dan nog?", "Tel de twee sprongen samen."]
        return [sprong, "Tel dan de minuten die nog overblijven erbij."]

    def oplossing(self, v):
        d, s = v.data, v.data["soort"]
        if s == "kalender":
            lengte = MAANDEN[d["m"]][1]
            return oplossing_van(f"{lengte} − {d['dag1']} = {lengte - d['dag1']}",
                                 f"{lengte - d['dag1']} + {d['dag2']} = {v.antwoord}")
        if s in KALENDER:
            return None
        if s == "omrekenen":
            f, n = OMREKENEN[d["i"]][3], d["n"]
            return oplossing_van(f"{n} × {f} = {n * f}" if d["richting"] == "naar_klein" else f"{n * f} : {f} = {n}")
        if s == "gemengd_naar":
            return oplossing_van(f"{d['u']} × 60 = {d['u'] * 60}", f"{d['u'] * 60} + {d['m']} = {d['u'] * 60 + d['m']}")
        if s == "naar_gemengd":
            u, m = divmod(int(v.antwoord), 60)
            return oplossing_van(f"{int(v.antwoord)} : 60 = {u} rest {m}", f"{u} × 60 + {m} = {int(v.antwoord)}")
        b, du = d["begin"], d["duur"]
        tot = (60 - b % 60) % 60  # tel in stapjes tot het volle uur
        if s == "duur":
            if 0 < tot < du:
                return oplossing_van(f"{klok_tekst(b)} + {tot} min = {klok_tekst(b + tot)}",
                                     f"{klok_tekst(b + tot)} + {du - tot} min = {klok_tekst(b + du)}",
                                     f"{tot} + {du - tot} = {du}")
            return oplossing_van(f"{klok_tekst(b + du)} − {klok_tekst(b)} = {du} min")
        if 0 < tot < du:
            return oplossing_van(f"{klok_tekst(b)} + {tot} min = {klok_tekst(b + tot)}",
                                 f"{klok_tekst(b + tot)} + {du - tot} min = {klok_tekst(b + du)}")
        return oplossing_van(f"{klok_tekst(b)} + {du} min = {klok_tekst(b + du)}")

    def tip(self, v):
        s = v.data["soort"]
        if s == "weekdag":
            return "Na 7 dagen is het weer dezelfde dag. Haal er eerst de hele weken af."
        if s == "kalender":
            return "Hoeveel dagen heeft de maand? Tel eerst tot het einde van de maand, dan verder."
        if s == "eeuw":
            jaar, eeuw = (450, 5) if v.antwoord == 3 else (250, 3)
            return f"De 1ste eeuw = de jaren 1 tot 100. Dus het jaar {jaar} ligt in de {eeuw}de eeuw."
        if s == "omrekenen":
            groot, _, klein, f = OMREKENEN[v.data["i"]]
            return f"1 {groot} = {f} {klein}. Naar een kleinere eenheid: maal. Naar een grotere: gedeeld door."
        return "Een uur heeft 60 minuten, geen 100! Tel in stapjes tot het volle uur."

    def diagnose(self, v, getal):
        if getal is None or getal == v.antwoord:
            return None
        d = v.data
        s = d["soort"]
        if s == "eeuw":
            if getal == d["jaar"] // 100 and d["jaar"] % 100:
                return "tijd_eeuw", f"De {rang(d['jaar'] // 100)} eeuw eindigt met {d['jaar'] // 100 * 100}. " \
                                    f"{d['jaar']} komt daarna."
            if getal == d["jaar"] // 100 + 1 and d["jaar"] % 100 == 0:
                return "tijd_eeuw", f"{d['jaar']} is het laatste jaar van een eeuw, niet het eerste."
            return None
        if s == "kalender":
            if getal == 30 - d["dag1"] + d["dag2"] and MAANDEN[d["m"]][1] != 30:
                return "tijd_maand_30", f"{MAANDEN[d['m']][0].capitalize()} heeft {MAANDEN[d['m']][1]} dagen, niet 30."
            return None
        if s == "weekdag":
            return None
        if s == "omrekenen":
            f, n = OMREKENEN[d["i"]][3], D(d["n"])
            klein = d["richting"] == "naar_klein"
            if getal == (n / f if klein else n * f * f):
                return "tijd_verkeerde_kant", "Andersom: naar een kleinere eenheid doe je maal, naar een grotere gedeeld door."
            if f == 60 and getal == (n * 100 if klein else n * f / 100):
                return "tijd_met_100", "Je rekende met 100. Een uur heeft 60 minuten, een minuut 60 seconden."
            return None
        if s == "gemengd_naar":
            if getal == d["u"] * 100 + d["m"]:
                return "tijd_met_100", f"Je rekende met 100 minuten per uur. {d['u']} u = {d['u'] * 60} min."
            return None
        if s == "naar_gemengd":
            u100, m100 = divmod(int(v.antwoord), 100)
            if m100 < 60 and getal == u100 * 60 + m100:
                return "tijd_met_100", "Je deelde door 100. Een uur heeft 60 minuten: kijk hoeveel keer 60 erin past."
            return None
        b, du = d["begin"], d["duur"]
        if s == "duur":
            kl = lambda x: (x // 60) * 100 + x % 60  # 9.45 u → 945
            if getal == kl(b + du) - kl(b):
                return "tijd_met_100", "Je trok de tijden af alsof een uur 100 minuten heeft. Tel in stapjes tot het volle uur."
        if s == "eindtijd" and b % 60 + du % 60 >= 60 and getal == b + du - 60:
            return "tijd_uur_vergeten", (f"{b % 60} + {du % 60} = {b % 60 + du % 60} min: dat is meer dan een uur, "
                                         f"dus er komt een uur bij.")
        return None


# ---- geld ------------------------------------------------------------------------------------------------

DINGEN = [("een boek", 8, 25), ("een spel", 12, 40), ("een pizza", 6, 15), ("een bal", 5, 20), ("een strip", 4, 12),
          ("een T-shirt", 9, 30), ("een rugzak", 15, 45), ("een puzzel", 7, 25)]
FRUIT = [("appel", "appels", 25, 70), ("peer", "peren", 30, 80), ("banaan", "bananen", 20, 60),
         ("kiwi", "kiwi's", 30, 90), ("sinaasappel", "sinaasappels", 40, 95)]


class Geld(_Grootheid):
    id = "wiskunde.eenheden.geld"
    naam = "Geld"
    spiek_kop = "GELD"
    omschrijving = "euro en cent, betalen en wisselgeld"
    denkfouten = {"geld_komma": "de komma verkeerd: 1 euro = 100 cent",
                  "wisselgeld_opgeteld": "opgeteld in plaats van afgetrokken",
                  "geld_niet_minst": "het juiste bedrag, maar niet met zo weinig mogelijk stukken",
                  "geld_per_stuk": "de winst of het verlies voor één stuk berekend (niet × het aantal)",
                  "geld_omzet": "wat je verkoopt gegeven in plaats van de winst"}

    def maak_met(self, p, rng, data=None):
        soort = self.soort(p, rng, data)
        if soort == "stukken":
            return self._stukken(p, rng, {"soort": soort, "onderwerp": soort})
        if soort == "winst":
            return self._winst(rng)
        if soort in ("euro_naar_cent", "cent_naar_euro"):
            return self._euro_cent(soort, rng.randint(101, p["max_cent"]))
        if soort == "wisselgeld":
            ding, laag, hoog = rng.choice(DINGEN)
            prijs = rng.choice(self._prijzen(laag * 100, hoog * 100))
            return self._wisselgeld(ding, prijs, self._briefjes(prijs)[0])
        (a, _, la, ha), (b, _, lb, hb) = rng.sample(FRUIT, 2)
        pa, pb = rng.choice(self._prijzen(la, ha)), rng.choice(self._prijzen(lb, hb))
        return self._samen(a, b, pa, pb, rng.randint(2, 6), rng.randint(2, 5))

    @staticmethod
    def _prijzen(laag, hoog):
        """In cent, per 5 cent."""
        return range(laag, hoog + 1, 5)

    @staticmethod
    def _briefjes(cent):
        """De briefjes waarmee je dit kan betalen, met iets terug."""
        return [b for b in (5, 10, 20, 50, 100) if b * 100 > cent]

    def _euro_cent(self, soort, cent):
        d, euro = {"soort": soort, "onderwerp": soort, "cent": cent}, D(cent) / 100
        if soort == "euro_naar_cent":
            return Vraag(self.id, f"{self.id}:euro_naar_cent:{cent}", f"€ {geld(euro)} = ? cent", D(cent),
                         eenheid="cent", data=d)
        return Vraag(self.id, f"{self.id}:cent_naar_euro:{cent}", f"{cent} cent = ? euro", euro, eenheid="euro",
                     data=d, verwacht_tekst=f"{geld(euro)} euro")

    def _wisselgeld(self, ding, cent, briefje):
        prijs = D(cent) / 100
        terug = briefje - prijs
        d = {"soort": "wisselgeld", "onderwerp": "wisselgeld", "ding": ding, "prijs": str(prijs), "briefje": briefje}
        return Vraag(self.id, f"{self.id}:wisselgeld:{prijs}:{briefje}",
                     f"Je koopt {ding} van € {geld(prijs)} en betaalt met € {briefje}. Hoeveel krijg je terug?",
                     terug, eenheid="euro", data=d, verwacht_tekst=f"{geld(terug)} euro")

    def _samen(self, a, b, pa, pb, na, nb):
        """a en b = de vruchten, pa en pb = hun prijs in cent, na en nb = hoeveel."""
        meer = {een: mv for een, mv, _, _ in FRUIT}
        amv, bmv, pa, pb = meer[a], meer[b], D(pa) / 100, D(pb) / 100
        totaal = na * pa + nb * pb
        d = {"soort": "samen", "onderwerp": "samen", "a": a, "b": b, "pa": str(pa), "pb": str(pb), "na": na, "nb": nb}
        return Vraag(self.id, f"{self.id}:samen:{na}{a}{pa}:{nb}{b}{pb}",
                     f"Een {a} kost € {geld(pa)}, een {b} € {geld(pb)}. Wat betaal je voor {na} {amv} en "
                     f"{nb} {bmv}?", totaal, eenheid="euro", data=d, verwacht_tekst=f"{geld(totaal)} euro")

    def _stukken(self, p, rng, d):
        """Betaal € 37,50 met zo weinig mogelijk biljetten en munten: per biljet of munt hoeveel (de invultabel)."""
        munten = p.get("munten") or [2000, 1000, 500, 200, 100]
        stap = min(munten)
        cent = rng.randrange(6 * 100, 2 * munten[0] + munten[0] // 2, stap)
        aantallen, rest = [], cent
        for m in munten:
            aantallen.append(rest // m)
            rest %= m
        if rest or sum(aantallen) < 3:
            return self._stukken(p, rng, d)
        d.update(cent=cent, munten=munten, aantallen=aantallen, klad="nee")
        model = Invultabel(["geld", "aantal"], [[munt_tekst(m) for m in munten], [None] * len(munten)])
        bedrag = geld(D(cent) / 100)
        return Vraag(self.id, f"{self.id}:stukken:{cent}",
                     f"Betaal € {bedrag} met zo weinig mogelijk briefjes en munten. Hoeveel van elk? (0 = geen)",
                     invul_tekst(str(a) for a in aantallen), invoer="invultabel", model=model, data=d)

    def _winst(self, rng):
        """Winst en verlies: een winkelier koopt n dingen en verkoopt ze duurder (of goedkoper)."""
        ding, _ = rng.choice(HANDEL)
        n, inkoop = rng.randint(3, 25), rng.randint(4, 30)
        verlies = rng.random() < 0.25
        verkoop = inkoop - rng.randint(1, 3) if verlies else inkoop + rng.randint(2, 9)
        return self._handel(ding, n, inkoop, verkoop)

    def _handel(self, ding, n, inkoop, verkoop):
        verlies, mv = verkoop < inkoop, dict(HANDEL)[ding]
        verschil = abs(verkoop - inkoop) * n
        d = {"soort": "winst", "onderwerp": "winst", "n": n, "inkoop": inkoop, "verkoop": verkoop, "ding": ding, "verlies": verlies}
        woord = "verlies" if verlies else "winst"
        return Vraag(self.id, f"{self.id}:winst:{n}:{inkoop}>{verkoop}",
                     f"Een winkelier koopt {n} {mv} aan € {inkoop} en verkoopt ze aan € {verkoop} per stuk. "
                     f"Hoeveel {woord} maakt hij?", D(verschil), eenheid="euro", data=d)

    def uitleg(self, v):
        d = v.data
        s = d["soort"]
        if s == "stukken":
            delen = [f"{a} × {munt_tekst(m)}" for a, m in zip(d["aantallen"], d["munten"]) if a]
            return ["Begin met het grootste briefje dat past, dan het volgende, …",
                    f"€ {geld(D(d['cent']) / 100)} = " + " + ".join(delen) + "."]
        if s == "winst":
            per = abs(d["verkoop"] - d["inkoop"])
            woord = "verlies" if d["verlies"] else "winst"
            return [f"Per stuk: € {d['verkoop']} − € {d['inkoop']} = € {per} winst."
                    if not d["verlies"] else f"Per stuk: € {d['inkoop']} − € {d['verkoop']} = € {per} verlies.",
                    f"{d['n']} stuks: {d['n']} × € {per} = € {v.antwoord} {woord}."]
        if s == "euro_naar_cent":
            return [f"1 euro = 100 cent, dus × 100: € {geld(D(d['cent']) / 100)} = {d['cent']} cent."]
        if s == "cent_naar_euro":
            return [f"100 cent = 1 euro, dus : 100: {d['cent']} cent = € {geld(D(d['cent']) / 100)}."]
        if s == "wisselgeld":
            prijs = D(d["prijs"])
            return [f"Trek af: € {d['briefje']} − € {geld(prijs)} = € {geld(v.antwoord)}.",
                    f"Of tel aan van € {geld(prijs)} tot € {d['briefje']}, zoals aan de kassa."]
        pa, pb = D(d["pa"]), D(d["pb"])
        return [f"{d['na']} × € {geld(pa)} = € {geld(d['na'] * pa)} en {d['nb']} × € {geld(pb)} = € {geld(d['nb'] * pb)}.",
                f"Samen: € {geld(v.antwoord)}."]

    les = {("euro_naar_cent", "cent_naar_euro"): ("Euro en cent", "€ 4,25 = ? cent"),
           "wisselgeld": ("Wisselgeld", "€ 13,45 betalen met € 20"),
           "samen": ("Verschillende dingen samen", "3 appels en 2 peren"),
           "winst": ("Winst en verlies", "12 ballen: kopen aan € 6, verkopen aan € 9")}
    steun = {"euro_naar_cent": "Heb je meer centen of meer euro's voor hetzelfde bedrag? Zo weet je of het maal of gedeeld door is.",
             "cent_naar_euro": "Heb je meer centen of meer euro's voor hetzelfde bedrag? Zo weet je of het maal of gedeeld door is.",
             "wisselgeld": "Trek de prijs af van wat je betaalt, of tel aan vanaf de prijs.",
             "samen": "Reken elke soort apart uit. Wat doe je daarna?",
             "winst": "Hoeveel win of verlies je op één stuk? En op alle stuks samen?",
             "stukken": "Begin met het grootste briefje dat past. Wat blijft er over?"}

    def les_speel(self, v, p):
        d, s = v.data, v.data["soort"]
        if s in ("euro_naar_cent", "cent_naar_euro"):
            cent = d["cent"]
            return (f"Zoek eens: wat gebeurt er met de komma als je van {'euro naar cent' if s == 'euro_naar_cent' else 'cent naar euro'} gaat?",
                    [Draai(range(101, p["max_cent"] + 1), cent, lambda w: self._euro_cent(s, w),
                           geld(D(cent) / 100) if s == "euro_naar_cent" else "")])
        if s == "wisselgeld":
            ding, prijs, briefje = d["ding"], int(D(d["prijs"]) * 100), d["briefje"]
            laag, hoog = next(x[1:] for x in DINGEN if x[0] == ding)
            return ("Zoek eens: wanneer krijg je precies € 5 terug?",
                    [Draai(self._prijzen(laag * 100, hoog * 100), prijs,
                           lambda w: self._wisselgeld(ding, w, dichtste(self._briefjes(w), briefje)), geld(D(prijs) / 100)),
                     Draai(self._briefjes(prijs), briefje, lambda w: self._wisselgeld(ding, prijs, w))])
        if s == "winst":
            n, inkoop, verkoop = d["n"], d["inkoop"], d["verkoop"]
            verkopen = lambda inkoop: [inkoop + x for x in (-3, -2, -1, *range(2, 10))]   # noqa: E731
            maak = lambda n, i, w: self._handel(d["ding"], n, i, w)   # noqa: E731
            return ("Zoek eens: wanneer is er verlies?",
                    [Draai(range(3, 26), n, lambda w: maak(w, inkoop, verkoop)),
                     Draai(range(4, 31), inkoop, lambda w: maak(n, w, dichtste(verkopen(w), verkoop))),
                     Draai(verkopen(inkoop), verkoop, lambda w: maak(n, inkoop, w))])
        if s != "samen":
            return None
        nu = {"pa": int(D(d["pa"]) * 100), "pb": int(D(d["pb"]) * 100), "na": d["na"], "nb": d["nb"]}
        prijzen = {een: self._prijzen(laag, hoog) for een, _, laag, hoog in FRUIT}
        waarden = {"pa": prijzen[d["a"]], "pb": prijzen[d["b"]], "na": range(2, 7), "nb": range(2, 6)}
        return ("Zoek eens: wanneer kosten de 2 soorten evenveel?",
                [Draai(waarden[k], nu[k], lambda w, k=k: self._samen(d["a"], d["b"], **{**nu, k: w}),
                       geld(D(nu[k]) / 100) if k[0] == "p" else "") for k in nu])

    les_getekend = ("samen",)

    def les_tekening(self, v):
        d, meer = v.data, {een: m for een, m, _, _ in FRUIT}
        return Muur.voor(*((d["n" + x], Decimal(d["p" + x]) * 100, d[x], meer[d[x]]) for x in "ab"))

    def les_uitleg(self, v, regels):
        s = v.data["soort"]
        if s == "euro_naar_cent":
            return ["Hoeveel cent is 1 euro? Naar cent: maal.", "De komma schuift 2 plaatsen naar rechts."]
        if s == "cent_naar_euro":
            return ["Hoeveel cent is 1 euro? Naar euro: gedeeld door.", "De komma schuift 2 plaatsen naar links."]
        if s == "wisselgeld":
            return ["Trek de prijs af van wat je betaalt.", "Kijk na zoals aan de kassa: tel aan van de prijs tot het briefje."]
        if s == "winst":
            return [f"Hoeveel {'verlies' if v.data['verlies'] else 'winst'} is het voor één stuk?", "Dat is zo voor elk stuk: maal het aantal."]
        return ["Eerst de ene soort: het aantal × de prijs.", "Dan de andere soort.", "Tel de twee bedragen samen."]

    def oplossing(self, v):
        d, s = v.data, v.data["soort"]
        if s == "stukken":
            return None
        if s == "winst":
            per = abs(d["verkoop"] - d["inkoop"])
            hoog, laag = max(d["verkoop"], d["inkoop"]), min(d["verkoop"], d["inkoop"])
            return oplossing_van(f"{hoog} − {laag} = {per}", f"{d['n']} × {per} = {v.antwoord}")
        if s == "euro_naar_cent":
            return oplossing_van(f"{fmt(D(d['cent']) / 100)} × 100 = {d['cent']}")
        if s == "cent_naar_euro":
            return oplossing_van(f"{d['cent']} : 100 = {fmt(D(d['cent']) / 100)}")
        if s == "wisselgeld":
            return oplossing_van(f"{d['briefje']} − {fmt(D(d['prijs']))} = {fmt(v.antwoord)}")
        pa, pb = D(d["pa"]), D(d["pb"])
        return oplossing_van(f"{d['na']} × {fmt(pa)} = {fmt(d['na'] * pa)}", f"{d['nb']} × {fmt(pb)} = {fmt(d['nb'] * pb)}",
                             f"{fmt(d['na'] * pa)} + {fmt(d['nb'] * pb)} = {fmt(v.antwoord)}")

    def tip(self, v):
        if v.data["soort"] == "stukken":
            return "Neem eerst zoveel mogelijk van het grootste briefje, dan van het volgende."
        if v.data["soort"] == "winst":
            return "Reken eerst de winst (of het verlies) voor één stuk uit, dan voor alle stuks."
        if v.data["soort"] == "wisselgeld":
            return "Wisselgeld = wat je betaalt − de prijs. Of tel aan tot het briefje."
        return "1 euro = 100 cent. De komma schuift 2 plaatsen."

    def diagnose(self, v, getal):
        if getal is None or getal == v.antwoord:
            return None
        d = v.data
        s = d["soort"]
        if s == "stukken":
            try:
                gegeven = [int(w) for w in invul_waarden(getal)]
            except ValueError:
                return None
            if len(gegeven) == len(d["munten"]) and sum(a * m for a, m in zip(gegeven, d["munten"])) == d["cent"]:
                return "geld_niet_minst", "Dat is wel het juiste bedrag, maar het kan met minder stukken."
            return None
        if s == "winst":
            per = abs(d["verkoop"] - d["inkoop"])
            if getal == per:
                return "geld_per_stuk", f"€ {per} is voor één stuk. Hij verkoopt er {d['n']}."
            if getal == d["n"] * d["verkoop"]:
                return "geld_omzet", "Dat is wat hij voor alles krijgt. Trek er af wat hij zelf betaalde."
            return None
        if s in ("euro_naar_cent", "cent_naar_euro") and getal in (v.antwoord * 10, v.antwoord / 10,
                                                                    v.antwoord * 100, v.antwoord / 100):
            return "geld_komma", "Let op de komma: 1 euro = 100 cent, dus de komma schuift 2 plaatsen."
        if s == "wisselgeld" and getal == d["briefje"] + D(d["prijs"]):
            return "wisselgeld_opgeteld", "Wisselgeld: je trekt de prijs af van wat je betaalt."
        return None


HANDEL = [("vaas", "vazen"), ("bal", "ballen"), ("lamp", "lampen"), ("pot honing", "potten honing"),
          ("T-shirt", "T-shirts"), ("plant", "planten")]


def munt_tekst(cent):
    """2000 → '€ 20', 50 → '50 c'."""
    return f"€ {cent // 100}" if cent >= 100 else f"{cent} c"


# ---- snelheid --------------------------------------------------------------------------------------------

REIZIGERS = [("Een fietser", "fietst", 12, 24, 4), ("Een auto", "rijdt", 60, 120, 10),
             ("Een trein", "rijdt", 80, 160, 10), ("Een wandelaar", "wandelt", 4, 6, 1)]
MS = (5, 10, 15, 20, 25, 30)      # m/s die in km/u mooi uitkomen


class Snelheid(_Grootheid):
    id = "wiskunde.eenheden.snelheid"
    naam = "Snelheid"
    spiek_kop = "SNELHEID"
    omschrijving = "afstand, tijd en snelheid (km/u, m/s)"
    denkfouten = {"snelheid_bewerking": "vermenigvuldigd in plaats van gedeeld (of omgekeerd)",
                  "snelheid_minuten": "minuten niet omgezet in uren",
                  "snelheid_3_6": "bij km/u en m/s de verkeerde kant op met 3,6"}

    def maak_met(self, p, rng, data=None):
        soort = self.soort(p, rng, data)
        if soort == "omzetten":  # km/u ↔ m/s
            ms = rng.choice(MS)
            return self._omzetten(rng.choice(["naar_ms", "naar_kmu"]), ms)
        wie, _, laag, hoog, stap = rng.choice(REIZIGERS)
        snel = rng.randrange(laag, hoog + 1, stap)
        return self._reis(soort, wie, snel, rng.choice(p["tijden"]))

    def _omzetten(self, richting, ms):
        kmu = D(ms) * D("3.6")
        d = {"soort": "omzetten", "onderwerp": "omzetten", "richting": richting, "kmu": str(kmu), "ms": ms}
        if richting == "naar_ms":
            return Vraag(self.id, f"{self.id}:omzetten:{fmt(kmu)}kmu", f"{fmt(kmu)} km/u = ? m/s", D(ms),
                         eenheid="m/s", data=d)
        return Vraag(self.id, f"{self.id}:omzetten:{ms}ms", f"{ms} m/s = ? km/u", kmu, eenheid="km/u", data=d)

    def _reis(self, soort, wie, snel, minuten):
        afstand, werkw = D(snel) * minuten / 60, next(r[1] for r in REIZIGERS if r[0] == wie)
        d = {"soort": soort, "onderwerp": soort, "wie": wie, "v": snel, "min": minuten, "km": str(afstand)}
        if soort == "afstand":
            return Vraag(self.id, f"{self.id}:afstand:{snel}:{minuten}",
                         f"{wie} {werkw} {snel} km/u. Hoe ver is dat in {duur_tekst(minuten)}?", afstand,
                         eenheid="km", data=d)
        if soort == "tijd":
            return Vraag(self.id, f"{self.id}:tijd:{snel}:{minuten}",
                         f"{wie} {werkw} {snel} km/u. Hoeveel minuten duurt {fmt(afstand)} km?", D(minuten),
                         eenheid="min", data=d)
        return Vraag(self.id, f"{self.id}:snelheid:{snel}:{minuten}",
                     f"{wie} legt {fmt(afstand)} km af in {duur_tekst(minuten)}. Hoe snel is dat gemiddeld?", D(snel),
                     eenheid="km/u", data=d)

    def uitleg(self, v):
        d = v.data
        s = d["soort"]
        if s == "omzetten":
            if d["richting"] == "naar_ms":
                return [f"1 m/s = 3,6 km/u, dus deel door 3,6: {fmt(D(d['kmu']))} : 3,6 = {d['ms']} m/s."]
            return [f"1 m/s = 3600 m per uur = 3,6 km/u, dus × 3,6: {d['ms']} × 3,6 = {fmt(D(d['kmu']))} km/u."]
        uren = fmt(D(d["min"]) / 60)
        km = fmt(D(d["km"]))
        omzetten = f"{duur_tekst(d['min'])} = {uren} u, dus " if d["min"] % 60 else ""
        if s == "afstand":
            return ["afstand = snelheid × tijd", f"{omzetten}{d['v']} × {uren} = {km} km."]
        if s == "tijd":
            return ["tijd = afstand : snelheid", f"{km} : {d['v']} = {uren} u = {d['min']} min."]
        return ["snelheid = afstand : tijd", f"{omzetten}{km} : {uren} = {d['v']} km/u."]

    def les_speel(self, v, p):
        d, s = v.data, v.data["soort"]
        if s == "omzetten":
            return ("Zoek eens: welk getal is altijd het grootst, dat van km/u of dat van m/s?",
                    [Draai(MS, d["ms"], lambda w: self._omzetten(d["richting"], w), fmt(D(d["kmu"])) if d["richting"] == "naar_ms" else "")])
        wie, snel, minuten, km, tijden = d["wie"], d["v"], d["min"], D(d["km"]), sorted(p["tijden"])
        laag, hoog, stap = next(r[2:] for r in REIZIGERS if r[0] == wie)
        snelheden = range(laag, hoog + 1, stap)
        maak = lambda v, m: self._reis(s, wie, v, m)   # noqa: E731
        if s == "afstand":
            return ("Zoek eens: wat gebeurt er met de afstand als je 2 keer zo lang reist?",
                    [Draai(snelheden, snel, lambda w: maak(w, minuten)), Draai(tijden, minuten, lambda w: maak(snel, w), duur_tekst(minuten))])
        if s == "tijd":     # de weg blijft als het kan
            return ("Zoek eens: wanneer duurt het precies 2 uur?",
                    [Draai(snelheden, snel, lambda w: maak(w, dichtste(tijden, km * 60 / w))),
                     Draai([D(snel) * t / 60 for t in tijden], km, lambda w: maak(snel, int(w * 60 / snel)))])
        return ("Zoek eens: wanneer is het getal van de snelheid even groot als dat van de afstand?",
                [Draai([D(x) * minuten / 60 for x in snelheden], km, lambda w: maak(int(w * 60 / minuten), minuten)),
                 Draai(tijden, minuten, lambda w: maak(dichtste(snelheden, km * 60 / w), w), duur_tekst(minuten))])

    les = {"afstand": ("Hoe ver?", "60 km/u, 30 min lang"),
           "tijd": ("Hoelang?", "90 km aan 60 km/u"),
           "snelheid": ("Hoe snel?", "45 km in 30 min"),
           "omzetten": ("Van km/u naar m/s, en terug", "36 km/u = ? m/s")}
    steun = {"afstand": "Hoe ver kom je in één uur? Hoeveel uren zijn het?",
             "tijd": "Hoeveel keer past de afstand van één uur in de hele weg?",
             "snelheid": "Hoe ver kom je in precies één uur?",
             "omzetten": "Welk getal is groter, dat van km/u of dat van m/s? Zo weet je of het maal of gedeeld door is."}

    les_getekend = ("afstand",)

    def les_tekening(self, v):
        return Linialen.voor(v.data["v"], v.data["min"], v.data["wie"])

    def les_uitleg(self, v, regels):
        d, s = v.data, v.data["soort"]
        if s == "omzetten":
            return ["Een uur heeft 3600 seconden, en een km 1000 meter. Reken met 3600 : 1000. "
                    + ("Naar m/s: gedeeld door." if d["richting"] == "naar_ms" else "Naar km/u: maal.")]
        if s == "tijd":
            return ["Tijd = afstand : snelheid. Zo krijg je uren.", "Zet de uren om in minuten: maal 60."]
        regel = "Afstand = snelheid × tijd." if s == "afstand" else "Snelheid = afstand : tijd."
        return ["Zet de minuten om in uren: deel door 60.", regel] if d["min"] % 60 else [regel]

    def oplossing(self, v):
        d, s = v.data, v.data["soort"]
        if s == "omzetten":
            kmu = fmt(D(d["kmu"]))
            return oplossing_van(f"{kmu} : 3,6 = {d['ms']}" if d["richting"] == "naar_ms" else f"{d['ms']} × 3,6 = {kmu}")
        uren, km = fmt(D(d["min"]) / 60), fmt(D(d["km"]))
        omzetten = f"{d['min']} : 60 = {uren}" if d["min"] % 60 else ""
        if s == "afstand":
            return oplossing_van(omzetten, f"{d['v']} × {uren} = {km}")
        if s == "tijd":
            return oplossing_van(f"{km} : {d['v']} = {uren}", f"{uren} × 60 = {d['min']}")
        return oplossing_van(omzetten, f"{km} : {uren} = {d['v']}")

    def tip(self, v):
        if v.data["soort"] == "omzetten":
            return "1 m/s = 3,6 km/u. Naar km/u: × 3,6. Naar m/s: : 3,6."
        omzetten = "15 min = 0,25 u" if v.data["soort"] == "tijd" and v.antwoord == 30 else "30 min = 0,5 u"
        return f"km/u = zoveel km in 1 uur. Zet minuten eerst om in uren ({omzetten})."

    def diagnose(self, v, getal):
        if getal is None or getal == v.antwoord:
            return None
        d = v.data
        s = d["soort"]
        if s == "omzetten":
            kmu, ms = D(d["kmu"]), D(d["ms"])
            if getal == (kmu * D("3.6") if d["richting"] == "naar_ms" else ms / D("3.6")):
                return "snelheid_3_6", "Andersom met 3,6: van km/u naar m/s deel je, van m/s naar km/u doe je maal."
            return None
        km, snel, minuten = D(d["km"]), D(d["v"]), D(d["min"])
        if s == "afstand" and getal == snel * minuten:
            return "snelheid_minuten", "Je rekende met minuten. km/u gaat per uur: zet de minuten eerst om in uren."
        if s == "afstand" and getal == snel * 60 / minuten:
            return "snelheid_bewerking", "Afstand = snelheid × tijd (niet gedeeld)."
        if s == "tijd" and getal == km * snel:
            return "snelheid_bewerking", "Tijd = afstand : snelheid (niet maal)."
        if s == "snelheid" and getal == km / minuten:
            return "snelheid_minuten", "Je deelde door de minuten. Snelheid in km/u: deel door het aantal uren."
        return None


SPIEKBRIEF = [
    ("TIJD", "accent"),
    ("  1 u = 60 min     1 min = 60 s     1 dag = 24 u", ""),
    ("  1 week = 7 dagen     1 jaar = 12 maanden", ""),
    ("  Een uur heeft 60 minuten, geen 100!", ""),
    ("  135 min = 2 u 15 min  (2 × 60 = 120, en nog 15)", ""),
    ("  Tijdsduur: tel in stapjes tot het volle uur.", ""),
    ("  8.45 u → 9.00 u = 15 min, 9.00 u → 10.20 u = 1 u 20 min, samen 1 u 35 min", ""),
    ("", ""),
    ("KALENDER", "accent"),
    ("  30 dagen: april, juni, september, november. Februari 28 (of 29), de rest 31.", ""),
    ("  Na 7 dagen is het weer dezelfde dag.", ""),
    ("  De 14de eeuw = 1301 tot 1400. 1302 → 13 + 1 = 14de eeuw.", ""),
    ("", ""),
    ("GELD", "accent"),
    ("  1 euro = 100 cent      € 3,45 = 345 cent      275 cent = € 2,75", ""),
    ("  Wisselgeld = wat je betaalt − de prijs.  € 20 − € 12,35 = € 7,65", ""),
    ("  Zo weinig mogelijk stukken: begin met het grootste. € 37 = 20 + 10 + 5 + 2", ""),
    ("  Winst = verkoopprijs − inkoopprijs (per stuk, dan × het aantal).", ""),
    ("  Verlies: je verkoopt goedkoper dan je kocht.", ""),
    ("", ""),
    ("SNELHEID", "accent"),
    ("  afstand = snelheid × tijd      tijd = afstand : snelheid", ""),
    ("  snelheid = afstand : tijd", ""),
    ("  60 km/u = 60 km in 1 uur.  30 min = 0,5 u   15 min = 0,25 u", ""),
    ("  1 m/s = 3,6 km/u   (van km/u naar m/s: : 3,6)", ""),
]

TIJD = Tijd()
GELD = Geld()
SNELHEID = Snelheid()
ALLE = [TIJD, GELD, SNELHEID]
