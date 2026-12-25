"""Een toets in een klas (kern/toetsen/toetsmap.py): de toetsmap, het toetswachtwoord, de aanpassingen van elk kind, en een kind dat
geen account heeft op deze computer."""

from dataclasses import replace

from ... import NAAM_TOETSEN
from ...kern import wachtwoord
from ...kern.paden import van_tekst
from ...kern.toetsen import aanpassing as AP
from ...kern.toetsen import publicatie as PB
from ...kern.toetsen import toetsmap as TM
from . import toetsbouwer as TB
from .kinderen import pincode_ok
from . import toetsverslag as TV

TITEL = "De toetsmap"
UITLEG = ["Een gedeelde map van de school, of een USB-stick. Daar staan de toetsen en de resultaten van de klas.",
          "Stel ze op elke computer één keer in."]


# ---- de toetsmap -------------------------------------------------------------------------------------------------------------

def map_info(app):
    pad = TM.map_van(app.opslag)
    return str(pad) if pad else "voor een klas met meer computers"


def toetsmap(app, kr):
    """De map kiezen, veranderen of niet meer gebruiken. True als er daarna een map is."""
    kr, pad = [*kr, TITEL], TM.map_van(app.opslag)
    if TM.van_ict():
        TB.zeg(app, kr, [str(pad), "", "Deze map is ingesteld door ICT (LEERAVONTUUR_TOETSMAP)."])
        return True
    if pad and (k := app.s.menu(kr, str(pad), [("Een andere map", ""), ("Geen toetsmap meer", "de toetsen op deze computer blijven")])) != 0:
        if k == 1:
            TM.zet_map(app.opslag, None)
        return k is None
    if not TV.mag_bewaren(app, kr):
        return False
    uitleg = UITLEG
    while True:
        tekst = app.s.invoer(kr, "Waar staat de map? (sleep ze in dit venster, of typ het pad)", str(pad or ""), 300, uitleg=uitleg,
                             breedte=100, vrij=True)
        if not tekst:
            return False
        nieuw = van_tekst(tekst)
        try:
            TM.probeer_map(nieuw)
        except TM.MapWeg:
            uitleg = [f"! In {nieuw} kan het programma niet schrijven.", "Bestaat de map? Is de stick erin, of het netwerk aan?"]
            continue
        TM.zet_map(app.opslag, nieuw)
        TB.zeg(app, kr, [f"✔ De toetsmap is {nieuw}", "", *kopieer(app)])
        return True


def kopieer(app):
    """Zet de toetsen in de toetsmap die er nog niet in staan. Geeft wat erover te zeggen is, in regels."""
    if app.demo or not TM.map_van(app.opslag):
        return []
    try:
        TM.kopieer(app.opslag)
    except TM.MapWeg as e:
        return [f"! {e}", "  Je toetsen komen er later vanzelf in."]
    return ["✔ Elke toets die je maakt, komt vanzelf in de toetsmap.",
            "  Een kind opent ze op elke computer met deze map. Ze start met het wachtwoord van ouder/leraar daar."]


# ---- een toets voor de klas -----------------------------------------------------------------------------------------------------

def klas_info(p):
    return "staat in de toetsmap" if p.klas else "één toetswachtwoord voor alle computers"


def voor_de_klas(app, kr, p):
    """De toets in de toetsmap zetten, met een toetswachtwoord. Geeft de toets zoals ze nu is."""
    kr = [*kr, "Voor een klas"]
    if not TM.map_van(app.opslag) and not toetsmap(app, kr):
        return p
    if not p.klas:
        gehasht = p.wachtwoord or toetswachtwoord(app, kr)
        return zet_klaar(app, kr, replace(p, wachtwoord=gehasht)) if gehasht else p
    while True:
        k = app.s.menu(kr, f"{PB.naam(p)}  ·  ID {p.id}", [
            ("Een ander toetswachtwoord", "dan geldt het oude niet meer"),
            ("Opnieuw in de toetsmap zetten", "bv. na een andere stick")], info=[f"De toets staat in {TM.map_van(app.opslag)}"])
        if k is None:
            return p
        if k == 1:
            p = zet_klaar(app, kr, p)
        elif gehasht := toetswachtwoord(app, kr):
            p = zet_klaar(app, kr, replace(p, wachtwoord=gehasht))


