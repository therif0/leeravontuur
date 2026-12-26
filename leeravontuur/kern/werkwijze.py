"""De teksten van de vaste werkwijze (docs/architectuur.md), voor elke oefening dezelfde: lof, de hint per soort
invoer, wat er staat als een antwoord niet te lezen is, de tweede kans, de tips en de kop na het nakijken.

Hier en niet in een scherm (gouden regel 1 en 2): de terminal toont ze alleen (terminal/werkwijze.py)."""

import functools
import random
import re
from decimal import Decimal

# Frans: de hint zonder en met de snelcodes; in de ASCII-modus alleen zonder (hint_voor, #177)
FRANS_HINT = {"frans": "Typ in het Frans en druk Enter.", "frans_zn": "Typ le, la, l' of les + het woord."}
SNELCODES = "é = e' · è = e` · ê = e^ · à = a` · ç = c,"
LOF = ["Goed zo!", "Super!", "Knap gedaan!", "Prima!", "Helemaal juist!", "Top!"]
HINTS = {"getal": "Kommagetal? Gebruik een komma: 0,25. Negatief? Typ een min: -5",
         "getal_komma": "Kommagetal? Gebruik een komma: 0,25.",      # #185: alleen wat bij het onderwerp kan
         "getal_min": "Negatief? Typ een min: -5",
         "getal_heel": "Typ het getal en druk Enter.",
         "getal_frans": "Typ het getal in cijfers, bv. 47, en druk Enter.",  # Frans › De getallen (PDCA 4)
         "janee": "Typ ja of nee en druk Enter.",
         "lijn": "Pijl ▼ op het juiste streepje en Enter. Ligt het ertussen? Zoom in met +",
         "breuk": "Typ een breuk met /: 3/4 · een gemengd getal met een spatie: 1 3/4",
         "vergelijk": "Typ < (kleiner dan), > (groter dan) of = (gelijk aan) en druk Enter.",
         "duur": "Typ uren en minuten, bv. 2 u 15 min (of 2u15).",
         "klok": "Typ zoals altijd: 11.15 of 1115 (de : komt vanzelf). Backspace = terug.",
         "woord": "Typ scherp, recht, stomp, gestrekt of vol en druk Enter.",
         "tekst": "Typ het werkwoord of de werkwoorden (bv. heeft gefietst) en druk Enter.",
         "plek": "Eerst de letter (of x), dan het getal (of y): bv. C4 of (3, −2).",
         "klokwoord": "Typ in woorden, bv. kwart over drie of vijf voor half vier.",
         "getalwoord": "Typ het getal in woorden, bv. vierduizend zeventig, en druk Enter.",
         "vergelijk_gelijk": "Typ <, >, =, ≤ (typ <=) of ≥ (typ >=) en druk Enter.",
         "meerkeuze": "Typ de letter (of ↑↓ en Enter, of klik) = kies",
         "leestekst": "Letter (of ↑↓ en Enter, of klik) = kies · PgUp PgDn of wieltje = bladeren",
         "leestekst_zin": "↑↓ = een andere zin · Enter of klik op een zin = kies · PgUp PgDn = bladeren",
         "snij": "↑↓ (of klik op de balk) = elk stuk in meer of minder stukken snijden · Enter = klaar",
         "snij_twee": "↑↓ (of klik) = elk stuk snijden · ←→ = de andere balk · Enter = klaar",
         "orden": "Klik ze aan in de juiste volgorde (of ←→ en spatie). Nog eens = terug · ◂ ▸ of ↑↓ = verschuiven",
         "orden_kolom": "Klik ze aan in de juiste volgorde (of ↑↓ en spatie). Nog eens = terug · ▲ ▼ of ←→ = verschuiven",
         "invultabel": "Typ het getal in het lege vakje · pijltjes, Tab of klik = ander vakje · Enter = klaar",
         "frans_woord": "Typ (é = e', è = e`), Enter = klaar",
         "typ_woord": "Typ het woord, Enter = klaar",
         "frans_tabel": "Typ de vorm in het lege vakje (é = e') · ↑↓, Tab of klik = ander vakje · Enter = klaar",
         "raster": "Pijltjes + spatie (of klik) = een vakje kleuren of weer wit maken · Enter = klaar",
         "rest": "Typ het getal en de rest, bv. 7 r 1 (of 7 rest 1), en druk Enter.",
         "spelling": "Typ het woord en druk Enter (auto's: met ').",
         "spelling_gat": "Typ de letters voor de _ en druk Enter.",
         "spelling_kaartje": "Typ het woord en druk Enter.",
         **{k: f"{h} {SNELCODES}" for k, h in FRANS_HINT.items()},
         "breuk_gestapeld": "Typ de teller, dan / (of ↓) en de noemer. Gemengd getal: eerst het gehele getal en een "
                            "spatie."}
