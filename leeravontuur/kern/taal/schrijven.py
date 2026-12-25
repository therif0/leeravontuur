"""Nakijkbaar schrijven (Taal T10, 0.64; werk/afgewerkt/taal/zinnen-en-teksten-schrijven.md): twee onderwerpen uit
nagekeken lijsten van kaartjes (kern/kaartjes.py). Het kind schrijft niet vrij: het kiest of ordent, en leert uit de fout.

Zinnen verbinden (Zinsontleding; inhoud/taal/zinsontleding/zinnen_verbinden.json):
- voegwoord: welk voegwoord past in het gat? Er past er altijd maar één: ook de woordvolgorde telt (want ik ben ziek,
             omdat ik ziek ben) (L3+)
- signaal:   welk signaalwoord past vooraan in de tweede zin? (toch, daarom, daarna …) (L4+)
- plakken:   maak één zin met een voegwoord: welke zin is juist? (de pv achteraan na omdat, de inversie) (L5+)
- functie:   wat zegt het signaalwoord: een reden, een gevolg, een tegenstelling …? (L5+)

Tekst ordenen en verbeteren (Begrijpend lezen; inhoud/taal/lezen/tekst_ordenen.json):
- volgorde:   de zinnen van een kort verhaal, recept of uitleg in de juiste volgorde (de ordenlijst in een kolom) (L3+)
- bms:        hoort deze zin in het begin, het midden of het slot? (L3–L4)
- kernidee:   welke zin of titel vat het stukje het best samen? (het stukje staat boven de keuzes) (L4+)
- verbeteren: wat kan er beter in dit stukje? (L4+)
- beter:      welke versie van het stukje is het best? (L5+)
"""

from ..kaart_les import met_les
from ..kaartjes import TEKEN, Kaartjes, juiste
from . import zinnen_les as ZL

# ---- Zinnen verbinden -----------------------------------------------------------------------------------------------

DENKFOUTEN_ZV = {
    "zv_betekenis": "een voegwoord gekozen dat een ander verband geeft (reden, tegenstelling, tijd …)",
    "zv_volgorde": "een voegwoord gekozen dat niet past bij de plaats van de pv (want of omdat)",
    "zv_oorzaak_gevolg": "reden en gevolg verward (omdat of daarom, want of dus)",
    "zv_signaal": "een signaalwoord gekozen dat een ander verband geeft",
    "zv_bijzin_pv": "na omdat, als, terwijl … de pv niet achteraan gezet",
    "zv_hoofdzin_pv": "na want, maar, en, dus de pv naar achteren geschoven",
    "zv_punt": "er geen één zin van gemaakt (een punt in het midden)",
    "zv_inversie": "na een bijzin vooraan niet meteen de pv gezet",
}
TEKST_ZV = {
    "zv_betekenis": "Lees de zin met jouw woord. Klopt het verband: een reden, een tegenstelling, een tijd?",
    "zv_volgorde": "Kijk waar de pv staat na het gat: meteen na het onderwerp, of helemaal achteraan?",
    "zv_oorzaak_gevolg": "Reden of gevolg? De reden zegt waarom; het gevolg zegt wat er daarna van komt.",
    "zv_signaal": "Wat is het verband tussen de twee zinnen: een tegenstelling, een gevolg, een tijd …?",
    "zv_bijzin_pv": "Na omdat, als, terwijl … schuift de pv naar het einde van de zin.",
    "zv_hoofdzin_pv": "Na want, maar, en, dus blijft de zin gewoon: de pv schuift niet.",
    "zv_punt": "Je moest er één zin van maken: geen punt in het midden.",
    "zv_inversie": "Staat de bijzin vooraan? Dan komt daarna meteen de pv.",
}


