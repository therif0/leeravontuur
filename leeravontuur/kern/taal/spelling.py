"""Taal › Spelling (T2, 0.56.0): Meervoud, Verkleinwoord, Open en gesloten lettergreep.
T3 (0.57.0): d/t, b/p, ch/g aan het eind (met de verlengstap), ei/ij en au/ou, de doffe klank (-ig, -lijk).

De woorden komen uit een lijst per onderwerp (inhoud/taal/spelling/*.json), elk met zijn regel en het leerjaar
(de vader 9/12, vraag 3: Claude schrijft de lijsten, de vader kijkt ze na). Vier vormen (vraag 4):
- typ:          "het boek → de …": het hele woord typen (het gewone antwoordvak, invoer "spelling");
- gat:          "b_men (o of oo?)": de letters typen die ontbreken (alleen bij de lettergreep);
- kies:         welke schrijfwijze is juist? (meerkeuze; een woord met een trema komt alleen hier, vraag 8);
- foutenjager:  een zin met één fout geschreven woord: aanwijzen, dan juist typen (invoer "spellingstappen").
Bij de lettergreep op Makkelijk en Normaal eerst een stap: lange of korte klank, hoe splits je? (vraag 6).

De foutmakers: per regel de foute vormen die een kind schrijft (autos, briefen, boomen, baltje …), elk met een
denkfout. Dezelfde lijst geeft de foute keuzes bij "kies" en de diagnose van een getypt antwoord.
Het groepje van de herhaalbak is het woord zelf, met het onderwerp ervoor ("mv/stad", vraag 5).

Vanaf T3 staat een woord met een gat zo in de lijst: "tr[ei|ij]n" (de eerste keuze is juist). Daaruit volgen het
woord, het gat ("tr_n"), de keuzes en de foute vorm ("trijn"): zie gat_uit.
"""

import json
from functools import lru_cache
from pathlib import Path

from ..modellen import meerkeuze
from ..onderwerp import Onderwerp, Vraag
from .werkwoorden import Stap
from .zinnen import LT, Woord, Zin

PAD = Path(__file__).resolve().parent.parent.parent / "inhoud" / "taal" / "spelling"
BESTAND = {"mv": "meervoud.json", "vk": "verkleinwoord.json", "lg": "lettergreep.json",
           "el": "eindletters.json", "ei": "ei_au.json", "dk": "doffe_klank.json"}
KLINKERS = "aeiou"
GAT = "_"
VORMEN = ("typ", "gat", "kies", "foutenjager")


def _gat_delen(markup):
    """"tr[ei|ij]n" → ("tr", "ei", "ij", "n")."""
    voor, _, rest = markup.partition("[")
    keuzes, _, na = rest.partition("]")
    goed, _, fout = keuzes.partition("|")
    return voor, goed, fout, na


def gat_uit(markup):
    """"tr[ei|ij]n" → ("trein", "tr_n", ("ei", "ij"), "trijn"): het woord, het gat, de keuzes (op volgorde van het
    alfabet, zodat de volgorde niets verklapt) en de foute vorm."""
    voor, goed, fout, na = _gat_delen(markup)
    return voor + goed + na, voor + GAT + na, tuple(sorted((goed, fout))), voor + fout + na


@lru_cache(maxsize=None)
def lijst(soort):
    """De woorden van een onderwerp ("mv", "vk", "lg", "el", "ei", "dk"). Een woord met een gat ("hon[d|t]") krijgt
    er het woord bij, als "woord" en als "antwoord"."""
    woorden = json.loads((PAD / BESTAND[soort]).read_text(encoding="utf-8"))["woorden"]
    for w in woorden:
        if "gat" in w:
            w["woord"] = w["antwoord"] = gat_uit(w["gat"])[0]
    return woorden


def normaal(tekst):
    """Zo kijken we een getypt woord na: kleine letters, zonder spaties rond, ’ wordt '."""
    return " ".join((tekst or "").replace("’", "'").replace("‘", "'").lower().split())


def antwoorden(w):
    a = w["antwoord"]
    return [a] if isinstance(a, str) else list(a)


def juist(w):
    return antwoorden(w)[0]


def sleutelwoord(soort, w):
    """Waarmee een woord in de herhaalbak staat: het enkelvoud of het woord (lettergreep: het woord zelf)."""
    return w["antwoord"] if soort == "lg" else w["woord"]


def met_teken(tekst):
    """Een trema of een accent (knieën, café): dat typt een kind niet, het kiest (vraag 8)."""
    return any(not c.isascii() for c in tekst)


def _klinker(c):
    return c in KLINKERS


def verdubbel(woord):
    """bal → ball (een korte klank voor één medeklinker): None als dat niet past."""
    if len(woord) >= 2 and not _klinker(woord[-1]) and _klinker(woord[-2]) and \
            (len(woord) < 3 or not _klinker(woord[-3])) and woord[-1] not in "wxy":
        return woord + woord[-1]
    return None


def _fz(woord):
    return woord[:-1] + {"f": "v", "s": "z"}.get(woord[-1], woord[-1])


# ---- de foutmakers -----------------------------------------------------------------------------------------------

