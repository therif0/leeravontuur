"""Hoe een vraag op papier staat (werk/afdrukken.md): welke vorm, welke opdracht erboven, en de tekst zonder wat alleen op een scherm
zin heeft. Zonder HTML: dat maakt papier/. vorm(v) = None: deze vraag kan (nog) niet op papier, bv. omdat er een tekening bij hoort."""

import re
from dataclasses import dataclass, field

from .frans import taalniveau as FT
from .modellen import Leestekst, Ordenlijst
from .taal import taaldossier
from .taal import woordsoorten as W
from .taal import zinsontleding as Z

# de vormen
KORT, LANG, KIES, CIJFER, VERHAAL, SPEUR, ZIN, ORDEN, NUMMER, TABEL, LEES = (
    "kort", "lang", "kies", "cijfer", "verhaal", "speur", "zin", "orden", "nummer", "tabel", "lees")
GAT = "___"        # hier schrijft het kind; papier/ maakt er een lijn van

# wat het kind schrijft: een getal of teken (KORT) of woorden (LANG)
GETYPT = {**dict.fromkeys(("getal", "breuk", "duur", "klok", "rest", "eenheid", "vergelijk", "janee"), KORT),
          **dict.fromkeys(("klokwoord", "getalwoord", "woord", "tekst", "werkwoord", "spelling", "frans"), LANG)}
# hier helpt de tekening alleen: de vraag zelf zegt alles
ZONDER_TEKENING = {("wiskunde.getallen.getallenlijn", s) for s in ("sprong", "temperatuur", "afstand")} | {
    ("wiskunde.eenheden.klok", s) for s in ("later", "vroeger", "naar_woorden")} | {
    ("wiskunde.breuken.van", "van"), ("wiskunde.procenten.van", "van"), ("wiskunde.breuken.herkennen", "geheel")}
TEKSTMODEL = {"WwZin", "FrZin", "TijdZin", "Zin"}      # de zin staat ook in de tekst van de vraag
GETEKEND = re.compile("[\u2501-\u25ff]")               # een figuur of een grafiek uit tekens

# (Nederlands, Frans)
OPDRACHT = {
    "reken": ("Reken uit.", ""),
    "eenheid": ("Zet om.", ""),
    "vergelijk": ("Vul in: <, > of =.", ""),
    "vergelijk_gelijk": ("Vul in: <, >, =, ≤ of ≥.", ""),
    "janee": ("Schrijf ja of nee.", ""),
    KORT: ("Schrijf het antwoord.", "Écris la réponse."),
    LANG: ("Schrijf het antwoord.", "Écris la réponse."),
    "vul_in": ("Vul in.", "Complète."),
    "heel_woord": ("Schrijf het hele woord.", ""),
    "vt": ("Zet de persoonsvorm in de verleden tijd.", ""),
    KIES: ("Omcirkel het juiste antwoord.", "Entoure la bonne réponse."),
    CIJFER: ("Reken uit. Cijfer onder elkaar.", ""),
    "deel": ("Reken uit met een staartdeling.", ""),
    VERHAAL: ("Los op. Schrijf je bewerking en maak de antwoordzin af.", ""),
    SPEUR: ("Schrijf de regel met de fout en omcirkel de reden.", ""),
    ORDEN: ("Schrijf in de juiste volgorde.", "Écris dans le bon ordre."),
    NUMMER: ("Zet 1, 2, 3 … in de vakjes.", "Mets 1, 2, 3 … dans les cases."),
    TABEL: ("Vul de tabel aan.", "Complète le tableau."),
    LEES: ("Lees de tekst en beantwoord de vragen.", "Lis le texte et réponds aux questions."),
    "foutenjager": ("In elke zin is 1 woord fout. Schrijf het juist.", ""),
    "hoofdletters": ("Schrijf de zin over, met de hoofdletters.", ""),
}
# van het scherm naar papier; de volgorde telt
OP_PAPIER = [(re.compile(p), r) for p, r in (
    (r"\s*Typ <.*$", ""), (r"\s*\(ja of nee\)", ""), (r"\s*Wat komt op ___\?$", ""), (r"\s*→ verleden tijd$", ""),
    (r"\bTyp\b", "Schrijf"), (r"\btyp\b", "schrijf"), (r"gekleurde zin", "onderstreepte zin"),
    (r"Kies de zin\.", "Omcirkel die zin in de tekst."), (r"Choisis la phrase\.", "Entoure cette phrase dans le texte."),
    (r"phrase en couleur", "phrase soulignée"))]
VRAAGTEKEN = re.compile(r"(?<=\s)\?(?=\s|$)")           # "3 km = ? m": daar schrijft het kind


@dataclass(frozen=True)
class Vorm:
    soort: str
    opdracht: str
    tekst: str
    extra: dict = field(default_factory=dict)          # wat alleen deze vorm nodig heeft


def _zeg(v, id_):
    nl, fr = OPDRACHT[id_]
    return fr if fr and FT.in_het_frans(v) else nl


def _tekst(v):
    t = v.tekst
    for patroon, nieuw in OP_PAPIER:
        t = patroon.sub(nieuw, t)
    return t.strip()


def vorm(v):
    """De Vorm van deze vraag op papier, of None als ze er (nog) niet op kan."""
    if v.data.get("verdwijnt"):
        return None
    m, soort = v.model, v.data.get("soort")
    maak = {"meerkeuze": _kies, "keuze": _keuze, "speur": _speur, "vraagstuk": _verhaal, "orden": _orden, "rooster": _cijfer,
            "staart": _cijfer, "invultabel": _tabel, "frans_tabel": _tabel, "leestekst": _lees, "leestekst_zin": _lees,
            "spellingstappen": _zin, "zinsdelen": _zinsdelen, "woordsoorten": _woordsoorten}.get(v.invoer)
    if maak:
        return maak(v)
    naam = type(m).__name__
    if v.invoer not in GETYPT or not (m is None or naam in TEKSTMODEL | {"Tabel"} or (v.vaardigheid, soort) in ZONDER_TEKENING):
        return None
    return _getypt(v)


