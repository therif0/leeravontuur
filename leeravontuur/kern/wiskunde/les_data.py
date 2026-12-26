"""Kijk en Probeer bij grafieken, kans, sorteren en meten in het echt (kern/beeld_les.py)."""

from decimal import Decimal as D

from ..beeld_les import beeld_van
from ..getal import fmt
from ..les import met_gat as _r, met_keuze as _k
from ..modellen import Rasterveld
from ..modellen import lees_raster

DEEL_DOOR_2 = "Tel ze op en deel door 2."


def _keuze(voor, v, uitleg):
    """Het antwoord van een meerkeuzevraag."""
    return _k(voor, v.antwoord, "", uitleg, v.model.opties)


# ---- grafieken -------------------------------------------------------------------------------------------------

GRAFIEKEN = dict(
    lessen={"tabel": ("Een tabel lezen", "rij en kolom"), "staaf": ("Een staafdiagram lezen", "hoe hoog?"),
            "lijn": ("Een lijndiagram lezen", "volg het punt"), "maken": ("Zelf staven kleuren", "zoveel vakjes"),
            "mediaan": ("De mediaan", "het middelste getal")},
    steun={"tabel": "Welke rij heb je nodig, en welke kolom? Waar kruisen ze?",
           "staaf": "Hoeveel is één streepje op de as? Kijk dan naar de top van de staaf.",
           "lijn": "Hoeveel is één streepje op de as? Ga van het punt recht naar links, tot aan de as.",
           "maken": "Hoeveel is één vakje waard? Begin onderaan, bij de as.",
           "mediaan": "Staan de getallen van klein naar groot? Welk getal staat dan in het midden?"})


