"""Kijk, Probeer en vervagen bij vragen met een beeld: een klok, een kaart, een grafiek (werk/leerstof.md, vorm C).

`met_beeld` geeft een onderwerp zijn lessen. `regels(v, p)` geeft de stappen onder de vraag ([Regel]); een lege lijst = dit
voorbeeld is te lang, neem een ander. Het beeld is dat van de vraag zelf (`beeld_van`): de terminal tekent het zoals bij het oefenen."""

from .les import Regel, vraagtekst
from .modellen import Breukbalken, Meerkeuze, Plaatje, Snijbalken


def beeld_van(v, na=None):
    """(het beeld bij de vraag, het beeld als alles gevonden is), of None. na = een ander beeld voor op het einde."""
    m = v.model
    if isinstance(m, Meerkeuze):
        if m.balken:
            m, na = m.balken, na or m.balken_na
        else:
            m = Plaatje([r for r in m.boven if r]) if m.boven else None
    elif isinstance(m, Snijbalken):
        m = Breukbalken(m.balken)
    return (m, na or v.model_na or m) if m else None


def zonder_regels(brief, *begin):
    """Het blad zonder de regels die zo beginnen: de voorbeelden."""
    return [(tekst, rol) for tekst, rol in brief if not tekst.strip().startswith(begin)]


def stukken(brief, *koppen):
    """Alleen de stukken van het blad met deze kopjes."""
    uit, mee = [], False
    for tekst, rol in brief:
        mee = tekst in koppen if rol == "accent" else mee
        uit += [(tekst, rol)] if mee else []
    return uit[:-1] if uit and not uit[-1][0] else uit


def met_beeld(lessen, steun, regels, beeld=lambda v: None, kort=(), wat="getallen"):
    """lessen: {soort: (naam, een voorbeeld)}; steun: {soort: het geheugensteuntje}, ook voor een soort zonder les; beeld: vraag →
    (tijdens, op het einde) of None; kort: het blad zonder voorbeelden, als die niet gewoon van het blad te knippen zijn."""
    def zet(klas):
        klas.les, klas.steun, klas.les_wat = lessen, steun, wat
        klas.blad_kort = tuple(r for r in kort if r[1] != "dim")
        klas.les_met_regels, klas.les_door_elkaar = True, False
        klas.les_beeld = lambda self, v: beeld(v)
        klas.les_regels = lambda self, v, p: [Regel(vraagtekst(v)), *stappen] if (stappen := regels(v, p)) else []
        return klas
    return zet
