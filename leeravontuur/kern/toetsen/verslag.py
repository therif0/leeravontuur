"""Het verslag van een toets in gewone taal, voor de leraar: per kind en per klas, op het scherm en als bestand.

Een regel is (tekst, rol). Pauzes en onderbrekingen staan bovenaan: de toetstijd staat dan stil, dus wie de stekker uittrekt, wint
denktijd. De leraar moet dat meteen zien."""

import csv
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

from ... import NAAM
from .. import catalogus, klok, leerjaren, reeks
from . import afname as AF
from . import matrijs as M
from . import resultaat as RS

TEKEN = {RS.GOED: ("✔", "goed"), RS.HALF: ("½", "accent"), RS.FOUT: ("✘", "fout"), RS.LEEG: ("○", "dim"),
         RS.SPELFOUT: ("?", "accent")}
HOE = {RS.GOED: "alsnog goed", RS.HALF: "half goed", RS.FOUT: "toch fout", RS.SPELFOUT: "bijna juist, misschien een spelfout"}
GEBEURTENIS = {
    AF.GESTART: "gestart", AF.PAUZE: "pauze", AF.GESTOPT: "gestopt", AF.WEG: "venster gesloten", AF.HERVAT: "hervat",
    AF.TIJD_OP: "de tijd is om", AF.INGELEVERD_ZELF: "ingeleverd", AF.AFGESLOTEN: "afgesloten door ouder of leraar",
    AF.SLIEP: "de computer sliep"}
MOEILIJK_VANAF = 2      # zoveel kinderen moeten een vraag gemaakt hebben voor ze iets over de les zegt


# ---- getallen en uren ----------------------------------------------------------------------------------------------

def punten(p):
    return f"{float(p):g}".replace(".", ",")


def score(resultaat):
    gehaald, meest = resultaat.score
    return f"{punten(gehaald)} op {meest}"


def namen(resultaten):
    return M.opsomming([r.kind.naam for r in resultaten])


def duur(seconden):
    if seconden < 60:
        return f"{round(seconden)} s"
    return f"{round(seconden / 60)} min"


def uur(iso, dag=""):
    """9.05, met de datum erbij als het een andere dag is dan `dag`."""
    d = datetime.fromisoformat(iso)
    return (f"{d.day}/{d.month} " if dag and iso[:10] != dag else "") + f"{d.hour}.{d.minute:02}"


def stand(resultaat):
    """Waar dit kind is, in één zin."""
    af = resultaat.afname
    anders = " · aanpassing" if af.aanpassing else ""
    if not resultaat.ingeleverd:
        return ("bezig" if af.loopt else "onderbroken") + anders
    if n := resultaat.na_te_kijken:
        anders += f" · {n} na te kijken"
    return f"{score(resultaat)} · " + ("vrijgegeven" if resultaat.vrijgegeven else "nog niet vrijgegeven") + (
        " · mag opnieuw" if resultaat.opnieuw else "") + anders


# ---- één kind ------------------------------------------------------------------------------------------------------------

def regels(resultaat):
    af, r = resultaat.afname, resultaat
    limiet, gewoon = af.limiet, r.toets.matrijs.limiet
    tijd = f"{duur(af.gebruikt)} gewerkt" if not limiet else f"{duur(af.gebruikt)} van {limiet} min gewerkt"
    uit = [(f"{score(r)}  ·  {tijd}" if r.ingeleverd else f"Nog niet ingeleverd  ·  {tijd}", "bold")]
    uit += [(t, "accent") for t in _let_op(r)]
    if n := r.na_te_kijken:
        uit.append((f"? {n} {'antwoord is' if n == 1 else 'antwoorden zijn'} bijna juist, misschien een spelfout: beslis jij?", "accent"))
    if af.aanpassing:
        uit.append((f"Aanpassingen: {af.aanpassing.tekst}", "accent"))
    if limiet != gewoon:
        uit.append((f"Tijd voor dit kind: {limiet or 'zonder limiet'}{' min' if limiet else ''}, in plaats van "
                    f"{f'{gewoon} min' if gewoon else 'zonder limiet'}", "accent"))
    if af.poging > 1:
        uit.append((f"Dit is poging {af.poging}.", "accent"))
    if r.opnieuw:
        uit.append((f"Dit kind mag de toets opnieuw maken: {r.opnieuw}.", "accent"))
    uit += [("", ""), *_groepen(r), ("", ""), ("WAT ER GEBEURDE", "accent"), *_tijdlijn(r), ("", ""),
            ("DE VRAGEN", "accent"), *(regel for x in r.regels for regel in _vraag(x))]
    if r.vrijgegeven:
        uit += [("", ""), (f"Vrijgegeven op {klok.datum(r.vrijgegeven)}: de toets telt mee en het kind ziet zijn resultaat.", "dim")]
    return uit + [("", ""), (f"ID {r.toets.id} · gemaakt met {NAAM} {af.versie}", "dim")]


