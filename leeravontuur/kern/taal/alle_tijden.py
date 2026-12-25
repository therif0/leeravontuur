"""Werkwoordspelling › Alle tijden (Taal T1, werk/afgewerkt/taal/werkwoordspelling.md): de vier tijden van de
aantonende wijs, hebben of zijn, en de gebiedende wijs. Zonder curses.

De ontwikkelaar (9/12, vraag 9: "Alle tijden" als 6de onderwerp van Werkwoordspelling). Vier soorten vragen:
- `welke_tijd`: een zin, welke tijd is het? (ott, ovt, vtt, vvt, ottt; een keuze, altijd in die volgorde; hoogstens 4
  keuzes: met de ottt erbij valt er een foute tijd weg);
- `zet`: zet de zin in een andere tijd en typ alleen de werkwoorden ("heeft gefietst");
- `hulp`: hebben of zijn? ("Opa ___ van de fiets gevallen." → is of heeft; een keuze; denkfout `ws_hulpww`);
- `bevel`: de gebiedende wijs is de stam ("___ de deur! (sluiten)" → sluit).
Elke vorm komt uit de werkwoordenlijst (inhoud/taal/werkwoorden.json: tt, vt, vd en `hulp` per werkwoord). Een
werkwoord met `hulp_beide` (vergeten, klimmen …: allebei kan) komt niet in de vraag hebben of zijn; een werkwoord met
`geen_bevel` (vallen, krijgen …) of eigen onderwerpen (`o`: de zon, het vliegtuig) niet in de gebiedende wijs.
T11 (0.65): de onvoltooid tegenwoordige toekomende tijd (ottt: zal, zult of zullen + het hele werkwoord) vanaf het 6de
(Op.stap L6: "alle tijden, ook de toekomende tijd"). Bij jij mag zal en zult (de zin toont zult).
"""

import random

from ..werkwijze import hoofdletter
from . import werkwoorden as WW
from .werkwoorden import GAT, MENSEN, WwZin, ww, vorm_van

TIJDEN = ("ott", "ovt", "vtt", "vvt", "ottt")
NAAM = {"ott": "onvoltooid tegenwoordige tijd", "ovt": "onvoltooid verleden tijd",
        "vtt": "voltooid tegenwoordige tijd", "vvt": "voltooid verleden tijd",
        "ottt": "onvoltooid tegenwoordige toekomende tijd"}
KORT = {"ott": "tegenwoordige tijd", "ovt": "verleden tijd", "vtt": "voltooid: nu klaar",
        "vvt": "voltooid: vroeger klaar", "ottt": "toekomende tijd"}
ZAL = {"ik": "zal", "jij": "zult", "hij": "zal", "mv": "zullen"}   # de ottt: zal, zult of zullen + het hele werkwoord
ZAL_VORMEN = ("zal", "zult", "zullen")
OPTIES = tuple(f"{t} ({KORT[t]})" for t in TIJDEN)  # de keuzes bij "welke tijd?"
SOORTEN = ("welke_tijd", "zet", "hulp", "bevel")
PERSONEN = ("ik", "jij", "hij", "mv")

DENKFOUTEN = {
    "ws_hulpww": "hebben en zijn verward bij een voltooide tijd (hij heeft gevallen)",
    "ws_voltooid": "een voltooide tijd en een onvoltooide tijd verward (hij werkte ↔ hij heeft gewerkt)",
    "ws_tt_vt_hulp": "de tegenwoordige en de verleden tijd van het hulpwerkwoord verward (heeft ↔ had)",
    "ws_bevel_t": "een t achter de gebiedende wijs gezet (werkt!) of het hele werkwoord geschreven",
    "ws_vd_vorm": "het voltooid deelwoord niet juist geschreven (bij een voltooide tijd)",
    "ws_tijd": "de ott en de ovt verward (fietst ↔ fietste)",
    "ws_toekomend": "de toekomende tijd (zal + het hele werkwoord) niet herkend of niet gevraagd",
    "ws_ottt_inf": "na zal geen heel werkwoord geschreven (zal fietst)",
    "ws_ottt_zal": "zal, zult en zullen verward (wij zal)",
    "ws_niet_toekomend": "de toekomende tijd (zal + werkwoord) geschreven terwijl een andere tijd gevraagd was",
}


