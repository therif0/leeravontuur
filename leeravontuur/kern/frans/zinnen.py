"""Frans › Zinnen en vragen (F6, 0.71; werk/afgewerkt/frans/zinnen-vragen-ontkenning.md). Zonder curses.

Vijf onderwerpen uit nagekeken lijsten van kaartjes (inhoud/frans/), met de hand geschreven:
- Zin bouwen (`zb`, bouwen.json): de stukken in de juiste volgorde zetten (orden), met het Nederlands erbij;
- Ne … pas (`zo`, ontkennen.json): de juiste ontkennende zin kiezen (ne vergeten, pas op de verkeerde plaats, n',
  un → de na pas, le blijft le); op Heel moeilijk ook ne … plus en ne … jamais;
- Vragen stellen (`zv`, vragen.json): het vraagwoord bij een antwoord, est-ce que, qu'est-ce que;
- Antwoorden (`za`, antwoorden.json): ja of nee met een zin, het antwoord bij een vraagwoord, een gesprekje (6de);
- Zinnen verbinden (`zw`, verbinden.json, 6de): et, mais, ou, parce que, alors (+ quand, si).
Elke foute keuze is een denkfout met haar eigen uitleg (die het antwoord niet zegt).
"""

import re

from ..kaart_les import met_les
from ..kaartjes import juiste, _woorden
from . import lessen as L
from . import consignes as C
from . import taalniveau as T
from .kaartjes import FransKaartjes, invullen