def _meervoud_fouten(w):
    woord, regel = w["woord"], w["regel"]
    uit = []

    def zet(vorm, code):
        uit.append((vorm, code))
    stam_en = {"s": "mv_s_en", "apostrof": "mv_apostrof", "f_v": "mv_f_v", "s_z": "mv_s_z", "open": "mv_open",
               "verdubbel": "mv_verdubbel", "eren": "mv_eren", "ie_ee": "mv_trema", "afwijkend": "mv_afwijkend"}
    zet(woord + "en", stam_en.get(regel, "sp_ander"))
    if regel == "en" and woord.endswith("s"):          # geen "fietss", wel "fietzen" (s → z te veel)
        zet(woord[:-1] + "zen", "sp_ander")
    if not (regel == "en" and woord.endswith("s")):
        zet(woord + "s", {"apostrof": "mv_apostrof", "eren": "mv_eren", "ie_ee": "mv_trema",
                          "afwijkend": "mv_afwijkend"}.get(regel, "mv_en_s"))
    if _klinker(woord[-1]):
        zet(woord + "'s", "mv_apostrof_e" if woord.endswith("e") else "sp_ander")
    if regel in ("en", "verdubbel", "open", "f_v", "s_z", "afwijkend") and verdubbel(woord):
        zet(verdubbel(woord) + "en", "mv_afwijkend" if regel == "afwijkend" else "mv_open")
    if regel in ("f_v", "s_z"):
        zet(_fz(woord) + "en", "mv_open")      # roozen, neeven: de lange klank met twee letters
    if regel == "ie_ee":
        zet(woord + "n", "mv_trema")           # knien
    if regel == "eren" and verdubbel(woord):
        zet(verdubbel(woord) + "en", "mv_eren")  # lammen
    # de typische fout vooraan (die komt in de foutenjager): autos, tante's, lammen, gatten
    typisch = {"apostrof": woord + "s", "eren": (verdubbel(woord) or "") + "en",
               "afwijkend": (verdubbel(woord) or "") + "en"}.get(regel)
    if regel == "s" and woord.endswith("e"):
        typisch = woord + "'s"
    uit.sort(key=lambda vc: vc[0] != typisch)
    return uit


def _verkleinwoord_fouten(w):
    woord, regel = w["woord"], w["regel"]
    uit = []
    code = {"je": "vk_je", "tje": "vk_tje", "pje": "vk_pje", "etje": "vk_etje", "kje": "vk_kje",
            "klinker": "vk_klinker", "onregelmatig": "vk_onregelmatig"}[regel]
    for einde in ("tje", "je", "pje") if regel in ("etje", "klinker") else ("je", "tje", "pje"):
        uit.append((woord + einde, code))
    if verdubbel(woord):
        uit.append((verdubbel(woord) + "etje", code))
    if regel in ("etje", "kje"):
        uit.append((woord + "etje", code))
    if regel == "klinker":
        uit.append((woord + "'tje", code))
    return uit


def _gat_van(w):
    """(begin, lengte, de juiste letters, de foute letters, code van de fout) van het gat in het woord."""
    grepen = w["lettergrepen"].split("-")
    g = min(w.get("greep", 0), len(grepen) - 1)
    regel = w["regel"]
    if regel == "gesloten":
        c = grepen[g][-1]
        begin = len("".join(grepen[:g + 1])) - 1
        return begin, 2, c + c, c, "lg_verdubbel"
    i = len(grepen) - 1 if regel == "vrije_klinker" else g
    begin = len("".join(grepen[:i])) + len(grepen[i]) - 1
    k = grepen[i][-1]
    lang = "ie" if k == "i" else k + k
    return begin, 1, k, lang, "lg_vrij" if regel == "vrije_klinker" else "lg_open"


def gatwoord(w):
    """("b_men", "o", ("o", "oo")): het woord met het gat, de juiste letters en de twee keuzes."""
    if "gat" in w:
        goed = _gat_delen(w["gat"])[1]
        _, gat_, keuzes, _ = gat_uit(w["gat"])
        return gat_, goed, keuzes
    begin, lengte, goed, fout, _ = _gat_van(w)
    woord = w["antwoord"]
    keuzes = tuple(sorted((goed, fout), key=len))
    return woord[:begin] + GAT + woord[begin + lengte:], goed, keuzes


def _lettergreep_fouten(w):
    begin, lengte, goed, fout, code = _gat_van(w)
    woord = w["antwoord"]
    uit = [(woord[:begin] + fout + woord[begin + lengte:], code)]
    if w["regel"] == "open":  # bommen: een korte klank gemaakt
        na = begin + 1
        if na < len(woord) and not _klinker(woord[na]):
            uit.append((woord[:na] + woord[na] + woord[na:], "lg_kort"))
    return uit


EL_CODE = {"d": "el_d_t", "t": "el_d_t", "b": "el_b_p", "p": "el_b_p", "g": "el_g_ch", "ch": "el_g_ch",
           "cht": "el_cht", "ds": "el_ds"}
VERLENG = ("d", "t", "b", "p", "g", "ch")   # bij deze regels helpt het verlengen (bij -cht en -ds niet)


def _eindletter_fouten(w):
    code = EL_CODE[w["regel"]] if w.get("verlengd") or w["regel"] in ("cht", "ds") else "el_woordbeeld"
    uit = [(gat_uit(w["gat"])[3], code)]
    if w["regel"] == "d":
        uit.append((w["woord"] + "t", "el_dt"))     # hondt: -dt hoort bij een werkwoord
    return uit


def _ei_au_fouten(w):
    return [(gat_uit(w["gat"])[3], "ei_woordbeeld")]


def _dk_code(w, vorm):
    if w["regel"] in ("voorvoegsel", "heid"):
        return "dk_" + w["regel"]
    if vorm.endswith(("ich", "ichs")):
        return "dk_ich"
    if vorm.endswith(("uk", "ug", "uks", "ugs")):
        return "dk_uk"
    return "dk_ig_lijk"


def _doffe_klank_fouten(w):
    fout = gat_uit(w["gat"])[3]
    uit = [(fout, _dk_code(w, fout))]
    if w.get("extra"):
        uit.append((w["extra"], _dk_code(w, w["extra"])))
    return uit


FOUTMAKER = {"mv": _meervoud_fouten, "vk": _verkleinwoord_fouten, "lg": _lettergreep_fouten,
             "el": _eindletter_fouten, "ei": _ei_au_fouten, "dk": _doffe_klank_fouten}


