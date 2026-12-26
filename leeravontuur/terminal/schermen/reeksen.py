"""De reeksen die nog niet af zijn (1.3.0, kern/lopend.py): ▶ Verder in het hoofdmenu, en kiezen welke reeks stopt als
alle plaatsen vol zijn. Eén weg terug voor elke reeks: open_weer maakt het juiste scherm en speelt ze af."""

from ... import NAAM as HOOFD
from ...kern import foutlog, lopend
from ...kern.getal import met_eenheid
from ..kladblad import kort
from ..scherm import ENTER, ESC

UITLEG_X = 25  # in het hoofdmenu begint de uitleg op deze kolom: de plaats in de reeks moet er altijd bij passen


def open_van(app):
    """De lopende reeksen van dit kind. Zit er iets in van een toets die nog niet af is, dan wacht de reeks. Nooit een fout."""
    try:
        alle = lopend.open_reeksen(app.opslag, app.kind.id)
        dicht = app.dichte_vaardigheden()
        return [st for st in alle if not dicht & lopend.vaardigheden(st)] if dicht else alle
    except Exception as e:  # noqa: BLE001 (een voorstel mag het menu nooit breken)
        foutlog.schrijf("lopende reeksen", e)
        return []


def uitleg(st):
    """Naast de naam van een reeks: hoe ver ze is en wat er wacht."""
    return " · ".join([f"{st.gedaan} van {st.totaal}"] + ([f"{met_eenheid(st.pot, 'punten')} {'wacht' if st.pot == 1 else 'wachten'}"] if st.pot else []) +
                      (["bijna klaar!"] if st.bijna else []))


def voorstel(app):
    """(uitleg, actie) voor ▶ Verder als er een reeks wacht, anders None."""
    alle = open_van(app)
    if not alle:
        return None
    if len(alle) == 1:
        st = alle[0]
        waar = f" · vraag {st.gedaan + 1} van {st.totaal}"
        ruimte = app.avatar_links() - UITLEG_X - len(waar)
        return kort(st.naam, max(8, ruimte)) + waar, lambda: open_weer(app, st)
    return f"{len(alle)} reeksen wachten op je", lambda: kies(app)


def kies(app):
    """Meer dan één reeks open: welke?"""
    alle = open_van(app)
    k = app.s.menu([HOOFD, "Verder"], "Met welke reeks ga je verder?", [(st.naam, uitleg(st)) for st in alle])
    if k is not None:
        open_weer(app, alle[k])


def maak_plaats(app):
    """True als er plaats is voor een nieuwe reeks. Zijn alle plaatsen vol, dan kiest het kind: een reeks afmaken
    (daarna False: de nieuwe reeks begint niet vanzelf), een reeks stoppen, of terug."""
    while True:
        alle = lopend.open_reeksen(app.opslag, app.kind.id)
        if len(alle) < lopend.MAX_OPEN:
            return True
        kr = [HOOFD, "Open reeksen"]
        k = app.s.menu(kr, f"Je hebt al {len(alle)} reeksen die nog niet af zijn.",
                       [(st.naam, uitleg(st)) for st in alle],
                       info=["Maak er eerst een af, of kies welke je stopt."])
        if k is None:
            return False
        st = alle[k]
        weg = f"Stoppen en {met_eenheid(st.pot, 'punten')} verliezen" if st.pot else "Deze reeks stoppen"
        doe = app.s.menu(kr + [st.naam], f"{st.naam}: {uitleg(st)}", [(f"Verder met {st.naam}", ""), (weg, ""),
                                                                      ("Terug", "")])
        if doe == 0:
            open_weer(app, st)
            return False
        if doe == 1:
            st.laat_vallen()


def haal(app, st):
    """De reeks met haar vragen. Kan ze niet meer open (een nieuwe versie, kapotte gegevens), dan krijgt het kind zijn
    pot, een woordje uitleg, en is het antwoord None."""
    try:
        return lopend.Lopend.laad(st)
    except lopend.Onleesbaar:
        pot = st.pot
        st.betaal_uit()
        app.ververs_status()
        app.s.lezer([HOOFD, "Verder"], [
            ("Deze reeks kan niet meer open, sorry.", "bold"), ("", ""),
            (f"{'Het punt uit de pot is' if pot == 1 else f'De {pot} punten uit de pot zijn'} wel van jou." if pot else "Begin gerust een nieuwe reeks.", "goed")],
            [("Enter", "ok", ("ok",))], {k: None for k in (*ENTER, ESC, ("ok",))})
        return None


def open_weer(app, st):
    """Een lopende reeks verder spelen, en daarna het resultaat zoals bij elke reeks."""
    from ..oefenaar import Oefenaar
    from .eenheden import MatenOefenaar
    lp = haal(app, st)
    if lp is None:
        return
    lp.kader = {**lp.kader, "kr": [HOOFD, *lp.kader["kr"][1:]]}     # een reeks van vroeger bewaarde de oude naam van het programma
    if lp.begin:
        app.onthoud_oefening(dict(lp.begin, af=False))
    app.gebruik.onderwerp(app.log_id(lp.begin) if lp.begin else "herhalen")
    scherm = {c.scherm_id: c for c in (Oefenaar, MatenOefenaar)}[lp.kader["scherm"]](app, lp.kader["kr"])
    items = lp.items
    res, gestopt = scherm.ga_verder(lp)
    if lp.modus == "herhaalbak":
        app.herhaal_resultaat(items, res, scherm.wacht_regel(gestopt))
        return
    nog = scherm.na_verder(res, gestopt)
    if scherm.af and lp.modus == "gemengd":
        from .gemengd import ouder_keuze_af
        ouder_keuze_af(app)
    if nog:
        actie = app._vorige_voorstel()
        if actie:
            actie[1]()
