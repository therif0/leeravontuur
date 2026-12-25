"""Taal › Woordenschat (T5–T6, werk/afgewerkt/taal/betekenisrelaties.md, samenstellingen-afleidingen.md,
figuurlijk-taalgebruik.md en taalgebruik.md). Zonder curses.

Vier onderwerpen uit nagekeken lijsten van kaartjes (kern/kaartjes.py):
- Synoniemen en tegenstellingen (`wb`, inhoud/taal/woordenschat/betekenis.json): synoniem en tegenstelling in een zin,
  de trappen van vergelijking (typen), het overkoepelende woord, welk woord hoort er niet bij, de betekenis uit de zin,
  de nuance. Sinds 1.2.5 ook uit onze thesaurus (thesaurus.json, kern/kaartjesmaker.py): per woord twee vragen;
- Woorden maken (`wv`, woorden_maken.json): plakken (typen), wat is het (het laatste deel), wat betekent het,
  grondwoord/voor-/achtervoegsel, een woord maken (typen), de tussenletters -en- en -s-.
Synoniemen en tegenstellingen worden gekozen, nooit getypt: er zijn bijna altijd meer juiste woorden. De foute keuzes
zijn denkfouten (het omgekeerde, hetzelfde, een andere betekenis van het woord).
- Uitdrukkingen en spreekwoorden (`ud`, uitdrukkingen.json, T6): wat betekent de uitdrukking in de zin, letterlijk of
  figuurlijk, vaste vergelijkingen, welke uitdrukking past, spreekwoorden (betekenis en afmaken); altijd kiezen, de
  letterlijke betekenis is een denkfout;
- Taal en mensen (`tm`, taal_en_mensen.json, T6): formeel en informeel, beleefd, communicatie, soorten taal,
  lichaamstaal, taalfamilie, taal in de wereld. Tussentaal alleen herkennen: nooit het juiste antwoord op "hoe zeg je het".
"""

from functools import lru_cache

from .. import kaartjesmaker as KM
from .. import onthouden_les as OL
from ..kaart_les import met_les
from ..kaartjes import Kaartjes, juiste, laad_lijst, normaal
from ..werkwijze import hoofdletter, met_punt
from . import zinnen_les as ZL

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


THESAURUS = "taal/woordenschat/thesaurus.json"


def _q(woord):
    return f"‘{woord}’"


class SynoniemenTegenstellingen(Kaartjes):
    id = "taal.woordenschat.synoniemen"
    naam = "Synoniemen en tegenstellingen"
    omschrijving = "synoniemen, tegenstellingen, trappen van vergelijking, overkoepelende woorden"
    lijst_pad = "taal/woordenschat/betekenis.json"
    prefix = "wb"
    les = {"synoniem": ("Synoniemen", "blij = vrolijk"), "tegenstelling": ("Tegenstellingen", "warm ↔ koud"),
           "trappen": ("Trappen van vergelijking", "goed, beter, best")}
    les_wat, les_met_regels, les_door_elkaar = "woorden", True, False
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

    @lru_cache(maxsize=None)
    def alle(self):
        return super().alle() + KM.uit_thesaurus(laad_lijst(THESAURUS, "families"))

    def les_regel(self, k):
        if k["soort"] == "trappen":
            voor, _, na = k["reeks"].partition("___")
            goed = juiste(k)
            return OL.typen(voor, goed[0], na, "Van gewoon naar het meest.", "Zeg de 3 trappen hardop.", goed[1:])
        return f"{k['woord']} {'=' if k['soort'] == 'synoniem' else '↔'} ", k["juist"], k["zin"]

    def les_past(self, a, b):
        """Twee woorden met bijna dezelfde betekenis staan nooit samen in een rijtje: dan zijn er 2 juiste keuzes."""
        return a["soort"] == "trappen" or not self._familie(a) & self._familie(b)

    @lru_cache(maxsize=None)
    def _families(self):
        return [{f["woord"], f["zelfde"], f["omgekeerd"]} for f in laad_lijst(THESAURUS, "families")]

    def _familie(self, k):
        eigen = {k["woord"], k["juist"]}
        return eigen.union(*(f for f in self._families() if f & eigen))

    def gewicht(self, k, p):
        """De thesaurus weegt samen even zwaar als de geschreven synoniemen en tegenstellingen, hoeveel woorden er ook
        in staan: zo blijven ook de trappen, het overkoepelende woord en de nuance aan bod komen."""
        w = super().gewicht(k, p)
        return w * self._deel(p["max_leerjaar"]) if "patroon" in k else w

    @lru_cache(maxsize=None)
    def _deel(self, max_leerjaar):
        """Het gewicht van de geschreven synoniemen en tegenstellingen, gedeeld door dat van de thesaurus."""
        p = {"max_leerjaar": max_leerjaar, "soorten": ("synoniem", "tegenstelling")}
        som = {True: 0.0, False: 0.0}
        for k in self.kaartjes(p):
            som["patroon" in k] += super().gewicht(k, p)
        return som[False] / som[True]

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
        return [f"Het juiste antwoord is {met_punt(j)}"]


