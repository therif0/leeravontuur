"""De matrijs die een soort toets voorstelt voor de gekozen onderwerpen. De leraar mag alles veranderen."""

from dataclasses import replace

from . import matrijs as M
from . import raming


def voorstel(soort, titel, leerjaar, regels, kinderen=()):
    """regels = de gekozen onderwerpen (Regel zonder aantal). Een toets geeft elk onderwerp minstens 5 vragen, een
    examen verdeelt zijn vragen eerlijk over de domeinen. Van een leestekst of een verhaal komt er één.
    MatrijsFout als een onderwerp in dit leerjaar niet bestaat of niet meedoet."""
    s = M.SOORTEN[soort]
    M.kijk_na(M.Matrijs(titel, soort, leerjaar, tuple(replace(r, aantal=((M.NORMAAL, 1),)) for r in regels)))
    vast = {r: ((M.NORMAAL, 1),) for r in regels if M.is_tekst(r)}
    los = [r for r in regels if r not in vast]
    over = max(s.vragen, min(s.meest, M.AANWIJZING_VANAF * len(regels)))
    over -= sum(round(M.vragen_per_tekst(r, leerjaar, M.NORMAAL)[2]) for r in vast)
    if soort == "examen":
        aantal = _per_domein(los, over)
    else:
        over = max(over, M.AANWIJZING_VANAF * len(los))
        aantal = {r: _eerlijk(over, len(los), i) for i, r in enumerate(los)}
    regels = [replace(r, aantal=vast[r]) if r in vast else zoveel(r, leerjaar, aantal[r]) for r in regels]
    m = M.Matrijs(titel, soort, leerjaar, tuple(regels), None, s.delen)
    return replace(m, limiet=raming.tijdslimiet(raming.van_matrijs(m, kinderen))) if s.limiet else m


def verdeel(n, regel, leerjaar):
    """n vragen over de niveaus: ongeveer 1 op 4 Makkelijk en de rest Normaal; zonder Makkelijk alles Normaal."""
    makkelijk = M.een_op_vier(n) if M.MAKKELIJK in M.niveaus(regel, leerjaar) else 0
    return tuple((i, k) for i, k in ((M.MAKKELIJK, makkelijk), (M.NORMAAL, n - makkelijk)) if k)


def zoveel(regel, leerjaar, n):
    """De regel met n vragen (of teksten), of minder als het onderwerp er niet zoveel verschillende heeft; zonder aantal als er geen zijn."""
    while n:
        r = replace(regel, aantal=((M.NORMAAL, n),) if M.is_tekst(regel) else verdeel(n, regel, leerjaar))
        if M.tekort(r, leerjaar) is None:
            return r
        n -= 1
    return replace(regel, aantal=())


def _eerlijk(totaal, delen, plaats):
    """Wat deel nummer plaats krijgt als je totaal eerlijk verdeelt (de eerste krijgen de rest)."""
    return totaal // delen + (plaats < totaal % delen)


def _per_domein(regels, totaal):
    """Elk domein evenveel vragen, en binnen een domein elk onderwerp; nooit minder dan 1 per onderwerp."""
    domeinen = {}
    for r in regels:
        domeinen.setdefault(r.domein or r.vaardigheid, []).append(r)
    uit = {}
    for i, rij in enumerate(domeinen.values()):
        deel = _eerlijk(totaal, len(domeinen), i)
        uit.update({r: max(1, _eerlijk(deel, len(rij), j)) for j, r in enumerate(rij)})
    return uit
