"""Frans › Woordenschat (F1, 0.66; werk/afgewerkt/frans/woordenschat.md). Zonder curses.

Een onderwerp per thema (Ik en mijn familie, Thuis en de dieren …), uit één woordenlijst (inhoud/frans/woorden.json,
de woordvelden van het Drempelniveau). Elk woord staat in een zin, altijd (de lijst zegt het zelf: nooit "woordjes op
zich"). Vier vormen per woord:
- lees_kies / lees_typ: de Franse zin, het woord valt op: "Wat betekent ‘chien’?" (4 keuzes uit het thema, of typen);
- schrijf_kies / schrijf_typ: de Nederlandse zin: "Hoe zeg je ‘de hond’ in het Frans?" (4 keuzes, of typen: een
  zelfstandig naamwoord met le, la, l' of les).
Een vergeten accent of lidwoord is "Bijna!" en een tweede kans (de vaste werkwijze). De herhaalbak onthoudt het
woord ("fr/<id>"), niet de vorm: het woord komt terug, op een andere manier.
De leerjaren: 4 = het begin van het 5de (Makkelijk voor een kind van het 5de), 5, 6; m1 = alles, meer typen.
Juist is: het woord uit de lijst, de vorm uit de zin (fz/nz: "mange" = "eet", "les oreilles" = "de oren") en de
andere vormen uit de lijst ("ook": verte, le bic, la salle de bain). Woorden met dezelfde betekenis of die in elkaars
"apart" staan, komen nooit samen als keuze (la veste en le manteau zijn allebei "de jas").
De woorden van de officiële lijst (Bijlage 1, een minimumdoel) komen eerst. Onze eigen woorden ("extra") komen pas als die goed
gaan (extra_open, 1.36.0).
"""

import functools
import json
import re

from ..kaartjes import PAD
from ..modellen import meerkeuze
from ..onderwerp import Onderwerp, Vraag
from ..taal import spelling as SP
from ..werkwijze import hoofdletter
from . import accenten as A
from . import consignes as C
from . import taalniveau as T

LIJST = "frans/woorden.json"
PREFIX = "fr"
LEES, SCHRIJF = ("lees_kies", "lees_typ"), ("schrijf_kies", "schrijf_typ")
KIES = ("lees_kies", "schrijf_kies")
GAT = "___"   # het gat in de Franse zin (Moeilijk, #180)
# hoe een niveau heet bij Frans (Frans begint in het 5de: "4" is de eerste maanden)
JAAR_NAAM = {"3": "begin Frans, 5de leerjaar", "4": "begin Frans, 5de leerjaar", "5": "5de leerjaar",
             "6": "6de leerjaar", "m1": "1ste middelbaar", "m2": "2de middelbaar"}
# de kleur van het lidwoord (terminal/thema.py): le blauw, la rood, l' en les een eigen kleur (de ontwikkelaar, docs/plan.md)
ROL = {"le": "fr_le", "la": "fr_la", "l'": "fr_l", "les": "fr_l"}