@met_les(**ZL.VERBINDEN, stappen=ZL.verbinden)
class ZinnenVerbinden(Kaartjes):
    id = "taal.zinsontleding.verbinden"
    naam = "Zinnen verbinden"
    omschrijving = "voegwoorden en signaalwoorden"
    lijst_pad = "taal/zinsontleding/zinnen_verbinden.json"
    prefix = "zv"
    denkfouten = DENKFOUTEN_ZV
    DENKFOUT_TEKST = TEKST_ZV
    TIPS = {
        "voegwoord": ["Lees de zin met elk woord in het gat. Welke klinkt juist en zegt wat er bedoeld is?",
                      "Kijk ook waar de pv staat na het gat: na omdat, als, toen … staat hij achteraan."],
        "signaal": ["Wat is het verband tussen de twee zinnen? Een tegenstelling, een gevolg, een tijd …?",
                    "Lees de twee zinnen met elk woord. Welk woord past bij dat verband?"],
        "plakken": ["Zoek de pv in elke keuze. Waar staat hij na het voegwoord?",
                    "Na omdat, als, terwijl … staat de pv achteraan; na want, maar, en, dus niet."],
        "functie": ["Lees de zinnen zonder het signaalwoord. Wat voegt het woord toe?",
                    "Vraag je af: zegt het waarom, wat ervan komt, wanneer, of dat het anders loopt?"],
    }
    KOP = {"voegwoord": "VOEGWOORDEN", "plakken": "VOEGWOORDEN", "signaal": "SIGNAALWOORDEN",
           "functie": "SIGNAALWOORDEN"}
    SPIEKBRIEF = [
        ("Zinnen verbinden", "accent"),
        ("", ""),
        ("VOEGWOORDEN", "accent"),
        ("  Een voegwoord plakt twee zinnen aan elkaar.", ""),
        ("  en, maar, want, of, dus: de zin blijft gewoon.", ""),
        ("      Het is koud, want het sneeuwt.", "dim"),
        ("  omdat, als, toen, terwijl, zodat, hoewel …:", ""),
        ("  de pv schuift naar het einde.", ""),
        ("      Het is koud, omdat het sneeuwt.", "dim"),
        ("  Staat zo'n stuk vooraan? Dan komt meteen de pv.", ""),
        ("      Omdat het sneeuwt, is het koud.", "dim"),
        ("", ""),
        ("SIGNAALWOORDEN", "accent"),
        ("  Ze tonen het verband tussen zinnen.", ""),
        ("  opsomming:     ook", ""),
        ("  tegenstelling: maar", ""),
        ("  reden:         want", ""),
        ("  gevolg:        dus", ""),
        ("  tijd:          daarna", ""),
        ("  voorbeeld:     bijvoorbeeld", ""),
        ("  besluit:       samengevat", ""),
        ("  Reden = waarom het gebeurt.", ""),
        ("  Gevolg = wat er daarna van komt.", ""),
    ]

    def tekst(self, k):
        s = k["soort"]
        if s == "voegwoord":
            return f"{k['zin']}   Welk woord past in het gat?"
        if s == "signaal":
            return f"{k['zin']}   Welk woord past in het gat?"
        if s == "plakken":
            return f"Maak één zin met ‘{k['woord']}’:   {k['zin']}"
        return f"{k['zin']}   Wat zegt ‘{k['woord']}’?"


ZINNEN_VERBINDEN = ZinnenVerbinden()


# ---- Tekst ordenen en verbeteren -----------------------------------------------------------------------------------

DENKFOUTEN_TO = {
    "to_begin": "de verkeerde zin vooraan gezet",
    "to_slot": "de verkeerde zin achteraan gezet",
    "to_signaal": "de signaalwoorden en verwijswoorden niet gevolgd",
    "to_bms": "begin, midden en slot verward",
    "to_detail": "een detail gekozen als kernidee of titel",
    "to_niet_in_tekst": "een kernidee of titel gekozen dat niet in het stukje staat",
    "to_nieuwe_fout": "een versie gekozen met een nieuwe fout",
    "to_betekenis": "een versie gekozen die iets anders zegt dan het stukje",
    "to_en_toen": "een versie gekozen waarin nog altijd ‘en toen’ staat",
}
TEKST_TO = {
    "to_begin": "Hoe begint de tekst? Welke zin vertelt wie, waar of waarover het gaat?",
    "to_slot": "Welke zin rondt het af? Die komt helemaal achteraan.",
    "to_signaal": "Kijk naar de signaalwoorden en verwijswoorden: eerst, daarna, toen, hij, dat …",
    "to_bms": "Stelt de zin iets voor (begin), gebeurt er iets (midden) of loopt het af (slot)?",
    "to_detail": "Gaat het hele stukje daarover, of maar één zin?",
    "to_niet_in_tekst": "Staat dat echt in het stukje? Kijk wat er staat, niet wat je denkt.",
    "to_nieuwe_fout": "Kijk goed: staat er in die versie geen nieuwe fout?",
    "to_betekenis": "Zegt die versie nog hetzelfde als het stukje?",
    "to_en_toen": "Staat er in die versie nog altijd ‘en toen’?",
}


