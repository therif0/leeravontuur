"""Een toets maken, en haar op een andere computer precies zo opnieuw maken.

Het recept bevat geen vragen, maar per vraag een startgetal. De vingerafdruk rekent op wat het kind ziet en wat juist
is: maakt een andere versie ook maar één vraag anders, dan weigert van_recept. Het ID hangt af van de vingerafdruk én
van wat de leraar instelde (titel, soort, leerjaar, punten, tijdslimiet); nooit van de dag of het wachtwoord."""

import dataclasses
import json
import random
from collections import Counter
from dataclasses import dataclass

from ... import VERSIE
from .. import leerjaren
from . import afdruk as A
from . import matrijs as M
from . import raming as R

VORM, MET_VOLGORDE = 1, 2                     # van het recept zelf; een nieuwe vorm = een nieuw nummer
ID_LENGTE = 5
CONTROLE = 2                                  # letters per vraag: zegt welke vraag anders is
ZAAD_BITS = 24
ONLEESBAAR = "Deze toets is niet te lezen."
MEEST_STUKKEN, MEEST_LETTERS = 500, 100
ZOEK, ZOEK_BETER = 1200, 40                   # hoe lang we zoeken naar een nieuwe vraag, en naar een betere


class TeWeinigVragen(ValueError):
    """Dit onderwerp heeft niet genoeg verschillende vragen voor deze toets."""

    def __init__(self, regel, aantal):
        super().__init__(f"Van {M.naam(regel)} zijn er hier maar {aantal} verschillende vragen.")
        self.regel, self.aantal = regel, aantal


class ReceptFout(ValueError):
    """Dit is geen (leesbaar) recept."""


class AndereVragen(ValueError):
    """Deze versie van het programma maakt niet dezelfde vragen. nummers = de vragen die anders zijn."""

    def __init__(self, nummers, gemaakt_met):
        self.nummers, self.gemaakt_met = nummers, gemaakt_met
        welke = f"vraag {M.opsomming(nummers)}" if nummers else "de vragen"
        nieuwer = is_nieuwer(gemaakt_met)
        super().__init__(f"Deze toets is gemaakt met {gemaakt_met}. Jij hebt {VERSIE}, en die maakt {welke} anders. "
                         + ("Werk bij, of vraag het toetsbestand." if nieuwer else "Vraag het toetsbestand."))


def is_nieuwer(versie):
    """Is dit een nieuwere versie van het programma dan deze?"""
    return _nummer(versie) > _nummer(VERSIE)


def _nummer(versie):
    return [int(x) if x.isdigit() else 0 for x in str(versie).split(".")]


@dataclass(frozen=True)
class Stuk:
    """Wat samen blijft: één losse vraag, of een tekst met al zijn vragen."""
    regel: int            # plaats in matrijs.regels
    niveau: int
    zaad: int
    vragen: tuple
    tekst: str = ""       # tekst-id en
    reeks: str = ""       # welke reeks vragen erbij


@dataclass(frozen=True)
class Toets:
    """Een toets met haar vragen. De volgorde van de stukken geeft elke vraag haar vaste nummer (vanaf 1)."""
    matrijs: M.Matrijs
    stukken: tuple

    @property
    def vragen(self):
        """[(vast nummer, Stuk, Vraag)]"""
        return list(enumerate(((s, v) for s in self.stukken for v in s.vragen), 1))

    def punten(self):
        return [self.matrijs.regels[s.regel].punten for s in self.stukken for _ in s.vragen]

    def vingerafdruk(self):
        return A.van_gegevens([A.van_vraag(v) for s in self.stukken for v in s.vragen])

    @property
    def id(self):
        m = self.matrijs
        gegevens = [self.vingerafdruk(), A.nette_titel(m.titel), m.soort, m.leerjaar, self.punten(), m.limiet,
                    *([m.volgorde] if m.volgorde else [])]
        return A.letters(json.dumps(gegevens, ensure_ascii=False), ID_LENGTE)


# ---- maken ---------------------------------------------------------------------------------------------------