DENKFOUTEN = {
    "fr_accent": "een accent vergeten of verkeerd (ecole in plaats van école)",
    "fr_lidwoord_vergeten": "een zelfstandig naamwoord zonder le, la, l' of les geschreven",
    "fr_lidwoord": "het verkeerde lidwoord (le en la verward: mannelijk of vrouwelijk)",
    "fr_lidwoord_l": "le of la voor een klinker of h (le école in plaats van l'école)",
    "fr_onbepaald": "un, une of des gekozen of geschreven waar le, la, l' of les hoort",
    "fr_valse_vriend": "een valse vriend: het lijkt op een Nederlands woord, maar betekent iets anders",
    "fr_verwisseld": "een ander woord uit hetzelfde thema gekozen (de betekenis verwisseld)",
    "fr_nl_los": "dank je of dank u aan elkaar geschreven (dankje)",
}
TEKST = {
    "fr_accent": "Bijna! Kijk naar de accenten (é è ê à ç). Typ e' voor é, of klik op de letter.",
    "fr_lidwoord_vergeten": "Bijna! Schrijf het lidwoord erbij: le, la, l' of les.",
    "fr_lidwoord": "Bijna! Het woord is juist, het lidwoord niet. Is het woord mannelijk of vrouwelijk?",
    "fr_lidwoord_l": "Bijna! Begint het woord met een klinker of een h? Dan wordt le of la: l'.",
    "fr_onbepaald": "Gevraagd is de of het: schrijf le, la, l' of les (niet un, une of des).",
    "fr_valse_vriend": "Dat lijkt op een Nederlands woord, maar het betekent iets anders. Lees de zin nog eens.",
    "fr_nl_los": "Bijna! Dank je en dank u schrijf je los. Dankjewel mag wel aan elkaar.",
}
TIPS = {
    "lees": ["Lees de hele zin: waar gaat hij over?",
             "Lijkt het woord op een woord dat je kent? Kijk ook naar de woorden rond het woord."],
    "schrijf_kies": ["Lees de zin: waar gaat hij over? Welk Frans woord past daarbij?",
                     "Welke woorden ken je al? Die kun je wegstrepen."],
    "schrijf_zn": ["Lees de zin: waar gaat hij over? Welk Frans woord past daarbij?",
                   "Een zelfstandig naamwoord schrijf je met le, la, l' of les. é typ je met e' (of klik)."],
    "gat": ["Lees de hele zin: waar gaat hij over? Welk woord past op de plaats van ___?",
            "Kijk naar de woordjes voor het gat (le, la, un, une, mon …): die passen bij het woord."],
    "schrijf": ["Lees de zin: waar gaat hij over? Welk Frans woord past daarbij?",
                "é typ je met e', è met e`, ç met c, (of klik op de letter onder het vak)."],
}
# Onze eigen woorden gaan open als zoveel woorden van de lijst onlangs goed gingen (of de helft, bij een korte lijst), en bijna
# alles wat aan de beurt kwam. Een gewicht (kern/selectie.py) tot 1.6 = hoogstens 1 op 5 fout.
EXTRA_VANAF, EXTRA_DEEL, GOED_GEWICHT = 15, 0.8, 1.6
DAGEN = {"lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"}
SNEL_UITLEG = "é = e'   è = e`   ê = e^   ë = e\"   à = a`   ç = c,"


@functools.lru_cache(maxsize=None)
def lijst():
    return json.loads((PAD / LIJST).read_text(encoding="utf-8"))


@functools.lru_cache(maxsize=None)
def _per_id():
    return {w["id"]: w for w in lijst()["woorden"]}


def woord(id_):
    return _per_id().get(id_)


def woorden(thema):
    return [w for w in lijst()["woorden"] if w["thema"] == thema]


def is_zn(w):
    return w["g"] != "-"


def lidw(w):
    return A.lidwoord(w["fr"])[0] if is_zn(w) else None


def rol(w):
    """De kleur (een rol) van een zelfstandig naamwoord, volgens zijn lidwoord; "" voor de andere woorden."""
    return ROL.get(lidw(w), "")


def zonder_lidwoord(fr):
    """Het woord zoals het geschreven staat, zonder lidwoord (le cœur → cœur; accenten.kaal maakt het ook gewoon)."""
    if fr[:2].lower() == "l'":
        return fr[2:]
    eerste, _, rest = fr.partition(" ")
    return rest if rest and eerste.lower() in A.BEPAALD + A.ONBEPAALD else fr


def soort_woord(w):
    """De soort van een woord zonder lidwoord, uit de lijst (`ws`: bn, ww, groet, dag, maand, bw_tijd, weer …). Voor
    de foute keuzes in de zin met een gat: een kleur bij een kleur, een maand bij een maand, nooit 'madame' bij
    'timide'."""
    return w.get("ws", "")


def met_geslacht(w):
    """Het woord met zijn lidwoord, en (m) of (v) waar het lidwoord het niet zegt: l'école (v), les yeux (m mv)."""
    if lidw(w) == "l'":
        return f"{w['fr']} ({w['g']})"
    if lidw(w) == "les":
        return f"{w['fr']} ({w['g'][0]} mv)"
    return w["fr"]


@functools.lru_cache(maxsize=8192)
def nl_kaal(tekst):
    t = " ".join((tekst or "").replace("’", "'").lower().split()).rstrip(" .!?")
    for lw in ("de ", "het ", "een "):
        if t.startswith(lw):
            return t[len(lw):]
    return t