class TekstOrdenen(Kaartjes):
    id = "taal.lezen.ordenen"
    naam = "Tekst ordenen en verbeteren"
    omschrijving = "zinnen in volgorde, het kernidee, een tekst verbeteren"
    lijst_pad = "taal/lezen/tekst_ordenen.json"
    prefix = "to"
    denkfouten = DENKFOUTEN_TO
    DENKFOUT_TEKST = TEKST_TO
    TIPS = {
        "volgorde": ["Zoek eerst de zin waarmee het begint, dan de zin waarmee het eindigt.",
                     "Signaalwoorden tonen de volgorde: eerst, daarna, toen, tot slot."],
        "bms": ["Stelt de zin iets voor (wie, waar)? Gebeurt er iets? Of loopt het af?",
                "Woorden als er was eens, plots, uiteindelijk helpen je."],
        "kernidee": ["Waarover gaat het hele stukje, niet maar één zin?",
                     "Een goed kernidee is kort en past bij elke zin van het stukje."],
        "verbeteren": ["Lees het stukje hardop. Waar struikel je, of wat hoor je te vaak?",
                       "Kijk naar de hoofdletters, de leestekens, woorden die terugkomen en ‘en toen’."],
        "beter": ["Lees elke versie. Zegt ze nog hetzelfde? Staat er geen nieuwe fout in?",
                  "De beste versie herhaalt niets, gebruikt signaalwoorden en heeft korte zinnen."],
    }
    KOP = {"volgorde": "EEN TEKST", "bms": "EEN TEKST", "kernidee": "HET KERNIDEE", "verbeteren": "HERLEZEN",
           "beter": "HERLEZEN"}
    steun = ZL.TEKST_ORDENEN
    SPIEKBRIEF = [
        ("Tekst ordenen en verbeteren", "accent"),
        ("", ""),
        ("EEN TEKST", "accent"),
        ("  Begin: wie, waar, waarover het gaat.", ""),
        ("  Midden: wat er gebeurt, stap voor stap.", ""),
        ("  Slot: hoe het afloopt, of een besluit.", ""),
        ("  Signaalwoorden tonen de volgorde:", ""),
        ("      eerst, daarna, toen, later, tot slot", "dim"),
        ("", ""),
        ("HET KERNIDEE", "accent"),
        ("  Het kernidee zegt in één zin waarover", ""),
        ("  het hele stukje gaat, niet over één detail.", ""),
        ("", ""),
        ("HERLEZEN", "accent"),
        ("  Lees je tekst nog eens na:", ""),
        ("  - een hoofdletter vooraan en bij namen", ""),
        ("  - een leesteken op het einde", ""),
        ("  - komt een woord te vaak terug?", ""),
        ("    Gebruik hij, zij, het, die, dat.", ""),
        ("  - niet altijd ‘en toen’: maak korte zinnen", ""),
        ("    met eerst, daarna, later.", ""),
    ]

    def tekst(self, k):
        s = k["soort"]
        if s == "volgorde":
            return f"Zet de zinnen in de juiste volgorde: ‘{k['titel']}’."
        if s == "bms":
            return f"{k['zin']}   Waar past deze zin het best in een verhaal?"
        return k["vraag"]

    def diagnose_extra(self, k, getal):
        if k["soort"] != "volgorde" or not getal:
            return None
        gekozen, juist = getal.split(f" {TEKEN} "), juiste(k)
        if sorted(gekozen) != sorted(juist) or gekozen == juist:
            return None
        if gekozen[0] != juist[0]:
            return "to_begin"
        if gekozen[-1] != juist[-1]:
            return "to_slot"
        return "to_signaal"

    def uitleg(self, v):
        k = self.k(v)
        if k["soort"] == "volgorde":
            return ["Zo staan de zinnen in de juiste volgorde.", k["uitleg"]]
        return super().uitleg(v)


TEKST_ORDENEN = TekstOrdenen()