def werkwoorden(p, soort):
    """De werkwoorden van dit leerjaar die bij deze soort vraag passen."""
    uit = []
    for w in WW.lijst():
        if w["niveau"] not in p["niveaus"] or w.get("onregelmatig") and soort != "welke_tijd":
            continue
        if soort == "hulp" and w.get("hulp_beide"):
            continue
        if soort == "bevel" and (w.get("geen_bevel") or w.get("o")):
            continue
        uit.append(w)
    return uit


def hulp_vorm(w, tijd, persoon):
    """heeft, is, had, was … (het hulpwerkwoord van w in de tt of de vt)."""
    return vorm_van(ww(w["hulp"]), "tt" if tijd == "vtt" else "vt", persoon)


def delen(w, tijd, persoon):
    """De werkwoorden van de zin in deze tijd, in de volgorde van een gewone zin: ("fietst",), ("heeft", "gefietst")."""
    if tijd == "ott":
        return (vorm_van(w, "tt", persoon),)
    if tijd == "ovt":
        return (vorm_van(w, "vt", persoon),)
    if tijd == "ottt":
        return ZAL[persoon], w["inf"]
    return hulp_vorm(w, tijd, persoon), w["vd"]


def keuzes(tijd, tijden, rng):
    """De keuzes bij "welke tijd?": de tijden van dit leerjaar in vaste volgorde, hoogstens 4 (er valt een foute weg)."""
    uit = [t for t in TIJDEN if t in tijden]
    if len(uit) > 4:
        weg = rng.sample([t for t in uit if t != tijd], len(uit) - 4)
        uit = [t for t in uit if t not in weg]
    return [OPTIES[TIJDEN.index(t)] for t in uit]


def zin_in(w, tijd, o, persoon, rest):
    """De volledige zin: "Noor heeft in het park gefietst." """
    d = delen(w, tijd, persoon)
    o = hoofdletter(o)
    if len(d) == 1:
        return f"{o} {d[0]} {rest}."
    return f"{o} {d[0]} {rest} {d[1]}."


def _onderwerp(w, rng, personen):
    """(onderwerp, persoon) uit de mensen van Werkwoordspelling (of de eigen onderwerpen van het werkwoord)."""
    kandidaten = [tuple(o) for o in w["o"]] if w.get("o") else [m for m in MENSEN if m[1] in personen]
    persoon = rng.choice(sorted({k[1] for k in kandidaten}))
    return rng.choice([k for k in kandidaten if k[1] == persoon])


def _rest(w, o, rng):
    return rng.choice([r for r in w["rest"] if o.lower() not in r.lower()] or w["rest"])


def normaal(tekst):
    """Hoofdletters, spaties en een punt of uitroepteken op het einde tellen niet."""
    return " ".join((tekst or "").lower().replace("!", " ").replace(".", " ").split())


# ---- de vragen maken ---------------------------------------------------------------------------------------------

