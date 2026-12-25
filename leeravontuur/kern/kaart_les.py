"""Kijk, Probeer en vervagen bij een onderwerp met kaartjes en regels (werk/leerstof.md, vorm B; kern/kaartjes.py).

`met_les` geeft een onderwerp zijn lessen. `stappen(k, soorten)` geeft de vragen die het kind zichzelf stelt bij kaartje k, met hun antwoord
([Regel]); daarna volgt vanzelf de regel met het juiste antwoord. soorten = de soorten vragen van dit leerjaar."""

from .les import Keuzeregel, Regel, Woordregel, vraagtekst

ANTWOORD = "je kiest: "
TYP = "je schrijft: "
WAT_NU = "Welk antwoord past er nu bij?"
SCHRIJF_NU = "Schrijf nu het juiste antwoord."


def keuze(voor, opties, juist, uitleg, hint):
    """Een vraag met een lijst om uit te kiezen; juist = het nummer van het goede antwoord."""
    tekst = voor + opties[juist]
    return Keuzeregel(tekst, uitleg, (len(voor), len(tekst)), hint, tuple(opties))


def woord(voor, juist, uitleg, hint, ook=()):
    """Een woord dat het kind zelf schrijft. ook = andere juiste vormen."""
    return Woordregel(voor + juist, uitleg, (len(voor), len(voor) + len(juist)), hint, tuple(ook))


def kop(titel, *stukken):
    """Een kort blad: de titel, en per stuk (kopje, regels)."""
    uit = [(titel, "accent")]
    for kop, *regels in stukken:
        uit += [("", ""), (kop, "accent"), *(("  " + r, "") for r in regels)]
    return uit


def _antwoord(o, v, k):
    uitleg = str(o.uitleg_auto(k)[0])
    if v.invoer == "meerkeuze":
        opties = list(v.model.opties)
        return keuze(ANTWOORD, opties, opties.index(v.antwoord), uitleg, WAT_NU)
    juist = k["juist"]
    return woord(TYP, juist[0], uitleg, SCHRIJF_NU, juist[1:])


def met_les(lessen, steun, kort, stappen, wat="zinnen", antwoord=True):
    """lessen: {soort: (naam, een voorbeeld)}; steun: {soort: het geheugensteuntje}; kort: het blad zonder voorbeelden.
    antwoord=False: het antwoord zit al in de stappen (woorden aanduiden)."""
    def les_regels(self, v, p):
        k = self.voor_niveau(self.k(v), p)
        uit = [Regel(vraagtekst(v)), *stappen(k, p["soorten"])]
        return uit + [_antwoord(self, v, k)] if antwoord else uit

    def zet(klas):
        klas.les, klas.steun, klas.blad_kort, klas.les_wat = lessen, steun, tuple(kort), wat
        klas.les_met_regels, klas.les_regels = True, les_regels
        klas.les_data = lambda self, soort: None
        klas.les_parameters = lambda self, p, soort: {**p, "soorten": [soort]}
        return klas
    return zet