def toetswachtwoord(app, kr):
    """Kiezen, 2 keer getypt. Geeft het gehasht, of None bij Esc."""
    eerst = uitleg = [f"Minstens {TM.MINSTENS} tekens, bv. 3 woorden. Hiermee start, pauzeer en hervat je de toets op elke computer.",
                      "Neem nooit je wachtwoord van ouder/leraar: dit staat, onleesbaar gemaakt, op elke computer."]
    while True:
        ww = app.s.invoer(kr, "Kies een toetswachtwoord:", verborgen=True, max_lengte=40, uitleg=uitleg)
        if ww is None:
            return None
        if len(ww) < TM.MINSTENS:
            uitleg = [f"! Dat is te kort: minstens {TM.MINSTENS} tekens.", *eerst]
        elif wachtwoord.controleer(ww, app.opslag.ouder_wachtwoord() or ""):
            uitleg = ["! Dat is je wachtwoord van ouder/leraar. Kies een ander.", *eerst]
        elif (nog := app.s.invoer(kr, "Typ hetzelfde toetswachtwoord nog eens:", verborgen=True, max_lengte=40)) is None:
            return None
        elif nog != ww:
            uitleg = ["! De twee waren niet gelijk. Probeer opnieuw.", *eerst]
        else:
            return wachtwoord.maak(ww)


def zet_klaar(app, kr, p):
    """In de map zetten en het zeggen. Lukt het niet, dan verandert er niets. Geeft de toets zoals ze nu is."""
    try:
        nieuw = TM.zet_klaar(app.opslag, p)
    except TM.MapWeg as e:
        TB.zeg(app, kr, [f"✘ {e}", "", "Er is niets veranderd."])
        return PB.laad(app.opslag, p.id)
    TB.zeg(app, kr, [f"✔ {PB.naam(p)} staat in de toetsmap. Haar ID is  {p.id}", "", "Zo opent een kind ze, op elke computer met deze toetsmap:",
                     f"  1. Start {NAAM_TOETSEN}.", f"  2. Kies Een toets maken en typ {p.id}.",
                     "  3. Kies je naam, of typ je voornaam en je klasnummer.", "", f"Starten: {TB.venster(p.van, p.tot)}."])
    return nieuw


def verander(app, kr, p, **velden):
    """Een ander uur of andere aanpassingen; bij een klastoets ook in de map."""
    p2 = replace(p, **velden)
    return zet_klaar(app, kr, p2) if p.klas else PB.verander(app.opslag, p, **velden)


# ---- aanpassingen ----------------------------------------------------------------------------------------------------------------

def kies_aanpassing(app, kr, wie, nu, bewaar=lambda _: None):
    """Alle maatregelen van dit kind; bewaar(Aanpassing) na elke keuze. Geeft de laatste stand."""
    n = 0
    while True:
        keuzes = [("Tijd", AP.tijd_tekst(nu.tijd))] + [(label, ("ja" if getattr(nu, veld) else "nee") + f" · {uitleg}") for veld, label, uitleg in MAATREGELEN]
        n = app.s.menu(kr, f"Wat krijgt {wie} bij een toets?", keuzes, start=n, koppen={4: "ALLEEN VOOR HET VERSLAG"}, info=[
            "We bewaren de maatregel, nooit waarom.",
            "De hulp mag niet meten wat de toets meet: geen rekenmachine bij tafels, niet voorlezen bij begrijpend lezen."])
        if n is None:
            return nu
        if n:
            veld = MAATREGELEN[n - 1][0]
            nu = replace(nu, **{veld: not getattr(nu, veld)})
        elif (tijd := kies_tijd(app, kr, wie, nu.tijd)) is not None:
            nu = replace(nu, tijd=tijd)
        bewaar(nu)


MAATREGELEN = (("delen", "In delen", "na elk deel vanzelf een pauze"),
               ("spelfout", "Een spelfout telt niet", "bijna juist: jij beslist. Niet bij Spelling en werkwoorden"),
               ("lucht", "Meer lucht in teksten", "een lege regel tussen de zinnen"),
               ("voorgelezen", "Voorgelezen", "iemand leest de vragen voor"),
               ("rekenmachine", "Rekenmachine mag", "een echte, naast de computer"))