def foute_vormen(soort, w):
    """[(vorm, code)]: de foute vormen van dit woord (nooit een juiste, elk één keer)."""
    goed = {normaal(a) for a in antwoorden(w)}
    uit, gezien = [], set()
    for vorm, code in FOUTMAKER[soort](w):
        if normaal(vorm) not in goed and vorm not in gezien:
            gezien.add(vorm)
            uit.append((vorm, code))
    return uit


# ---- de denkfouten -------------------------------------------------------------------------------------------------

# wat het programma zegt na een eerste fout (verklapt het woord niet; hoogstens 2 regels)
DENKFOUT_TEKST = {
    "mv_s_en": "Eindigt het woord op -el, -em, -en, -er, -je of -e? Dan komt er -s, niet -en.",
    "mv_en_s": "Hier past -s niet: dit woord krijgt -en.",
    "mv_apostrof": "Eindigt het woord op a, o, u, i of y? Dan komt er een apostrof vóór de s.",
    "mv_apostrof_e": "Op een -e komt er gewoon -s, zonder apostrof.",
    "mv_verdubbel": "Je hoort een korte klank: verdubbel de medeklinker vóór -en.",
    "mv_open": "Splits in lettergrepen: staat de lange klank op het eind van een lettergreep, dan één letter.",
    "mv_f_v": "Vóór -en wordt de f een v.",
    "mv_s_z": "Vóór -en wordt de s hier een z.",
    "mv_eren": "Dit woord krijgt -eren in het meervoud.",
    "mv_trema": "Na -ie of -ee komt er -ën: het trema zegt dat je de e apart leest.",
    "mv_afwijkend": "Dit woord is een uitzondering: de klank verandert in het meervoud.",
    "vk_je": "Eindigt het woord op p, t, k, f, s, ch, g of d? Dan komt er alleen -je.",
    "vk_tje": "Na een klinker, een tweeklank of na l, n, r, w komt er -tje.",
    "vk_pje": "Een lange klank of een medeklinker + m: dan komt er -pje.",
    "vk_etje": "Een korte klank + l, m, n, r, ng of g: verdubbel de medeklinker en schrijf -etje.",
    "vk_kje": "Eindigt het woord op -ing zonder klemtoon? Dan wordt het -inkje.",
    "vk_klinker": "Eindigt het woord op a, o of u? Schrijf die klinker twee keer: -aatje, -ootje, -uutje.",
    "vk_onregelmatig": "Dit woord is een uitzondering: de klank wordt lang in het verkleinwoord.",
    "lg_open": "Staat de lange klank op het eind van een lettergreep (open)? Dan schrijf je één letter.",
    "lg_kort": "Je hoort een lange klank: dan verdubbel je de medeklinker niet.",
    "lg_verdubbel": "Je hoort een korte klank: verdubbel de medeklinker, dan is de lettergreep gesloten.",
    "lg_vrij": "Op het eind van een woord schrijf je de klank met één letter (zoals in auto).",
    "el_d_t": "Maak het woord langer (twee …, een …): hoor je dan een d of een t?",
    "el_dt": "-dt schrijf je alleen bij een werkwoord (hij vindt). Maak het woord langer.",
    "el_b_p": "Maak het woord langer (twee …): hoor je dan een b of een p?",
    "el_g_ch": "Maak het woord langer (twee …, wij …): hoor je dan een g of een ch?",
    "el_cht": "Na een korte klank en vóór een t schrijf je ch, nooit g.",
    "el_ds": "Denk aan het woord waar het van komt: hoor je daarin een d?",
    "el_woordbeeld": "Dit woord kan je niet langer maken: denk aan hoe het eruitziet (F1 = tip).",
    "ei_woordbeeld": "ei/ij en au/ou hoor je niet: het is een woordbeeld. Hoe ziet het woord eruit?",
    "dk_ig_lijk": "Klinkt het als -ug? Dan schrijf je -ig. Klinkt het als -luk? Dan -lijk.",
    "dk_uk": "De doffe klank schrijf je niet met een u: -ig, -lijk of -heid.",
    "dk_ich": "Op het eind van -ig schrijf je een g, geen ch (meer: -ige).",
    "dk_heid": "-heid schrijf je met ei en een d (meer dan één: -heden).",
    "dk_voorvoegsel": "be-, ge- en ver- schrijf je met een e, ook al klinkt het dof.",
}

