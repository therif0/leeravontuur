"""Een toets delen met een collega, en een toets van een collega openen (kern/toetsen/deel.py)."""

from ... import NAAM_TOETSEN
from ...kern import klok, leerjaren
from ...kern.paden import van_tekst
from ...kern.toetsen import deel as DL
from ...kern.toetsen import matrijs as M
from ...kern.toetsen import publicatie as PB
from ...kern.toetsen import toetsmap as TM
from ...kern.toetsen.recept import AndereVragen, ReceptFout
from .. import klembord
from . import toetsbouwer as TB
from .toetsverslag import mag_bewaren, uit_lijst

GEHEIM = ["! Wie de code of het bestand opent, ziet alle antwoorden. Geef ze alleen aan een collega.",
          "Kinderen krijgen alleen het ID."]
REGELS, BREED = 20, 100       # zoveel plaats is er om een deelcode te plakken


def delen(app, kr, p):
    kr = [*kr, "Delen"]
    n = 0
    while True:
        n = app.s.menu(kr, f"{PB.naam(p)}  ·  ID {p.id}", [
            ("Deelcode kopiëren", "naar het klembord, om in een mail te plakken"),
            ("Toetsbestand maken", "werkt ook als de andere computer een andere versie heeft")], info=GEHEIM, start=n)
        if n is None:
            return p
        (kopieer if n == 0 else maak_bestand)(app, kr, p)


def kopieer(app, kr, p):
    if klembord.kopieer(DL.code(p)):
        TB.zeg(app, kr, ["✔ De deelcode staat op het klembord.", "", "Plak ze in een mail aan je collega (Ctrl+V).",
                         f"Hij opent ze in {NAAM_TOETSEN} › Voor ouder of leraar › Toets openen.", "", *GEHEIM])
    else:
        TB.zeg(app, kr, ["! Het klembord werkt niet op deze computer.", "", "Maak een toetsbestand: dat werkt altijd."])


def maak_bestand(app, kr, p):
    if not mag_bewaren(app, kr):
        return
    try:
        pad = DL.bewaar_bestand(p)
    except OSError as e:
        return TB.zeg(app, kr, [f"✘ Bewaren lukte niet: {e}"])
    TB.zeg(app, kr, ["✔ Het toetsbestand is opgeslagen:", "", f"  {pad}", "", "Stuur het als bijlage, of zet het op een USB-stick.", "", *GEHEIM])


# ---- openen ----------------------------------------------------------------------------------------------------------------

def openen(app, kr):
    """Een toets van een collega bij de eigen toetsen zetten. Geeft de Publicatie, of None."""
    kr = [*kr, "Toets openen"]
    while True:
        k = app.s.menu(kr, "Waar staat de toets?", [
            ("Een deelcode", "van een collega: kopieer ze eerst uit de mail (Ctrl+C)"), ("Een toetsbestand", f"van een collega: het eindigt op {DL.EINDE}"),
            *([("Een kopie uit de toetsmap", "een toets die niet op deze computer staat")] if TM.map_van(app.opslag) else [])])
        if k is None:
            return None
        if p := (van_code, van_bestand, van_kopie)[k](app, kr):
            return p


def van_code(app, kr):
    """Staat er een deelcode op het klembord, dan is dat ze; anders plakt de leraar ze zelf."""
    tekst = klembord.lees()
    if not DL.is_code(tekst):
        rijen = app.s.regels_invoer(kr, "Plak de deelcode (Ctrl+V, of rechts klikken):", max_regels=REGELS, max_lengte=BREED, klaar="openen",
                                    uitleg=[f"Ze begint met {DL.CODE}. Druk daarna F2."])
        if not rijen:
            return None
        tekst = "".join(rijen)
    return probeer(app, kr, DL.van_code, tekst)


def van_bestand(app, kr):
    lijst = DL.bestanden()
    n = uit_lijst(app, kr, "Welk bestand?", [*lijst, None], lambda pad: ("Een andere plaats", "typ waar het staat") if pad is None else (
        pad.name, f"{pad.parent.name} · {klok.datum(klok.van_bestand(pad))}"),
        info=() if lijst else ["Geen toetsbestand gevonden in Documenten, Downloads of op het bureaublad."])
    if n is None:
        return None
    pad = [*lijst, None][n]
    if pad is None:
        tekst = app.s.invoer(kr, "Waar staat het bestand? (sleep het in dit venster, of typ het pad)", max_lengte=300, breedte=100, vrij=True)
        if not tekst:
            return None
        pad = van_tekst(tekst)
    return probeer(app, kr, DL.lees_bestand, pad)


def van_kopie(app, kr):
    """Een toets terughalen: op een nieuwe computer, of als ze gewist werd. Geeft de Publicatie, of None."""
    try:
        lijst = TM.kopieen(app.opslag)
    except TM.MapWeg as e:
        return TB.zeg(app, kr, [f"✘ {e}"])
    if not lijst:
        return TB.zeg(app, kr, ["Alle toetsen uit de toetsmap staan al op deze computer."])
    n = uit_lijst(app, kr, "Welke toets?", lijst, lambda p: (PB.naam(p), f"{p.id} · {leerjaren.NAMEN[p.toets.matrijs.leerjaar]} · {klok.datum(p.gemaakt)}"))
    return None if n is None else DL.voeg_toe(app.opslag, lijst[n])


def probeer(app, kr, lees, wat):
    """Toont wat erin zit en vraagt of het bij de toetsen mag. Geeft de Publicatie, of None."""
    try:
        p = lees(wat)
    except (ReceptFout, AndereVragen) as e:
        return TB.zeg(app, kr, [f"✘ {e}"])
    m = p.toets.matrijs
    if PB.laad(app.opslag, p.id):
        TB.zeg(app, kr, [f"{PB.naam(p)} ({p.id}) staat al bij je toetsen."])
        return DL.voeg_toe(app.opslag, p)
    if not app.s.bevestig(f"{PB.naam(p)}  ·  ID {p.id}", [
            f"{M.SOORTEN[m.soort].naam} · {leerjaren.NAMEN[m.leerjaar]} · {TB.hoeveel(len(p.toets.vragen), 'vraag', 'vragen')} · gemaakt met {p.versie}",
            "✔ Precies dezelfde vragen als bij je collega."], "Bij mijn toetsen zetten", "Niet nodig"):
        return None
    return DL.voeg_toe(app.opslag, p)
