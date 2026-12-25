"""Visuele modellen als gewone data. De terminal (of later een GUI) tekent ze.

Getallenlijn: van..tot met streepjes om de `stap`, een pijl (aflezen) en markeringen (sprongen).
Een getallenlijn kan inzoomen: het stuk tussen twee streepjes wordt de nieuwe lijn met 10 keer kleinere stappen.
"""

import math
import re
from dataclasses import dataclass, field, replace
from decimal import Decimal


@dataclass
class Getallenlijn:
    van: Decimal
    tot: Decimal
    stap: Decimal
    label_elke: int = 1              # elk hoeveelste streepje een getal krijgt
    pijl: Decimal | None = None      # een pijl die het kind moet aflezen
    markeringen: dict = field(default_factory=dict)  # waarde -> korte tekst (bv. "start")
    eenheid: str = ""                # bv. "°C" (thermometer)
    vulling: Decimal | None = None   # thermometer: gekleurd tot hier

    def streepjes(self):
        uit, x = [], self.van
        while x <= self.tot:
            uit.append(x)
            x += self.stap
        return uit

    def inzoomen(self, rond):
        """Het stuk [rond, rond + stap] wordt de nieuwe lijn, met stappen 10 keer kleiner."""
        nieuwe = self.stap / 10
        return replace(self, van=rond, tot=rond + self.stap, stap=nieuwe, label_elke=5, pijl=None,
                       markeringen={})

    def kan_inzoomen(self, minste_stap):
        return self.stap / 10 >= minste_stap

    def dichtst(self, waarde):
        """Het streepje dat het dichtst bij waarde ligt."""
        return min(self.streepjes(), key=lambda s: abs(s - waarde))


def lijn_rond(van, tot, stap, **kw):
    return Getallenlijn(Decimal(van), Decimal(tot), Decimal(stap), **kw)


# alle plaatswaarden, één keer (ook voor wiskunde/getallen.py): (macht van 10, naam, afkorting)
PLAATSWAARDEN = [
    (10, "tienmiljarden", "TMd"), (9, "miljarden", "Md"), (8, "honderdmiljoenen", "HM"), (7, "tienmiljoenen", "TM"),
    (6, "miljoenen", "M"), (5, "honderdduizendtallen", "HD"), (4, "tienduizendtallen", "TD"),
    (3, "duizendtallen", "D"), (2, "honderdtallen", "H"), (1, "tientallen", "T"), (0, "eenheden", "E"),
    (-1, "tienden", "t"), (-2, "honderdsten", "h"), (-3, "duizendsten", "d"),
]
# de plaatswaarden boven het rooster (#18): macht van 10 → (kort, lang), van tienmiljoenen tot duizendsten
PLAATSEN = {k: (a, n) for k, n, a in PLAATSWAARDEN if -3 <= k <= 7}


@dataclass
class Rooster:
    """Cijferen onder elkaar (+, −, ×). Elk cijfer in een vakje; een komma staat tussen twee vakjes.

    Kolommen tellen van links (0) naar rechts (breedte − 1). Bij + en − staan de getallen uitgelijnd op de
    komma (`rechts` = aantal kolommen na de komma, de komma van de uitkomst staat vast). Bij × staan ze
    rechts uitgelijnd en zet het kind de komma van de uitkomst zelf (`komma_zelf`).
    """
    teken: str                 # "+", "−" of "×"
    gegeven: list              # de getallen als tekst, bv. ["347", "12,5"]
    breedte: int
    rechts: int = 0
    invul: list = field(default_factory=lambda: ["uitkomst"])  # rijen om in te vullen; de laatste = de uitkomst
    verwacht: list = field(default_factory=list)                # wat er in elke invulrij hoort (tekst)
    komma_zelf: bool = False

    def macht(self, kolom):
        """De plaats van een kolom als macht van 10 (0 = eenheden, −1 = tienden …)."""
        return self.breedte - 1 - self.rechts - kolom

    def plaatswaarden_kloppen(self):
        """Hebben de kolommen een vaste plaatswaarde? Niet bij × met een kommagetal: daar staan de getallen rechts
        uitgelijnd, niet op de komma (#18)."""
        return not (self.komma_zelf and any("," in g for g in self.gegeven))

    def plaats_naam(self, kolom):
        """(kort, lang) voor de plaatswaarde van een kolom, bv. ("T", "tientallen"), of None (#18)."""
        return PLAATSEN.get(self.macht(kolom)) if self.plaatswaarden_kloppen() else None

    def plaats(self, tekst):
        """({kolom: cijfer}, kolom waarna de komma staat of None) voor een getal in dit rooster."""
        geheel, _, na = tekst.partition(",")
        if self.komma_zelf:  # rechts uitgelijnd
            cijfers = geheel + na
            eerste = self.breedte - len(cijfers)
            komma = self.breedte - 1 - len(na) if na else None
        else:
            eerste = self.breedte - self.rechts - len(geheel)
            cijfers = geheel + na
            komma = self.breedte - self.rechts - 1 if na else None
        return {eerste + i: c for i, c in enumerate(cijfers)}, komma

    def vaste_komma(self):
        return None if self.komma_zelf or not self.rechts else self.breedte - self.rechts - 1

    def lees(self, cellen, komma=None):
        """Leest een ingevulde rij {kolom: cijfer}. Geeft (tekst, None) of (None, melding)."""
        if not cellen:
            return None, "Vul eerst de uitkomst in (de onderste rij)."
        kolommen = sorted(cellen)
        if kolommen[-1] - kolommen[0] + 1 != len(kolommen):
            return None, "Er staat een leeg vakje tussen je cijfers. Vul het in (eventueel met een 0)."
        if self.komma_zelf:
            komma = komma
        else:
            komma = self.vaste_komma()
            eenheden = self.breedte - self.rechts - 1
            if kolommen[-1] < eenheden or kolommen[0] > eenheden:
                return None, "Vul ook de eenheden in (een 0 als het moet)."
        geheel = "".join(cellen[k] for k in kolommen if komma is None or k <= komma)
        na = "".join(cellen[k] for k in kolommen if komma is not None and k > komma)
        if not geheel:
            geheel = "0"
        return geheel + ("," + na if na else ""), None