def grafieken(v, _p):
    d, s = v.data, v.data["soort"]
    if s == "mediaan":
        rij = sorted(d["getallen"])
        n, rest = len(rij), ", ".join(map(str, rij[1:]))
        midden = [_r("het middelste getal: _", "Streep links en rechts telkens één getal weg.", rij[n // 2])] if n % 2 else [
            _r(f"in het midden: {rij[n // 2 - 1]} en _", "Er zijn er 2 in het midden. Welk getal komt erna?", rij[n // 2]),
            _r(f"({rij[n // 2 - 1]} + {rij[n // 2]}) : 2 = _", DEEL_DOOR_2, fmt(v.antwoord))]
        return [_r(f"in volgorde: _, {rest}", "Zet ze van klein naar groot. Welk getal komt eerst?", rij[0]), *midden]
    if s == "tabel":
        return _tabel(v)
    if s == "maken":
        stap = d["stap"]
        hoog = [_r(f"{naam}: {w} : {stap} = _" if stap > 1 else f"{naam}: _ vakjes hoog",
                   "Deel het getal door wat één vakje waard is." if stap > 1 else "Eén vakje is 1: zoveel vakjes als het getal.", w // stap)
                for naam, w in zip(d["labels"][:4], d["waarden"])]
        return [*hoog, _k("je kleurt ", "van onder naar boven", "", "Een staaf staat op de as.", ("van boven naar onder", "van onder naar boven"))]
    wat = "de staaf" if s == "staaf" else "het punt"
    waarde = lambda i: _r(f"{d['labels'][i]}: _", f"Zoek {wat}. Ga recht naar links en lees de as af.", d["waarden"][i])  # noqa: E731
    streepje = _r("één streepje op de as = _", "Hoeveel gaat de as omhoog van het ene streepje naar het volgende?", d["stap"])
    i, j, w = d["i"], d["j"], d["waarden"]
    if d["vraag"] == "meeste":
        return [_keuze(f"{wat} met de hoogste top: ", v, "Vergelijk alleen de toppen. Je hoeft niets te rekenen.")]
    if d["vraag"] == "verschil":
        return [streepje, waarde(i), waarde(j), _r(f"{w[i]} − {w[j]} = _", "Hoeveel meer? Dat is het verschil.", w[i] - w[j])]
    if d["vraag"] == "samen":
        return [streepje, _r(" + ".join(map(str, w[:-1])) + " + _", "Lees ze af van links naar rechts. Wat is de laatste?", w[-1]),
                _r("samen: _", "Tel alles op. Zoek eerst getallen die samen een rond getal maken.", sum(w))]
    return [streepje, waarde(i)]


def _tabel(v):
    d = v.data
    klassen, sporten = [rij[0] for rij in d["rijen"]], v.model.koppen[1:]
    r, k = d["r"], d["k"]
    rij = d["rijen"][r]
    welke = _k("de rij van ", rij[0], "", "Over welke klas gaat de vraag?", klassen)
    kolom = _k("de kolom van ", sporten[k], "", "Over welke sport gaat de vraag?", sporten)
    if d["vraag"] == "samen":
        a, b, c = rij[1:]
        return [welke, _r(f"{a} + {b} + _", "Neem alle getallen van die rij. Welk getal staat achteraan?", c),
                _r("samen: _", "Tel de getallen op.", a + b + c)]
    if d["vraag"] == "verschil":
        ander = d["rijen"][d["r2"]]
        return [kolom, _r(f"{rij[0]}: _", "Zoek de rij van die klas. Waar kruist ze de kolom?", rij[k + 1]),
                _r(f"{ander[0]}: _", "Blijf in dezelfde kolom.", ander[k + 1]),
                _r(f"{rij[k + 1]} − {ander[k + 1]} = _", "Hoeveel meer? Dat is het verschil.", rij[k + 1] - ander[k + 1])]
    return [welke, kolom, _r("waar ze kruisen staat _", "Leg je vinger op de rij, en een andere op de kolom.", rij[k + 1])]


def beeld_grafieken(v):
    m = v.model
    klaar = Rasterveld(m.rijen, m.kolommen, gekleurd=set(lees_raster(v.antwoord)), onder=m.onder) if v.data["soort"] == "maken" else None
    return beeld_van(v, klaar)


# ---- kans --------------------------------------------------------------------------------------------------------

KANS = dict(
    lessen={"zeker": ("Zeker, mogelijk of onmogelijk", "een rode knikker"), "vergelijk": ("De grootste kans", "van welke het meest?"),
            "breuk": ("De kans als breuk", "3/5"), "experiment": ("Een experiment", "20 keer trekken")},
    steun={"zeker": "Zit die kleur in de zak? Zitten er nog andere kleuren in?",
           "vergelijk": "Van welke kleur zitten er de meeste in de zak? Is er nog een kleur met evenveel?",
           "breuk": "Boven de streep: wat je wil. Onder de streep: alles samen.",
           "experiment": "Tel de turven. Hoe vaak kwam rood, van elke 5 keer?"})


def kans(v, _p):
    d, s = v.data, v.data["soort"]
    if s == "zeker":
        n = d["zak"].get(d["kleur"], 0)
        return [_r(f"{d['kleur']} knikkers in de zak: _", "Tel alleen die kleur. Staat ze er niet bij? Dan is het 0.", n),
                _r("andere knikkers: _", "Tel al de andere kleuren samen.", sum(d["zak"].values()) - n),
                _keuze(f"een {d['kleur']} knikker is ", v, "Geen enkele? Alleen maar die kleur? Of allebei?")]
    if s == "vergelijk":
        meest = max(d["zak"].values())
        aantal = "één kleur" if list(d["zak"].values()).count(meest) == 1 else "meer dan één kleur"
        return [_r("het grootste aantal: _", "Vergelijk de getallen van de kleuren.", meest),
                _k("zoveel zitten er van ", aantal, "", "Kijk of dat getal nog een keer voorkomt.", ("één kleur", "meer dan één kleur")),
                _keuze("de grootste kans: ", v, "Hoe meer er in de zak zitten, hoe groter de kans.")]
    if s == "breuk":
        dobbel = "zak" not in d
        return [_r("wat je wil: _", "Hoeveel kanten van de dobbelsteen zijn goed?" if dobbel else "Hoeveel knikkers van die kleur zijn er?", d["gunstig"]),
                _r("alles samen: _", "Hoeveel kanten heeft de dobbelsteen?" if dobbel else "Tel alle knikkers, ook die van de gevraagde kleur.", d["alle"]),
                _r("de kans = _", "Wat je wil boven de streep, alles samen eronder.", f"{d['gunstig']}/{d['alle']}")]
    return [_r("rood kwam _ keer", "Tel de turven per 5.", d["rood"]),
            *(_r(f"met {r} rode: _ keer rood", "Dat verwacht je ongeveer. 20 keer trekken is 4 keer 5. Dus ook 4 keer zoveel rode.", 4 * r) for r in d["kandidaten"]),
            _keuze("de zak met ", v, "Welk aantal ligt het dichtst bij de turven van rood?")]


# ---- sorteren en logica -------------------------------------------------------------------------------------------

LOGICA = dict(
    lessen={"venn": ("Het Venndiagram", "in A, in B?"), "buitenbeentje": ("Welk getal hoort er niet bij?", "10, 12, 20, 48"),
            "redeneren": ("Redeneren", "Lies > Tom > Ann")},
    steun={"venn": "Kijk eerst alleen naar A. Past het getal? Kijk dan alleen naar B.",
           "buitenbeentje": "Wat hebben 3 van de 4 getallen samen? Denk aan even, oneven en de tafels.",
           "redeneren": "Zet de namen op een rij. Wie staat vooraan, en wie komt daarachter?"})
TOETS = {"even": "Kijk naar het laatste cijfer: 0, 2, 4, 6 of 8?", "oneven": "Kijk naar het laatste cijfer: 1, 3, 5, 7 of 9?",
         "deelbaar door 3": "Tel de cijfers op. Zit de som in de tafel van 3?", "deelbaar door 5": "Is het laatste cijfer 0 of 5?",
         "een veelvoud van 4": "Kom je erop uit als je telt per 4?", "deelbaar door 10": "Is het laatste cijfer 0?", "groter dan 30": "Is het meer dan 30?"}
JA_NEE = "ja", "nee"
VOORAAN = {"groter": "het grootst", "ouder": "het oudst", "sneller": "het snelst"}


def logica(v, kenmerken):
    """kenmerken = {naam: past dit getal?}"""
    d, s = v.data, v.data["soort"]
    if s == "venn":
        return [*(_k(f"{d['n']} is {k}: ", JA_NEE[not kenmerken[k](d["n"])], "", TOETS[k], JA_NEE) for k in (d["a"], d["b"])),
                _keuze("dus ", v, "Twee keer ja = het midden. Twee keer nee = erbuiten.")]
    if s == "buitenbeentje":
        getallen, groep = [int(g) for g in v.model.opties], d["groep"]
        ander = [k for k in kenmerken if k in TOETS and sum(map(kenmerken[k], getallen)) != 3][:3]
        return [_k("3 getallen zijn ", groep, "", "Probeer ze één voor één. Welk past bij precies 3 getallen?", sorted([groep, *ander])),
                _keuze("niet: ", v, "Kijk elk getal na. " + TOETS[groep])]
    namen, meer, wie = d["namen"], d["meer"], v.tekst.split("Wie is ")[-1].rstrip("?")
    rij = " > ".join(namen[:-1])
    return [_k(f"niemand is {meer} dan ", namen[0], "", f"Wie is er nooit de tweede in een zin met '{meer} dan'?", sorted(namen)),
            _k(f"{rij} > ", namen[-1], "", "Volg de zinnen, van de ene naam naar de volgende. Wie staat achteraan?", sorted(namen)),
            _keuze(f"{wie}: ", v, f"Zoekt de vraag wie vooraan staat of wie achteraan staat? Vooraan is {VOORAAN[meer]}.")]


# ---- meten in het echt ----------------------------------------------------------------------------------------------

ECHT = dict(
    lessen={"aflezen": ("Een toestel aflezen", "1 streepje = 2 °C"), "bruto_netto": ("Bruto, netto en tarra", "540 g − 40 g")},
    steun={"aflezen": "Hoeveel is één streepje waard? Tel dan verder vanaf het dichtste getal.",
           "bruto_netto": "Wat is alles samen, wat zit erin, en wat is de verpakking? Moet het meer of minder worden?",
           "referentie": "Denk aan iets dat je kent: een pak suiker is 1 kg, een deur is ongeveer 2 m.",
           "eenheid_kiezen": "Met welke eenheid krijg je een handig getal: niet te groot en niet te klein?"})
SAMEN = {"bruto": ("bruto = alles samen", "netto + tarra"), "netto": ("netto = de inhoud", "bruto − tarra"),
         "tarra": ("tarra = de verpakking", "bruto − netto")}


def echt(v, _p):
    d = v.data
    if d["soort"] == "aflezen":
        m = v.model
        per = D(m.label_elke) / D(m.stap)
        begin = max((w for w in m.streepjes() if m.heeft_label(w) and w <= v.antwoord), default=None)
        klein = [_r("tussen 2 getallen: _ verschil", "Trek 2 getallen die na elkaar staan van elkaar af.", fmt(m.label_elke)),
                 _r("tussen 2 getallen: _ stapjes", "Ga van het ene getal naar het andere. Hoeveel keer schuif je op?", fmt(per)),
                 _r(f"{fmt(m.label_elke)} : {fmt(per)} = _", "Zoveel is één streepje waard.", fmt(m.stap))] if per > 1 else []
        eind = f"vanaf {fmt(begin)} verder tellen: _" if begin is not None and begin != v.antwoord else "het toestel wijst _ aan"
        return [*klein, _r(eind, "Tel de streepjes tot aan de wijzer.", fmt(v.antwoord))]
    wat, som = SAMEN[d["gevraagd"]]
    a, op, b = som.split()
    x, y = D(d[a]), D(d[b])
    return [_k("je zoekt ", wat, "", "Welk woord staat er in de vraag?", [w for w, _ in SAMEN.values()]),
            _k("dus ", som, "", "Moet het meer worden dan wat je kent, of minder?", [r for _, r in SAMEN.values()]),
            _r(f"{fmt(x)} {op} {fmt(y)} = _", "Reken het uit. Denk aan de eenheid.", fmt(v.antwoord))]
