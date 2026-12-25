"""Het taaldossier (Taal › Zinsontleding, 1.18, #157; docs/taal.md, T6): een kort verhaal van vijf zinnen, zoals het
taaldossier van school. Per zin duidt het kind één ding aan (het onderwerp, de persoonsvorm of de bijvoeglijke
naamwoorden), daarna typt het de persoonsvorm in de verleden tijd. Een reeks = één verhaal (10 vragen). Zonder curses.

Het kiezen van een verhaal, wat het kind al deed en de tweede reeks (een ander ding per zin) werken zoals bij Teksten
lezen (kern/taal/lezen.py). De verhalen staan in inhoud/taal/zinsontleding/taaldossier.json; de vragen worden ervan gemaakt.
"""

from functools import lru_cache

from ..onderwerp import Vraag
from . import spelling as SP
from .aanduiden import Aanduiden, posities, posities_samen, zin_van
from .lezen import TekstenLezen, laad, PAD as TEKSTEN_PAD
from .werkwoorden import Stap
from . import zinnen_les as ZL

PAD = TEKSTEN_PAD.parent.parent / "zinsontleding" / "taaldossier.json"
REEKS_A, REEKS_B = ("o", "bn", "pv", "o", "bn"), ("bn", "pv", "o", "bn", "o")   # wat het kind per zin aanduidt

DENKFOUTEN = {
    "td_stuk": "van het onderwerp maar een stuk aangeduid (uil in plaats van de oude uil)",
    "td_ander": "een ander zinsdeel of een ander woord aangeduid dan gevraagd",
    "td_bn_vergeten": "een bijvoeglijk naamwoord overgeslagen",
    "td_pv_nu": "de persoonsvorm in de tegenwoordige tijd laten staan",
    "td_pv_zwak": "een sterk werkwoord als een zwak geschreven, of omgekeerd (loopte)",
}
TEKST = {
    "td_stuk": "Dat is maar een stuk van het onderwerp. Welke woorden horen er nog bij?",
    "td_ander": "Er is een woord bij dat er niet bij hoort. Lees de opdracht en de zin nog eens.",
    "td_bn_vergeten": "Je mist er nog een. Kijk bij elk naamwoord: staat er een woord bij dat zegt hoe het is?",
    "td_pv_nu": "Zo zeg je het nu. Begin de zin eens met ‘gisteren’.",
    "td_pv_zwak": "Zeg de zin luidop met ‘gisteren’ ervoor. Klinkt jouw woord juist?",
}
OPDRACHT = {"o": "Duid het hele onderwerp aan.", "pv": "Duid de persoonsvorm aan.",
            "bn": "Duid alle bijvoeglijke naamwoorden aan."}


@lru_cache(maxsize=None)
def verhalen():
    """De verhalen met hun twee reeksen vragen (elke vraag: id, zin (het nummer), soort)."""
    def reeks(soorten, b=""):
        return [q for i, s in enumerate(soorten) for q in ({"id": f"{i + 1}{s}{b}", "zin": i, "soort": s},
                                                          {"id": f"{i + 1}vt{b}", "zin": i, "soort": "vt"})]
    return tuple({**t, "vragen": reeks(REEKS_A), "vragen_b": reeks(REEKS_B, "b")} for t in laad(PAD))