def maak(soort, p, rng=random, tijd=None):
    """(tekst, antwoord, data, invoer, opties) voor deze soort vraag. tijd: de tijd die gevraagd wordt (herhaling)."""
    tijden = [t for t in TIJDEN if t in p["tijden"]]
    tijd = tijd if tijd in tijden else rng.choice(tijden)
    personen = [q for q in PERSONEN if q in p["personen"]]
    lijst = werkwoorden(p, soort)
    if soort == "hulp":  # zijn even vaak als hebben (de lijst heeft veel meer werkwoorden met hebben)
        hulp = rng.choice(sorted({w["hulp"] for w in lijst}))
        lijst = [w for w in lijst if w["hulp"] == hulp]
    for _ in range(200):
        w = rng.choice(lijst)
        if soort == "bevel":
            rest = rng.choice(w["rest"])
            tekst = f"{GAT} {rest}! ({w['inf']})"
            data = {"soort": soort, "tijd": "bevel", "inf": w["inf"], "rest": rest}
            return tekst, w["stam"], data, "tekst", None
        o, persoon = _onderwerp(w, rng, personen)
        rest = _rest(w, o, rng)
        data = {"soort": soort, "tijd": tijd, "inf": w["inf"], "o": o, "persoon": persoon, "rest": rest}
        if soort == "welke_tijd":
            tekst = f"Welke tijd? {zin_in(w, tijd, o, persoon, rest)}"
            antwoord = OPTIES[TIJDEN.index(tijd)]
            return tekst, antwoord, data, "meerkeuze", keuzes(tijd, tijden, rng)
        if soort == "hulp":
            if tijd not in ("vtt", "vvt"):
                tijd = rng.choice([t for t in ("vtt", "vvt") if t in tijden] or ["vtt"])
                data["tijd"] = tijd
            vorm = "tt" if tijd == "vtt" else "vt"
            tekst = f"{hoofdletter(o)} {GAT} {rest} {w['vd']}. (hebben of zijn?)"
            opties = [vorm_van(ww("hebben"), vorm, persoon), vorm_van(ww("zijn"), vorm, persoon)]
            return tekst, hulp_vorm(w, tijd, persoon), data, "meerkeuze", opties
        # zet: de zin staat in een andere tijd
        van = rng.choice([t for t in TIJDEN if t != tijd and t in tijden] or [t for t in TIJDEN if t != tijd])
        data["van"] = van
        tekst = f"Zet in de {tijd}: {zin_in(w, van, o, persoon, rest)}"
        if len(tekst) <= 100:
            return tekst, " ".join(delen(w, tijd, persoon)), data, "tekst", None
    raise RuntimeError("geen zin gevonden voor Alle tijden")


# ---- nakijken, denkfouten, uitleg ---------------------------------------------------------------------------------

def _hulp_tijd(vorm):
    """De tijd van een hulpwerkwoord: "vtt" (heeft, is …), "vvt" (had, was …) of None."""
    for inf in ("hebben", "zijn"):
        h = ww(inf)
        if vorm in h["tt"]:
            return "vtt"
        if vorm in h["vt"]:
            return "vvt"
    return None


def nakijken_zet(data, getypt):
    """De werkwoorden juist? De volgorde mag ook omgekeerd (gefietst heeft)."""
    goed, t = goede_vormen(data), tuple(normaal(getypt).split())
    return t in goed or t[::-1] in goed


def goede_vormen(data):
    """{de werkwoorden}: alles wat juist is in deze zin."""
    w = ww(data["inf"])
    goed = {delen(w, data["tijd"], data["persoon"])}
    if data["tijd"] == "ottt" and data["persoon"] == "jij":
        goed.add(("zal", w["inf"]))   # jij zult en jij zal: allebei juist
    if data["tijd"] in ("vtt", "vvt") and w.get("hulp_beide"):  # reizen, klimmen …: hebben en zijn mogen allebei
        ander = "zijn" if w["hulp"] == "hebben" else "hebben"
        goed.add((vorm_van(ww(ander), "tt" if data["tijd"] == "vtt" else "vt", data["persoon"]), w["vd"]))
    return goed


