"""Starten zonder licentie, en het begin van de demo (kern/demo.py, werk/licentie.md)."""

from ... import NAAM as HOOFD
from ...kern import demo as DM
from ...kern import licentie, onboarding
from .. import curriculum as CU
from ..scherm import ENTER, ESC

NIETS_BEWAARD = "Dit is de demo: alles is open, maar er wordt niets bewaard."


def zonder_licentie(app):
    """De licenties staan aan en er is geen geldige: de demo, een sleutel invoeren, of als ouder/leraar bij wat al bewaard was
    (rapporten en export blijven van het gezin, ook na de licentie). Geeft True voor de demo, False zodra er een geldige licentie is."""
    from .ouder import Ouderdeel
    while not app.lic.geldig:
        keuzes = [("Demo", "alles bekijken; er wordt niets bewaard"),
                  ("Licentie", "een licentiesleutel invoeren")]
        info = [licentie.uitleg(app.lic)]
        if app.opslag.kinderen():
            keuzes.append(("Ouder/leraar", "de bewaarde rapporten bekijken en exporteren"))
            info.append("De gegevens van de kinderen blijven op deze computer staan.")
        k = app.s.menu([HOOFD, "Licentie"], "Hoe wil je starten?", keuzes, info=info)
        if k is None:
            raise SystemExit
        if k == 0:
            return True
        deel = Ouderdeel(app)
        (deel.licentie if k == 1 else deel.open)()
    return False


def begin(app):
    """Het begin van de demo: een demokind, een democlas of leeg beginnen."""
    kr = [HOOFD, "Demo"]
    k = app.s.menu(kr, "Wat wil je zien?", [
        ("Een demokind", "Mila, 5de leerjaar, ± 3 weken geoefend (voor een ouder)"),
        ("Een democlas", "5 kinderen, ± 3 weken geoefend (voor een school)"),
        ("Leeg beginnen", "zelf een kind aanmaken, zoals bij de eerste start")], info=[NIETS_BEWAARD])
    if k is None or k == 2:
        return
    onboarding.klaar(app.opslag)   # vóór het laden: anders krijgen de demokinderen de instaptoets
    themas = [(d.id, d.label, list(ids)) for _, d, ids in CU.gemengd_themas()]
    app.s.nieuw(kr, [])  # een democlas duurt even: zeg het, zodat niemand het venster sluit
    app.s.put(3, 4, "De demogegevens worden gemaakt. Even geduld …", "info")
    app.s.win.refresh()
    nieuw = DM.laad(app.opslag, themas, klas=(k == 1))
    app.s.lezer(kr, [(f"✔ Geladen: {', '.join(x.naam for x in nieuw)}.", "goed"),
                     ("Kies een kind bij Wie ben jij?, of bekijk de rapporten bij Ouder/leraar.", "")],
                [("Enter", "verder", ("ok",))], {x: None for x in (*ENTER, ESC, ("ok",))})