def _let_op(r):
    """De pauzes en onderbrekingen, hoe vaak en hoe lang."""
    pauzes = [s for s in r.stops if s.wat == AF.PAUZE]
    weg = [s for s in r.stops if s.wat in (AF.GESTOPT, AF.WEG)]
    slaap = [s for s in r.stops if s.wat == AF.SLIEP]
    stukken = []
    for lijst, een, meer in ((weg, "onderbreking", "onderbrekingen"), (pauzes, "pauze", "pauzes"),
                             (slaap, "keer sliep de computer", "keer sliep de computer")):
        if lijst:
            samen = sum(s.seconden or 0 for s in lijst)
            nog = " (nog niet verder)" if any(s.seconden is None for s in lijst) else ""
            stukken.append(f"{len(lijst)} {een if len(lijst) == 1 else meer}, {duur(samen)}{nog}")
    return [f"! {' · '.join(stukken)}"] if stukken else []


def _groepen(r):
    uit, breed = [], max(len(g.naam) for g in r.groepen)
    for g in r.groepen:
        begin = "aanwijzing: " if g.zekerheid == M.AANWIJZING else ""
        fouten = "".join(f" · {n} keer {wat}" if n > 1 else f" · {wat}" for wat, n in g.denkfouten)
        rol = {RS.ZIT_GOED: "goed", RS.NOG_OEFENEN: "fout"}.get(g.woord, "")
        uit.append((f"  {g.naam:<{breed}}  {punten(g.gehaald) + '/' + punten(g.meest):>7}  {begin}{g.woord}{fouten}", rol))
    return uit


def _tijdlijn(r):
    dag, uit = r.afname.begin[:10], []
    stops = {s.begin or s.einde: s for s in r.stops}
    for g in r.afname.gebeurd:
        wat, reden = g["wat"], g.get("reden") or ""
        if wat in (AF.VERDER, AF.HERVAT):     # staat bij de pauze of de onderbreking
            continue
        tekst, hoelang = GEBEURTENIS.get(wat, wat), ""
        if (s := stops.get(g["uur"])) and s.wat == wat:
            tekst += f" · {uur(s.einde, dag)} {'verder' if wat == AF.PAUZE else 'hervat'}" if s.begin and s.einde else ""
            hoelang, reden = "nog niet verder" if s.seconden is None else duur(s.seconden), s.reden
        uit.append((f"  {uur(g['uur'], dag):>11}  {tekst:<34}  {hoelang:<15}  {chr(34) + reden + chr(34) if reden else ''}".rstrip(), ""))
    leeg = [str(x.nummer) for x in r.regels if x.eerst == RS.LEEG]
    if leeg and r.ingeleverd:
        uit.append((f"  {'':>11}  leeg gebleven: vraag {M.opsomming(leeg)}", ""))
    return uit


def _vraag(x):
    teken, rol = TEKEN[x.hoe]
    a = x.staat.antwoord
    uit = [(f"  {teken} {x.nummer:>2}  {reeks.vraagtekst(x.vraag)}", rol)]
    zin = f"{a['gegeven']}" if a else "geen antwoord"
    if x.eerst != RS.GOED:
        zin += f"  (juist: {x.vraag.verwacht})"
    uit.append((f"        {zin}  ·  {duur(x.staat.tijd)}" + (f"  ·  veranderd, eerst {_vorige(x.staat)}" if x.staat.vorige else ""), "dim"))
    if x.hoe != x.eerst:
        uit.append((f"        {verbeterd(x)}", "accent"))
    return uit


