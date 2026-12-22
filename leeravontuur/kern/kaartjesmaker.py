"""De kaartjesmaker (1.2.1): sjablonen × taferelen → kaartjes (kern/kaartjes.py). Zonder curses.

Voor een onderwerp waar een *regel* het antwoord geeft (Soorten zinnen: ja/nee-vraag = vragend). Een tafereel is een
groepje woorden dat samen klopt (onze buurvrouw · geeft · de planten water), zoals de werelden van de vraagstukken:
woorden van verschillende taferelen worden nooit gemengd, zodat er geen vreemde zinnen ontstaan.

Alles wordt vooraf uitgeschreven, niet per vraag verzonnen: de lijst is eindig en een test overloopt elke zin. Het id
van een kaartje is "<sjabloon>.<tafereel>" (de herhaalbak onthoudt het: nooit een sjabloon of tafereel hernoemen).
"""

from dataclasses import dataclass, field

from .kaartjes import laad_lijst


@dataclass(frozen=True)
class Sjabloon:
    """`bouw(tafereel)` geeft de zin; al de rest is voor elk tafereel gelijk."""
    id: str
    leerjaar: int
    bouw: object
    juist: str
    uitleg: str
    fout: dict = field(default_factory=dict)   # de foute keuze → denkfout-code of ""
    ook: tuple = ()   # andere keuzes die ook juist zijn (kern/kaartjes.py)


def hoofdletter(tekst):
    return tekst[:1].upper() + tekst[1:]


def schrijf_uit(sjablonen, taferelen, soort):
    """Elk sjabloon met elk tafereel: een tuple kaartjes. `patroon` = het sjabloon (voor het gewicht en de tests)."""
    uit = []
    for s in sjablonen:
        for t in taferelen:
            uit.append({"id": f"{s.id}.{t['id']}", "patroon": s.id, "soort": soort, "leerjaar": s.leerjaar, "zin": s.bouw(t),
                        "juist": s.juist, "ook": list(s.ook), "fout": dict(s.fout), "uitleg": s.uitleg})
    return tuple(uit)


def taferelen(pad):
    """De taferelen van een lijst (pad tegenover inhoud/), als tuple."""
    return laad_lijst(pad, "taferelen")


def uit_thesaurus(families):
    """De thesaurus (1.2.5): een familie = één betekenis van een woord in een zin, met een woord dat hetzelfde betekent
    (`zelfde`), het tegenovergestelde (`omgekeerd`) en een woord dat geen van beide is (`ander`). Elke familie geeft
    twee kaartjes; het juiste antwoord van de ene vraag is de denkfout van de andere. Ids: "zelfde.<id>" en
    "omgekeerd.<id>"."""
    uit = []
    for f in families:
        for soort, juist, fout, code in (("synoniem", "zelfde", "omgekeerd", "wd_omgekeerd"),
                                         ("tegenstelling", "omgekeerd", "zelfde", "wd_zelfde")):
            uit.append({"id": f"{juist}.{f['id']}", "patroon": juist, "soort": soort, "leerjaar": f["leerjaar"],
                        "zin": f["zin"], "woord": f["woord"], "juist": f[juist], "fout": {f[fout]: code, f["ander"]: ""}})
    return tuple(uit)