def maak(matrijs, zaad, vermijd=(), houd=None):
    """Een toets volgens deze matrijs. vermijd = sleutels van vragen die er liever niet in komen (de kinderen kregen ze pas
    nog): alleen als er geen andere zijn. houd = de vorige versie van deze toets: haar vragen blijven, voor zover ze in de
    matrijs passen. Nooit 2 keer dezelfde vraag of tekst; kan dat niet, dan TeWeinigVragen."""
    M.kijk_na(matrijs)
    rng, vermijd = random.Random(zaad), frozenset(vermijd)
    blijft = _blijft(matrijs, houd)
    vast = [s for rij in blijft for s in rij if not s.tekst]
    sleutels, gezien, stukken = {s.vragen[0].sleutel for s in vast}, {A.van_vraag(s.vragen[0]) for s in vast}, []
    for i, r in enumerate(matrijs.regels):
        m = _nog(matrijs, i, blijft[i])
        if M.is_tekst(r):
            stukken += blijft[i] + _teksten(m, i, rng, vermijd, {s.tekst for s in blijft[i]})
            continue
        los = _losse(m, i, rng, vermijd, sleutels, gezien)
        if los is None:      # te krap: dan begint dit onderwerp opnieuw
            sleutels -= {s.vragen[0].sleutel for s in blijft[i]}
            blijft[i], los = [], _krap(matrijs, i, rng, vermijd, sleutels)
        sleutels |= {s.vragen[0].sleutel for s in los}
        gezien |= {A.van_vraag(s.vragen[0]) for s in los}
        stukken += blijft[i] + los
    return orden(Toets(matrijs, tuple(stukken)), zaad)


def _blijft(matrijs, houd):
    """Per regel de stukken van de vorige versie die nog passen."""
    uit = [[] for _ in matrijs.regels]
    if houd is None or houd.matrijs.leerjaar != matrijs.leerjaar:
        return uit
    waar = {(r.vaardigheid, r.maat): i for i, r in enumerate(matrijs.regels)}
    for s in houd.stukken:
        r = houd.matrijs.regels[s.regel]
        i = waar.get((r.vaardigheid, r.maat))
        if i is not None and sum(x.niveau == s.niveau for x in uit[i]) < dict(matrijs.regels[i].aantal).get(s.niveau, 0):
            uit[i].append(dataclasses.replace(s, regel=i))
    return uit


def _nog(matrijs, i, stukken):
    """De matrijs met in regel i alleen wat er nog bij moet."""
    r = matrijs.regels[i]
    aantal = tuple((n, k - sum(s.niveau == n for s in stukken)) for n, k in r.aantal)
    return _met_regel(matrijs, i, dataclasses.replace(r, aantal=aantal))


def _met_regel(matrijs, i, regel):
    """De matrijs met deze regel op plaats i, of zonder die regel (None)."""
    rij = list(matrijs.regels)
    rij[i:i + 1] = [regel] if regel else []
    return dataclasses.replace(matrijs, regels=tuple(rij))


def vervang(toets, plaats, zaad, vermijd=()):
    """De toets met een andere vraag (of tekst) op deze plaats van de stukken, van hetzelfde onderwerp en niveau. None als er geen
    andere is. vermijd = de sleutels van wat er liever niet komt (al weggedaan, of pas gezien)."""
    oud, rest = toets.stukken[plaats], [s for p, s in enumerate(toets.stukken) if p != plaats]
    i, rng = oud.regel, random.Random(zaad)
    r = toets.matrijs.regels[i]
    m = _met_regel(toets.matrijs, i, dataclasses.replace(r, aantal=((oud.niveau, 1),)))
    los = [s for s in [oud, *rest] if not s.tekst]
    try:
        nieuw = (_teksten(m, i, rng, frozenset(vermijd), {s.tekst for s in [oud, *rest] if s.regel == i}) if oud.tekst else
                 _losse(m, i, rng, frozenset(vermijd), {s.vragen[0].sleutel for s in los},
                        {A.van_vraag(s.vragen[0]) for s in los}))
    except TeWeinigVragen:
        nieuw = None
    if not nieuw:
        return None
    return Toets(toets.matrijs, toets.stukken[:plaats] + (nieuw[0],) + toets.stukken[plaats + 1:])