DENKFOUTEN = {
    "fr_zin_volgorde": "de stukken van een Franse zin in een verkeerde volgorde",
    "fr_ne_vergeten": "pas zonder ne (je mange pas)",
    "fr_pas_plaats": "pas (of plus, jamais) op de verkeerde plaats (je ne pas mange, je ne mange la pomme pas)",
    "fr_ne_elisie": "ne en n' verward (je ne aime, je n'mange)",
    "fr_pas_de": "un, une, des, du of de la na pas (je n'ai pas un chien)",
    "fr_pas_le": "le, la of les na pas veranderd in de (je n'aime pas de chocolat)",
    "fr_plus_jamais": "ne … pas, ne … plus en ne … jamais verward",
    "fr_vraagwoord": "het verkeerde vraagwoord (où bij een antwoord over een tijd)",
    "fr_estceque_vorm": "na est-ce que de volgorde omgekeerd, of que vergeten (est-ce que as-tu)",
    "fr_vraagteken": "een vraag zonder vraagteken",
    "fr_que_elisie": "que en qu' (si en s') verward (est-ce que il, parce que elle)",
    "fr_quest_ce_que": "est-ce que (ja of nee) en qu'est-ce que (wat?) verward",
    "fr_oui_non": "een antwoord dat niet past bij oui of non (Non, j'aime le foot)",
    "fr_antwoord_persoon": "antwoorden over de verkeerde persoon (Tu as faim? Oui, tu as faim; Ta sœur …? je …)",
    "fr_antwoord_past": "een antwoord dat niet past bij het vraagwoord (Où …? À huit heures.)",
    "fr_gesprek": "een zin die niet past in het gesprek",
    "fr_vw_et": "et (en) gekozen waar een ander voegwoord past",
    "fr_vw_mais": "mais (maar) gekozen waar een ander voegwoord past",
    "fr_vw_ou": "ou (of) gekozen waar een ander voegwoord past",
    "fr_vw_parce_que": "parce que (omdat) gekozen waar een ander voegwoord past",
    "fr_vw_alors": "alors (dus) gekozen waar een ander voegwoord past",
    "fr_vw_quand": "quand (als, wanneer, toen) gekozen waar een ander voegwoord past",
    "fr_vw_si": "si (als, op voorwaarde dat) gekozen waar een ander voegwoord past",
}
TEKST = {
    "fr_zin_volgorde": "Wie doet het? Dat komt eerst, dan het werkwoord, dan de rest. Lees het Nederlands nog eens.",
    "fr_ne_vergeten": "In het geschreven Frans heeft een ontkenning twee stukjes: ne vóór het werkwoord en pas erna.",
    "fr_pas_plaats": "Ne en pas (of plus, jamais) staan rond het werkwoord: ne ervoor, pas er meteen na.",
    "fr_ne_elisie": "Voor een klinker of h wordt ne: n' (je n'aime). Voor een medeklinker blijft het ne.",
    "fr_pas_de": "Na pas (of plus, jamais) worden un, une, des, du en de la gewoon: de (d' voor een klinker).",
    "fr_pas_le": "Le, la en les blijven na pas staan (je n'aime pas le …). Alleen un, une, des, du en de la worden de.",
    "fr_plus_jamais": "Lees het Nederlands: niet = ne … pas, niet meer = ne … plus, nooit = ne … jamais.",
    "fr_vraagwoord": "Lees het antwoord: gaat het over een plaats, een tijd, een persoon, hoe, hoeveel of waarom?",
    "fr_estceque_vorm": "Est-ce que zet je vóór de gewone zin. Daarna blijft de volgorde: wie, dan het werkwoord.",
    "fr_vraagteken": "Een vraag eindigt met een vraagteken.",
    "fr_que_elisie": "Voor een klinker wordt que: qu' (qu'il, qu'elle). Si wordt alleen voor il en ils: s'il.",
    "fr_quest_ce_que": "Est-ce que vraagt ja of nee. Qu'est-ce que vraagt wat (het antwoord is een ding).",
    "fr_oui_non": "Oui = ja: dan zeg je de zin gewoon. Non = nee: dan maak je de zin ontkennend (ne … pas).",
    "fr_antwoord_persoon": "Over wie gaat de vraag? Tu → je, vous (jullie) → nous; over je zus of je ouders: elle, ils …",
    "fr_antwoord_past": "Lees het vraagwoord nog eens: past dit antwoord erbij?",
    "fr_gesprek": "Lees wat er net gezegd is. Past jouw zin daarbij?",
    "fr_vw_et": "Et = en: het tweede deel voegt iets toe. Lees het Nederlands nog eens.",
    "fr_vw_mais": "Mais = maar: het tweede deel zegt iets anders dan je verwacht. Lees het Nederlands nog eens.",
    "fr_vw_ou": "Ou = of: je kiest tussen twee dingen. Lees het Nederlands nog eens.",
    "fr_vw_parce_que": "Parce que = omdat: het tweede deel zegt waarom. Lees het Nederlands nog eens.",
    "fr_vw_alors": "Alors = dus: het tweede deel is wat er daardoor gebeurt. Lees het Nederlands nog eens.",
    "fr_vw_quand": "Quand = als, wanneer of toen (een tijd). Lees het Nederlands nog eens.",
    "fr_vw_si": "Si = als (op voorwaarde dat). Lees het Nederlands nog eens.",
}
VRAAGWOORDEN = {"Où": "waar", "Quand": "wanneer", "Comment": "hoe", "Qui": "wie", "Combien": "hoeveel",
                "Pourquoi": "waarom"}
VOEGWOORDEN = {"et": "en", "mais": "maar", "ou": "of", "parce que": "omdat", "parce qu'": "omdat",
               "alors": "dus", "quand": "als, wanneer, toen", "si": "als", "s'": "als"}


class _Zinnen(FransKaartjes):
    denkfouten = DENKFOUTEN
    DENKFOUT_TEKST = TEKST