DENKFOUTEN = {
    "mv_s_en": "-en gezet waar -s komt (tafelen)",
    "mv_en_s": "-s gezet waar -en komt (boeks)",
    "mv_apostrof": "de apostrof vergeten (autos)",
    "mv_apostrof_e": "een apostrof na -e (tante's)",
    "mv_verdubbel": "niet verdubbeld na een korte klank (balen)",
    "mv_open": "een lange klank met twee letters in een open lettergreep (boomen, roozen)",
    "mv_f_v": "f niet in v veranderd (briefen)",
    "mv_s_z": "s niet in z veranderd (huisen)",
    "mv_eren": "-eren vergeten (kinden)",
    "mv_trema": "het trema vergeten (knieen)",
    "mv_afwijkend": "een uitzondering gewoon gemaakt (stadden)",
    "vk_je": "-tje of -pje gezet waar -je komt (boektje)",
    "vk_tje": "-je gezet waar -tje komt (stoelje)",
    "vk_pje": "-tje gezet waar -pje komt (boomtje)",
    "vk_etje": "niet verdubbeld of geen -etje (baltje)",
    "vk_kje": "-ingetje of -ingje waar -inkje komt (koningje)",
    "vk_klinker": "de klinker niet verdubbeld (autotje)",
    "vk_onregelmatig": "een uitzondering gewoon gemaakt (schipje)",
    "lg_open": "twee klinkers in een open lettergreep (boomen)",
    "lg_kort": "verdubbeld na een lange klank (bommen voor bomen)",
    "lg_verdubbel": "niet verdubbeld na een korte klank (balen voor ballen)",
    "lg_vrij": "een vrije klinker verdubbeld (pianoo)",
    "el_d_t": "d en t aan het eind verwisseld (hont, kad)",
    "el_dt": "-dt aan het eind van een woord dat geen werkwoord is (hondt)",
    "el_b_p": "b en p aan het eind verwisseld (wep)",
    "el_g_ch": "g en ch aan het eind verwisseld (dach, lag voor lach)",
    "el_cht": "g in plaats van ch vóór de t (nagt)",
    "el_ds": "-ts in plaats van -ds (steets)",
    "el_woordbeeld": "een woord met ch dat je niet kan verlengen fout (pegh, tog)",
    "ei_woordbeeld": "ei/ij of au/ou verwisseld (trijn, auto als outo)",
    "dk_ig_lijk": "-ig en -lijk verwisseld (gezellijk, vriendelig)",
    "dk_uk": "de doffe klank met een u geschreven (prettug, moeiluk)",
    "dk_ich": "-ich in plaats van -ig (prettich)",
    "dk_heid": "-heid fout geschreven (waarhijd, waarheit)",
    "dk_voorvoegsel": "be-, ge- of ver- met een u geschreven (vurhaal)",
    "sp_ander": "het woord anders fout geschreven",
    "sp_woord": "in de foutenjager een goed woord aangewezen",
    "sp_splits": "lang en kort door elkaar bij het splitsen",
    "sp_verleng": "het woord niet juist langer gemaakt (de verlengstap)",
}


def diagnose(soort, w, getypt, gat=False):
    """(code, wat het programma zegt) bij een fout antwoord, of None als het juist is."""
    t = normaal(getypt)
    if gat:
        _, goed, _ = gatwoord(w)
        if t in (goed, normaal(w["antwoord"])):   # de letters, of het hele woord
            return None
        code = _gat_van(w)[4] if soort == "lg" else foute_vormen(soort, w)[0][1]
        return code, DENKFOUT_TEKST[code]
    if t in {normaal(a) for a in antwoorden(w)}:
        return None
    for vorm, code in foute_vormen(soort, w):
        if normaal(vorm) == t and code in DENKFOUT_TEKST:
            return code, DENKFOUT_TEKST[code]
    if soort == "mv" and w["regel"] == "apostrof" and t == normaal(juist(w)).replace("'", ""):
        return "mv_apostrof", DENKFOUT_TEKST["mv_apostrof"]
    return "sp_ander", "Nog niet juist. Zeg het woord hardop en denk aan de regel (F1 = tip)."


# ---- de regels: de uitleg, de tips en de leerstof ------------------------------------------------------------------

REGEL_UITLEG = {
    "mv": {
        "en": "meestal komt er -en achter het woord.",
        "s": "na -el, -em, -en, -er, -je en -e komt er -s.",
        "eren": "dit woord krijgt -eren (kind → kinderen, ei → eieren).",
        "verdubbel": "een korte klank: je verdubbelt de medeklinker (bal-len).",
        "open": "de lange klank staat op het eind van de lettergreep: één letter (bo-men).",
        "f_v": "vóór -en wordt de f een v.",
        "s_z": "vóór -en wordt de s een z.",
        "apostrof": "op a, o, u, i of y komt er 's (anders lees je een lange klank).",
        "ie_ee": "na -ie of -ee met de klemtoon komt er -ën, met een trema.",
        "afwijkend": "een uitzondering: de klank verandert. Leer het uit het hoofd.",
    },
    "vk": {
        "je": "op p, t, k, f, s, ch, g of d komt er -je.",
        "tje": "na een klinker, een tweeklank of l, n, r, w komt er -tje.",
        "pje": "na m (met een lange klank of een medeklinker ervoor) komt er -pje.",
        "etje": "een korte klank + l, m, n, r, ng of g: verdubbel en schrijf -etje.",
        "kje": "op -ing zonder klemtoon: -inkje.",
        "klinker": "op a, o of u: de klinker twee keer + -tje (autootje).",
        "onregelmatig": "een uitzondering: de klank wordt lang (schip → scheepje).",
    },
    "lg": {
        "open": "de lange klank staat op het eind van de lettergreep (open): één letter.",
        "gesloten": "een korte klank: verdubbel de medeklinker, dan is de lettergreep gesloten.",
        "vrije_klinker": "op het eind van een woord schrijf je de klank met één letter.",
    },
    "el": {
        "d": "maak het woord langer: je hoort een d, dus schrijf je een d.",
        "t": "maak het woord langer: je hoort een t, dus schrijf je een t.",
        "b": "maak het woord langer: je hoort een b, dus schrijf je een b.",
        "p": "maak het woord langer: je hoort een p, dus schrijf je een p.",
        "g": "maak het woord langer: je hoort een g, dus schrijf je een g.",
        "ch": "een woord met ch: onthoud hoe het eruitziet.",
        "cht": "na een korte klank en vóór een t schrijf je ch, nooit g.",
        "ds": "het komt van een woord met een d (avond, stede): -ds.",
    },
    "ei": {
        "ei": "met ei (de korte ei): een woordbeeld, onthoud het.",
        "ij": "met ij (de lange ij): een woordbeeld, onthoud het.",
        "au": "met au: een woordbeeld, onthoud het.",
        "ou": "met ou: een woordbeeld, onthoud het.",
    },
    "dk": {
        "ig": "het klinkt als -ug, maar je schrijft -ig.",
        "lijk": "het klinkt als -luk, maar je schrijft -lijk (met ij).",
        "heid": "het klinkt als -hut, maar je schrijft -heid.",
        "voorvoegsel": "be-, ge- en ver- schrijf je met een e, ook al klinkt het dof.",
    },
}