def zonder(toets, plaats):
    """De toets zonder dit stuk; was het het laatste van zijn onderwerp, dan ook zonder dat onderwerp. None = dan is ze leeg."""
    weg = toets.stukken[plaats]
    r = toets.matrijs.regels[weg.regel]
    aantal = tuple((n, k - (n == weg.niveau)) for n, k in r.aantal if k - (n == weg.niveau))
    m = _met_regel(toets.matrijs, weg.regel, dataclasses.replace(r, aantal=aantal) if aantal else None)
    schuif = 0 if aantal else 1
    stukken = tuple(dataclasses.replace(s, regel=s.regel - (schuif if s.regel > weg.regel else 0))
                    for p, s in enumerate(toets.stukken) if p != plaats)
    return Toets(m, stukken) if stukken else None


def _teksten(m, i, rng, vermijd, al=()):
    """al = de teksten van dit onderwerp die er al in staan."""
    r, uit, al = m.regels[i], [], set(al)
    for niveau, n in r.aantal:
        for _ in range(n):
            kan = [k for k in M.teksten(r, m.leerjaar, niveau) if k[0] not in al]
            if not kan:
                raise TeWeinigVragen(r, len(al))
            rng.shuffle(kan)
            zaad, beste = rng.getrandbits(ZAAD_BITS), None
            for tekst, reeks in kan:
                vragen = tuple(M.maak_tekst(r, m.leerjaar, niveau, zaad, tekst, reeks))
                pas = sum(v.sleutel in vermijd for v in vragen)
                if beste is None or pas < beste[0]:
                    beste = pas, Stuk(i, niveau, zaad, vragen, tekst, reeks)
                if not pas:
                    break
            uit.append(beste[1])
            al.add(beste[1].tekst)
    return uit


def _losse(m, i, rng, vermijd, sleutels, gezien):
    """De losse vragen van regel i: eerst getypte, tot minstens de helft getypt is (als het onderwerp typen heeft).
    None als de vragen op raken."""
    r, uit, getypt = m.regels[i], [], 0
    sleutels, gezien = set(sleutels), set(gezien)
    for niveau, n in r.aantal:
        kan_typen = bool(n) and M.heeft_getypt(r, m.leerjaar, niveau)
        for _ in range(n):
            liever_typen, reserve = kan_typen and 2 * getypt < r.totaal, None
            for poging in range(ZOEK):
                zaad = rng.getrandbits(ZAAD_BITS)
                v = M.maak(r, m.leerjaar, niveau, zaad)
                if v.sleutel in sleutels or A.van_vraag(v) in gezien:
                    continue
                minder = (v.sleutel in vermijd, liever_typen and M.is_meerkeuze(v))
                if reserve is None or minder < reserve[0]:
                    reserve = minder, Stuk(i, niveau, zaad, (v,))
                if reserve[0] == (False, False) or poging >= ZOEK_BETER:
                    break
            if reserve is None:
                return None
            stuk = reserve[1]
            uit.append(stuk)
            sleutels.add(stuk.vragen[0].sleutel)
            gezien.add(A.van_vraag(stuk.vragen[0]))
            getypt += not M.is_meerkeuze(stuk.vragen[0])
    return uit


def _krap(m, i, rng, vermijd, sleutels):
    """Een onderwerp met maar net genoeg vragen. Niveaus delen soms vragen: neemt het ene niveau er een die het andere
    niet kan missen, dan schuift ze op (een koppeling, dus het lukt altijd als het kan)."""
    r = m.regels[i]
    plaatsen = [niveau for niveau, n in r.aantal for _ in range(n)]
    pot = {n: M.verschillend(r, m.leerjaar, n, len(plaatsen) + len(sleutels)) for n in set(plaatsen)}
    keuze = {n: sorted(sorted(set(p) - sleutels), key=lambda s: (s in vermijd, rng.random())) for n, p in pot.items()}
    van = {}      # sleutel -> plaats

    def zet(plaats, geprobeerd):
        for sleutel in keuze[plaatsen[plaats]]:
            if sleutel not in geprobeerd:
                geprobeerd.add(sleutel)
                if sleutel not in van or zet(van[sleutel], geprobeerd):
                    van[sleutel] = plaats
                    return True
        return False
    for plaats in range(len(plaatsen)):
        if not zet(plaats, set()):
            raise TeWeinigVragen(r, M.tekort(r, m.leerjaar) or len(van))
    uit = []
    for sleutel, plaats in sorted(van.items(), key=lambda x: x[1]):
        niveau = plaatsen[plaats]
        zaad = pot[niveau][sleutel]
        uit.append(Stuk(i, niveau, zaad, (M.maak(r, m.leerjaar, niveau, zaad),)))
    return uit