def kies_tijd(app, kr, wie, nu):
    """Hoeveel % meer tijd, of AP.ZONDER; None bij Esc."""
    keuzes = list(AP.TIJDEN)
    eigen = nu not in keuzes
    k = app.s.menu([*kr, "Tijd"], f"Hoeveel tijd krijgt {wie}?", [
        ("Zoals iedereen", ""), ("25 % meer", "35 minuten worden er 44"), ("50 % meer", "35 minuten worden er 53"), ("Geen tijdslimiet", ""),
        ("Een eigen getal", f"nu {nu} %" if eigen else "")], start=4 if eigen else keuzes.index(nu),
        info=["Het kind ziet alleen zijn eigen minuten."])
    if k is None or k < len(keuzes):
        return None if k is None else keuzes[k]
    t = app.s.invoer([*kr, "Tijd"], "Hoeveel % meer tijd?", str(nu) if eigen else "", 3, cijfers=True, uitleg=[f"Van 1 tot {AP.MEEST}."])
    return min(AP.MEEST, int(t)) if t else None


def aanpassingen(app, kr, p):
    """Voor deze ene toets: per kind op deze computer, en per klasnummer voor een kind zonder account."""
    kr, n = [*kr, "Aanpassingen"], 0
    while True:
        kinderen = app.opslag.kinderen()
        nummers = sorted((w for w in p.aanpassingen if w.isdigit()), key=int)
        lijst = [(k.id, k.naam, AP.voor(p, k, app.opslag.instellingen_van(k.id))) for k in kinderen]
        lijst += [(w, f"Klasnummer {w}", AP.lees(p.aanpassingen[w])) for w in nummers] + [("", "Een klasnummer erbij", None)]
        n = TV.uit_lijst(app, kr, "Wie krijgt bij deze toets iets anders?", lijst, lambda x: (
            x[1], "een kind zonder account op zijn computer" if x[2] is None else x[2].tekst + (" · enkel bij deze toets" if x[0] in p.aanpassingen else "")),
            n, info=["Wat je bij Kinderen › kind › Aanpassingen koos, geldt vanzelf bij elke toets."])
        if n is None:
            return p
        wie, naam, nu = lijst[n]
        if not wie:
            wie = app.s.invoer(kr, "Welk klasnummer?", max_lengte=2, cijfers=True)
            if not wie or not int(wie):
                continue
            wie = str(int(wie))
            naam, nu = f"klasnummer {wie}", AP.lees(p.aanpassingen.get(wie))
        nieuw = kies_aanpassing(app, [*kr, naam], naam, nu)
        if nieuw != nu:
            p = verander(app, kr, p, aanpassingen={**p.aanpassingen, wie: nieuw.data()})


def aanpassingen_info(p):
    n = len(p.aanpassingen)
    return f"{TB.hoeveel(n, 'kind', 'kinderen')} enkel bij deze toets" if n else "meer tijd, in delen … voor een kind"


# ---- het kind ---------------------------------------------------------------------------------------------------------------------

def wie_ben_jij(app, p):
    """Een kind op deze computer, of zijn voornaam en klasnummer. None bij Esc."""
    kr = [PB.naam(p)]
    kinderen = app.opslag.kinderen()
    n = TV.uit_lijst(app, kr, "Wie ben jij?", [None, *kinderen], lambda k: (k.naam, "") if k else (
        "Ik sta er niet bij", "typ je voornaam en je klasnummer")) if kinderen else 0
    if n is None:
        return None
    if n:
        kind = kinderen[n - 1]
        return kind if pincode_ok(app, kind) else None
    naam = nummer = ""
    while not naam:
        naam = app.s.invoer(kr, "Wat is je voornaam?", naam, TM.NAAM - 5)
        if naam is None:
            return None
    while not nummer or not int(nummer):
        nummer = app.s.invoer(kr, f"Hallo {naam}! Wat is je klasnummer?", max_lengte=2, cijfers=True)
        if nummer is None:
            return None
    return TM.gast(app.opslag, naam, nummer, p.toets.matrijs.leerjaar) or app.s.niet_bewaard(kr)
