"""Kijk, Probeer en vervagen bij onderwerpen met een stappenplan (werk/leerstof.md, vorm D): zinnen, woorden en het woordenboek.
Eén zin wordt helemaal uitgewerkt; bij Probeer vult het kind elke stap zelf aan. De bouwstenen staan in kern/kaart_les.py.
Dit bestand kent de onderwerpen niet: zij geven mee wat ze van hun zin weten."""

from ..kaart_les import bouw, keuze, kop, woord
from ..les import Regel
from .zinnen import LT

GEEN = "staat er niet in"
MEESTE_STAPPEN = 4      # meer regels passen niet op het scherm

# ---- Zinsdelen en Woordsoorten ---------------------------------------------------------------------------------------
ZINSDEEL = {"pv": ("persoonsvorm: ", "Zet de zin in een andere tijd. Welk woord verandert?"),
            "o": ("onderwerp: ", "Vraag: wie of wat + de persoonsvorm?"),
            "wwg": ("werkwoordelijk gezegde: ", "Welke werkwoorden staan er in de zin?"),
            "nwg": ("naamwoordelijk gezegde: ", "Wat is of wordt het onderwerp?"),
            "lv": ("lijdend voorwerp: ", "Vraag: wie of wat + de persoonsvorm + het onderwerp?"),
            "mv": ("meewerkend voorwerp: ", "Vraag: aan of voor wie?"),
            "bwb": ("bijwoordelijke bepaling: ", "Waar, wanneer of hoe gebeurt het?")}
ZINSDELEN = dict(
    lessen={"zin": ("De zinsdelen zoeken", "pv, onderwerp …")},
    steun={"zin": "Altijd in dezelfde volgorde: welk woord verandert van tijd? Wie of wat doet het? En dan de rest.",
           "twee": "Zet de zin in een andere tijd. Welke woorden veranderen? Zoek dan bij elk zijn onderwerp."})


def zinsdelen(zin, labels, stukken, tekst_van, uitleg):
    """labels = de zinsdelen die gevraagd worden, stukken = de zin in stukken; tekst_van en uitleg: per label."""
    er_is = [lab for lab in labels if zin.deel(lab) and not (lab == "wwg" and tekst_van(zin, lab) == tekst_van(zin, "pv"))]   # alleen de pv: niets nieuws
    toon = (er_is + [lab for lab in labels if not zin.deel(lab)])[:MEESTE_STAPPEN]
    labels = [lab for lab in labels if lab in toon]
    uit = [Regel(zin.tekst)]
    for lab in labels:
        voor, vraag = ZINSDEEL[lab]
        tekst = tekst_van(zin, lab) if zin.deel(lab) else GEEN
        opties = list(dict.fromkeys([*stukken, *([tekst] if tekst != GEEN else []), *([] if lab in ("pv", "o") else [GEEN])]))
        uit.append(keuze(voor, opties, opties.index(tekst), uitleg(zin, lab), vraag))
    return uit


WOORDSOORTEN = dict(
    lessen={"zin": ("De woordsoorten zoeken", "zn, lidw, bn, ww …")},
    steun={"zin": "Neem één woord tegelijk. Kan er de of het voor? Zegt het hoe iets is? Kan je het vervoegen?"})
MEESTE_SOORTEN = 6


def woordsoorten(zin, gevraagd, volgorde, naam, proef):
    """Van elke soort in de zin één woord, eerst de zn, dan de lidw, de bn, de ww en dan de rest."""
    eerste = {}
    for w in zin.woorden:
        if w.soort != LT and w.soort in gevraagd:
            eerste.setdefault(w.soort, w.tekst)
    kies = [s for s in volgorde if s in eerste]
    kies = (kies[:2] + kies[-2:]) if len(kies) > MEESTE_STAPPEN and len(kies[4:]) > 1 else kies[:MEESTE_STAPPEN]
    lijst = [*kies, *(s for s in volgorde if s in gevraagd and s not in kies)][:MEESTE_SOORTEN]
    opties = [naam[s] for s in volgorde if s in lijst]
    return [Regel(zin.tekst)] + [keuze(f"{eerste[s]}: ", opties, opties.index(naam[s]), proef[s], "Stel jezelf bij elke soort de vraag. Welke past?") for s in kies]


