"""Hoe een vraag op papier staat (werk/afdrukken.md): welke vorm, welke opdracht erboven, en de tekst zonder wat alleen op een scherm
zin heeft. Zonder HTML: dat maakt papier/. vorm(v) = None: deze vraag kan (nog) niet op papier, bv. omdat er een tekening bij hoort."""

import re
from dataclasses import dataclass, field, replace

from . import bladfiguren as BF
from .frans import taalniveau as FT
from .modellen import Breukbalk, Honderdveld, Leestekst, Ordenlijst, Wijzerklok
from .taal import taaldossier
from .taal import woordsoorten as W
from .taal import zinsontleding as Z

# de vormen
KORT, LANG, KIES, CIJFER, VERHAAL, SPEUR, ZIN, ORDEN, NUMMER, TABEL, LEES, TEKEN = (
    "kort", "lang", "kies", "cijfer", "verhaal", "speur", "zin", "orden", "nummer", "tabel", "lees", "teken")
GAT = "___"        # hier schrijft het kind; papier/ maakt er een lijn van

# wat het kind schrijft: een getal of teken (KORT) of woorden (LANG)
GETYPT = {**dict.fromkeys(("getal", "breuk", "duur", "klok", "rest", "eenheid", "vergelijk", "janee", "plek"), KORT),
          **dict.fromkeys(("klokwoord", "getalwoord", "woord", "tekst", "werkwoord", "spelling", "frans"), LANG)}
# hier helpt de tekening alleen: de vraag zelf zegt alles
ZONDER_TEKENING = {("wiskunde.getallen.getallenlijn", s) for s in ("sprong", "temperatuur", "afstand")} | {
    ("wiskunde.eenheden.klok", s) for s in ("later", "vroeger", "naar_woorden")} | {
    ("wiskunde.breuken.van", "van"), ("wiskunde.procenten.van", "van"), ("wiskunde.breuken.herkennen", "geheel")}
# hier hoort de tekening bij de vraag, en het kind schrijft een getal, een breuk of een uur
MET_TEKENING = {("wiskunde.getallen.getallenlijn", "aflezen"), ("wiskunde.breuken.herkennen", "aflezen"),
                ("wiskunde.breuken.herkennen", "getallenas"), ("wiskunde.eenheden.klok", "lezen"), ("wiskunde.eenheden.klok", "24uur"),
                *(("wiskunde.meetkunde.rooster", s) for s in ("omtrek", "oppervlakte")), ("wiskunde.procenten.honderdveld", "aflezen"),
                *(("wiskunde.meetkunde.coordinaten", s) for s in ("aflezen", "assen_aflezen")), ("wiskunde.meetkunde.spiegelen", "symmetrisch"),
                *(("wiskunde.data.grafieken", s) for s in ("staaf", "lijn")), *(("wiskunde.meetkunde.figuren", s) for s in ("grondplan", "ontvouwing")),
                *(("wiskunde.meetkunde.hoeken", s) for s in ("tekening", "vergelijk")), ("wiskunde.meten.echt", "aflezen")}
KLEUREN = {"maal_raster", "figuur", "spiegel_h", "spiegel_v", "verschuiven", "maken"}                    # roosters die het kind inkleurt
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
    "wijzers": ("Teken de wijzers.", ""),
    "lijn": ("Zet een pijl op de juiste plaats.", ""),
    "arceer": ("Arceer de breuk.", ""),
    "raster": ("Kleur de vakjes.", ""),
    "veld": ("Kleur dit deel van het honderdveld.", ""),
    "kruisje": ("Zet een kruisje op de juiste plaats.", ""),
    "snij": ("Teken de sneden in de balk en vul in.", ""),
    "foutenjager": ("In elke zin is 1 woord fout. Schrijf het juist.", ""),
    "hoofdletters": ("Schrijf de zin over, met de hoofdletters.", ""),
}
# van het scherm naar papier; de volgorde telt
OP_PAPIER = [(re.compile(p), r) for p, r in (
    (r"\s*Typ (<|bv\.).*$", ""), (r"\s*\(ja of nee\)", ""), (r"\s*Wat komt op ___\?$", ""), (r"\s*→ verleden tijd$", ""),
    (r"\bTyp\b", "Schrijf"), (r"\btyp\b", "schrijf"), (r"gekleurde zin", "onderstreepte zin"),
    (r"Kies de zin\.", "Omcirkel die zin in de tekst."), (r"Choisis la phrase\.", "Entoure cette phrase dans le texte."),
    (r"Kijk goed: na .* zijn ze weg\. Tellen hoeft niet, schat!", "Tel ze niet: schat!"), (r"phrase en couleur", "phrase soulignée"))]