@dataclass
class Stap:
    """Eén stap van een staartdeling: deel, maal, min of neer."""
    soort: str
    vraag: str
    antwoord: int
    tip: str
    plaats: int                # index van het laatste cijfer van het deeltal dat meedoet
    komma_ervoor: bool = False  # deel: zet eerst een komma in het quotiënt


@dataclass
class Staartdeling:
    deeltal: str               # zoals getoond (aangevuld met nullen als er decimalen bij moeten), bv. "49,40"
    deler: int
    stappen: list
    rest: int = 0

    def cijfers(self):
        return self.deeltal.replace(",", "")

    def komma_index(self):
        """Aantal cijfers voor de komma."""
        return len(self.deeltal.partition(",")[0])

    MARGE = 2  # plaats voor het minteken links

    def kolom(self, i):
        """Tekenkolom van cijfer i van het deeltal."""
        return self.MARGE + 2 * i

    def beeld(self, gedaan):
        """Na `gedaan` stappen: (regels links als tekst, quotiënt als tekst)."""
        t = self.tekening(gedaan)
        return t["regels"], t["quotient"]

    def tekening(self, gedaan, bezig=None):
        """Wat er staat na `gedaan` stappen, en (bezig = wat het kind al typte, ook "") de stap die nu bezig is (#17):
        {"regels": tekst links, "quotient": tekst, "plek": waar de cursor staat (("q", kolom) in het quotiënt of
        (regel, kolom) links, of None), "getypt": {(regel, kolom)} van wat het kind nu typt, "stippels": {(regel,
        kolom)} van de stippellijn: bij elke stap neer, van het cijfer van het deeltal naar beneden (lege plaatsen)}."""
        k = self.komma_index()
        regels = [{self.kolom(i): c for i, c in enumerate(self.cijfers())}]
        if k < len(self.cijfers()):
            regels[0][self.kolom(k) - 1] = ","
        quotient = ""
        stippels = set()

        def rechts_op(getal, p, voor=""):
            tekst = str(getal)
            regel = {self.kolom(p - j): c for j, c in enumerate(reversed(tekst))}
            if voor and tekst:
                regel[self.kolom(p - len(tekst) + 1) - 2] = voor
            return regel

        def streep(p):
            links = min(regels[-1]) + (2 if regels[-1].get(min(regels[-1])) == "−" else 0)
            regels.append({x: "─" for x in range(links, self.kolom(p) + 1)})

        def neer(p, getal):
            if len(regels) > 1:
                regels[-1] = rechts_op(getal, p)
            else:
                regels.append(rechts_op(getal, p))
            stippels.update((r, self.kolom(p)) for r in range(1, len(regels) - 1))

        for st in self.stappen[:gedaan]:
            if st.soort == "deel":
                quotient += ("," if st.komma_ervoor else "") + str(st.antwoord)
            elif st.soort == "maal":
                regels.append(rechts_op(st.antwoord, st.plaats, "−"))
            elif st.soort == "min":
                streep(st.plaats)
                regels.append(rechts_op(st.antwoord, st.plaats))
            elif st.soort == "neer":
                neer(st.plaats, st.antwoord)
        plek, getypt = None, set()
        if bezig is not None and gedaan < len(self.stappen):
            st = self.stappen[gedaan]
            if st.soort == "deel":
                quotient += ("," if st.komma_ervoor else "") + bezig
                plek = ("q", len(quotient))
            elif st.soort in ("maal", "min"):
                if st.soort == "min":
                    streep(st.plaats)
                regels.append(rechts_op(bezig, st.plaats, "−" if st.soort == "maal" else ""))
                r = len(regels) - 1
                getypt = {(r, self.kolom(st.plaats - j)) for j in range(len(bezig))}
                plek = (r, self.kolom(st.plaats) + 1)
            else:  # neer: de stippellijn tot waar het cijfer komt
                if len(regels) == 1:
                    regels.append({})
                r = len(regels) - 1
                stippels.update((rr, self.kolom(st.plaats)) for rr in range(1, r))
                plek = (r, self.kolom(st.plaats))
        stippels = {(r, x) for r, x in stippels if x not in regels[r]}
        for regel in regels:  # nooit links van de rand (een te lang getal valt daar weg)
            for x in [x for x in regel if x < 0]:
                del regel[x]
        getypt = {(r, x) for r, x in getypt if x in regels[r]}
        tekst = ["".join(r.get(x, " ") for x in range(max(r, default=-1) + 1)) for r in regels]
        return {"regels": tekst, "quotient": quotient, "plek": plek, "getypt": getypt, "stippels": stippels}

    # ---- op papier (Moeilijk en Heel moeilijk, #17 S2) -----------------------------------------------------------
    # Het kind schrijft alles zelf. `rijen` = {regel: {index van een cijfer van het deeltal: "cijfer"}}; regel 1, 3, 5…
    # zijn maalregels (het − en de streep komen vanzelf), regel 2, 4, 6… minregels met de neergehaalde cijfers.
    # `qcijfers` = {plaats: "cijfer"} van het quotiënt (van links), `komma` = na welke plaats de komma staat (of None).

    @staticmethod
    def lijn(r):
        """De tekenregel van regel r (0 = het deeltal; tussen een maal- en een minregel staat de streep)."""
        return 3 * ((r + 1) // 2) - 2 * (r % 2) if r else 0

    def max_regels(self):
        """Zoveel regels mag het kind schrijven: de regels van de uitwerking en een blok extra."""
        return sum(st.soort in ("maal", "min") for st in self.stappen) + 2

    @staticmethod
    def quotient_tekst(qcijfers, komma):
        """Het quotiënt zoals het kind het schreef ("" = leeg, None = er staat een gat in)."""
        if not qcijfers:
            return ""
        n = max(qcijfers) + 1
        if any(i not in qcijfers for i in range(n)):
            return None
        return "".join(qcijfers[i] + ("," if komma == i and i < n - 1 else "") for i in range(n))

    def neergehaald(self, rijen, r):
        """De indexen van de neergehaalde cijfers in minregel r: rechts van de maalregel erboven."""
        boven = rijen.get(r - 1) or {}
        if r % 2 or not boven:
            return set()
        return {i for i in (rijen.get(r) or {}) if i > max(boven)}

    def papier(self, rijen, qcijfers=None, komma=None, tot=0):
        """Wat er op papier staat: {"regels": tekst links, "quotient": tekst, "stippels": {(tekenregel, kolom)}}.
        `tot` = toon zeker de regels tot daar (de cursor)."""
        k = self.komma_index()
        lijnen = [{self.kolom(i): c for i, c in enumerate(self.cijfers())}]
        if k < len(self.cijfers()):
            lijnen[0][self.kolom(k) - 1] = ","
        laatste = max([r for r, cel in rijen.items() if cel] + [tot, 0])
        for r in range(1, laatste + 1):
            while len(lijnen) <= self.lijn(r):
                lijnen.append({})
            cel = rijen.get(r) or {}
            lijnen[self.lijn(r)].update({self.kolom(i): c for i, c in cel.items() if 0 <= i < len(self.cijfers())})
            if r % 2 and cel:  # een maalregel: het minteken en de streep eronder
                lijnen[self.lijn(r)][self.kolom(min(cel)) - 2] = "−"
                if r < laatste:
                    lijnen.append({})
                    lijnen[self.lijn(r) + 1].update({x: "─" for x in range(self.kolom(min(cel)), self.kolom(max(cel)) + 1)})
        stippels = set()
        for r in range(2, laatste + 1, 2):
            for i in self.neergehaald(rijen, r):
                stippels.update((rr, self.kolom(i)) for rr in range(1, self.lijn(r)))
        stippels = {(rr, x) for rr, x in stippels if x not in lijnen[rr]}
        tekst = ["".join(r.get(x, " ") for x in range(max(r, default=-1) + 1)) for r in lijnen]
        q = self.quotient_tekst(qcijfers or {}, komma)
        return {"regels": tekst, "quotient": q or "", "stippels": stippels}

    def controles(self):
        """Wat er op papier moet staan, in de volgorde waarin je het schrijft: dicts met "soort" (q, maal, min, neer),
        "rij" (de regel), "blok" en wat ervoor nodig is (waarde, plaats, cur, q, product, index, cijfer)."""
        cijfers = self.cijfers()
        uit, rij, cur, q, wacht = [], 0, None, None, None
        for st in self.stappen:
            if st.soort == "deel":
                if cur is None:
                    cur = int(cijfers[:st.plaats + 1])
                q = st.antwoord
                wacht = {"soort": "q", "plaats": sum(c["soort"] == "q" for c in uit), "waarde": q, "cur": cur,
                         "rij": rij}
                uit.append(wacht)
            elif st.soort == "maal":
                rij += 1 + (rij % 2)  # altijd een maalregel (oneven)
                if wacht:
                    wacht["rij"] = rij
                uit.append({"soort": "maal", "rij": rij, "waarde": st.antwoord, "plaats": st.plaats, "q": q, "cur": cur})
            elif st.soort == "min":
                rij += 1
                uit.append({"soort": "min", "rij": rij, "waarde": st.antwoord, "plaats": st.plaats, "cur": cur,
                            "product": cur - st.antwoord})
            else:
                if rij == 0 or rij % 2:
                    rij += 2 - rij % 2
                uit.append({"soort": "neer", "rij": rij, "index": st.plaats, "cijfer": cijfers[st.plaats]})
                cur = st.antwoord
            wacht = wacht if st.soort == "deel" else None
        for c in uit:
            c["rij"] = max(c["rij"], 1)
            c["blok"] = (c["rij"] + 1) // 2
        return uit

    def nakijken_papier(self, rijen, qcijfers, komma):
        """Kijkt het papier na: {"uitkomst": quotiënt als tekst (of None), "rest": de onderste minregel als getal (of
        None), "regels": of er tussenregels staan, "fout": de eerste foute controle (met "stand" fout of leeg en
        eventueel "stippel": de index van een verkeerd neergehaald cijfer) of None, "te_vroeg": de tussenregels
        kloppen maar stoppen te vroeg}. Juist of fout beslist het onderwerp (het quotiënt en de rest)."""
        rijen = {r: cel for r, cel in rijen.items() if cel}
        q = [qcijfers[i] for i in sorted(qcijfers)]
        controles = self.controles()
        nul = 0  # een 0 vooraan in het quotiënt telt niet
        if controles and controles[0]["soort"] == "q" and controles[0]["waarde"]:
            while len(q) > 1 and q[0] == "0":
                q.pop(0)
                nul += 1
        standen = []
        neer_bij = {}
        for c in controles:
            if c["soort"] == "neer":
                neer_bij.setdefault(c["rij"], set()).add(c["index"])
        for c in controles:
            cel = rijen.get(c["rij"], {})
            stand, stippel = "leeg", None
            if c["soort"] == "q":
                if c["plaats"] < len(q):
                    stand = "goed" if q[c["plaats"]] == str(c["waarde"]) else "fout"
            elif c["soort"] in ("maal", "min"):
                links = {i: d for i, d in cel.items() if i <= c["plaats"]}
                rechts = set(cel) - set(links) - (neer_bij.get(c["rij"], set()) if c["soort"] == "min" else set())
                if c["soort"] == "min" and not links and cel and c["waarde"] == 0:
                    stand = "goed"  # 42 − 42: de 0 hoef je niet te schrijven
                elif links or (c["soort"] == "maal" and cel):
                    waarde = sum(int(d) * 10 ** (c["plaats"] - i) for i, d in links.items())
                    stand = "goed" if waarde == c["waarde"] and not (c["soort"] == "maal" and rechts) else "fout"
            else:
                if c["index"] in cel:
                    stand = "goed" if cel[c["index"]] == c["cijfer"] else "fout"
                    stippel = c["index"] if stand == "fout" else None
                else:
                    vreemd = sorted(i for i in self.neergehaald(rijen, c["rij"]) if i not in neer_bij.get(c["rij"], ()))
                    if vreemd:  # in de verkeerde kolom neergehaald
                        stand, stippel = "fout", vreemd[0]
            standen.append((c, stand, stippel))
        grens = max([j for j, (c, stand, _) in enumerate(standen) if stand != "leeg" and c["soort"] != "q"], default=-1)
        fout = None
        na = [(c, stand, stippel) for c, stand, stippel in standen[grens + 1:] if c["soort"] == "q" and stand == "fout"]
        for c, stand, stippel in standen[:grens + 1] + na[:1]:  # na de laatste regel: nog een fout cijfer in het quotiënt
            if stand != "goed":
                fout = dict(c, stand=stand, stippel=stippel)
                if c["soort"] == "q":
                    fout["vak"] = sorted(qcijfers)[c["plaats"] + nul] if c["plaats"] + nul < len(qcijfers) else None
                    if c["plaats"] < len(q):
                        fout["gegeven"] = int(q[c["plaats"]])
                break
        laatste_min = max([c["rij"] for c in controles if c["soort"] == "min"], default=None)
        rest = None
        if laatste_min in rijen:
            rest = int("".join(rijen[laatste_min][i] for i in sorted(rijen[laatste_min])))
        return {"uitkomst": self.quotient_tekst(qcijfers, komma), "rest": rest, "regels": bool(rijen), "fout": fout,
                "te_vroeg": fout is None and grens < len(standen) - 1 and bool(rijen),
                "laatste": max(rijen, default=0)}


@dataclass
class Breukbalk:
    """Een blok verdeeld in `noemer` gelijke stukken; `gearceerd` = de nummers van de gearceerde stukken."""
    noemer: int
    gearceerd: set = field(default_factory=set)
    label: str = ""

    @classmethod
    def van(cls, teller, noemer, label=""):
        return cls(noemer, set(range(teller)), label)

    @property
    def teller(self):
        return len(self.gearceerd)

    def vereenvoudig(self):
        """Voeg telkens f stukken samen (f = kleinste deler van teller en noemer). None als het niet kan."""
        g = math.gcd(self.teller, self.noemer)
        if g <= 1:
            return None
        f = next(d for d in range(2, g + 1) if g % d == 0)
        return Breukbalk(self.noemer // f, set(range(self.teller // f)), self.label)


@dataclass
class Breukbalken:
    """Balken onder elkaar, even breed (vergelijken, gelijknamig maken). dicht = zonder witte rij ertussen, zoals een
    breukenmuur (1.20)."""
    balken: list
    dicht: bool = False


@dataclass
class Snijbalken:
    """Balken waarvan het kind elk stuk in kleinere stukken snijdt (Breuken zien, 1.20). los = de nummers van de balken
    die gesneden mogen worden; op = + of − tussen twee balken; uitkomst = de balk die na het nakijken verschijnt."""
    balken: list
    los: list
    op: str = ""
    uitkomst: object = None


@dataclass
class Groepjes:
    """Een breuk van een getal: `totaal` bolletjes in `groepen` groepjes; de eerste `gekleurd` groepjes gekleurd."""
    totaal: int
    groepen: int
    gekleurd: int = 0


@dataclass
class Honderdveld:
    """10 × 10 vakjes; `gekleurd` = de nummers 0–99 (rij × 10 + kolom)."""
    gekleurd: set = field(default_factory=set)


@dataclass
class Procentstrook:
    """Een strook met 0 % … 100 % bovenaan en 0 … totaal onderaan; `procent` wordt aangeduid."""
    totaal: Decimal
    procent: Decimal
    eenheid: str = ""
    toon_deel: bool = False  # na het nakijken: ook het deel onder de pijl


@dataclass
class Figuur:
    """Een figuur op een rooster van vakjes van 1 cm². `vakjes` = {(rij, kolom)} helemaal gekleurd,
    `halve` = {(rij, kolom)} half gekleurd (de schuine kant van een driehoek, linksonder gekleurd)."""
    rijen: int
    kolommen: int
    vakjes: set = field(default_factory=set)
    halve: set = field(default_factory=set)
    rand: bool = False  # de omtrek aanduiden (na het nakijken)

    def oppervlakte(self):
        return Decimal(len(self.vakjes)) + Decimal(len(self.halve)) / 2

    def omtrek(self):
        """Het aantal randjes van 1 cm tussen een gekleurd en een wit vakje (alleen voor figuren zonder halve)."""
        return sum((r + dr, k + dk) not in self.vakjes for r, k in self.vakjes
                   for dr, dk in ((0, 1), (0, -1), (1, 0), (-1, 0)))

    def binnenranden(self):
        """De randjes tussen twee gekleurde vakjes (die tellen niet mee bij de omtrek)."""
        return (4 * len(self.vakjes) - self.omtrek()) // 2


KOLOMLETTERS = "ABCDEFGHIJ"


@dataclass
class Kaart:
    """Een schatkaart: een rooster met kolommen A, B, C … en rijen 1, 2, 3 … (rij 1 onderaan), of een
    assenstelsel van −n tot n (`assen`). `punten` = {(x, y): teken of (teken, rol)}; x en y zijn kolom- en
    rijnummers (vanaf 1) of coördinaten."""
    kolommen: int = 10
    rijen: int = 10
    assen: int = 0
    punten: dict = field(default_factory=dict)

    def xs(self):
        return list(range(-self.assen, self.assen + 1)) if self.assen else list(range(1, self.kolommen + 1))

    def ys(self):
        return list(range(-self.assen, self.assen + 1)) if self.assen else list(range(1, self.rijen + 1))

    def naam(self, x, y):
        """C4 op een schatkaart, (3, −2) in een assenstelsel."""
        if self.assen:
            return f"({fmt_geheel(x)}, {fmt_geheel(y)})"
        return f"{KOLOMLETTERS[x - 1]}{y}"


def fmt_geheel(n):
    return f"−{-n}" if n < 0 else str(n)


@dataclass
class Hoek:
    """Een hoek van `graden` (0–180): het ene been naar rechts, het andere draait tegen de klok in."""
    graden: int


# ---- vraagstukken ---------------------------------------------------------------------------------------

@dataclass
class Stuk:
    """Een stukje van een zin in een vraagstuk: tekst, een aanduidbaar gegeven of een sleutelwoord."""
    tekst: str
    gegeven: str | None = None   # id van het gegeven (een getal dat het kind kan aanduiden)
    sleutel: bool = False        # een sleutelwoord ('per', 'samen', 'terug' …): oplichten bij tip 1


@dataclass
class Gegeven:
    id: str
    waarde: Decimal
    tekst: str                   # zoals in het verhaal: '€ 3,20', '750 g', '3/4'
    naam: str                    # waar het voor staat: 'de prijs van 1 kg kersen'
    eenheid: str = ""
    nodig: bool = True


@dataclass
class Rekenstap:
    """Eén stap van de oplossing. De operanden zijn ids van gegevens of eerdere stappen, of vaste getallen."""
    op: str                      # + − × : en 'omzet', 'pct' (a % van b), 'boven' (delen, naar boven), 'heel', 'rest'
    operanden: list
    id: str
    uitkomst: Decimal
    naam: str                    # wat je ermee vindt: 'de prijs van de kersen'
    hint: str                    # tip zonder getallen: 'je weet wat 1 kg kost en hoeveel kg … → ×'
    waarom: str                  # na het nakijken, met getallen
    reken: str = ""              # zo schrijf je de stap: '0,75 × 3,20 = 2,40'
    eenheid: str = ""


@dataclass
class Oplossing:
    """Hoe een oefening opgelost kan worden, in klad-regels: de stappen (Rekenstap, met `reken` = de regel zoals het
    kind ze typt) en de bekende foute paden (code, tekst, uitkomst, waarden, handtekeningen). Zie kern/klad.py."""
    stappen: list
    paden: list = field(default_factory=list)


@dataclass
class Verhaal:
    """Een vraagstuk als data: zinnen (lijsten van Stukken; de laatste is de vraag), gegevens en de oplossing."""
    zinnen: list
    gegevens: dict
    stappen: list
    gevraagd: str
    opties: list                 # wat er gevraagd kan worden (3 keuzes, de juiste zit erbij)
    antwoordzin: tuple           # (voor, na) rond het invulvak
    eenheid: str = ""            # van het antwoord ('€', 'm', 'broodjes' …)
    controle: tuple | None = None  # (laagste, hoogste, uitleg): een antwoord daarbuiten kan niet kloppen
    paden: list = field(default_factory=list)  # foute paden: [(code, tekst, waarde, {stap-id: waarde})]
    soort: str = "getal"         # het antwoord: een getal, een tijdstip ('klok', in minuten) of een tijdsduur ('duur')
    tekening: str = ""           # wat je kunt tekenen (de heuristiek als tip, 0.53; uit zinnen.json "tekening")


@dataclass
class Speur:
    """De Speurneus: het klad van een ander kind bij een vraagstuk, met één fout (of geen)."""
    verhaal: Verhaal
    wie: str                     # wie het oploste
    regels: list                 # het klad, regel per regel; de laatste is de antwoordzin
    fout: int                    # het nummer van de foute regel (vanaf 1), 0 = alles juist
    redenen: list                # 3 mogelijke redenen
    reden: int                   # welke reden juist is (−1 als alles juist is)
    uitleg: str                  # wat er mis is (na het nakijken)


@dataclass
class Keuze:
    """Een vraag bij een vraagstuk met 2 of 3 keuzes (schatten, kan dat kloppen?)."""
    verhaal: Verhaal
    vraag: str
    opties: list
    juist: int
    uitleg: list


@dataclass
class Meerkeuze:
    """Een gewone meerkeuzevraag bij elk onderwerp (bouwsteen B1, 0.46): 2 tot 4 opties (a, b, c, d), juist = de index
    van de juiste. De vraag heeft invoer "meerkeuze"; maak ze met meerkeuze() hieronder."""
    opties: list
    juist: int
    boven: list = field(default_factory=list)  # vaste regels boven de opties, bv. een uitgewerkte som (Foutenjager)
    stippen: list = field(default_factory=list)  # (rij, kolom) van elke stip in een stippenveld boven de opties (0.53)
    verdwijn_na: int = 0  # na zoveel seconden verdwijnen de stippen (aantal schatten, 0.53); 0 = ze blijven
    ook: tuple = ()  # opties die ook juist zijn (1.2.1, kern/kaartjes.py)
    balken: object = None  # Breukbalken boven de opties (Breuken zien, 1.20)
    balken_na: object = None  # andere balken na het nakijken (met wat even lang is); None = dezelfde


LETTERS = "abcd"


def meerkeuze(opties, juist, rng=None, boven=(), stippen=(), verdwijn_na=0, ook=()):
    """De velden voor een Vraag met invoer "meerkeuze": {model, antwoord, verwacht_tekst}. juist = de juiste optie
    (tekst); met rng komen de opties door elkaar. Het antwoord is de tekst van de juiste optie. boven = regels die
    boven de opties staan (letter voor letter, niet afgebroken); stippen = een stippenveld boven de opties, dat na
    verdwijn_na seconden verdwijnt (aantal schatten); ook = opties die ook juist zijn."""
    opties = list(opties)
    if rng is not None:
        rng.shuffle(opties)
    for plaats, letter in enumerate(LETTERS[:len(opties)]):   # een optie van één letter staat bij haar letter: wie "a" typt voor het
        for optie in (letter, letter.upper()):                 # Franse woord a, of "D" voor ploeg D, kiest dan nooit iets anders
            if optie in opties:
                i = opties.index(optie)
                opties[i], opties[plaats] = opties[plaats], opties[i]
    j = opties.index(juist)
    return {"model": Meerkeuze(opties, j, list(boven), list(stippen), verdwijn_na, tuple(ook)),
            "antwoord": juist, "verwacht_tekst": " of ".join(f"{LETTERS[opties.index(o)]}) {o}" for o in (juist, *ook))}


def juiste_opties(model):
    """Elke juiste optie van een meerkeuze (tekst): de eerste is het antwoord, daarna wat ook juist is (`ook`)."""
    return [model.opties[model.juist], *getattr(model, "ook", ())]


@dataclass
class Leestekst:
    """Een leestekst met een vraag (bouwsteen TB5, T8; kern/taal/lezen.py). alineas = [(lijst?, [zin, ...])]: een
    gewone alinea (de zinnen lopen door) of een lijst (een tabel of opsomming: elke regel apart). De zinnen zijn
    genummerd vanaf 0 over de hele tekst. opties en juist = een meerkeuzevraag (leeg bij 'waar staat het?');
    licht = de zinnen die oplichten bij de vraag; bron = de zinnen waar het antwoord staat; koppen = de zinnen die een
    tussentitel zijn (T9: in de kleur van een kop, direct boven hun alinea)."""
    titel: str
    alineas: list
    opties: list = field(default_factory=list)
    juist: int = -1
    licht: tuple = ()
    bron: tuple = ()
    koppen: tuple = ()


@dataclass
class Ordenlijst:
    """Getallen (als tekst) om in volgorde te zetten (bouwsteen B2, 0.46): de terminal laat ze verschuiven met de
    pijltjes of de muis. items = de beginvolgorde; teken "<" = van klein naar groot, ">" = van groot naar klein.
    De vraag heeft invoer "orden"; het antwoord is orden_tekst() van de juiste volgorde.
    kolom = True: één item per rij (voor langere stukken, zoals de zinsdelen bij Zin bouwen, T7); ↑↓ in plaats van ←→.
    toon_juist = True: na het nakijken staat de kolom in de juiste volgorde (✔ waar het kind het goed had), en de kop
    noemt het antwoord niet (een hele tekst, T10: Tekst ordenen)."""
    items: list
    teken: str = "<"
    kolom: bool = False
    toon_juist: bool = False


def orden_tekst(items, teken="<"):
    """Een volgorde als antwoord en om te tonen: "1 025 < 1 205 < 1 250"."""
    return f" {teken} ".join(items)


@dataclass
class Invultabel:
    """Een tabel om aan te vullen (bouwsteen B4, 0.49), bv. een verhoudingstabel: 2 rijen met elk een kop; een cel
    met None vult het kind in. De vraag heeft invoer "invultabel"; het antwoord is invul_tekst() van de lege cellen
    (rij per rij, van links naar rechts)."""
    koppen: list
    rijen: list

    def lege(self):
        """De lege cellen als [(rij, kolom)], in de volgorde van het antwoord."""
        return [(r, k) for r, rij in enumerate(self.rijen) for k, cel in enumerate(rij) if cel is None]


@dataclass
class Meetschaal:
    """Een verticale schaal om af te lezen (bouwsteen B6, 0.50): een thermometer, een maatbeker of een weegschaal.
    Streepjes van `van` tot `tot` per `stap`, een getal bij elke `label_elke`; `waarde` = wat het toestel aanwijst
    (op een streepje). De terminal tekent ze rechtop: de grootste waarde bovenaan."""
    toestel: str          # "thermometer", "maatbeker" of "weegschaal"
    van: object
    tot: object
    stap: object
    label_elke: object
    waarde: object
    eenheid: str

    def streepjes(self):
        """De waarden van de streepjes, van klein naar groot."""
        uit, w = [], self.van
        while w <= self.tot:
            uit.append(w)
            w += self.stap
        return uit

    def heeft_label(self, w):
        return w % self.label_elke == 0


@dataclass
class Rasterveld:
    """Een rooster van vakjes om te kleuren (bouwsteen B5, 0.51), zoals het honderdveld: `vast` = de gegeven figuur
    (niet aan te klikken), `gekleurd` = wat het kind kleurt. Een spiegelas staat tussen twee kolommen (`as_kolom` =
    de eerste kolom rechts van de as) of tussen twee rijen (`as_rij`); `onder` = een label onder elke kolom. Met invoer "raster" kleurt het kind; het
    antwoord is raster_tekst() van de juiste vakjes. Zonder die invoer is het alleen een beeld."""
    rijen: int
    kolommen: int
    vast: set = field(default_factory=set)
    as_kolom: object = None
    as_rij: object = None
    gekleurd: set = field(default_factory=set)
    onder: list = field(default_factory=list)  # een label (2 tekens) onder elke kolom: een staafdiagram (0.54)


@dataclass
class Plaatje:
    """Een tekening in gewone tekens (een figuur, 2 lijnen, turven), regel per regel."""
    regels: list


@dataclass
class Grondplan:
    """Een grondplan (0.51): per vakje hoeveel blokjes er op elkaar staan (rij per rij, 0 = leeg)."""
    getallen: list

    def blokjes(self):
        return sum(sum(rij) for rij in self.getallen)


@dataclass
class Diagram:
    """Een staafdiagram of een lijndiagram (0.51, Data, kans en logica): een waarde per label (bv. per dag), een
    streepje per `stap` op de as, een getal bij elk `label_elke`-de streepje. soort "staaf" of "lijn"."""
    soort: str
    labels: list
    waarden: list
    stap: int
    label_elke: int = 1
    titel: str = ""

    def top(self):
        """De hoogste waarde op de as (een veelvoud van stap × label_elke)."""
        blok = self.stap * self.label_elke
        return -(-max(self.waarden) // blok) * blok

    def regels(self, met_titel=True):
        """Het diagram als tekst, regel per regel (de terminal kleurt de staven en de punten): de as links met een
        getal bij elk label_elke-de streepje en daar een stippellijn, de labels onderaan."""
        top = self.top()
        breed = len(str(top))
        kolom = max(4, max(len(lab) for lab in self.labels) + 1)
        uit = [self.titel] if met_titel and self.titel else []
        for w in range(top, 0, -self.stap):
            getal = w % (self.stap * self.label_elke) == 0
            regel = f"{w:>{breed}} ┤" if getal else " " * breed + " │"
            for waarde in self.waarden:
                vak = list(("┈" if getal else " ") * kolom)
                if (self.soort == "staaf" and waarde >= w) or (self.soort == "lijn" and waarde == w):
                    vak[kolom // 2 - 1:kolom // 2 + 1] = "██" if self.soort == "staaf" else " ●"
                regel += "".join(vak)
            uit.append(regel)
        uit.append(f"{'0':>{breed}} └" + "─" * (kolom * len(self.labels)))
        uit.append(" " * (breed + 2) + "".join(lab.center(kolom) for lab in self.labels).rstrip())
        return uit


@dataclass
class Tekstje:
    """Een tekstje om van buiten te leren (F8, kern/frans/uit_het_hoofd.py): de titel en per regel stukken
    (tekst, soort), met soort "" (gewoon), "gat" (een woord dat weg is) of "vraag" (het gat dat aan de beurt is)."""
    titel: str
    regels: list


@dataclass
class Tabel:
    """Een tabel om af te lezen (0.51): koppen bovenaan, dan de rijen (tekst of getallen)."""
    koppen: list
    rijen: list


def raster_tekst(vakjes):
    """De vakjes {(rij, kolom)} als antwoord: "0,3 1,3 1,4" (gesorteerd)."""
    return " ".join(f"{r},{k}" for r, k in sorted(vakjes))


def raster_vakjes(tekst):
    """De vakjes {(rij, kolom)} van "0,3 1,3", ook midden in een zin."""
    return {(int(r), int(k)) for r, k in re.findall(r"(\d+),(\d+)", tekst or "")}


def lees_raster(tekst):
    """Leest de vakjes terug als raster_tekst, of None."""
    vakjes = raster_vakjes(tekst)
    return raster_tekst(vakjes) if vakjes else None


def invul_tekst(waarden):
    """De waarden van de lege cellen als antwoord en om te tonen: "6 en 9" (of "6, 9 en 12")."""
    waarden = list(waarden)
    return waarden[0] if len(waarden) == 1 else " en ".join([", ".join(waarden[:-1]), waarden[-1]])


def invul_waarden(tekst):
    """De stukken van "6, 9 en 12" of "6; 9; 12": ["6", "9", "12"]."""
    return [t.strip() for t in re.split(r";| en |, (?=\d)", tekst or "") if t.strip()]


def lees_invul(tekst, aantal=None):
    """Leest "6 en 9" of "6; 9" (zoals de invultabel het geeft): de getallen als invul_tekst, of None."""
    from .getal import fmt, lees_getal
    getallen = [lees_getal(t) for t in invul_waarden(tekst)]
    if not getallen or None in getallen or (aantal is not None and len(getallen) != aantal):
        return None
    return invul_tekst(fmt(g) for g in getallen)


@dataclass
class Wijzerklok:
    """Een wijzerklok die `minuten` (na middernacht) aanwijst. De terminal tekent ze rond, met 2 wijzers."""
    minuten: int
    wijzers: bool = True

    def hoeken(self):
        """(hoek uurwijzer, hoek minutenwijzer) in graden, met de klok mee vanaf 12."""
        u, m = divmod(int(self.minuten) % 720, 60)
        return (u + m / 60) * 30, m * 6