TIPS = {
    "mv": ["Zeg het woord hardop: hoor je -en of -s? Na -el, -em, -en, -er en -je: -s.",
           "Eindigt het op a, o, u, i of y? Dan 's. Een korte klank? Verdubbel. f en s worden v en z."],
    "vk": ["Kijk naar de laatste letter: p, t, k, f, s, ch, g, d → -je; een klank of l, n, r, w → -tje; m → -pje.",
           "Een korte klank + l, m, n, r of ng: verdubbel en -etje. Op a, o, u: -aatje, -ootje, -uutje."],
    "lg": ["Splits het woord in lettergrepen (klap het): bo-men, bal-len.",
           "Lange klank op het eind van de lettergreep: één letter. Korte klank: verdubbel de medeklinker."],
    "el": ["Maak het woord langer: twee honden, een ronde bal, wij lachen. Wat hoor je nu op het eind?",
           "Hoor je een d, dan schrijf je een d. Vóór een t (nacht, lucht) schrijf je altijd ch."],
    "ei": ["ei/ij en au/ou klinken hetzelfde: het is een woordbeeld. Hoe ziet het woord eruit?",
           "Ken je een woord uit dezelfde familie? Dat schrijf je met dezelfde letters (tijd, tijdens)."],
    "dk": ["Klinkt het als -ug? Schrijf -ig. Klinkt het als -luk? Schrijf -lijk. Als -hut? -heid.",
           "be-, ge- en ver- schrijf je altijd met een e: verhaal, begin, geluk."],
}

KOP = {"mv": "MEERVOUD", "vk": "VERKLEINWOORD", "lg": "OPEN EN GESLOTEN LETTERGREEP",
       "el": "D/T, B/P, CH/G AAN HET EIND", "ei": "EI/IJ, AU/OU", "dk": "DE DOFFE KLANK"}

SPIEKBRIEF = {
    "mv": [
        ("Meervoud: zo schrijf je het", "accent"), ("", ""),
        ("MEERVOUD", "accent"),
        ("  Meestal komt er -en.", ""), ("      boek → boeken, hond → honden", "dim"),
        ("  -s na -el, -em, -en, -er, -je en -e.", ""), ("      tafel → tafels, meisje → meisjes", "dim"),
        ("  Soms -eren.", ""), ("      kind → kinderen, ei → eieren", "dim"),
        ("  Een korte klank: verdubbel de medeklinker.", ""), ("      bal → ballen, kat → katten", "dim"),
        ("  Een lange klank, open: één letter.", ""), ("      boom → bomen, maan → manen", "dim"),
        ("  Vóór -en wordt f een v en s een z.", ""), ("      brief → brieven, huis → huizen", "dim"),
        ("  Op a, o, u, i of y: 's.", ""), ("      auto → auto's, baby → baby's", "dim"),
        ("  Op -ie of -ee (met klemtoon): -ën, met een trema.", ""), ("      knie → knieën, zee → zeeën", "dim"),
        ("  Uitzonderingen: leer ze uit het hoofd.", ""), ("      stad → steden, schip → schepen", "dim"),
    ],
    "vk": [
        ("Verkleinwoord: zo schrijf je het", "accent"), ("", ""),
        ("VERKLEINWOORD", "accent"),
        ("  Op p, t, k, f, s, ch, g of d: -je.", ""), ("      boek → boekje, hoed → hoedje", "dim"),
        ("  Na een klank of l, n, r, w: -tje.", ""), ("      stoel → stoeltje, ei → eitje", "dim"),
        ("  Na m: -pje.", ""), ("      boom → boompje, film → filmpje", "dim"),
        ("  Korte klank + l, m, n, r, ng: verdubbel, -etje.", ""), ("      bal → balletje, ring → ringetje", "dim"),
        ("  Op -ing zonder klemtoon: -inkje.", ""), ("      koning → koninkje", "dim"),
        ("  Op a, o of u: de klinker twee keer + -tje.", ""), ("      oma → omaatje, auto → autootje", "dim"),
        ("  Uitzonderingen: de klank wordt lang.", ""), ("      schip → scheepje, glas → glaasje", "dim"),
    ],
    "lg": [
        ("Open en gesloten lettergreep", "accent"), ("", ""),
        ("OPEN EN GESLOTEN LETTERGREEP", "accent"),
        ("  Splits het woord in lettergrepen (klap het).", ""), ("      bo-men, bal-len", "dim"),
        ("  Open: de lettergreep eindigt op een klank.", ""),
        ("  Een lange klank schrijf je dan met één letter.", ""),
        ("      boom → bo-men, ik maak → wij ma-ken", "dim"),
        ("  Gesloten: de lettergreep eindigt op een medeklinker.", ""),
        ("  Een korte klank: verdubbel de medeklinker.", ""),
        ("      bal → bal-len, ik zet → wij zet-ten", "dim"),
        ("  Op het eind van een woord: één letter.", ""), ("      piano, menu, ski", "dim"),
    ],
    "el": [
        ("d/t, b/p, ch/g aan het eind", "accent"), ("", ""),
        ("D/T, B/P, CH/G AAN HET EIND", "accent"),
        ("  Op het eind hoor je altijd een t, p of ch.", ""),
        ("  Maak het woord langer: dan hoor je wat je schrijft.", ""),
        ("      hond → twee honden: een d", "dim"),
        ("      web → twee webben: een b", "dim"),
        ("      dag → twee dagen: een g", "dim"),
        ("      rond → een ronde tafel, lach → wij lachen", "dim"),
        ("  Vóór een t na een korte klank: altijd ch.", ""),
        ("      nacht, lucht, echt", "dim"),
        ("  -dt alleen bij een werkwoord (hij vindt).", ""),
        ("  Van avond komt 's avonds: -ds.", ""),
    ],
    "ei": [
        ("ei/ij en au/ou", "accent"), ("", ""),
        ("EI/IJ, AU/OU", "accent"),
        ("  Je hoort het verschil niet: het is een woordbeeld.", ""),
        ("  Kijk goed hoe het woord eruitziet en onthoud het.", ""),
        ("  ei (de korte ei):", ""), ("      trein, klein, meisje, geheim", "dim"),
        ("  ij (de lange ij):", ""), ("      ijs, tijd, prijs, schrijven", "dim"),
        ("  au:", ""), ("      auto, saus, blauw, pauze", "dim"),
        ("  ou:", ""), ("      oud, goud, hout, vrouw", "dim"),
        ("  Dezelfde familie, dezelfde letters:", ""),
        ("      tijd, tijdens, tijdschrift", "dim"),
    ],
    "dk": [
        ("De doffe klank", "accent"), ("", ""),
        ("DE DOFFE KLANK", "accent"),
        ("  Een doffe klank klinkt als u, maar je schrijft:", ""),
        ("  -ig (het klinkt als -ug)", ""), ("      gezellig, prettig, handig", "dim"),
        ("  -lijk (het klinkt als -luk)", ""), ("      vriendelijk, moeilijk, eerlijk", "dim"),
        ("  -heid (het klinkt als -hut)", ""), ("      waarheid, gezondheid, vrijheid", "dim"),
        ("  be-, ge- en ver-: met een e", ""), ("      begin, geluk, verhaal", "dim"),
    ],
}


