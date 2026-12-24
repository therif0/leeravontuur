"""Een blad om af te drukken (werk/afdrukken.md): een reeks van één onderwerp, of een gemengde reeks.

Het blad bewaart niets: de code zegt waaruit het gemaakt is (de bronnen, het leerjaar, hoe moeilijk, hoeveel vragen en een
startgetal), en maakt precies dezelfde vragen opnieuw. De laatste letters controleren dat. De kern kent het leerplan niet: wie dit
aanroept, geeft de bronnen mee (een onderwerp, een domein of een vak, met zijn vaste id). Hoe een vraag op papier staat: bladvorm.py."""

import json
import random
import re
from collections import Counter
from dataclasses import dataclass, replace

from . import bladvorm as BV
from . import klok, leerjaren, onderwerp, reeks, verfijnen
from .getal import met_eenheid
from .toetsen import afdruk as A
from .toetsen import matrijs as M

AANTALLEN = (10, 15, 20, 30)
DRIL = (50, 100)         # korte sommen, enkel waar verfijnen.kan_drillen()
GEWOON = 15
MEEST_BRONNEN = 3
PER_ONDERWERP = 3        # een gemengd blad: zoveel vragen na elkaar uit hetzelfde onderwerp
ZOEK = 300               # zo vaak na elkaar niets nieuws = de vragen zijn op
ZOEK_PAST = 3000         # zo vaak achter elkaar mag een vraag niet bij de verfijning passen (hele uren zijn zeldzaam)
GEEN, ANTWOORDEN, STAPPEN = "geen", "antwoorden", "stappen"       # het antwoordblad

# kan een onderwerp op papier?
SCHERM, LATER, DEEL, HEEL = "scherm", "later", "deel", "heel"
JAREN = ("3", "4", "5", "6")
PROEF = 25               # zoveel vragen per leerjaar bekijken we daarvoor

LETTERS = len(A.LETTERS)
GEMAAKT = "blad:"        # de sleutel van een gemaakt blad in de opslag, met de code erachter
KOP, ZAAD, BRON, FIJN, CONTROLE = 2, 4, 3, 4, 2      # zoveel letters in de code

MOEILIJK_VANAF = 5       # minder antwoorden zegt nog niets
MOEILIJK_LAATSTE = 20
MOEILIJK_ONDER = 0.8


class BladFout(ValueError):
    """Dit blad kan niet (opnieuw) gemaakt worden; de tekst is voor de volwassene."""


@dataclass(frozen=True)
class Bron:
    """Waaruit de vragen komen: één onderwerp, of alle onderwerpen van een domein of een vak."""
    id: str
    naam: str
    regels: tuple        # matrijs.Regel's, zonder aantal


@dataclass(frozen=True)
class Keuze:
    bronnen: tuple
    leerjaar: str
    niveau: int = M.NORMAAL
    aantal: int = GEWOON
    zaad: int = 0
    fijn: tuple = ()     # verfijnen.py: enkel bij één onderwerp; () = alles

    @property
    def regel(self):
        """Het ene onderwerp op dit blad, of None bij een gemengd blad."""
        return self.bronnen[0].regels[0] if len(self.bronnen) == 1 and len(self.bronnen[0].regels) == 1 else None

    @property
    def drillen(self):
        return self.aantal in DRIL

    @property
    def verfijnd(self):
        return self.drillen or any(self.fijn)


@dataclass(frozen=True)
class Item:
    nr: int
    vraag: object
    vorm: BV.Vorm
    stappen: tuple = ()
    punten: int = 0      # enkel op een toets


@dataclass(frozen=True)
class Groep:
    """Vragen met dezelfde opdracht, die er 1 keer boven staat."""
    naam: str            # van het onderwerp
    opdracht: str
    items: tuple
    voorbeeld: Item | None = None


@dataclass(frozen=True)
class Blad:
    keuze: Keuze
    groepen: tuple
    code: str

    @property
    def aantal(self):
        return sum(len(g.items) for g in self.groepen)

    @property
    def titel(self):
        return M.opsomming(b.naam for b in self.keuze.bronnen)

    @property
    def verfijning(self):
        """Wat er gekozen is, in woorden."""
        k = self.keuze
        return verfijnen.in_woorden(k.regel, k.leerjaar, _niveau(k.regel, k.leerjaar, k.niveau), k.fijn) if any(k.fijn) else ""


def nieuw_zaad(rng=random):
    return rng.randrange(LETTERS ** ZAAD)