ONLEESBAAR = {"janee": "Typ ja of nee.", "breuk": "Typ een breuk, bv. 3/4 (of 1 3/4).",
              "getal_frans": "Typ het getal in cijfers, bv. 47.",
              "getal_heel": "Dat is geen getal. Typ alleen cijfers, bv. 56.",   # #185: geen komma nodig
              "vergelijk": "Typ <, > of =.",
              "vergelijk_gelijk": "Typ <, >, =, <= (voor ≤) of >= (voor ≥).",
              "duur": "Typ uren en minuten, bv. 2 u 15 min. Minuten: hoogstens 59.",
              "klok": "Typ een tijdstip, bv. 11.15 u. Minuten: hoogstens 59.",
              "woord": "Typ scherp, recht, stomp, gestrekt of vol.",
              "tekst": "Typ je antwoord in letters.",
              "plek": "Typ bv. C4 (of (3, −2) in een assenstelsel).",
              "klokwoord": "Typ bv. kwart over drie, half vier of vijf voor half vier.",
              "getalwoord": "Typ het getal in woorden, met letters (geen cijfers).",
              "rest": "Typ bv. 7 r 1: het getal, een r en de rest.",
              "spelling": "Typ het woord in letters.", "spelling_gat": "Typ de letters die ontbreken.",
              "spelling_kaartje": "Typ het woord in letters.",
              "frans": "Typ het woord in letters.", "frans_zn": "Typ het woord in letters, met le, la, l' of les.",
              "breuk_gestapeld": "Typ de teller, dan / (of ↓) en de noemer, bv. 3/4."}


# Het voorbeeld in een hint of een vraag is nooit het antwoord zelf: dan komt er een ander. {antwoord: ((wat er staat, wat er dan komt), …)}
_BREUK, _REST = (("3/4", "2/5"),), (("7 r 1", "6 r 2"), ("7 rest 1", "6 rest 2"))
ANDER_VOORBEELD = {
    "C4": (("C4", "B3"),), "(2, −3)": (("(2, −3)", "(4, −1)"),), "(3, −2)": (("(3, −2)", "(4, −1)"),), "1:500": (("1:500", "1:250"),),
    "3/4": _BREUK, "1 3/4": _BREUK, "7 r 1": _REST, "7 rest 1": _REST, "10": (("70 : 7 = 10", "60 : 5 = 12"),),
    "0,25": (("0,25", "0,35"),), "7,60": (("7,60", "8,40"),), "-5": (("-5", "-8"),), "47": (("47", "58"),), "56": (("56", "38"),),
    "2 u 15 min": (("2 u 15", "3 u 20"), ("2u15", "3u20")), "1 u 35 min": (("1 u 35", "1 u 25"), ("95", "85")),
    "11.15": (("11.15", "10.45"), ("1115", "1045")), "11.20": (("11.20", "10.40"), ("1120", "1040")),
    "kwart over drie": (("kwart over drie", "kwart over acht"),), "half vier": ((", half vier", ", half negen"), ("voor half vier", "voor half negen")),
    "vijf voor half vier": (("vijf voor half vier", "vijf voor half negen"),),
    "vierduizend zeventig": (("vierduizend zeventig", "drieduizend tachtig"),), "heeft gefietst": (("heeft gefietst", "heeft gedanst"),),
}