# ---- Soorten zinnen --------------------------------------------------------------------------------------------------
WIL = ("iets vertellen", "iets vragen", "iets uitroepen", "iemand iets laten doen")
WIL_SOORT = ("een mededelende zin", "een vragende zin", "een uitroepende zin", "een gebiedende zin")
PV_AANTAL = ("één", "twee of meer")
NA_GAT = ("een zelfstandig naamwoord zonder de of het", "iets anders")
SOORTEN_ZINNEN = dict(
    lessen={"soort": ("Wat voor zin is het?", "vertellen, vragen …"), "enkel": ("Enkelvoudig of samengesteld", "tel de pv's"),
            "ontkennend": ("Niet of geen", "geen honger"), "gebiedend": ("Een bevel maken", "Loop!")},
    steun={"soort": "Wat wil je met de zin: vertellen, vragen, uitroepen, of iemand iets laten doen?",
           "enkel": "Zet de zin in een andere tijd. Hoeveel woorden veranderen er?",
           "ontkennend": "Welk woord staat er na het gat? Is het een zelfstandig naamwoord zonder de of het?",
           "gebiedend": "Wat zeg je bij ik …? En waar staat het werkwoord in een bevel?"})


def soorten_zinnen(k, soorten):
    if k["soort"] == "soort":
        aantal = 4 if WIL_SOORT[3] in (k["juist"], *k["fout"]) else 3
        nr = WIL_SOORT.index(k["juist"])
        return [keuze("je wil ", WIL[:aantal], nr, "Let op: kijk naar de hele zin, niet alleen naar het leesteken.", "Lees de hele zin. Wat wil je ermee?")]
    if k["soort"] == "enkel":
        nr = int(k["juist"] == "samengesteld")
        return [keuze("persoonsvormen: ", PV_AANTAL, nr, "Zet de zin in een andere tijd en tel de woorden die veranderen.", "Hoeveel woorden veranderen in een andere tijd?")]
    if k["soort"] == "ontkennend":
        nr = int(k["juist"] != "geen")
        return [keuze("na het gat: ", NA_GAT, nr, "Dan past niet." if nr else "Dan past geen.", "Welk woord staat er na het gat?")]
    begin = k["juist"].rstrip("!.").split()[0].lower()
    return [woord("het werkwoord vooraan: ", begin, "Zijn heeft een eigen bevel." if begin == "wees" else "Dat is de ik-vorm, zonder jij.", "Wat zeg je bij ik …?")]


# ---- Zin bouwen ------------------------------------------------------------------------------------------------------
PLAATS = {"pv": ("De persoonsvorm staat op plaats 2.", "Wat komt er op plaats 2?"),
          "mv": ("Aan wie? Dat komt vóór wat.", "Eerst aan wie, dan wat. Welk stuk komt nu?"),
          "lv": ("Wat? Dat komt na aan wie.", "Eerst aan wie, dan wat. Welk stuk komt nu?"),
          "nwg": ("Dat zegt wat het onderwerp is of wordt.", "Wat is of wordt het onderwerp?"),
          "wwg": ("Het tweede werkwoord staat achteraan.", "Wat komt er helemaal achteraan?")}
NA_BEGIN = ("de persoonsvorm", "het onderwerp", "het lijdend voorwerp")
ZIN_BOUWEN = dict(
    lessen={"ordenen": ("De stukken in volgorde", "Tom bakt een taart."), "verplaatsen": ("Een stuk vooraan zetten", "Morgen ga ik …")},
    steun={"ordenen": "Wat komt er op plaats 2? En wat komt er helemaal achteraan?", "verplaatsen": "Wat komt er meteen na het stuk vooraan?"})


