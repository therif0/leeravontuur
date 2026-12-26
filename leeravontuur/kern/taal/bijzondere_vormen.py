"""Bijzondere vormen (Taal › Werkwoordspelling, 1.16, #157): scheidbare werkwoorden (Papa ruimt de keuken op, opgeruimd,
op te ruimen) en het voltooid deelwoord vóór een naamwoord (de gebakken taart, het verbrande hout). Kaartjes uit
inhoud/taal/werkwoordspelling/bijzondere_vormen.json. Zonder curses.
"""

from ..kaart_les import met_les
from ..kaartjes import Kaartjes, juiste
from . import bijzondere_les as BL
from . import werkwoorden as WW

DENKFOUTEN = {
    "sch_vast": "een scheidbaar werkwoord in de zin aan elkaar geschreven (Papa opruimt)",
    "sch_deel": "het eerste stuk van een scheidbaar werkwoord vergeten (geruimd in plaats van opgeruimd)",
    "sch_los": "het voltooid deelwoord van een scheidbaar werkwoord in twee woorden geschreven (op geruimd)",
    "sch_ge": "ge- op de verkeerde plaats gezet (geopruimd)",
    "sch_te": "te vóór het hele werkwoord gezet (te opruimen)",
    "sch_te_vast": "te aan het werkwoord vastgeschreven (opteruimen)",
    "bv_sterk": "een sterk werkwoord als een zwak geschreven vóór een naamwoord (de gebakte taart)",
    "bv_en": "een extra e na een deelwoord op -en (de gebakkene taart)",
    "bv_dubbel": "een dubbele d of t waar één genoeg is (de verbrandde stoel)",
    "bv_inf": "het hele werkwoord geschreven vóór een naamwoord (het verbranden hout)",
    "bv_kort": "de t of d van het deelwoord vergeten vóór een naamwoord (de verplaatse stoel)",
    "bv_klank": "de lange of korte klank niet juist geschreven toen er een e bij kwam (de verlagde prijs)",
    "bv_vz": "een v of z in het deelwoord geschreven (de gevervde muur)",
    "bv_zonder_e": "een e geschreven waar ze niet hoort (een gekookte ei)",
    **{c: WW.DENKFOUTEN[c] for c in ("ws_t_vergeten", "ws_kofschip", "ws_vd_dt")},
}