# ---- wat kan op papier? ------------------------------------------------------------------------------------

def _niveau(regel, leerjaar, niveau):
    """Het niveau dat het dichtst bij het gevraagde ligt, of None als dit onderwerp er in dit leerjaar niet is."""
    kan = M.niveaus(regel, leerjaar)
    return leerjaren.dichtste_niveau([i in kan for i in range(len(leerjaren.NIVEAUS))], niveau) if kan else None


def _op_papier(regel, leerjaar, niveau):
    n = _niveau(regel, leerjaar, niveau)
    return n is not None and any(BV.vorm(k.vraag) for k in M.kenmerken(regel, leerjaar, n))


def fijn_niveau(keuze):
    """(regel, leerjaar, niveau) om te verfijnen, of None: bij een gemengd blad, of als dit onderwerp hier niets te kiezen heeft."""
    n = _niveau(keuze.regel, keuze.leerjaar, keuze.niveau) if keuze.regel else None
    waar = (keuze.regel, keuze.leerjaar, n)
    return waar if n is not None and any(verfijnen.bestaan(*waar)) else None


def aantallen(keuze):
    return AANTALLEN + (DRIL if keuze.regel and verfijnen.kan_drillen(keuze.regel) else ())


def kan(bron, leerjaar, niveau=M.NORMAAL):
    return any(_bestaat(r, leerjaar) and _op_papier(r, leerjaar, niveau) for r in bron.regels)


def leerjaren_van(bron):
    """De leerjaren waarin dit onderwerp (of iets uit dit domein) bestaat."""
    return [j for j in leerjaren.LEERJAREN if any(_bestaat(r, j) for r in bron.regels)]


def stand(bron):
    """Kan dit onderwerp op papier: HEEL, DEEL (niet de vragen met een tekening), LATER, of alleen op het scherm (SCHERM)."""
    if not bron.regels:
        return SCHERM
    vormen = {bool(BV.vorm(M.maak(r, j, M.NORMAAL, zaad))) for r in bron.regels for j in JAREN if _bestaat(r, j) for zaad in range(PROEF)}
    return HEEL if vormen == {True} else DEEL if True in vormen else LATER


def _bestaat(regel, leerjaar):
    return M.leerstof(regel, leerjaar) is not None


# ---- maken -------------------------------------------------------------------------------------------------------

def maak(keuze):
    """Het blad bij deze keuze: altijd hetzelfde. BladFout als er niets op papier kan."""
    rng = random.Random(keuze.zaad)
    regels = [r for b in keuze.bronnen for r in b.regels if _bestaat(r, keuze.leerjaar)]
    regels = [r for r in regels if not M.is_tekst(r)] or regels        # gemengd: geen lange teksten ertussen
    rng.shuffle(regels)
    per_regel = _verdeel(regels, keuze, rng)
    if not per_regel and keuze.verfijnd:
        raise BladFout("Met deze keuzes samen zijn er geen vragen. Verfijn wat minder.")
    if not per_regel:
        raise BladFout(f"Hiervan kan in het {leerjaren.NAMEN[keuze.leerjaar]} nog niets op papier.")
    groepen, nr = [], 1
    for r, vragen in per_regel.items():
        for opdracht, items in groepeer(vragen):
            groepen.append(Groep(M.naam(r), opdracht, tuple(
                Item(nr + i, v, vorm, stappen(r, v)) for i, (v, vorm) in enumerate(items))))
            nr += len(items)
    return Blad(keuze, tuple(groepen), _code(keuze, [i.vraag for g in groepen for i in g.items]))


def _verdeel(regels, keuze, rng):
    """{regel: [vraag]}: om beurten een paar vragen per onderwerp, tot het blad vol is of alles op is."""
    uit, sleutels, afdrukken, lang = {}, set(), set(), 0
    open_ = list(regels)
    while open_:
        for r in list(open_):
            nodig = keuze.aantal - sum(map(len, uit.values()))
            if nodig <= 0:
                return uit
            is_lang = reeks.is_lang(r.vaardigheid) and len(regels) > 1
            n = nodig if len(open_) == 1 and not is_lang else min(nodig, 1 if is_lang else PER_ONDERWERP)
            if is_lang and lang >= reeks.MAX_LANG or r not in uit and not _op_papier(r, keuze.leerjaar, keuze.niveau):
                open_.remove(r)
                continue
            erbij = _tekst(r, keuze, rng, uit.get(r))[:nodig] if M.is_tekst(r) else _los(r, keuze, n, rng, sleutels, afdrukken)
            if erbij:
                uit.setdefault(r, []).extend(erbij)
                lang += is_lang
            else:
                open_.remove(r)
    return uit