def zin_bouwen(v, teken):
    if v.data["soort"] == "ordenen":
        juist = v.antwoord.split(f" {teken} ")
        return [Regel(v.tekst), *bouw(juist, [PLAATS.get(lab, PLAATS["lv"]) for lab in v.data["labels"]], vanaf=1)]
    opties = list(v.model.opties)
    return [Regel(v.tekst), Regel(v.data["zin"], "Zo is de zin nu."),
            keuze(f"na ‘{v.data['deel']}’ komt ", NA_BEGIN, 0, "Die staat altijd op plaats 2.", "Wat staat er altijd op plaats 2?"),
            keuze("", opties, opties.index(v.antwoord), "Het stuk vooraan, dan meteen de persoonsvorm.", "Welke zin past daarbij?")]


# ---- Zinnen verbinden ------------------------------------------------------------------------------------------------
VERBAND = ("iets erbij (opsomming)", "iets anders dan je verwacht", "waarom (reden)", "wat ervan komt (gevolg)", "wanneer (tijd)", "een keuze of voorwaarde", "een voorbeeld of besluit")
_VERBAND = {"en": 0, "bovendien": 0, "maar": 1, "toch": 1, "hoewel": 1, "daarentegen": 1, "want": 2, "omdat": 2, "doordat": 2,
            "dus": 3, "daarom": 3, "daardoor": 3, "zodat": 3, "toen": 4, "als": 4, "terwijl": 4, "voordat": 4, "nadat": 4, "zodra": 4, "daarna": 4,
            "nadien": 4, "tot slot": 4, "of": 5, "tenzij": 5, "bijvoorbeeld": 6, "zoals": 6, "kortom": 6}
HOOFDZIN = ("en", "maar", "want", "of", "dus")
PV_PLAATS = ("de zin blijft gewoon", "de persoonsvorm schuift naar het einde")
VERBINDEN = dict(
    kort=kop("Zinnen verbinden",
             ("VOEGWOORDEN", "Een voegwoord plakt twee zinnen aan elkaar.", "en, maar, want, of, dus: de zin blijft gewoon.",
              "Bij de andere schuift de pv naar het einde.", "Staat zo'n stuk vooraan? Dan komt meteen de pv."),
             ("SIGNAALWOORDEN", "Ze tonen het verband tussen zinnen: opsomming,", "tegenstelling, reden, gevolg, tijd, voorbeeld, besluit.",
              "Reden = waarom het gebeurt.", "Gevolg = wat er daarna van komt.")),
    lessen={"voegwoord": ("Welk voegwoord?", "en, maar, omdat"), "signaal": ("Welk signaalwoord?", "daarna, toch"),
            "plakken": ("Eén zin maken", "… omdat ik ziek ben"), "functie": ("Wat zegt het woord?", "daardoor = een gevolg")},
    steun={"voegwoord": "Hoe horen de twee zinnen samen? En waar staat de persoonsvorm na het gat?", "signaal": "Wat is het verband: een tegenstelling, een gevolg, een tijd …?",
           "plakken": "Waar staat de persoonsvorm na dat voegwoord?", "functie": "Zegt het waarom, wat ervan komt, wanneer, of iets anders?"})


def verbinden(k, soorten):
    if k["soort"] == "plakken":
        nr = int(k["woord"].lower() not in HOOFDZIN)
        return [keuze(f"na {k['woord'].lower()}: ", PV_PLAATS, nr, "Dat is zo na omdat, als, toen, terwijl, zodat en hoewel." if nr else "Dat is zo na en, maar, want, of en dus.",
                      "Welk soort voegwoord is het?")]
    if k["soort"] == "functie":
        return []
    nr = _VERBAND[k["juist"].lower()]
    return [keuze("het verband: ", VERBAND, nr, "Lees de zin nu met een woord dat dat zegt.", "Lees de twee stukken. Hoe horen ze samen?")]