@met_les(**ZL.WOORDEN_MAKEN, stappen=ZL.woorden_maken, wat="woorden")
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
        return [f"Het juiste antwoord is {met_punt(j)}"]


SYNONIEMEN = SynoniemenTegenstellingen()
WOORDEN_MAKEN = WoordenMaken()


# ---- T6: Uitdrukkingen en spreekwoorden, Taal en mensen -------------------------------------------------------------

DENKFOUTEN_UD = {
    "fg_letterlijk": "een uitdrukking of spreekwoord letterlijk genomen (vlinders in je buik = echte vlinders)",
    "fg_figuurlijk": "een zin die echt gebeurt als figuurlijk gezien",
    "fg_verkeerde_uitdrukking": "een uitdrukking gekozen die iets anders betekent",
}
TEKST_UD = {
    "fg_letterlijk": "Gebeurt dat echt? Wat wil de zin eigenlijk zeggen?",
    "fg_figuurlijk": "Lees de zin nog eens: is dat een beeld, of kan het echt gebeuren?",
    "fg_verkeerde_uitdrukking": "Die uitdrukking bestaat, maar ze betekent iets anders.",
}
DENKFOUTEN_TM = {
    "tg_formeel_informeel": "formeel en informeel verward (hoi aan de burgemeester)",
    "tg_zender_ontvanger": "zender en ontvanger verwisseld",
    "tg_taalsoort": "de soort taal verkeerd herkend (dialect, tussentaal, jongerentaal, vaktaal, standaard)",
    "tg_onvriendelijk": "een onvriendelijke zin of een bevel gekozen waar beleefd vragen past",
}
TEKST_TM = {
    "tg_formeel_informeel": "Wie leest of hoort het? Ken je die persoon goed, of moet je beleefd zijn?",
    "tg_zender_ontvanger": "De zender geeft de boodschap, de ontvanger krijgt ze.",
    "tg_taalsoort": "Kijk naar de woorden: wie zegt zoiets, en waar?",
    "tg_onvriendelijk": "Hoe zou de ander zich voelen als je dat zo doet of zegt?",
}


def _zin(tekst):
    """Een hoofdletter vooraan en een punt achteraan (voor de uitleg)."""
    t = tekst.strip()
    return hoofdletter(t).rstrip(".") + "."


