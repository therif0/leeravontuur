"""Wiskunde: de domeinen en onderwerpen in de volgorde van het menu."""

from dataclasses import replace

from ...kern import snelrekenen as SR
from ...kern.wiskunde import breuken as BR
from ...kern.wiskunde import breuken_zien as BZ
from ...kern.wiskunde import cijferen as C
from ...kern.wiskunde import data as DT
from ...kern.wiskunde import eenheden as E
from ...kern.wiskunde.echt import ECHT
from ...kern.wiskunde import getallen as G
from ...kern.wiskunde import grootheden as TG
from ...kern.wiskunde import hoofdrekenen as H
from ...kern.wiskunde import klok as KL
from ...kern.wiskunde import meetkunde as MK
from ...kern.wiskunde import procenten as PR
from ...kern.wiskunde import figuren as FG
from ...kern.wiskunde import spiegelen as SP
from ...kern.wiskunde import verhoudingen as VH
from ...kern.wiskunde import vraagstukken as VS
from . import Domein, Onderwerp, Spiekbrief, Vak, gemengd_onderwerp
from . import modi as M


def oefenaar(id_, label, kern, domein, spiek, snel=None):
    """Een onderwerp van de Oefenaar (reeks en vrij), met eventueel ook snelrekenen (60 s en 20 sommen)."""
    modi = {"reeks": M.oefenaar(kern.id, "reeks", domein), "vrij": M.oefenaar(kern.id, "vrij", domein)}
    opslag = (kern.id,)
    if snel:
        modi |= {"60s": M.snel(snel, "snel60"), "20sommen": M.snel(snel, "snel20")}
        opslag += (SR.vaardigheid(snel),)
    return Onderwerp(f"wiskunde.{id_}", label, modi, Spiekbrief(spiek, M.spiek_oefenaar(kern.id)), opslag,
                     kern.omschrijving, les=M.les(kern))


EENHEDEN_SPIEK = Spiekbrief("Eenheden omzetten", M.spiek_eenheden)
GROEPEN = {E.OMZETTEN.id: "Maten"}  # de zeven maten zijn in de databank één vaardigheid
VANAF = {E.OPPERVLAKTE: "  (4de lj)", E.VOLUME: "  (6de lj)"}


def maat(id_, label, maat_, uitleg):
    modi = {vorm: M.eenheden(maat_, vorm) for vorm in ("reeks", "vrij", "tabel")}
    opslag = (E.OMZETTEN.id, ECHT.id) if maat_ == "alles" else (E.OMZETTEN.id,)  # gemengd: ook Meten in het echt
    return Onderwerp(f"wiskunde.meten.{id_}", label, modi, EENHEDEN_SPIEK, opslag, uitleg)


def eenheid(soort, id_, label):
    return maat(id_, label, soort, "  ".join(E.EENHEDEN[soort]) + VANAF.get(soort, ""))


MATEN_GEMENGD = maat("maten_gemengd", "Maten gemengd", "alles", "alles wat bij je leerjaar hoort")
IN_HET_ECHT = replace(MATEN_GEMENGD, label="Meten in het echt", les=M.les(ECHT), spiek=Spiekbrief("Meten in het echt", M.spiek_oefenaar(ECHT.id)))

GETALLEN = "Getallen"
HOOFDREKENEN = "Hoofdrekenen"
CIJFEREN = "Cijferen"
BREUKEN = "Breuken"
PROCENTEN = "Procenten"
METEN = "Meten"
TIJD_GELD_SNELHEID = "Tijd, geld en snelheid"
MEETKUNDE = "Meetkunde"
DATA = "Data, kans en logica"
VRAAGSTUKKEN = "Vraagstukken"