# ---- Woorden maken ---------------------------------------------------------------------------------------------------
STUKJE = {"on": "niet", "her": "opnieuw", "ont": "weg, of het begint", "loos": "zonder", "baar": "het kan", "lijk": "zoals", "end": "het doet dat", "heid": "hoe iets is"}
KAN = ("kan alleen staan", "staat ervoor", "staat erachter")
KAN_DEEL = ("grondwoord", "voorvoegsel", "achtervoegsel")
TUSSEN = ("alleen een meervoud op -en", "er is er maar één van", "je hoort een s", "je hoort geen s")
TUSSEN_WAAROM = ("Dan schrijf je -en-.", "Dan schrijf je alleen -e-.", "Dan schrijf je ze ook.", "Dan schrijf je ze ook niet.")
WOORDEN_MAKEN = dict(
    kort=kop("Woorden maken: samenstellingen en afleidingen",
             ("SAMENSTELLINGEN", "Twee woorden aan elkaar: er valt geen letter weg.", "Het laatste woord zegt wat het is."),
             ("AFLEIDINGEN", "Een grondwoord met een stukje ervoor of erachter.", "Dat stukje kan niet alleen staan.", "Let op de spelling: open of gesloten lettergreep."),
             ("TUSSENLETTERS (6de leerjaar)", "-en-: het eerste deel heeft alleen een meervoud op -en.", "-s-: alleen als je ze hoort.")),
    lessen={"plak": ("Twee woorden plakken", "tuin + huis"), "kern": ("Wat is het?", "een tuinhuis is een huis"), "betekenis": ("Wat betekent het stukje?", "on- = niet"),
            "deel": ("Het grondwoord en de stukjes", "vriend + -schap"), "maak": ("Een stukje erbij", "zon + -ig"), "tussen": ("Een letter ertussen", "pannenkoek")},
    steun={"plak": "Blijft elk woord heel?", "kern": "Welk deel zegt wat het is: het eerste of het laatste?",
           "betekenis": "Welk stukje herken je? Wat betekent dat stukje?", "deel": "Welk deel kan alleen staan? Wat staat ervoor of erachter?",
           "maak": "Zeg het nieuwe woord in lettergrepen. Is de klinker kort of lang?", "tussen": "Heeft het eerste deel alleen een meervoud op -en? Hoor je een s?"})


def _stukje(w):
    """Het stukje van een woord dat het kind kent (onleesbaar: eerst het begin), of None."""
    return next((s for s in STUKJE if (w.startswith(s) if s in ("on", "her", "ont") else w.endswith(s)) and not (s == "on" and w.startswith("ont"))), None)


def woorden_maken(k, soorten):
    s = k["soort"]
    if s == "plak":
        return [keuze("er valt ", ("geen letter weg", "een letter weg"), 0, f"{k['delen'][0]} en {k['delen'][1]} blijven heel.", "Wat gebeurt er met de letters?")]
    if s == "kern":
        return [keuze("wat het is, zegt ", ("het eerste deel", "het laatste deel"), 1, "Het eerste deel zegt wat voor een.", "Een tuinhuis is een huis. Welk deel is dat?")]
    if s == "betekenis":
        stuk = _stukje(k["woord"])
        if not stuk:
            return []
        opties = sorted({STUKJE[stuk], *list(STUKJE.values())[:4]})
        naam = f"{stuk}-" if k["woord"].startswith(stuk) else f"-{stuk}"
        return [keuze(f"{naam} = ", opties, opties.index(STUKJE[stuk]), "Zoek nu het woord dat overblijft.", "Wat betekent dat stukje?")]
    if s == "deel":
        nr = KAN_DEEL.index(k["deel"])
        return [keuze(f"het {k['deel']} ", KAN, nr, "Splits het woord en zoek dat deel.", "Waar staat dat deel in een woord?")]
    if s == "maak":
        voor = k["delen"][0].endswith("-")
        return [keuze("het stukje komt ", ("vooraan", "achteraan"), int(not voor), "Zeg het nieuwe woord nu in lettergrepen.", "Kijk naar het streepje.")]
    code = next(iter(k["fout"].values()))
    nr = {"wv_tussen_n": 0, "wv_tussen_uniek": 1}.get(code, 2 if len(k["juist"]) > len(next(iter(k["fout"]))) else 3)
    return [keuze("het eerste deel: ", TUSSEN, nr, TUSSEN_WAAROM[nr], "Maak het meervoud van het eerste deel, en zeg het hele woord luidop.")]