def _kort(antwoord):
    """Een antwoord zonder spaties, € en de u van een tijdstip, zodat elke schrijfwijze gelijk is."""
    return re.sub(r"(?<=\d)u$", "", re.sub(r"[\s€]", "", str(antwoord)).lower().replace("−", "-"))


_ANDER = {_kort(k): paren for k, paren in ANDER_VOORBEELD.items()}


def ander_voorbeeld(tekst, antwoord):
    """De tekst, met een ander voorbeeld als het voorbeeld toevallig het antwoord is (ANDER_VOORBEELD)."""
    for van, naar in _ANDER.get(_kort(antwoord), ()):
        tekst = tekst.replace(van, naar)
    return tekst


def onleesbaar_voor(v):
    """Wat er staat als het antwoord niet te lezen is."""
    return ander_voorbeeld(ONLEESBAAR.get(soort_hint(v), GEEN_GETAL), v.verwacht)


def hint_voor(v):
    """De hint onder het antwoordvak (HINTS). In de ASCII-modus zonder de snelcodes van Frans: é ziet er daar uit als
    e en accenten tellen er niet mee, dus "e = e'" zou onzin zijn (#177)."""
    from .taal import spelling as SP   # hier, niet bovenaan: spelling gebruikt de kern al bij het laden
    soort = soort_hint(v)
    if soort in FRANS_HINT and SP.ZONDER_TEKENS:
        return FRANS_HINT[soort]
    return ander_voorbeeld(HINTS.get(soort, HINTS["getal"]), v.verwacht)


def zonder_verdwenen(v):
    """De vraag zonder de zin die het kind uit het geheugen typt (`v.data["verdwijnt"]`; Frans, 1.17)."""
    zin = (v.data or {}).get("verdwijnt")
    return v.tekst.replace(zin, "· · ·") if zin else v.tekst


def soort_hint(v):
    """De sleutel in HINTS en ONLEESBAAR voor deze vraag: de soort invoer, of "vergelijk_gelijk" als ≤ en ≥ mogen."""
    if v.invoer == "vergelijk" and isinstance(v.data, dict) and v.data.get("met_gelijk"):
        return "vergelijk_gelijk"
    if v.invoer == "breuk" and getattr(v, "gestapeld", False):
        return "breuk_gestapeld"
    if v.invoer == "spelling" and isinstance(v.data, dict) and v.data.get("vorm") in ("gat", "kaartje"):
        return "spelling_" + v.data["vorm"]
    if v.invoer == "frans" and isinstance(v.data, dict) and v.data.get("zn"):
        return "frans_zn"
    if v.invoer == "getal" and str(getattr(v, "vaardigheid", "")).startswith("frans."):  # in cijfers: nooit komma of min
        return "getal_frans"
    if v.invoer == "getal" and hasattr(v, "vaardigheid"):
        komma, min_ = getal_soorten(v.vaardigheid, getattr(v, "leerjaar", "5"))
        if not (komma and min_):
            return "getal_komma" if komma else "getal_min" if min_ else "getal_heel"
    return v.invoer


STEEKPROEF = 200


