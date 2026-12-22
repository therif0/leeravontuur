"""Stap 3 (werk/verkoopklaar.md): voorstellen voor ouder/leraar, nooit vanzelf.

- **Een niveau per domein:** na genoeg antwoorden (MIN_ANTWOORDEN in de laatste DAGEN dagen) op het niveau dat nu
  geldt: meer dan HOGER juist = een niveau hoger voorstellen, minder dan LAGER = een niveau lager.
- **Een leerjaar per vak:** zijn minstens 2/3 van de gemeten domeinen van een vak *beheerst* (of *oefenen*), en zijn
  er minstens MIN_DOMEINEN gemeten, dan een leerjaar hoger (of lager) voorstellen.

Ouder/leraar kiest met één knop (Aanpassen); het kind kiest het niveau nog altijd zelf bij "Hoe moeilijk?" (het
voorgestelde niveau staat dan klaar). De kern kent het leerplan niet: wie dit aanroept, geeft de thema's en vakken mee.
"""

from dataclasses import dataclass

from . import leerjaren
from . import voor_jou as VJ

DAGEN = VJ.DAGEN
MIN_ANTWOORDEN = 20
HOGER = 0.90
LAGER = 0.50
MIN_DOMEINEN = 3
NORMAAL = 1   # index van Normaal in leerjaren.NIVEAUS


@dataclass(frozen=True)
class Niveau:
    """Een voorstel om het niveau van een domein te veranderen."""
    thema: str
    label: str
    van: int       # index in leerjaren.NIVEAUS
    naar: int
    aantal: int
    juist: int

    @property
    def deel(self):
        return self.juist / self.aantal if self.aantal else 0.0

    def tekst(self):
        return (f"{self.label}: {leerjaren.NIVEAUS[self.van][0]} → {leerjaren.NIVEAUS[self.naar][0]} "
                f"({round(self.deel * 100)} % juist van {self.aantal})")


@dataclass(frozen=True)
class Jaar:
    """Een voorstel om het leerjaar van een vak te veranderen."""
    vak: str
    label: str
    van: str
    naar: str
    domeinen: int   # zoveel domeinen gemeten
    eens: int       # zoveel daarvan wijzen in deze richting

    def tekst(self):
        richting = "hoger" if leerjaren.LEERJAREN.index(self.naar) > leerjaren.LEERJAREN.index(self.van) else "lager"
        staat = VJ.STAAT_BEHEERST if richting == "hoger" else VJ.OEFENEN
        return (f"{self.label}: {leerjaren.NAMEN[self.van]} → {leerjaren.NAMEN[self.naar]} "
                f"({self.eens} van {self.domeinen} domeinen: {staat})")


def niveau_van(niveaus, thema):
    """Het niveau dat nu geldt voor dit domein (index in leerjaren.NIVEAUS)."""
    n = (niveaus or {}).get(thema, NORMAAL)
    return n if isinstance(n, int) and 0 <= n < len(leerjaren.NIVEAUS) else NORMAAL


def niveaus(themas, telling, jaar_van, gekozen):
    """themas = [(thema-id, label, onderwerp-ids)], telling = {(onderwerp-id, leerjaar): (aantal, juist)},
    jaar_van = {thema-id: het leerjaar van het kind voor dat domein}, gekozen = Instellingen.niveaus.
    Geeft [Niveau] voor de domeinen waar genoeg antwoorden een ander niveau aanraden."""
    uit = []
    for tid, label, ids in themas:
        nu = niveau_van(gekozen, tid)
        jaar = leerjaren.leerjaar_voor_niveau(jaar_van[tid], nu)
        n = j = 0
        for oid in ids:
            a, b = telling.get((oid, jaar), (0, 0))
            n, j = n + a, j + b
        if n < MIN_ANTWOORDEN:
            continue
        deel = j / n
        naar = nu + 1 if deel > HOGER else nu - 1 if deel < LAGER else nu
        naar = max(0, min(naar, len(leerjaren.NIVEAUS) - 1))
        if naar != nu and leerjaren.leerjaar_voor_niveau(jaar_van[tid], naar) != jaar:
            uit.append(Niveau(tid, label, nu, naar, n, j))
    return uit


def jaren(vakken, domeinen, jaar_van):
    """vakken = [(vak-id, label, [thema-ids])], domeinen = [voor_jou.Domein], jaar_van = {vak-id: leerjaar}.
    Geeft [Jaar] voor de vakken waar de meeste gemeten domeinen in dezelfde richting wijzen."""
    per_id = {d.id: d for d in domeinen}
    uit = []
    for vid, label, tids in vakken:
        gemeten = [per_id[t] for t in tids if t in per_id and per_id[t].aantal >= VJ.MIN_ANTWOORDEN]
        if len(gemeten) < MIN_DOMEINEN:
            continue
        nu = jaar_van[vid]
        i = leerjaren.LEERJAREN.index(nu)
        for staat, stap in ((VJ.STAAT_BEHEERST, 1), (VJ.OEFENEN, -1)):
            eens = sum(d.staat == staat for d in gemeten)
            if eens * 3 >= len(gemeten) * 2 and 0 <= i + stap < len(leerjaren.LEERJAREN):
                uit.append(Jaar(vid, label, nu, leerjaren.LEERJAREN[i + stap], len(gemeten), eens))
                break
    return uit


def beheerst_heel_moeilijk(themas, telling, jaar_van):
    """De thema-ids waar het kind klaar is voor een uitdaging: genoeg antwoorden op Heel moeilijk, en die beheerst het
    (dezelfde grens als in Voor jou). De parameters zoals bij `niveaus`."""
    uit = []
    for tid, _, ids in themas:
        jaar = leerjaren.leerjaar_voor_niveau(jaar_van[tid], len(leerjaren.NIVEAUS) - 1)
        paren = [telling.get((oid, jaar), (0, 0)) for oid in ids]
        n, j = sum(a for a, _ in paren), sum(b for _, b in paren)
        if n >= MIN_ANTWOORDEN and j / n >= VJ.BEHEERST:
            uit.append(tid)
    return uit


def rapport_regels(niv, jr):
    """Het stuk "voorstellen" voor het rapport van ouder/leraar: [(tekst, rol)], of [] als er niets is."""
    if not niv and not jr:
        return []
    uit = [(f"VOORSTELLEN (laatste {DAGEN} dagen; aanpassen bij Kinderen › Leerjaar en niveau)", "accent")]
    uit += [("  Leerjaar  " + j.tekst(), "") for j in jr]
    uit += [("  Niveau    " + n.tekst(), "") for n in niv]
    return uit + [("", "")]