# ---- Zin bouwen ------------------------------------------------------------------------------------------------------
@met_les(**L.BOUWEN)
class Bouwen(_Zinnen):
    id = "frans.zinnen.bouwen"
    naam = "Zinnen maken"
    omschrijving = "de stukken van een Franse zin in de juiste volgorde: Je mange une pomme."
    lijst_pad = "frans/bouwen.json"
    prefix = "zb"
    TIPS = {"zin": ["Begin met wie het doet (het onderwerp), dan het werkwoord, dan de rest.",
                    "De hoofdletter staat vooraan, het punt achteraan."],
            "ontkennend": ["Ne staat vóór het werkwoord, pas er meteen na.",
                           "Na pas: de in plaats van un, une, des (pas de viande)."],
            "vraag": ["Een vraagwoord of est-ce que staat vooraan.",
                      "Na est-ce que: de gewone volgorde (wie, dan het werkwoord)."],
            "lang": ["Een lange zin heeft twee delen, met een komma of een woordje ertussen (mais, alors, parce que).",
                     "Elk deel: wie, dan het werkwoord, dan de rest."]}
    KOP = {"zin": "DE VOLGORDE", "ontkennend": "NE … PAS", "vraag": "EEN VRAAG", "lang": "DE VOLGORDE"}
    SPIEKBRIEF = [
        ("Frans: een zin bouwen", "accent"), ("", ""),
        ("DE VOLGORDE", "accent"),
        ("  wie → werkwoord → de rest", ""),
        ("  Léa  aime  le chocolat.", ""),
        ("  een kleur na het woord: une robe rouge", ""),
        ("  petit, grand vóór het woord: un petit chien", ""),
        ("", ""),
        ("NE … PAS", "accent"),
        ("  Je ne mange pas de viande.", ""),
        ("", ""),
        ("EEN VRAAG", "accent"),
        ("  Est-ce que tu as un chien?", ""),
        ("  Où est mon cartable?", ""),
    ]

    def tekst(self, k):
        return f"Zet de stukken in de juiste volgorde:   ({k['nl']})"

    def frans(self, k, v, taal):   # Moeilijk: zonder de Nederlandse zin (F4 toont ze)
        return C.fr("volgorde") + ("" if taal == T.MOEILIJK else f"   ({k['nl']})")

    def diagnose_extra(self, k, getal):
        w, goed = _woorden(getal), _woorden(" ".join(juiste(k)))
        if "pas" in w and "pas" in goed:
            werkwoord = goed[goed.index("pas") - 1]
            if werkwoord in w and w.index("pas") != w.index(werkwoord) + 1:
                return "fr_pas_plaats"
        if "Est-ce" in goed and w[:3] != goed[:3] and "Est-ce" in w:
            return "fr_estceque_vorm"
        return "fr_zin_volgorde" if getal else None

    def uitleg_auto(self, k):
        uit = [" ".join(juiste(k)), f"({k['nl']})"]
        if k["soort"] == "ontkennend":
            uit.append("Ne (n') vóór het werkwoord, pas er meteen na.")
        elif k["soort"] == "vraag":
            uit.append("Het vraagwoord of est-ce que vooraan, dan de gewone volgorde.")
        return uit


