"""De menu's van het leerplan: Vak → Domein → Onderwerp + toets, en de Spiekbrieven.

Alles komt uit terminal/curriculum; hier staan geen namen van vakken, domeinen of onderwerpen. Een modus is een
toets op het gemarkeerde onderwerp, nooit een menu: na de toets komt hoogstens de bestaande keuze "Hoe moeilijk?"."""

from dataclasses import dataclass

from . import curriculum as CU
from .scherm import TerugNaar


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
    if dicht(app, CU.domein_van(onderwerp)):
        return
    app.gebruik.onderwerp(onderwerp.id)
    if toets == CU.SPIEK_TOETS:
        onderwerp.spiek.toon(app, kr + ["Leerstof"])
        return
    modi = modi_voor(app, onderwerp)
    modus = enter_modus(modi) if toets == "Enter" else next(m for m, t in CU.TOETS.items() if t == toets)
    modi[modus](app, kr)


def kort(tekst, breedte):
    """Inkorten op een woordgrens (met …) zodat de grijze uitleg niet midden in een woord stopt."""
    if len(tekst) <= breedte:
        return tekst
    return tekst[:max(0, breedte - 1)].rsplit(" ", 1)[0].rstrip(" ,") + "…"


def opties_met_uitleg(app, items):
    """[(label, uitleg)] met de uitleg ingekort tot wat naast de labels past (zoals Scherm.menu ze zet)."""
    breed = max(len(x.label) for x in items)
    plaats = app.s.maat()[1] - (13 + breed) - 1  # " n. " + label + " " vanaf kolom 6, uitleg 2 verder
    return [(x.label, kort(x.uitleg, plaats)) for x in items]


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


DICHT = "{label}: in de volledige versie (met een licentie)."


def dicht(app, domein_):
    """Is dit domein dicht in de demo (zonder licentie, kern/licentie.py)?"""
    return getattr(app, "demo", False) and not domein_.demo


def vak(app, vak_, kr):
    """Hoofdmenu › Vak: de domeinen. Een domein zonder onderwerpen (nog niet gebouwd) staat er grijs, net als een
    domein dat in de demo dicht is."""
    grijs = {i: f"{d.label} komt binnenkort." for i, d in enumerate(vak_.domeinen) if not d.onderwerpen}
    grijs.update({i: DICHT.format(label=d.label) for i, d in enumerate(vak_.domeinen)
                  if d.onderwerpen and dicht(app, d)})
    _menu(app, kr + [vak_.label], "Welk onderwerp?", vak_.domeinen, lambda d, kr_: domein(app, d, kr_), grijs)


def domein(app, domein_, kr):
    """Vak › Domein: de onderwerpen, met per onderwerp de toetsen in de voetregel."""
    sel = 0
    while True:
        try:
            onderwerpen = domein_.onderwerpen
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
    vakken = [v for v in CU.VAKKEN if any(brieven_van(d) for d in v.domeinen)]  # alleen vakken met spiekbrieven
    if len(vakken) == 1:
        _spiek_domeinen(app, vakken[0], kr)
    else:
        _menu(app, kr, "Welk vak?", vakken, lambda v, kr_: _spiek_domeinen(app, v, kr_))


def brieven_van(domein_):
    """De spiekbrieven van een domein, elke titel één keer, in de volgorde van de onderwerpen."""
    return list({o.spiek.titel: o.spiek for o in domein_.onderwerpen if o.spiek}.values())


def _toon_brief(app, domein_, brief, kr):
    """Een spiekbrief uit Leerstof tonen; in het gebruikslog telt ze als het eerste onderwerp met die brief."""
    app.gebruik.onderwerp(next(o.id for o in domein_.onderwerpen if o.spiek and o.spiek.titel == brief.titel))
    brief.toon(app, kr)


@dataclass(frozen=True)
class _SpiekKeuze:
    label: str
    uitleg: str
    domein: object


def _spiek_domeinen(app, vak_, kr):
    keuzes = []
    for d in vak_.domeinen:
        brieven = brieven_van(d)
        if brieven:
            uitleg = d.uitleg if len(brieven) == 1 else \
                "leerstof: " + ", ".join(b.titel for b in brieven)
            keuzes.append(_SpiekKeuze(d.label, uitleg, d))

    def open_domein(keuze, kr_):
        brieven = brieven_van(keuze.domein)
        if len(brieven) == 1:
            _toon_brief(app, keuze.domein, brieven[0], kr_)
        else:
            _spiek_lijst(app, keuze.domein, kr_)
    grijs = {i: DICHT.format(label=k.label) for i, k in enumerate(keuzes) if dicht(app, k.domein)}
    if len(keuzes) == 1 and not grijs:  # één domein met spiekbrieven (bv. Taal nu): meteen open
        open_domein(keuzes[0], kr + [keuzes[0].label])
        return
    _menu(app, kr, "Welke leerstof?", keuzes, open_domein, grijs)


def _spiek_lijst(app, domein_, kr):
    brieven = brieven_van(domein_)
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