# ---- Alfabet en woordenboek ------------------------------------------------------------------------------------------
VORM = {"meervoud": 0, "verkleinwoord": 1, "werkwoord": 2, "trap": 3}
VORMEN = ("een meervoud", "een verkleinwoord", "een vorm van een werkwoord", "een vergelijking")
GEWOON = ("In het woordenboek staat het enkelvoud.", "In het woordenboek staat het woord zonder -je.", "In het woordenboek staat het hele werkwoord.", "In het woordenboek staat de gewone vorm.")
WOORDENBOEK = dict(
    lessen={"orden": ("In de volgorde van het alfabet", "aap, arm, auto"), "tussen": ("Tussen welke twee?", "kabouter – kano"), "trefwoord": ("Welk woord zoek je op?", "katten → kat")},
    steun={"orden": "Wat is de eerste letter? Is die gelijk, wat is dan de volgende?", "tussen": "Welke letter is anders dan bij het trefwoord? Komt die ervoor of erna?",
           "trefwoord": "Welke vorm is het? Wat is de gewone vorm?"})


def woordenboek(k, soorten):
    if k["soort"] == "trefwoord":
        nr = VORM[k["regel"]]
        return [keuze(f"{k['woord']} is ", VORMEN, nr, GEWOON[nr], "Welke vorm is dat woord?")]
    if k["soort"] == "orden":
        return bouw(k["juist"], [(w, "Kijk naar de eerste letter. Gelijk? Dan de volgende.") for w in k["waarom"]], tussen=" / ")
    return [keuze(f"{k['woord']} en {k['eerste']} verschillen bij letter ", [str(i) for i in range(1, max(5, k["gelijk"] + 1) + 1)], k["gelijk"], k["waarom"][0],
                  "Leg de 2 woorden onder elkaar. Welke letter is de eerste die anders is?")]


# ---- Hoofdletters en leestekens --------------------------------------------------------------------------------------
HOOFDLETTER = ("een hoofdletter", "een kleine letter")
HL_WAAROM = {"persoon": "De naam van een mens of een dier.", "plaats": "De naam van een plaats.", "aardrijkskunde": "De naam van een straat, een rivier, een zee of een land.",
             "feest": "Een feestdag.", "taal": "Een taal.", "titel": "Een titel.", "afleiding": "Het komt van de naam van een land of een stad.", "gebied": "De naam van een gebied.",
             "geschiedenis": "De naam van een tijd of een gebeurtenis.", "merk": "De naam van een bedrijf, een gebouw of een merk.",
             "dag_maand": "Dagen, maanden en seizoenen blijven klein.", "richting": "Een windrichting blijft klein.", "klein": "Dat is hier geen naam."}
LT_WAT = ("een gewone zin", "een vraag", "een uitroep", "een opsomming", "vlak voor ‘en’ in een opsomming", "een nieuwe zin met zijn eigen persoonsvorm", "iets wat iemand zegt")
LT_REGEL = {"punt": 0, "vraag": 1, "uitroep": 2, "komma_opsomming": 3, "dubbele_punt": 3, "geen_en": 4, "komma_zinnen": 5, "dubbele_punt_zeggen": 6}
LT_HIER = {"komma_opsomming": "Tussen de woorden van een opsomming komt een komma.", "dubbele_punt": "Vóór een opsomming komt een dubbele punt.", "geen_en": "Daar komt geen leesteken.",
           "komma_zinnen": "Tussen de 2 zinnen komt een komma.", "dubbele_punt_zeggen": "Ervoor komt een dubbele punt.", "punt": "Je vertelt iets.", "vraag": "Je vraagt iets.",
           "uitroep": "Je roept iets uit."}
HOOFDLETTERS = dict(
    lessen={"hoofdletters": ("Hoofdletter of niet?", "op vrijdag, naar Antwerpen"), ("punt", "vraag", "uitroep"): ("Punt, vraagteken, uitroepteken", ". ? !"),
            ("komma_opsomming", "geen_en", "komma_zinnen"): ("De komma", "appels, peren en …"), ("dubbele_punt", "dubbele_punt_zeggen"): ("De dubbele punt", "Mama zei: …")},
    steun={"hoofdletters": "Is het het eerste woord, of een naam? Dagen, maanden en seizoenen zijn geen namen.",
           **dict.fromkeys(("punt", "vraag", "uitroep"), "Vertel je iets, vraag je iets, of roep je iets uit?"),
           **dict.fromkeys(LT_HIER.keys() - {"punt", "vraag", "uitroep"}, "Wat komt er na het gat: een opsomming, een nieuwe zin, of iets wat iemand zegt?")})


