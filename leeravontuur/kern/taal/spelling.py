"""Taal › Spelling (T2, 0.56.0): Meervoud, Verkleinwoord, Open en gesloten lettergreep.
T3 (0.57.0): d/t, b/p, ch/g aan het eind (met de verlengstap), ei/ij en au/ou, de doffe klank (-ig, -lijk).
T4 (0.58.0): Hoofdletters en leestekens, Trema, apostrof, koppelteken (met het accent en de afkortingen), Leenwoorden.

De woorden komen uit een lijst per onderwerp (inhoud/taal/spelling/*.json), elk met zijn regel en het leerjaar
(de ontwikkelaar 9/12, vraag 3: Claude schrijft de lijsten, de ontwikkelaar kijkt ze na). Vier vormen (vraag 4):
- typ:          "het boek → de …": het hele woord typen (het gewone antwoordvak, invoer "spelling");
- gat:          "b_men (o of oo?)": de letters typen die ontbreken (alleen bij de lettergreep);
- kies:         welke schrijfwijze is juist? (meerkeuze; een woord met een trema komt alleen hier, vraag 8);
- foutenjager:  een zin met één fout geschreven woord: aanwijzen, dan juist typen (invoer "spellingstappen").
Bij de lettergreep op Makkelijk en Normaal eerst een stap: lange of korte klank, hoe splits je? (vraag 6).

De foutmakers: per regel de foute vormen die een kind schrijft (autos, briefen, boomen, baltje …), elk met een
denkfout. Dezelfde lijst geeft de foute keuzes bij "kies" en de diagnose van een getypt antwoord.
Het groepje van de herhaalbak is het woord zelf, met het onderwerp ervoor ("mv/stad", vraag 5).

Vanaf T3 staat een woord met een gat zo in de lijst: "tr[ei|ij]n" (de eerste keuze is juist). Daaruit volgen het
woord, het gat ("tr_n"), de keuzes en de foute vorm ("trijn"): zie gat_uit. Vanaf T4 mogen er meer foute keuzes
zijn: "ca[deau|do]", of een woord zonder gat met zijn fouten: {"woord": "zee-egel", "fouten": {"zeeëgel": code}}.
Hoofdletters en leestekens (T4) heeft zinnen in plaats van woorden: zie het blok "Hoofdletters en leestekens".
"""

import json
import re
from functools import lru_cache
from pathlib import Path

from .. import licht
from .. import onthouden_les as OL
from ..modellen import meerkeuze
from ..onderwerp import Onderwerp, Vraag
from ..werkwijze import hoofdletter
from . import spelling_les as SL
from . import zinnen_les as ZL
from .werkwoorden import Stap, getypt_woord
from .zinnen import LT, Woord, Zin

PAD = Path(__file__).resolve().parent.parent.parent / "inhoud" / "taal" / "spelling"
BESTAND = {"mv": "meervoud.json", "vk": "verkleinwoord.json", "lg": "lettergreep.json",
           "el": "eindletters.json", "ei": "ei_au.json", "dk": "doffe_klank.json",
           "hl": "hoofdletters.json", "tk": "tekens.json", "lw": "leenwoorden.json"}
KLINKERS = "aeiou"
GAT = "_"
VORMEN = ("typ", "gat", "kies", "foutenjager", "hoofdletters", "leesteken")
# Zonder UTF-8 (ASCII-modus, terminal/tekens.py) wordt ë een e: dan zijn de keuzes bij een woord met een trema of een
# accent gelijk. Het scherm zet dit aan; zulke woorden komen dan niet (T4). De kern kent de terminal niet.
ZONDER_TEKENS = False


def _gat_delen(markup):
    """"tr[ei|ij]n" → ("tr", "ei", ["ij"], "n"); "ca[deau|do|doo]" → ("ca", "deau", ["do", "doo"], "")."""
    voor, _, rest = markup.partition("[")
    keuzes, _, na = rest.partition("]")
    goed, *fout = keuzes.split("|")
    return voor, goed, fout, na


def gat_uit(markup):
    """"tr[ei|ij]n" → ("trein", "tr_n", ("ei", "ij"), "trijn"): het woord, het gat, de keuzes (op volgorde van het
    alfabet, zodat de volgorde niets verklapt) en de (eerste) foute vorm."""
    voor, goed, fout, na = _gat_delen(markup)
    return voor + goed + na, voor + GAT + na, tuple(sorted((goed, *fout))), voor + fout[0] + na


def gat_fouten(markup):
    """Alle foute vormen van een gat: "ca[deau|do|doo]" → ["cado", "cadoo"]."""
    voor, _, fout, na = _gat_delen(markup)
    return [voor + f + na for f in fout]


@lru_cache(maxsize=None)
def lijst(soort):
    """De woorden van een onderwerp ("mv", "vk", "lg", "el", "ei", "dk"). Een woord met een gat ("hon[d|t]") krijgt
    er het woord bij, als "woord" en als "antwoord"."""
    woorden = json.loads((PAD / BESTAND[soort]).read_text(encoding="utf-8"))["woorden"]
    for w in woorden:
        if "gat" in w:
            w["woord"] = w["antwoord"] = gat_uit(w["gat"])[0]
        elif "woord" in w and "antwoord" not in w:   # T4: een woord zonder gat, met zijn fouten (zee-egel)
            w["antwoord"] = w["woord"]
    return woorden


@lru_cache(maxsize=None)
def afkortingen():
    """De afkortingen uit de lijst (bv., enz.): daar hoort de punt bij het woord."""
    return {a.lower() for w in lijst("tk") if w["regel"] == "afkorting" for a in antwoorden(w)}


def normaal(tekst):
    """Zo kijken we een getypt woord na: kleine letters, zonder spaties rond, ’ wordt '. Een punt op het einde telt niet, behalve bij
    een afkorting: een uit de lijst (bv.) of een met nog een punt (t.v.)."""
    t = " ".join((tekst or "").replace("’", "'").replace("‘", "'").lower().split())
    kaal = getypt_woord(t)
    return t if "." in kaal or t in afkortingen() else kaal


def antwoorden(w):
    a = w["antwoord"]
    return [a] if isinstance(a, str) else list(a)


def juist(w):
    return antwoorden(w)[0]


def sleutelwoord(soort, w):
    """Waarmee een woord in de herhaalbak staat: het enkelvoud of het woord (lettergreep: het woord zelf); een zin
    (hoofdletters en leestekens) met zijn id."""
    if "id" in w:
        return w["id"]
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


def gatvraag(w):
    """"de kra_  (b of p?)": het lidwoord zegt welk woord."""
    gat_, _, keuzes = gatwoord(w)
    return f"{w.get('lidw', '')} {gat_}  ({' of '.join(keuzes)}?)".strip()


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


# T4: de code van een foute vorm bij Trema, apostrof, koppelteken (per regel)
TK_CODE = {"bezit_apostrof": "ap_vergeten", "bezit_s": "ap_overal", "bezit_sklank": "ap_s_klank",
           "weglating": "ap_weglating", "accent": "ac_vergeten", "trema": "tr_vergeten", "koppelteken": "kt_vergeten",
           "aardrijkskunde": "kt_naam", "afkorting": "af_punt", "initiaal": "af_initiaal", "letterwoord": "af_letterwoord"}


def _tekens_fouten(w):
    code = TK_CODE[w["regel"]]
    uit = [(v, code) for v in gat_fouten(w["gat"])] if "gat" in w else []
    return uit + list(w.get("fouten", {}).items())


def _leenwoord_fouten(w):
    """De foute vorm die kinderen het meest schrijven eerst (kado), dan die van het gat (cado)."""
    return list(w.get("fouten", {}).items()) + [(v, "lw_klank") for v in gat_fouten(w["gat"])]


