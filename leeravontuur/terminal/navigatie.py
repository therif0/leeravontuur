"""De menu's van het leerplan: Vak → Domein → Onderwerp + toets, en de Spiekbrieven.

Alles komt uit terminal/curriculum; hier staan geen namen van vakken, domeinen of onderwerpen. Een modus is een
toets op het gemarkeerde onderwerp, nooit een menu: na de toets komt hoogstens de bestaande keuze "Hoe moeilijk?"."""

from dataclasses import dataclass

from ..kern import niet_geleerd as NG
from . import curriculum as CU
from .scherm import TerugNaar

ALLES_OP_1_BLAD = "Alles op 1 blad"


def modi_voor(app, onderwerp):
    """De modi die dit kind nu kan kiezen: 60 seconden alleen als de ouder de timer zichtbaar liet."""
    return {m: f for m, f in onderwerp.modi.items() if m != "60s" or app.inst.timer_zichtbaar}


def enter_modus(modi):
    return next((m for m in CU.ENTER if m in modi), next(iter(modi)))


def toetsen_voor(app, onderwerp):
    """[(toets, knoptekst)] voor de voetregel: Enter, V, S, T, Z, H (alleen wat dit onderwerp heeft)."""
    modi = modi_voor(app, onderwerp)
    uit = [("Enter", CU.MODI[enter_modus(modi)])]
    if "vrij" in modi:
        uit.append((CU.TOETS["vrij"], CU.MODI["vrij"]))
    if onderwerp.spiek:
        uit.append((CU.SPIEK_TOETS, "leerstof"))
    uit += [(CU.TOETS[m], CU.MODI[m]) for m in ("60s", "20sommen", "tabel") if m in modi]
    return uit


def start(app, onderwerp, toets, kr):
    """Wat er gebeurt na een toets op een onderwerp (kr eindigt op het onderwerp)."""
    if onderwerp.id in app.toets_dicht():
        app.nog_een_toets(kr)
        return
    if toets != CU.SPIEK_TOETS and onderwerp.id in app.inst.niet_geleerd and not intussen_geleerd(app, onderwerp, kr):
        return
    app.gebruik.onderwerp(onderwerp.id)
    if toets == CU.SPIEK_TOETS:
        if onderwerp.leerstof(app, kr + ["Leerstof"]):
            start(app, onderwerp, "Enter", kr)
        return
    modi = modi_voor(app, onderwerp)
    modus = enter_modus(modi) if toets == "Enter" else next(m for m, t in CU.TOETS.items() if t == toets)
    modi[modus](app, kr)


def intussen_geleerd(app, onderwerp, kr):
    """Het kind opent zelf iets dat het nog niet leerde. Ja = het doet weer mee. Nee = gewoon eens proberen. Geeft False
    bij Esc (terug naar het menu)."""
    k = app.s.menu(kr, f"Heb je dit intussen geleerd in de klas? {' › '.join(kr[-2:])}",
                   [("Ja", "dan komt het ook weer in Voor jou en Herhalen"),
                    ("Nee, ik probeer het eens", "kijk eerst in de leerstof als je wil")])
    if k == 0:
        app.bewaar_velden(niet_geleerd=NG.zet(app.inst.niet_geleerd, weg=[onderwerp.id]))
    return k is not None


def kort(tekst, breedte):
    """Inkorten op een woordgrens (met …) zodat de grijze uitleg niet midden in een woord stopt."""
    if len(tekst) <= breedte:
        return tekst
    return tekst[:max(0, breedte - 1)].rsplit(" ", 1)[0].rstrip(" ,") + "…"


def opties_met_uitleg(app, items):
    """[(label, uitleg)] met de uitleg ingekort tot wat naast de labels past (zoals Scherm.menu ze zet)."""
    breed = max(len(x.label) for x in items)
    plaats = app.s.maat()[1] - (13 + breed) - 1  # " n. " + label + " " vanaf kolom 6, uitleg 2 verder
    niet = app.inst.niet_geleerd
    geen = {*niet, *NG.hele_domeinen(niet, CU.te_leren())}   # onderwerpen en hele domeinen
    return [(x.label, kort(f"nog niet geleerd · {x.uitleg}" if getattr(x, "id", None) in geen else x.uitleg, plaats))
            for x in items]


def _menu(app, kr, vraag, items, open_item, grijs=None):
    """Een gewoon keuzemenu (vak of domein) dat na een keuze op dezelfde plek terugkomt. grijs = {index: melding}."""
    sel = 0
    while True:
        try:
            k = app.s.menu(kr, vraag, opties_met_uitleg(app, items), start=sel, grijs=grijs)
            if k is None:
                return
            sel = k
            open_item(items[k], kr + [items[k].label])
        except TerugNaar as t:
            if t.niveau < len(kr) - 1:
                raise


def vak(app, vak_, kr):
    """Hoofdmenu › Vak: de domeinen. Een domein zonder onderwerpen (nog niet gebouwd) staat er grijs."""
    grijs = {i: f"{d.label} komt binnenkort." for i, d in enumerate(vak_.domeinen) if not d.onderwerpen}
    _menu(app, kr + [vak_.label], "Welk onderwerp?", vak_.domeinen, lambda d, kr_: domein(app, d, kr_), grijs)