class UitdrukkingenSpreekwoorden(Kaartjes):
    id = "taal.woordenschat.uitdrukkingen"
    naam = "Uitdrukkingen en spreekwoorden"
    omschrijving = "uitdrukkingen, letterlijk of figuurlijk, vergelijkingen, spreekwoorden"
    lijst_pad = "taal/woordenschat/uitdrukkingen.json"
    prefix = "ud"
    les = {"betekenis": ("Uitdrukkingen", "met de deur in huis vallen"), "vergelijking": ("Vergelijkingen", "zo koud als ijs"),
           "spreekwoord": ("Spreekwoorden", "Wie zoet is, krijgt lekkers."), "aanvullen": ("Spreekwoorden aanvullen", "Wie niet waagt, …")}
    les_wat, les_met_regels, les_door_elkaar = "uitdrukkingen", True, False
    denkfouten = DENKFOUTEN_UD
    DENKFOUT_TEKST = TEKST_UD
    TIPS = {
        "betekenis": ["Gebeurt dat echt? Meestal niet: zoek wat de zin eigenlijk wil zeggen.",
                      "Lees de hele zin: wat gebeurt er met de persoon? Welke betekenis past daarbij?"],
        "letterlijk": ["Kan dat echt gebeuren, precies zoals het er staat?",
                       "Ja? Dan is het letterlijk. Is het een beeld? Dan is het figuurlijk."],
        "vergelijking": ["Denk aan het dier of het ding dat bekend is om die eigenschap.",
                         "Zeg de vergelijking hardop: welke klinkt als een vaste uitdrukking?"],
        "kies": ["Wat gebeurt er in het verhaaltje? Zoek de uitdrukking die dat zegt.",
                 "Wat betekent elke uitdrukking? Past dat bij wat er gebeurt?"],
        "spreekwoord": ["Een spreekwoord is een levensles. Wat wil het ons leren?",
                        "Het gaat niet over de dingen in de zin zelf: zoek de les erachter."],
        "aanvullen": ["Zeg het begin hardop: hoe klinkt het spreekwoord verder?",
                      "Kies het einde dat er een levensles van maakt."],
    }
    KOP = {"betekenis": "UITDRUKKINGEN", "kies": "UITDRUKKINGEN", "letterlijk": "LETTERLIJK OF FIGUURLIJK",
           "vergelijking": "VERGELIJKINGEN", "spreekwoord": "SPREEKWOORDEN (5de en 6de leerjaar)",
           "aanvullen": "SPREEKWOORDEN (5de en 6de leerjaar)"}
    SPIEKBRIEF = [
        ("Uitdrukkingen en spreekwoorden", "accent"),
        ("", ""),
        ("LETTERLIJK OF FIGUURLIJK", "accent"),
        ("  Letterlijk = het gebeurt echt, zoals het er staat.", ""),
        ("  Figuurlijk = het is een beeld: de woorden", ""),
        ("  betekenen samen iets anders.", ""),
        ("    Ze kneep de kat in het donker.", "dim"),
        ("    = ze deed stiekem iets wat niet mocht", "dim"),
        ("", ""),
        ("UITDRUKKINGEN", "accent"),
        ("  Een vaste groep woorden met een figuurlijke", ""),
        ("  betekenis. Vraag je af: gebeurt dat echt?", ""),
        ("  Nee? Wat wil de zin dan zeggen?", ""),
        ("  De rest van de zin geeft vaak een hint.", ""),
        ("", ""),
        ("VERGELIJKINGEN", "accent"),
        ("  zo … als …: een vaste vergelijking.", ""),
        ("    zo koud als ijs", "dim"),
        ("", ""),
        ("SPREEKWOORDEN (5de en 6de leerjaar)", "accent"),
        ("  Een vaste zin met een levensles.", ""),
        ("    Wie zoet is, krijgt lekkers.", "dim"),
        ("    = wie braaf is, wordt beloond", "dim"),
    ]

    def les_regel(self, k):
        if k["soort"] == "betekenis":
            return f"{k['uitdrukking']}: ", k["juist"], k["zin"]
        if k["soort"] == "spreekwoord":
            return f"{k['spreekwoord'].rstrip('.')}: ", k["juist"], "Welke les zit erin?"
        if k["soort"] == "vergelijking":
            return f"{k['begin']} ", k["juist"], "Een vaste vergelijking."
        return k["begin"].replace("___", ""), k["juist"], "Hoe klinkt het verder?"

    def tekst(self, k):
        s = k["soort"]
        if s == "betekenis":
            return f"{k['zin']}   Wat betekent {_q(k['deel'])}?"
        if s == "letterlijk":
            return f"{k['zin']}   Is dat letterlijk of figuurlijk bedoeld?"
        if s == "vergelijking":
            return f"Maak de vergelijking af: {k['begin']} ___"
        if s == "kies":
            return k["situatie"]
        if s == "spreekwoord":
            return f"Wat betekent het spreekwoord {_q(k['spreekwoord'].rstrip('.'))}?"
        return f"Maak het spreekwoord af: {k['begin']}"

    def uitleg_auto(self, k):
        s, j = k["soort"], juiste(k)[0]
        if s == "betekenis":
            return [f"{_q(k['uitdrukking'])}: {j}."]
        if s == "vergelijking":
            return [f"{_zin(k['begin'] + ' ' + j)} Dat is een vaste vergelijking."]
        if s == "kies":
            return [_zin(k["situatie"].replace("…", j)), f"{_q(j)}: {k['betekent']}."]
        if s == "spreekwoord":
            return [f"{_q(k['spreekwoord'])}: {j}."]
        if s == "aanvullen":
            heel = _zin(k["begin"].replace("___", j))
            sleutel = normaal(heel.rstrip("."))
            uitleg = [heel]
            for x in self.alle():
                if x["soort"] == "spreekwoord" and normaal(x["spreekwoord"].rstrip(".")) == sleutel:
                    uitleg.append(f"Dat betekent: {x['juist']}.")
            return uitleg
        return [f"Het juiste antwoord is {met_punt(j)}"]