def verbeterd(x):
    return HOE[x.hoe] + (f": {x.reden}" if x.reden else "")


def _vorige(staat):
    return M.opsomming(dict.fromkeys(a["gegeven"] for a in staat.vorige))


# ---- één antwoord -----------------------------------------------------------------------------------------------------------

def antwoord(x, wie="Antwoord"):
    """Wat het kind met één vraag deed: naast de vraag, boven de uitwerking."""
    a, (teken, rol) = x.staat.antwoord, TEKEN[x.eerst]
    uit = [(f"{wie}: {a['gegeven']} {teken}" if a else f"{wie}: {teken} niets ingevuld", rol)]
    if x.hoe != x.eerst:
        uit.append((f"{TEKEN[x.hoe][0]} {verbeterd(x)}", "accent"))
    if a and a["diagnose"] and x.hoe == RS.FOUT:
        uit.append((f"Denkfout: {catalogus.denkfout(a['diagnose'])}", "accent"))
    return uit


def bij_antwoord(x):
    """Wat alleen de leraar ziet: de tijd, wat het kind veranderde, en het klad."""
    uit = [(f"Tijd: {duur(x.staat.tijd)}", "dim")]
    if x.staat.vorige:
        uit.append((f"Eerst: {_vorige(x.staat)}", "dim"))
    if kladje := RS.klad(x.staat.antwoord):
        uit += [("", ""), ("Klad:", "bold"), *((f"  {k}", "") for k in kladje)]
    return uit


def kind_regels(r):
    """Wat het kind na het vrijgeven ziet: de punten, en per onderwerp een woord. Geen vergelijking met anderen."""
    breed = max(len(g.naam) for g in r.groepen)
    uit = [(score(r), "bold"), ("", "")]
    for g in r.groepen:
        teken, rol = {RS.ZIT_GOED: ("✔", "goed"), RS.BIJNA: ("›", "accent")}.get(g.woord, ("·", ""))
        uit.append((f"{teken} {g.naam:<{breed}}   {punten(g.gehaald) + ' op ' + str(g.meest):<9}" + (f"  {g.woord}" if g.woord != RS.WEINIG else ""), rol))
    fout = sum(x.hoe != RS.GOED for x in r.regels)
    if not fout:
        return uit + [("", ""), ("Alles juist. Knap gewerkt!", "goed")]
    vragen = "1 vraag was" if fout == 1 else f"{fout} vragen waren"
    return uit + [("", ""), (f"{vragen} nog niet juist. Bekijk ze samen met de uitleg.", ""), ("Ze komen ook terug bij Herhalen.", "dim")]


# ---- de klas ----------------------------------------------------------------------------------------------------------------

def klas(resultaten):
    """Welke vraag ging bij bijna iedereen fout? Dat zegt meer over de les of de vraag dan over het kind."""
    klaar = [r for r in resultaten if r.ingeleverd]
    if not klaar:
        return [("Er heeft nog niemand ingeleverd.", "dim")]
    scores = [r.score[0] for r in klaar]
    meest = klaar[0].score[1]
    wie = "1 kind" if len(klaar) == 1 else f"{len(klaar)} kinderen"
    uit = [(f"{wie} klaar  ·  gemiddeld {_een_na_de_komma(sum(scores) / len(scores))} op {meest}", "bold"), ("", ""),
           ("PER ONDERWERP", "accent")]
    for rij in zip(*(r.groepen for r in klaar)):
        woorden = Counter(g.woord for g in rij)
        uit.append((f"  {rij[0].naam}: " + " · ".join(f"{w} {woorden[w]}" for w in (RS.ZIT_GOED, RS.BIJNA, RS.NOG_OEFENEN, RS.WEINIG)
                                                     if woorden[w]), ""))
    uit += [("", ""), ("DE MOEILIJKSTE VRAGEN", "accent")]
    moeilijk = [m for m in RS.per_vraag(klaar) if m.fout]
    if not moeilijk:
        return uit + [("  ✔ Iedereen had alles juist.", "goed")]
    for m in moeilijk:
        bijna = m.aantal >= MOEILIJK_VANAF and 3 * m.fout >= 2 * m.aantal
        uit.append((f"  {m.fout} van {m.aantal} niet juist  ·  vraag {m.nummer}  {reeks.vraagtekst(m.vraag)}", "fout" if bijna else ""))
        fout = "  ·  ".join(f"{g} ({n}×)" if n > 1 else g for g, n in m.antwoorden)
        uit.append((f"        juist: {m.vraag.verwacht}" + (f"  ·  zij typten: {fout}" if fout else ""), "dim"))
    return uit


