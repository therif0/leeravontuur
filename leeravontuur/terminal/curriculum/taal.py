"""Taal: de domeinen en onderwerpen in de volgorde van het menu (het plan: docs/taal.md).

Wat nog niet gebouwd is, staat er al als een domein zonder onderwerpen: in het menu in het grijs ("komt binnenkort").
"""

from ...kern.taal import alle_tijden as AT
from ...kern.taal import bijzondere_vormen as BV
from ...kern.taal import lezen as LZ
from ...kern.taal import schrijven as SC
from ...kern.taal import spelling as SP
from ...kern.taal import taaldossier as TD
from ...kern.taal import werkwoorden as WW
from ...kern.taal import woordenboek as WB
from ...kern.taal import woordenschat as WD
from ...kern.taal import woordsoorten as WS
from ...kern.taal import zinnen_bouwen as ZB
from ...kern.taal import zinsontleding as ZO
from . import Domein, Onderwerp, Spiekbrief, Vak, gemengd_onderwerp
from . import modi as M

ZINSONTLEDING = "Zinsontleding"
WERKWOORDSPELLING = "Werkwoordspelling"
WOORDSOORTEN = "Woordsoorten"
SPELLING = "Spelling"
WOORDENSCHAT = "Woordenschat"


def oefenaar(id_, label, kern, domein, spiek):
    """Een onderwerp van de Oefenaar (reeks en vrij oefenen), met zijn spiekbrief (ook in Leerstof)."""
    modi = {"reeks": M.oefenaar(kern.id, "reeks", domein), "vrij": M.oefenaar(kern.id, "vrij", domein)}
    return Onderwerp(f"taal.{id_}", label, modi, Spiekbrief(spiek, M.spiek_oefenaar(kern.id)), (kern.id,),
                     kern.omschrijving, les=M.les(kern))