FOUTMAKER = {"mv": _meervoud_fouten, "vk": _verkleinwoord_fouten, "lg": _lettergreep_fouten,
             "el": _eindletter_fouten, "ei": _ei_au_fouten, "dk": _doffe_klank_fouten,
             "tk": _tekens_fouten, "lw": _leenwoord_fouten}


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
    "mv_afwijkend": "Dit woord is een uitzondering: het volgt de gewone regel niet.",
    "vk_je": "Eindigt het woord op p, t, k, f, s, ch, g of d? Dan komt er alleen -je.",
    "vk_tje": "Na een klinker, een tweeklank of na l, n, r, w komt er -tje.",
    "vk_pje": "Een lange klank of een medeklinker + m: dan komt er -pje.",
    "vk_etje": "Een korte klank + l, m, n, r, ng of g: verdubbel de medeklinker en schrijf -etje.",
    "vk_kje": "Eindigt het woord op -ing, met de klemtoon net ervoor (be-lo-ning)? Dan wordt het -inkje.",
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
    "ap_vergeten": "Eindigt de naam op a, i, o, u of y? Dan komt er een apostrof vóór de s.",
    "ap_overal": "Na een gewone medeklinker of een -e komt er alleen -s, zonder apostrof.",
    "ap_s_klank": "Eindigt de naam op een s-klank (s, x, z)? Dan alleen een apostrof, geen s erbij.",
    "ap_weglating": "Hier valt een stuk weg ('s = des, 'n = een): dat toont de apostrof.",
    "ac_vergeten": "Hier hoort een accent: het toont de klemtoon of hoe je de klinker uitspreekt.",
    "tr_vergeten": "Lees je de twee klinkers apart? Dan zet je een trema op de tweede.",
    "tr_koppel": "Het is een samenstelling (twee woorden): dan een koppelteken, geen trema.",
    "kt_vergeten": "Twee klinkers botsen in een samenstelling: zet er een koppelteken tussen.",
    "kt_naam": "Een samengestelde naam van een streek of plaats krijgt een koppelteken.",
    "af_punt": "Een afkorting die je voluit leest, krijgt een punt (of punten).",
    "af_initiaal": "Spreek je elke letter uit (tee-vee)? Dan schrijf je het zonder punten.",
    "af_letterwoord": "Lees je het als één woord? Dan schrijf je het zonder punten.",
    "lw_klank": "Dit woord komt uit een andere taal: je schrijft het niet zoals je het hoort (F1 = tip).",
    "hl_begin": "Het eerste woord van een zin krijgt altijd een hoofdletter.",
    "hl_vergeten": "Er ontbreekt nog een hoofdletter: zoek de namen in de zin.",
    "hl_afleiding": "Een woord dat van een land of een stad komt (Belgisch, Fransen), krijgt een hoofdletter.",
    "hl_dag_maand": "Dagen, maanden en seizoenen schrijf je klein (maandag, mei, de zomer).",
    "hl_richting": "Een windrichting (naar het noorden) schrijf je klein.",
    "hl_klein": "Er staat een hoofdletter op een woord dat geen naam is.",
    "lt_einde": "Lees de zin hardop: is het een vraag, een uitroep of een gewone zin?",
    "lt_komma": "Een opsomming, of twee zinnen na elkaar? Daar hoort een komma.",
    "lt_komma_en": "Vóór en staat in een opsomming geen komma.",
    "lt_dubbele_punt": "Volgt er een opsomming of wat iemand zegt? Dan een dubbele punt.",
    "lt_geen": "Lees de zin hardop: rust je hier echt? Dan pas een leesteken.",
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
    "ap_vergeten": "de apostrof vergeten bij bezit (Milas)",
    "ap_overal": "een apostrof waar alleen -s komt (Bram's)",
    "ap_s_klank": "'s na een s-klank (Kees's)",
    "ap_weglating": "de apostrof vergeten bij weglating (s avonds, zon)",
    "ac_vergeten": "het accent vergeten of verkeerd (een voor één, cafe)",
    "tr_vergeten": "het trema vergeten (ruine, ideeen)",
    "tr_koppel": "een trema in een samenstelling (zeeëgel)",
    "kt_vergeten": "het koppelteken vergeten (zeeegel)",
    "kt_naam": "het koppelteken vergeten in een naam (Oostvlaanderen)",
    "af_punt": "de punt vergeten bij een afkorting (bv, enz)",
    "af_initiaal": "punten in een initiaalwoord (t.v.)",
    "af_letterwoord": "punten in een letterwoord (N.A.V.O.)",
    "lw_klank": "een leenwoord geschreven zoals je het hoort (kado, sjoffeur)",
    "hl_begin": "geen hoofdletter aan het begin van de zin",
    "hl_vergeten": "een hoofdletter vergeten bij een naam (antwerpen)",
    "hl_afleiding": "een hoofdletter vergeten bij een afleiding (belgische)",
    "hl_dag_maand": "een hoofdletter bij een dag, maand of seizoen (Maandag)",
    "hl_richting": "een hoofdletter bij een windrichting (naar het Noorden)",
    "hl_klein": "een hoofdletter bij een woord dat geen naam is",
    "lt_einde": "het verkeerde teken op het eind van de zin (. ? !)",
    "lt_komma": "de komma vergeten (opsomming, twee zinnen)",
    "lt_komma_en": "een komma vóór en in een opsomming",
    "lt_dubbele_punt": "de dubbele punt vergeten (vóór een opsomming of wat iemand zegt)",
    "lt_geen": "een leesteken waar geen hoort",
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
    if soort == "lw":       # een leenwoord: elke fout is "zoals je het hoort"
        return "lw_klank", DENKFOUT_TEKST["lw_klank"]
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
        "afwijkend": "een uitzondering: dit woord volgt de gewone regel niet. Leer het uit het hoofd.",
    },
    "vk": {
        "je": "op p, t, k, f, s, ch, g of d komt er -je.",
        "tje": "na een klinker, een tweeklank of l, n, r, w komt er -tje.",
        "pje": "na m (met een lange klank of een medeklinker ervoor) komt er -pje.",
        "etje": "een korte klank + l, m, n, r, ng of g: verdubbel en schrijf -etje.",
        "kje": "op -ing, met de klemtoon net ervoor (be-lo-ning): -inkje.",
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
        "ei": "met ei (de korte ei). Kijk er goed naar en schrijf het een paar keer.",
        "ij": "met ij (de lange ij). Kijk er goed naar en schrijf het een paar keer.",
        "au": "met au. Kijk er goed naar en schrijf het een paar keer.",
        "ou": "met ou. Kijk er goed naar en schrijf het een paar keer.",
    },
    "dk": {
        "ig": "het klinkt als -ug, maar je schrijft -ig.",
        "lijk": "het klinkt als -luk, maar je schrijft -lijk (met ij).",
        "heid": "het klinkt als -hut, maar je schrijft -heid.",
        "voorvoegsel": "be-, ge- en ver- schrijf je met een e, ook al klinkt het dof.",
    },
    "tk": {
        "bezit_apostrof": "de naam eindigt op a, i, o, u of y: een apostrof vóór de s.",
        "bezit_s": "na een medeklinker of een -e: alleen -s, zonder apostrof.",
        "bezit_sklank": "de naam eindigt op een s-klank: alleen een apostrof.",
        "weglating": "er valt een stuk weg ('s = des, zo'n = zo een): een apostrof.",
        "accent": "een accent toont de klemtoon of hoe je de klinker uitspreekt.",
        "trema": "de twee klinkers lees je apart: een trema op de tweede.",
        "koppelteken": "twee klinkers botsen in een samenstelling: een koppelteken.",
        "aardrijkskunde": "een samengestelde naam van een streek of plaats: een koppelteken.",
        "afkorting": "je leest het voluit: een afkorting met een punt.",
        "initiaal": "je spreekt elke letter uit: zonder punten.",
        "letterwoord": "je leest het als één woord: zonder punten.",
    },
    "lw": {
        "a_open": "in een vreemd woord schrijf je de lange a in een open lettergreep met één a.",
        "i": "de ie-klank schrijf je in dit vreemde woord met één i.",
        "eum": "het eind -eum komt uit het Latijn.",
        "ium": "het eind -ium komt uit het Latijn.",
        "c_s": "de c klinkt als s vóór e, i en y.",
        "c_k": "de c klinkt als k vóór a, o, u en een medeklinker.",
        "cc_k": "cc klinkt hier als k.",
        "cc_ks": "cc klinkt als ks vóór e en i.",
        "x": "de ks-klank schrijf je met een x.",
        "tie": "-tie klinkt als -sie of -tsie: je schrijft -tie.",
        "ch_sj": "een Frans woord: de sj-klank schrijf je ch.",
        "ge_zj": "een Frans woord: de zj-klank op het eind schrijf je -ge.",
        "j_zj": "een Frans woord: de zj-klank vooraan schrijf je j.",
        "th": "een woord uit het Grieks: met th.",
        "q": "de kw-klank (of k) schrijf je met qu.",
        "er": "een Frans woord: de ee-klank op het eind schrijf je -er.",
        "e_accent": "een Frans woord: de ee-klank op het eind schrijf je é.",
        "eau": "een Frans woord: de o-klank op het eind schrijf je eau.",
        "ou_oe": "een Frans woord: de oe-klank schrijf je ou.",
        "y": "een Engels woord: de ie-klank op het eind schrijf je y.",
        "teit": "het eind klinkt als -tijt, maar je schrijft -teit.",
        "isch": "het eind -isch klinkt als -ies.",
        "air": "het eind -air klinkt als -èr.",
        "iaal": "het eind schrijf je -iaal.",
        "eaal": "het eind schrijf je -eaal.",
        "ueel": "het eind schrijf je -ueel.",
        "ieel": "het eind schrijf je -ieel.",
        "grieks": "een woord uit het Latijn of Grieks: je schrijft het zoals het daar komt.",
    },
}