def diagnose(data, getypt):
    """(code, uitleg) bij een fout antwoord, of None."""
    soort, w = data["soort"], ww(data["inf"])
    if soort == "bevel":
        t = normaal(getypt)
        if t in (w["stam"] + "t", w["inf"], w["tt"][2]) and t != w["stam"]:
            return "ws_bevel_t", "Een bevel is de stam (de ik-vorm), zonder t: ik werk → Werk!"
        return None
    tijd, persoon = data["tijd"], data["persoon"]
    if soort == "welke_tijd":
        gekozen = next((t for t, o in zip(TIJDEN, OPTIES) if o == getypt), None)
        if gekozen is None:
            return None
        if "ottt" in (gekozen, tijd):
            return "ws_toekomend", "Welke werkwoorden staan er in de zin? Kijk welke tijd daarbij hoort."
        if (gekozen in ("vtt", "vvt")) != (tijd in ("vtt", "vvt")):
            return "ws_voltooid", ("Kijk of er een hulpwerkwoord (heeft, is, had, was) en een voltooid deelwoord "
                                   "(ge…) staan: dan is het een voltooide tijd.")
        return "ws_tt_vt_hulp", ("Kijk naar het werkwoord dat verandert (de pv): is het nu (fietst, heeft) of vroeger "
                                 "(fietste, had)?")
    if soort == "hulp":
        if getypt != hulp_vorm(w, tijd, persoon):
            return "ws_hulpww", _hulp_uitleg(w)
        return None
    # zet
    t = tuple(normaal(getypt).split())
    juist = delen(w, tijd, persoon)
    zal = [x for x in t if x in ZAL_VORMEN]
    if tijd == "ottt":
        if len(t) == 2 and len(zal) == 1:
            ander = next(x for x in t if x not in ZAL_VORMEN)
            if ander != w["inf"]:
                return "ws_ottt_inf", "Na zal, zult of zullen komt het hele werkwoord (zoals fietsen, gaan), zonder t."
            return "ws_ottt_zal", "Kijk naar het onderwerp: ik zal, jij zult, hij zal, wij zullen."
        geschreven = _hulp_tijd(t[0]) if len(t) == 2 else \
            {vorm_van(w, "tt", persoon): "ott", vorm_van(w, "vt", persoon): "ovt"}.get(t[0]) if len(t) == 1 else None
        if geschreven:
            return "ws_toekomend", f"Dat is de {geschreven}. De ottt is zal, zult of zullen + het hele werkwoord."
        return "ws_toekomend", "De ottt is zal, zult of zullen + het hele werkwoord: iets gebeurt later."
    if zal:
        return "ws_niet_toekomend", f"Dat is de toekomende tijd (zal …). Gevraagd is de {tijd}: {KORT[tijd]}."
    if len(juist) == 2 and len(t) == 2:
        hulp, vd = (t if t[1] == w["vd"] or t[0] in ww("hebben")["tt"] + ww("hebben")["vt"] + ww("zijn")["tt"] +
                    ww("zijn")["vt"] else t[::-1])
        if vd == w["vd"]:
            if _hulp_tijd(hulp) == tijd:
                return "ws_hulpww", _hulp_uitleg(w)
            if _hulp_tijd(hulp):
                return "ws_tt_vt_hulp", ("De vtt heeft het hulpwerkwoord in de tegenwoordige tijd (heeft, is), de vvt "
                                         "in de verleden tijd (had, was).")
        if hulp == juist[0]:
            zin = WwZin("", "", w["inf"], "vd", persoon, data["o"], w["vd"])
            d = WW.diagnose_vorm(zin, vd)
            return d or ("ws_vd_vorm", f"Het voltooid deelwoord van ‘{w['inf']}’ is niet juist.")
    if (len(juist) == 2) != (len(t) == 2):
        if len(juist) == 2:
            hulp = "heeft, is" if tijd == "vtt" else "had, was"
            return "ws_voltooid", f"De {tijd} heeft twee werkwoorden: een hulpwerkwoord ({hulp}) en een voltooid deelwoord."
        return "ws_voltooid", f"De {tijd} heeft maar één werkwoord: zonder heeft, is, had of was."
    if len(t) == 1:
        anders = {vorm_van(w, "tt", persoon): "ott", vorm_van(w, "vt", persoon): "ovt"}.get(t[0])
        if anders and anders != tijd:
            return "ws_tijd", f"Dat is de {anders}. Gevraagd is de {tijd}: {KORT[tijd]}."
    return None


def _hulp_uitleg(w):
    if w.get("hulp_beide"):
        return f"‘{w['inf']}’ kan hebben en zijn krijgen: allebei is juist (heeft {w['vd']}, is {w['vd']})."
    if w["hulp"] == "zijn":
        return (f"‘{w['inf']}’ krijgt zijn (is, was): het onderwerp verandert van plaats of toestand (is gevallen, "
                "is gekomen, is geworden).")
    return f"‘{w['inf']}’ krijgt hebben (heeft, had): het onderwerp doet iets (heeft gewerkt, heeft gelezen)."


