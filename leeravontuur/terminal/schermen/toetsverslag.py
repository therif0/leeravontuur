"""De resultaten van de toetsen (werk/toetsen.md, "Het verslag"): voor ouder/leraar in Rapporten › Toetsen en in Zevenmijl
Toetsen, en voor het kind na het vrijgeven. De tekst komt uit kern/toetsen/verslag.py."""

from ... import NAAM, NAAM_TOETSEN
from ...kern import klok, leerjaren
from ...kern.paden import documenten_map
from ...kern.toetsen import afname as AF
from ...kern.toetsen import publicatie as PB
from ...kern.toetsen import resultaat as RS
from ...kern.toetsen import toetsmap as TM
from ...kern.toetsen import verslag as VS
from ..resultaatoefenaar import FOUT, GOED, HALF, SPELFOUT, TERUG_NAAR_FOUT, ResultaatOefenaar
from ..scherm import ENTER, ENTER_TOETS, ESC
from ..toezicht import MAX_REDEN
from . import toetsbouwer as TB

PER_KEER = 8      # zoveel in een lijst; dan "Oudere toetsen" of "Volgende kinderen"
REDENEN = {GOED: ("het antwoord is ook juist", "een schrijffout", "mondeling uitgelegd"),
           HALF: ("de werkwijze is juist", "een deel is juist", "een schrijffout")}
REDENEN_OPNIEUW = ("ziek geweest", "technisch probleem", "om het nog eens te proberen")


def uit_lijst(app, kr, vraag, lijst, keuze, van=0, volgende="Volgende", vorige="Vorige", info=()):
    """Kiezen uit een lange lijst, PER_KEER tegelijk. keuze(x) = (label, uitleg). Geeft de plaats in de lijst, of None bij Esc."""
    van = min(van, max(0, len(lijst) - 1)) // PER_KEER * PER_KEER
    while True:
        nu = lijst[van:van + PER_KEER]
        verder, terug = van + PER_KEER < len(lijst), van > 0
        keuzes = [keuze(x) for x in nu] + [(volgende, "")] * verder + [(vorige, "")] * terug
        k = app.s.menu(kr, vraag, keuzes, koppen={len(nu): ""} if len(keuzes) > len(nu) else None, info=info)
        if k is None:
            return None
        if k < len(nu):
            return van + k
        van += PER_KEER if verder and k == len(nu) else -PER_KEER


# ---- de leraar ----------------------------------------------------------------------------------------------------------

def ververs(app, toetsen=None):
    """Het werk uit de toetsmap ophalen. Geeft de regels die de leraar daarover moet weten."""
    try:
        stuk = TM.haal_op(app.opslag, toetsen)
    except TM.MapWeg:
        return ["! De toetsmap is er nu niet: dit is wat er de vorige keer in stond. Wat je nu vrijgeeft, vertrekt later."]
    return [f"! {TB.hoeveel(stuk, 'bestand', 'bestanden')} in de toetsmap {'is' if stuk == 1 else 'zijn'} niet te lezen."] if stuk else []


def toetsen(app, kr):
    """Elke toets waar een kind aan begon, de nieuwste eerst."""
    n = 0
    while True:
        info = ververs(app)
        lijst = [p for p in PB.alle(app.opslag) if AF.van_toets(app.opslag, p.id)]
        if not lijst:
            return TB.zeg(app, kr, ["Er is nog geen toets gemaakt.", "", f"Een toets klaarzetten doe je in {NAAM_TOETSEN}."])
        n = uit_lijst(app, kr, "Welke toets?", lijst, lambda p: (PB.naam(p), toets_info(app, p)), n, "Oudere toetsen", "Nieuwere toetsen",
                      info)
        if n is None:
            return None
        een_toets(app, [*kr, PB.naam(lijst[n])], lijst[n])


def toets_info(app, p):
    resultaten, _ = RS.van_toets(app.opslag, p.toets)
    mijn = RS.laatste(resultaten)
    klaar = sum(r.ingeleverd for r in mijn)
    return f"{p.id} · {klok.datum(p.van or p.gemaakt)} · {klaar} van {TB.hoeveel(len(mijn), 'kind', 'kinderen')} klaar"