TIPS = {
    "mv": ["Zeg het woord hardop: hoor je -en of -s? Na -el, -em, -en, -er en -je: -s.",
           "Eindigt het op a, o, u, i of y? Dan 's. Een korte klank? Verdubbel. f en s worden v en z."],
    "vk": ["Kijk naar de laatste letter: p, t, k, f, s, ch, g, d → -je; een klank of l, n, r, w → -tje; m → -pje.",
           "Een korte klank + l, m, n, r of ng: verdubbel en -etje. Op a, o, u: -aatje, -ootje, -uutje."],
    "lg": ["Splits het woord in lettergrepen (klap het): pa-len, rok-ken.",
           "Lange klank op het eind van de lettergreep: één letter. Korte klank: verdubbel de medeklinker."],
    "el": ["Maak het woord langer: twee woorden, een wilde storm, wij juichen. Wat hoor je nu op het eind?",
           "Hoor je een d, dan schrijf je een d. Vóór een t (licht, zicht) schrijf je altijd ch."],
    "ei": ["ei/ij en au/ou klinken hetzelfde: het is een woordbeeld. Hoe ziet het woord eruit?",
           "Ken je een woord uit dezelfde familie? Dat schrijf je met dezelfde letters (rijk, rijkdom)."],
    "dk": ["Klinkt het als -ug? Schrijf -ig. Klinkt het als -luk? Schrijf -lijk. Als -hut? -heid.",
           "be-, ge- en ver- schrijf je altijd met een e: bedanken, gebak, verdriet."],
    "tk": ["Bezit: op a, i, o, u, y 's (Nora's); anders -s (Jans); op een s-klank alleen ' (Klaas').",
           "Klinkers apart lezen: trema (egoïst). Samenstelling: koppelteken (foto-album). Afkorting: punt (vb.)."],
    "lw": ["Dit woord komt uit een andere taal: je schrijft het niet zoals je het hoort. Hoe ziet het eruit?",
           "Frans: o = eau, oe = ou, sj = ch, zj = ge of j. Engels: ie = y. Grieks: th."],
    "hl": ["Een hoofdletter krijgen: het eerste woord en namen (mensen, plaatsen, landen, feesten, talen …).",
           "Klein blijven: dagen, maanden, seizoenen en windrichtingen. Lees de zin hardop voor . ? !"],
}

KOP = {"mv": "MEERVOUD", "vk": "VERKLEINWOORD", "lg": "OPEN EN GESLOTEN LETTERGREEP",
       "el": "D/T, B/P, CH/G AAN HET EIND", "ei": "EI/IJ, AU/OU", "dk": "DE DOFFE KLANK",
       "hl": "HOOFDLETTERS", "tk": "APOSTROF", "lw": "LEENWOORDEN"}  # het kopje waar de Leerstof opent

# hoe de regel van een woord op het blad begint (kern/licht.py); een regel die er niet bij staat, heeft geen eigen plaats op het blad
REGEL_OP_BLAD = {
    "mv": {"en": "Meestal", "s": "-s na", "eren": "Soms", "verdubbel": "Een korte klank", "open": "Een lange klank", "f_v": "Vóór -en",
           "s_z": "Vóór -en", "apostrof": "Op a, o", "ie_ee": "Op -ie", "afwijkend": "Uitzonderingen"},
    "vk": {"je": "Op p, t", "tje": "Na een klank", "pje": "Na m", "etje": "Korte klank", "kje": "Op -ing", "klinker": "Op a, o",
           "onregelmatig": "Uitzonderingen"},
    "lg": {"open": ("Open:", "Een lange klank"), "gesloten": ("Gesloten:", "Een korte klank"), "vrije_klinker": "Op het eind"},
    "el": {**dict.fromkeys(("d", "t", "b", "p", "g"), "Maak het woord langer"), "cht": "Vóór een t", "ds": "Komt het"},
    "ei": {"ei": "ei (", "ij": "ij (", "au": "au:", "ou": "ou:"},
    "dk": {"ig": "-ig", "lijk": "-lijk", "heid": "-heid", "voorvoegsel": "be-"},
    "tk": {"bezit_apostrof": "Bezit op", "bezit_s": "Bezit op iets", "bezit_sklank": "Bezit op een", "weglating": "Er valt iets",
           "accent": "Klemtoon", "trema": "Klinkers apart", "koppelteken": "Klinkers botsen", "aardrijkskunde": "Naam uit",
           "afkorting": "Voluit", "initiaal": "Letter per letter", "letterwoord": "Als woord"},
    "lw": {"a_open": "lange a", "er": "ee als", "e_accent": "ee als", "c_s": "s als c", "c_k": "k als c", "cc_k": "k als c", "cc_ks": "ks als", "x": "ks als", "ch_sj": "sj als", "ge_zj": "zj als",
           "j_zj": "zj als", "eau": "o als eau", "ou_oe": "oe als", "i": "ie als", "y": "ie als", "th": "t als th", "q": "kw als",
           **dict.fromkeys(("tie", "teit", "eum", "ium"), "-tie"), **dict.fromkeys(("isch", "air", "ieel", "iaal", "eaal", "ueel"), "-isch")},
}
# Bij deze onderwerpen moet het kind met de regel nog zelf iets doen. Bij de andere is de regel al het antwoord (ei of ij, d of t).
REGEL_IS_HULP = ("mv", "vk", "tk")

