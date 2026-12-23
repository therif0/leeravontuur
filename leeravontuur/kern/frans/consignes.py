"""Frans in het Frans (#180): de vaste opdrachten van de Franse oefeningen, op één plaats. Zonder curses.

Elke opdracht in het Frans (zoals een Franstalige juf ze geeft, Belgisch Frans) en in het Nederlands (voor de
schakelaar F4 en het kaartje "Les consignes" in de Leerstof). De Nederlandse vraag zelf maakt het onderwerp zoals
altijd; met deze teksten maakt het er de Franse vorm bij (taalniveau.zet_talen).
"""

# id: (Frans, Nederlands). {w} = een woord of zin die in de opdracht komt.
OPDRACHTEN = {
    "vul_aan": ("Complète:", "Vul aan:"),
    "vul_zin_aan": ("Complète la phrase.", "Vul de zin aan."),
    "vul_aan_met": ("Complète avec ‘{w}’:", "Vul aan met {w}:"),
    "juiste_vorm_van": ("Écris la bonne forme de l'adjectif ‘{w}’:", "Typ de juiste vorm van {w}:"),
    "lidwoord": ("Choisis le bon article.", "Welk lidwoord past?"),
    "woord": ("Choisis le bon mot.", "Welk woord past?"),
    "onderwerp": ("Choisis le bon sujet.", "Welk onderwerp past?"),
    "vorm": ("Choisis la bonne forme.", "Welke vorm past?"),
    "antwoord": ("Choisis la bonne réponse.", "Welk antwoord past?"),
    "vraagwoord": ("Choisis le bon mot interrogatif.", "Welk vraagwoord past?"),
    "tijd": ("À quel temps est le verbe?", "Welke tijd?"),
    "ontkennend": ("Mets à la forme négative:", "Maak ontkennend:"),
    "est_ce_que": ("Pose la question avec est-ce que:", "Maak er een vraag van met est-ce que:"),
    "volgorde": ("Mets les morceaux dans le bon ordre.", "Zet de stukken in de juiste volgorde."),
    "onthoud": ("Lis, retiens et écris:", "Lees, onthoud en typ:"),
    "plaats": ("Quel mot va à la place {w}?", "Welk woord hoort op plaats {w}?"),
    "vertaal_fr": ("Traduis en français:", "Typ in het Frans:"),
    "betekent": ("Que veut dire cette phrase?", "Wat betekent:"),
    "betekent_woord": ("Que veut dire ‘{w}’?", "Wat betekent ‘{w}’?"),
    "hoe_zeg_je": ("Comment dit-on ‘{w}’ en français?", "Hoe zeg je ‘{w}’ in het Frans?"),
    "in_letters": ("Écris {w} en lettres.", "Schrijf {w} in letters, in het Frans."),
    "hoe_schrijf_je": ("Comment écrit-on {w} en français?", "Hoe schrijf je {w} in het Frans?"),
    "welk_getal": ("‘{w}’, c'est quel nombre?", "Welk getal is ‘{w}’?"),
    "wat_zeg_jij": ("{w}: que dis-tu?", "{w}: wat zeg jij?"),
    "intrus": ("Quel mot ne va pas avec les autres?", "Welk woord hoort er niet bij?"),
    "plaats_bn": ("Où va l'adjectif? Choisis la bonne phrase.", "Waar staat het bijvoeglijk naamwoord?"),
    "vervoeg": ("Conjugue ‘{w}’.", "Vervoeg ‘{w}’."),
    "gat": ("Écris le mot qui manque à la place de [?].", "Typ het woord op de plaats van [?]."),
}

# de situaties van "wat zeg jij?" (frans/antwoorden.json)
SITUATIES = {
    "Bij de bakker": "À la boulangerie",
    "De weg vragen": "Demander son chemin",
    "Een nieuw kind in de klas": "Un nouvel élève dans la classe",
    "In de frituur": "À la friterie",
}

# de woorden van de opdrachten, voor het kaartje "Les consignes" (Frans = Nederlands)
WOORDEN = [
    ("complète", "vul aan"), ("choisis", "kies"), ("écris", "schrijf, typ"), ("traduis", "vertaal"),
    ("conjugue", "vervoeg"), ("mets … dans le bon ordre", "zet … in de juiste volgorde"),
    ("la forme négative", "ontkennend (met ne … pas)"), ("pose la question", "stel de vraag"),
    ("que veut dire …?", "wat betekent …?"), ("comment dit-on …?", "hoe zeg je …?"),
    ("le bon mot, la bonne réponse", "het juiste woord, het juiste antwoord"), ("l'article", "het lidwoord"),
    ("l'adjectif", "het bijvoeglijk naamwoord"), ("la place", "de plaats"),
    ("le verbe", "het werkwoord"), ("transforme", "zet om"), ("le sujet", "het onderwerp"), ("la forme", "de vorm"), ("le temps (du verbe)", "de tijd"), ("en lettres", "in letters"),
    ("le mot qui manque", "het woord dat ontbreekt"), ("ne va pas avec les autres", "hoort er niet bij"),
    ("que dis-tu?", "wat zeg jij?"),
]


def fr(id_, w=""):
    """De opdracht in het Frans."""
    return OPDRACHTEN[id_][0].format(w=w)


def nl(id_, w=""):
    """De opdracht in het Nederlands (zoals de vraag op Makkelijk)."""
    return OPDRACHTEN[id_][1].format(w=w)


def spiekbrief():
    """Het kaartje "Les consignes" onderaan de Leerstof van elk Frans onderwerp."""
    return [("LES CONSIGNES: de opdrachten in het Frans", "accent"), ("", ""),
            ("Op Normaal en Moeilijk staat de opdracht in het Frans. F4 toont ze in het Nederlands.", "dim"),
            ("", "")] + [(f"  {f}  =  {n}", "") for f, n in WOORDEN]


# ---- de vaste kaders rond de hulp (fase 2, 0.99.10): Nederlands -> Frans --------------------------------------------
from ..werkwijze import KORT_HULP, MEER_HULP, NOG_EENS, NOG_EENS_MAATJE, NOG_NIET, SPIEK_TIP  # noqa: E402

HULP = {
    NOG_NIET: "Pas encore.",
    NOG_EENS: " Essaie encore une fois.",
    NOG_EENS_MAATJE: "Essaie encore!",
    MEER_HULP: " Encore besoin d'aide? Appuie encore sur F1: la leçon.",
    KORT_HULP: " Encore F1: la leçon.",
    SPIEK_TIP: "Regarde la leçon en dessous: la partie avec ▸ va avec cette question.",
}
STAARTEN = (NOG_EENS, MEER_HULP, KORT_HULP)   # vaste stukken die achter een hulptekst geplakt worden


def tip_titel(nr, aantal=None):
    """"Indice 2 sur 3" (de Franse kop van een tip)."""
    if not nr:
        return "Indice"
    return f"Indice {nr} sur {aantal}" if aantal else f"Indice {nr}"