class TaalEnMensen(Kaartjes):
    id = "taal.woordenschat.taal_en_mensen"
    naam = "Taal en mensen"
    omschrijving = "formeel en informeel, beleefd, communicatie, dialect, vaktaal, taal in de wereld"
    lijst_pad = "taal/woordenschat/taal_en_mensen.json"
    prefix = "tm"
    denkfouten = DENKFOUTEN_TM
    DENKFOUT_TEKST = TEKST_TM
    TIPS = {
        "formeel": ["Wie leest of hoort het? Ken je die persoon goed?",
                    "Formeel: u, beleefd en volledig. Informeel: je, jij en losser."],
        "beleefd": ["Maak er een vraag van in plaats van een bevel.",
                    "Woorden als alsjeblieft, sorry en 'zou je … kunnen' maken het beleefd."],
        "communicatie": ["Wie geeft de boodschap (zender)? Wie krijgt ze (ontvanger)? Langs welke weg (kanaal)?",
                         "Het doel: wil het informeren, overtuigen, uitleggen of ontspannen?"],
        "lichaamstaal": ["Doe het gebaar zelf eens: wat bedoel jij ermee?",
                         "Denk aan een moment waarop je dat gebaar ziet."],
        "taalsoort": ["Wie zegt zoiets, en waar? Op tv, op straat, bij de dokter?",
                      "Kijk naar de woorden: van een streek, van jongeren, van een beroep, of voor iedereen?"],
        "taalfamilie": ["Lijken de woorden op het Nederlands? Dan is de taal familie.",
                        "Frans, Spaans en Italiaans zijn zussen: ze komen uit dezelfde oude taal."],
        "taalwereld": ["Denk aan wat je weet over andere landen, hun talen en hun schrift.",
                       "Bij 'eerst' of 'laatst': wat kenden je grootouders al, en wat is nieuw?"],
    }
    KOP = {"formeel": "FORMEEL EN INFORMEEL", "beleefd": "FORMEEL EN INFORMEEL", "communicatie": "COMMUNICATIE",
           "lichaamstaal": "COMMUNICATIE", "taalsoort": "SOORTEN TAAL",
           "taalfamilie": "TAAL IN DE WERELD (5de en 6de leerjaar)",
           "taalwereld": "TAAL IN DE WERELD (5de en 6de leerjaar)"}
    SPIEKBRIEF = [
        ("Taal en mensen", "accent"),
        ("", ""),
        ("FORMEEL EN INFORMEEL", "accent"),
        ("  Formeel: u, beleefd, volledige zinnen.", ""),
        ("    voor wie je niet goed kent", "dim"),
        ("  Informeel: je, jij, losser.", ""),
        ("    voor familie en vrienden", "dim"),
        ("  Beleefd vragen: een vraag, geen bevel,", ""),
        ("  met alsjeblieft of alstublieft.", ""),
        ("", ""),
        ("COMMUNICATIE", "accent"),
        ("  zender → boodschap → kanaal → ontvanger", ""),
        ("    de zender geeft, de ontvanger krijgt", "dim"),
        ("  Het doel: informeren, overtuigen, uitleggen", ""),
        ("  of ontspannen. Het medium: krant, radio, internet.", ""),
        ("  Zonder woorden: lichaamstaal (gebaren, je gezicht).", ""),
        ("", ""),
        ("SOORTEN TAAL", "accent"),
        ("  Standaardnederlands: iedereen begrijpt het", ""),
        ("    (het nieuws, de school).", "dim"),
        ("  Dialect: de taal van een streek.", ""),
        ("  Tussentaal: tussen dialect en standaard (ge, gij).", ""),
        ("  Jongerentaal: eigen woorden van jongeren.", ""),
        ("  Vaktaal: woorden van een beroep.", ""),
        ("", ""),
        ("TAAL IN DE WERELD (5de en 6de leerjaar)", "accent"),
        ("  Germaanse talen: Nederlands, Engels, Duits, Fries.", ""),
        ("  Romaanse talen (uit het Latijn): Frans, Spaans …", ""),
        ("  Andere schriften: Grieks, Arabisch (van rechts", ""),
        ("  naar links), Chinees (tekens).", ""),
        ("  Taal verandert: nieuwe woorden, nieuwe spelling.", ""),
    ]

    def tekst(self, k):
        return k["vraag"]

    def uitleg_auto(self, k):
        return [f"Het juiste antwoord is {met_punt(juiste(k)[0])}"]


UITDRUKKINGEN = UitdrukkingenSpreekwoorden()
TAAL_EN_MENSEN = TaalEnMensen()