def _zeef(regel, keuze):
    return verfijnen.zeef(regel, keuze.leerjaar, _niveau(regel, keuze.leerjaar, keuze.niveau), keuze.fijn, keuze.drillen) if keuze.verfijnd else None


def _los(regel, keuze, n, rng, sleutels, afdrukken):
    """n nieuwe vragen, liefst minstens de helft om te schrijven in plaats van te kiezen."""
    niveau, uit, droog = _niveau(regel, keuze.leerjaar, keuze.niveau), [], 0
    schrijf = any(BV.vorm(k.vraag) and not M.is_meerkeuze(k.vraag) for k in M.kenmerken(regel, keuze.leerjaar, niveau))
    kies, past, ernaast = 0, _zeef(regel, keuze), 0
    while len(uit) < n and droog < ZOEK and ernaast < ZOEK_PAST:
        v = M.maak(regel, keuze.leerjaar, niveau, rng.getrandbits(24))
        if past and not past(v):
            ernaast += 1
            continue
        ernaast = 0
        if v.sleutel in sleutels:
            droog += 1
            continue
        vinger, meerkeuze = A.van_vraag(v), M.is_meerkeuze(v)
        te_veel = schrijf and meerkeuze and 2 * (kies + 1) > n and droog < ZOEK // 2
        if vinger in afdrukken or te_veel or not BV.vorm(v):
            droog += 1
            continue
        droog, kies = 0, kies + meerkeuze
        sleutels.add(v.sleutel)
        afdrukken.add(vinger)
        uit.append(v)
    return uit


def _tekst(regel, keuze, rng, al):
    """De vragen bij de volgende tekst die er nog niet op staat."""
    niveau, gehad = _niveau(regel, keuze.leerjaar, keuze.niveau), {v.data.get("tekst") for v in al or ()}
    mogelijk = [t for t in M.teksten(regel, keuze.leerjaar, niveau) if t[0] not in gehad]
    gekozen = verfijnen.tekst(regel, keuze.leerjaar, niveau, keuze.fijn)
    if gekozen:                                        # één tekst: met al haar vragen, uit de 2 reeksen
        return [v for t, welke in mogelijk if t == gekozen
                for v in M.maak_tekst(regel, keuze.leerjaar, niveau, rng.getrandbits(24), t, welke) if BV.vorm(v)]
    if not mogelijk:
        return []
    tekst, welke = rng.choice(mogelijk)
    return [v for v in M.maak_tekst(regel, keuze.leerjaar, niveau, rng.getrandbits(24), tekst, welke) if BV.vorm(v)]


def groepeer(vragen):
    """[(opdracht, [(vraag, vorm)])]. Staat dezelfde zin bij meer vragen ("Welk woord past?"), dan komt ze 1 keer in de opdracht."""
    vormen = [BV.vorm(v) for v in vragen]
    telt = Counter(stuk for f in vormen for stuk in set(_stukken(f)))
    groepen = {}
    for v, f in zip(vragen, vormen):
        stukken, alleen = _stukken(f), f.soort in (BV.ORDEN, BV.TABEL) or "tekening" in f.extra and f.soort != BV.KIES
        kop = next((s for s in stukken if telt[s] > 1 and s[-1] in "?:." and s[0] != "(" and (alleen or stukken[1:] or "tekening" in f.extra)), "")
        opdracht = f.opdracht
        if kop:
            f = replace(f, tekst="   ".join(s for s in stukken if s != kop))
            opdracht = kop if alleen else f"{kop.rstrip(':') + '.' if kop.endswith(':') else kop} {opdracht}"
        groepen.setdefault((opdracht, f.soort), []).append((v, f))
    # wat een tekening heeft, staat in een groep bij elkaar: dan passen er 2 of 3 naast elkaar
    return [(opdracht, sorted(items, key=lambda i: "tekening" in i[1].extra)) for (opdracht, _), items in groepen.items()]


def _stukken(vorm):
    """De stukken van de tekst: de opdracht en de zin staan een eind uit elkaar."""
    return [s.strip() for s in re.split(r"\s{2,}" if vorm.soort == BV.KIES else r"\s{3,}", vorm.tekst) if s.strip()]