def zichtbaar(app, domein_):
    """De onderwerpen van een domein zonder wat ouder/leraar voor dit kind uitzette (Instellingen.verborgen)."""
    return [o for o in domein_.onderwerpen if o.id not in app.basis.verborgen]


def domein(app, domein_, kr):
    """Vak › Domein: de onderwerpen, met per onderwerp de toetsen in de voetregel."""
    sel = 0
    while True:
        try:
            onderwerpen = zichtbaar(app, domein_)
            k = app.s.menu(kr, f"{domein_.label}: wat wil je oefenen?",
                           opties_met_uitleg(app, onderwerpen), start=sel,
                           toetsen=[toetsen_voor(app, o) for o in onderwerpen])
            if k is None:
                return
            sel, toets = k
            start(app, onderwerpen[sel], toets, kr + [onderwerpen[sel].label])
        except TerugNaar as t:
            if t.niveau < len(kr) - 1:
                raise


def spiekbrieven(app, kr):
    """Hoofdmenu › Spiekbrieven › (Vak ›) Domein › de spiekbrief (#20). "Welk vak?" valt weg zolang er één vak is;
    een domein met één spiekbrief opent die meteen, met meer kies je er nog een (elke titel één keer)."""
    vakken = [v for v in CU.VAKKEN if any(brieven_van(app, d) for d in v.domeinen)]  # alleen vakken met spiekbrieven
    if len(vakken) == 1:
        _spiek_domeinen(app, vakken[0], kr)
    else:
        _menu(app, kr, "Welk vak?", vakken, lambda v, kr_: _spiek_domeinen(app, v, kr_))


def brieven_van(app, domein_):
    """De spiekbrieven van een domein, elke titel één keer, in de volgorde van de onderwerpen."""
    return list({o.spiek.titel: o.spiek for o in zichtbaar(app, domein_) if o.spiek}.values())


def lessen_van(app, domein_):
    """De onderwerpen van een domein met Kijk en Probeer (kern/les.py)."""
    samen = {o.id: o for o in zichtbaar(app, domein_)}
    return [o for o in samen.values() if o.les] + [o for o in domein_.lessen_erbij if o.id in samen]


def _eigen_blad(app, domein_, brief):
    """Hoort dit blad bij één onderwerp, en heeft dat een les? Dan staat het in die les ("Alles op 1 blad"), niet nog eens in het menu."""
    van = [o for o in zichtbaar(app, domein_) if o.spiek and o.spiek.titel == brief.titel]
    return len(van) == 1 and bool(van[0].les)


def _lessen(app, domein_, kr):
    """Een domein met lessen: eerst die onderwerpen, en onderaan de andere bladen."""
    brieven = [b for b in brieven_van(app, domein_) if not _eigen_blad(app, domein_, b)]
    bladen = [_SpiekKeuze(ALLES_OP_1_BLAD if len(brieven) == 1 else b.titel, "", b) for b in brieven]
    keuzes = [_SpiekKeuze(o.label, "kijk hoe het gaat, en probeer het zelf", o) for o in lessen_van(app, domein_)] + bladen

    def open_keuze(keuze, kr_):
        if keuze in bladen:
            _toon_brief(app, domein_, keuze.wat, kr_)
            return
        app.gebruik.onderwerp(keuze.wat.id)
        if keuze.wat.leerstof(app, kr_):
            start(app, keuze.wat, "Enter", kr_)
    _menu(app, kr, "Welke leerstof?", keuzes, open_keuze)


def _toon_brief(app, domein_, brief, kr):
    """Een spiekbrief uit Leerstof tonen; in het gebruikslog telt ze als het eerste onderwerp met die brief."""
    app.gebruik.onderwerp(next(o.id for o in domein_.onderwerpen if o.spiek and o.spiek.titel == brief.titel))
    brief.toon(app, kr)


@dataclass(frozen=True)
class _SpiekKeuze:
    label: str
    uitleg: str
    wat: object                   # een domein, een onderwerp met een les of een spiekbrief


def _spiek_domeinen(app, vak_, kr):
    keuzes = []
    for d in vak_.domeinen:
        brieven = brieven_van(app, d)
        if brieven:
            uitleg = d.uitleg if len(brieven) == 1 else \
                "leerstof: " + ", ".join(b.titel for b in brieven)
            keuzes.append(_SpiekKeuze(d.label, uitleg, d))

    def open_domein(keuze, kr_):
        brieven = brieven_van(app, keuze.wat)
        if lessen_van(app, keuze.wat):
            _lessen(app, keuze.wat, kr_)
        elif len(brieven) == 1:
            _toon_brief(app, keuze.wat, brieven[0], kr_)
        else:
            _spiek_lijst(app, keuze.wat, kr_)
    if len(keuzes) == 1:  # één domein met spiekbrieven (bv. Taal nu): meteen open
        open_domein(keuzes[0], kr + [keuzes[0].label])
        return
    _menu(app, kr, "Welke leerstof?", keuzes, open_domein)


def _spiek_lijst(app, domein_, kr):
    brieven = brieven_van(app, domein_)
    sel = 0
    while True:
        try:
            k = app.s.menu(kr, "Welke leerstof?", [(b.titel, "") for b in brieven], start=sel)
            if k is None:
                return
            sel = k
            _toon_brief(app, domein_, brieven[k], kr + [brieven[k].titel])
        except TerugNaar as t:
            if t.niveau < len(kr) - 1:
                raise
