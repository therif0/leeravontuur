"""Frans › Woordenschat › De getallen tot 100 (F2, 0.67; werk/afgewerkt/frans/woordenschat.md). Zonder curses.

In België: septante (70), quatre-vingts (80), nonante (90). De vormen van Frankrijk (soixante-dix, quatre-vingt-dix)
zijn ook juist, met een opmerking (de ontwikkelaar, 13/12: "Belgisch, maar leg uit wat de Franse buren doen").
Vier vormen: lees_kies / lees_typ ("quarante-sept" → 47) en schrijf_kies / schrijf_typ (47 → "quarante-sept").
Bij typen tellen een spatie en een streepje hetzelfde (dix sept is juist, met een opmerking: met een streepje), en
"vingt-et-un" (de nieuwe spelling, alles met streepjes) is ook juist.
De herhaalbak onthoudt het getal ("fg/47"), niet de vorm.
"""

import re

from ..modellen import meerkeuze
from ..onderwerp import Onderwerp, Vraag
from . import accenten as A
from . import consignes as C
from . import taalniveau as T
from .woordenschat import JAAR_NAAM, TEKST as TEKST_WOORDEN, accenten_tellen, plaatsen

PREFIX = "fg"
EENHEDEN = ("zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize dix-sept "
            "dix-huit dix-neuf").split()
TIENTALLEN = {2: "vingt", 3: "trente", 4: "quarante", 5: "cinquante", 6: "soixante", 7: "septante",
              8: "quatre-vingt", 9: "nonante"}
# 14 en 40, 13 en 30 … (de -ze van 11–16 en de -ante van de tientallen); 2 en 12 (deux, douze)
VERWAR = {14: 40, 40: 14, 13: 30, 30: 13, 15: 50, 50: 15, 16: 60, 60: 16, 12: 2, 2: 12, 6: 16, 3: 13, 4: 14, 5: 15}

DENKFOUTEN = {
    "fr_accent": "een accent vergeten of verkeerd (ecole in plaats van école)",
    "fr_getal_omgedraaid": "het getal omgedraaid zoals in het Nederlands (zevenenveertig → 74)",
    "fr_getal_tien": "11–16 en de tientallen verward (quatorze = 14, quarante = 40)",
    "fr_getal_et": "et vergeten bij 21, 31 … 71 (vingt-un) of et gezet waar het niet hoort",
    "fr_getal_80": "de s van quatre-vingts vergeten, of gezet bij 81–99",
    "fr_getal_ander": "een ander getal",
}
TEKST = {
    "fr_accent": TEKST_WOORDEN["fr_accent"],
    "fr_getal_omgedraaid": "In het Frans zeg je eerst het tiental, dan de eenheid: 47 = quarante-sept (veertig-zeven).",
    "fr_getal_tien": "Let op: -ze is een getal van 11 tot 16 (quatorze); -ante of -ente is een tiental (quarante).",
    "fr_getal_et": "Bijna! Alleen 21, 31, 41, 51, 61 en 71 krijgen et: vingt et un. De andere krijgen een streepje.",
    "fr_getal_80": "Bijna! Alleen 80 krijgt een s: quatre-vingts. Vanaf 81 niet meer: quatre-vingt-un.",
}


def belgisch(n):
    """Het getal in het Frans, zoals in België (septante, quatre-vingts, nonante)."""
    if n < 20:
        return EENHEDEN[n]
    if n == 100:
        return "cent"
    t, e = divmod(n, 10)
    if e == 0:
        return "quatre-vingts" if t == 8 else TIENTALLEN[t]
    if e == 1 and t != 8:
        return f"{TIENTALLEN[t]} et un"
    return f"{TIENTALLEN[t]}-{EENHEDEN[e]}"


def frankrijk(n):
    """Zoals in Frankrijk (soixante-dix, quatre-vingt-dix), of None als het hetzelfde is als in België."""
    t, e = divmod(n, 10)
    if t == 7:
        return "soixante et onze" if e == 1 else f"soixante-{EENHEDEN[10 + e]}"
    if t == 9:
        return f"quatre-vingt-{EENHEDEN[10 + e]}"
    return None


