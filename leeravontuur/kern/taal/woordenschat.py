"""Taal › Woordenschat (T5, werk/taal/betekenisrelaties.md en samenstellingen-afleidingen.md). Zonder curses.

Twee onderwerpen uit nagekeken lijsten van kaartjes (kern/kaartjes.py):
- Synoniemen en tegenstellingen (`wb`, inhoud/taal/woordenschat/betekenis.json): synoniem en tegenstelling in een zin,
  de trappen van vergelijking (typen), het overkoepelende woord, welk woord hoort er niet bij, de betekenis uit de zin,
  de nuance;
- Woorden maken (`wv`, woorden_maken.json): plakken (typen), wat is het (het laatste deel), wat betekent het,
  grondwoord/voor-/achtervoegsel, een woord maken (typen), de tussenletters -en- en -s-.
Synoniemen en tegenstellingen worden gekozen, nooit getypt: er zijn bijna altijd meer juiste woorden. De foute keuzes
zijn denkfouten (het omgekeerde, hetzelfde, een andere betekenis van het woord).
"""

from ..kaartjes import Kaartjes, juiste, normaal

DENKFOUTEN_WB = {
    "wd_omgekeerd": "bij een synoniem het tegenovergestelde gekozen (blij = verdrietig)",
    "wd_zelfde": "bij een tegenstelling een woord met dezelfde betekenis gekozen (warm ↔ heet)",
    "wd_betekenis_zin": "een andere betekenis van het woord genomen dan die in de zin (een lichte koffer ↔ donker)",
    "wd_trappen_onregelmatig": "een onregelmatige trap van vergelijking regelmatig gemaakt (goed, goeder)",
    "wd_trappen_verkeerd": "de verkeerde trap van vergelijking geschreven (groter i.p.v. grootst)",
    "wd_trappen_spelling": "de trap van vergelijking fout gespeld (grooter, diker)",
}
DENKFOUTEN_WV = {
    "wv_letter_weg": "bij het plakken van een samenstelling een letter weggelaten (handoek)",
    "wv_letter_erbij": "bij het plakken van een samenstelling een letter bijgevoegd (zwemmbad)",
    "wv_los": "een samenstelling in twee woorden of met een streepje geschreven (zwem bad)",
    "wv_kern": "het eerste deel van een samenstelling als kern genomen (een fietsbel is een fiets)",
    "wv_spelling": "de spelling niet aangepast bij een afleiding (hoopeloos, zonig)",
    "wv_grondwoord": "grondwoord en voor- of achtervoegsel verward",
    "wv_tussen_n": "de tussen-n vergeten (pannekoek)",
    "wv_tussen_s": "een tussen-s geschreven die je niet hoort, of een die je hoort vergeten (stadshuis, dorpplein)",
    "wv_tussen_uniek": "een tussen-n geschreven bij iets waarvan er maar één is (zonnenbril)",
}

TEKST_WB = {
    "wd_omgekeerd": "Dat betekent net het omgekeerde. Gevraagd is een woord dat ongeveer hetzelfde betekent.",
    "wd_zelfde": "Dat betekent ongeveer hetzelfde. Gevraagd is het tegenovergestelde.",
    "wd_betekenis_zin": "Een woord kan meer betekenissen hebben. Kijk goed wat het in deze zin betekent.",
    "wd_trappen_onregelmatig": "Dit woord is onregelmatig: de trappen gaan hier niet met -er en -st.",
    "wd_trappen_verkeerd": "Kijk welke trap ontbreekt: de vergrotende trap (-er) of de overtreffende (-st)?",
    "wd_trappen_spelling": "Bijna! Let op de spelling: één of twee klinkers, één of twee medeklinkers?",
}
TEKST_WV = {
    "wv_letter_weg": "Bij het plakken valt geen letter weg: schrijf de twee woorden helemaal.",
    "wv_letter_erbij": "Bij het plakken komt er geen letter bij: schrijf de twee woorden gewoon achter elkaar.",
    "wv_los": "Een samenstelling is één woord: schrijf de delen aan elkaar, zonder spatie of streepje.",
    "wv_kern": "Het laatste deel van een samenstelling zegt wat het is.",
    "wv_spelling": "Bijna! Met een voor- of achtervoegsel erbij verandert de spelling soms (zoals bij het meervoud).",
    "wv_grondwoord": "Het grondwoord is een woord dat alleen kan staan. Een voor- of achtervoegsel kan dat niet.",
    "wv_tussen_n": "Heeft het eerste deel alleen een meervoud op -en? Dan schrijf je -en-.",
    "wv_tussen_s": "Een tussen-s schrijf je alleen als je ze hoort.",
    "wv_tussen_uniek": "Is er maar één van (de zon)? Dan schrijf je geen n.",
}


