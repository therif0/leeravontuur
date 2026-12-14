"""Frans (F1–F9, vanaf 0.66; de kaart: werk/frans/README.md): de domeinen en onderwerpen in de volgorde van het menu.

Wat nog niet gebouwd is, staat er al als een domein zonder onderwerpen: in het menu in het grijs ("komt binnenkort").
Frans begint in het 5de leerjaar; de niveaus heten daarom "begin Frans", "5de leerjaar" … (kern/frans/woordenschat.py).
"""

from ...kern.frans import getallen as FG, lidwoorden as FL, tijden as FT, werkwoorden as FWW, woordenschat as FW, woordveld as FV
from ...kern.frans import cultuur as FC, lezen as FLZ, uit_het_hoofd as UH, voornaamwoorden as FVN, zinnen as FZ
from . import Domein, Onderwerp, Spiekbrief, Vak
from . import modi as M

WOORDENSCHAT = "Woordenschat"
LIDWOORDEN = "Lidwoorden en naamwoorden"
WERKWOORDEN = "Werkwoorden"
VOORNAAMWOORDEN = "Voornaamwoorden"
ZINNEN = "Zinnen en vragen"
LEZEN = "Lezen en vertalen"
CULTUUR = "Cultuur"
VAN_BUITEN = "Van buiten leren"
DOOR_ELKAAR = "Door elkaar"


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
          "frans.lezen.raden": "le zèbre, le crayon (geen krijtje!)",
          "frans.cultuur.waar": "Frankrijk, Zwitserland, Québec, Afrika",
          "frans.cultuur.belgie": "drie landstalen, septante, le dîner",
          "frans.cultuur.weetjes": "Kuifje, de saxofoon, la galette des rois"}


def gemengd(domein_id, label):
    """Gemengd onderaan een domein (zoals bij Taal): de onderwerpen van dat domein door elkaar."""
    return Onderwerp(f"{domein_id}.gemengd", "Gemengd", {"reeks": M.gemengd(domein_id)}, None, (),
                     f"alles van {label} door elkaar")


def van_buiten(kern):
    """Een tekst om van buiten te leren: de spiekbrief (s) is de tekst zelf, om eerst te lezen. Niet in Gemengd."""
    modi = {"reeks": M.oefenaar(kern.id, "reeks", VAN_BUITEN)}
    spiek = Spiekbrief(kern.naam, M.spiek_oefenaar(kern.id))
    if kern is UH.EIGEN_TEKST:   # alleen als de ouder een tekst klaarzette
        modi = {"reeks": M.met_eigen_tekst(modi["reeks"])}
        spiek = Spiekbrief(kern.naam, M.met_eigen_tekst(spiek.toon))
        uitleg = "een tekst die je mama of papa klaarzette"
    else:
        uitleg = kern.regels()[0].lstrip("- ")
    return Onderwerp(kern.id, kern.naam, modi, spiek, (kern.id,), uitleg, gemengd=False)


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
    Domein("frans.lidwoorden", LIDWOORDEN, tuple(oefenaar(o, LIDWOORDEN) for o in FL.ONDERWERPEN)
           + (gemengd("frans.lidwoorden", LIDWOORDEN),), "le, la, un, une, du; mannelijk en vrouwelijk"),
    Domein("frans.werkwoorden", WERKWOORDEN, tuple(oefenaar(o, WERKWOORDEN) for o in FWW.ONDERWERPEN + FT.ONDERWERPEN)
           + (gemengd("frans.werkwoorden", WERKWOORDEN),), "être, avoir, -er, aller, faire; futur proche, passé composé"),
    Domein("frans.voornaamwoorden", VOORNAAMWOORDEN, tuple(oefenaar(o, VOORNAAMWOORDEN) for o in FVN.ONDERWERPEN)
           + (gemengd("frans.voornaamwoorden", VOORNAAMWOORDEN),), "je, moi, mon, ce, quel"),
    Domein("frans.zinnen", ZINNEN, tuple(oefenaar(o, ZINNEN) for o in FZ.ONDERWERPEN)
           + (gemengd("frans.zinnen", ZINNEN),), "zinnen bouwen, vragen stellen, ne … pas"),
    Domein("frans.lezen", LEZEN, (
        Onderwerp(FLZ.KORTE_TEKSTEN.id, FLZ.KORTE_TEKSTEN.naam,
                  {"reeks": M.oefenaar(FLZ.KORTE_TEKSTEN.id, "reeks", LEZEN)},
                  Spiekbrief(FLZ.KORTE_TEKSTEN.naam, M.spiek_oefenaar(FLZ.KORTE_TEKSTEN.id)), (FLZ.KORTE_TEKSTEN.id,),
                  "een kaartje, een menu, een mail: de vragen", gemengd=False),
    ) + tuple(oefenaar(o, LEZEN) for o in (FLZ.NAAR_NL, FLZ.NAAR_FR, FLZ.RADEN)) + (gemengd("frans.lezen", LEZEN),),
           "korte teksten, vertalen, woorden raden"),
    Domein("frans.cultuur", CULTUUR, tuple(oefenaar(o, CULTUUR) for o in FC.ONDERWERPEN)
           + (gemengd("frans.cultuur", CULTUUR),), "Frankrijk, België en de Franstalige wereld"),
    Domein("frans.uit_het_hoofd", VAN_BUITEN, tuple(van_buiten(o) for o in UH.ONDERWERPEN),
           "een tekstje stap voor stap van buiten"),
    Domein("frans.door_elkaar", DOOR_ELKAAR, (
        Onderwerp("frans.door_elkaar.alles", "Heel Frans", {"reeks": M.vak_gemengd("frans")}, None, (),
                  "vragen uit alles van Frans dat je al oefende"),
        Onderwerp("frans.door_elkaar.woorden", "Alle woorden", {"reeks": M.gemengd("frans.woordenschat", "frans.door_elkaar.woorden")}, None, (),
                  "de woorden van alle thema's door elkaar"),
    ), "alles van Frans door elkaar, zodat je niets vergeet"),
), "woorden, werkwoorden, zinnen")