# ---- de volgorde -------------------------------------------------------------------------------------------------

def _vooraan(stukken, rng=None):
    """De plaatsen van de 2 stukken waarmee het begint: losse makkelijke vragen, of anders de kortste losse."""
    los = [p for p, s in enumerate(stukken) if not s.tekst]
    if rng:
        rng.shuffle(los)
    return sorted(los, key=lambda p: (stukken[p].niveau != M.MAKKELIJK, R.per_vraag(stukken[p].vragen[0])))[:2]


def _makkelijk_eerst(stukken):
    eerst = _vooraan(stukken)
    return [stukken[p] for p in eerst] + [s for p, s in enumerate(stukken) if p not in eerst]


POGINGEN = 40


def orden(toets, zaad):
    """De toets met haar stukken in de volgorde van de matrijs: dat geeft elke vraag haar vaste nummer, ook op papier."""
    if toets.matrijs.volgorde == M.GEMENGD:
        return _door_elkaar(toets, random.Random(f"{zaad}:volgorde"))
    if toets.matrijs.volgorde == M.PER_ONDERWERP:   # en binnen een onderwerp van makkelijk naar moeilijk
        return Toets(toets.matrijs, tuple(sorted(toets.stukken, key=lambda s: (s.regel, s.niveau))))
    return Toets(toets.matrijs, tuple(_makkelijk_eerst(toets.stukken)))


def _door_elkaar(toets, rng):
    """Elk onderwerp verspreid over elk deel, en elk deel begint met 2 makkelijke vragen: daarvoor moet `delen` net tussen de bakken
    knippen, dus we proberen tot dat zo is."""
    eerste = None
    for _ in range(POGINGEN):
        bakken = [tuple(_makkelijk_eerst(_verspreid(bak, rng))) for bak in _verdeel(toets, rng)]
        t = Toets(toets.matrijs, tuple(s for bak in bakken for s in bak))
        if delen(t) == tuple(filter(None, bakken)):
            return t
        eerste = eerste or t
    return eerste


def _verdeel(toets, rng):
    """De stukken in evenveel bakken als er delen zijn: van elk onderwerp evenveel, en ongeveer even lang."""
    bakken = [[] for _ in range(toets.matrijs.delen)]
    duur = [0] * len(bakken)
    per_regel = {}
    for s in sorted(toets.stukken, key=lambda s: (s.regel, s.niveau, s.zaad)):   # hoe ze nu staan, telt niet mee
        per_regel.setdefault(s.regel, []).append(s)
    for rij in sorted(per_regel.values(), key=lambda rij: -max(map(R.van_stuk, rij))):   # het langste eerst: dat past het moeilijkst
        rng.shuffle(rij)
        for i in range(0, len(rij), len(bakken)):
            kortst = sorted(range(len(bakken)), key=lambda b: duur[b])
            for b, s in zip(kortst, rij[i:i + len(bakken)]):
                bakken[b].append(s)
                duur[b] += R.van_stuk(s)
    return bakken


def _verspreid(stukken, rng):
    """De onderwerpen zo gelijk mogelijk verspreid: 3 vragen van een onderwerp komen vooraan, in het midden en achteraan."""
    telt, al, waar = Counter(s.regel for s in stukken), Counter(), []
    schuif = {r: rng.random() for r in sorted(telt)}
    for p, s in enumerate(stukken):
        waar.append(((al[s.regel] + schuif[s.regel]) / telt[s.regel], p))
        al[s.regel] += 1
    return [stukken[p] for _, p in sorted(waar)]


def overal(per_deel):
    """Staat elk onderwerp dat genoeg vragen (of teksten) heeft, in elk deel?"""
    telt = Counter(s.regel for d in per_deel for s in d)
    return all(any(s.regel == r for s in d) for r, n in telt.items() if n >= len(per_deel) for d in per_deel)