def _q(woord):
    return f"‘{woord}’"


class SynoniemenTegenstellingen(Kaartjes):
    id = "taal.woordenschat.synoniemen"
    naam = "Synoniemen en tegenstellingen"
    omschrijving = "synoniemen, tegenstellingen, trappen van vergelijking, overkoepelende woorden"
    lijst_pad = "taal/woordenschat/betekenis.json"
    prefix = "wb"
    denkfouten = DENKFOUTEN_WB
    DENKFOUT_TEKST = TEKST_WB
    TIPS = {
        "synoniem": ["Een synoniem betekent ongeveer hetzelfde. Zet elk woord in de zin: past de betekenis nog?",
                     "Let op: het tegenovergestelde is geen synoniem."],
        "tegenstelling": ["Wat betekent het woord in deze zin? Zoek dan het omgekeerde van die betekenis.",
                          "Een woord kan verschillende betekenissen hebben: fijn zand (niet grof), een fijne dag (aangenaam)."],
        "trappen": ["Stellend, vergrotend (+ -er), overtreffend (+ -st). Welke trap ontbreekt?",
                    "Let op de spelling (één of twee letters?) en op de onregelmatige woorden."],
        "overkoepelend": ["Zoek het woord dat al de woorden samenvat: ze zijn allemaal …",
                          "Past het woord bij elk woord van de rij?"],
        "past_niet": ["Wat hebben drie van de woorden samen? Welk woord valt dan uit de rij?",
                      "Bedenk een naam voor de groep van drie. Past het vierde woord in die groep?"],
        "context": ["Lees de hele zin, ook wat ervoor en erna staat: wat zou het woord kunnen betekenen?",
                    "Zet elke keuze in de plaats van het woord: welke zin klopt nog?"],
        "nuance": ["De woorden lijken op elkaar, maar betekenen niet hetzelfde. Welk past bij de hele zin?",
                   "Lees de zin met elke keuze: welke zin klopt echt?"],
    }
    KOP = {"synoniem": "SYNONIEMEN EN TEGENSTELLINGEN", "tegenstelling": "SYNONIEMEN EN TEGENSTELLINGEN",
           "trappen": "TRAPPEN VAN VERGELIJKING", "overkoepelend": "OVERKOEPELEND WOORD",
           "past_niet": "OVERKOEPELEND WOORD", "context": "EEN ONBEKEND WOORD", "nuance": "EEN ONBEKEND WOORD"}
    SPIEKBRIEF = [
        ("Woordenschat: woorden en hun betekenis", "accent"),
        ("", ""),
        ("SYNONIEMEN EN TEGENSTELLINGEN", "accent"),
        ("  Synoniem = ongeveer hetzelfde: stil = rustig.", ""),
        ("  Tegenstelling = het omgekeerde: hoog ↔ laag.", ""),
        ("  Kijk naar de zin: een woord kan verschillende", ""),
        ("  dingen betekenen.", ""),
        ("    fijn zand     ↔ grof zand", "dim"),
        ("    een fijne dag ↔ een vervelende dag", "dim"),
        ("", ""),
        ("TRAPPEN VAN VERGELIJKING", "accent"),
        ("  stellend   vergrotend (-er)   overtreffend (-st)", ""),
        ("  hoog       hoger              hoogst", "dim"),
        ("  plat       platter            platst", "dim"),
        ("  Spelling: zoals bij het meervoud (plat → platter).", ""),
        ("  Sommige woorden zijn onregelmatig (goed, graag …):", ""),
        ("  hun trappen moet je kennen.", ""),
        ("", ""),
        ("OVERKOEPELEND WOORD", "accent"),
        ("  Eén woord voor een hele groep:", ""),
        ("    zus, broer, neef → familie", "dim"),
        ("  Hoort een woord er niet bij? Zoek wat de andere", ""),
        ("  woorden samen hebben.", ""),
        ("", ""),
        ("EEN ONBEKEND WOORD", "accent"),
        ("  Lees de zin ervoor en erna. Splits het woord.", ""),
        ("  Lijkt het op een woord dat je kent?", ""),
        ("  Zet je antwoord in de zin: klopt de zin nog?", ""),
    ]

    def tekst(self, k):
        s = k["soort"]
        if s == "synoniem":
            return f"{k['zin']}   Welk woord betekent hier ongeveer hetzelfde als {_q(k['woord'])}?"
        if s == "tegenstelling":
            return f"{k['zin']}   Wat is hier het tegenovergestelde van {_q(k['woord'])}?"
        if s == "trappen":
            return f"Vul aan: {k['reeks']}"
        if s == "overkoepelend":
            return f"{', '.join(k['woorden'])}: welk woord past bij allemaal?"
        if s == "past_niet":
            return "Welk woord hoort er niet bij?"
        if s == "context":
            return f"{k['zin']}   Wat betekent {_q(k['woord'])} in deze zin?"
        return f"{k['zin']}   Welk woord past het best op ___?"

    def uitleg_auto(self, k):
        s, j = k["soort"], juiste(k)[0]
        if s == "synoniem":
            return [f"{_q(k['woord'])} en {_q(j)} betekenen hier ongeveer hetzelfde."]
        if s == "tegenstelling":
            return [f"{_q(k['woord'])} ↔ {_q(j)}: dat is het tegenovergestelde in deze zin."]
        if s == "trappen":
            return [f"{k['reeks'].replace('___', j)}: stellend, vergrotend, overtreffend."]
        if s == "overkoepelend":
            return [f"{', '.join(k['woorden'])}: dat zijn allemaal {j}."]
        if s == "context":
            return [f"{_q(k['woord'])} betekent hier: {j}."]
        return [f"Het juiste antwoord is {j}."]