def uitleg(data):
    """Na het nakijken: het juiste antwoord, met de reden."""
    w, soort = ww(data["inf"]), data["soort"]
    if soort == "bevel":
        return [f"Een bevel is de stam (de ik-vorm): ik {w['stam']} → {w['stam'].capitalize()} {data['rest']}!"]
    tijd, persoon, o, rest = data["tijd"], data["persoon"], data["o"], data["rest"]
    zin = zin_in(w, tijd, o, persoon, rest)
    if soort == "welke_tijd":
        d = delen(w, tijd, persoon)
        if len(d) == 1:
            return [f"‘{d[0]}’ staat alleen, zonder hulpwerkwoord: een onvoltooide tijd.",
                    f"‘{d[0]}’ is {'nu' if tijd == 'ott' else 'vroeger'}: de {tijd} ({NAAM[tijd]})."]
        if tijd == "ottt":
            return [f"‘{d[0]} {d[1]}’: {d[0]} + het hele werkwoord = de ottt ({NAAM[tijd]})."]
        return [f"‘{d[0]}’ + ‘{d[1]}’: een hulpwerkwoord en een voltooid deelwoord, een voltooide tijd.",
                f"‘{d[0]}’ is {'nu' if tijd == 'vtt' else 'vroeger'}: de {tijd} ({NAAM[tijd]})."]
    if soort == "hulp":
        return [_hulp_uitleg(w), f"Dus: {zin}"]
    return [f"In de {tijd} ({NAAM[tijd]}): {zin}"]


def tips(data):
    soort = data["soort"]
    if soort == "welke_tijd":
        return ["Staat er een hulpwerkwoord (heeft, is, had, was) met een voltooid deelwoord (ge…)? Dan is het een "
                "voltooide tijd.", "Is het werkwoord dat verandert (de pv) van nu of van vroeger? Of staat er zal, "
                "zult of zullen bij?"]
    if soort == "hulp":
        return ["Doet het onderwerp iets? Dan meestal hebben. Verandert het van plaats of toestand? Dan zijn.",
                "Zeg de zin hardop met heeft en met is: wat klinkt juist?"]
    if soort == "bevel":
        return ["Een bevel (de gebiedende wijs) is de stam: de ik-vorm.", "Zeg: ik … Dat woord komt vooraan."]
    tijd = data["tijd"]
    return [{"ott": "De ott: het werkwoord van nu, alleen (hij fietst).",
             "ovt": "De ovt: het werkwoord van vroeger, alleen (hij fietste).",
             "vtt": "De vtt: heeft of is + een voltooid deelwoord (hij heeft gefietst).",
             "vvt": "De vvt: had of was + een voltooid deelwoord (hij had gefietst).",
             "ottt": "De ottt: zal, zult of zullen + het hele werkwoord (hij zal fietsen)."}[tijd],
            "Hebben of zijn? Doet het onderwerp iets: hebben. Verandert het van plaats of toestand: zijn."]


SPIEKBRIEF = [
    ("Alle tijden: zo zie je de tijd van een zin", "accent"),
    ("Zoek de werkwoorden. Een hulpwerkwoord met ge… erbij? Dan is het voltooid.", "dim"),
    ("", ""),
    ("DE TIJDEN", "accent"),
    ("  ott  onvoltooid tegenwoordige tijd   Lien puzzelt aan tafel.", ""),
    ("  ovt  onvoltooid verleden tijd        Lien puzzelde aan tafel.", ""),
    ("  vtt  voltooid tegenwoordige tijd     Lien heeft aan tafel gepuzzeld.", ""),
    ("  vvt  voltooid verleden tijd          Lien had aan tafel gepuzzeld.", ""),
    ("  ottt toekomende tijd (6de)           Lien zal aan tafel puzzelen.", ""),
    ("  Voltooid = een hulpwerkwoord + een voltooid deelwoord: het is klaar.", "dim"),
    ("  vtt: heeft of is (nu).   vvt: had of was (vroeger).", "dim"),
    ("  ottt: zal, zult of zullen + het hele werkwoord: het gebeurt later.", "dim"),
    ("", ""),
    ("HEBBEN OF ZIJN?", "accent"),
    ("  Het onderwerp doet iets: hebben.   Noor heeft gewerkt, gelezen.", ""),
    ("  Het verandert van plaats of toestand: zijn.", ""),
    ("    Opa is gevallen, gekomen, verhuisd. Ze is boos geworden.", "dim"),
    ("  Twijfel je? Zeg de zin hardop met heeft en met is.", ""),
    ("", ""),
    ("DE GEBIEDENDE WIJS (een bevel)", "accent"),
    ("  Een bevel is de stam (de ik-vorm), zonder t:", ""),
    ("    sluiten → Sluit de deur!    lopen → Loop naar huis!", "dim"),
    ("    wachten → Wacht even!       gaan → Ga naar school!", "dim"),
]