def stappen(regel, v):
    """Hoe je eraan komt, regel per regel (voor het antwoordblad)."""
    o = M.onderwerp(regel, v.leerjaar)
    opl = o.oplossing_of_niets(v) if isinstance(o, onderwerp.Onderwerp) else None
    regels = [s.reken for s in opl.stappen] if opl and opl.stappen else [r for r in o.uitleg(v) if isinstance(r, str)]
    return tuple(filter(None, map(BV.uitleg, regels)))


def met_voorbeeld(blad):
    """Het blad met bij elk onderwerp een uitgewerkt voorbeeld bovenaan, met een andere vraag."""
    k, uit, gezien = blad.keuze, [], set()
    regels = {M.naam(r): r for b in k.bronnen for r in b.regels}
    op_blad = {i.vraag.sleutel for g in blad.groepen for i in g.items}
    for g in blad.groepen:
        eerste = g.items[0]
        if g.naam not in gezien and eerste.vorm.soort != BV.LEES:
            gezien.add(g.naam)
            g = replace(g, voorbeeld=_voorbeeld(regels[g.naam], k, eerste, op_blad))
        uit.append(g)
    return replace(blad, groepen=tuple(uit))


def _voorbeeld(regel, keuze, eerste, op_blad):
    rng, niveau = random.Random(f"{keuze.zaad}:voorbeeld"), _niveau(regel, keuze.leerjaar, keuze.niveau)
    soort, past = eerste.vraag.data.get("soort"), _zeef(regel, keuze)
    for _ in range(ZOEK_PAST if past else ZOEK):
        v = M.maak(regel, keuze.leerjaar, niveau, rng.getrandbits(24))
        if past and not past(v):
            continue
        vorm = BV.vorm(v)
        if vorm and v.sleutel not in op_blad and v.data.get("soort") == soort and vorm.opdracht == eerste.vorm.opdracht:
            return Item(0, v, vorm, stappen(regel, v))
    return None


# ---- de code --------------------------------------------------------------------------------------------------------

def _schrijf(getal, lengte):
    uit = ""
    for _ in range(lengte):
        getal, rest = divmod(getal, LETTERS)
        uit = A.LETTERS[rest] + uit
    return uit


def _lees(letters):
    getal = 0
    for x in letters:
        getal = getal * LETTERS + A.LETTERS.index(x)
    return getal


def bron_letters(bron_id):
    return A.letters(bron_id, BRON)


VERFIJND = KOP + ZAAD + BRON + FIJN + CONTROLE       # zo lang is de code van een verfijnd blad (altijd 1 onderwerp)
KOP_MATEN = (len(leerjaren.LEERJAREN), len(leerjaren.NIVEAUS), len(AANTALLEN), MEEST_BRONNEN)


def _code(k, vragen):
    kop = 0
    for maat, i in zip(KOP_MATEN, (leerjaren.LEERJAREN.index(k.leerjaar), k.niveau, 0 if k.drillen else AANTALLEN.index(k.aantal), len(k.bronnen) - 1)):
        kop = kop * maat + i
    letters = (_schrijf(kop, KOP) + _schrijf(k.zaad, ZAAD) + "".join(bron_letters(b.id) for b in k.bronnen) + (_fijn(k) if k.verfijnd else "")
               + A.letters(A.van_gegevens([A.van_vraag(v) for v in vragen]), CONTROLE))
    return "-".join(letters[i:i + 4] for i in range(0, len(letters), 4))


def _fijn(k):
    """De verfijning als letters: welk drilblad (0 = geen), dan de keuzes."""
    alle = verfijnen.keuzes(k.regel, k.leerjaar, _niveau(k.regel, k.leerjaar, k.niveau))
    getal = verfijnen.naar_getal(alle, k.fijn) * (len(DRIL) + 1) + (DRIL.index(k.aantal) + 1 if k.drillen else 0)
    return _schrijf(getal, FIJN)


def _lees_fijn(k, letters):
    """De Keuze met de verfijning uit deze letters erbij, of None als dat niet kan."""
    getal, dril = divmod(_lees(letters), len(DRIL) + 1)
    niveau = _niveau(k.regel, k.leerjaar, k.niveau) if k.regel else None
    if niveau is None or dril and not verfijnen.kan_drillen(k.regel):
        return None
    fijn = verfijnen.van_getal(verfijnen.keuzes(k.regel, k.leerjaar, niveau), getal)
    return None if fijn is None else replace(k, fijn=fijn, aantal=DRIL[dril - 1] if dril else k.aantal)