def uitleg(soort, w, vorm=None):
    """Na het nakijken: het juiste woord, met de regel."""
    regel = REGEL_UITLEG[soort][w["regel"]]
    if soort == "mv":
        return [f"{w['lidw']} {w['woord']} → de {' of '.join(antwoorden(w))}: {regel}"]
    if soort == "vk":
        return [f"{w['lidw']} {w['woord']} → het {juist(w)}: {regel}"]
    if soort == "el":
        lang = f" ({w['lang']} {w['verlengd']})" if w.get("verlengd") else ""
        return [f"{w['woord']}{lang}: {regel}"]
    if soort == "ei":
        familie = f" Familie: {w['familie']}." if w.get("familie") else ""
        return [f"{w['woord']}: {regel}{familie}"]
    if soort == "dk":
        return [f"{w['woord']}: {regel}"]
    return [f"{w['antwoord']} ({w['lettergrepen']}): {regel}"]


# ---- de stappen (de foutenjager en het splitsen) --------------------------------------------------------------------

def splits_opties(w):
    """De keuze bij het splitsen: (de opties, het nummer van de juiste). Lang of kort, met de lettergrepen."""
    grepen = w["lettergrepen"].split("-")
    g = min(w.get("greep", 0), len(grepen) - 1)
    begin, _, goed, _, _ = _gat_van(w)
    klank = w["antwoord"][begin] if w["regel"] == "open" else grepen[g][-2]
    if w["regel"] == "open":
        fout = grepen[:g] + [grepen[g] + grepen[g + 1][0]] + grepen[g + 1:]
        juist_, anders = f"{w['lettergrepen']}: een lange {klank}", f"{'-'.join(fout)}: een korte {klank}"
    else:
        fout = grepen[:g] + [grepen[g][:-1]] + grepen[g + 1:]
        juist_, anders = f"{w['lettergrepen']}: een korte {klank}", f"{'-'.join(fout)}: een lange {klank}"
    opties = sorted([juist_, anders], key=lambda o: "lange" not in o)
    return tuple(opties), opties.index(juist_)


def zin_met_fout(soort, w):
    """(de Zin met het fout geschreven woord, de plaats van dat woord, de foute vorm) of None (geen zin)."""
    if not w.get("zin"):
        return None
    fouten = [(v, c) for v, c in foute_vormen(soort, w) if not met_teken(v)]
    fouten.sort(key=lambda vc: vc[1] not in DENKFOUT_TEKST)   # een fout met een eigen regel eerst
    if not fouten:
        return None
    fout = fouten[0][0]
    woorden, plek = [], None
    for stuk in w["zin"].split():
        kern = stuk.rstrip(".,!?")
        rest = stuk[len(kern):]
        if plek is None and kern.lower() == juist(w).lower():
            plek, kern = len(woorden), (fout[:1].upper() + fout[1:] if kern[:1].isupper() else fout)
        woorden.append(Woord(kern))
        for teken in rest:
            woorden.append(Woord(teken, LT))
    if plek is None:
        return None
    return Zin(woorden, []), plek, fout


def stappen(v, direct=False):
    """De stappen van een vraag met invoer "spellingstappen". direct = meteen typen (Tab, of Moeilijk)."""
    d, soort = v.data, v.data["soort"]
    w = woord_van(soort, d["woord"])
    goed = tuple(normaal(a) for a in antwoorden(w))
    tips = tuple(TIPS[soort])
    if d["vorm"] == "foutenjager":
        typ = Stap("vorm", "typ", "Typ het woord juist.", juist=goed, uitleg=uitleg(soort, w)[0], tips=tips,
                   kop=KOP[soort], voor="")
        if direct:
            return [typ]
        return [Stap("woord", "woord", "Welk woord is fout geschreven?", juist=d["plek"],
                     uitleg=f"‘{d['fout']}’ is fout geschreven.", kop=KOP[soort],
                     tips=("Lees de zin woord per woord. Klopt elk woord met de regel?", TIPS[soort][0]),
                     sub="←→ en Enter, of klik op het woord."), typ]
    # het gat: eerst splitsen (de lettergreep) of verlengen (de eindletters), dan het gat
    gat_, letters, keuzes = gatwoord(w)
    typ = Stap("vorm", "typ", f"Typ wat er op de plaats van {GAT} komt: {' of '.join(keuzes)}?",
               juist=(letters, normaal(w["antwoord"])), uitleg=uitleg(soort, w)[0], tips=tips, kop=KOP[soort], voor=gat_)
    if direct:
        return [typ]
    if soort == "el":
        return [Stap("verleng", "typ", "Maak het woord langer. Wat hoor je dan op het eind?",
                     juist=(normaal(w["verlengd"]),), uitleg=f"{w['lang']} {w['verlengd']}.",
                     tips=(TIPS["el"][0], "Meer dan één (twee …), een … ervoor, of wij …"), kop=KOP[soort],
                     voor=w["lang"], sub=f"{w['lidw']} {gat_}".strip()), typ]
    opties, j = splits_opties(w)
    return [Stap("splits", "keuze", "Hoe splits je het woord? Hoor je een lange of een korte klank?", opties, j,
                 f"{w['lettergrepen']}.", tips=(TIPS["lg"][0], "Klap het woord: waar valt de klap?"), kop=KOP[soort],
                 sub=f"{w.get('basis', '')} → {w.get('doel', '')} {gat_}".strip(" →")), typ]