from ..les import Regel  # noqa: E402
from ..onderwerp import Onderwerp, Vraag  # noqa: E402
from ..modellen import meerkeuze  # noqa: E402
from . import werkwoord_les as WL  # noqa: E402

# Kijk en Probeer (kern/taal/werkwoord_les.py): waaruit elke tijd bestaat, en wanneer je hebben of zijn kiest
BOUW = {"ott": "één werkwoord, van nu", "ovt": "één werkwoord, van vroeger", "vtt": "heeft of is + een voltooid deelwoord",
        "vvt": "had of was + een voltooid deelwoord", "ottt": "zal, zult of zullen + het hele werkwoord"}
HULPKEUZE = ("het onderwerp doet iets: hebben", "het verandert van plaats of toestand: zijn")


def les_regels(v, p):
    """De regels van een voorbeeld, per soort vraag."""
    d, soort = v.data, v.data["soort"]
    w, waarom, uit = ww(d["inf"]), uitleg(d), [Regel(v.tekst)]
    if soort == "bevel":
        return uit + [WL.woord("ik ", w["stam"], "Een bevel is de stam: de ik-vorm.", f"Wat is de stam van ‘{w['inf']}’? Zeg: ik …"),
                      WL.woord("", hoofdletter(w["stam"]), f"{hoofdletter(w['stam'])} {d['rest']}!", "Schrijf nu het bevel.")]
    tijd, persoon = d["tijd"], d["persoon"]
    vorm, zin = " ".join(delen(w, tijd, persoon)), zin_in(w, tijd, d["o"], persoon, d["rest"])
    if soort == "welke_tijd":
        return uit + [WL.woord("", vorm, "Dat zijn alle werkwoorden in de zin." if " " in vorm else "Dat is het enige werkwoord in de zin.", "Welk werkwoord staat er in de zin, of welke 2 werkwoorden?"),
                      WL.keuze("", [BOUW[t] for t in _tijden(v)], _tijden(v).index(tijd), waarom[0], "Wat zie je?"),
                      WL.keuze("", [NAAM[t] for t in _tijden(v)], _tijden(v).index(tijd), f"Dat is de {tijd}.", "Welke tijd is dat?")]
    if soort == "hulp":
        zijn = w["hulp"] == "zijn"
        return uit + [WL.keuze("", HULPKEUZE, int(zijn), waarom[0], "Doet het onderwerp iets, of verandert er iets aan het onderwerp?"),
                      WL.keuze("", v.model.opties, v.model.juist, zin, "Welke vorm past in de zin?")]
    tijden = [t for t in TIJDEN if t in p["tijden"]]
    ook = [" ".join(t) for t in goede_vormen(d) if " ".join(t) != vorm]
    return uit + [WL.keuze("", [BOUW[t] for t in tijden], tijden.index(tijd), f"Zo maak je de {tijd} ({NAAM[tijd]}).", f"Waaruit bestaat de {tijd}?"),
                  WL.woord("", vorm, zin, "Schrijf nu het werkwoord, of de 2 werkwoorden.", ook)]


def _tijden(v):
    """De tijden waaruit het kind bij deze vraag kiest."""
    return [t for t, tekst in zip(TIJDEN, OPTIES) if tekst in v.model.opties]