@functools.lru_cache(maxsize=None)
def getal_soorten(vaardigheid, leerjaar):
    """(kommagetallen?, negatieve getallen?) bij de antwoorden van dit onderwerp op dit leerjaar (#185): zo staat
    "Kommagetal? …" alleen onder een vraag waar dat kan, bv. niet bij de tafels. Per onderwerp en niet per vraag,
    anders verklapt de hint het antwoord. Een vaste steekproef van de vragen (altijd dezelfde uitkomst); een onbekend
    onderwerp of een fout = (True, True), de volledige hint zoals vroeger."""
    from .catalogus import ONDERWERPEN   # hier: de catalogus laadt de onderwerpen, die deze module gebruiken
    o = ONDERWERPEN.get(vaardigheid)
    if o is None:
        return True, True
    rng, komma, min_ = random.Random(185), False, False
    try:
        for _ in range(STEEKPROEF):
            v = o.maak(leerjaar, rng=rng)
            if v.invoer != "getal":
                continue
            a = v.antwoord
            if isinstance(a, (Decimal, int)):
                komma |= Decimal(a) != Decimal(a).to_integral_value()
                min_ |= a < 0
            else:
                tekst = v.verwacht
                komma |= "," in tekst
                min_ |= tekst.lstrip().startswith(("-", "−"))
            if komma and min_:
                break
    except Exception:
        return True, True
    return komma, min_


GEEN_GETAL = "Dat is geen getal. Gebruik een komma voor kommagetallen, bv. 0,25."  # ONLEESBAAR voor de rest
LEEG = "Typ eerst je antwoord."
KLEUR_EERST = "Duid eerst iets aan."   # een toets: Enter zonder dat er iets gekleurd is
KLAD_HINT = "Rekenregel + Enter (bv. 70 : 7 = 10) · lege regel of Tab = antwoord"
# Vraagstukken › Oplossen: de hint per stap (terminal/vraagstuk.py, hint_tekst) en wat er op de schermen met vakken bij
# komt (↑↓ = een andere stap); de hint krijgt hoogstens 3 regels (indeling.HINT_KLEIN_MAX, 0.45.1)
VRAAGSTUK_HINTS = {
    "lees": "←→ = naar een getal · spatie = aanduiden · ↓ = gevraagd · a = antwoorden",
    "lees_gevraagd": "←→ = wat wordt er gevraagd? · spatie = kiezen · ↑ = terug naar de getallen",
    "plan": "Typ de bewerkingen in volgorde: + - x : (o = omzetten) · Enter = verder",
    "reken": "Eén stap per regel · typ x voor maal, : voor delen · Enter = nakijken",
    "klok": "Typ een tijdstip, bv. 11.20 of 1120 (de : komt vanzelf), en druk Enter.",
    "duur": "Typ uren en minuten, bv. 1 u 35 min (of 95 voor 95 minuten), en druk Enter.",
    "getal": "Typ je antwoord (een getal, met een komma) en druk Enter.",
    "getal_kort": "Typ je antwoord (een getal, met een komma), dan Enter.",  # met vakken: "↑ = Reken" erbij
}
VRAAGSTUK_ONLEESBAAR = {"klok": "Typ een tijdstip, bv. 11.20.", "duur": "Typ bv. 1 u 35 min (minuten: hoogstens 59).",
                        "getal": "Typ een getal, bv. 7,60."}


def zonder_nakijken(hint):
    """Een hint in een toets: daar kijkt Enter niets na."""
    return hint.replace("nakijken", "klaar")