def juiste_nl(w):
    """De juiste vertalingen (kaal): de lijst en de vorm uit de zin ("eet" bij mange, "oren" bij oreilles)."""
    return {nl_kaal(x) for x in [*w["nl"], w["nz"]]}


def juiste_frans(w):
    """De juiste Franse antwoorden: het woord, de andere vormen ("ook") en de vorm uit de zin. Een zn in het meervoud
    in de zin (oreilles) mag met les; een dag mag met le (le lundi = op maandag)."""
    uit = [w["fr"], *w.get("ook", [])]
    fz = w["fz"]
    if A.normaal(fz) != A.normaal(A.kaal(w["fr"])):
        uit.append(fz if not is_zn(w) or A.lidwoord(fz)[0] in A.BEPAALD else f"les {fz}")
    if w["id"] in DAGEN:
        uit.append(f"le {w['fr']}")
    return uit


def plaatsen(zin, stuk):
    """De indexen van het eerste `stuk` in de zin als een heel woord (om het te laten opvallen): ‘uur’ in "De film
    duurt een uur." is het laatste woord, niet het stuk van ‘duurt’."""
    if not stuk:
        return ()
    m = re.search(r"(?<!\w)" + re.escape(stuk) + r"(?!\w)", zin, re.IGNORECASE)
    i = m.start() if m else zin.lower().find(stuk.lower())
    return tuple(range(i, i + len(stuk))) if i >= 0 else ()


def accenten_tellen():
    """In de ASCII-modus tonen we geen accenten: dan tellen ze ook niet bij het nakijken."""
    return not SP.ZONDER_TEKENS