def van_code(tekst, bronnen):
    """Het blad van deze code. bronnen = {id: Bron} van het hele leerplan. BladFout met wat er scheelt."""
    letters = "".join(x for x in tekst.upper() if x.isalnum())
    fout = BladFout("Deze code klopt niet. Kijk ze letter per letter na (er staat nooit een O, 0, I of 1 in).")
    if set(letters) - set(A.LETTERS) or len(letters) not in [KOP + ZAAD + BRON * n + CONTROLE for n in range(1, MEEST_BRONNEN + 1)] + [VERFIJND]:
        raise fout
    kop, waarden = _lees(letters[:KOP]), []
    for maat in reversed(KOP_MATEN):
        kop, i = divmod(kop, maat)
        waarden.append(i)
    n, aantal, niveau, jaar = waarden
    fijn = letters[-CONTROLE - FIJN:-CONTROLE] if len(letters) == VERFIJND else ""
    midden = letters[KOP + ZAAD:len(letters) - CONTROLE - len(fijn)]
    per = {bron_letters(i): b for i, b in bronnen.items()}
    gekozen = tuple(per.get(midden[i:i + BRON]) for i in range(0, len(midden), BRON))
    if kop or None in gekozen or len(gekozen) != n + 1:
        raise fout
    keuze = Keuze(gekozen, leerjaren.LEERJAREN[jaar], niveau, AANTALLEN[aantal], _lees(letters[KOP:KOP + ZAAD]))
    if fijn:
        keuze = _lees_fijn(keuze, fijn)
        if keuze is None:
            raise fout
    blad = maak(keuze)
    if blad.code.replace("-", "") != letters:
        raise BladFout("Deze versie van het programma maakt dit blad niet meer precies zo, of er staat een fout in de code. "
                       "Kijk de code na. Klopt ze, gebruik dan het bestand van toen (in Documenten).")
    return blad


# ---- welke bladen zijn er al gemaakt? ----------------------------------------------------------------------------------

def onthoud(opslag, blad):
    """Bewaart de code van dit blad, zodat ze nooit verloren gaat. Eén regel per code: opnieuw afdrukken zet ze weer bovenaan."""
    wat = [blad.titel, leerjaren.NAMEN[blad.keuze.leerjaar], met_eenheid(blad.aantal, "vragen"), *filter(None, [blad.verfijning])]
    opslag.zet_algemeen(GEMAAKT + blad.code, json.dumps({"tijd": klok.iso(), "wat": " · ".join(wat)}, ensure_ascii=False))


def gemaakt(opslag):
    """[(code, tijd, wat)] van alle bladen, het laatste eerst. Een kapotte regel telt niet mee."""
    uit = []
    for sleutel, waarde in opslag.algemeen_met(GEMAAKT):
        try:
            d = json.loads(waarde)
            uit.append((sleutel.removeprefix(GEMAAKT), klok.datum(d["tijd"]), str(d["wat"]), d["tijd"]))
        except (ValueError, KeyError, TypeError):
            continue
    return [x[:3] for x in sorted(uit, key=lambda x: x[3], reverse=True)]


# ---- wat vindt een kind moeilijk? --------------------------------------------------------------------------------------

def moeilijk(opslag, kind, bronnen):
    """[(Bron, juist, aantal)]: de onderwerpen waar het laatst het meest fout ging, het moeilijkste eerst, hoogstens MEEST_BRONNEN.
    Alleen wat op papier kan en wat het kind al leerde. bronnen = per onderwerp één."""
    niet, uit = opslag.instellingen_van(kind.id).niet_geleerd, []
    for b in bronnen:
        if b.id in niet or len(b.regels) != 1:
            continue
        r = b.regels[0]
        rijen = [a for a in opslag.recente_antwoorden(kind.id, r.vaardigheid, 200, reeks.SNEL)
                 if not r.maat or M.maat_van(a["sleutel"]) == r.maat][:MOEILIJK_LAATSTE]
        juist = sum(bool(a["juist"]) for a in rijen)
        if len(rijen) >= MOEILIJK_VANAF and juist < MOEILIJK_ONDER * len(rijen) and kan(b, kind.leerjaar):
            uit.append((b, juist, len(rijen)))
    return sorted(uit, key=lambda x: x[1] / x[2])[:MEEST_BRONNEN]
