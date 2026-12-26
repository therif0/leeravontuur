"""Hoofdrekenen: tafels, optellen en aftrekken, × en : met 10/100/1000, verdubbelen en halveren, slim × en : (splitsen).

Elke vraag krijgt een strategie mee die de uitleg stap voor stap toont (compenseren, splitsen, verdubbelen …).
"""

from decimal import Decimal
from fractions import Fraction

from ..getal import decimalen, fmt
from ..klad import DEEL, MAAL, MIN, PLUS, fout_pad, oplossing_van, stap
from ..les import Draai, dichtste
from ..modellen import Oplossing
from ..onderwerp import Onderwerp, Vraag
from ..tekeningen.getallen import Dubbel, Helft, Kikker, Meeuwen
from . import inzicht as I
from .les_regels import MetRegels, maaldeel_soort

D = Decimal


def _f(x):
    return fmt(D(x))


def _fouten(*codes):
    return {c: I.DENKFOUTEN[c] for c in codes}


def _plaats(k):
    return {1: "tientallen", 2: "honderdtallen", 3: "duizendtallen"}.get(k, "cijfers")


# ---- tafels ---------------------------------------------------------------------------

class Tafels(MetRegels, Onderwerp):
    id = "wiskunde.hoofdrekenen.tafels"
    les = {"tafel": ("Een tafel uitrekenen", "9 × 7 = 63"), "rest": ("Delen met rest", "44 : 6 = 7 rest 2"),
           "volgorde": ("De rekenvolgorde", "20 + 3 × 4")}
    steun = {"tafel": "Welke tafel ken je al? Reken van daaruit verder.",
             "rest": "Welk getal van de tafel past er nog net in? Wat blijft er dan over?",
             "namen": "Welke bewerking hoort bij dit woord: +, −, × of : ?",
             "volgorde": "Staan er haakjes? Is er een maal of een gedeeld door?",
             "verhaal": "Zijn er groepjes van evenveel, of wordt er iets verdeeld?"}
    naam = "Maal- en deeltafels"
    spiek_kop = "TAFELS"
    omschrijving = "de tafels, delen met rest, rekenvolgorde"
    denkfouten = {"plus_ipv_maal": "opgeteld in plaats van vermenigvuldigd",
                  "buurtafel": "één stap ernaast in de tafel",
                  "deel_omgekeerd": "vermenigvuldigd in plaats van gedeeld",
                  **_fouten("rest_te_groot", "rest_vergeten", "naam_verward", "rekenvolgorde", "haakjes_vergeten",
                            "verhaal_bewerking")}
    vast = ("tafel", "soort")
    klad = "ja"  # alleen bij uitbreiden (7 × 80) en de rekenvolgorde: een tafel uit het hoofd kent geen klad

    def klad_voor(self, v):
        d = v.data
        if d.get("soort") in I.TAFEL_SOORTEN:
            return "ja" if d["soort"] == "volgorde" else None
        return "ja" if d.get("veelvoud") and not d.get("delen") and d.get("a", 0) > 0 and d.get("b", 0) > 0 else None

    def oplossing(self, v):
        if v.data.get("soort") == "volgorde":
            return I.oplossing_volgorde(v.data, v.antwoord)
        t, m = v.data["a"], v.data["b"]
        return oplossing_van(f"{t} × {m // 10} = {t * m // 10}", f"{t * m // 10} × 10 = {t * m}")

    def maak_met(self, p, rng, data=None):
        soorten = p["soorten"]
        if data and data.get("soort") in soorten:
            soort = data["soort"]
        elif (data and "tafel" in data) or len(soorten) == 1 or rng.random() < 0.55:
            soort = "tafel"
        else:
            soort = rng.choice([s for s in soorten if s != "tafel"])
        if soort == "rest":
            return I.maak_rest(self.id, p["tafels"], p["max_factor"], rng, (data or {}).get("tafel"))
        if soort == "namen":
            return I.maak_namen(self.id, ["product", "quotiënt"], rng)
        if soort == "volgorde":
            return I.maak_volgorde(self.id, p["haakjes"], rng)
        if soort == "verhaal":
            return I.maak_verhaal(self.id, ["×", ":"], rng, (data or {}).get("op"))
        tafel = data["tafel"] if data and "tafel" in data else rng.choice(p["tafels"])
        f = rng.randint(1, p["max_factor"])
        veelvoud = p["veelvoud"] and rng.random() < 0.25
        delen = p["delen"] and rng.random() < 0.4
        a, b = tafel, f * (10 if veelvoud else 1)
        if p["negatief"] and rng.random() < 0.5:
            if rng.random() < 0.5:
                a = -a
            else:
                b = -b
        c = a * b
        d = {"soort": "tafel", "tafel": tafel, "a": a, "b": b, "delen": delen, "veelvoud": veelvoud,
             "onderwerp": f"tafel {tafel}"}
        if delen and b != 0:
            return Vraag(self.id, f"{self.id}:t{tafel}:{c}:{a}", f"{_f(c)} : {_f(a)} =", D(b), data=d)
        links, rechts = (a, b) if rng.random() < 0.5 else (b, a)
        d["links"], d["rechts"] = links, rechts
        return Vraag(self.id, f"{self.id}:t{tafel}:{links}x{rechts}", f"{_f(links)} × {_f(rechts)} =", D(c), data=d)

    def kies_onderwerp(self, gewichten, p, rng):
        opties = [{"tafel": t} for t in p["tafels"]] + [{"soort": s} for s in p["soorten"] if s != "tafel"]
        w = [gewichten.get(f"tafel {o['tafel']}" if "tafel" in o else o["soort"], 1.0) for o in opties]
        return rng.choices(opties, weights=w, k=1)[0]

    def onderwerp_van_sleutel(self, sleutel):
        delen = sleutel.split(":")
        if len(delen) < 3 or delen[0] != self.id:
            return None
        if delen[1] in I.TAFEL_SOORTEN:
            return delen[1]
        return f"tafel {delen[1][1:]}"

    def uitleg(self, v):
        d = v.data
        s = d.get("soort")
        if s == "rest":
            return I.uitleg_rest(d)
        if s == "namen":
            return I.uitleg_namen(d)
        if s == "volgorde":
            return I.uitleg_volgorde(d, v.antwoord)
        if s == "verhaal":
            return [I.UITLEG_OP[d["op"]], f"{d['a']} {d['op']} {d['b']}"]
        a, b = d["a"], d["b"]
        c = a * b
        regels = []
        if d["delen"]:
            regels += [f"{_f(c)} : {_f(a)} = ? Denk: welk getal maal {_f(a)} is {_f(c)}?",
                       f"{_f(a)} × {_f(b)} = {_f(c)}, dus {_f(c)} : {_f(a)} = {_f(b)}."]
        else:
            t, m = abs(a), abs(b)
            if d["veelvoud"]:
                regels.append(f"Reken eerst {t} × {m // 10} = {t * m // 10}, en dan × 10: {t * m}.")
            elif 9 in (t, m):
                n = m if t == 9 else t
                regels.append(f"× 9 = × 10 min één keer: {n} × 10 = {10 * n}, min {n} = {9 * n}.")
            elif 5 in (t, m):
                n = m if t == 5 else t
                regels.append(f"× 5 = de helft van × 10: {n} × 10 = {10 * n}, de helft is {5 * n}.")
            elif m in (2, 4, 8) or t in (2, 4, 8):
                k, n = (m, t) if m in (2, 4, 8) else (t, m)
                keten, x = [str(n)], n
                while k > 1:
                    x, k = 2 * x, k // 2
                    keten.append(str(x))
                regels.append(f"× {abs(b) if m in (2, 4, 8) else abs(a)} = verdubbelen: " + " → ".join(keten) + ".")
            elif m > 1:
                regels.append(f"Ken je {t} × {m - 1} = {t * (m - 1)}? Dan nog {t} erbij: {t * m}.")
            regels.append(f"{_f(d.get('links', a))} × {_f(d.get('rechts', b))} = {_f(c)}")
        if a < 0 or b < 0:
            regels.append("Let op het teken: plus maal min is min, min maal min is plus.")
        return regels

    def tip(self, v):
        d = v.data
        s = d.get("soort")
        if s == "rest":
            return f"Zoek in de tafel van {d['tafel']} het grootste getal dat niet groter is dan {d['n']}."
        if s == "namen":
            return "som = +, verschil = −, product = ×, quotiënt = :"
        if s == "volgorde":
            return "Eerst wat tussen haakjes staat, dan × en :, dan pas + en −."
        if s == "verhaal":
            return "Zijn het groepjes van evenveel (×), of wordt er verdeeld (:)?"
        return "Zoek een tafel die je al kent en reken van daaruit verder." if not d["delen"] else \
            "Delen is omgekeerd vermenigvuldigen: welk getal maal …?"

    def diagnose(self, v, getal):
        d = v.data
        if getal is None or getal == v.antwoord:
            return None
        s = d.get("soort")
        if s == "rest":
            return I.diagnose_rest(d, getal)
        if s == "namen":
            return I.diagnose_namen(d, getal)
        if s == "volgorde":
            return I.diagnose_volgorde(d, getal)
        if s == "verhaal":
            return I.diagnose_verhaal(d, getal)
        a, b = d["a"], d["b"]
        if d["delen"]:
            if getal == a * b * a:
                return "deel_omgekeerd", "Je vermenigvuldigde. Bij delen zoek je: welk getal maal … geeft …?"
            return None
        if getal == a + b:
            return "plus_ipv_maal", f"Je telde op ({_f(a)} + {_f(b)}). Hier moet je vermenigvuldigen."
        if getal in {a * (b + 1), a * (b - 1), (a + 1) * b, (a - 1) * b} and not d["veelvoud"]:
            return "buurtafel", "Bijna! Je zat één stap ernaast in de tafel. Tel nog eens na."
        return None

    def spiekbrief(self):
        return SPIEKBRIEF