def delen(toets):
    """De stukken per deel, voor iedereen dezelfde. Elk deel duurt ongeveer even lang; een tekst wordt nooit geknipt. Staan de
    onderwerpen door elkaar, dan komt elk onderwerp in allebei de delen."""
    n, uit, al = toets.matrijs.delen, [[]], 0
    totaal = R.van_toets(toets)
    if toets.matrijs.volgorde == M.GEMENGD and n == 2:
        duren = [R.van_stuk(s) for s in toets.stukken]
        for i in sorted(range(1, len(duren)), key=lambda i: (abs(sum(duren[:i]) - totaal / 2), i)):
            if overal(knip := (toets.stukken[:i], toets.stukken[i:])):
                return knip
    for s in toets.stukken:
        duur = R.van_stuk(s)
        if len(uit) < n and uit[-1] and al + duur / 2 > totaal * len(uit) / n:
            uit.append([])
        uit[-1].append(s)
        al += duur
    return tuple(tuple(d) for d in uit)


DEEL, KORT = 10, 6      # vragen: zo lang is een deel hoogstens, en vanaf zo lang is er een pauze


def volgorde(toets, zaad):
    """Per deel de vaste nummers in de volgorde voor één kind (zaad = bv. het ID en het kind). De eerste 2 blijven
    makkelijk (of kort), en een tekst blijft samen met zijn vragen, in hun eigen volgorde. Bij PER_ONDERWERP blijven de vragen
    van een onderwerp samen, de makkelijke eerst."""
    rng, uit, nr = random.Random(zaad), [], 1
    for deel in delen(toets):
        nummers = []
        for s in deel:
            nummers.append(range(nr, nr + len(s.vragen)))
            nr += len(s.vragen)
        if toets.matrijs.volgorde == M.PER_ONDERWERP:
            uit.append(tuple(n for p in _per_onderwerp(deel, rng) for n in nummers[p]))
            continue
        eerst = _vooraan(deel, rng)
        rng.shuffle(eerst)
        rest = [p for p in range(len(deel)) if p not in eerst]
        rng.shuffle(rest)
        uit.append(tuple(n for p in eerst + rest for n in nummers[p]))
    return tuple(uit)


def _per_onderwerp(deel, rng):
    """De plaatsen in dit deel voor één kind: de onderwerpen in een eigen volgorde, en daarin de vragen ook."""
    plaatsen, onderwerpen = list(range(len(deel))), sorted({s.regel for s in deel})
    rng.shuffle(plaatsen)
    rng.shuffle(onderwerpen)
    return sorted(plaatsen, key=lambda p: (onderwerpen.index(deel[p].regel), deel[p].niveau != M.MAKKELIJK))