def nakijken_stap(stap, antwoord):
    if stap.soort in ("keuze", "woord"):
        return antwoord == stap.juist
    return normaal(antwoord) in stap.juist


def diagnose_stap(v, stap, antwoord):
    if nakijken_stap(stap, antwoord):
        return None
    d, soort = v.data, v.data["soort"]
    w = woord_van(soort, d["woord"])
    if stap.naam == "woord":
        return "sp_woord", "Dat woord is goed geschreven. Lees de zin nog eens, woord per woord."
    if stap.naam == "splits":
        return "sp_splits", "Klap het woord nog eens: hoor je de klank lang (aa, oo) of kort (a, o)?"
    if stap.naam == "verleng":
        return "sp_verleng", f"Nog niet juist. Maak het woord langer: {w['lang']} … (F1 = tip)."
    return diagnose(soort, w, antwoord, gat=d["vorm"] == "gat")


def kort(stap, v):
    """Wat er na een stap in het vak Stappen staat."""
    if stap.naam == "woord":
        return v.data["fout"]
    if stap.naam == "splits":
        return stap.opties[stap.juist].split(":")[0]
    if stap.naam == "verleng":
        return stap.uitleg.rstrip(".")
    return ""


# ---- de onderwerpen ----------------------------------------------------------------------------------------------

def woord_van(soort, sleutel):
    return next((w for w in lijst(soort) if sleutelwoord(soort, w) == sleutel), None)


def past(soort, w, p, vorm):
    """Kan dit woord deze vorm krijgen op dit niveau?"""
    if vorm == "kies":
        return True
    if vorm == "foutenjager":
        return bool(w.get("zin")) and not met_teken(juist(w)) and zin_met_fout(soort, w) is not None
    if met_teken(juist(w)):
        return False
    if vorm == "gat":
        return soort == "lg" or "gat" in w
    if soort == "el":   # typ: "twee honden → één …", "wij lachen → ik …"
        return w.get("lang") in ("twee", "wij") and bool(w.get("verlengd"))
    if soort in ("ei", "dk"):
        return False
    return soort != "lg" or bool(w.get("basis"))  # typ


def met_stap(soort, w):
    """Krijgt het gat eerst een stap (splitsen bij de lettergreep, verlengen bij de eindletters)?"""
    if soort == "lg":
        return w["regel"] != "vrije_klinker"
    return soort == "el" and bool(w.get("verlengd")) and w["regel"] in VERLENG


def zin_met_puntjes(w):
    """De zin met ___ op de plaats van het woord (de vraag bij kiezen), of None."""
    if not w.get("zin"):
        return None
    uit, klaar = [], False
    for stuk in w["zin"].split():
        kern = stuk.rstrip(".,!?")
        if not klaar and kern.lower() == juist(w).lower():
            stuk, klaar = "___" + stuk[len(kern):], True
        uit.append(stuk)
    return " ".join(uit) if klaar else None