@met_les(BL.LESSEN, BL.STEUN, BL.stappen, BL.KORT)
class BijzondereVormen(Kaartjes):
    id = "taal.werkwoordspelling.bijzonder"
    naam = "Bijzondere vormen"
    omschrijving = "ruimt … op, opgeruimd, de gebakken taart"
    lijst_pad = "taal/werkwoordspelling/bijzondere_vormen.json"
    prefix = "bv"
    denkfouten = DENKFOUTEN
    DENKFOUT_TEKST = {
        "sch_vast": "Kijk naar het einde van de zin: vind je het eerste stuk daar al?",
        "sch_deel": "Er ontbreekt een stuk. Kijk nog eens naar het hele werkwoord tussen haakjes.",
        "sch_los": "Bijna! Als voltooid deelwoord is het één woord.",
        "sch_ge": "ge- staat niet vooraan. Waar komt het dan wel?",
        "sch_te": "te staat niet vóór het hele werkwoord. Waar kan het werkwoord open?",
        "sch_te_vast": "te is een woord op zich: laat aan beide kanten een plaats open.",
        "bv_sterk": "Dat werkwoord verandert van klank of eindigt op -en. Zeg eerst: ik heb …",
        "bv_en": "Het deelwoord eindigt al op -en. Moet er dan nog iets bij?",
        "bv_dubbel": "Je schrijft het zo kort als je het hoort: één d of t is hier genoeg.",
        "bv_inf": "Dat is het hele werkwoord. Zeg eerst: het is …",
        "bv_kort": "Zeg eerst het voltooid deelwoord. Welke letter staat er op het einde?",
        "bv_klank": "Luister naar de klank: is hij lang of kort? Hoe schrijf je dat?",
        "bv_vz": "Schrijf eerst het voltooid deelwoord zonder e. Welke letter staat er vóór de d?",
        "bv_zonder_e": "Kijk naar het woordje ervoor en naar het naamwoord: is het de of het?",
        "ws_t_vergeten": "Wie doet het? Moet er nog iets achter de stam?",
        "ws_kofschip": "Denk aan 't kofschip: hoort hier een t of een d?",
        "ws_vd_dt": "t of d? Denk aan 't kofschip, of maak het woord langer.",
    }
    TIPS = {
        "pv": ["Dit werkwoord bestaat uit twee stukken. Het eerste stuk vind je al achteraan in de zin.",
               "Schrijf alleen het andere stuk, in de vorm die bij het onderwerp past."],
        "vt": ["Dit werkwoord bestaat uit twee stukken. Het eerste stuk vind je al achteraan in de zin.",
               "Zet het andere stuk in de verleden tijd: zwak met 't kofschip, of verandert de klank?"],
        "vd": ["Maak eerst het voltooid deelwoord zonder het eerste stuk.",
               "Plak het eerste stuk ervoor: ge- komt in het midden, en het is één woord."],
        "te": ["Dit werkwoord kan open: tussen de twee stukken past te.",
               "Schrijf het in drie woorden."],
        "bijv": ["Zeg eerst het voltooid deelwoord: het is …",
                 "Eindigt het op -en? Dan verandert er niets. Anders: komt er een e bij?"],
    }
    KOP = {"pv": "SCHEIDBARE WERKWOORDEN", "vt": "SCHEIDBARE WERKWOORDEN", "vd": "SCHEIDBARE WERKWOORDEN",
           "te": "SCHEIDBARE WERKWOORDEN", "bijv": "VÓÓR EEN NAAMWOORD"}
    SPIEKBRIEF = [
        ("Bijzondere vormen van het werkwoord", "accent"),
        ("", ""),
        ("SCHEIDBARE WERKWOORDEN", "accent"),
        ("  Ze bestaan uit twee stukken: in + schenken.", ""),
        ("  In de zin gaan ze open, het eerste stuk staat", ""),
        ("  achteraan: Ik schenk de melk in.", ""),
        ("  Voltooid deelwoord: één woord, ge- in het midden:", ""),
        ("    Ik heb de melk ingeschonken.", "dim"),
        ("  Met te: drie woorden:", ""),
        ("    om de melk in te schenken", "dim"),
        ("", ""),
        ("VÓÓR EEN NAAMWOORD", "accent"),
        ("  Zeg eerst het voltooid deelwoord.", ""),
        ("  Op -en: er verandert niets.", ""),
        ("    geschonken → de geschonken melk", "dim"),
        ("  Op -d of -t: er komt een e bij.", ""),
        ("    gemaaid → het gemaaide gras", "dim"),
        ("    gemist → de gemiste bus", "dim"),
        ("  Schrijf het zo kort als het kan: één d of t.", ""),
        ("    besteed → het bestede geld", "dim"),
        ("  Na een, bij een het-woord: geen e.", ""),
        ("    een gemaaid veld (het veld)", "dim"),
    ]

    def tekst(self, k):
        return f"{k['zin']} ({k['ww']})"

    def uitleg_auto(self, k):
        j, soort = juiste(k)[0], k["soort"]
        vol = k["zin"].replace(WW.GAT, j)
        if soort in ("pv", "vt"):
            return [f"{vol}", f"Het werkwoord {k['ww']} gaat open: het eerste stuk staat achteraan."]
        if soort == "vd":
            return [f"{vol}", "Het is één woord, met ge- in het midden."]
        if soort == "te":
            return [f"{vol}", "te staat tussen de twee stukken: drie woorden."]
        if j.endswith("en"):
            return [f"{vol}", "Het voltooid deelwoord eindigt op -en: er verandert niets."]
        if j.endswith("e"):
            return [f"{vol}", "Het voltooid deelwoord met een e erbij, zo kort als het kan."]
        return [f"{vol}", "Na een, bij een het-woord: geen e."]


BIJZONDERE_VORMEN = BijzondereVormen()