# ---- optellen en aftrekken ----------------------------------------------------------------

class PlusMin(Onderwerp):
    id = "wiskunde.hoofdrekenen.plusmin"
    naam = "Optellen en aftrekken"
    spiek_kop = "COMPENSEREN  (een getal dat bijna rond is)"
    omschrijving = "uit het hoofd optellen en aftrekken met strategieën"
    denkfouten = {"compenseren_verkeerd": "bij compenseren de verkeerde kant op verbeterd",
                  "onthouden": "een tiental of honderdtal vergeten (onthouden)",
                  "verkeerde_bewerking": "opgeteld en afgetrokken door elkaar",
                  **_fouten("gelijk_verschil_kant", "naam_verward", "verhaal_bewerking", "welke_manier_fout")}
    vast = ("op", "strategie")
    klad = "ja"
    les = {"compenseren": ("Een getal dat bijna rond is", "347 + 99"),
           "splitsen": ("In stukken", "478 + 256"),
           "schakelen": ("Drie getallen: eerst een rond getal", "37 + 48 + 63"),
           "gelijk_verschil": ("Het verschil blijft gelijk", "74 − 28 = 76 − …")}
    steun = {"compenseren": "Welk rond getal ligt er vlakbij? Wat moet je daarna nog verbeteren?",
             "splitsen": "Splits het tweede getal, en begin met het grootste stuk.",
             "schakelen": "Welke twee getallen geven samen een rond getal? Begin daar.",
             "gelijk_verschil": "Verander allebei de getallen evenveel: dan blijft het verschil gelijk.",
             "welke_manier": "Reken elke berekening na. Welke geeft hetzelfde?",
             "namen": "Welk woord staat er: som of verschil? Welk teken hoort daarbij?",
             "verhaal": "Komt er iets bij, of gaat er iets af?"}

    les_getekend = ("compenseren",)

    def les_tekening(self, v):
        d = v.data
        schaal = Decimal(d["schaal"])
        return Kikker.voor(d["a"], d["b"], d["rond"] / schaal, d["op"] == "+")

    def les_soorten(self, p):
        return ["compenseren", "splitsen", *p.get("handig", ())]

    def les_soort(self, v):
        return v.data["strategie"]

    def les_data(self, soort):
        return {"strategie": soort}

    def les_uitleg(self, v, regels):
        d, s = v.data, v.data["strategie"]
        plus = d["op"] == "+"
        if s == "schakelen":
            return ["Welke twee getallen geven samen een rond getal? Tel die eerst op.", "Tel dan pas het derde getal erbij."]
        if s == "gelijk_verschil":
            a, b, c = d["a"], d["b"], d["c"]
            return [f"{a} wordt {a + c}. Maak {b} evenveel groter.", "Allebei evenveel erbij: het verschil blijft gelijk, en je trekt een rond getal af."]
        if s == "compenseren":
            rond, verschil = (fmt(D(d[k]) / d["schaal"]) for k in ("rond", "verschil"))
            return [f"{fmt(D(d['b']))} is bijna {rond}. Reken eerst met dat ronde getal.",
                    f"Je telde {verschil} te veel bij. Trek dat er weer af." if plus else
                    f"Je nam {verschil} te veel weg. Tel dat er weer bij."]
        delen = [fmt(x) for x in _splits(D(d["b"]))]
        if len(delen) == 1:
            return [f"{delen[0]} is maar één stuk: dat kan in één keer."]
        return [f"Splits {fmt(D(d['b']))} in stukken. Begin met het grootste stuk: {delen[0]}.",
                *(f"Dan het volgende stuk: {x}." for x in delen[1:-1]), f"En het laatste stuk: {delen[-1]}."]

    def oplossing(self, v):
        d = v.data
        if d["strategie"] in I.PLUSMIN_SOORTEN:
            return I.oplossing_plusmin(d, v.antwoord)
        a, b, op = D(d["a"]), D(d["b"]), d["op"]
        if d["strategie"] == "compenseren" and "rond" in d:
            rond, verschil = D(d["rond"]) / d["schaal"], D(d["verschil"]) / d["schaal"]
            tussen = a + rond if op == "+" else a - rond
            terug = "−" if op == "+" else "+"
            fout = tussen + verschil if op == "+" else tussen - verschil  # de verkeerde richting
            wat = "aftrekken" if op == "+" else "erbij tellen"
            pad = fout_pad("compenseren_verkeerd", f"Bij compenseren moest je {fmt(verschil)} {wat}, niet omgekeerd.",
                           f"{fmt(a)} {op} {fmt(rond)} = {fmt(tussen)}", f"{fmt(tussen)} {op} {fmt(verschil)} = {fmt(fout)}")
            return oplossing_van(f"{fmt(a)} {op} {fmt(rond)} = {fmt(tussen)}",
                                 f"{fmt(tussen)} {terug} {fmt(verschil)} = {fmt(v.antwoord)}", paden=[pad])
        x, regels = a, []
        for deel in _splits(b):
            nieuw = x + deel if op == "+" else x - deel
            regels.append(f"{fmt(x)} {op} {fmt(deel)} = {fmt(nieuw)}")
            x = nieuw
        return oplossing_van(*regels)

    def maak_met(self, p, rng, data=None):
        op = data["op"] if data and "op" in data else rng.choice("+−")
        handig = p["handig"]
        if data and "strategie" in data:
            strategie = data["strategie"]
        elif handig and rng.random() < 0.4:
            strategie = rng.choice(handig)
        else:
            strategie = rng.choice(["compenseren", "splitsen"])
        if strategie in I.PLUSMIN_SOORTEN:
            return self._maak_handig(strategie, p, rng, (data or {}).get("op"))
        maximum, maal, decimalen = self._vorm(p, rng, (data or {}).get("hoogstens_decimalen"))
        d = {}
        if strategie == "compenseren":
            k = rng.randint(1, max(1, len(str(maximum)) - 2))
            rond = rng.randint(1, 4) * 10 ** k
            verschil = rng.choice([1, 2]) * (1 if rng.random() < 0.7 else 10 ** (k - 1) if k > 1 else 1)
            b = rond - verschil
            if b <= 0:
                b, rond, verschil = 9, 10, 1
            d.update(rond=rond, verschil=verschil)
        else:
            b = rng.choice(self._om_te_splitsen(maximum))
        if op == "+":
            a = rng.randint(max(1, maximum // 20), max(2, maximum - b))
        else:
            a = rng.randint(b + 1, max(b + 2, maximum))
            if p["negatief"] and rng.random() < 0.35:
                a, b = rng.randint(1, max(2, b - 1)), b  # uitkomst onder nul
        if p["negatief"] and op == "+" and rng.random() < 0.3:
            a = -a
        return self._som(strategie, op, a, b, (maximum, maal, decimalen), **d)

    @staticmethod
    def _vorm(p, rng, hoogstens=None):
        """Wat voor getallen (leerlijn, sommen: hoe vaak, het grootste getal, maal, cijfers na de komma). Uit het hoofd kan een kind niet veel cijfers
        tegelijk onthouden: 2 400 = 240 maal 10, en 1,25 = 50 maal 0,025."""
        vormen = [v for v in p["sommen"] if hoogstens is None or v[3] <= hoogstens]
        return vormen[0][1:] if len(vormen) == 1 else rng.choices(vormen, weights=[v[0] for v in vormen])[0][1:]

    @staticmethod
    def _om_te_splitsen(maximum):
        return range(max(11, maximum // 50), max(12, maximum // 3) + 1)

    def _som(self, strategie, op, a, b, vorm, **d):
        """a en b zijn zonder komma: 347 met schaal 100 is 3,47. d = het ronde getal en het verschil, bij compenseren."""
        _, maal, decimalen = vorm
        schaal = 10 ** decimalen
        a, b, d = a * maal, b * maal, {k: x * maal for k, x in d.items()}
        A_, B_, U = D(a) / schaal, D(b) / schaal, D(a + b if op == "+" else a - b) / schaal
        d.update(a=str(A_), b=str(B_), op=op, strategie=strategie, schaal=schaal, vorm_som=list(vorm),
                 onderwerp=f"{'plus' if op == '+' else 'min'} {strategie}")
        return Vraag(self.id, f"{self.id}:{d['onderwerp']}:{fmt(A_)}{op}{fmt(B_)}", f"{fmt(A_)} {op} {fmt(B_)} =",
                     U, data=d)

    def les_speel(self, v, p):
        d, s = v.data, v.data["strategie"]
        if s == "schakelen":
            links, midden, rechts = d["getallen"]
            rand = [n for n in range(11, 90) if n % 10]
            maak = lambda x, m: I.vraag_schakelen_plus(self.id, [x, m, 100 - x], (x, 100 - x))   # noqa: E731
            return ("Zoek eens: welke 2 getallen veranderen altijd samen? Waarom die?",
                    [Draai(rand, links, lambda w: maak(w, midden)), Draai(range(11, 100), midden, lambda w: maak(links, w)),
                     Draai(rand, rechts, lambda w: maak(100 - w, midden))])
        if s == "gelijk_verschil":
            a, b, c, eerste = d["a"], d["b"], d["c"], I.gelijk_verschil_eerste
            bij = {rond - n: n for rond in I.VERSCHIL_ROND for n in (1, 2)}
            return ("Zoek eens: hoeveel komt er bij allebei de getallen bij? Naar welk getal kijk je dan?",
                    [Draai(eerste(b), a, lambda w: I.vraag_gelijk_verschil(self.id, w, b, c)),
                     Draai(sorted(bij), b, lambda w: I.vraag_gelijk_verschil(self.id, dichtste(eerste(w), a), w, bij[w]))])
        if s not in ("compenseren", "splitsen"):
            return None
        op, vorm, onder_nul = d["op"], d.get("vorm_som"), p["negatief"]
        if not vorm:      # een vraag van vóór 1.77.0, uit een reeks die nog liep
            return None
        maximum, maal, decimalen = vorm
        a, b = (int(D(d[k]) * 10 ** decimalen) // maal for k in "ab")
        lees = lambda n: fmt(D(n * maal) / 10 ** decimalen)   # noqa: E731
        rond = {r - n: {"rond": r, "verschil": n} for macht in range(1, max(1, len(str(maximum)) - 2) + 1)
                for r in range(10 ** macht, 5 * 10 ** macht, 10 ** macht) for n in (1, 2, 10 ** (macht - 1), 2 * 10 ** (macht - 1))}

        def eerste(b):
            if op == "+":
                return range(-maximum if onder_nul else max(1, maximum // 20), max(2, maximum - b) + 1)
            return range(1 if onder_nul else b + 1, max(b + 2, maximum) + 1)

        def maak(a, b):
            return self._som(s, op, a, b, vorm, **(rond[b] if s == "compenseren" else {}))
        zoek, tweede = (("Zoek eens: verander het tweede getal. Hoeveel moet je op het einde nog verbeteren?", sorted(rond))
                        if s == "compenseren" else
                        ("Zoek eens: wanneer splits je het tweede getal in 3 stukken? En wanneer in minder?", self._om_te_splitsen(maximum)))
        return zoek, [Draai(eerste(b), a, lambda w: maak(w, b), lees(a)),
                      Draai(tweede, b, lambda w: maak(dichtste(eerste(w), a), w), lees(b))]

    def _maak_handig(self, strategie, p, rng, op):
        if strategie == "schakelen":
            return I.maak_schakelen_plus(self.id, rng)
        if strategie == "gelijk_verschil":
            return I.maak_gelijk_verschil(self.id, rng)
        if strategie == "welke_manier":
            return I.maak_welke_plusmin(self.id, rng, op)
        if strategie == "namen":
            v = I.maak_namen(self.id, ["som", "verschil"], rng, p["max"], op)
        else:
            v = I.maak_verhaal(self.id, ["+", "−"], rng, op)
        o = f"{'plus' if v.data['op'] == '+' else 'min'} {strategie}"
        v.data.update(strategie=strategie, onderwerp=o)
        v.sleutel = f"{self.id}:{o}:" + v.sleutel.split(":", 2)[2]
        return v

    def kies_onderwerp(self, gewichten, p, rng):
        opties = [(op, s) for op in "+−" for s in ("compenseren", "splitsen")]
        opties += [(op, s) for s in p["handig"] for op in {"schakelen": "+", "gelijk_verschil": "−"}.get(s, "+−")]
        w = [gewichten.get(f"{'plus' if op == '+' else 'min'} {s}", 1.0) for op, s in opties]
        op, s = rng.choices(opties, weights=w, k=1)[0]
        return {"op": op, "strategie": s}

    def uitleg(self, v):
        d = v.data
        if d["strategie"] in I.PLUSMIN_SOORTEN:
            return I.uitleg_plusmin(d, v.antwoord)
        a, b, op = D(d["a"]), D(d["b"]), d["op"]
        regels = []
        if d["strategie"] == "compenseren" and "rond" in d:
            rond, verschil = D(d["rond"]) / d["schaal"], D(d["verschil"]) / d["schaal"]
            if op == "+":
                regels += [f"Compenseren: {fmt(b)} is bijna {fmt(rond)}.",
                           f"{fmt(a)} + {fmt(rond)} = {fmt(a + rond)}, en dan {fmt(verschil)} eraf: {fmt(a + b)}."]
            else:
                regels += [f"Compenseren: {fmt(b)} is bijna {fmt(rond)}.",
                           f"{fmt(a)} − {fmt(rond)} = {fmt(a - rond)}, en dan {fmt(verschil)} erbij: {fmt(a - b)}."]
        else:
            delen = _splits(b)
            x, stappen = a, []
            for deel in delen:
                x = x + deel if op == "+" else x - deel
                stappen.append(f"{op} {fmt(deel)} = {fmt(x)}")
            regels += [f"Splitsen: {fmt(b)} = " + " + ".join(fmt(dd) for dd in delen) + ".",
                       f"{fmt(a)} " + ", ".join(stappen) + "."]
        if v.antwoord < 0 or a < 0:
            regels.append("Op de getallenlijn: onder nul tel je verder naar links.")
        return regels

    def tip(self, v):
        if v.data["strategie"] in I.PLUSMIN_SOORTEN:
            return I.tip_plusmin(v.data)
        if v.data["strategie"] == "compenseren":
            return "Maak er eerst een rond getal van, en verbeter daarna."
        return "Splits het tweede getal in stukken, en begin met het grootste stuk."

    def diagnose(self, v, getal):
        d = v.data
        if getal is None or getal == v.antwoord:
            return None
        if d["strategie"] in I.PLUSMIN_SOORTEN:
            return I.diagnose_plusmin(d, getal)
        a, b, op, schaal = D(d["a"]), D(d["b"]), d["op"], d["schaal"]
        if "rond" in d:
            verschil = D(d["verschil"]) / schaal
            if getal - v.antwoord == (2 * verschil if op == "+" else -2 * verschil):
                wat = "aftrekken" if op == "+" else "erbij tellen"
                return ("compenseren_verkeerd",
                        f"Bij compenseren moest je {fmt(verschil)} {wat}, je deed het omgekeerd.")
        if getal == (a - b if op == "+" else a + b):
            return "verkeerde_bewerking", f"Je rekende {'min' if op == '+' else 'plus'}. Kijk goed naar het teken."
        verschil = abs(getal - v.antwoord)
        for k in (1, 2, 3):
            if verschil == 10 ** k:
                return "onthouden", f"Je zit er precies {10 ** k} naast: kijk naar de {_plaats(k)} (onthouden?)."
        return None

    def spiekbrief(self):
        return SPIEKBRIEF


def _splits(b):
    """345 -> [300, 40, 5]; 4,75 -> [4, 0,7, 0,05] (zonder nullen)."""
    b = D(b)
    teken = -1 if b < 0 else 1
    b = abs(b)
    uit = []
    tekst = format(b.normalize(), "f")
    geheel, _, komma = tekst.partition(".")
    for i, c in enumerate(geheel):
        if c != "0":
            uit.append(D(c) * D(10) ** (len(geheel) - i - 1))
    for i, c in enumerate(komma, 1):
        if c != "0":
            uit.append(D(c) * D(10) ** -i)
    return [teken * x for x in uit] or [D(0)]


# ---- × en : met 10, 100, 1000 -------------------------------------------------------------

class MaalDeel10(MetRegels, Onderwerp):
    id = "wiskunde.hoofdrekenen.maaldeel10"
    naam = "× en : met 10, 100, 1000"
    spiek_kop = "× EN : MET 10, 100, 1000"
    omschrijving = "vermenigvuldigen en delen met 10, 100, 1000 (de komma verschuift)"
    denkfouten = {"verkeerde_richting_10": "de komma de verkeerde kant op geschoven",
                  "plaatsen_10": "de komma te ver of te weinig geschoven"}
    vast = ("op", "m")
    les = {"maal": ("Maal 10, 100 of 1000", "4,7 × 100 = 470"), "deel": ("Gedeeld door 10, 100 of 1000", "47 : 10 = 4,7"),
           "klein": ("Met 0,1, 0,01 of 0,001", "47 × 0,1 = 4,7")}
    steun = {"maal": "Hoeveel nullen? Naar welke kant schuift de komma als het getal groter wordt?",
             "deel": "Hoeveel nullen? Naar welke kant schuift de komma als het getal kleiner wordt?",
             "klein": "Met welke som met 10, 100 of 1000 is dit hetzelfde?"}

    def les_soort(self, v):
        return maaldeel_soort(v.data["op"], v.data["m"])

    def les_soorten(self, p):
        return {maaldeel_soort(op, str(m)) for m in p["machten"] for op in "×:"}

    def les_data(self, soort):
        return {"les": soort}

    def maak_met(self, p, rng, data=None):
        machten = [D(str(m)) for m in p["machten"]]  # str: 0.1 uit JSON is een float (D(0.1) is niet precies 0,1)
        les = (data or {}).get("les")                # een voorbeeld in de Leerstof
        for _ in range(200):
            m = D(data["m"]) if data and "m" in data else rng.choice(machten)
            op = data["op"] if data and "op" in data else rng.choice("×:")
            if les and maaldeel_soort(op, m) != les:
                continue
            n = rng.randint(1, 3)
            getal = D(rng.randint(10 ** (n - 1), 10 ** n - 1)).scaleb(-rng.randint(0, p["decimalen"]))
            if getal >= p["max"]:
                continue
            uit = getal * m if op == "×" else getal / m
            if decimalen(uit) > max(p["decimalen"], 0) + (3 if p["decimalen"] else 0):
                continue
            if not p["decimalen"] and uit != uit.to_integral_value():
                continue
            d = {"getal": str(getal), "m": str(m), "op": op, "onderwerp": f"{op} {fmt(m)}"}
            return Vraag(self.id, f"{self.id}:{op}{fmt(m)}:{fmt(getal)}", f"{fmt(getal)} {op} {fmt(m)} =",
                         uit.normalize(), data=d)
        return Vraag(self.id, f"{self.id}:×10:3", "3 × 10 =", D(30), data={"getal": "3", "m": "10", "op": "×",
                                                                          "onderwerp": "× 10"})

    def onderwerp_van_sleutel(self, sleutel):
        # sleutel = id:<op><m>:<getal>, en op kan zelf ':' zijn (id::10:3)
        if not sleutel.startswith(self.id + ":"):
            return None
        rest = sleutel[len(self.id) + 1:]
        if len(rest) < 2:
            return None
        return f"{rest[0]} {rest[1:].split(':')[0]}"

    def _stappen(self, m):
        m = D(m)
        if m >= 1:
            return len(str(int(m))) - 1, True
        return -m.normalize().as_tuple().exponent, False

    def uitleg(self, v):
        d = v.data
        m, op = D(d["m"]), d["op"]
        n, groot = self._stappen(m)
        rechts = (op == "×") == groot
        pl = "plaats" if n == 1 else "plaatsen"
        regels = []
        if not groot:
            regels.append(f"{op} {fmt(m)} is hetzelfde als {'×' if op == ':' else ':'} {10 ** n}.")
        regels.append(f"{op} {fmt(m)}: de komma schuift {n} {pl} naar {'rechts' if rechts else 'links'} "
                      f"(vul aan met nullen als het moet).")
        regels.append(f"{fmt(D(d['getal']))} {op} {fmt(m)} = {fmt(v.antwoord)}")
        return regels

    def tip(self, v):
        return "Hoeveel nullen heeft het getal waarmee je vermenigvuldigt of deelt? Zoveel plaatsen schuift de komma."

    def diagnose(self, v, getal):
        if getal is None or getal == v.antwoord:
            return None
        d = v.data
        g, m = D(d["getal"]), D(d["m"])
        omgekeerd = g / m if d["op"] == "×" else g * m
        if getal == omgekeerd:
            return "verkeerde_richting_10", "Je schoof de komma de verkeerde kant op."
        for k in range(1, 5):
            if getal in (v.antwoord.scaleb(k), v.antwoord.scaleb(-k)):
                return "plaatsen_10", f"De komma staat {k} {'plaats' if k == 1 else 'plaatsen'} verkeerd. Tel de nullen."
        return None

    def spiekbrief(self):
        return SPIEKBRIEF


# ---- verdubbelen en halveren ------------------------------------------------------------------

VOUD = {2: "dubbel", 3: "drievoud", 4: "viervoud", 5: "vijfvoud", 10: "tienvoud"}
WOORD_SOORTEN = ("voud", "van_helft", "van_voud")


class DubbelHelft(Onderwerp):
    id = "wiskunde.hoofdrekenen.dubbelhelft"
    naam = "Verdubbelen en halveren"
    spiek_kop = "VERDUBBELEN EN HALVEREN"
    omschrijving = "het dubbel en de helft uit het hoofd"
    denkfouten = {"helft_dubbel": "het dubbel en de helft verwisseld", "dubbel_onthouden": "een tiental vergeten",
                  "voud_omgekeerd": "bij \"… is de helft (of het drievoud) van …\" het kleine en het grote getal verwisseld"}
    vast = ("soort",)
    klad = "ja"

    les = {"dubbel": ("Het dubbel", "het dubbel van 38"),
           "helft": ("De helft", "de helft van 76"),
           "voud": ("Het drievoud, het viervoud, …", "het drievoud van 24"),
           ("van_helft", "van_voud"): ("Zoek het andere getal", "24 is de helft van …")}
    steun = {"dubbel": "Splits het getal in stukken. Verdubbel elk stuk.",
             "helft": "Splits het getal in stukken die je makkelijk halveert.",
             "voud": "Hoeveel keer neem je het getal? Splits het in handige stukken.",
             "van_helft": "Is het getal dat je zoekt groter of kleiner? Doe dan het dubbel of de helft.",
             "van_voud": "Is het getal dat je zoekt groter of kleiner? Doe dan maal of gedeeld door."}

    les_getekend = ("dubbel", "helft")

    def les_tekening(self, v):
        return (Dubbel if v.data["soort"] == "dubbel" else Helft).voor(Decimal(v.data["getal"]))

    def les_uitleg(self, v, regels):
        s = v.data["soort"]
        if s == "voud":
            return [f"In het woord {VOUD[v.data['f']]} hoor je hoeveel keer."]
        if s == "van_helft":
            return ["Dit is nog maar de helft. Het hele getal is twee keer zo groot."]
        if s == "van_voud":
            return ["Dit getal is al vermenigvuldigd. Reken dus terug: deel."]
        begin = "Het dubbel is twee keer het getal." if s == "dubbel" else "De helft: verdeel in twee gelijke delen."
        if len(regels) < 4:
            return [begin]
        return [begin, "Splits het getal in stukken die je makkelijk " + ("verdubbelt." if s == "dubbel" else "halveert."),
                "Neem " + ("het dubbel" if s == "dubbel" else "de helft") + " van elk stuk.", "Tel de stukken samen."]

    def _woorden(self, p, rng, soort):
        """Rekentaal (1.21): het drievoud van 40, 750 is de helft van …, 120 is het drievoud van …"""
        f = 2 if soort == "van_helft" else rng.choice([x for x in VOUD if soort != "voud" or x > 2])
        return self._woord_vraag(soort, f, rng.choice(self._klein(p, f)))

    @staticmethod
    def _klein(p, f):
        return range(2, max(10, 2 * p["max"] // f) + 1)

    def _woord_vraag(self, soort, f, klein):
        klein = D(klein)
        groot = klein * f
        d = {"soort": soort, "f": f, "klein": str(klein), "onderwerp": soort}
        if soort == "voud":
            return Vraag(self.id, f"{self.id}:voud:{f}:{klein}", f"Het {VOUD[f]} van {fmt(klein)} =", groot, data=d)
        if soort == "van_helft":
            return Vraag(self.id, f"{self.id}:van_helft:{klein}", f"{fmt(klein)} is de helft van …", groot, data=d)
        return Vraag(self.id, f"{self.id}:van_voud:{f}:{groot}", f"{fmt(groot)} is het {VOUD[f]} van …", klein, data=d)

    def oplossing(self, v):
        if v.data["soort"] in WOORD_SOORTEN:
            f, klein = v.data["f"], D(v.data["klein"])
            return oplossing_van(f"{fmt(klein * f)} : {f} = {fmt(klein)}" if v.data["soort"] == "van_voud" else
                                 f"{f} × {fmt(klein)} = {fmt(klein * f)}")
        g = D(v.data["getal"])
        if v.data["soort"] == "dubbel":
            delen = _splits(g)
            if len(delen) == 1:
                return oplossing_van(f"2 × {fmt(g)} = {fmt(2 * g)}")
            return oplossing_van(f"2 × {fmt(g)} = " + " + ".join(f"2 × {fmt(x)}" for x in delen) + " = "
                                 + " + ".join(fmt(2 * x) for x in delen) + f" = {fmt(2 * g)}")
        tientallen = int(g) // 10 * 10
        if (tientallen // 10) % 2 and tientallen:
            tientallen -= 10
        rest = g - tientallen
        if not tientallen or not rest:
            return oplossing_van(f"{fmt(g)} : 2 = {fmt(g / 2)}")
        t = D(tientallen)
        return oplossing_van(f"{fmt(g)} : 2 = {fmt(t)} : 2 + {fmt(rest)} : 2 = {fmt(t / 2)} + {fmt(rest / 2)} = "
                             f"{fmt(g / 2)}")

    def maak_met(self, p, rng, data=None):
        soort = self.soort(p, rng, data)
        if soort in WOORD_SOORTEN:
            return self._woorden(p, rng, soort)
        schaal = 10 ** p["decimalen"]
        n = rng.randint(max(11, p["max"] // 20), p["max"])
        getal = D(n) / schaal if p["decimalen"] and rng.random() < 0.5 else D(n)
        if soort == "helft" and not p["decimalen"] and getal % 2:
            getal += 1
        return self._getal_vraag(soort, getal)

    def les_speel(self, v, p):
        s, d = v.data["soort"], v.data
        if s in WOORD_SOORTEN:
            f, klein = d["f"], int(d["klein"])
            maak = lambda f, k: self._woord_vraag(s, f, k)   # noqa: E731
            if s == "van_helft":
                return ("Zoek eens: is de uitkomst altijd groter dan het getal dat er staat?",
                        [Draai(self._klein(p, 2), klein, lambda w: maak(2, w))])
            vouden = tuple(x for x in VOUD if s == "van_voud" or x > 2)
            if s == "voud":
                return ("Zoek eens: vind 2 keer dezelfde uitkomst, met een ander woord.",
                        [Draai(vouden, f, lambda w: maak(w, dichtste(self._klein(p, w), klein)), VOUD[f]),
                         Draai(self._klein(p, f), klein, lambda w: maak(f, w))])
            return ("Zoek eens: bij welk woord is de uitkomst het kleinst?",
                    [Draai([f * k for k in self._klein(p, f)], f * klein, lambda w: maak(f, w // f)),
                     Draai(vouden, f, lambda w: maak(w, dichtste(self._klein(p, w), D(f * klein) / w)), VOUD[f])])
        getal, laag = D(d["getal"]), max(11, p["max"] // 20)
        schaal, stap = 10 ** p["decimalen"] if getal % 1 else 1, 2 if s == "helft" and not p["decimalen"] else 1
        if schaal == 1:     # een kommagetal komt soms rond uit: 5000 honderdsten = 50
            laag = -(-laag // 10 ** p["decimalen"])
        waarden = range(laag + laag % stap, p["max"] + 1, stap)
        if schaal > 1:      # een kommagetal blijft er een: gehele getallen hebben hun eigen rij
            waarden = [D(n) / schaal for n in waarden if n % schaal]
        return ("Zoek eens: wanneer is het dubbel van de losse stukjes 10 of meer?" if s == "dubbel" else
                "Zoek eens: wanneer moet je een staaf breken, en wanneer niet?",
                [Draai(waarden, getal, lambda w: self._getal_vraag(s, D(w)))])

    def _getal_vraag(self, soort, getal):
        uit = getal * 2 if soort == "dubbel" else getal / 2
        d = {"getal": str(getal), "soort": soort, "onderwerp": soort}
        tekst = f"Het dubbel van {fmt(getal)} =" if soort == "dubbel" else f"De helft van {fmt(getal)} ="
        return Vraag(self.id, f"{self.id}:{soort}:{fmt(getal)}", tekst, uit.normalize(), data=d)

    def uitleg(self, v):
        if v.data["soort"] in WOORD_SOORTEN:
            f, klein, groot = v.data["f"], fmt(D(v.data["klein"])), fmt(D(v.data["klein"]) * v.data["f"])
            if v.data["soort"] == "voud":
                return [f"Het {VOUD[f]} = {f} keer zoveel: {f} × {klein} = {groot}."]
            if v.data["soort"] == "van_helft":
                return [f"{klein} is maar de helft: het getal dat je zoekt, is groter.",
                        f"2 × {klein} = {groot}. Lees na: {klein} is de helft van {groot}."]
            return [f"{groot} is al {f} keer zoveel: het getal dat je zoekt, is kleiner.",
                    f"{groot} : {f} = {klein}. Lees na: {groot} is het {VOUD[f]} van {klein}."]
        g = D(v.data["getal"])
        if v.data["soort"] == "dubbel":
            delen = _splits(g)
            return ["Splits en verdubbel elk deel: " + ", ".join(f"dubbel van {fmt(x)} = {fmt(2 * x)}" for x in delen)
                    + ".", f"Samen: {fmt(2 * g)}."]
        geheel = int(g)
        tientallen = geheel // 10 * 10
        if (tientallen // 10) % 2 and tientallen:
            tientallen -= 10
        rest = g - tientallen
        return [f"Splits {fmt(g)} in {fmt(D(tientallen))} en {fmt(rest)} (twee getallen die je makkelijk halveert).",
                f"De helft van {fmt(D(tientallen))} = {fmt(D(tientallen) / 2)}, de helft van {fmt(rest)} = "
                f"{fmt(rest / 2)}. Samen: {fmt(g / 2)}."]

    def tip(self, v):
        if v.data["soort"] == "voud":
            return f"Het {VOUD[v.data['f']]} van een getal is {v.data['f']} keer dat getal."
        if v.data["soort"] in WOORD_SOORTEN:
            return "Is het getal dat je zoekt groter of kleiner? Zet je antwoord daarna in de zin: klopt het?"
        return "Splits het getal in stukken die je makkelijk verdubbelt of halveert."

    def diagnose(self, v, getal):
        if getal is None or getal == v.antwoord:
            return None
        if v.data["soort"] in WOORD_SOORTEN:
            f, klein = v.data["f"], D(v.data["klein"])
            if v.data["soort"] == "van_helft" and getal == klein / 2:
                return "voud_omgekeerd", f"Je nam de helft van {fmt(klein)}. Maar {fmt(klein)} is zelf de helft: zoek het grote getal."
            if v.data["soort"] == "van_voud" and getal == klein * f * f:
                return "voud_omgekeerd", f"{fmt(klein * f)} is zelf het {VOUD[f]}: zoek het kleine getal."
            return None
        g = D(v.data["getal"])
        if getal == (g / 2 if v.data["soort"] == "dubbel" else g * 2):
            return "helft_dubbel", "Je nam de helft in plaats van het dubbel (of omgekeerd)."
        if abs(getal - v.antwoord) in (10, 100):
            return "dubbel_onthouden", "Je zit er precies 10 of 100 naast: vergat je iets te onthouden?"
        return None

    def spiekbrief(self):
        return SPIEKBRIEF


# ---- slim × en : (splitsen) ----------------------------------------------------------------

class Splitsen(Onderwerp):
    """91 : 7 = 70 : 7 + 21 : 7 = 10 + 3 = 13. Het klad is verplicht: het gaat om de aanpak, niet alleen de uitkomst."""
    id = "wiskunde.hoofdrekenen.splitsen"
    naam = "Slim × en : (splitsen)"
    spiek_kop = "SPLITSEN"
    omschrijving = "× en : met splitsen in handige stukken, en compenseren (99 × 6)"
    denkfouten = {"split_deel_vergeten": "bij splitsen een stuk vergeten",
                  "split_niet_gedeeld": "bij splitsen een stuk niet gedeeld of vermenigvuldigd",
                  "compenseren_richting": "bij compenseren de verkeerde kant op verbeterd",
                  "compenseren_te_weinig": "bij compenseren maar 1 keer verbeterd in plaats van × het getal",
                  **_fouten("handig_deling_vergeten", "maal_klein_omgekeerd", "welke_manier_fout")}
    klad = "verplicht"
    vast = ("soort",)
    les = {"maal_splitsen": ("Splitsen bij ×", "14 × 7"),
           "deel_splitsen": ("Splitsen bij :", "91 : 7"),
           "maal_compenseren": ("Een getal dat bijna rond is", "99 × 6"),
           "maal_handig": ("Handig vermenigvuldigen", "18 × 5"),
           "schakelen": ("Drie getallen: eerst een rond getal", "4 × 17 × 25")}
    les_getekend = ("deel_splitsen",)
    steun = {"maal_splitsen": "Splits in handige stukken, en vermenigvuldig elk stuk.",
             "deel_splitsen": "Zoek eerst een tafel met een 0. Wat blijft er over?",
             "maal_compenseren": "Welk rond getal ligt er vlakbij? Hoeveel keer moet er daarna iets af?",
             "maal_handig": "Reken eerst met een getal dat makkelijker is. Wat moet je daarna nog doen?",
             "schakelen": "Welke twee getallen geven samen een rond getal? Begin daar.",
             "welke_manier": "Reken elke berekening na. Welke geeft hetzelfde?"}

    def les_tekening(self, v):
        return Meeuwen.voor(int(v.data["a"]), int(v.data["f"]))

    def maak_met(self, p, rng, data=None):
        soort = data["soort"] if data and data.get("soort") in p["soorten"] else rng.choice(p["soorten"])
        if soort == "maal_handig":
            return I.maak_maal_handig(self.id, p["handig_factoren"], rng)
        if soort == "schakelen":
            return I.maak_schakelen_maal(self.id, rng)
        if soort == "welke_manier":
            return I.maak_welke_maal(self.id, rng)
        if soort == "deel_splitsen":
            for _ in range(50):
                d = rng.randint(3, p["deler_max"])
                q_max = min(99, p["deeltal_max"] // d)
                if q_max >= 11:
                    break
            a, f = D(rng.choice(self._deeltallen(p, d)) if q_max >= 11 else 13 * d), D(d)
        elif soort == "maal_compenseren":
            n = rng.choice(p["compenseer"])
            f = D(rng.randint(3, 9))
            a = D(n)
        else:
            soort = "maal_splitsen"
            f = D(rng.randint(3, 9))
            if p["te_te"] and rng.random() < 0.3:  # TE × TE (vanaf het 4de): 23 × 14 = 20 × 14 + 3 × 14
                f = D(rng.randint(11, 19))
                a = D(rng.choice([x for x in range(21, 100) if x % 10]))
            elif p["komma"] and rng.random() < 0.4:
                a = D(rng.choice([x for x in range(11, 100) if x % 10])) / 10   # 2,4
            else:
                a = D(rng.choice([x for x in range(11, max(12, p["groot"]) + 1) if x % 10]))
        return self._vraag(soort, a, f)

    @staticmethod
    def _deeltallen(p, d):
        """Wat je door d deelt, met een uitkomst tussen 11 en 99. Niet als die zelf in de splitsing staat (125 : 5 = 100 : 5 + 25 : 5
        verklapt 25)."""
        q_max = min(99, p["deeltal_max"] // d)
        return tuple(d * q for q in range(11, q_max + 1) if q % 10 and d * (q % 10) != q)

    def _vraag(self, soort, a, f):
        a, f = D(a), D(f)
        if soort == "deel_splitsen":
            q, op = int(a / f), ":"
            antwoord, delen = D(q), [f * (q // 10) * 10, f * (q % 10)]  # een tafel met een 0, en de rest
        else:
            op, antwoord = "×", a * f
            delen = [a + 1, D(1)] if soort == "maal_compenseren" else _splits(a)   # 99 = 100 − 1
        d_ = {"soort": soort, "a": str(a), "f": str(f), "op": op, "delen": [str(x) for x in delen], "onderwerp": soort}
        return Vraag(self.id, f"{self.id}:{soort}:{fmt(a)}{op}{fmt(f)}", f"{fmt(a)} {op} {fmt(f)} =", antwoord,
                     data=d_)

    def les_speel(self, v, p):
        s, d = self.les_soort(v), v.data
        if s == "schakelen":
            return "Zoek eens: welke 2 getallen neem je altijd eerst samen? Waarom die?", self._speel_schakelen(d)
        if s == "maal_handig":
            return ("Zoek eens: wat verandert er in de stappen als je het tweede getal verandert?",
                    self._speel_paar(s, d["a"], d["f"], I.handige_getallen, tuple(sorted(p["handig_factoren"], key=float))))
        if s not in ("deel_splitsen", "maal_splitsen", "maal_compenseren"):
            return None
        a, f = D(d["a"]), D(d["f"])
        cijfers = tuple(D(x) for x in range(3, 10))
        if s == "deel_splitsen":
            delers = tuple(D(x) for x in range(3, p["deler_max"] + 1) if self._deeltallen(p, x))
            return ("Zoek eens: vind 2 delingen met dezelfde uitkomst.",
                    self._speel_paar(s, a, f, lambda x: tuple(D(w) for w in self._deeltallen(p, int(x))), delers))
        if s == "maal_compenseren":
            return ("Zoek eens: hoeveel gaat er op het einde af? Hangt dat af van het eerste of van het tweede getal?",
                    self._speel_paar(s, a, f, lambda _: tuple(D(n) for n in p["compenseer"]), cijfers))
        schaal = 10 if a != a.to_integral_value() else 1
        eerste = tuple(D(x) / schaal for x in range(11, (99 if schaal > 1 or f > 10 else max(12, p["groot"])) + 1) if x % 10)
        return ("Zoek eens: wanneer heb je 3 stukken nodig, en wanneer 2?" if eerste[-1] > 100 else
                "Zoek eens: welk getal verandert maar één stuk, en welk getal verandert ze allebei?",
                self._speel_paar(s, a, f, lambda _: eerste, tuple(D(x) for x in range(11, 20)) if f > 10 else cijfers))

    def _speel_paar(self, soort, a, f, eerste, tweede):
        """Twee getallen: eerste(f) = wat er bij f vooraan past. Verandert f, dan schuift a mee naar het dichtste getal dat uitkomt."""
        maak = (lambda x, y: I.vraag_maal_handig(self.id, x, y)) if soort == "maal_handig" else (lambda x, y: self._vraag(soort, x, y))
        return [Draai(eerste(f), a, lambda x: maak(x, f)), Draai(tweede, f, lambda y: maak(dichtste(eerste(y), a), y))]

    def _speel_schakelen(self, d):
        """Het middelste getal verandert alleen, de 2 andere samen: anders is het product van dat paar niet meer rond."""
        links, midden, rechts = d["getallen"]
        paren = tuple(sorted({*I.RONDE_PAREN, *(p[::-1] for p in I.RONDE_PAREN)}))
        paar = lambda getal: Draai(paren, (links, rechts), lambda p: I.vraag_schakelen_maal(   # noqa: E731
            self.id, [p[0], midden, p[1]], sorted(p)), str(getal))
        return [paar(links), Draai(I.SCHAKEL_MIDDEN, midden, lambda m: I.vraag_schakelen_maal(self.id, [links, m, rechts], d["paar"])),
                paar(rechts)]

    def kies_onderwerp(self, gewichten, p, rng):
        w = [gewichten.get(s, 1.0) for s in p["soorten"]]
        return {"soort": rng.choices(p["soorten"], weights=w, k=1)[0]}

    @staticmethod
    def _getallen(v):
        d = v.data
        return d["soort"], D(d["a"]), D(d["f"]), [D(x) for x in d["delen"]]

    def oplossing(self, v):
        if v.data["soort"] in I.SPLITS_SOORTEN:
            return I.oplossing_splits(v.data, v.antwoord)
        soort, a, f, delen = self._getallen(v)
        if soort == "deel_splitsen":
            q = [x / f for x in delen]
            reken = (f"{fmt(a)} : {fmt(f)} = {fmt(delen[0])} : {fmt(f)} + {fmt(delen[1])} : {fmt(f)} = "
                     f"{fmt(q[0])} + {fmt(q[1])} = {fmt(sum(q))}")
            waarom = (f"{fmt(delen[0])} : {fmt(f)} = {fmt(q[0])}, want {fmt(f)} × {fmt(q[0])} = {fmt(delen[0])}. "
                      f"En {fmt(delen[1])} : {fmt(f)} = {fmt(q[1])}.")
            paden = [fout_pad("split_niet_gedeeld", f"Je deelde {fmt(delen[1])} niet door {fmt(f)}.",
                              f"{fmt(delen[0])} : {fmt(f)} + {fmt(delen[1])} = {fmt(q[0] + delen[1])}")]
        elif soort == "maal_compenseren":
            rond, c = delen
            reken = (f"{fmt(a)} × {fmt(f)} = {fmt(rond)} × {fmt(f)} − {fmt(c)} × {fmt(f)} = "
                     f"{fmt(rond * f)} − {fmt(c * f)} = {fmt(a * f)}")
            waarom = f"{fmt(a)} is {fmt(c)} minder dan {fmt(rond)}: reken {fmt(rond)} × {fmt(f)}, en neem er {fmt(c)} × {fmt(f)} af."
            paden = [fout_pad("compenseren_richting", "Je telde erbij, maar je moet er iets af: het getal was kleiner dan "
                              f"{fmt(rond)}.", f"{fmt(rond)} × {fmt(f)} + {fmt(c * f)} = {fmt(rond * f + c * f)}")]
        else:
            delen_x = [x * f for x in delen]
            reken = (f"{fmt(a)} × {fmt(f)} = " + " + ".join(f"{fmt(x)} × {fmt(f)}" for x in delen) + " = "
                     + " + ".join(fmt(x) for x in delen_x) + f" = {fmt(a * f)}")
            waarom = "Elk stuk × " + fmt(f) + ": " + ", ".join(f"{fmt(x)} × {fmt(f)} = {fmt(x * f)}" for x in delen) + "."
            paden = [fout_pad("split_niet_gedeeld", f"Je vermenigvuldigde {fmt(delen[-1])} niet met {fmt(f)}.",
                              f"{fmt(delen_x[0])} + {fmt(delen[-1])} = {fmt(delen_x[0] + delen[-1])}")] if len(delen) == 2 else []
        return Oplossing([stap(reken, hint=self.tip(v), waarom=waarom)], paden)

    def tip(self, v):
        if v.data["soort"] in I.SPLITS_SOORTEN:
            return I.tip_splits(v.data)
        soort, a, f, delen = self._getallen(v)
        if soort == "deel_splitsen":
            return f"Splits {fmt(a)} in een getal uit de tafel van {fmt(f)} met een 0 erachter, en de rest. Deel dan elk stuk door {fmt(f)}."
        if soort == "maal_compenseren":
            return f"{fmt(a)} is bijna {fmt(delen[0])}. Reken eerst {fmt(delen[0])} × {fmt(f)}, en verbeter dan."
        if a != a.to_integral_value():
            return f"Splits {fmt(a)} in een heel getal en de rest achter de komma, en vermenigvuldig elk stuk met {fmt(f)}."
        return (f"Splits {fmt(a)} in {'honderdtallen, ' if a >= 100 else ''}tientallen en eenheden, en vermenigvuldig "
                f"elk stuk met {fmt(f)}.")

    def uitleg(self, v):
        if v.data["soort"] in I.SPLITS_SOORTEN:
            return I.uitleg_splits(v.data, v.antwoord)
        opl = self.oplossing(v)
        return [opl.stappen[0].reken, opl.stappen[0].waarom]

    def klad_klaar(self, v, regels):
        """Is er een splitsing (of compensatie) te zien? Elke splitsing telt (49 + 42 net zo goed als 70 + 21); een
        rekenfout erin mag: dan kijkt het nakijken (met een tweede kans) het antwoord gewoon na."""
        soort, a, f, delen = self._getallen(v)
        op = DEEL if soort == "deel_splitsen" else MAAL
        F, stukken = Fraction(f), 0
        for r in regels:
            if not r or not r.leesbaar:
                continue
            for s in r.schakels:
                if F not in s.operanden:
                    continue
                if s.ops.count(op) >= 2:
                    return True, ""
                if soort == "maal_compenseren" and op in s.ops and (MIN in s.ops or PLUS in s.ops):
                    return True, ""
                if s.ops == [op] and Fraction(a) not in s.operanden:
                    stukken += 1
        if stukken >= (1 if soort == "maal_compenseren" else 2):
            return True, ""
        if soort == "maal_compenseren":
            return False, f"Laat in je klad zien hoe je compenseert: begin met {fmt(delen[0])} × {fmt(f)}."
        return False, f"Laat in je klad zien hoe je splitst: in welke stukken verdeel je {fmt(a)}? (Tab = klad)"

    def diagnose(self, v, getal):
        if getal is None or getal == v.antwoord:
            return None
        if v.data["soort"] in I.SPLITS_SOORTEN:
            return I.diagnose_splits(v.data, getal)
        soort, a, f, delen = self._getallen(v)
        if soort == "deel_splitsen":
            q = [x / f for x in delen]
            if getal in q:
                return ("split_deel_vergeten", f"Je deelde maar één stuk. {fmt(delen[0])} : {fmt(f)} en "
                                               f"{fmt(delen[1])} : {fmt(f)}: tel ze allebei op.")
            if getal in (q[0] + delen[1], q[1] + delen[0]):
                return "split_niet_gedeeld", f"Je deelde niet elk stuk door {fmt(f)}."
        elif soort == "maal_compenseren":
            rond, c = delen
            if getal == rond * f + c * f:
                return "compenseren_richting", f"{fmt(a)} is kleiner dan {fmt(rond)}: je moet er iets af doen, niet bij."
            if getal == rond * f - c:
                return ("compenseren_te_weinig", f"Je nam er maar {fmt(c)} af, maar je rekende {fmt(f)} keer te veel: "
                                                 f"neem er {fmt(c)} × {fmt(f)} af.")
        else:
            x = [d * f for d in delen]
            if len(delen) >= 2 and getal in (x[0], sum(x[:-1])):
                return "split_deel_vergeten", "Je vergat een stuk: vermenigvuldig elk stuk en tel ze allemaal op."
            if len(delen) >= 2 and getal == sum(x[:-1]) + delen[-1]:
                return "split_niet_gedeeld", f"Je vermenigvuldigde {fmt(delen[-1])} niet met {fmt(f)}."
        return None

    def spiekbrief(self):
        return SPIEKBRIEF


SPIEKBRIEF = [
    ("Slimme trucjes voor hoofdrekenen", "accent"),
    ("", ""),
    *I.SPIEKBRIEF,
    ("", ""),
    ("COMPENSEREN  (een getal dat bijna rond is)", "accent"),
    ("  47 + 99  = 47 + 100 − 1  = 146", ""),
    ("  523 − 198 = 523 − 200 + 2 = 325", ""),
    ("", ""),
    ("SPLITSEN", "accent"),
    ("  347 + 285 = 347 + 200 + 80 + 5 = 632", ""),
    ("  14 × 7 = 10 × 7 + 4 × 7 = 70 + 28 = 98", ""),
    ("  91 : 7 = 70 : 7 + 21 : 7 = 10 + 3 = 13   (70: de tafel van 7 met een 0)", ""),
    ("  99 × 6 = 100 × 6 − 1 × 6 = 600 − 6 = 594   (compenseren)", ""),
    ("", ""),
    ("TAFELS", "accent"),
    ("  × 9  = × 10 en dan één keer eraf:  9 × 7 = 70 − 7 = 63", ""),
    ("  × 5  = de helft van × 10:          5 × 8 = 80 : 2 = 40", ""),
    ("  × 4  = twee keer verdubbelen:       4 × 6 → 12 → 24", ""),
    ("  7 × 80 = 7 × 8 = 56, en dan × 10 = 560", ""),
    ("  Delen = omgekeerd vermenigvuldigen: 56 : 7 = ? → 7 × 8 = 56, dus 8", ""),
    ("", ""),
    ("× EN : MET 10, 100, 1000", "accent"),
    ("  × 10 : de komma 1 plaats naar rechts   3,5 × 10 = 35", ""),
    ("  : 100: de komma 2 plaatsen naar links  35 : 100 = 0,35", ""),
    ("  × 0,1 is hetzelfde als : 10", "dim"),
    ("", ""),
    ("VERDUBBELEN EN HALVEREN", "accent"),
    ("  dubbel van 37 = dubbel van 30 + dubbel van 7 = 60 + 14 = 74", ""),
    ("  helft van 74 = helft van 60 + helft van 14 = 30 + 7 = 37", ""),
    ("  drievoud = 3 keer · viervoud = 4 keer · vijfvoud = 5 keer · tienvoud = 10 keer", ""),
    ("  Pas op! 750 is de helft van …: 750 is al de helft, dus 2 × 750 = 1500", ""),
    ("  120 is het drievoud van …: 120 is al 3 keer zoveel, dus 120 : 3 = 40", ""),
    ("", ""),
    ("NEGATIEVE GETALLEN", "accent"),
    ("  −3 + 5 = 2   (op de getallenlijn 5 naar rechts)", ""),
    ("  plus maal min = min, min maal min = plus", "dim"),
]

TAFELS = Tafels()
PLUSMIN = PlusMin()
MAALDEEL10 = MaalDeel10()
DUBBELHELFT = DubbelHelft()
SPLITSEN = Splitsen()
ALLE = [TAFELS, PLUSMIN, MAALDEEL10, DUBBELHELFT, SPLITSEN]