# ---- Ne … pas --------------------------------------------------------------------------------------------------------
@met_les(**L.ONTKENNEN)
class Ontkennen(_Zinnen):
    id = "frans.zinnen.ontkennen"
    naam = "Ne … pas"
    omschrijving = "een zin ontkennend maken: Je ne mange pas. Je n'ai pas de chien."
    lijst_pad = "frans/ontkennen.json"
    prefix = "zo"
    TIPS = {"ne_pas": ["Twee stukjes: ne vóór het werkwoord, pas er meteen na.",
                       "Voor een klinker of h wordt ne: n' (je n'aime pas)."],
            "lidwoord": ["Na pas worden un, une, des, du en de la: de (pas de chien).",
                         "Le, la en les blijven staan: je n'aime pas le chocolat."],
            "plus_jamais": ["niet = ne … pas, niet meer = ne … plus, nooit = ne … jamais.",
                            "Plus en jamais staan op de plaats van pas."]}
    KOP = {"ne_pas": "NE … PAS", "lidwoord": "NA PAS: DE", "plus_jamais": "NIET MEER, NOOIT"}
    SPIEKBRIEF = [
        ("Frans: ne … pas", "accent"), ("", ""),
        ("NE … PAS", "accent"),
        ("  Je mange.     →  Je ne mange pas.", ""),
        ("  J'aime le foot. → Je n'aime pas le foot.", ""),
        ("  ne voor een klinker of h: n'", ""),
        ("", ""),
        ("NA PAS: DE", "accent"),
        ("  J'ai un chien.  →  Je n'ai pas de chien.", ""),
        ("  un, une, des, du, de la  →  de (d')", ""),
        ("  le, la, les blijven: pas le chocolat", ""),
        ("", ""),
        ("NIET MEER, NOOIT", "accent"),
        ("  ne … plus = niet meer, ne … jamais = nooit", ""),
    ]

    def tekst(self, k):
        if k["soort"] == "plus_jamais":
            return f"Hoe zeg je in het Frans:   {k['nl']}"
        return f"Maak ontkennend:   {k['zin']}"

    def frans(self, k, v, taal):   # plus_jamais: vertalen, de Nederlandse zin is de opdracht zelf
        if k["soort"] == "plus_jamais":
            return f"{C.fr('vertaal_fr')}   {k['nl']}"
        return f"{C.fr('ontkennend')}   {k['zin']}"

    def uitleg_auto(self, k):
        j = k["juist"]
        if k["soort"] == "plus_jamais":
            return [f"{k['nl']}  →  {j}", "niet = ne … pas, niet meer = ne … plus, nooit = ne … jamais."]
        uit = [f"{k['zin']}  →  {j}"]
        if k["soort"] == "lidwoord":
            if any(f" pas {x}" in j for x in ("le ", "la ", "les ", "l'")):
                uit.append("Le, la en les blijven na pas gewoon staan.")
            else:
                uit.append("Na pas worden un, une, des, du en de la: de (d' voor een klinker).")
        elif "n'" in j.split(" pas")[0]:
            uit.append("Het werkwoord begint met een klinker: n', en pas erna.")
        else:
            uit.append("Ne vóór het werkwoord, pas er meteen na.")
        return uit


# ---- Vragen stellen --------------------------------------------------------------------------------------------------
@met_les(**L.VRAGEN)
class Vragen(_Zinnen):
    id = "frans.zinnen.vragen"
    naam = "Vragen stellen"
    omschrijving = "vraagwoorden (où, quand, qui …), est-ce que en qu'est-ce que"
    lijst_pad = "frans/vragen.json"
    prefix = "zv"
    TIPS = {"vraagwoord": ["Lees eerst het antwoord: gaat het over een plaats, een tijd, een persoon …?",
                           "où = waar, quand = wanneer, qui = wie, comment = hoe, combien = hoeveel."],
            "est_ce_que": ["Zet est-ce que vóór de gewone zin, en een vraagteken achteraan.",
                           "Voor il, elle, ils: est-ce qu' (est-ce qu'il pleut?)."],
            "quest_ce_que": ["Kan het antwoord ja of nee zijn? Dan est-ce que.",
                             "Is het antwoord een ding (wat?)? Dan qu'est-ce que."]}
    KOP = {"vraagwoord": "VRAAGWOORDEN", "est_ce_que": "EST-CE QUE", "quest_ce_que": "EST-CE QUE"}
    SPIEKBRIEF = [
        ("Frans: vragen stellen", "accent"), ("", ""),
        ("VRAAGWOORDEN", "accent"),
        ("  où = waar        quand = wanneer", ""),
        ("  qui = wie        comment = hoe", ""),
        ("  combien = hoeveel  pourquoi = waarom", ""),
        ("  (pourquoi? → parce que …)", "dim"),
        ("", ""),
        ("EST-CE QUE", "accent"),
        ("  ja of nee:  Est-ce que tu as un chien?", ""),
        ("  voor een klinker: Est-ce qu'il pleut?", ""),
        ("  wat?:  Qu'est-ce que tu manges?", ""),
    ]

    def tekst(self, k):
        if k["soort"] == "est_ce_que":
            return f"Maak er een vraag van met est-ce que:   {k['zin']}"
        vraag = "Welk vraagwoord past?" if k["soort"] == "vraagwoord" else "Wat past?"
        return f"{vraag}   {k['zin']}  —  {k['antwoord']}"

    def frans(self, k, v, taal):
        if k["soort"] == "est_ce_que":
            return f"{C.fr('est_ce_que')}   {k['zin']}"
        vraag = C.fr("vraagwoord" if k["soort"] == "vraagwoord" else "woord")
        return f"{vraag}   {k['zin']}  —  {k['antwoord']}"

    def uitleg_auto(self, k):
        j = k["juist"]
        if k["soort"] == "est_ce_que":
            return [j, "Est-ce que (qu' voor een klinker) vóór de gewone zin, en een vraagteken."]
        uit = [f"{invullen(k['zin'], j)}  —  {k['antwoord']}"]
        if j in VRAAGWOORDEN:
            uit.append(f"{j} = {VRAAGWOORDEN[j]}.")
        else:
            uit.append("Est-ce que: het antwoord is ja of nee. Qu'est-ce que: wat?")
        return uit