def een_toets(app, kr, p):
    n = 0
    while True:
        info = ververs(app, [p])       # ook wat de leraar hier net deed, vertrekt zo naar de toetsmap
        alle, stuk = RS.van_toets(app.opslag, p.toets)
        mijn = RS.laatste(alle)
        klaar = [r for r in mijn if r.ingeleverd]
        vrij = [r for r in klaar if not r.vrijgegeven]
        info += [f"! {TB.hoeveel(stuk, 'toets is', 'toetsen zijn')} niet meer te lezen."] if stuk else []
        niemand = "Er heeft nog niemand ingeleverd."
        k = app.s.menu(kr, f"{PB.naam(p)}  ·  ID {p.id}  ·  {leerjaren.NAMEN[p.toets.matrijs.leerjaar]}", [
            ("De kinderen", f"{len(klaar)} van {len(mijn)} klaar"), ("De klas", "wat ging goed, en welke vragen waren moeilijk?"),
            ("Vrijgeven", f"{TB.hoeveel(len(vrij), 'kind ziet', 'kinderen zien')} dan het resultaat" if vrij else "alles is al vrijgegeven"),
            ("Exporteren", "een verslag om af te drukken, en alles voor Excel")], start=n, info=info,
            grijs={i: niemand for i in ((1, 2) if not klaar else ())} or ({} if vrij else {2: "Alles is al vrijgegeven."}))
        if k is None:
            return
        n = k
        if k == 0:
            kinderen(app, [*kr, "De kinderen"], p)
        elif k == 1:
            app.s.lijst_lezer([*kr, "De klas"], VS.klas(mijn), [("Esc", "terug", ESC)], {ESC: None, **{e: None for e in ENTER}})
        elif k == 2:
            geef_vrij(app, vrij)
        else:
            exporteer(app, kr, alle, PB.naam(p))


def kinderen(app, kr, p):
    n = 0
    while True:
        alle, _ = RS.van_toets(app.opslag, p.toets)
        if not alle:
            return
        n = uit_lijst(app, kr, "Welk kind?", alle, lambda r: (
            r.kind.naam + (f" · poging {r.afname.poging}" if r.afname.poging > 1 else ""), VS.stand(r)), n, "Volgende kinderen", "Vorige kinderen")
        if n is None:
            return
        een_kind(app, [*kr[:-1], alle[n].kind.naam], p, alle[n])


def een_kind(app, kr, p, r):
    """Het verslag van één kind, met wat de leraar ermee kan doen."""
    while True:
        r = RS.laad(app.opslag, r.kind.id, p.toets, r.afname.poging)
        laatste = r.afname.poging == AF.laatste_poging(app.opslag, r.kind.id, p.id)
        knoppen = [("Enter", "elke vraag bekijken", ENTER_TOETS)]
        if r.ingeleverd and not r.vrijgegeven:
            knoppen.append(("V", "vrijgeven", ord("v")))
        if r.ingeleverd and laatste and not r.opnieuw:
            knoppen.append(("N", "nieuwe poging", ord("n")))
        knoppen += [("E", "exporteren", ord("e")), ("Esc", "terug", ESC)]
        toetsen_ = {actie: actie for _, _, actie in knoppen} | {ord(chr(a).upper()): a for _, _, a in knoppen if a in map(ord, "vne")}
        k = app.s.lijst_lezer(kr, VS.regels(r), knoppen, {**toetsen_, **{e: ENTER_TOETS for e in ENTER}, ESC: None})
        if k is None:
            return
        if k == ENTER_TOETS:
            vragen(app, kr, p, r)
        elif k == ord("v"):
            geef_vrij(app, [r])
        elif k == ord("n"):
            opnieuw(app, kr, r)
        else:
            exporteer(app, kr, [r], PB.naam(p))


def vragen(app, kr, p, r):
    """Elke vraag van dit kind; de leraar rekent een antwoord alsnog goed of half goed."""
    scherm, nr, melding = ResultaatOefenaar(app, kr, r), 0, ""
    while True:
        wat, nr = scherm.toon(nr, melding)
        melding = ""
        if wat == FOUT or wat == GOED and scherm.regels[nr].hoe == SPELFOUT:     # daar is geen reden meer nodig
            r.verbeter(scherm.regels[nr].nummer, wat, "een spelfout" if wat == GOED else "")
            melding = f"✔ {VS.HOE[wat]}"
        elif wat in (GOED, HALF):
            melding = verbeter(app, kr, p, r, scherm.regels[nr].nummer, wat)
        elif wat == TERUG_NAAR_FOUT:
            r.verbeter(scherm.regels[nr].nummer, "", "")
        elif wat:
            return