def sleutel(tekst):
    """Om te vergelijken: kleine letters, spaties en streepjes tellen hetzelfde."""
    return re.sub(r"[\s-]+", "-", A.normaal(tekst).strip(" -"))


def _alle_vormen():
    """sleutel -> (getal, soort): "be" (België), "fr" (Frankrijk); zonder en met accenten."""
    uit = {}
    for n in range(101):
        for v, soort in ((belgisch(n), "be"), (frankrijk(n), "fr")):
            if v:
                uit.setdefault(sleutel(v), (n, soort))
    return uit


VORMEN = _alle_vormen()
VORMEN_ZONDER_ACCENT = {A.zonder_accent(k): w for k, w in VORMEN.items()}


def lees_getal(tekst):
    """Welk getal is dit Franse woord (België of Frankrijk), of None."""
    k = sleutel(tekst)
    gevonden = VORMEN.get(k) or VORMEN_ZONDER_ACCENT.get(A.zonder_accent(k))
    return gevonden[0] if gevonden else None


def omgedraaid(n):
    """47 → 74 (het Nederlands zegt eerst de eenheid: zevenenveertig), of None."""
    t, e = divmod(n, 10)
    return e * 10 + t if 20 <= n < 100 and e and e != t else None


class Getallen(Onderwerp):
    id = "frans.woordenschat.getallen"
    naam = "De getallen tot 100"
    omschrijving = "de getallen tot 100 in het Frans, zoals in België (septante, nonante)"
    denkfouten = DENKFOUTEN
    leerstof_tijdens_vraag = False   # de tabel verklapt het antwoord

    jaar_namen = JAAR_NAAM

    # ---- kiezen ----------------------------------------------------------------------------------------------------
    @staticmethod
    def getallen(p):
        return list(range(p["tot"] + 1)) + [n for n in p.get("ook", []) if n > p["tot"]]

    @staticmethod
    def gewicht(n, p):
        return 2.0 if n > p["nieuw_vanaf"] else 1.0   # wat nieuw is, vaker

    def kies_onderwerp(self, gewichten, p, rng):
        ns = self.getallen(p)
        groepen = [f"{PREFIX}/{n}" for n in ns]
        g = [gewichten.get(x, 1.0) * self.gewicht(n, p) for x, n in zip(groepen, ns)]
        return {"onderwerp": rng.choices(groepen, weights=g, k=1)[0]}

    def onderwerp_van_sleutel(self, sleutel_):
        delen = sleutel_.split(":", 1)
        return delen[1] if len(delen) == 2 and delen[0] == self.id and delen[1].startswith(PREFIX + "/") else None

    def maak_met(self, p, rng, data=None):
        groep = (data or {}).get("onderwerp") or ""
        n = None
        if groep.startswith(PREFIX + "/") and groep.partition("/")[2].isdigit():
            n = int(groep.partition("/")[2])
        if n is None or not 0 <= n <= 100:
            ns = self.getallen(p)
            n = rng.choices(ns, weights=[self.gewicht(x, p) for x in ns], k=1)[0]
        return self.vraag(n, rng.choice(p["vormen"]), rng, p)

    def andere(self, n, rng, p, aantal=3):
        """Foute keuzes: eerst de getallen die je kunt verwarren (omgedraaid, 14 en 40), dan dichtbij."""
        bereik = set(self.getallen(p))
        uit = []
        for m in (omgedraaid(n), VERWAR.get(n)):
            if m is not None and m != n and m not in uit:
                uit.append(m)
        dichtbij = [m for m in (n + 1, n - 1, n + 10, n - 10, n + 2, n - 2, n + 11, n - 11)
                    if m in bereik and m != n and m not in uit]
        rng.shuffle(dichtbij)
        uit += dichtbij
        rest = [m for m in sorted(bereik) if m != n and m not in uit]
        uit += rng.sample(rest, max(0, aantal - len(uit)))
        return uit[:aantal]

    def vraag(self, n, vorm, rng, p):
        v = self._vraag(n, vorm, rng, p)
        woord = belgisch(n)
        if vorm.startswith("lees"):   # de Franse opdracht; het woord krijgt opnieuw de nadruk (#180)
            fr = C.fr("welk_getal", woord)
            return T.zet_talen(v, {"tekst": fr, "nadruk": plaatsen(fr, woord)})
        return T.zet_talen(v, C.fr("hoe_schrijf_je" if vorm == "schrijf_kies" else "in_letters", n))

    def _vraag(self, n, vorm, rng, p):
        d = {"onderwerp": f"{PREFIX}/{n}", "getal": n, "soort": vorm}
        s = f"{self.id}:{PREFIX}/{n}"
        woord = belgisch(n)
        if vorm.startswith("lees"):
            tekst = f"Welk getal is ‘{woord}’?"
            nadruk = plaatsen(tekst, woord)
            if vorm == "lees_kies":
                opties = [str(n)] + [str(m) for m in self.andere(n, rng, p)]
                return Vraag(self.id, s, tekst, str(n), "", d, invoer="meerkeuze", nadruk=nadruk,
                             **{x: y for x, y in meerkeuze(opties, str(n), rng).items() if x != "antwoord"})
            return Vraag(self.id, s, tekst, n, "", d, invoer="getal", nadruk=nadruk)
        tekst = f"Hoe schrijf je {n} in het Frans?"
        if vorm == "schrijf_kies":
            opties = [woord] + [belgisch(m) for m in self.andere(n, rng, p)]
            return Vraag(self.id, s, tekst, woord, "", d, invoer="meerkeuze",
                         **{x: y for x, y in meerkeuze(opties, woord, rng).items() if x != "antwoord"})
        return Vraag(self.id, s, f"Schrijf {n} in letters, in het Frans.", woord, "", d, invoer="frans")

    # ---- nakijken ----------------------------------------------------------------------------------------------------
    def lees_vraag(self, v, tekst):
        if v.invoer in ("meerkeuze", "getal"):
            return super().lees_vraag(v, tekst)
        return A.normaal(tekst) or None

    def nakijken(self, v, getal):
        if v.invoer == "meerkeuze":
            return getal == v.antwoord
        if v.invoer == "getal":
            return getal == v.antwoord
        n = v.data["getal"]
        k = sleutel(getal)
        juist = {sleutel(belgisch(n)), sleutel(belgisch(n).replace(" ", "-"))}
        if frankrijk(n):
            juist |= {sleutel(frankrijk(n)), sleutel(frankrijk(n).replace(" ", "-"))}
        if not accenten_tellen():
            return A.zonder_accent(k) in {A.zonder_accent(x) for x in juist}
        return k in juist

    def bij_juist(self, v, getal):
        """Een opmerking bij een juist antwoord: de vorm van Frankrijk, of een spatie waar een streepje hoort."""
        if v.invoer != "frans":
            return []
        n = v.data["getal"]
        uit = []
        if frankrijk(n) and sleutel(getal) in {sleutel(frankrijk(n)), sleutel(frankrijk(n).replace(" ", "-"))}:
            uit.append(f"Zo zeggen ze het in Frankrijk. In België zeg je {belgisch(n)}.")
        elif A.normaal(getal) not in (belgisch(n), belgisch(n).replace(" ", "-")):
            uit.append(f"Let op de streepjes: {belgisch(n)}.")
        return uit

    def diagnose(self, v, getal):
        if getal is None or self.nakijken(v, getal):
            return None
        n = v.data["getal"]
        if v.invoer == "frans":
            k = sleutel(getal)
            if lees_getal(getal) == n:   # het juiste getal, met een fout accent
                return "fr_accent", TEKST["fr_accent"]
            if n in (21, 31, 41, 51, 61, 71) and k == sleutel(belgisch(n)).replace("-et-un", "-un"):
                return "fr_getal_et", TEKST["fr_getal_et"]
            if frankrijk(n) and "-et-" in sleutel(frankrijk(n)) and k == sleutel(frankrijk(n)).replace("-et-", "-"):
                return "fr_getal_et", TEKST["fr_getal_et"]
            if "-et-" in k and lees_getal(k.replace("-et-", "-")) == n:
                return "fr_getal_et", TEKST["fr_getal_et"]
            if n == 80 and k == "quatre-vingt":
                return "fr_getal_80", TEKST["fr_getal_80"]
            if 81 <= n <= 89 and k == sleutel(belgisch(n)).replace("vingt-", "vingts-"):
                return "fr_getal_80", TEKST["fr_getal_80"]
            m = lees_getal(getal)
        elif v.invoer == "meerkeuze":
            m = lees_getal(getal) if v.data["soort"] == "schrijf_kies" else int(getal) if str(getal).isdigit() else None
        else:
            m = int(getal) if getal == int(getal) else None
        if m is None or not 0 <= m <= 100:
            return None
        if m == omgedraaid(n):
            return "fr_getal_omgedraaid", TEKST["fr_getal_omgedraaid"]
        if VERWAR.get(n) == m:
            return "fr_getal_tien", TEKST["fr_getal_tien"]
        return "fr_getal_ander", f"‘{belgisch(m)}’ is {m}."

    # ---- uitleg en hulp ----------------------------------------------------------------------------------------------
    def uitleg(self, v):
        n = v.data["getal"]
        uit = [f"{n} = {belgisch(n)}"]
        if frankrijk(n):
            uit.append(f"In Frankrijk zeggen ze {frankrijk(n)}.")
        elif n == 80:
            uit.append("80 krijgt een s: quatre-vingts (ook in Frankrijk).")
        elif 20 < n < 100 and n % 10:
            t = n - n % 10
            uit.append(f"Eerst het tiental ({belgisch(t).rstrip('s')}), dan de eenheid ({EENHEDEN[n % 10]}).")
        return uit

    def tips(self, v):
        n = v.data["getal"]                    # een voorbeeld is nooit het antwoord
        woord, delen, zeven = ("cinquante-huit", "50 + 8", 58) if n in (7, 40, 47) else ("quarante-sept", "40 + 7", 47)
        if v.data["soort"].startswith("lees"):
            ze = "seize = 16" if n == 14 else "quatorze = 14"
            ante = "cinquante = 50" if n == 40 else "quarante = 40"
            return [f"Lees het woord in stukken: eerst het tiental, dan de eenheid ({woord} = {delen}).",
                    f"-ze is 11 tot 16 ({ze}); -ante of -ente is een tiental ({ante})."]
        et = "trente et un" if n in (20, 21) else "vingt et un"
        tientallen = ", ".join(f"{t} = {belgisch(t)}" for t in (70, 80, 90) if t != n)
        return [f"Eerst het tiental, dan de eenheid, met een streepje: {zeven} = {woord}.",
                f"21, 31 … 71 krijgen et: {et}. {tientallen}."]

    def tip(self, v):
        return self.tips(v)[0]

    def spiekbrief(self):
        uit = [("DE GETALLEN (zoals in België)", "accent")]
        for i in range(7):
            uit.append((f"  {i:>2} {EENHEDEN[i]:<9}{i + 7:>2} {EENHEDEN[i + 7]:<9}{i + 14:>2} {belgisch(i + 14)}", ""))
        uit += [("", ""), ("DE TIENTALLEN", "accent"),
                ("  20 vingt     30 trente    40 quarante", ""),
                ("  50 cinquante 60 soixante  70 septante", ""),
                ("  80 quatre-vingts  90 nonante  100 cent", ""),
                ("", ""), ("SAMEN", "accent"),
                ("  eerst het tiental, dan de eenheid, met een streepje:", ""),
                ("  47 = quarante-sept (veertig-zeven)", "dim"),
                ("  21, 31 … 71 met et: vingt et un, septante et un", ""),
                ("  81 = quatre-vingt-un (zonder et en zonder s)", ""),
                ("", ""), ("IN FRANKRIJK", "accent"),
                ("  70 soixante-dix · 71 soixante et onze", ""),
                ("  90 quatre-vingt-dix · 99 quatre-vingt-dix-neuf", ""),
                ("  Ook juist, maar in België zeg je septante en nonante.", "dim")]
        return uit

    def kop_op_spiekbrief(self, v):
        return None


GETALLEN = Getallen()