class WoordenMaken(Kaartjes):
    id = "taal.woordenschat.woorden_maken"
    naam = "Woorden maken"
    omschrijving = "samenstellingen, afleidingen, grondwoord, voor- en achtervoegsel, tussenletters"
    lijst_pad = "taal/woordenschat/woorden_maken.json"
    prefix = "wv"
    denkfouten = DENKFOUTEN_WV
    DENKFOUT_TEKST = TEKST_WV
    TIPS = {
        "plak": ["Schrijf het eerste woord en plak het tweede er helemaal achter.",
                 "Er valt geen letter weg, ook niet als er twee dezelfde letters naast elkaar komen."],
        "kern": ["Het laatste deel zegt wat het is: een tuinhuis is een huis.",
                 "Het eerste deel zegt wat voor een: een huis in de tuin."],
        "betekenis": ["Splits het woord: zoek het grondwoord en het stukje ervoor of erachter.",
                      "on- = niet · her- = opnieuw · -loos = zonder · -baar = het kan."],
        "deel": ["Het grondwoord kan alleen staan. Een voorvoegsel staat ervoor, een achtervoegsel erachter.",
                 "Voorvoegsels: be-, ge-, her-, ont-, ver-, on- · achtervoegsels: -baar, -loos, -heid, -ig, -te …"],
        "maak": ["Plak het stukje aan het woord. Zeg het nieuwe woord in lettergrepen.",
                 "Let op de spelling, zoals bij het meervoud: één of twee klinkers, één of twee medeklinkers?"],
        "tussen": ["Heeft het eerste deel alleen een meervoud op -en? Dan schrijf je -en- (rozenstruik).",
                   "Een s schrijf je alleen als je ze hoort (stadspark, maar landkaart)."],
    }
    KOP = {"plak": "SAMENSTELLINGEN", "kern": "SAMENSTELLINGEN", "betekenis": "AFLEIDINGEN",
           "deel": "AFLEIDINGEN", "maak": "AFLEIDINGEN", "tussen": "TUSSENLETTERS (6de leerjaar)"}
    SPIEKBRIEF = [
        ("Woorden maken: samenstellingen en afleidingen", "accent"),
        ("", ""),
        ("SAMENSTELLINGEN", "accent"),
        ("  Twee woorden aan elkaar: tuin + huis = tuinhuis.", ""),
        ("  Er valt geen letter weg: kerkklok, lamppaal.", ""),
        ("  Het laatste woord zegt wat het is:", ""),
        ("    een tuinhuis is een huis.", "dim"),
        ("", ""),
        ("AFLEIDINGEN", "accent"),
        ("  Een grondwoord met een stukje ervoor of erachter.", ""),
        ("  Dat stukje kan niet alleen staan.", ""),
        ("  voorvoegsel:   on- (niet), her- (opnieuw), ont-,", ""),
        ("                 be-, ge-, ver-", ""),
        ("  achtervoegsel: -loos (zonder), -baar (het kan),", ""),
        ("                 -heid, -ig, -te, -schap, -er", ""),
        ("    on + veilig = onveilig: niet veilig", "dim"),
        ("  Let op de spelling: slaap → slapeloos,", ""),
        ("    wol → wollig, zwem → zwemmer.", ""),
        ("", ""),
        ("TUSSENLETTERS (6de leerjaar)", "accent"),
        ("  -en-: het eerste deel heeft alleen een meervoud", ""),
        ("        op -en: rozenstruik, kippenhok.", ""),
        ("        Er is maar één zon: zonnebloem.", "dim"),
        ("  -s-:  alleen als je ze hoort: stadspark,", ""),
        ("        zonsopgang. Geen s: landkaart.", ""),
    ]

    def tekst(self, k):
        s = k["soort"]
        if s == "plak":
            return f"Plak aan elkaar: {k['delen'][0]} + {k['delen'][1]} ="
        if s == "kern":
            return f"Een {k['woord']} is een soort …"
        if s == "betekenis":
            return f"Wat betekent {_q(k['woord'])}?"
        if s == "deel":
            return f"Wat is het {k['deel']} van {_q(k['woord'])}?"
        if s == "maak":
            return f"Maak een woord: {k['delen'][0]} + {k['delen'][1]} ="
        return "Welke schrijfwijze is juist?"

    def diagnose_extra(self, k, getal):
        """Bij plakken: een letter te veel of te weinig, of de delen los geschreven."""
        if k["soort"] != "plak" or not getal:
            return None
        a, j = normaal(getal), normaal(juiste(k)[0])
        if a.replace(" ", "").replace("-", "") == j and a != j:
            return "wv_los"
        if len(a) == len(j) + 1 and any(a[:i] + a[i + 1:] == j for i in range(len(a))):
            return "wv_letter_erbij"
        if len(a) + 1 == len(j) and any(j[:i] + j[i + 1:] == a for i in range(len(j))):
            return "wv_letter_weg"
        return None

    def uitleg_auto(self, k):
        s, j = k["soort"], juiste(k)[0]
        if s == "plak":
            a, b = k["delen"]
            extra = ": er valt geen letter weg." if a[-1] == b[0] else "."
            return [f"{a} + {b} = {j}{extra}"]
        if s == "kern":
            return [f"Het laatste deel zegt wat het is: een {k['woord']} is een {j}."]
        if s == "betekenis":
            return [f"{_q(k['woord'])}: {j}."]
        if s == "deel":
            return [f"In {_q(k['woord'])} is {_q(j)} het {k['deel']}."]
        if s == "maak":
            return [f"{k['delen'][0]} + {k['delen'][1]} = {j}."]
        return [f"Het juiste antwoord is {j}."]


SYNONIEMEN = SynoniemenTegenstellingen()
WOORDEN_MAKEN = WoordenMaken()