class Spelling(Onderwerp):
    """De gemeenschappelijke basis: een woord uit de lijst, een vorm, de herhaalbak per woord."""
    soort = "mv"
    denkfouten = DENKFOUTEN

    def woorden(self, p):
        return [w for w in lijst(self.soort) if w["leerjaar"] <= p["max_leerjaar"]]

    def kies_onderwerp(self, gewichten, p, rng):
        ws = self.woorden(p)
        groepen = [f"{self.soort}/{sleutelwoord(self.soort, w)}" for w in ws]
        return {"onderwerp": rng.choices(groepen, weights=[gewichten.get(g, 1.0) for g in groepen], k=1)[0]}

    def maak_met(self, p, rng, data=None):
        groep = (data or {}).get("onderwerp") or ""
        w = woord_van(self.soort, groep.partition("/")[2]) if groep.startswith(self.soort + "/") else None
        if w is None:
            w = rng.choice(self.woorden(p))
        vormen = [f for f in p["vormen"] if past(self.soort, w, p, f)]
        if p.get("foutenjager_op_tien") and "foutenjager" in vormen and rng.random() < p["foutenjager_op_tien"] / 10:
            vorm = "foutenjager"
        else:
            vorm = rng.choice([f for f in vormen if f != "foutenjager"] or vormen)
        return self.vraag(w, vorm, p, rng)

    def vraag(self, w, vorm, p, rng):
        sw = sleutelwoord(self.soort, w)
        d = {"onderwerp": f"{self.soort}/{sw}", "soort": self.soort, "woord": sw, "vorm": vorm,
             "regel": w["regel"], "stap_voor_stap": bool(p.get("stap_voor_stap"))}
        sleutel = f"{self.id}:{d['onderwerp']}:{vorm}"
        goed = juist(w)
        if vorm == "kies":
            fout = [v for v, _ in foute_vormen(self.soort, w)]
            rng.shuffle(fout)
            opties = [goed] + fout[:3 if len(goed) < 12 else 2]
            tekst = self.kies_tekst(w)
            return Vraag(self.id, sleutel, tekst, goed, "", d, invoer="meerkeuze",
                         **{k: v for k, v in meerkeuze(opties, goed, rng).items() if k != "antwoord"})
        if vorm == "foutenjager":
            zin, plek, fout = zin_met_fout(self.soort, w)
            d.update(plek=plek, fout=fout)
            return Vraag(self.id, sleutel, zin.tekst, goed, "", d, invoer="spellingstappen", model=zin,
                         verwacht_tekst=goed)
        if vorm == "gat":
            gat_, letters, keuzes = gatwoord(w)
            if w.get("basis"):        # bomen of bommen: allebei een woord
                voor = f"{w['basis']} → {w['doel']} "
            else:                     # "de kra_": het lidwoord zegt welk woord (krab, geen krap)
                voor = f"{w['lidw']} " if w.get("lidw") else ""
            tekst = f"{voor}{gat_}  ({' of '.join(keuzes)}?)"
            if p.get("stap_voor_stap") and met_stap(self.soort, w):
                return Vraag(self.id, sleutel, tekst, letters, "", d, invoer="spellingstappen", verwacht_tekst=goed)
            return Vraag(self.id, sleutel, tekst, letters, "", d, invoer="spelling", verwacht_tekst=goed,
                         nadruk=(tekst.index(GAT),))
        return Vraag(self.id, sleutel, self.typ_tekst(w), goed, "", d, invoer="spelling")

    def onderwerp_van_sleutel(self, sleutel):
        delen = sleutel.split(":", 2)
        return delen[1] if len(delen) == 3 and delen[0] == self.id and delen[1].startswith(self.soort + "/") else None

    def w(self, v):
        return woord_van(self.soort, v.data["woord"])

    def lees_vraag(self, v, tekst):
        if v.invoer == "meerkeuze":
            return super().lees_vraag(v, tekst)
        return normaal(tekst) or None

    def nakijken(self, v, getal):
        if v.invoer == "meerkeuze":
            return getal == v.antwoord
        if v.data["vorm"] == "gat":  # de letters op de plaats van _, of het hele woord
            return normaal(getal) in (normaal(v.antwoord), normaal(self.w(v)["antwoord"]))
        return normaal(getal) in {normaal(a) for a in antwoorden(self.w(v))}

    def diagnose(self, v, getal):
        return diagnose(self.soort, self.w(v), getal, gat=v.data["vorm"] == "gat")

    def uitleg(self, v):
        return uitleg(self.soort, self.w(v))

    def tip(self, v):
        return TIPS[self.soort][0]

    def tips(self, v):
        return list(TIPS[self.soort])

    def spiekbrief(self):
        return SPIEKBRIEF[self.soort]

    def kop_op_spiekbrief(self, v):
        return KOP[self.soort]


class Meervoud(Spelling):
    id = "taal.spelling.meervoud"
    naam = "Meervoud"
    omschrijving = "-en, -s, 's, -eren, f/v en s/z, uitzonderingen"
    soort = "mv"

    def typ_tekst(self, w):
        return f"{w['lidw']} {w['woord']} → de"

    def kies_tekst(self, w):
        return f"Welke schrijfwijze is juist? Het meervoud van ‘{w['woord']}’:"


class Verkleinwoord(Spelling):
    id = "taal.spelling.verkleinwoord"
    naam = "Verkleinwoord"
    omschrijving = "-je, -tje, -pje, -etje, -kje, -ootje"
    soort = "vk"

    def typ_tekst(self, w):
        return f"{w['lidw']} {w['woord']} → het"

    def kies_tekst(self, w):
        return f"Welke schrijfwijze is juist? Het verkleinwoord van ‘{w['woord']}’:"


class Lettergreep(Spelling):
    id = "taal.spelling.lettergreep"
    naam = "Open en gesloten lettergreep"
    omschrijving = "bomen of bommen? verenkelen en verdubbelen"
    soort = "lg"

    def typ_tekst(self, w):
        return f"{w['basis']} → {w['doel']}"

    def kies_tekst(self, w):
        if w.get("basis"):  # poten en potten zijn allebei een woord: de vraag zegt welk
            return f"Welke schrijfwijze is juist? {w['basis']} → {w['doel']} …"
        return "Welke schrijfwijze is juist?"


class _MetGat(Spelling):
    """T3: een woord met een gat uit de lijst ("hon[d|t]"). Kiezen toont de zin met ___ waar het woord komt."""

    def kies_tekst(self, w):
        zin = zin_met_puntjes(w)
        return f"Welke schrijfwijze past? {zin}" if zin else "Welke schrijfwijze is juist?"


class Eindletters(_MetGat):
    id = "taal.spelling.eindletters"
    naam = "d/t, b/p, ch/g aan het eind"
    omschrijving = "maak het woord langer: hond → honden, web → webben"
    soort = "el"

    def typ_tekst(self, w):
        return f"twee {w['verlengd']} → één" if w["lang"] == "twee" else f"{w['lang']} {w['verlengd']} → ik"


class EiAu(_MetGat):
    id = "taal.spelling.ei_au"
    naam = "ei/ij, au/ou"
    omschrijving = "woordbeelden: trein of tijd, auto of oud"
    soort = "ei"


class DoffeKlank(_MetGat):
    id = "taal.spelling.doffe_klank"
    naam = "De doffe klank (-ig, -lijk)"
    omschrijving = "-ig, -lijk, -heid en be-, ge-, ver-"
    soort = "dk"


MEERVOUD = Meervoud()
VERKLEINWOORD = Verkleinwoord()
LETTERGREEP = Lettergreep()
EINDLETTERS = Eindletters()
EI_AU = EiAu()
DOFFE_KLANK = DoffeKlank()