# in de uitleg op het antwoordblad; wat leeg wordt, valt weg
UITLEG = [(re.compile(p), r) for p, r in (
    (r"^Zet de pijl op .*$", ""), (r": zoom daar in met \+ .*$", "."), (r"^Zet de noemer op (\d+): ", r"Neem \1 stukken: "),
    (r"^Groen: ", "Kleur "), (r"^Groen = (.)", lambda m: m[1].upper()), (r" \(ze zijn aangeduid\)", ""))]
BREUK = re.compile(r"\d+/\d+")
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
            "spellingstappen": _zin, "wijzers": _wijzers, "lijn": _lijn, "balk": _balk, "snij": _snij, "raster": _raster, "veld": _veld, "coord": _kruisje,
            "zinsdelen": _zinsdelen, "woordsoorten": _woordsoorten}.get(v.invoer)
    if maak:
        return maak(v)
    if (v.vaardigheid, soort) in MET_TEKENING:
        return _bij_tekening(v)
    naam = type(m).__name__
    if v.invoer not in GETYPT or not (m is None or naam in TEKSTMODEL | {"Tabel"} or (v.vaardigheid, soort) in ZONDER_TEKENING):
        return None
    return _getypt(v)


def _bij_tekening(v):
    """De tekening hoort bij de vraag; het kind schrijft eronder."""
    tekst, onder = re.sub(r"\s*▼\s*", "", _tekst(v)), GAT + (" u" if v.invoer == "klok" else f" {v.eenheid}" if v.eenheid else "")
    if v.invoer == "vergelijk":                          # "Deze hoek … een rechte hoek"
        tekst, onder = "", re.sub(r"\s*…\s*", f" {GAT} ", tekst)
    id_ = v.invoer if v.invoer in ("janee", "vergelijk") else GETYPT[v.invoer]
    return Vorm(GETYPT[v.invoer], _zeg(v, id_), tekst, {"tekening": v.model if v.data["soort"] != "ontvouwing" else BF.voor(v), "onder": onder})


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
    m, tekst = v.model, _tekst(v)
    beeld = m.balken or BF.voor(v)
    boven = [r for r in m.boven if r.strip() and beeld is None]
    if any(GETEKEND.search(r) for r in boven):
        return None
    if isinstance(beeld, BF.Turven):                     # wat boven de turven stond, hoort nu in de vraag
        tekst = tekst.replace("knikkers. ", f"knikkers. {m.boven[0].rstrip(':')}. ", 1)
    return Vorm(KIES, _zeg(v, KIES), tekst, {"opties": m.opties, "boven": boven, **({"tekening": beeld} if beeld else {})})


# ---- het kind tekent zelf ----

def _wijzers(v):
    return Vorm(TEKEN, _zeg(v, "wijzers"), re.sub(r"^Zet de klok op (.*)\.$", r"\1", v.tekst), {"tekening": Wijzerklok(0, wijzers=False)})


def _lijn(v):
    lijn = _fijne_lijn(v)
    return lijn and Vorm(TEKEN, _zeg(v, "lijn"), re.sub(r"^Duid (.*) aan op de getallenlijn\.$", r"\1", v.tekst), {"tekening": lijn})