# ---- Antwoorden ------------------------------------------------------------------------------------------------------
REDEN = (("Où", "Où = waar: een plaats."), ("Quand", "Quand = wanneer: een tijd."),
         ("Comment", "Comment = hoe."), ("Qui", "Qui = wie: een persoon."),
         ("Combien", "Combien = hoeveel: een getal of een prijs."), ("Pourquoi", "Pourquoi = waarom: parce que …"),
         ("Quel âge", "Quel âge = hoe oud: … ans."), ("Quelle heure", "Quelle heure = hoe laat: Il est … heures."),
         ("Quel temps", "Quel temps = welk weer: Il pleut, il fait beau, il fait froid."),
         ("Avec qui", "Avec qui = met wie: een persoon."),
         ("À quelle heure", "À quelle heure = om hoe laat: à … heures."),
         ("De quelle couleur", "De quelle couleur = welke kleur."), ("Quel jour", "Quel jour = welke dag: lundi, mardi …"),
         ("Qu'est-ce que", "Qu'est-ce que = wat: een ding."))


@met_les(**L.ANTWOORDEN)
class Antwoorden(_Zinnen):
    id = "frans.zinnen.antwoorden"
    naam = "Antwoorden"
    omschrijving = "antwoorden met oui of non, op een vraagwoord en in een gesprekje"
    lijst_pad = "frans/antwoorden.json"
    prefix = "za"
    TIPS = {"ja_nee": ["Oui: zeg de zin gewoon. Non: maak de zin ontkennend (ne … pas).",
                       "Over wie gaat de vraag? Tu → je, vous → nous, ton frère → il."],
            "vraag_antwoord": ["Kijk naar het vraagwoord: waar, wanneer, wie, hoe, hoeveel, waarom?",
                               "Kies het antwoord dat daarop past."],
            "gesprek": ["Lees de laatste zin van het gesprek goed.",
                        "Wat zou jij echt zeggen? Beleefd: s'il vous plait, merci."]}
    KOP = {"ja_nee": "OUI OF NON", "vraag_antwoord": "VRAAG EN ANTWOORD", "gesprek": "EEN GESPREKJE"}
    SPIEKBRIEF = [
        ("Frans: antwoorden", "accent"), ("", ""),
        ("OUI OF NON", "accent"),
        ("  Tu as faim?  Oui, j'ai faim.", ""),
        ("               Non, je n'ai pas faim.", ""),
        ("  tu → je,  vous (jullie) → nous", ""),
        ("", ""),
        ("VRAAG EN ANTWOORD", "accent"),
        ("  Où? À Namur.     Quand? Le samedi.", ""),
        ("  Qui? Lucas.      Combien? Deux euros.", ""),
        ("  Pourquoi? Parce que j'ai faim.", ""),
        ("", ""),
        ("EEN GESPREKJE", "accent"),
        ("  Bonjour! Je voudrais …, s'il vous plait.", ""),
        ("  Ça fait combien? Merci, au revoir!", ""),
    ]

    def tekst(self, k):
        if k["soort"] == "ja_nee":
            return f"Welk antwoord past?   {k['zin']}  —  {k['begin']}, ___"
        if k["soort"] == "gesprek":
            return f"{k['titel']}: wat zeg jij?"
        return f"Welk antwoord past?   {k['zin']}"

    def frans(self, k, v, taal):
        if k["soort"] == "ja_nee":
            return f"{C.fr('antwoord')}   {k['zin']}  —  {k['begin']}, ___"
        if k["soort"] == "gesprek":
            tekst = C.fr("wat_zeg_jij", C.SITUATIES.get(k["titel"], k["titel"]))
            if taal != T.MOEILIJK:
                return tekst
            # Moeilijk: ook de naam van de spreker in het Frans (Jij: → Toi:), F4 toont het Nederlands
            return {"tekst": tekst, "boven": [re.sub(r"^Jij:", "Toi:", r) for r in v.model.boven]}
        return f"{C.fr('antwoord')}   {k['zin']}"

    def uitleg_auto(self, k):
        j = k["juist"]
        if k["soort"] == "ja_nee":
            return [f"{k['zin']}  —  {k['begin']}, {j}",
                    "Oui: de zin gewoon." if k["begin"] == "Oui" else "Non: de zin ontkennend (ne … pas).",
                    "Over wie gaat de vraag? Tu → je, vous → nous, ta sœur → elle."]
        if k["soort"] == "gesprek":
            return [f"Jij: {j}", f"({k['nl']})"]
        reden = next((r for w, r in REDEN if k["zin"].startswith(w)), "Het antwoord past bij de vraag.")
        return [f"{k['zin']}  —  {j}", reden]