def verbeter(app, kr, p, r, nummer, hoe):
    """Met een reden, en voor iedereen die hetzelfde typte. Geeft de melding."""
    reden = kies_reden(app, kr, f"Waarom {VS.HOE[hoe]}?", REDENEN[hoe])
    if reden is None:
        return ""
    alle = [r]
    ook = RS.met_hetzelfde(RS.van_toets(app.opslag, p.toets)[0], r, nummer)
    if ook:
        k = app.s.menu(kr, f"{TB.hoeveel(len(ook), 'ander kind typte', 'andere kinderen typten')} hetzelfde. Ook daar {VS.HOE[hoe]}?", [
            ("Ja, voor allemaal", VS.namen(ook)), (f"Nee, alleen {r.kind.naam}", "")])
        if k is None:
            return ""
        alle += ook if k == 0 else []
    for x in alle:
        x.verbeter(nummer, hoe, reden)
    return f"✔ {VS.HOE[hoe]}" + (f", bij {len(alle)} kinderen" if len(alle) > 1 else "")


def kies_reden(app, kr, vraag, redenen):
    """Een reden uit de lijst of zelf getypt, of None bij Esc."""
    while True:
        k = app.s.menu(kr, vraag, [*((r.capitalize(), "") for r in redenen), ("Iets anders", "zelf typen")])
        if k is None or k < len(redenen):
            return None if k is None else redenen[k]
        if tekst := app.s.invoer(kr, "Welke reden?", max_lengte=MAX_REDEN, vrij=True):
            return tekst


def geef_vrij(app, resultaten):
    wie = resultaten[0].kind.naam if len(resultaten) == 1 else TB.hoeveel(len(resultaten), "kind", "kinderen")
    n = sum(r.na_te_kijken for r in resultaten)
    wacht = [f"! {TB.hoeveel(n, 'antwoord is', 'antwoorden zijn')} bijna juist en nog niet nagekeken. Dat telt dan als fout."] if n else []
    if app.s.bevestig(f"Vrijgeven voor {wie}?", [*wacht, "Het kind ziet dan zijn resultaat en bespreekt de foute vragen.",
                                                 "De toets telt dan mee. Verbeteren kan daarna niet meer."], "Vrijgeven", "Nog niet"):
        for r in resultaten:
            r.geef_vrij()
        app.herlaad_kind()


def opnieuw(app, kr, r):
    reden = kies_reden(app, kr, "Waarom een nieuwe poging?", REDENEN_OPNIEUW)
    if reden is not None:
        r.mag_opnieuw(reden)
        TB.zeg(app, kr, [f"✔ {r.kind.naam} mag deze toets nog eens maken.", "", "Het kind opent ze met hetzelfde ID.",
                         "Dit resultaat blijft bewaard."])


def mag_bewaren(app, kr):
    """Een bestand maken: in de demo niet."""
    if app.demo:
        TB.zeg(app, kr, ["In de demo wordt niets bewaard.", "", f"Met een licentie komt dit in Documenten › {NAAM}."])
    return not app.demo


def exporteer(app, kr, resultaten, titel):
    if not mag_bewaren(app, kr):
        return None
    try:
        paden = VS.exporteer(resultaten, documenten_map(), titel)
    except OSError as e:
        return TB.zeg(app, kr, [f"✘ Exporteren lukte niet: {e}"])
    return TB.zeg(app, kr, ["✔ Het verslag is opgeslagen:", "", *(f"  {p}" for p in paden), "", "Het TXT-bestand is om af te drukken.",
                            "Het CSV-bestand opent in Excel of LibreOffice Calc. In het JSON-bestand staat alles."])


# ---- het kind -----------------------------------------------------------------------------------------------------------

def voor_het_kind(app, kr, r):
    """Je resultaat, en dan de vragen die nog niet juist waren."""
    r.zag()
    fout = sum(x.hoe != RS.GOED for x in r.regels)
    knoppen = [("Enter", "bespreken" if fout else "ok", ENTER_TOETS), ("Esc", "terug", ESC)]
    k = app.s.lezer(kr, VS.kind_regels(r), knoppen, {**{e: True for e in ENTER}, ESC: None})
    if k and fout:
        scherm, nr, wat = ResultaatOefenaar(app, [*kr, "Bespreken"], r, leraar=False), 0, None
        while not wat:
            wat, nr = scherm.toon(nr)


def nieuwe_resultaten(app):
    """Bij de start van het gewone programma: een toets die de leraar vrijgaf en die het kind nog niet zag."""
    TM.werk_bij(app.opslag, app.kind.id)
    for p, r in RS.nieuw_voor(app.opslag, app.kind.id):
        voor_het_kind(app, [app_naam(p)], r)


def app_naam(p):
    return f"Je toets: {PB.naam(p)}"