def rustpunten(toets, per_deel):
    """Voor een kind dat in delen werkt: de plaatsen waar een pauze komt. per_deel = zijn volgorde. Een toets zonder delen krijgt er
    van hoogstens DEEL vragen, minstens 2; een tekst wordt nooit geknipt. Een heel korte toets niet."""
    nummers, vragen = [n for deel in per_deel for n in deel], dict(toets.vragen)
    if len(per_deel) > 1:
        return [sum(map(len, per_deel[:i])) for i in range(1, len(per_deel))]
    delen_ = max(2, -(-len(nummers) // DEEL)) if len(nummers) >= KORT else 1
    kan = [i for i in range(1, len(nummers)) if vragen[nummers[i - 1]][0] is not vragen[nummers[i]][0]]
    return sorted({min(kan, key=lambda i: abs(i - len(nummers) * d / delen_)) for d in range(1, delen_)}) if kan else []


# ---- het recept ----------------------------------------------------------------------------------------------------

def naar_recept(toets):
    """De toets als gewone gegevens (JSON), zonder de vragen zelf. Er staat nooit iets in over een kind."""
    m = toets.matrijs
    met = {"volgorde": m.volgorde} if m.volgorde else {}   # een toets van vroeger houdt haar vorm: een oudere versie leest ze nog
    return {"vorm": MET_VOLGORDE if met else VORM, **met, "versie": VERSIE, "titel": A.nette_titel(m.titel), "soort": m.soort, "leerjaar": m.leerjaar,
            "limiet": m.limiet, "delen": m.delen,
            "regels": [[r.vaardigheid, r.maat, r.punten, r.menu, r.domein] for r in m.regels],
            "stukken": [[s.regel, s.niveau, s.zaad, *([s.tekst, s.reeks] if s.tekst else []),
                         "".join(A.letters(A.van_vraag(v), CONTROLE) for v in s.vragen)] for s in toets.stukken],
            "vinger": toets.vingerafdruk()[:16]}


def van_recept(recept):
    """De toets opnieuw maken. Precies dezelfde vragen, of een fout: ReceptFout (geen recept) of AndereVragen."""
    try:
        if recept["vorm"] not in (VORM, MET_VOLGORDE):
            raise ReceptFout("Deze toets is gemaakt met een nieuwere versie van het programma. Werk eerst bij.")
        _instellingen(recept)
        versie, leerjaar = recept["versie"], recept["leerjaar"]
        volgorde_ = recept["volgorde"] if recept["vorm"] == MET_VOLGORDE else ""
        regels = [M.Regel(v, (), p, maat, menu, domein) for v, maat, p, menu, domein in recept["regels"]]
        stukken, anders, nr, aantal = [], [], 1, {}
        for i, niveau, zaad, *tekst, controle in recept["stukken"]:
            if not _tussen(i, 0, len(regels) - 1) or not controle:
                raise ReceptFout(ONLEESBAAR)
            hoeveel = len(controle) // CONTROLE
            stuk = _opnieuw(regels[i], leerjaar, i, niveau, zaad, tekst)
            nu = [A.letters(A.van_vraag(v), CONTROLE) for v in stuk.vragen]
            toen = [controle[k * CONTROLE:(k + 1) * CONTROLE] for k in range(hoeveel)]
            anders += [nr + k for k in range(hoeveel) if len(nu) != hoeveel or nu[k] != toen[k]]
            nr += hoeveel
            stukken.append(stuk)
            aantal.setdefault(i, {}).setdefault(niveau, 0)
            aantal[i][niveau] += 1
        if anders:
            raise AndereVragen(anders, versie)
        regels = [dataclasses.replace(r, aantal=tuple(sorted(aantal.get(i, {}).items()))) for i, r in enumerate(regels)]
        toets = Toets(M.Matrijs(recept["titel"], recept["soort"], leerjaar, tuple(regels), recept["limiet"],
                                recept["delen"], volgorde_), tuple(stukken))
        if toets.vingerafdruk()[:16] != recept["vinger"]:
            raise AndereVragen([], versie)
        return toets
    except (ReceptFout, AndereVragen):
        raise
    except (KeyError, IndexError, TypeError, ValueError, AttributeError) as e:
        raise ReceptFout(ONLEESBAAR) from e


def _instellingen(recept):
    """Een deelcode komt van buiten: alleen gewone waarden mogen erin."""
    limiet, regels = recept["limiet"], recept["regels"]
    teksten = [recept["titel"], recept["versie"]]
    for vaardigheid, maat, _, menu, domein in regels:
        teksten += [vaardigheid, maat, menu, domein]
    goed = (recept["leerjaar"] in leerjaren.LEERJAREN and recept["soort"] in M.SOORTEN
            and all(isinstance(x, str) and x.isprintable() and len(x) <= MEEST_LETTERS for x in teksten)
            and (limiet is None or _tussen(limiet, 1, 600)) and _tussen(recept["delen"], 1, 9)
            and all(_tussen(r[2], 0, 100) for r in regels) and len(recept["stukken"]) <= MEEST_STUKKEN)
    if not goed:
        raise ReceptFout(ONLEESBAAR)


def _tussen(x, laag, hoog):
    return type(x) is int and laag <= x <= hoog


def _opnieuw(regel, leerjaar, i, niveau, zaad, tekst):
    """Eén stuk uit het recept. Kan deze versie het niet meer maken, dan een stuk zonder vragen."""
    if not (_tussen(niveau, 0, len(leerjaren.NIVEAUS) - 1) and _tussen(zaad, 0, 2 ** ZAAD_BITS - 1)):
        raise ReceptFout(ONLEESBAAR)
    try:
        if tekst:
            return Stuk(i, niveau, zaad, tuple(M.maak_tekst(regel, leerjaar, niveau, zaad, *tekst)), *tekst)
        return Stuk(i, niveau, zaad, (M.maak(regel, leerjaar, niveau, zaad),))
    except (KeyError, AttributeError, TypeError, ValueError, IndexError):   # het onderwerp of de leerlijn veranderde
        return Stuk(i, niveau, zaad, (), *tekst)