# ---- Zinnen verbinden ------------------------------------------------------------------------------------------------
@met_les(**L.VERBINDEN)
class Verbinden(_Zinnen):
    id = "frans.zinnen.verbinden"
    naam = "Et, mais, parce que"
    omschrijving = "twee zinnen verbinden met et, mais, ou, parce que, alors (6de leerjaar)"
    lijst_pad = "frans/verbinden.json"
    prefix = "zw"
    TIPS = {s: ["Lees het Nederlands: en, maar, of, omdat, dus?",
                "Voor il of elle wordt parce que: parce qu' (parce qu'il pleut)."] for s in ("voegwoord", "meer")}
    TIPS["meer"] = ["Lees het Nederlands: als, wanneer, toen?", "Si voor il wordt s'il."]
    KOP = {"voegwoord": "ZINNEN VERBINDEN", "meer": "ZINNEN VERBINDEN"}
    SPIEKBRIEF = [
        ("Frans: zinnen verbinden", "accent"), ("", ""),
        ("ZINNEN VERBINDEN", "accent"),
        ("  et = en           mais = maar", ""),
        ("  ou = of           alors = dus", ""),
        ("  parce que = omdat", ""),
        ("  voor een klinker: parce qu'il, parce qu'elle", ""),
        ("", ""),
        ("  quand = als, wanneer, toen", "dim"),
        ("  si = als (op voorwaarde dat); s'il", "dim"),
    ]

    def tekst(self, k):
        return f"Vul in:   {k['zin']}   ({k['nl']})"

    def frans(self, k, v, taal):   # Moeilijk: zonder de Nederlandse zin (F4 toont ze)
        return f"{C.fr('vul_aan')}   {k['zin']}" + ("" if taal == T.MOEILIJK else f"   ({k['nl']})")

    def uitleg_auto(self, k):
        j = k["juist"]
        return [invullen(k["zin"], j), f"({k['nl']})", f"{j} = {VOEGWOORDEN[j.lower()]}."]


BOUWEN, ONTKENNEN, VRAGEN, ANTWOORDEN, VERBINDEN = Bouwen(), Ontkennen(), Vragen(), Antwoorden(), Verbinden()
ONDERWERPEN = (BOUWEN, ONTKENNEN, VRAGEN, ANTWOORDEN, VERBINDEN)
