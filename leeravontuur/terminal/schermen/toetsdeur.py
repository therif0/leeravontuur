"""De deur naar de toetsen, los van het oefenen (werk/toetsen.md): `--toets` en `--toetsid K7M4P`.

Het kind typt het ID van zijn leraar en kiest zijn naam. De leraar typt zijn wachtwoord en maakt, bekijkt of verandert toetsen."""

from ... import NAAM_TOETSEN
from ...kern import klok, leerjaren
from ...kern.toetsen import afname as AF
from ...kern.toetsen import matrijs as M
from ...kern.toetsen import ontwerp as OW
from ...kern.toetsen import publicatie as PB
from ...kern.toetsen import raming as R
from ...kern.toetsen import toetsmap as TM
from ...kern.toetsen.recept import ID_LENGTE
from .. import nakijkoefenaar as NO
from ..scherm import TerugNaar
from . import toetsbouwer as TB
from . import toetsdelen as TD
from . import toetsdruk as TP
from . import toetsklas as TK
from . import toetsverslag as TV
from .kinderen import kies_kind
from .toetsstart import ToetsStart

KR = [TB.HOOFD]


def open_deur(app, id_=""):
    """Tot het kind of de leraar klaar is. id_ = meteen naar deze toets."""
    TM.werk_bij(app.opslag)      # werk van de vorige keer dat nog niet in de toetsmap staat
    if id_:
        return kind_toets(app, id_)
    while True:
        try:
            k = app.s.menu(KR, "Wat wil je doen?", [("Een toets maken", "met het ID van je ouder of leraar"),
                                                    ("Voor ouder of leraar", "toetsen klaarzetten, met wachtwoord")], esc="stoppen")
            if k is None:
                return None
            if k == 0:
                kind_toets(app)
            else:
                leraar(app)
        except TerugNaar:
            continue


# ---- het kind -----------------------------------------------------------------------------------------------------------

def kind_toets(app, id_=""):
    p = zoek(app, id_)
    if p is None:
        return
    kind = TK.wie_ben_jij(app, p) if p.klas else kies_kind(app)
    if kind is not None:
        app.activeer(kind)
        ToetsStart(app, p).open()


def zoek(app, id_=""):
    """De toets met dit ID, of het kind typt een ander. None bij Esc."""
    uitleg = ["Je krijgt het ID van je ouder of leraar. Het heeft 5 letters en cijfers, bijvoorbeeld K7M4P."]
    while True:
        id_ = "".join(id_.split()).upper()
        if id_ and (p := TM.zoek(app.opslag, id_)):
            return p
        if id_:
            uitleg = [f"! De toets {id_} staat niet op deze computer{' of in de toetsmap' if TM.map_van(app.opslag) else ''}.", "Kijk of je het ID juist typte, of vraag het aan je ouder of leraar."]
        id_ = app.s.invoer([*KR, "Een toets maken"], "Welk ID heeft je toets?", "", ID_LENGTE, uitleg=uitleg)
        if id_ is None:
            return None


# ---- de leraar ----------------------------------------------------------------------------------------------------------

def leraar(app):
    from .ouder import Ouderdeel
    if not Ouderdeel(app).toegang():
        return
    while True:
        kopie = TK.kopieer(app)
        ontwerpen, toetsen = OW.alle(app.opslag), PB.alle(app.opslag)
        n = len(ontwerpen) + len(toetsen)
        k = app.s.menu([*KR, "Voor ouder of leraar"], "Toetsen voor de klas of voor thuis",
                       [("Nieuwe toets", "in 6 stappen, je kan altijd terug"),
                        ("Mijn toetsen", TB.hoeveel(n, "toets", "toetsen") if n else ""),
                        ("Toets openen", "van een collega, of een kopie uit de toetsmap"),
                        ("Resultaten", "wat de kinderen maakten: verbeteren en vrijgeven"),
                        (TK.TITEL, TK.map_info(app))], start=1 if ontwerpen else 0,
                       grijs=None if n else {1: "Je hebt nog geen toetsen."})
        if k is None:
            return
        if k == 0:
            bouw(app, nieuw_ontwerp(app))
        elif k == 1:
            mijn_toetsen(app, kopie)
        elif k == 2:
            if p := TD.openen(app, KR):
                een_toets(app, p)
        elif k == 3:
            TV.toetsen(app, [*KR, "Resultaten"])
        else:
            TK.toetsmap(app, KR)


def nieuw_ontwerp(app):
    laatste = app.opslag.kind(app.opslag.algemeen("laatste_kind") or "")
    return OW.nieuw(leerjaar=laatste.leerjaar if laatste else "5")


def bouw(app, ontwerp):
    p = TB.Bouwer(app, ontwerp).open()
    if p:
        TB.zeg(app, [*KR, PB.naam(p)], [
            f"✔ De toets staat klaar. Haar ID is  {p.id}", "", "Zo opent een kind ze op deze computer:",
            f"  1. Start {NAAM_TOETSEN}.", "  2. Kies Een toets maken.", f"  3. Typ {p.id} en kies je naam.", "",
            f"Starten: {TB.venster(p.van, p.tot)}.", "", "Voor een klas met meer computers, of delen met een collega: kies ze bij Mijn toetsen.",
            *TK.kopieer(app)])
    return p