class AlleTijden(Onderwerp):
    """Taal › Werkwoordspelling › Alle tijden. Het groepje voor herhaling is "soort/tijd" (bv. "hulp/vtt")."""
    id = "taal.werkwoordspelling.alle_tijden"
    naam = "Alle tijden"
    omschrijving = "ott, ovt, vtt, vvt, ottt, hebben of zijn, de gebiedende wijs"
    denkfouten = DENKFOUTEN
    les_met_regels, les_wat = True, "zinnen"
    les = {"welke_tijd": ("Welke tijd is het?", "Lien puzzelde aan tafel."), "zet": ("Zet in een andere tijd", "puzzelt → puzzelde"),
           "hulp": ("Hebben of zijn?", "Opa is gevallen."), "bevel": ("De gebiedende wijs", "Sluit de deur!")}
    steun = {"welke_tijd": "Welke werkwoorden staan er? Staat er een hulpwerkwoord bij? Is het van nu, van vroeger of van later?",
             "zet": "Hoeveel werkwoorden heeft die tijd? Is het van nu, van vroeger of van later?",
             "hulp": "Doet het onderwerp iets, of verandert het van plaats of toestand?",
             "bevel": "Wat is de stam? Zeg: ik …"}
    blad_kort = [
        ("Alle tijden: zo zie je de tijd van een zin", "accent"), ("", ""), ("DE TIJDEN", "accent"),
        *((f"  {t:4} {BOUW[t]}{' (6de)' if t == 'ottt' else ''}", "") for t in TIJDEN), ("", ""),
        ("HEBBEN OF ZIJN?", "accent"), ("  Het onderwerp doet iets: hebben.", ""), ("  Het verandert van plaats of toestand: zijn.", ""), ("", ""),
        ("DE GEBIEDENDE WIJS (een bevel)", "accent"), ("  Een bevel is de stam (de ik-vorm), zonder t.", ""),
    ]

    def les_regels(self, v, p):
        return les_regels(v, p)

    def kies_onderwerp(self, gewichten, p, rng):
        groepen = [f"{s}/{t}" for s in p["soorten"] for t in (["bevel"] if s == "bevel" else p["tijden"])]
        return {"onderwerp": rng.choices(groepen, weights=[gewichten.get(g, 1.0) for g in groepen], k=1)[0]}

    def maak_met(self, p, rng, data=None):
        groep = (data or {}).get("onderwerp") or ""
        soort, _, tijd = groep.partition("/")
        if (data or {}).get("soort") in p["soorten"]:      # een voorbeeld in de Leerstof
            soort = data["soort"]
        if soort not in p["soorten"]:
            soort, tijd = rng.choice(list(p["soorten"])), None
        tekst, antwoord, d, invoer, opties = maak(soort, p, rng, tijd)
        d["onderwerp"] = f"{soort}/{d['tijd']}"
        sleutel = f"{self.id}:{d['onderwerp']}:{tekst}"
        if invoer == "meerkeuze":
            return Vraag(self.id, sleutel, tekst, antwoord, "", d, invoer=invoer, **{
                k: v for k, v in meerkeuze(opties, antwoord).items() if k != "antwoord"})
        return Vraag(self.id, sleutel, tekst, antwoord, "", d, invoer=invoer)

    def onderwerp_van_sleutel(self, sleutel):
        delen_ = sleutel.split(":", 2)
        return delen_[1] if len(delen_) == 3 and delen_[0] == self.id and "/" in delen_[1] else None

    def lees_vraag(self, v, tekst):
        if v.invoer == "meerkeuze":
            return super().lees_vraag(v, tekst)
        return normaal(tekst) or None

    def nakijken(self, v, getal):
        if v.data["soort"] == "zet":
            return nakijken_zet(v.data, getal)
        if v.invoer == "tekst":
            return normaal(getal) == normaal(v.antwoord)
        return getal == v.antwoord

    def diagnose(self, v, getal):
        return diagnose(v.data, getal)

    def uitleg(self, v):
        return uitleg(v.data)

    def tip(self, v):
        return tips(v.data)[0]

    def tips(self, v):
        return tips(v.data)

    def spiekbrief(self):
        return SPIEKBRIEF

    def kop_op_spiekbrief(self, v):
        return {"hulp": "HEBBEN OF ZIJN?", "bevel": "DE GEBIEDENDE WIJS (een bevel)"}.get(v.data.get("soort"),
                                                                                          "DE TIJDEN")


ALLE_TIJDEN = AlleTijden()