WISKUNDE = Vak("wiskunde", "Wiskunde", (
    Domein("wiskunde.getallen", GETALLEN, (
        oefenaar("getallen.plaatswaarde", "Plaatswaarde", G.PLAATSWAARDE, GETALLEN, "Getallen"),
        oefenaar("getallen.getallenkennis", "Getallenkennis", G.GETALLENKENNIS, GETALLEN, "Getallen"),
        oefenaar("getallen.getallenlijn", "Getallenlijn", G.GETALLENLIJN, GETALLEN, "Getallen"),
        oefenaar("getallen.afronden", "Afronden", G.AFRONDEN, GETALLEN, "Getallen"),
        oefenaar("getallen.deelbaarheid", "Deelbaarheid", G.DEELBAARHEID, GETALLEN, "Getallen"),
        gemengd_onderwerp("wiskunde.getallen", GETALLEN),
    ), "plaatswaarde, getallenkennis, afronden, deelbaarheid"),
    Domein("wiskunde.hoofdrekenen", HOOFDREKENEN, (
        oefenaar("hoofdrekenen.optellen_aftrekken", "Optellen en aftrekken", H.PLUSMIN, HOOFDREKENEN, "Hoofdrekenen",
                 snel="plusmin"),
        oefenaar("hoofdrekenen.verdubbelen_halveren", "Verdubbelen en halveren", H.DUBBELHELFT, HOOFDREKENEN,
                 "Hoofdrekenen"),
        oefenaar("hoofdrekenen.tafels", "Tafels", H.TAFELS, HOOFDREKENEN, "Hoofdrekenen", snel="tafels"),
        oefenaar("hoofdrekenen.maal_deel_10_100_1000", "× en : met 10, 100, 1000", H.MAALDEEL10, HOOFDREKENEN,
                 "Hoofdrekenen"),
        oefenaar("hoofdrekenen.slim_splitsen", "Slim × en : (splitsen)", H.SPLITSEN, HOOFDREKENEN, "Hoofdrekenen"),
        Onderwerp("wiskunde.hoofdrekenen.gemengd", "Snel gemengd",
                  {"60s": M.snel("gemengd", "snel60"), "20sommen": M.snel("gemengd", "snel20")},
                  None, (SR.vaardigheid("gemengd"),),
                  "snel rekenen: tafels, plus en min, dubbel en helft"),
        gemengd_onderwerp("wiskunde.hoofdrekenen", HOOFDREKENEN, "wiskunde.hoofdrekenen.door_elkaar"),
    ), "plus en min, tafels, × 10, splitsen, snel"),
    Domein("wiskunde.cijferen", CIJFEREN, (
        oefenaar("cijferen.optellen", "Optellen", C.OPTELLEN, CIJFEREN, "Cijferen"),
        oefenaar("cijferen.aftrekken", "Aftrekken", C.AFTREKKEN, CIJFEREN, "Cijferen"),
        oefenaar("cijferen.vermenigvuldigen", "Vermenigvuldigen", C.VERMENIGVULDIGEN, CIJFEREN, "Cijferen"),
        oefenaar("cijferen.staartdeling", "Staartdeling", C.DELEN, CIJFEREN, "Cijferen"),
        gemengd_onderwerp("wiskunde.cijferen", CIJFEREN),
    ), "onder elkaar: + − × en de staartdeling"),
    Domein("wiskunde.breuken", BREUKEN, (
        oefenaar("breuken.herkennen", "Herkennen", BR.HERKENNEN, BREUKEN, "Breuken"),
        oefenaar("breuken.zien", "Breuken zien", BZ.ZIEN, BREUKEN, "Breuken"),
        oefenaar("breuken.vergelijken", "Vergelijken", BR.VERGELIJKEN, BREUKEN, "Breuken"),
        oefenaar("breuken.vereenvoudigen", "Vereenvoudigen", BR.GELIJKWAARDIG, BREUKEN, "Breuken"),
        oefenaar("breuken.breuk_van_getal", "Breuk van een getal", BR.BREUK_VAN, BREUKEN, "Breuken"),
        oefenaar("breuken.optellen_aftrekken", "Optellen en aftrekken", BR.OPTELLEN, BREUKEN, "Breuken"),
        oefenaar("breuken.breuk_kommagetal", "Breuk en kommagetal", BR.KOMMAGETAL, BREUKEN, "Breuken"),
        gemengd_onderwerp("wiskunde.breuken", BREUKEN),
    ), "herkennen, vergelijken, rekenen met breuken"),
    Domein("wiskunde.procenten", PROCENTEN, (
        oefenaar("procenten.honderdveld", "Honderdveld", PR.VELD, PROCENTEN, "Procenten"),
        oefenaar("procenten.procent_breuk_kommagetal", "Procent, breuk en kommagetal", PR.OMZETTEN, PROCENTEN,
                 "Procenten", snel="paraat"),
        oefenaar("procenten.procent_van_getal", "Procent van een getal", PR.PROCENT_VAN, PROCENTEN, "Procenten"),
        oefenaar("procenten.korting_btw", "Korting en btw", PR.KORTING, PROCENTEN, "Procenten"),
        gemengd_onderwerp("wiskunde.procenten", PROCENTEN),
    ), "honderdveld, procent van, korting en btw"),
    Domein("wiskunde.meten", METEN, (
        eenheid(E.LENGTE, "lengte", "Lengte (m)"),
        eenheid(E.MASSA, "massa", "Massa (g)"),
        eenheid(E.INHOUD, "inhoud", "Inhoud (l)"),
        eenheid(E.OPPERVLAKTE, "oppervlakte", "Oppervlakte (m²)"),
        eenheid(E.VOLUME, "volume", "Volume (m³)"),
        MATEN_GEMENGD,
        maat("maten_zelf_kiezen", "Maten zelf kiezen", "zelf", "duid zelf de eenheden aan"),
        oefenaar("meten.oppervlakte_omtrek", "Oppervlakte en omtrek", MK.ROOSTER, METEN, "Oppervlakte en formules"),
        oefenaar("meten.formules", "Formules", MK.FORMULES, METEN, "Oppervlakte en formules"),
        gemengd_onderwerp("wiskunde.meten", METEN),
    ), "lengte, massa, inhoud, oppervlakte, volume", (IN_HET_ECHT,)),
    Domein("wiskunde.tijd_geld_snelheid", TIJD_GELD_SNELHEID, (
        oefenaar("tijd_geld_snelheid.klok", "De klok", KL.KLOK, TIJD_GELD_SNELHEID, "De klok"),
        oefenaar("tijd_geld_snelheid.tijd", "Tijd", TG.TIJD, TIJD_GELD_SNELHEID, "Tijd, geld en snelheid"),
        oefenaar("tijd_geld_snelheid.geld", "Geld", TG.GELD, TIJD_GELD_SNELHEID, "Tijd, geld en snelheid"),
        oefenaar("tijd_geld_snelheid.snelheid", "Snelheid", TG.SNELHEID, TIJD_GELD_SNELHEID,
                 "Tijd, geld en snelheid"),
        gemengd_onderwerp("wiskunde.tijd_geld_snelheid", TIJD_GELD_SNELHEID),
    ), "de klok, uren en minuten, geld, km/u"),
    Domein("wiskunde.meetkunde", MEETKUNDE, (
        oefenaar("meetkunde.schatkaart", "Schatkaart", MK.COORDINATEN, MEETKUNDE, "Meetkunde"),
        oefenaar("meetkunde.hoeken", "Hoeken", MK.HOEKEN, MEETKUNDE, "Meetkunde"),
        oefenaar("meetkunde.schaal", "Schaal", MK.SCHAAL, MEETKUNDE, "Meetkunde"),
        oefenaar("meetkunde.spiegelen", "Spiegelen", SP.SPIEGELEN, MEETKUNDE, "Spiegelen"),
        oefenaar("meetkunde.figuren", "Figuren", FG.FIGUREN, MEETKUNDE, "Figuren"),
        gemengd_onderwerp("wiskunde.meetkunde", MEETKUNDE),
    ), "schatkaart, hoeken, schaal, spiegelen, figuren"),
    Domein("wiskunde.data", DATA, (
        oefenaar("data.grafieken", "Tabellen en grafieken", DT.GRAFIEKEN, DATA, "Tabellen en grafieken"),
        oefenaar("data.kans", "Kans", DT.KANS, DATA, "Kans"),
        oefenaar("data.logica", "Sorteren en logica", DT.LOGICA, DATA, "Sorteren en logica"),
        gemengd_onderwerp("wiskunde.data", DATA),
    ), "grafieken en tabellen, kans, sorteren en redeneren"),
    Domein("wiskunde.vraagstukken", VRAAGSTUKKEN, (
        oefenaar("vraagstukken.oplossen", "Oplossen", VS.VRAAGSTUKKEN, VRAAGSTUKKEN, "Vraagstukken"),
        oefenaar("vraagstukken.speurneus", "Speurneus", VS.SPEURNEUS, VRAAGSTUKKEN, "Vraagstukken"),
        oefenaar("vraagstukken.schatten_controleren", "Schatten en controleren", VS.SCHATTEN, VRAAGSTUKKEN,
                 "Vraagstukken"),
        oefenaar("vraagstukken.verhoudingen", "Verhoudingen", VH.VERHOUDINGEN, VRAAGSTUKKEN, "Verhoudingen"),
        gemengd_onderwerp("wiskunde.vraagstukken", VRAAGSTUKKEN),
    ), "oplossen in 4 stappen, Speurneus, schatten, verhoudingen"),
), "rekenen, meten en meetkunde")