def mijn_toetsen(app, uitleg=()):
    """Alle toetsen en ontwerpen, de nieuwste eerst; de ontwerpen bovenaan."""
    n = 0
    while True:
        lijst = [*OW.alle(app.opslag), *PB.alle(app.opslag)]
        if not lijst:
            return
        n = TV.uit_lijst(app, [*KR, "Mijn toetsen"], "Kies een toets", lijst, lambda x: (titel(x), info(app, x)), n,
                         "Oudere toetsen", "Nieuwere toetsen", info=uitleg)
        if n is None:
            return
        (een_ontwerp if isinstance(lijst[n], OW.Ontwerp) else een_toets)(app, lijst[n])


def titel(x):
    return x.titel if isinstance(x, OW.Ontwerp) else PB.naam(x)


def info(app, x):
    if isinstance(x, OW.Ontwerp):
        return "nog niet gepubliceerd" + (" · variant B" if x.variant_van else "")
    m, n = x.toets.matrijs, len(AF.van_toets(app.opslag, x.id))
    return (f"{x.id} · {M.SOORTEN[m.soort].naam.lower()} · {leerjaren.NAMEN[m.leerjaar]} · {TB.hoeveel(len(x.toets.vragen), 'vraag', 'vragen')}"
            f" · {klok.datum(x.van or x.gemaakt)}" + (f" · {TB.hoeveel(n, 'kind begon', 'kinderen begonnen')}" if n else ""))


def een_ontwerp(app, o):
    k = app.s.menu([*KR, "Mijn toetsen", o.titel], o.titel, [
        ("Verder werken", f"bij stap {o.stap + 1}: {TB.STAPPEN[o.stap].lower()}"), ("Wissen", "deze toets is nog niet gepubliceerd")])
    if k == 0:
        bouw(app, o)
    elif k == 1 and app.s.bevestig(f"{o.titel} wissen?", "Je kan dit niet ongedaan maken.", "Wissen", "Houden"):
        o.wis(app.opslag)


def een_toets(app, p):
    kr = [*KR, "Mijn toetsen", PB.naam(p)]
    TV.ververs(app, [p])
    while True:
        begonnen = len(AF.van_toets(app.opslag, p.id))
        keuzes = [("Resultaten", TV.toets_info(app, p).split(" · ")[-1], resultaten)] * bool(begonnen) + [
                  ("Vragen en oplossingen", "wat de kinderen krijgen", bekijk),
                  ("Wanneer", TB.venster(p.van, p.tot), wanneer),
                  ("Voor een klas", TK.klas_info(p), TK.voor_de_klas),
                  ("Aanpassingen", TK.aanpassingen_info(p), TK.aanpassingen),
                  ("Proefrit", "maak ze zelf; er wordt niets bewaard", proefrit),
                  ("Afdrukken", "op papier, met een verbetersleutel", TP.afdrukken),
                  ("Nieuwe toets hiervan", "een kopie om te veranderen" + ("" if p.variant_van else ", of een variant B"), nieuwe),
                  ("Delen", "met een collega: een deelcode of een bestand", TD.delen),
                  ("Wissen", "", wis)]
        k = app.s.menu(kr, f"{PB.naam(p)}  ·  ID {p.id}", [x[:2] for x in keuzes],
                       grijs={len(keuzes) - 1: "Er begonnen al kinderen aan: hun werk blijft bewaard."} if begonnen else None)
        if k is None:
            return
        uit = keuzes[k][2](app, kr, p)
        if uit is None:
            return
        p = uit


# Elke actie geeft de toets om bij te blijven, of None = terug naar de lijst.

def bekijk(app, kr, p):
    nr = 0
    alle = [True] * len(p.toets.vragen)
    while True:
        wat, nr = NO.NakijkOefenaar(app, kr, p.toets, lambda: alle, lambda _: None, wissel=False, haal_weg=False).toon(nr)
        if wat:
            return p


def resultaten(app, kr, p):
    TV.een_toets(app, [*kr, "Resultaten"], p)
    return p


def wanneer(app, kr, p):
    nieuw = TB.kies_venster(app, kr, p.van, p.tot)
    if nieuw is not None:
        p = TK.verander(app, kr, p, van=nieuw[0], tot=nieuw[1])
    return p


def proefrit(app, kr, p):
    TB.proefrit(app, p.toets, R.minuten(R.van_toets(p.toets)))
    return p


def nieuwe(app, kr, p):
    if p.variant_van:                 # van een variant B maak je geen variant
        return kopie(app, kr, p)
    k = app.s.menu([*kr, "Nieuwe toets hiervan"], PB.naam(p), [
        ("Variant B", "zelfde onderwerpen, andere vragen: voor wie ziek was of ernaast zit"),
        ("Kopie maken", "om iets te veranderen: een nieuwe toets met een eigen ID")])
    return p if k is None else (variant_b, kopie)[k](app, kr, p)


def variant_b(app, kr, p):
    bouw(app, OW.variant_b(p))


def kopie(app, kr, p):
    if (nieuwe := TB.titel_vragen(app, kr, p.toets.matrijs.titel)) is None:
        return p
    o = OW.kopie(p, nieuwe)
    o.bewaar(app.opslag)
    bouw(app, o)


def wis(app, kr, p):
    if not app.s.bevestig(f"{PB.naam(p)} wissen?", "Dan kan niemand deze toets nog openen." + (" Terughalen kan met Toets openen." if p.kopie else ""), "Wissen", "Houden"):
        return p
    if TM.in_de_map(app.opslag, p):
        try:
            TM.haal_weg(app.opslag, p)
        except TM.MapWeg as e:
            TB.zeg(app, kr, [f"✘ {e}", "", "Er is niets gewist."])
            return p
    PB.wis(app.opslag, p.id)