class Woorden(Onderwerp):
    denkfouten = DENKFOUTEN
    vast = ()   # een herhaling: hetzelfde woord, in een vorm van het leerjaar (dus soms andersom)
    leerstof_tijdens_vraag = False   # de woordenlijst verklapt het antwoord: pas na de tips (F1) en na het antwoord

    def __init__(self, thema):
        self.thema = thema
        self.id = f"frans.woordenschat.{thema}"
        self.naam = lijst()["themas"][thema]
        self.omschrijving = f"Frans: woorden van ‘{self.naam}’ lezen en schrijven, in een zin"
        super().__init__()

    jaar_namen = JAAR_NAAM

    # ---- kiezen ----------------------------------------------------------------------------------------------------
    def woorden(self, p, gewichten=None):
        """De woorden die aan de beurt kunnen komen: die van de lijst, en onze eigen woorden als de lijst goed gaat."""
        ws = [w for w in woorden(self.thema) if w["leerjaar"] <= p["max_leerjaar"]]
        lijst_ = [w for w in ws if not w.get("extra")]
        return ws if self.extra_open(lijst_, gewichten or {}) else lijst_

    @staticmethod
    def extra_open(ws, gewichten):
        """Gaan de woorden van de officiële lijst (ws) goed? Dan komen onze eigen woorden erbij."""
        gezien = [gewichten[k] for w in ws if (k := f"{PREFIX}/{w['id']}") in gewichten]
        goed = sum(g <= GOED_GEWICHT for g in gezien)
        return goed >= min(EXTRA_VANAF, len(ws) / 2) and goed >= EXTRA_DEEL * len(gezien)

    @staticmethod
    def gewicht(w, p):
        return 2.0 if w["leerjaar"] >= p["max_leerjaar"] else 1.0   # wat nieuw is, vaker

    def kies_onderwerp(self, gewichten, p, rng):
        ws = self.woorden(p, gewichten)
        groepen = [f"{PREFIX}/{w['id']}" for w in ws]
        g = [gewichten.get(x, 1.0) * self.gewicht(w, p) for x, w in zip(groepen, ws)]
        return {"onderwerp": rng.choices(groepen, weights=g, k=1)[0]}

    def onderwerp_van_sleutel(self, sleutel):
        return self.groep_van_sleutel(sleutel, PREFIX)

    def maak_met(self, p, rng, data=None):
        groep = (data or {}).get("onderwerp")
        w = woord(groep[len(PREFIX) + 1:]) if isinstance(groep, str) and groep.startswith(PREFIX + "/") else None
        if w is None or w["thema"] != self.thema:
            ws = self.woorden(p)
            w = rng.choices(ws, weights=[self.gewicht(x, p) for x in ws], k=1)[0]
        return self.vraag(w, rng.choice(p["vormen"]), rng, p["max_leerjaar"])

    def andere(self, w, rng, aantal=3, max_leerjaar=6, past=None):
        """Foute keuzes uit hetzelfde thema: dezelfde soort (een zn bij een zn), een andere betekenis, niet apart.
        past(x): een extra voorwaarde (de zin met een gat: het woord moet in de zin passen)."""
        eigen, frans, zn = juiste_nl(w), juiste_frans(w), is_zn(w)

        def kan(x):
            return (x["id"] != w["id"] and is_zn(x) == zn and (past is None or past(x))
                    and x["id"] not in w.get("apart", ()) and w["id"] not in x.get("apart", ())
                    and not eigen & juiste_nl(x) and not any(A.gelijk(x["fr"], y, False) for y in frans))
        pool = [x for x in woorden(self.thema) if kan(x)]
        binnen = [x for x in pool if x["leerjaar"] <= max_leerjaar]   # niet boven het niveau (anders te makkelijk)
        if len(binnen) >= aantal:
            pool = binnen
        dichtbij = [x for x in pool if abs(x["leerjaar"] - w["leerjaar"]) <= 1]
        if len(dichtbij) < aantal:
            dichtbij = pool
        uit = []

        def kies_uit(kandidaten):
            """Ook de foute keuzes onder elkaar met een andere betekenis (niet alsjeblieft én alstublieft, #181)."""
            for x in rng.sample(kandidaten, len(kandidaten)):
                if len(uit) == aantal:
                    return
                if not any(juiste_nl(x) & juiste_nl(y) for y in uit):
                    uit.append(x)

        kies_uit(dichtbij)
        if len(uit) < aantal:   # weinig werkwoorden in het thema: dan ook uit de andere thema's (eten, lezen …)
            rest = [x for x in lijst()["woorden"] if x["thema"] != self.thema and kan(x)]
            kies_uit([x for x in rest if x["leerjaar"] <= max_leerjaar] or rest)
        return uit

    # ---- de vraag --------------------------------------------------------------------------------------------------
    def vraag(self, w, vorm, rng, max_leerjaar=6):
        """De vraag, met de opdracht in het Frans op Normaal en Moeilijk (#180: het Nederlandse woord blijft, het
        is de leerstof; de nadruk staat in de zin vooraan en blijft dus op zijn plaats)."""
        plan = self.gat_plan(w) if vorm in KIES else None
        andere = self.gat_woorden(w, plan, rng, max_leerjaar) if plan else None
        v = self._vraag(w, vorm, rng, max_leerjaar, andere)
        moeilijk = self.gat(w, v, plan, andere) if andere else None
        if vorm in LEES:
            return T.zet_talen(v, f"{w['zin_fr']} {C.fr('betekent_woord', self.gevraagd(w))}", moeilijk)
        return T.zet_talen(v, f"{w['zin_nl']} {C.fr('hoe_zeg_je', w['nl'][0])}", moeilijk)

    def gat_plan(self, w):
        """Moeilijk (#180, fase 5): kan dit woord een gat in zijn Franse zin worden? (de plaats in de zin, of het
        lidwoord in het gat zit, en wanneer een ander woord past), of None. Een woord dat in de zin anders staat
        (mange, les oreilles) houdt zijn vraag: dan is er geen eerlijke keuze."""
        zin, fz = w["zin_fr"], w["fz"]
        m = re.search(r"(?<!\w)" + re.escape(fz) + r"(?!\w)", zin)
        vol = A.normaal(fz) == A.normaal(w["fr"])
        if not m or not (vol or A.normaal(fz) == A.normaal(A.kaal(w["fr"]))):
            return None
        if not is_zn(w):
            past = lambda x: not is_zn(x) and soort_woord(x) == soort_woord(w)  # noqa: E731  (een kleur bij een kleur)
        elif vol:
            past = lambda x: is_zn(x) and (lidw(x) == "les") == (lidw(w) == "les")  # noqa: E731
        else:
            past = lambda x: is_zn(x) and lidw(x) == lidw(w) and x["g"] == w["g"]  # noqa: E731
        return m, vol, past

    @staticmethod
    def gat_vorm(x, plan):
        """Een woord zoals het in het gat staat: met lidwoord als het lidwoord in het gat zit, met een hoofdletter
        vooraan in de zin."""
        m, vol, _ = plan
        s = x["fr"] if vol else zonder_lidwoord(x["fr"])
        return hoofdletter(s) if m.start() == 0 else s

    def gat_woorden(self, w, plan, rng, max_leerjaar=6, aantal=3):
        """De foute keuzes voor een woord met een gat: uit hetzelfde thema en ze passen in de zin (hetzelfde lidwoord
        en geslacht als het lidwoord in de zin blijft, één of meer als het in het gat zit). Dezelfde woorden staan
        in de gewone vraag (F4 toont dus dezelfde keuzes in het Nederlands). None: te weinig die passen."""
        _, _, past = plan
        # nooit boven het niveau (test_foute_keuzes_niet_boven_het_niveau): dan liever de gewone vraag
        voorwaarde = (lambda x: x["leerjaar"] <= max_leerjaar and past(x))
        uit = self.andere(w, rng, aantal=aantal, max_leerjaar=max_leerjaar, past=voorwaarde)
        vormen = [A.normaal(self.gat_vorm(x, plan)) for x in uit] + [A.normaal(w["fz"])]
        if (len(uit) == aantal and len(set(vormen)) == len(vormen)
                and all(x["thema"] == w["thema"] for x in uit)):   # 3 woorden van hetzelfde thema (het plan)
            return uit
        return None

    def gat(self, w, v, plan, andere):
        """Moeilijk: de Franse zin met een gat, met het Nederlandse woord als aanwijzing (de ontwikkelaar, 16/12: anders
        passen er vaak meer keuzes, "Le ___ dort."), en de keuzes in de vorm van de zin ("Mon ___ (neef) a douze
        ans." met cousin, frère, garçon, grand-père)."""
        m = plan[0]
        lees = v.data["soort"] in LEES
        vertaling = {(x["nl"][0] if lees else x["fr"]): self.gat_vorm(x, plan) for x in andere}
        vertaling[v.antwoord] = w["fz"]
        # een werkwoord staat in het Frans als grondvorm in het gat (J'aime lire.): dan ook de grondvorm als
        # aanwijzing (lezen), niet de vorm uit de Nederlandse zin (Ik lees graag.)
        nz = w["nl"][0] if soort_woord(w) == "ww" else w["nz"][:1].lower() + w["nz"][1:]
        zin = w["zin_fr"]
        tekst = f"{zin[:m.start()]}{GAT} ({nz}){zin[m.end():]} {C.fr('vul_zin_aan')}"
        return {"tekst": tekst, "nadruk": plaatsen(tekst, GAT), **T.opties_in(v, vertaling)}

    @staticmethod
    def gevraagd(w):
        """Het woord in de vraag: zoals in de zin, met de grondvorm erbij als die anders is (fz (fr))."""
        return w["fz"] if A.normaal(w["fz"]) == A.normaal(A.kaal(w["fr"])) else f"{w['fz']} ({w['fr']})"

    def _vraag(self, w, vorm, rng, max_leerjaar=6, andere=None):
        d = {"onderwerp": f"{PREFIX}/{w['id']}", "id": w["id"], "soort": vorm}
        sleutel = f"{self.id}:{d['onderwerp']}"
        if vorm in LEES:
            tekst = f"{w['zin_fr']} Wat betekent ‘{self.gevraagd(w)}’?"
            nadruk = plaatsen(w["zin_fr"], w["fz"])
            if vorm == "lees_kies":
                andere = andere or self.andere(w, rng, max_leerjaar=max_leerjaar)
                opties = [w["nl"][0]] + [x["nl"][0] for x in andere]
                return Vraag(self.id, sleutel, tekst, w["nl"][0], "", d, invoer="meerkeuze", nadruk=nadruk,
                             **{k: x for k, x in meerkeuze(opties, w["nl"][0], rng).items() if k != "antwoord"})
            d["vorm"] = "kaartje"   # het gewone antwoordvak voor een woord (werkwijze.soort_hint)
            return Vraag(self.id, sleutel, tekst, w["nl"][0], "", d, invoer="spelling", nadruk=nadruk)
        tekst = f"{w['zin_nl']} Hoe zeg je ‘{w['nl'][0]}’ in het Frans?"
        nadruk = plaatsen(w["zin_nl"], w["nz"])
        if vorm == "schrijf_kies":
            andere = andere or self.andere(w, rng, max_leerjaar=max_leerjaar)
            opties = [w["fr"]] + [x["fr"] for x in andere]
            return Vraag(self.id, sleutel, tekst, w["fr"], "", d, invoer="meerkeuze", nadruk=nadruk,
                         **{k: x for k, x in meerkeuze(opties, w["fr"], rng).items() if k != "antwoord"})
        d["zn"] = is_zn(w)
        return Vraag(self.id, sleutel, tekst, w["fr"], "", d, invoer="frans", nadruk=nadruk)

    def w(self, v):
        return woord(v.data.get("id"))

    # ---- nakijken --------------------------------------------------------------------------------------------------
    def lees_vraag(self, v, tekst):
        if v.invoer == "meerkeuze":
            return super().lees_vraag(v, tekst)
        t = A.normaal(tekst) if v.invoer == "frans" else nl_kaal(tekst)
        return t or None

    def nakijken(self, v, getal):
        w = self.w(v)
        if v.invoer == "meerkeuze":
            return getal == v.antwoord
        if v.invoer == "frans":
            return any(A.gelijk(getal, x, accenten_tellen()) for x in juiste_frans(w))
        return nl_kaal(getal) in juiste_nl(w)

    def diagnose(self, v, getal):
        w = self.w(v)
        if w is None or not getal or self.nakijken(v, getal):
            return None
        if v.invoer == "meerkeuze" or v.invoer == "spelling":
            if v.invoer == "spelling":
                code = {nl_kaal(a): c for a, c in w.get("fout", {}).items()}.get(nl_kaal(getal))
                if code:
                    return code, TEKST[code]
            gat = (getattr(v, "talen", None) or {}).get(T.MOEILIJK, {})
            if v.invoer == "meerkeuze" and getal in gat.get("opties", ()):
                ander = self.ander_gat(w, getal)
            else:
                ander = self.ander_woord(w, getal, v.data["soort"] in LEES)
            if ander:
                return "fr_verwisseld", ander
            return None
        return self.diagnose_frans(w, getal)

    def ander_woord(self, w, getal, lees):
        """Het kind koos (of typte) een ander woord uit het thema: zeg wat dat betekent."""
        eerst = sorted(woorden(self.thema), key=lambda x: nl_kaal(getal) not in (nl_kaal(x["nl"][0]), nl_kaal(x["nz"])))
        for x in eerst:   # eerst het woord met precies die vertaling: alstublieft = s'il vous plait (#181)
            if x["id"] == w["id"]:
                continue
            if lees and nl_kaal(getal) in juiste_nl(x):
                return f"‘{nl_kaal(getal)}’ is {x['fr']} in het Frans. Kijk nog eens naar de zin."
            if not lees and any(A.gelijk(getal, y, False) for y in juiste_frans(x)):
                return f"{x['fr']} betekent ‘{x['nl'][0]}’. Kijk nog eens naar de zin."
        return None

    def ander_gat(self, w, getal):
        """Een foute keuze in de zin met een gat (Moeilijk): zeg wat dat woord betekent (op Moeilijk zegt de melding
        alleen dat het niet past: hulp_fr.PATRONEN)."""
        for x in [*woorden(self.thema), *lijst()["woorden"]]:
            if x["id"] != w["id"] and (A.gelijk(getal, x["fr"], False) or A.gelijk(getal, A.kaal(x["fr"]), False)):
                return f"{getal} betekent ‘{x['nl'][0]}’. Kijk nog eens naar de zin."
        return None

    def diagnose_frans(self, w, getal):
        acc = accenten_tellen()
        juist = juiste_frans(w)
        if any(A.gelijk(getal, x, False) for x in juist):
            return "fr_accent", TEKST["fr_accent"]
        art, rest = A.lidwoord(getal)
        for vorm in juist if is_zn(w) else ():
            gart, grest = A.lidwoord(vorm)
            if gart not in A.BEPAALD or not A.gelijk(rest, grest, False):
                continue   # een ander woord (of de vorm uit de zin): de volgende vorm proberen
            accent = "" if A.gelijk(rest, grest, acc) else " Kijk ook naar de accenten."
            if art is None:
                return "fr_lidwoord_vergeten", TEKST["fr_lidwoord_vergeten"] + accent
            if art in A.ONBEPAALD:
                return "fr_onbepaald", TEKST["fr_onbepaald"] + accent
            if gart == "l'" and art in ("le", "la"):
                return "fr_lidwoord_l", TEKST["fr_lidwoord_l"] + accent
            if art == "l":
                return "fr_lidwoord_l", "Bijna! Na l komt een apostrof: l'." + accent
            if gart == "les" and art != "les":
                return "fr_lidwoord", "Bijna! Het woord staat in het meervoud: dan is het lidwoord les." + accent
            if art != gart:
                return "fr_lidwoord", TEKST["fr_lidwoord"] + accent
        ander = self.ander_woord(w, getal, False)
        return ("fr_verwisseld", ander) if ander else None

    def bij_juist(self, v, getal):
        """Een juist antwoord met een opmerking ("juist_noot" in de lijst, #181): bv. alstublieft bij s'il te plait is
        juist (zo zeg je het in Vlaanderen), maar tegen jij is het alsjeblieft."""
        w = self.w(v)
        if w is None or not getal or v.invoer == "meerkeuze":
            return []
        for antwoord, noot in w.get("juist_noot", {}).items():
            if (A.gelijk(getal, antwoord, False) if v.invoer == "frans" else nl_kaal(getal) == nl_kaal(antwoord)):
                return [noot]
        return []

    # ---- uitleg en hulp ------------------------------------------------------------------------------------------
    def uitleg(self, v):
        w = self.w(v)
        noot = [w["noot"]] if w.get("noot") else []   # België en Frankrijk (le diner, le souper)
        return [f"{met_geslacht(w)} = {w['nl'][0]}", f"{w['zin_fr']} = {w['zin_nl']}"] + noot

    def tips(self, v):
        if getattr(v, "taal", "") == T.MOEILIJK and GAT in v.tekst:
            return list(TIPS["gat"])
        if v.data.get("soort") in LEES:
            return list(TIPS["lees"])
        if v.invoer == "meerkeuze":
            return list(TIPS["schrijf_kies"])
        return list(TIPS["schrijf_zn" if v.data.get("zn") else "schrijf"])

    def tip(self, v):
        return self.tips(v)[0]

    def kop(self):
        return f"WOORDEN: {self.naam.upper()}"

    def spiekbrief(self):
        uit = [(self.kop(), "accent"),
               ("le = mannelijk · la = vrouwelijk", "dim"),
               ("l' = voor een klinker of h · les = meervoud", "dim"),
               ("Leer een woord altijd met zijn lidwoord.", "dim"), ("", "")]
        lijst_ = [w for w in woorden(self.thema) if not w.get("extra")]
        extra = [w for w in woorden(self.thema) if w.get("extra")]
        for ws, kop in (*(([w for w in lijst_ if w["leerjaar"] == lj], kop) for lj, kop in
                          ((4, "Begin"), (5, "5de leerjaar"), (6, "6de leerjaar"))), (extra, "Extra: als de andere goed gaan")):
            if not ws:
                continue
            uit.append((kop, "bold"))
            for w in ws:
                uit.append((f"  {met_geslacht(w):<31}{w['nl'][0]}", rol(w)))
            uit.append(("", ""))
        if not SP.ZONDER_TEKENS:   # ASCII: accenten tellen niet, dus geen snelcodes (#177)
            uit += [("ACCENTEN TYPEN", "accent"), (SNEL_UITLEG, ""),
                    ("of klik op de letter onder het antwoordvak", "dim"),
                    ("œ: typ oe (soeur wordt vanzelf sœur)", "dim")]
        return uit

    def kop_op_spiekbrief(self, v):
        return self.kop()


THEMAS = tuple(lijst()["themas"])
WOORDEN = {t: Woorden(t) for t in THEMAS}