SPIEKBRIEF = {
    "mv": [
        ("Meervoud: zo schrijf je het", "accent"), ("", ""),
        ("MEERVOUD", "accent"),
        ("  Meestal komt er -en.", ""), ("      vork → vorken, bank → banken", "dim"),
        ("  -s na -el, -em, -en, -er, -je en -e.", ""), ("      beker → bekers, nichtje → nichtjes", "dim"),
        ("  Soms -eren.", ""), ("      kalf → kalveren, rad → raderen", "dim"),
        ("  Een korte klank: verdubbel de medeklinker.", ""), ("      mok → mokken, dop → doppen", "dim"),
        ("  Een lange klank, open: één letter.", ""), ("      naam → namen, boon → bonen", "dim"),
        ("  Vóór -en wordt f een v en s een z.", ""), ("      dief → dieven, buis → buizen", "dim"),
        ("  Op a, o, u, i of y: 's.", ""), ("      pizza → pizza's, lolly → lolly's", "dim"),
        ("  Op -ie of -ee (met klemtoon): -ën, met een trema.", ""), ("      kopie → kopieën, slee → sleeën", "dim"),
        ("  Uitzonderingen: leer ze uit het hoofd.", ""), ("      gebrek → gebreken, bevel → bevelen", "dim"),
    ],
    "vk": [
        ("Verkleinwoord: zo schrijf je het", "accent"), ("", ""),
        ("VERKLEINWOORD", "accent"),
        ("  Op p, t, k, f, s, ch, g of d: -je.", ""), ("      lip → lipje, kleed → kleedje", "dim"),
        ("  Na een klank of l, n, r, w: -tje.", ""), ("      vuur → vuurtje, zee → zeetje", "dim"),
        ("  Na m: -pje.", ""), ("      naam → naampje, helm → helmpje", "dim"),
        ("  Korte klank + l, m, n, r, ng: verdubbel, -etje.", ""), ("      pil → pilletje, kom → kommetje", "dim"),
        ("  Op -ing, met de klemtoon net ervoor: -inkje.", ""), ("      beloning → beloninkje (maar: tekeningetje)", "dim"),
        ("  Op a, o of u: de klinker twee keer + -tje.", ""), ("      lama → lamaatje, euro → eurootje", "dim"),
        ("  Uitzonderingen: de klank wordt lang.", ""), ("      lot → lootje", "dim"),
    ],
    "lg": [
        ("Open en gesloten lettergreep", "accent"), ("", ""),
        ("OPEN EN GESLOTEN LETTERGREEP", "accent"),
        ("  Splits het woord in lettergrepen (klap het).", ""), ("      pa-len, rok-ken", "dim"),
        ("  Open: de lettergreep eindigt op een klank.", ""),
        ("  Een lange klank schrijf je dan met één letter.", ""),
        ("      naam → na-men, ik neem → wij ne-men", "dim"),
        ("  Gesloten: de lettergreep eindigt op een medeklinker.", ""),
        ("  Een korte klank: verdubbel de medeklinker.", ""),
        ("      pet → pet-ten, ik bel → wij bel-len", "dim"),
        ("  Op het eind van een woord: één letter.", ""), ("      lama, mango, euro", "dim"),
    ],
    "el": [
        ("d/t, b/p, ch/g aan het eind", "accent"), ("", ""),
        ("D/T, B/P, CH/G AAN HET EIND", "accent"),
        ("  Op het eind hoor je altijd een t, p of ch.", ""),
        ("  Maak het woord langer: dan hoor je wat je schrijft.", ""),
        ("      woord → twee woorden: een d", "dim"),
        ("      rob → twee robben: een b", "dim"),
        ("      ploeg → twee ploegen: een g", "dim"),
        ("      wild → een wilde storm, juich → wij juichen", "dim"),
        ("  Vóór een t na een korte klank: altijd ch.", ""),
        ("      licht, zicht, plicht", "dim"),
        ("  -dt alleen bij een werkwoord (hij vindt).", ""),
        ("  Komt het van een woord met een d? Dan -ds.", ""),
        ("      iemand → iemands fiets", "dim"),
    ],
    "ei": [
        ("ei/ij en au/ou", "accent"), ("", ""),
        ("EI/IJ, AU/OU", "accent"),
        ("  Je hoort het verschil niet: het is een woordbeeld.", ""),
        ("  Kijk goed hoe het woord eruitziet en onthoud het.", ""),
        ("  ei (de korte ei):", ""), ("      keizer, dweil, steil, eis", "dim"),
        ("  ij (de lange ij):", ""), ("      wijn, rijk, dijk, strijken", "dim"),
        ("  au:", ""), ("      rauw, sauna, miauwen, gauw", "dim"),
        ("  ou:", ""), ("      vouwen, stout, zouden", "dim"),
        ("  Dezelfde familie, dezelfde letters:", ""),
        ("      rijk, rijkdom, rijker", "dim"),
    ],
    "dk": [
        ("De doffe klank", "accent"), ("", ""),
        ("DE DOFFE KLANK", "accent"),
        ("  Een doffe klank klinkt als u, maar je schrijft:", ""),
        ("  -ig (het klinkt als -ug)", ""), ("      koppig, vlijtig, plezierig", "dim"),
        ("  -lijk (het klinkt als -luk)", ""), ("      vreselijk, eigenlijk, smakelijk", "dim"),
        ("  -heid (het klinkt als -hut)", ""), ("      eenheid, dankbaarheid, netheid", "dim"),
        ("  be-, ge- en ver-: met een e", ""), ("      bedanken, gebak, verdriet", "dim"),
    ],
    "hl": [
        ("Hoofdletters en leestekens", "accent"), ("", ""),
        ("HOOFDLETTERS", "accent"),
        ("  Het eerste woord van een zin.", ""),
        ("  Namen: mensen, dieren, plaatsen, landen, rivieren.", ""), ("      Noor, Hasselt, de Leie", "dim"),
        ("  Feestdagen, talen, titels.", ""), ("      Moederdag, het Italiaans, De gouden sleutel", "dim"),
        ("  Afleidingen van landen en steden.", ""), ("      Spaanse, de Italianen", "dim"),
        ("  Klein: dagen, maanden, seizoenen, windrichtingen.", ""),
        ("      donderdag, oktober, de winter, naar het westen", "dim"),
        ("LEESTEKENS", "accent"),
        ("  . een gewone zin   ? een vraag   ! een uitroep", ""),
        ("  , in een opsomming (niet vóór en) en tussen 2 zinnen", ""),
        ("  : vóór een opsomming of vóór wat iemand zegt", ""),
    ],
    "tk": [
        ("Trema, apostrof, koppelteken", "accent"), ("", ""),
        ("APOSTROF", "accent"),
        ("  Bezit op a, i, o, u, y: 's.          Nora's jas", ""),
        ("  Bezit op iets anders: alleen -s.     Jans fiets", ""),
        ("  Bezit op een s-klank: alleen '.      Klaas' fiets", ""),
        ("  Er valt iets weg: een apostrof.      's ochtends, m'n", ""),
        ("ACCENT", "accent"), ("  Klemtoon, andere klank: accent.      crêpe, privé", ""),
        ("TREMA", "accent"), ("  Klinkers apart lezen: een trema.     egoïst, Israël", ""),
        ("KOPPELTEKEN", "accent"),
        ("  Klinkers botsen: koppelteken.        foto-album", ""),
        ("  Naam uit 2 stukken: koppelteken.     Zuid-Amerika", ""),
        ("AFKORTINGEN", "accent"),
        ("  Voluit lezen: een punt.              vb., nl., tel.", ""),
        ("  Letter per letter: geen punt.        pc, gsm, btw", ""),
        ("  Als woord lezen: geen punt.          vip, laser", ""),
    ],
    "lw": [
        ("Leenwoorden", "accent"), ("", ""),
        ("LEENWOORDEN", "accent"),
        ("  Uit een andere taal: schrijf niet wat je hoort.", ""),
        ("  lange a als één a         farao, opera", ""),
        ("  s als c (vóór e, i)       precies, cinema, cel", ""),
        ("  k als c                   clown, cultuur, cabine", ""),
        ("  ks als x of cc            maximum, accessoire", ""),
        ("  sj als ch                 chalet, parachute", ""),
        ("  zj als ge of j            reportage, collage", ""),
        ("  o als eau                 tableau", ""),
        ("  ee als er of é            diner, logé", ""),
        ("  oe als ou                 bouillon, mousse", ""),
        ("  ie als i of y             mini, sushi, teddy", ""),
        ("  t als th                  methode, sympathiek", ""),
        ("  kw als qu                 aquarel, equator", ""),
        ("  -tie, -teit, -eum, -ium   emotie, identiteit, atheneum", ""),
        ("  -isch, -air, -ieel …      magisch, primair, essentieel", ""),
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
    if soort in ("dk", "tk", "lw"):
        return [f"{' of '.join(antwoorden(w))}: {regel}"]
    return [f"{w['antwoord']} ({w['lettergrepen']}): {regel}"]


# ---- Hoofdletters en leestekens (T4) -------------------------------------------------------------------------------
# Zinnen in plaats van woorden. Drie vormen (de ontwikkelaar 12/12):
# - hoofdletters: de zin in kleine letters; duid de woorden aan die een hoofdletter krijgen (TB1, invoer
#   "spellingstappen", stap "woorden"); het antwoord = de posities ("0 4 7");
# - foutenjager:  één woord met een hoofdletter te veel of te weinig; wijs het aan (het antwoord = de positie);
# - leesteken:    één ▢ in de zin; kies het leesteken (meerkeuze).

GAT_ZIN = "▢"
EINDE, MIDDEN = (".", "?", "!"), (",", ":", "")
LEESTEKEN_NAAM = {".": ". (punt)", "?": "? (vraagteken)", "!": "! (uitroepteken)", ",": ", (komma)",
                  ":": ": (dubbele punt)", "": "geen leesteken"}
HL_SOORT = {"begin": "begin van de zin", "persoon": "naam", "plaats": "plaats of land", "aardrijkskunde": "naam",
            "feest": "feestdag", "taal": "taal", "titel": "titel", "afleiding": "van een land of stad",
            "gebied": "gebied", "geschiedenis": "geschiedenis", "merk": "merk of gebouw"}
VALKUIL = {"dag_maand": ("hl_dag_maand", "dag, maand of seizoen"), "richting": ("hl_richting", "windrichting"),
           "klein": ("hl_klein", "geen naam")}
LT_UITLEG = {"vraag": "een vraag: een vraagteken.", "uitroep": "een uitroep: een uitroepteken.",
             "punt": "een gewone zin: een punt.",
             "komma_opsomming": "een opsomming: een komma tussen de dingen (niet vóór en).",
             "komma_zinnen": "twee zinnen na elkaar: een komma ertussen.",
             "dubbele_punt": "vóór een opsomming: een dubbele punt.",
             "dubbele_punt_zeggen": "vóór wat iemand zegt: een dubbele punt.",
             "geen_en": "vóór en staat in een opsomming geen komma."}


def stukken(zin):
    """[(tekst, leesteken?)]: de woorden en de leestekens van een zin apart, in volgorde."""
    uit = []
    for stuk in zin.split():
        while stuk and stuk[0] in "“‘(":
            uit.append((stuk[0], True))
            stuk = stuk[1:]
        kern = stuk.rstrip(".,!?:;”’)")
        if kern:
            uit.append((kern, False))
        uit += [(c, True) for c in stuk[len(kern):]]
    return uit


def hl_namen(w):
    """{positie: soort} van de woorden met een hoofdletter; het eerste woord heet "begin"."""
    uit, eerste = {}, True
    for i, (tekst, lt) in enumerate(stukken(w["zin"])):
        if lt:
            continue
        if eerste:
            uit[i], eerste = "begin", False
        elif tekst[:1].isupper():
            uit[i] = w.get("namen", {}).get(tekst, "?")
    return uit


def hl_valkuilen(w):
    """{positie: soort} van de woorden die klein blijven, ook al denk je aan een hoofdletter (vrijdag, noorden)."""
    valkuil = w.get("valkuil", {})
    return {i: valkuil[t] for i, (t, lt) in enumerate(stukken(w["zin"])) if not lt and t in valkuil}


def hl_antwoord(posities):
    return " ".join(str(p) for p in sorted(posities))


def hl_posities(tekst):
    return {int(p) for p in str(tekst or "").split() if p.isdigit()}


def hl_zin(w, fout=None):
    """De Zin om aan te duiden: alles in kleine letters; met fout = (positie, tekst) één woord fout geschreven."""
    woorden = []
    for i, (tekst, lt) in enumerate(stukken(w["zin"])):
        if lt:
            woorden.append(Woord(tekst, LT))
        elif fout is not None:
            woorden.append(Woord(fout[1] if i == fout[0] else tekst))
        else:
            woorden.append(Woord(tekst.lower()))
    return Zin(woorden, [])


def hl_fouten(w):
    """[(positie, foute tekst, code)]: de fouten die de foutenjager kan maken (niet in het eerste woord)."""
    toks = stukken(w["zin"])
    uit = [(i, hoofdletter(toks[i][0]), VALKUIL[s][0]) for i, s in hl_valkuilen(w).items()]
    uit += [(i, toks[i][0].lower(), "hl_afleiding" if s == "afleiding" else "hl_vergeten")
            for i, s in hl_namen(w).items() if s != "begin"]
    return uit


def hl_diagnose(w, gekozen):
    """(code, wat het programma zegt) als de aangeduide woorden niet kloppen, of None."""
    namen, valkuil = hl_namen(w), hl_valkuilen(w)
    te_veel, te_weinig = gekozen - set(namen), set(namen) - gekozen
    if not te_veel and not te_weinig:
        return None
    for p in sorted(te_veel):
        if p in valkuil:
            code = VALKUIL[valkuil[p]][0]
            return code, DENKFOUT_TEKST[code]
    if te_veel:
        return "hl_klein", DENKFOUT_TEKST["hl_klein"]
    soort = namen[min(te_weinig)]
    code = {"begin": "hl_begin", "afleiding": "hl_afleiding"}.get(soort, "hl_vergeten")
    return code, DENKFOUT_TEKST[code]


def hl_uitleg(w):
    toks = stukken(w["zin"])
    uit = ["Hoofdletter: " + ", ".join(f"{toks[p][0]} ({HL_SOORT.get(s, 'naam')})"
                                       for p, s in sorted(hl_namen(w).items())) + "."]
    valkuil = hl_valkuilen(w)
    if valkuil:
        uit.append("Klein: " + ", ".join(f"{toks[p][0]} ({VALKUIL[s][1]})" for p, s in sorted(valkuil.items())) + ".")
    return uit


def lt_delen(w):
    """"Kom je ook{?}" → ("Kom je ook", "?", ""): vóór het gat, het juiste teken, erna."""
    voor, _, rest = w["zin"].partition("{")
    teken, _, na = rest.partition("}")
    return voor, teken, na


def lt_vraagzin(w):
    voor, _, na = lt_delen(w)
    return f"{voor} {GAT_ZIN}{na}"


def lt_juiste_zin(w):
    voor, teken, na = lt_delen(w)
    return voor + teken + na


def lt_opties(w):
    teken = lt_delen(w)[1]
    return [LEESTEKEN_NAAM[t] for t in (EINDE if teken in EINDE else MIDDEN)]


def lt_diagnose(w, gekozen):
    """gekozen = de tekst van de optie ("? (vraagteken)")."""
    _, teken, na = lt_delen(w)
    if gekozen == LEESTEKEN_NAAM[teken]:
        return None
    if teken in EINDE:
        code = "lt_einde"
    elif teken == "":
        code = "lt_komma_en" if gekozen == LEESTEKEN_NAAM[","] and na.split()[:1] == ["en"] else "lt_geen"
    else:
        code = "lt_komma" if teken == "," else "lt_dubbele_punt"
    return code, DENKFOUT_TEKST[code]


def lt_uitleg(w):
    return [f"{lt_juiste_zin(w)}  ({LT_UITLEG[w['regel']]})"]


def _hl_stappen(v):
    d = v.data
    tips = tuple(TIPS["hl"])
    if d["vorm"] == "foutenjager":
        return [Stap("woord", "woord", "Welk woord is fout geschreven?", juist=d["plek"],
                     uitleg=f"‘{d['fout']}’ is fout geschreven.", kop=KOP["hl"], tips=tips,
                     sub="←→ en Enter, of klik op het woord.")]
    return [Stap("hoofdletters", "woorden", "Welke woorden krijgen een hoofdletter?", juist=v.antwoord,
                 uitleg="", kop=KOP["hl"], tips=tips, sub="←→ en Spatie (of klik), Enter = klaar.")]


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
            plek, kern = len(woorden), (hoofdletter(fout) if kern[:1].isupper() else fout)
        woorden.append(Woord(kern))
        for teken in rest:
            woorden.append(Woord(teken, LT))
    if plek is None:
        return None
    return Zin(woorden, []), plek, fout


def stappen(v, direct=False):
    """De stappen van een vraag met invoer "spellingstappen". direct = meteen typen (Tab, of Moeilijk)."""
    d, soort = v.data, v.data["soort"]
    if soort == "hl":
        return _hl_stappen(v)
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
               juist=(letters, normaal(w["antwoord"])), uitleg=uitleg(soort, w)[0], tips=tips, kop=KOP[soort], voor=gat_,
               keuzes=keuzes)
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
    if stap.soort in ("keuze", "woord", "woorden"):
        return antwoord == stap.juist
    return normaal(antwoord) in stap.juist


def diagnose_stap(v, stap, antwoord):
    if nakijken_stap(stap, antwoord):
        return None
    d, soort = v.data, v.data["soort"]
    w = woord_van(soort, d["woord"])
    if stap.naam == "woord":
        return "sp_woord", "Dat woord is goed geschreven. Lees de zin nog eens, woord per woord."
    if stap.naam == "hoofdletters":
        return hl_diagnose(w, hl_posities(antwoord))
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
    if vorm in ("hoofdletters", "leesteken"):
        return False          # alleen bij Hoofdletters en leestekens (die kiest zelf)
    if vorm == "kies":
        return bool(foute_vormen(soort, w))
    if vorm == "foutenjager":
        return bool(w.get("zin")) and not met_teken(juist(w)) and zin_met_fout(soort, w) is not None
    if met_teken(juist(w)):
        return False
    if vorm == "gat":
        return soort == "lg" or "gat" in w
    if soort == "el":   # typ: "twee honden → één …", "wij lachen → ik …"
        return w.get("lang") in ("twee", "wij") and bool(w.get("verlengd"))
    if soort == "tk":      # typ: "de jas van Mila = ___ jas", "zee + egel ="
        return bool(w.get("typ"))
    if soort in ("ei", "dk", "lw"):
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
    alleen_zin = False            # is het werk alleen woorden aanwijzen in de zin (één stap)?
    na_kop = "Zo schrijf je het:"  # boven het juiste antwoord, na het nakijken

    def woorden(self, p):
        uit = [w for w in lijst(self.soort) if w["leerjaar"] <= p["max_leerjaar"]]
        if ZONDER_TEKENS:      # ASCII-modus: geen woord met een trema of een accent (de keuzes zouden gelijk zijn)
            uit = [w for w in uit if not met_teken(juist(w))] or uit
        return uit

    def kies_onderwerp(self, gewichten, p, rng):
        ws = self.woorden(p)
        groepen = [f"{self.soort}/{sleutelwoord(self.soort, w)}" for w in ws]
        return {"onderwerp": rng.choices(groepen, weights=[gewichten.get(g, 1.0) for g in groepen], k=1)[0]}

    def maak_met(self, p, rng, data=None):
        groep = (data or {}).get("onderwerp") or ""
        w = woord_van(self.soort, groep.partition("/")[2]) if groep.startswith(self.soort + "/") else None
        regel, vorm = (data or {}).get("regel"), (data or {}).get("vorm")
        if w is None:
            w = rng.choice([x for x in self.woorden(p) if regel and x["regel"] == regel] or self.woorden(p))
        if regel and vorm:             # een voorbeeld in de Leerstof
            return self.vraag(w, self.les_vraagvorm(w), p, rng)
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
            letters = gatwoord(w)[1]
            if w.get("basis"):        # bomen of bommen: allebei een woord
                tekst = f"{w['basis']} → {w['doel']} {gatvraag(w)}"
            else:
                tekst = gatvraag(w)
            if p.get("stap_voor_stap") and met_stap(self.soort, w):
                return Vraag(self.id, sleutel, tekst, letters, "", d, invoer="spellingstappen", verwacht_tekst=goed)
            return Vraag(self.id, sleutel, tekst, letters, "", d, invoer="spelling", verwacht_tekst=goed,
                         nadruk=(tekst.index(GAT),))
        return Vraag(self.id, sleutel, self.typ_tekst(w), goed, "", d, invoer="spelling")

    # ---- voor het invoer-object met stappen (terminal/spellingstappen.py) -----------------------------------------
    def stappen(self, v, direct=False):
        return stappen(v, direct)

    def diagnose_stap(self, v, stap, antwoord):
        return diagnose_stap(v, stap, antwoord)

    def juiste_zin(self, v):
        """[(woord, veranderd?)]: de zin zoals hij hoort (de foutenjager: het foute woord is verbeterd)."""
        goed, plek = juist(self.w(v)), v.data.get("plek")
        return [(hoofdletter(goed) if w.tekst[:1].isupper() else goed, True) if i == plek else (w.tekst, False)
                for i, w in enumerate(v.model.woorden)]

    @staticmethod
    def gemerkt(tekst):
        """Hoe een aangeduid woord in de zin staat."""
        return tekst

    def gegeven_tekst(self, v, getypt):
        """Het antwoord zoals het bewaard wordt en in het rapport staat (leesbaar, geen posities)."""
        return getypt

    def onderwerp_van_sleutel(self, sleutel):
        delen = sleutel.split(":", 2)
        return delen[1] if len(delen) == 3 and delen[0] == self.id and delen[1].startswith(self.soort + "/") else None

    def w(self, v):
        return woord_van(self.soort, v.data["woord"])

    def kleine_keuze(self, v):
        """De letters die op de plaats van _ kunnen komen: ze staan ook in de vraag."""
        return tuple(gatwoord(self.w(v))[2]) if v.invoer == "spelling" and v.data["vorm"] == "gat" else ()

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

    def regels_bij(self, v):
        begin = REGEL_OP_BLAD.get(self.soort, {}).get(v.data["regel"], ())
        return (begin,) if isinstance(begin, str) else begin

    # ---- Kijk, Probeer en vervagen (kern/taal/spelling_les.py): per regel; alleen voor wie `les` en `steun` heeft --------
    les_met_regels = True
    les_wat = "woorden"

    def les_soort(self, v):
        return v.data["regel"]

    def les_soorten(self, p):
        return {w["regel"] for w in self.woorden(p)}

    def les_data(self, soort):
        return {"regel": soort, "vorm": "typ"}

    def les_vraagvorm(self, w):
        """De vorm van de vraag achter een voorbeeld."""
        return "typ"

    def les_zinnen(self, w):
        """(de vraag, de zin met het juiste woord op _, het woord waar je naar kijkt) van een voorbeeld."""
        return self.typ_tekst(w) + " ?", self.typ_tekst(w).rpartition("→ ")[2] + " _", w["woord"]

    def les_regels(self, v, p):
        w = self.w(v)
        return SL.regels(self.soort, w, juist(w), *self.les_zinnen(w), self.spiekbrief(), REGEL_OP_BLAD[self.soort], self.les_soorten(p))

    def regels_vanaf(self, v):
        return licht.NA_HULP if self.soort in REGEL_IS_HULP else licht.NAGEKEKEN


class Meervoud(Spelling):
    id = "taal.spelling.meervoud"
    naam = "Meervoud"
    omschrijving = "-en, -s, 's, -eren, f/v en s/z, uitzonderingen"
    soort = "mv"
    les = SL.lessen("mv", SPIEKBRIEF["mv"], REGEL_OP_BLAD["mv"])
    steun = dict.fromkeys(REGEL_OP_BLAD["mv"], SL.STEUN["mv"])

    def typ_tekst(self, w):
        return f"{w['lidw']} {w['woord']} → de"

    def kies_tekst(self, w):
        return f"Welke schrijfwijze is juist? Het meervoud van ‘{w['woord']}’:"


class Verkleinwoord(Spelling):
    id = "taal.spelling.verkleinwoord"
    naam = "Verkleinwoord"
    omschrijving = "-je, -tje, -pje, -etje, -kje, -ootje"
    soort = "vk"
    les = SL.lessen("vk", SPIEKBRIEF["vk"], REGEL_OP_BLAD["vk"])
    steun = dict.fromkeys(REGEL_OP_BLAD["vk"], SL.STEUN["vk"])

    def typ_tekst(self, w):
        return f"{w['lidw']} {w['woord']} → het"

    def kies_tekst(self, w):
        return f"Welke schrijfwijze is juist? Het verkleinwoord van ‘{w['woord']}’:"


class Lettergreep(Spelling):
    id = "taal.spelling.lettergreep"
    naam = "Open en gesloten lettergreep"
    omschrijving = "bomen of bommen? verenkelen en verdubbelen"
    soort = "lg"
    les = SL.lessen("lg", SPIEKBRIEF["lg"], REGEL_OP_BLAD["lg"])
    steun = dict.fromkeys(REGEL_UITLEG["lg"], SL.STEUN["lg"])

    def les_vraagvorm(self, w):
        return "gat"

    def les_zinnen(self, w):
        if w.get("basis"):
            return f"{w['basis']} → {w['doel']} ?", f"{w['doel']} _", w["basis"].split()[-1]
        return gatvraag(w), "_", gatwoord(w)[0]

    def typ_tekst(self, w):
        return f"{w['basis']} → {w['doel']}"

    def kies_tekst(self, w):
        if w.get("basis"):  # poten en potten zijn allebei een woord: de vraag zegt welk
            return f"Welke schrijfwijze is juist? {w['basis']} → {w['doel']} …"
        return "Welke schrijfwijze is juist?"


class _MetGat(Spelling):
    """T3: een woord met een gat uit de lijst ("hon[d|t]"). Kiezen toont de zin met ___ waar het woord komt (of de
    vraag uit de lijst: "Hoe kort je ‘bladzijde’ af?")."""

    def kies_tekst(self, w):
        zin = zin_met_puntjes(w)
        if zin:
            return f"Welke schrijfwijze past? {zin}"
        return w.get("vraag") or "Welke schrijfwijze is juist?"

    def les_vraagvorm(self, w):
        return "gat" if "gat" in w else "kies"

    def les_zinnen(self, w):
        return gatvraag(w), f"{w.get('lidw', '')} _".strip(), gatwoord(w)[0]


class Eindletters(_MetGat):
    id = "taal.spelling.eindletters"
    naam = "d/t, b/p, ch/g aan het eind"
    omschrijving = "maak het woord langer: hond → honden, web → webben"
    soort = "el"
    les = SL.lessen("el", SPIEKBRIEF["el"], REGEL_OP_BLAD["el"])
    steun = dict.fromkeys(REGEL_UITLEG["el"], SL.STEUN["el"])

    def typ_tekst(self, w):
        return f"twee {w['verlengd']} → één" if w["lang"] == "twee" else f"{w['lang']} {w['verlengd']} → ik"


class EiAu(_MetGat):
    id = "taal.spelling.ei_au"
    naam = "ei/ij, au/ou"
    omschrijving = "woordbeelden: trein of tijd, auto of oud"
    soort = "ei"
    les = {("ei", "ij"): ("ei of ij", "trein, tijd"), ("au", "ou"): ("au of ou", "auto, oud")}
    les_wat, les_door_elkaar = "woorden", False

    def les_regels(self, v, p):
        paar = next(s for s in self.les if v.data["regel"] in s)
        woorden = [w for w in self.woorden(p) if w["regel"] in paar and juist(w) in w.get("zin", "")]
        eerste = self.w(v)
        rij = OL.rijtje(eerste, woorden, lambda a, b: juist(a) != juist(b), lambda w: w["regel"] != eerste["regel"]) if eerste in woorden else []
        return OL.les([OL.typen(*w["zin"].partition(juist(w)), f"{juist(w)}, met {w['regel']}",
                                "Je schrijft: " + re.sub(r"\[.*?]", " … ", w["gat"]).strip()) for w in rij])


class DoffeKlank(_MetGat):
    id = "taal.spelling.doffe_klank"
    naam = "De doffe klank (-ig, -lijk)"
    omschrijving = "-ig, -lijk, -heid en be-, ge-, ver-"
    soort = "dk"
    les = SL.lessen("dk", SPIEKBRIEF["dk"], REGEL_OP_BLAD["dk"])
    steun = dict.fromkeys(REGEL_UITLEG["dk"], SL.STEUN["dk"])


MEERVOUD = Meervoud()
VERKLEINWOORD = Verkleinwoord()
LETTERGREEP = Lettergreep()
EINDLETTERS = Eindletters()
EI_AU = EiAu()
class Tekens(_MetGat):
    id = "taal.spelling.tekens"
    naam = "Trema, apostrof, koppelteken"
    omschrijving = "Mila's, ruïne, zee-egel, één, bv. en tv"
    soort = "tk"
    les = SL.lessen("tk", SPIEKBRIEF["tk"], REGEL_OP_BLAD["tk"])
    steun = dict.fromkeys(REGEL_UITLEG["tk"], SL.STEUN["tk"])

    def les_zinnen(self, w):
        typ, goed = w.get("typ"), juist(w)
        if typ and "___" in typ:         # de sleutel van papa = ___ sleutel
            return typ, typ.rpartition("= ")[2].replace("___", "_"), _gat_delen(w["gat"])[0]
        if typ:                          # zee + egel =
            return typ + " ?", "_", typ.removesuffix(" =").partition(",")[0]
        if "gat" in w:
            betekent = re.search(r"\(= .*\)", w.get("vraag", ""))
            return gatvraag(w) + (f"  {betekent[0]}" if betekent else ""), "_", gatwoord(w)[0]
        keuzes = " of ".join(sorted((goed, foute_vormen(self.soort, w)[0][0])))
        return f"{keuzes}?", "_", keuzes

    def typ_tekst(self, w):
        """"de jas van Mila = ___ jas. Wat komt op ___?" (het antwoordvak staat achteraan)."""
        return f"{w['typ']}. Wat komt op ___?" if "___" in w["typ"] else w["typ"]


class Leenwoorden(_MetGat):
    id = "taal.spelling.leenwoorden"
    naam = "Leenwoorden"
    omschrijving = "cadeau, chauffeur, cirkel, logisch: niet schrijven wat je hoort"
    soort = "lw"
    les = SL.lessen("lw", SPIEKBRIEF["lw"], REGEL_OP_BLAD["lw"])
    steun = dict.fromkeys(REGEL_UITLEG["lw"], SL.STEUN["lw"])

    def tips(self, v):
        """De tweede tip noemt de klank van dit woord (de Leerstof heeft de hele tabel)."""
        return [TIPS["lw"][0], "Weet je het nog? " + REGEL_UITLEG["lw"][self.w(v)["regel"]].capitalize()]


DOFFE_KLANK = DoffeKlank()
TEKENS = Tekens()
LEENWOORDEN = Leenwoorden()


class HoofdlettersLeestekens(Spelling):
    """Zinnen: hoofdletters aanduiden, de foutenjager (één hoofdletter fout) en het juiste leesteken kiezen."""
    id = "taal.spelling.hoofdletters"
    naam = "Hoofdletters en leestekens"
    omschrijving = "namen, dagen en maanden; . ? ! , :"
    soort = "hl"
    alleen_zin = True
    les, steun, les_wat = ZL.HOOFDLETTERS["lessen"], ZL.HOOFDLETTERS["steun"], "zinnen"

    def les_soorten(self, p):
        return {w.get("regel", "hoofdletters") for w in self.woorden(p)}

    def les_data(self, soort):
        return {"regel": soort, "vorm": "hoofdletters" if soort == "hoofdletters" else "leesteken"}

    def les_regels(self, v, p):
        w = self.w(v)
        return ZL.hoofdletters(v, w, next(t for t, lt in stukken(w["zin"]) if not lt), lt_juiste_zin(w) if v.data["vorm"] == "leesteken" else "")

    def juiste_zin(self, v):
        """[(woord, veranderd?)]: de zin met de juiste hoofdletters."""
        return [(t, t != w.tekst) for (t, _), w in zip(stukken(self.w(v)["zin"]), v.model.woorden)]

    @staticmethod
    def gemerkt(tekst):
        return hoofdletter(tekst)

    def gegeven_tekst(self, v, getypt):
        """De zin met de hoofdletters die het kind koos; bij de foutenjager het woord dat het aanwees."""
        woorden, gekozen = v.model.woorden, hl_posities(getypt)
        if v.data["vorm"] == "foutenjager":
            return " ".join(woorden[i].tekst for i in sorted(gekozen) if i < len(woorden))
        return Zin([Woord(self.gemerkt(w.tekst), w.soort) if i in gekozen else w for i, w in enumerate(woorden)], []).tekst

    @staticmethod
    def past(w, vorm):
        if vorm == "leesteken":
            return "{" in w["zin"]
        if "{" in w["zin"]:
            return False
        if vorm == "hoofdletters":
            return True
        return vorm == "foutenjager" and bool(hl_fouten(w))

    def maak_met(self, p, rng, data=None):
        groep = (data or {}).get("onderwerp") or ""
        w = woord_van(self.soort, groep.partition("/")[2]) if groep.startswith(self.soort + "/") else None
        regel, vorm = (data or {}).get("regel"), (data or {}).get("vorm")
        if w is None:
            w = rng.choice([x for x in self.woorden(p) if regel and x.get("regel", "hoofdletters") == regel] or self.woorden(p))
        if regel and vorm:             # een voorbeeld in de Leerstof
            return self.vraag(w, vorm, p, rng)
        vormen = [f for f in p["vormen"] if self.past(w, f)] or ["leesteken" if "{" in w["zin"] else "hoofdletters"]
        if "foutenjager" in vormen and p.get("foutenjager_op_tien") and rng.random() < p["foutenjager_op_tien"] / 10:
            vorm = "foutenjager"
        else:
            vorm = rng.choice([f for f in vormen if f != "foutenjager"] or vormen)
        return self.vraag(w, vorm, p, rng)

    def vraag(self, w, vorm, p, rng):
        d = {"onderwerp": f"hl/{w['id']}", "soort": "hl", "woord": w["id"], "vorm": vorm,
             "regel": w.get("regel", "hoofdletters"), "stap_voor_stap": bool(p.get("stap_voor_stap"))}
        sleutel = f"{self.id}:{d['onderwerp']}:{vorm}"
        if vorm == "leesteken":
            tekst = f"{lt_vraagzin(w)}   Welk leesteken komt op {GAT_ZIN}?"   # eindigt op ? (het rapport)
            return Vraag(self.id, sleutel, tekst, LEESTEKEN_NAAM[lt_delen(w)[1]], "", d, invoer="meerkeuze",
                         **{k: v for k, v in meerkeuze(lt_opties(w), LEESTEKEN_NAAM[lt_delen(w)[1]]).items()
                            if k != "antwoord"})
        if vorm == "foutenjager":
            plek, fout, code = rng.choice(hl_fouten(w))
            d.update(plek=plek, fout=fout, code=code)
            zin = hl_zin(w, (plek, fout))
            return Vraag(self.id, sleutel, zin.tekst, str(plek), "", d, invoer="spellingstappen", model=zin,
                         verwacht_tekst=stukken(w["zin"])[plek][0])
        zin = hl_zin(w)
        return Vraag(self.id, sleutel, zin.tekst, hl_antwoord(hl_namen(w)), "", d, invoer="spellingstappen",
                     model=zin, verwacht_tekst=w["zin"])

    def lees_vraag(self, v, tekst):
        """De posities ("0 3 7"). Een hele zin mag ook (de verwachte tekst, het rapport): de woorden met een
        hoofdletter; bij de foutenjager het juist geschreven woord."""
        if v.invoer == "meerkeuze":
            return super().lees_vraag(v, tekst)
        t = (tekst or "").strip()
        if t and not all(c.isdigit() or c.isspace() for c in t):
            if v.data["vorm"] == "foutenjager":
                return v.antwoord if t == v.verwacht_tekst else t
            return hl_antwoord(i for i, (s, lt) in enumerate(stukken(t)) if not lt and s[:1].isupper())
        return t or None

    def kop_op_spiekbrief(self, v):
        return "LEESTEKENS" if v.data["vorm"] == "leesteken" else KOP["hl"]

    def nakijken(self, v, getal):
        if v.invoer == "meerkeuze":
            return getal == v.antwoord
        return hl_posities(getal) == hl_posities(v.antwoord) and str(getal or "").strip() != ""

    def diagnose(self, v, getal):
        w = self.w(v)
        if v.data["vorm"] == "leesteken":
            return lt_diagnose(w, getal)
        if self.nakijken(v, getal):
            return None
        if v.data["vorm"] == "foutenjager":
            return "sp_woord", "Dat woord is goed geschreven. Lees de zin nog eens, woord per woord."
        return hl_diagnose(w, hl_posities(getal))

    def uitleg(self, v):
        w = self.w(v)
        return lt_uitleg(w) if v.data["vorm"] == "leesteken" else hl_uitleg(w)


HOOFDLETTERS = HoofdlettersLeestekens()