class Taaldossier(Aanduiden, TekstenLezen):
    id = "taal.zinsontleding.taaldossier"
    naam = "Taaldossier"
    omschrijving = "een kort verhaal: onderwerp, persoonsvorm, bijvoeglijke naamwoorden, dan de verleden tijd"
    prefix = "td"
    pad = PAD
    les, steun, les_wat, les_met_regels = ZL.TAALDOSSIER["lessen"], ZL.TAALDOSSIER["steun"], "zinnen", True
    denkfouten = DENKFOUTEN
    TIPS = {
        "o": ["Wie of wat doet het? Dat is het onderwerp.",
              "Neem alle woorden die erbij horen, ook het lidwoord en hoe iemand is."],
        "pv": ["Maak van de zin een vraag: welk woord komt vooraan?",
               "Zet de zin in een andere tijd: welk woord verandert?"],
        "bn": ["Zoek de naamwoorden: een mens, een dier of een ding.",
               "Staat er een woord bij dat zegt hoe het is? Dat is een bijvoeglijk naamwoord."],
        "vt": ["Zoek eerst de persoonsvorm. Zeg de zin dan met ‘gisteren’ ervoor.",
               "Verandert de klank? Schrijf wat je hoort. Zo niet: denk aan 't kofschip."],
    }
    KOP = {"o": "HET ONDERWERP", "pv": "DE PERSOONSVORM", "bn": "HET BIJVOEGLIJK NAAMWOORD", "vt": "NAAR DE VERLEDEN TIJD"}
    SPIEKBRIEF = [
        ("Taaldossier", "accent"), ("", ""),
        ("HET ONDERWERP", "accent"),
        ("  Wie of wat doet het? Neem alle woorden samen.", ""),
        ("    De kleine jongen fluit. → de kleine jongen", "dim"),
        ("", ""),
        ("DE PERSOONSVORM", "accent"),
        ("  Maak een vraag: de persoonsvorm komt vooraan.", ""),
        ("    Fluit de kleine jongen? → fluit", "dim"),
        ("", ""),
        ("HET BIJVOEGLIJK NAAMWOORD", "accent"),
        ("  Zegt hoe iets of iemand is.", ""),
        ("    een gele paraplu → geel, dus: gele", "dim"),
        ("  Niet: mijn, elke, drie.", ""),
        ("", ""),
        ("NAAR DE VERLEDEN TIJD", "accent"),
        ("  Zet ‘gisteren’ vooraan en luister.", ""),
        ("  Andere klank: fluit → floot.", ""),
        ("  Zelfde klank: stam + te(n) of de(n), 't kofschip.", ""),
    ]

    # ---- de verhalen en de vragen --------------------------------------------------
    def zoek_tekst(self, id_):
        return next((t for t in verhalen() if t["id"] == id_), None)

    def teksten_voor(self, p):
        return [t for t in verhalen() if int(t["leerjaar"]) in p["leerjaren"]]

    def zin(self, v):
        t, q = self.tq(v)
        return t["zinnen"][q["zin"]]

    def vraag(self, t, q, rng, waar=False, leerjaar=None):
        groep, soort = f"{self.prefix}/{t['id']}/{q['id']}", q["soort"]
        z = t["zinnen"][q["zin"]]
        d = {"onderwerp": groep, "tekst": t["id"], "vraag": q["id"], "soort": soort}
        if soort == "vt":
            d["vorm"] = "kaartje"
            v = Vraag(self.id, f"{self.id}:{groep}", f"Typ de persoonsvorm in de verleden tijd:   {z['zin']}", z["vt"], "", d,
                      invoer="spelling")
            d["zin_vraag"] = True
        else:
            juist = posities_samen(z["zin"], z["o"]) if soort == "o" else posities(z["zin"], self.woorden(z, soort))
            v = Vraag(self.id, f"{self.id}:{groep}", z["zin"], juist, "", d, invoer="spellingstappen",
                      model=zin_van(z["zin"]), verwacht_tekst=self.toon(z, soort))
            d["vorm"] = "aanduiden"
        if leerjaar:
            v.leerjaar = leerjaar
        return v

    @staticmethod
    def woorden(z, soort):
        return [z["pv"]] if soort == "pv" else z["bn"]

    def toon(self, z, soort):
        return z["o"] if soort == "o" else ", ".join(self.woorden(z, soort))

    # ---- Kijk en Probeer (zinnen_les.py) ---------------------------------------------
    def les_soorten(self, p):
        return tuple(self.les)

    def maak_met(self, p, rng, data=None):
        soort = (data or {}).get("soort")
        if not soort:
            return super().maak_met(p, rng, data)
        t = rng.choice(self.teksten_voor(p))
        return self.vraag(t, rng.choice([q for q in (*t["vragen"], *t["vragen_b"]) if q["soort"] == soort]), rng)

    def les_regels(self, v, p):
        return ZL.taaldossier(v, self.zin(v))

    # ---- het aanduiden (terminal/spellingstappen.py) --------------------------------
    def stappen(self, v, direct=False):
        soort = v.data["soort"]
        t, q = self.tq(v)
        return [Stap(soort, "woorden", f"{t['titel']}, zin {q['zin'] + 1} van {len(t['zinnen'])}. {OPDRACHT[soort]}", juist=v.antwoord,
                     tips=tuple(self.TIPS[soort]), kop=self.KOP[soort])]

    def juiste_zin(self, v):
        juist = SP.hl_posities(v.antwoord)
        return [(w.tekst, i in juist) for i, w in enumerate(v.model.woorden)]

    # ---- nakijken ------------------------------------------------------------------
    def lees_vraag(self, v, tekst):
        if v.data["soort"] == "vt":
            return SP.normaal(tekst) or None
        if v.data["soort"] == "o" and (tekst or "").strip() == v.verwacht_tekst:
            return v.antwoord
        return super().lees_vraag(v, tekst)

    def nakijken(self, v, getal):
        if v.data["soort"] == "vt":
            return SP.normaal(getal) == SP.normaal(v.antwoord)
        return super().nakijken(v, getal)

    def diagnose(self, v, getal):
        if not getal or self.nakijken(v, getal):
            return None
        soort, z = v.data["soort"], self.zin(v)
        if soort == "vt":
            g, pv, vt = SP.normaal(getal), SP.normaal(z["pv"]), SP.normaal(z["vt"])
            zwak = ("te", "de", "ten", "den")
            code = "td_pv_nu" if g == pv else "td_pv_zwak" if g.endswith(zwak) and not vt.endswith(zwak) else None
        elif self.te_veel(v, getal):
            code = "td_ander"
        else:
            code = {"o": "td_stuk", "bn": "td_bn_vergeten"}.get(soort, "td_ander")
        return (code, TEKST[code]) if code else None

    def uitleg(self, v):
        soort, z = v.data["soort"], self.zin(v)
        if soort == "vt":
            return [f"Nu: {z['pv']}. Vroeger: {z['vt']}."]
        woorden = self.toon(z, soort)
        if soort == "o":
            return [f"Wie of wat {z['pv']}? {woorden}."]
        if soort == "pv":
            return [f"De persoonsvorm is {woorden}: dat woord verandert als je de zin in een andere tijd zet."]
        return [f"Deze woorden zeggen hoe iets of iemand is: {woorden}."]

    def tips(self, v):
        return list(self.TIPS[v.data["soort"]])


TAALDOSSIER = Taaldossier()
