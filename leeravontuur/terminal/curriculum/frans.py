"""Frans (F1–F9, vanaf 0.66; de kaart: werk/frans/README.md): de domeinen en onderwerpen in de volgorde van het menu.

Wat nog niet gebouwd is, staat er al als een domein zonder onderwerpen: in het menu in het grijs ("komt binnenkort").
Frans begint in het 5de leerjaar; de niveaus heten daarom "begin Frans", "5de leerjaar" … (kern/frans/woordenschat.py).
"""

from ...kern.frans import getallen as FG, lidwoorden as FL, tijden as FT, werkwoorden as FWW, woordenschat as FW, woordveld as FV
from ...kern.frans import lezen as FLZ, voornaamwoorden as FVN, zinnen as FZ
from . import Domein, Onderwerp, Spiekbrief, Vak
from . import modi as M

WOORDENSCHAT = "Woordenschat"
LIDWOORDEN = "Lidwoorden en naamwoorden"
WERKWOORDEN = "Werkwoorden"
VOORNAAMWOORDEN = "Voornaamwoorden"
ZINNEN = "Zinnen en vragen"
LEZEN = "Lezen en vertalen"


UITLEG = {"frans.woordenschat.getallen": "0 tot 100, septante en nonante",
          "frans.woordenschat.woordveld": "drie horen samen, één niet",
          "frans.lidwoorden.lidwoord": "le, la, l', les, un, une, des",
          "frans.lidwoorden.deel": "du pain, pas de pain",
          "frans.lidwoorden.samen": "au parc, le livre du professeur",
          "frans.lidwoorden.bijvoeglijk": "mannelijk, vrouwelijk, meervoud",
          "frans.lidwoorden.structuren": "à vélo, au printemps, j'ai dix ans",
          "frans.werkwoorden.etre_avoir": "je suis, j'ai; zijn of hebben?",
          "frans.werkwoorden.er": "parler: de stam + de uitgang",
          "frans.werkwoorden.aller_faire": "je vais, je fais",
          "frans.werkwoorden.wie": "___ jouons → nous",
          "frans.werkwoorden.tabel": "de zes vormen van één werkwoord",
          "frans.werkwoorden.futur_proche": "demain, je vais jouer",
          "frans.werkwoorden.passe_compose": "hier, j'ai joué",
          "frans.werkwoorden.welke_tijd": "nu, toekomst of verleden?",
          "frans.werkwoorden.omzetten": "je joue → je vais jouer",
          "frans.voornaamwoorden.onderwerp": "Léa → elle, le vélo → il",
          "frans.voornaamwoorden.beklemtoond": "avec moi, c'est lui",
          "frans.voornaamwoorden.bezittelijk": "mon vélo, ma sœur, mes amis",
          "frans.voornaamwoorden.aanwijzend": "ce chien, cet arbre, cette fille",
          "frans.voornaamwoorden.vragend": "quel jour? quelle heure?",
          "frans.voornaamwoorden.lijdend": "je le mange, je la vois",
          "frans.zinnen.bouwen": "de stukjes in de juiste volgorde",
          "frans.zinnen.ontkennen": "je ne mange pas, pas de pain",
          "frans.zinnen.vragen": "est-ce que …? où? quand? pourquoi?",
          "frans.zinnen.antwoorden": "oui, non, parce que …",
          "frans.zinnen.verbinden": "et, mais, ou, parce que, quand",
          "frans.lezen.naar_nl": "J'ai douze ans. = Ik ben twaalf jaar.",
          "frans.lezen.naar_fr": "een zwarte auto = une voiture noire",
          "frans.lezen.raden": "le zèbre, le crayon (geen krijtje!)"}


def oefenaar(kern, domein):
    """Een onderwerp van de Oefenaar (reeks en vrij oefenen), met zijn spiekbrief (ook in Leerstof)."""
    modi = {"reeks": M.oefenaar(kern.id, "reeks", domein), "vrij": M.oefenaar(kern.id, "vrij", domein)}
    return Onderwerp(kern.id, kern.naam, modi, Spiekbrief(kern.naam, M.spiek_oefenaar(kern.id)), (kern.id,),
                     UITLEG.get(kern.id, "lezen en schrijven, in een zin"))


FRANS = Vak("frans", "Frans", (
    Domein("frans.woordenschat", WOORDENSCHAT,
           tuple(oefenaar(FW.WOORDEN[t], WOORDENSCHAT) for t in FW.THEMAS)
           + (oefenaar(FG.GETALLEN, WOORDENSCHAT), oefenaar(FV.WOORDVELD, WOORDENSCHAT)),
           "woorden per thema, met le en la; de getallen"),
    Domein("frans.lidwoorden", LIDWOORDEN, tuple(oefenaar(o, LIDWOORDEN) for o in FL.ONDERWERPEN),
           "le, la, un, une, du; mannelijk en vrouwelijk"),
    Domein("frans.werkwoorden", WERKWOORDEN, tuple(oefenaar(o, WERKWOORDEN) for o in FWW.ONDERWERPEN + FT.ONDERWERPEN),
           "être, avoir, -er, aller, faire; futur proche, passé composé"),
    Domein("frans.voornaamwoorden", VOORNAAMWOORDEN, tuple(oefenaar(o, VOORNAAMWOORDEN) for o in FVN.ONDERWERPEN),
           "je, moi, mon, ce, quel"),
    Domein("frans.zinnen", ZINNEN, tuple(oefenaar(o, ZINNEN) for o in FZ.ONDERWERPEN),
           "zinnen bouwen, vragen stellen, ne … pas"),
    Domein("frans.lezen", LEZEN, (
        Onderwerp(FLZ.KORTE_TEKSTEN.id, FLZ.KORTE_TEKSTEN.naam,
                  {"reeks": M.oefenaar(FLZ.KORTE_TEKSTEN.id, "reeks", LEZEN)},
                  Spiekbrief(FLZ.KORTE_TEKSTEN.naam, M.spiek_oefenaar(FLZ.KORTE_TEKSTEN.id)), (FLZ.KORTE_TEKSTEN.id,),
                  "een kaartje, een menu, een mail: de vragen", gemengd=False),
    ) + tuple(oefenaar(o, LEZEN) for o in (FLZ.NAAR_NL, FLZ.NAAR_FR, FLZ.RADEN)), "korte teksten, vertalen, woorden raden"),
    Domein("frans.cultuur", "Cultuur", (), "Frankrijk, België en de Franstalige wereld"),
    Domein("frans.uit_het_hoofd", "Van buiten leren", (), "een tekstje stap voor stap van buiten"),
), "woorden, werkwoorden, zinnen")