TAAL = Vak("taal", "Taal", (
    Domein("taal.zinsontleding", ZINSONTLEDING, (
        oefenaar("zinsontleding.zinsdelen", "Zinsdelen", ZO.ZINSONTLEDING, ZINSONTLEDING, "Zinsdelen"),
        oefenaar("zinsontleding.soorten", "Soorten zinnen", ZB.SOORTEN_ZINNEN, ZINSONTLEDING, "Soorten zinnen"),
        oefenaar("zinsontleding.bouwen", "Zin bouwen", ZB.ZIN_BOUWEN, ZINSONTLEDING, "Zin bouwen"),
        oefenaar("zinsontleding.verbinden", "Zinnen verbinden", SC.ZINNEN_VERBINDEN, ZINSONTLEDING, "Zinnen verbinden"),
        Onderwerp("taal.zinsontleding.taaldossier", TD.TAALDOSSIER.naam,
                  {"reeks": M.oefenaar(TD.TAALDOSSIER.id, "reeks", ZINSONTLEDING)},
                  Spiekbrief(TD.TAALDOSSIER.naam, M.spiek_oefenaar(TD.TAALDOSSIER.id)), (TD.TAALDOSSIER.id,),
                  "een verhaal zoals in het taaldossier van school", gemengd=False, les=M.les(TD.TAALDOSSIER)),
        gemengd_onderwerp("taal.zinsontleding", "Zinsontleding"),
    ), "zinsdelen, soorten zinnen, zin bouwen, verbinden"),
    Domein("taal.werkwoordspelling", WERKWOORDSPELLING, (
        oefenaar("werkwoordspelling.tt", "Tegenwoordige tijd", WW.TEGENWOORDIGE_TIJD, WERKWOORDSPELLING,
                 "Tegenwoordige tijd"),
        oefenaar("werkwoordspelling.vt_zwak", "Verleden tijd: zwakke werkwoorden", WW.VERLEDEN_TIJD_ZWAK,
                 WERKWOORDSPELLING, "Verleden tijd ('t kofschip)"),
        oefenaar("werkwoordspelling.vt_sterk", "Verleden tijd: sterke werkwoorden", WW.VERLEDEN_TIJD_STERK,
                 WERKWOORDSPELLING, "Sterke werkwoorden"),
        oefenaar("werkwoordspelling.vd", "Voltooid deelwoord", WW.VOLTOOID_DEELWOORD, WERKWOORDSPELLING,
                 "Voltooid deelwoord"),
        oefenaar("werkwoordspelling.naar_vt", "Zet in de verleden tijd", WW.ZET_IN_DE_VERLEDEN_TIJD,
                 WERKWOORDSPELLING, "Van tegenwoordige naar verleden tijd"),
        oefenaar("werkwoordspelling.alle_tijden", "Alle tijden", AT.ALLE_TIJDEN, WERKWOORDSPELLING, "Alle tijden"),
        oefenaar("werkwoordspelling.bijzonder", "Bijzondere vormen", BV.BIJZONDERE_VORMEN, WERKWOORDSPELLING,
                 "Bijzondere vormen"),
    ), "d, t of dt, verleden tijd, voltooid deelwoord"),
    Domein("taal.woordsoorten", WOORDSOORTEN, (
        oefenaar("woordsoorten.aanduiden", "Woordsoorten aanduiden", WS.WOORDSOORTEN_AANDUIDEN, WOORDSOORTEN,
                 "Woordsoorten"),
    ), "zn, lidw, bn, ww …"),
    Domein("taal.spelling", SPELLING, (
        oefenaar("spelling.meervoud", "Meervoud", SP.MEERVOUD, SPELLING, "Meervoud"),
        oefenaar("spelling.verkleinwoord", "Verkleinwoord", SP.VERKLEINWOORD, SPELLING, "Verkleinwoord"),
        oefenaar("spelling.lettergreep", "Open en gesloten lettergreep", SP.LETTERGREEP, SPELLING,
                 "Open en gesloten lettergreep"),
        oefenaar("spelling.eindletters", "d/t, b/p, ch/g aan het eind", SP.EINDLETTERS, SPELLING,
                 "d/t, b/p, ch/g aan het eind"),
        oefenaar("spelling.ei_au", "ei/ij, au/ou", SP.EI_AU, SPELLING, "ei/ij, au/ou"),
        oefenaar("spelling.doffe_klank", "De doffe klank (-ig, -lijk)", SP.DOFFE_KLANK, SPELLING, "De doffe klank"),
        oefenaar("spelling.hoofdletters", "Hoofdletters en leestekens", SP.HOOFDLETTERS, SPELLING,
                 "Hoofdletters en leestekens"),
        oefenaar("spelling.tekens", "Trema, apostrof, koppelteken", SP.TEKENS, SPELLING, "Trema, apostrof, koppelteken"),
        oefenaar("spelling.leenwoorden", "Leenwoorden", SP.LEENWOORDEN, SPELLING, "Leenwoorden"),
        gemengd_onderwerp("taal.spelling", "Spelling"),
    ), "meervoud, verkleinwoord, ei/ij, au/ou …"),
    Domein("taal.woordenschat", WOORDENSCHAT, (
        oefenaar("woordenschat.synoniemen", "Synoniemen en tegenstellingen", WD.SYNONIEMEN, WOORDENSCHAT,
                 "Synoniemen en tegenstellingen"),
        oefenaar("woordenschat.woorden_maken", "Woorden maken", WD.WOORDEN_MAKEN, WOORDENSCHAT, "Woorden maken"),
        oefenaar("woordenschat.uitdrukkingen", "Uitdrukkingen en spreekwoorden", WD.UITDRUKKINGEN, WOORDENSCHAT,
                 "Uitdrukkingen en spreekwoorden"),
        oefenaar("woordenschat.taal_en_mensen", "Taal en mensen", WD.TAAL_EN_MENSEN, WOORDENSCHAT, "Taal en mensen"),
        oefenaar("woordenschat.woordenboek", "Alfabet en woordenboek", WB.WOORDENBOEK, WOORDENSCHAT,
                 "Alfabet en woordenboek"),
        gemengd_onderwerp("taal.woordenschat", "Woordenschat"),
    ), "synoniemen, uitdrukkingen, woordenboek …"),
    Domein("taal.lezen", "Begrijpend lezen", (
        Onderwerp("taal.lezen.teksten", "Teksten lezen",
                  {"reeks": M.oefenaar(LZ.TEKSTEN_LEZEN.id, "reeks", "Begrijpend lezen")}, Spiekbrief("Begrijpend lezen", M.spiek_oefenaar(LZ.TEKSTEN_LEZEN.id)), (LZ.TEKSTEN_LEZEN.id,),
                  "een tekst lezen, de vragen, waar staat het?", gemengd=False),
        oefenaar("lezen.tekstsoorten", "Tekstsoorten", LZ.TEKSTSOORTEN, "Begrijpend lezen", "Tekstsoorten"),
        oefenaar("lezen.ordenen", "Tekst ordenen en verbeteren", SC.TEKST_ORDENEN, "Begrijpend lezen",
                 "Tekst ordenen en verbeteren"),
        Onderwerp("taal.lezen.schrijven", "Zelf schrijven", {"schrijf": M.zelf_schrijven},
                  Spiekbrief("Zelf schrijven", M.spiek_schrijven), (), "een verhaal, een brief … en iemand leest het",
                  gemengd=False),
    ), "teksten lezen, tekstsoorten, ordenen, schrijven"),
), "zinsontleding, woordsoorten, spelling …")