def _een_na_de_komma(p):
    return punten(round(float(p), 1))


# ---- bestanden -------------------------------------------------------------------------------------------------------------

def exporteer(resultaten, map_, titel):
    """Schrijft het verslag om af te drukken (TXT), elk antwoord (CSV, voor Excel) en alle gegevens (JSON). Geeft de paden."""
    map_ = Path(map_)
    map_.mkdir(parents=True, exist_ok=True)
    toets = resultaten[0].toets
    basis = f"Toets - {re.sub(r'[^-_ 0-9A-Za-zÀ-ÿ]', '', titel).strip()} - {toets.id}" + (
        f" - {re.sub(r'[^-_ 0-9A-Za-zÀ-ÿ]', '', resultaten[0].kind.naam).strip()}" if len({r.kind.id for r in resultaten}) == 1 else "")
    txt, tabel, alles = (map_ / f"{basis}.{einde}" for einde in ("txt", "csv", "json"))
    txt.write_text("\n".join(_tekst(resultaten, titel)) + "\n", encoding="utf-8")
    with open(tabel, "w", newline="", encoding="utf-8-sig") as f:   # met BOM: Excel leest dan UTF-8
        w = csv.writer(f, delimiter=";")
        w.writerow(["kind", "poging", "vraag nr", "onderwerp", "vraag", "antwoord", "juist antwoord", "resultaat", "punten", "op",
                    "verbeterd door ouder of leraar", "denkfout", "tijd (s)"])
        for r in resultaten:
            for x in r.regels:
                a = x.staat.antwoord or {}
                w.writerow([r.kind.naam, r.afname.poging, x.nummer, M.naam(toets.matrijs.regels[x.stuk.regel]), reeks.vraagtekst(x.vraag),
                            a.get("gegeven", ""), x.vraag.verwacht, x.hoe, punten(x.punten), x.meest, x.reden,
                            catalogus.denkfout(a["diagnose"]) if a.get("diagnose") and x.hoe == RS.FOUT else "", round(x.staat.tijd)])
    alles.write_text(json.dumps([_gegevens(r) for r in resultaten], ensure_ascii=False, indent=1), encoding="utf-8")
    return txt, tabel, alles


def _tekst(resultaten, titel):
    toets = resultaten[0].toets
    uit = [titel, f"{M.SOORTEN[toets.matrijs.soort].naam} · {leerjaren.NAMEN[toets.matrijs.leerjaar]} · ID {toets.id}", ""]
    if len({r.kind.id for r in resultaten}) > 1:
        uit += [t for t, _ in klas(RS.laatste(resultaten))] + [""]
    for r in resultaten:
        uit += ["=" * 78, f"{r.kind.naam} · {klok.datum(r.afname.begin)}", "", *(t for t, _ in regels(r)), ""]
    return uit


def _gegevens(r):
    af = r.afname
    return {"toets": r.toets.id, "titel": r.toets.matrijs.titel, "kind": r.kind.naam, "poging": af.poging, "versie": af.versie,
            "stand": af.staat, "begin": af.begin, "einde": af.einde, "limiet": af.limiet, "aanpassing": af.aanpassing.teksten, "gewerkt": round(af.gebruikt),
            "vrijgegeven": r.vrijgegeven, "gebeurd": af.gebeurd,
            "vragen": [{"nummer": x.nummer, "vraag": reeks.vraagtekst(x.vraag), "juist": x.vraag.verwacht, "resultaat": x.hoe, "eerst": x.eerst,
                        "reden": x.reden, "punten": float(x.punten), "op": x.meest, "tijd": round(x.staat.tijd),
                        "antwoord": (x.staat.antwoord or {}).get("gegeven"), "vorige": [a["gegeven"] for a in x.staat.vorige],
                        "klad": RS.klad(x.staat.antwoord)} for x in r.regels]}
