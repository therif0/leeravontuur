"""Kijk, Probeer en vervagen bij een onderwerp met kaartjes en regels (werk/leerstof.md, vorm B; kern/kaartjes.py).

`met_les` geeft een onderwerp zijn lessen. `stappen(k, soorten)` geeft de vragen die het kind zichzelf stelt bij kaartje k, met hun antwoord
([Regel]); daarna volgt vanzelf de regel met het juiste antwoord. soorten = de soorten vragen van dit leerjaar."""

from .les import Keuzeregel, Regel, Woordregel, vraagtekst

ANTWOORD = "je kiest: "
TYP = "je schrijft: "
IN_DE_STAPPEN = ("spellingstappen", "orden")      # aanduiden en ordenen: het antwoord zit al in de stappen
MEESTE_STUKKEN = 4      # meer regels passen niet op het scherm
WAT_NU = "Welk antwoord past er nu bij?"
SCHRIJF_NU = "Schrijf nu het juiste antwoord."


def keuze(voor, opties, juist, uitleg, hint, na=""):
    """Een vraag met een lijst om uit te kiezen; juist = het nummer van het goede antwoord. na = wat erachter staat."""
    tekst = voor + opties[juist]
    return Keuzeregel(tekst + na, uitleg, (len(voor), len(tekst)), hint, tuple(opties))


def woord(voor, juist, uitleg, hint, ook=()):
    """Een woord dat het kind zelf schrijft. ook = andere juiste vormen."""
    return Woordregel(voor + juist, uitleg, (len(voor), len(voor) + len(juist)), hint, tuple(ook))


def bouw(stukken, waarom, vanaf=0, tussen=" "):
    """Een zin of een rij stuk voor stuk bouwen: elke regel toont wat er al staat, en het kind kiest het volgende stuk uit de rest.
    waarom = per stuk (de uitleg, de vraag); vanaf = zoveel stukken zijn al gegeven. De laatste stukken komen er vanzelf bij."""
    keren, uit = min(len(stukken) - 1 - vanaf, MEESTE_STUKKEN), []
    for i in range(vanaf, vanaf + keren):
        rest = sorted(dict.fromkeys(stukken[i:]), key=str.lower)
        voor = "".join(s + tussen for s in stukken[:i])
        na = "".join(tussen + s for s in stukken[i + 1:]) if i == vanaf + keren - 1 else ""
        uit.append(keuze(voor, rest, rest.index(stukken[i]), *waarom[i], na))
    return uit


def kop(titel, *stukken):
    """Een kort blad: de titel, en per stuk (kopje, regels)."""
    uit = [(titel, "accent")]
    for kop, *regels in stukken:
        uit += [("", ""), (kop, "accent"), *(("  " + r, "") for r in regels)]
    return uit


def _antwoord(o, v, k):
    uitleg = str(o.uitleg(v)[0])
    if v.invoer == "meerkeuze":
        opties = list(v.model.opties)
        return [keuze(ANTWOORD, opties, opties.index(v.antwoord), uitleg, WAT_NU)]
    if v.invoer in IN_DE_STAPPEN:
        return []
    juist = k["juist"]
    return [woord(TYP, juist[0], uitleg, SCHRIJF_NU, juist[1:])]


def met_les(lessen, steun, stappen, kort=(), wat="zinnen"):
    """lessen: {soort: (naam, een voorbeeld)}; steun: {soort: het geheugensteuntje}; kort: het blad zonder voorbeelden, als die niet
    gewoon van het blad te knippen zijn."""
    def les_regels(self, v, p):
        k = self.les_kaartje(v, p)
        return [Regel(vraagtekst(v)), *stappen(k, p["soorten"]), *_antwoord(self, v, k)]

    def zet(klas):
        klas.les, klas.steun, klas.blad_kort, klas.les_wat = lessen, steun, tuple(kort), wat
        klas.les_met_regels, klas.les_regels = True, les_regels
        klas.les_data = lambda self, soort: None
        klas.les_parameters = lambda self, p, soort: {**p, "soorten": [soort]}
        return klas
    return zet