def hoofdletters(v, w, eerste, uitleg):
    if v.data["vorm"] == "leesteken":
        nr, opties = LT_REGEL[w["regel"]], list(v.model.opties)
        return [Regel(v.tekst), keuze("bij het gat: ", LT_WAT, nr, LT_HIER[w["regel"]], "Lees de hele zin. Wat staat er bij het gat?"),
                keuze("je kiest: ", opties, opties.index(v.antwoord), uitleg, "Welk leesteken past er nu bij?")]
    letters = {**w.get("namen", {}), **w.get("valkuil", {})}
    volgorde = sorted(letters, key=lambda x: w["zin"].find(x))[:MEESTE_STAPPEN - 1]
    uit = [keuze(f"{eerste.lower()}: ", HOOFDLETTER, 0, "Het eerste woord van de zin.", "Waar staat dit woord in de zin?")]
    for x in volgorde:
        nr = int(x not in w.get("namen", {}))
        uit.append(keuze(f"{x.lower()}: ", HOOFDLETTER, nr, HL_WAAROM[letters[x]], "Is dit een naam?"))
    return [Regel(v.tekst), *uit]


# ---- Taaldossier -----------------------------------------------------------------------------------------------------
KLANK = ("de klank blijft dezelfde", "de klank verandert")
TAALDOSSIER = dict(
    lessen={"o": ("Het onderwerp", "wie of wat doet het?"), "pv": ("De persoonsvorm", "welk woord verandert?"), "bn": ("Het bijvoeglijk naamwoord", "een smal gat"),
            "vt": ("Naar de verleden tijd", "fluit → floot")},
    steun={"o": "Vraag: wie of wat + de persoonsvorm? Neem alle woorden die samen horen.", "pv": "Zet de zin in een andere tijd. Welk woord verandert?",
           "bn": "Kijk bij elk naamwoord: staat er een woord bij dat zegt hoe het is?", "vt": "Zeg de zin met gisteren ervoor. Verandert de klank?"})


def taaldossier(v, z):
    soort, pv = v.data["soort"], woord("persoonsvorm: ", z["pv"], "Dat woord verandert in een andere tijd.", "Zet de zin in een andere tijd. Welk woord verandert?")
    uit = [Regel(z["zin"]), pv]
    if soort == "o":
        uit.append(woord(f"wie of wat {z['pv'].lower()}? ", z["o"], "Dat is het hele onderwerp: alle woorden die samen horen.", "Neem alle woorden die samen horen."))
    elif soort == "bn":
        uit = [uit[0]] + [woord("hoe iets of iemand is: ", b, "Dat staat bij een zelfstandig naamwoord.", "Welk woord zegt hoe iets of iemand is?") for b in z["bn"]]
    elif soort == "vt":
        zwak = z["vt"].endswith(("te", "de", "ten", "den")) and z["pv"][:2].lower() == z["vt"][:2].lower()
        uit += [keuze("gisteren: ", KLANK, int(not zwak), "Denk aan 't kofschip." if zwak else "Schrijf wat je hoort.", "Zeg de zin luidop met gisteren ervoor."),
                woord("je schrijft: ", z["vt"], f"Nu: {z['pv']}. Vroeger: {z['vt']}.", "Schrijf nu de verleden tijd.")]
    return uit


# ---- Tekst ordenen en verbeteren: geen regel met stappen, alleen een geheugensteuntje ------------------------
TEKST_ORDENEN = {
    "volgorde": "Waarmee begint het? Welke woorden tonen wat er daarna komt?",
    "bms": "Stelt de zin iets voor, gebeurt er iets, of loopt het af?",
    "kernidee": "Waarover gaat het hele stukje, en niet maar één zin?",
    "verbeteren": "Lees luidop. Kijk naar hoofdletters, leestekens en woorden die terugkomen.",
    "beter": "Zegt deze versie nog hetzelfde? Herhaalt ze niets?",
}
