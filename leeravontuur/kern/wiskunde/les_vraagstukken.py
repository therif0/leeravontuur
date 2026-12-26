"""Kijk en Probeer bij Vraagstukken (kern/beeld_les.py): eerst wat er gevraagd is, dan stap voor stap de bewerking en de som."""

from ..getal import fmt_groot
from ..les import met_gat as _r, met_keuze as _k

LES = "stappen"       # elk verhaal gaat op dezelfde manier: één les, één geheugensteuntje
DOEN = {"+": "optellen", "−": "aftrekken", "×": "vermenigvuldigen", ":": "delen"}
MEESTE_STAPPEN = 2    # meer past niet op het scherm
MEESTE_TEKENS = 190   # het verhaal, op 2 regels

OPLOSSEN = dict(
    lessen={LES: ("Een vraagstuk oplossen", "lezen, plannen, rekenen")},
    steun={LES: "Wat wordt er gevraagd? Wat weet je al? Welke bewerking past bij het verhaal?"})
SPEURNEUS = dict(
    lessen={LES: ("De fout zoeken", "regel per regel")},
    steun={LES: "Ga regel per regel. Past de bewerking bij het verhaal? En klopt de uitkomst?"})
SCHATTEN = dict(
    lessen={"bewerking": ("Een som schatten", "61 × 8 ≈ 480"), "genoeg": ("Genoeg geld?", "5 × € 14,90")},
    steun={"kan": "Moet het antwoord meer of minder zijn dan de getallen in het verhaal?",
           "ongeveer": "Rond de getallen eerst af. Reken dan met de ronde getallen.",
           "bewerking": "Rond elk getal af op zijn eerste cijfer. Reken dan met de ronde getallen.",
           "genoeg": "Rond de prijs af naar een hele euro. Hoeveel is het dan samen?",
           "grootte": "Vergelijk met iets dat je kent. Is het 10 keer zoveel, of 10 keer zo weinig?",
           "aantal": "Tel een klein stukje. Hoeveel keer past dat stukje in het geheel?"})


def _past(tekst, stappen):
    return len(tekst) <= MEESTE_TEKENS and len(stappen) <= MEESTE_STAPPEN and all(st.op in DOEN and st.eenheid != "duur" for st in stappen)


def oplossen(v, _p):
    m = v.model
    if not _past(v.tekst, m.stappen) or max(len(m.gevraagd), *map(len, m.opties)) > 45:
        return []
    uit = [_k("gevraagd: ", m.gevraagd, "", "Lees de laatste zin nog eens.", m.opties)]
    for i, st in enumerate(m.stappen):
        links, rechts = st.reken.split(" = ")
        uit += [_k("eerst " if not i and len(m.stappen) > 1 else "dan " if i else "je moet ", DOEN[st.op], "", "Wat gebeurt er in het verhaal?", DOEN.values()),
                _r(f"{links} = _", "Reken het uit. Kan dat kloppen in het verhaal?", rechts.removesuffix(" u"))]
    return uit


KLOPT, DENK, REKEN = "klopt", "de bewerking past niet", "de uitkomst klopt niet"


def speurneus(v, _p):
    m = v.model
    if not _past(v.tekst, m.verhaal.stappen) or m.fout == len(m.regels):       # een fout in de antwoordzin past niet in dit rijtje
        return []
    uit = []
    for i, regel in enumerate(m.regels[:-1], 1):
        fout = i == m.fout
        uit.append(_k(f"{i}. {regel}: ", KLOPT if not fout else REKEN if v.data["soort"] == "rekenfout" else DENK, "",
                      "Past de bewerking bij het verhaal? Reken dan de uitkomst na.", (KLOPT, DENK, REKEN)))
        if fout:
            break
    return uit


def schatten(v, rond):
    """rond = afronden op het eerste cijfer."""
    d = v.data
    if d["soort"] == "genoeg":
        k, n = d["k"], d["n"]
        prijs = v.tekst.split("van € ")[1].split(".")[0]
        return [_r(f"€ {prijs} is bijna € _", "Rond af naar de volgende hele euro.", k), _r(f"{n} × € {k} = € _", "Reken met de ronde prijs.", n * k),
                _k(f"met € {d['budget']}: ", v.antwoord, "", "In het echt kost het een klein beetje minder. Vergelijk met het geld.", v.model.opties)]
    a, b, op = d["a"], d["b"], d["op"]
    ra, rb = rond(a), rond(b)
    tekst = lambda x: fmt_groot(x)  # noqa: E731
    return [_r(f"{tekst(a)} is ongeveer _", "Rond af op het eerste cijfer. De rest wordt 0.", tekst(ra)),
            *([_r(f"{tekst(b)} is ongeveer _", "Rond af op het eerste cijfer. De rest wordt 0.", tekst(rb))] if rb != b else []),
            _k(f"{tekst(ra)} {op} {tekst(rb)}: ", v.antwoord, "", "Reken met de ronde getallen. Let op het aantal nullen.", v.model.opties)]