def _getypt(v):
    tekst, soort = _tekst(v), GETYPT[v.invoer]
    if v.vaardigheid.startswith("wiskunde."):
        tekst = VRAAGTEKEN.sub(GAT, tekst).replace("…", GAT)
    if v.invoer == "vergelijk":
        id_ = "vergelijk_gelijk" if v.data.get("met_gelijk") else "vergelijk"
    elif getattr(v.model, "omzetten", False) and tekst == v.model.bron:
        id_ = "vt"
    elif v.invoer == "spelling" and "_" in tekst.replace(GAT, ""):
        id_ = "heel_woord"
    elif v.invoer in OPDRACHT:
        id_ = v.invoer
    elif v.invoer == "rest" or tekst.endswith("="):
        id_ = "reken"
    else:
        id_ = "vul_in" if GAT in tekst or "→" in tekst else soort
    extra = {"tabel": v.model} if type(v.model).__name__ == "Tabel" else {}
    if GAT not in tekst:
        tekst += " " + GAT + (f" {v.eenheid}" if v.eenheid else "")
    elif tekst.endswith(GAT) and v.eenheid:
        tekst += f" {v.eenheid}"
    return Vorm(soort, _zeg(v, id_), tekst, extra)


def _kies(v):
    m = v.model
    if m.stippen or m.balken or any(GETEKEND.search(r) for r in m.boven):
        return None
    return Vorm(KIES, _zeg(v, KIES), _tekst(v), {"opties": m.opties, "boven": [r for r in m.boven if r.strip()]})


def _keuze(v):
    return Vorm(KIES, _zeg(v, KIES), f"{_tekst(v)} {v.model.vraag}", {"opties": v.model.opties, "boven": []})


def _speur(v):
    m = v.model
    return Vorm(SPEUR, _zeg(v, SPEUR), _tekst(v), {"wie": m.wie, "regels": m.regels, "opties": m.redenen})


def _verhaal(v):
    voor, na = v.model.antwoordzin
    return Vorm(VERHAAL, _zeg(v, VERHAAL), _tekst(v), {"antwoordzin": f"{voor}{GAT}{na}"})


def _cijfer(v):
    return Vorm(CIJFER, _zeg(v, "deel" if v.invoer == "staart" else CIJFER), _tekst(v))


def _orden(v):
    m = v.model
    if v.vaardigheid == "taal.lezen.ordenen":           # hele zinnen: nummeren in plaats van overschrijven
        return Vorm(NUMMER, _zeg(v, NUMMER), _tekst(v), {"items": m.items})
    lijnen = f" {m.teken} ".join([GAT] * len(m.items)) if m.teken != "/" else ""
    return Vorm(ORDEN, _zeg(v, ORDEN), _tekst(v), {"items": m.items, "lijnen": lijnen})


def _tabel(v):
    return Vorm(TABEL, _zeg(v, TABEL), _tekst(v), {"koppen": v.model.koppen, "rijen": v.model.rijen})


def _lees(v):
    return Vorm(LEES, _zeg(v, LEES), _tekst(v), {"opties": v.model.opties, "tekst": v.model})


def _zin(v):
    from .onderwerp import ONDERWERPEN
    if v.model is None:                                  # "r_men (a of aa?)"
        return Vorm(LANG, _zeg(v, "heel_woord"), f"{_tekst(v)} {GAT}")
    if v.vaardigheid == "taal.zinsontleding.taaldossier":
        return Vorm(ZIN, taaldossier.OPDRACHT[v.data["soort"]], v.tekst)
    if v.data.get("vorm") in ("foutenjager", "hoofdletters"):
        return Vorm(ZIN, _zeg(v, v.data["vorm"]), v.tekst, {"schrijf": True})
    stap = ONDERWERPEN[v.vaardigheid].stappen(v)[0]
    return Vorm(ZIN, FT.in_taal(v, f"{stap.vraag} Onderstreep ze.", f"{stap.vraag_fr} Souligne-les."), v.tekst)


def _zinsdelen(v):
    namen = " · ".join(f"{d} = {Z.NAMEN[d]}" for d in v.data["delen"])
    return Vorm(ZIN, f"Onderstreep elk zinsdeel en schrijf eronder wat het is.\n{namen}", v.tekst, {"ruim": True})


def _woordsoorten(v):
    namen = " · ".join(f"{s} = {W.NAAM[s]}" for s in v.data["soorten"])
    return Vorm(ZIN, f"Schrijf onder elk woord de woordsoort.\n{namen}", v.tekst, {"ruim": True})


def antwoord(v):
    """Het juiste antwoord voor het antwoordblad."""
    if isinstance(v.model, Ordenlijst) and v.vaardigheid == "taal.lezen.ordenen":
        goed = v.antwoord.split(f" {v.model.teken} ")
        return "van boven naar onder: " + ", ".join(str(goed.index(i) + 1) for i in v.model.items)
    return v.verwacht


def zelfde_tekst(a, b):
    """Horen deze 2 vragen bij dezelfde leestekst (dan staat ze er 1 keer)?"""
    return isinstance(a, Leestekst) and isinstance(b, Leestekst) and (a.titel, a.alineas) == (b.titel, b.alineas)
