"""Frans › Woordenschat › Wat hoort er niet bij? (F2, 0.67; werk/afgewerkt/frans/woordenschat.md). Zonder curses.

Vier woorden uit de woordenlijst: drie uit één groep (dieren, kleren, dagen …) en één uit een groep van een andere
familie (nooit eten naast drinken of kamers naast meubels: dan zou de keuze niet duidelijk zijn). De kaartjes staan in
inhoud/frans/woordveld.json (gemaakt uit de woordenlijst en nagekeken).
"""

from . import consignes as C
from .kaartjes import FransKaartjes


class Woordveld(FransKaartjes):
    id = "frans.woordenschat.woordveld"
    naam = "Wat hoort er niet bij?"
    omschrijving = "vier woorden: welk woord hoort niet bij de andere drie?"
    lijst_pad = "frans/woordveld.json"
    prefix = "wv"
    denkfouten = {}        # een foute keuze is hier geen denkfout: de uitleg zegt bij welke groep het woord hoort
    DENKFOUT_TEKST = {}
    leerstof_tijdens_vraag = False
    TIPS = {"woordveld": ["Wat betekenen de woorden? Zeg ze in het Nederlands.",
                          "Welke drie woorden horen samen (dieren, kleren …)? Het vierde hoort er niet bij."]}
    KOP = {}
    SPIEKBRIEF = [
        ("Frans: wat hoort er niet bij?", "accent"), ("", ""),
        ("ZO PAK JE HET AAN", "accent"),
        ("  1. Zeg elk woord in het Nederlands.", ""),
        ("  2. Welke drie horen samen? Geef de groep een naam:", ""),
        ("     dieren, kleren, dagen, eten, kleuren …", "dim"),
        ("  3. Het vierde woord hoort er niet bij.", ""),
        ("", ""),
        ("Ken je een woord niet? Oefen het thema in Woordenschat.", "dim"),
    ]

    def tekst(self, k):
        return "Welk woord hoort er niet bij?"

    def frans(self, k, v, taal):
        return C.fr("intrus")

    def uitleg_auto(self, k):
        return [f"{', '.join(k['woorden'])}: {k['naam']}.", f"{k['juist']} hoort bij een andere groep: {k['andere_naam']}."]


WOORDVELD = Woordveld()