def _fijne_lijn(v):
    """Op papier kan je niet inzoomen: de lijn krijgt dan 10 keer zoveel streepjes. None als ook dat niet volstaat."""
    lijn = v.model
    for fijner in (lijn, replace(lijn, stap=lijn.stap / 10, label_elke=lijn.label_elke * 10)):
        if v.antwoord in fijner.streepjes():
            return fijner
    return None


def _balk(v):
    """Arceren, of dezelfde breuk met meer stukken (op het scherm kiest het kind de noemer; hier is de balk al verdeeld)."""
    breuk = BREUK.search(v.tekst)[0]
    noemer = _noemer(v)
    onder = {} if noemer == v.model.noemer else {"onder": f"{breuk} = {GAT}"}
    return Vorm(TEKEN, _zeg(v, "arceer"), breuk, {"tekening": Breukbalk(noemer), **onder})


def _noemer(v):
    return int(v.verwacht.split("/")[1]) if v.data["soort"] == "balk" else v.model.noemer


def _snij(v):
    m = v.model
    som = v.tekst.split(":")[0] if m.op else BREUK.search(v.tekst)[0]
    onder = f"{som} = {GAT} {m.op} {GAT} = {GAT}" if m.op else f"{som} = {GAT}"
    return Vorm(TEKEN, _zeg(v, "snij"), v.tekst, {"tekening": m, "onder": onder})


def _raster(v):
    if v.data.get("soort") not in KLEUREN:
        return None
    return Vorm(TEKEN, _zeg(v, "raster"), re.sub(r": kleur de vakjes (rechts van|onder) de as\.$", ".", v.tekst), {"tekening": v.model})


def _veld(v):
    return Vorm(TEKEN, _zeg(v, "veld"), re.sub(r"^Kleur (.*) van het honderdveld\.$", r"\1", v.tekst), {"tekening": v.model})


def _kruisje(v):
    """Op een schatkaart of in een assenstelsel: het punt, of de weg ernaartoe."""
    tekst = re.sub(r"^Zet een kruisje op (?:het punt )?(.*)\.$| Zet een kruisje waar je uitkomt\.$", lambda m: m[1] or "", v.tekst)
    return Vorm(TEKEN, _zeg(v, "kruisje"), tekst, {"tekening": v.model})


def opgelost(v):
    """De tekening zoals ze moet worden, of None als er niets te tekenen is."""
    m = v.model
    if v.invoer == "wijzers":
        return Wijzerklok(int(v.antwoord))
    if v.invoer == "lijn":
        return replace(_fijne_lijn(v), pijl=v.antwoord)
    if v.invoer == "balk":
        noemer = _noemer(v)
        return Breukbalk.van(int(v.antwoord * noemer), noemer)
    if v.invoer == "snij":
        teller, noemer = map(int, v.verwacht.split("/")) if not m.op else (0, 0)
        return replace(m.uitkomst, label="") if m.op else Breukbalk.van(teller, noemer)
    if v.invoer == "raster":
        return replace(m, gekleurd={tuple(map(int, vak.split(","))) for vak in v.antwoord.split()})
    if v.invoer == "veld":
        return Honderdveld(set(range(int(v.antwoord))))
    if v.invoer == "coord":
        plaats = next((x, y) for x in m.xs() for y in m.ys() if m.naam(x, y) == v.antwoord)
        return replace(m, punten={**m.punten, plaats: "✘"})
    return None


def uitleg(regel):
    """Een regel uitleg zonder wat alleen op een scherm zin heeft ("" = laat maar weg)."""
    for patroon, nieuw in UITLEG:
        regel = patroon.sub(nieuw, regel)
    return regel.strip()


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
    if v.invoer == "raster":
        return "zie de tekening"
    if v.invoer == "snij" and v.model.op:
        return v.model.uitkomst.label
    return v.verwacht


def zelfde_tekst(a, b):
    """Horen deze 2 vragen bij dezelfde leestekst (dan staat ze er 1 keer)?"""
    return isinstance(a, Leestekst) and isinstance(b, Leestekst) and (a.titel, a.alineas) == (b.titel, b.alineas)