VRAAGSTUK_ANDERE_STAP, VRAAGSTUK_NAAR_REKEN = " · ↑↓ = andere stap", " · ↑ = Reken"
MEER_HULP = " Nog hulp nodig? Druk nog eens F1: de leerstof."  # na de laatste tip (#20)
KORT_HULP = " Nog eens F1: de leerstof."  # na de hulp van een invoer-object
SPIEK_TIP = "Kijk in de leerstof hieronder: het stuk met ▸ hoort bij deze vraag."
LEERSTOF_DICHT = "Dicht: je kan het al zelf. Toch nodig? F1 geeft eerst een tip, en dan de leerstof."  # kern/vervagen.py
ACCENT_KLIK = "Klik: "   # Frans: vóór de rij letters met een accent onder het antwoordvak (terminal/vraag_gewoon.py)
NOG_LOS = "Zet eerst alles in de juiste volgorde: er is nog iets los."   # ordenen: Enter te vroeg (terminal/keuzes.py)
KIESRIJ = "Kies: "   # vóór een paar antwoorden om uit te kiezen, onder het antwoordvak (terminal/kiesrij.py)
GEEN_TIPS = "Geen tips in deze reeks."  # zonder hulp (een examen)
BEWAARD = "Je antwoord is bewaard."  # zonder hulp (een examen): na het nakijken
# de schijf is vol, of de databank gaat niet open: nooit "bewaard" of "+10 punten" zeggen als het niet zo is
ANTWOORD_KWIJT = "! Je antwoord is niet bewaard. Zeg het aan je ouder of leraar."
NIET_BEWAARD_KORT = "! Er wordt nu niets bewaard"
PUNTEN_KWIJT = "! Je antwoorden en punten zijn nu niet bewaard. Zeg het aan je ouder of leraar."
NIET_BEWAARD = ["! Dit is niet bewaard.", "", "Misschien is de schijf vol. Zeg het aan je ouder of leraar.",
                "Het programma werkt verder, maar het onthoudt nu niets."]


def bewaard_tekst(opslag):
    return (BEWAARD, "info") if opslag.bewaart else (ANTWOORD_KWIJT, "fout")

# de tweede kans
NOG_NIET = "Nog niet juist."  # als de denkfout niet herkend is
NOG_EENS = " Probeer nog eens."
NOG_EENS_MAATJE = "Probeer nog eens!"
MAAK_KLAD = " Maak eens klad (Tab): reken stap voor stap."
KLAD_NAKIJKEN = " Kijk je klad nog eens na."


def tweede_kans(hulp):
    """De melding vóór de tweede kans, met haar symbool: nooit alleen een kleur ("Bijna!" is nog niet fout)."""
    return ("! " if hulp.startswith("Bijna!") else "✘ ") + hulp


def met_symbool(melding, rol):
    """Een melding in het rood zegt het ook met een symbool: heeft ze er geen, dan ! (er is nog niets fout)."""
    return f"! {melding}" if melding and rol == "fout" and melding[0] not in "✔✘!" else melding


def tip_titel(nr, aantal, bolletjes=False):
    """De titel van het vak Tip: "Tip 2 van 3" (met bolletjes: "Tip 2 van 3  ●●○"), of "Tip" zonder nummer."""
    if not nr:
        return "Tip"
    return f"Tip {nr} van {aantal}" + ("  " + "●" * nr + "○" * (aantal - nr) if bolletjes else "")


def tip_zonder_nummer(tekst):
    """De tip zonder "Tip 2: " of "Tip 2 van 3: " vooraan (het nummer staat in de rand van het vak Tip)."""
    return re.sub(r"^Tip \d+( van \d+)?: ", "", tekst)


def kop_goed(lof, extra):
    return "✔ " + lof + extra


def hoofdletter(tekst):
    """Een hoofdletter vooraan (alleen de eerste letter: "zak A" → "Zak A")."""
    return tekst[:1].upper() + tekst[1:]


def met_punt(tekst):
    """Een punt achter een zin, maar niet als er al een leesteken staat ("a) Kom hier!", geen "Kom hier!.")."""
    tekst = str(tekst)
    return tekst if tekst.endswith((".", "!", "?", "…")) else tekst + "."


def kop_fout(verwacht, extra):
    """Na een fout antwoord; verwacht = None: het juiste antwoord staat eronder (Taal)."""
    if verwacht is None:
        return f"✘ Niet juist.{extra}"
    return f"✘ Niet juist. Het juiste antwoord is {met_punt(verwacht)}{extra}"


def kop_onderweg(fouten, extra):
    """De uitkomst is juist, maar een stap onderweg niet (een invoer-object dat stap voor stap nakijkt)."""
    return f"! De uitkomst klopt, maar onderweg ging het {fouten} keer mis.{extra}"
