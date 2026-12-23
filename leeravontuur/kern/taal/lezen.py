"""Taal › Begrijpend lezen (T8, 0.62; werk/afgewerkt/taal/begrijpend-lezen.md): een leestekst met vragen. Zonder
curses.

De teksten staan in inhoud/taal/lezen/teksten.json (Claude schreef ze, een reviewer keek ze na, de ontwikkelaar leest ze na).
Een reeks = één tekst: al zijn vragen na elkaar (Oefenaar: `reeks_vragen`), en na een vraag met "waar": true meteen
"Waar staat het?": het kind duidt de zin aan waar het antwoord staat (terugzoeken).
- Een meerkeuzevraag bij de tekst: invoer "leestekst" (zoals de meerkeuze: geen tweede kans, raden is te makkelijk).
- Waar staat het?: invoer "leestekst_zin"; het antwoord is het nummer van een zin (vanaf 0, over de hele tekst; een
  regel van een lijst telt als een zin). Hier wel een tweede kans: er zijn veel zinnen.
Sinds 1.3.1 (werk/afgewerkt/taal/leesteksten.md) kiest het kind zelf: `keuze` geeft 3 teksten die het nog niet las, met hun thema;
na de laatste vraag volgt een weetje (`weetje`). Las het alles al, dan eerst wat het langst geleden is.
Sinds 1.5.0 heeft een tekst twee reeksen vragen: `vragen` en `vragen_b` (meer denkwerk, andere ids). De eerste keer krijgt het
kind reeks A, de tweede keer B, daarna telkens de reeks van het langst geleden (`reeks_van`).
Sinds 1.10.0 zijn er ook lange teksten (veld `paginas`): elke alinea is een pagina, en de vragen gaan door elkaar over alle
pagina's. Bij de keuze staat er dan "lang, 6 pagina's" bij.
Na het nakijken licht de zin op waar het antwoord staat (`bron`); tijdens de vraag de zin waarover het gaat (`licht`).
De tweede tip zegt in welke alinea het staat (de terminal slaat die pagina open).
"""

import json
import random
import re
from functools import lru_cache
from pathlib import Path

from ..modellen import Leestekst, meerkeuze
from ..onderwerp import Onderwerp, Vraag
from ..werkwijze import met_punt

PAD = Path(__file__).resolve().parent.parent.parent / "inhoud" / "taal" / "lezen" / "teksten.json"
PREFIX = "lt"
PAD_SOORTEN = PAD.with_name("tekstsoorten.json")  # Tekstsoorten (T9): korte stukjes, elk met een paar vragen

# de denkfouten (hoogstens 2 regels, verklappen het antwoord niet)
DENKFOUT_TEKST = {
    "bl_eigen_kennis": "Dat kan kloppen, maar staat het ook in de tekst? Zoek de zin waar het staat.",
    "bl_woorden_uit_tekst": "Die woorden staan wel in de tekst, maar ze passen niet bij deze vraag. Lees de vraag nog eens.",
    "bl_verwijs_dichtstbij": "Lees de zin ervoor: welk woord past echt op die plaats? Het is niet altijd het dichtste.",
    "bl_niet_alles": "Je las maar een stukje. Staat er nog iets in de tekst dat het antwoord verandert?",
    "bl_te_ver": "Dat staat er niet en volgt er ook niet uit. Wat kan je zeker afleiden uit de tekst?",
    "bl_volgorde": "Let op woorden als eerst, daarna, toen en pas: wat gebeurde wanneer?",
    "bl_oorzaak_gevolg": "Je haalt oorzaak en gevolg door elkaar: wat gebeurde eerst, en wat kwam daardoor?",
    "bl_signaal": "Kijk goed naar het signaalwoord: een tegenstelling, een reden, een gevolg, een voorbeeld of de tijd?",
    "bl_feit_mening": "Kan je het nagaan? Dan is het een feit. Vindt iemand iets mooi, goed of beter? Dan is het een mening.",
    "bl_betrouwbaar": "Wie zegt dat, en wil die iets verkopen? Een betrouwbare bron heeft er niets aan te winnen.",
    "bl_doel": "Kijk naar de hele tekst: wil de schrijver je iets leren, iets laten doen, overtuigen of laten genieten?",
    "bl_detail": "Dat staat erin, maar het is maar één stukje. Waarover gaat de hele tekst?",
    "bl_woord": "Lees de hele zin met het woord, en de zin erna. Welke betekenis past daar?",
    "bl_tabel": "Zoek eerst de juiste rij en dan de juiste kolom. Lees het vakje waar ze elkaar kruisen.",
    "bl_zelfde_woord": "In die zin staat wel een woord uit de vraag, maar staat het antwoord er ook in? Lees verder.",
    "bl_terugzoeken": "Zoek een belangrijk woord uit de vraag in de tekst, en lees die zin en de zin erna goed.",
    # T9: verhalen en gedichten (literatuur), tekstsoorten
    "lt_bijpersonage": "Die persoon komt erin voor, maar draait het verhaal om hem of haar? Wie doet en voelt het meest?",
    "lt_thema_onderwerp": "Dat komt in het verhaal voor, maar waar gaat het eigenlijk om? Denk aan wat de personen voelen.",
    "lt_tijd_plaats": "Zoek woorden die zeggen waar of wanneer het gebeurt: een plek, een dag, een seizoen.",
    "lt_verteller": "Staat er ‘ik’ buiten de gesprekken? Dan vertelt iemand uit het verhaal. Anders iemand erbuiten.",
    "lt_rijm_letters": "Rijm hoor je op het einde van een woord, niet aan het begin. Zeg beide woorden zacht na.",
    "bl_vergelijk": "Lees wat elke schrijver vindt, en waarom. Hou de twee meningen goed uit elkaar.",
    "bl_leesaanpak": "Kijk eerst naar de titel en de tussentitels: daar zie je waar elk stuk over gaat.",
    "ts_onderwerp_doel": "Dat is waarover het gaat. Maar wat wil de schrijver? Iets leren, laten doen, overtuigen?",
    "ts_kenmerk": "Kijk hoe de tekst eruitziet: een lijstje, stappen, een aanspreking, rijm, tussentitels of een tabel?",
    "ts_index_inhoud": "De inhoudstafel staat vooraan (de hoofdstukken), het register achteraan (van a tot z).",
    "ts_bladzijde": "Zoek eerst het juiste woord of hoofdstuk, en lees dan het getal op dezelfde regel.",
    "ts_legende": "Zoek het teken eerst in de legende: daar staat wat het betekent. Kijk dan pas op de kaart.",
}
DENKFOUTEN = {
    "bl_eigen_kennis": "kiest wat hij zelf weet, niet wat in de tekst staat",
    "bl_woorden_uit_tekst": "kiest woorden uit de tekst die de vraag niet beantwoorden",
    "bl_verwijs_dichtstbij": "neemt een ander naamwoord uit de buurt als verwijzing",
    "bl_niet_alles": "las maar een stuk van de tekst; verderop verandert het antwoord",
    "bl_te_ver": "trekt een besluit dat niet uit de tekst volgt",
    "bl_volgorde": "haalt de volgorde van de gebeurtenissen door elkaar",
    "bl_oorzaak_gevolg": "haalt oorzaak en gevolg door elkaar",
    "bl_signaal": "begrijpt het signaalwoord verkeerd",
    "bl_feit_mening": "haalt feit en mening door elkaar",
    "bl_betrouwbaar": "gelooft een bron die iets wil verkopen",
    "bl_doel": "ziet het doel van de tekst verkeerd",
    "bl_detail": "kiest een detail in plaats van de hoofdgedachte",
    "bl_woord": "kiest een betekenis die niet in de zin past",
    "bl_tabel": "leest de verkeerde rij of kolom van de tabel",
    "bl_zelfde_woord": "duidt een zin aan met een woord uit de vraag, maar zonder het antwoord",
    "bl_terugzoeken": "vindt de zin met het antwoord niet terug",
    "lt_bijpersonage": "kiest een bijpersonage als hoofdpersonage",
    "lt_thema_onderwerp": "noemt een ding uit het verhaal in plaats van het thema",
    "lt_tijd_plaats": "vindt niet waar of wanneer het verhaal speelt",
    "lt_verteller": "herkent de verteller niet (ik-verteller of buitenstaander)",
    "lt_rijm_letters": "zoekt rijm aan het begin van een woord",
    "bl_vergelijk": "haalt de meningen van twee schrijvers door elkaar",
    "bl_leesaanpak": "gebruikt de titel en de tussentitels niet om te zoeken",
    "ts_onderwerp_doel": "haalt het onderwerp en het doel van een tekst door elkaar",
    "ts_kenmerk": "herkent de tekstsoort niet aan haar kenmerken",
    "ts_index_inhoud": "haalt de inhoudstafel en het register door elkaar",
    "ts_bladzijde": "leest het verkeerde bladzijdenummer af",
    "ts_legende": "kijkt niet in de legende van de kaart",
}

# soort -> de eerste tip (de aanpak); de tweede zegt waar het staat (of een tweede aanpak)
TIPS = {
    "letterlijk": "Het staat er letterlijk. Zoek een belangrijk woord uit de vraag in de tekst.",
    "tabel": "Zoek in de tabel eerst de juiste rij en dan de juiste kolom.",
    "volgorde": "Zoek de gebeurtenissen in de tekst. Let op woorden als eerst, daarna, toen en pas.",
    "oorzaak": "Waarom gebeurde het? Let op woorden als omdat, want, daardoor, zo.",
    "verwijs": "Lees de zin vóór de gekleurde zin. Wie of wat werd daar genoemd?",
    "signaal": "Wat doet het woord: een tegenstelling (maar, toch), een reden (want, omdat) of iets erbij (ook, bovendien)?",
    "woord": "Lees de zin met het woord en de zin erna. Welke betekenis past daar?",
    "conclusie": "Het staat er niet letterlijk. Wat doen of zeggen de personen? Wat leer je daaruit?",
    "hoofdgedachte": "Een goede titel of hoofdgedachte past bij de hele tekst, niet bij één stukje.",
    "doel": "Wil de schrijver je iets leren, iets laten doen, je overtuigen of je laten genieten?",
    "mening": "Een feit kan je nagaan. Een mening is wat iemand vindt: mooi, prachtig, beter, moet …",
    "betrouwbaar": "Wie schreef het? Wil die iets verkopen, of weet die er echt veel van?",
    "waar": "Zoek een belangrijk woord uit de vraag in de tekst. Kies de zin waar het antwoord echt staat.",
    # T9: verhalen, gedichten, twee teksten, tussentitels, tekstsoorten
    "personage": "Over wie gaat het verhaal vooral? Wie doet, denkt en voelt het meest?",
    "plaats_tijd": "Zoek woorden die zeggen waar en wanneer: een plek, een dag, een uur, een seizoen.",
    "thema": "Het thema is geen ding uit het verhaal. Wat leert of voelt de hoofdpersoon?",
    "verteller": "Staat er ‘ik’ buiten de gesprekken? Dan vertelt iemand uit het verhaal zelf.",
    "rijm": "Rijm hoor je op het einde van een woord: raam en naam. Zeg de woorden zacht na.",
    "vergelijk": "Zoek wat elke schrijver vindt, en waarom. Waarin zijn ze het eens, waarin niet?",
    "leesaanpak": "Kijk naar de titel en de tussentitels. Onder welke titel zou het antwoord staan?",
    "kenmerk": "Hoe ziet de tekst eruit? Een lijstje, stappen, een aanspreking, rijm of tussentitels?",
    "inhoud": "Een inhoudstafel staat vooraan en volgt de hoofdstukken, met de bladzijde erbij.",
    "register": "Een register staat achteraan: de woorden van a tot z, met de bladzijden erbij.",
    "legende": "Zoek het teken in de legende. Daar staat wat het betekent.",
}
TIP_ZONDER_BRON = {
    "hoofdgedachte": "Lees de titel, de eerste en de laatste alinea nog eens. Waarover gaat het telkens?",
    "doel": "Kijk hoe de tekst eruitziet: een lijst met stappen, een brief, een verhaal, reclame?",
    "mening": "Zoek woorden die zeggen wat iemand vindt, zoals prachtig, vinden of moet.",
    "betrouwbaar": "Zou de maker van het product ooit zeggen dat het niet werkt?",
    "signaal": "Lees de zin ervoor en de gekleurde zin na elkaar. Hoe hangen ze samen?",
    "conclusie": "Lees het stuk rond de gekleurde zin nog eens. Wat volgt eruit?",
    "personage": "Tel eens wie het vaakst genoemd wordt, en wiens gevoelens je leest.",
    "thema": "Zeg in één zin wat de hoofdpersoon leert of voelt. Dat is het thema.",
    "verteller": "Zoek een zin buiten de aanhalingstekens. Staat daar ik, mij of mijn?",
    "rijm": "Rijmwoorden eindigen op dezelfde klank: bruin en tuin, maan en gaan.",
    "vergelijk": "Lees de twee stukken na elkaar. Wat vindt de eerste, en wat de tweede?",
    "leesaanpak": "Lees alleen de tussentitels. Welke past het best bij de vraag?",
    "kenmerk": "Denk aan de soorten: instructie, brief, verhaal, gedicht, affiche, artikel.",
    "inhoud": "Zoek eerst het juiste hoofdstuk. Het getal op die regel is de bladzijde.",
    "register": "Zoek het woord op de plaats van zijn eerste letter in het alfabet.",
    "legende": "Kijk eerst naar de legende onder de kaart, dan pas naar de kaart.",
}
KOP = {"letterlijk": "SOORTEN VRAGEN", "tabel": "SOORTEN VRAGEN", "conclusie": "SOORTEN VRAGEN",
       "volgorde": "SIGNAALWOORDEN", "oorzaak": "SIGNAALWOORDEN", "signaal": "SIGNAALWOORDEN",
       "verwijs": "TIJDENS HET LEZEN", "woord": "TIJDENS HET LEZEN", "hoofdgedachte": "NA HET LEZEN",
       "doel": "LEESDOELEN", "mening": "FEIT OF MENING", "betrouwbaar": "FEIT OF MENING", "waar": "SOORTEN VRAGEN",
       "personage": "VERHALEN EN GEDICHTEN", "plaats_tijd": "VERHALEN EN GEDICHTEN", "thema": "VERHALEN EN GEDICHTEN",
       "verteller": "VERHALEN EN GEDICHTEN", "rijm": "VERHALEN EN GEDICHTEN", "vergelijk": "FEIT OF MENING",
       "leesaanpak": "VOOR HET LEZEN", "kenmerk": "SOORTEN TEKSTEN", "inhoud": "SOORTEN TEKSTEN",
       "register": "SOORTEN TEKSTEN", "legende": "SOORTEN TEKSTEN"}
SPIEKBRIEF = [
    ("Begrijpend lezen", "accent"),
    ("", ""),
    ("VOOR HET LEZEN", "accent"),
    ("  Lees de titel. Waarover zal het gaan?", ""),
    ("  Wat weet je er al over?", ""),
    ("  Iets opzoeken? Kijk eerst naar de tussentitels.", ""),
    ("", ""),
    ("TIJDENS HET LEZEN", "accent"),
    ("  Een moeilijk woord? Lees de zin ervoor en erna.", ""),
    ("  hij, zij, het, die, daar: naar wie of wat wijst het?", ""),
    ("  Kijk in de zin ervoor.", ""),
    ("", ""),
    ("NA HET LEZEN", "accent"),
    ("  Wat is het belangrijkste? Zeg het in één zin.", ""),
    ("", ""),
    ("SOORTEN VRAGEN", "accent"),
    ("  Het staat er letterlijk: zoek een woord uit de vraag.", ""),
    ("  Het staat er niet letterlijk: wat kan je afleiden?", ""),
    ("  Een tabel: eerst de rij, dan de kolom.", ""),
    ("", ""),
    ("SIGNAALWOORDEN", "accent"),
    ("  reden: want, omdat · gevolg: daarom, daardoor", ""),
    ("  tegenstelling: maar, toch · erbij: ook, bovendien", ""),
    ("  tijd: eerst, daarna, toen, pas, ten slotte", ""),
    ("", ""),
    ("FEIT OF MENING", "accent"),
    ("  feit: kan je nagaan (102 meter, 3 eieren)", ""),
    ("  mening: iemand vindt iets (mooi, beter, moet)", ""),
    ("  Betrouwbaar? Wie schreef het, wil die iets verkopen?", ""),
    ("  Twee schrijvers? Wat vindt elk, en waarom?", ""),
    ("", ""),
    ("LEESDOELEN", "accent"),
    ("  informeren: je leert iets", ""),
    ("  instructie: je leest hoe je iets doet", ""),
    ("  overtuigen: de schrijver wil je iets laten vinden", ""),
    ("  genieten: een verhaal of gedicht", ""),
    ("", ""),
    ("VERHALEN EN GEDICHTEN", "accent"),
    ("  hoofdpersonage: over wie het vooral gaat", ""),
    ("  plaats en tijd: waar en wanneer het gebeurt", ""),
    ("  thema: waar het eigenlijk om draait (vriendschap …)", ""),
    ("  ik-verteller: iemand uit het verhaal vertelt", ""),
    ("  rijm: dezelfde klank op het einde (raam, naam)", ""),
    ("", ""),
    ("SOORTEN TEKSTEN", "accent"),
    ("  instructie: stappen na elkaar, wat je nodig hebt", ""),
    ("  brief: een aanspreking, een groet, een naam", ""),
    ("  affiche: wat, wanneer, waar, kort en opvallend", ""),
    ("  artikel: een titel, tussentitels, feiten", ""),
    ("  inhoudstafel: vooraan, de hoofdstukken in volgorde", ""),
    ("  register (index): achteraan, woorden van a tot z", ""),
    ("  kaart: de legende zegt wat elk teken betekent", ""),
]
NIEUW, ANDERE, GELEZEN = range(3)  # hoe goed kent het kind een tekst al? (op_volgorde: in deze volgorde)
STAND_TEKST = {NIEUW: "", ANDERE: "las je al, nieuwe vragen", GELEZEN: "las je al"}
KEUZE_INFO = {ANDERE: "Je las al deze teksten al. Bij sommige horen nog nieuwe vragen: die komen eerst.",
              GELEZEN: "Je las al deze teksten al. Eerst komt wat het langst geleden is."}
LANG = "lang, {} pagina's"   # bij de keuze, voor een tekst met het veld paginas
WAAR_VRAAG = "Waar staat het antwoord? Kies de zin. ({vraag})"
STOPWOORDEN = {"waarom", "wanneer", "hoeveel", "welke", "wordt", "werd", "deze", "die", "het", "een", "zich",
               "staat", "zijn", "haar", "hebben", "heeft", "moet", "doen", "deed", "nadat", "meteen", "tekst"}


@lru_cache(maxsize=None)
def laad(pad):
    """De teksten van een JSON-bestand (teksten.json of tekstsoorten.json), als tuple."""
    return tuple(json.loads(pad.read_text(encoding="utf-8"))["teksten"])


def teksten():
    """Alle teksten van Teksten lezen."""
    return laad(PAD)


def tekst(id_, pad=PAD):
    return next((t for t in laad(pad) if t["id"] == id_), None)


def alle_vragen(t):
    """De vragen van de twee reeksen (een tekst zonder tweede reeks: alleen de eerste)."""
    return t["vragen"] + t.get("vragen_b", [])


def regels_van_blok(a):
    """De zinnen van een blok: een alinea (lijst van zinnen), {"lijst": [regels]} (een tabel of opsomming),
    {"strofe": [versregels]} (een gedicht) of {"kop": tussentitel}."""
    if isinstance(a, dict):
        return [a["kop"]] if "kop" in a else list(a.get("lijst") or a["strofe"])
    return list(a)


def eenheden(t):
    """[(alinea, zin)]: alle zinnen van de tekst op een rij (een regel van een lijst en een tussentitel tellen als een
    zin)."""
    return [(i, z) for i, a in enumerate(t["alineas"]) for z in regels_van_blok(a)]


def zoek(t, fragmenten):
    """De nummers van de zinnen waar deze stukjes tekst in staan."""
    if isinstance(fragmenten, str):
        fragmenten = [fragmenten]
    zinnen = eenheden(t)
    return tuple(sorted({n for f in fragmenten for n, (_, z) in enumerate(zinnen) if f in z}))


def model_van(t, q=None, waar=False):
    alineas = [(isinstance(a, dict), regels_van_blok(a)) for a in t["alineas"]]
    licht = zoek(t, q["licht"]) if q and q.get("licht") and not waar else ()
    bron = zoek(t, q["bron"]) if q and q.get("bron") else ()
    koppen = tuple(n for n, (i, _) in enumerate(eenheden(t)) if isinstance(t["alineas"][i], dict)
                   and "kop" in t["alineas"][i])
    return Leestekst(t["titel"], alineas, licht=licht, bron=bron, koppen=koppen)


def woorden(tekst):
    return {w for w in re.findall(r"[^\W\d_]+", tekst.lower()) if len(w) >= 4 and w not in STOPWOORDEN}


class TekstenLezen(Onderwerp):
    id = "taal.lezen.teksten"
    naam = "Teksten lezen"
    omschrijving = "een tekst lezen en vragen beantwoorden"
    denkfouten = DENKFOUTEN
    hele_tekst = True  # Oefenaar: een reeks = de vragen van één tekst (reeks_vragen)
    zelf_kiezen = True  # Oefenaar: eerst kiest het kind een tekst (keuze)
    prefix = PREFIX  # het begin van de groep (lt/tekst/vraag): nooit hernoemen (bewaarde sleutels)
    pad = PAD
    # de teksten voor het kind: een subklasse (Frans › Teksten lezen, F7) zet er eigen teksten in
    DENKFOUT_TEKST, TIPS, TIP_ZONDER_BRON, KOP, SPIEKBRIEF = DENKFOUT_TEKST, TIPS, TIP_ZONDER_BRON, KOP, SPIEKBRIEF
    WAAR_VRAAG = WAAR_VRAAG
    ZIN_FOUT = ("bl_zelfde_woord", "bl_terugzoeken")  # Waar staat het?: een woord uit de vraag, of gewoon mis

    def zoek_tekst(self, id_):
        return tekst(id_, self.pad)

    # ---- de teksten en de vragen --------------------------------------------------
    def teksten_voor(self, p):
        return [t for t in laad(self.pad) if int(t["leerjaar"]) in p["leerjaren"]]

    def reeks_klaar(self, vragen):
        for v in vragen:  # in het resultaat en bij Fouten opnieuw volgt 'Waar staat het?' niet meer
            v.data.pop("waar_volgt", None)

    def gelezen(self, gezien):
        """{tekst-id: {vraag-id: de laatste dag dat het kind ze kreeg}}. gezien = {sleutel: dag}
        (opslag.laatst_gezien)."""
        uit = {}
        for sleutel, dag in gezien.items():
            delen = (self.onderwerp_van_sleutel(sleutel) or "").split("/")
            if len(delen) >= 3:
                van_tekst = uit.setdefault(delen[1], {})
                van_tekst[delen[2]] = max(dag, van_tekst.get(delen[2], ""))
        return uit

    @staticmethod
    def reeks_van(t, dagen):
        """(de vragen van de reeks die nu aan de beurt is, de laatste dag dat het kind ze kreeg of ""). dagen =
        gelezen()[tekst]. Eerst A, dan B, daarna telkens de reeks van het langst geleden."""
        reeksen = [t["vragen"]] + ([t["vragen_b"]] if t.get("vragen_b") else [])
        return min(((r, max((dagen.get(q["id"], "") for q in r), default="")) for r in reeksen), key=lambda x: x[1])

    def op_volgorde(self, leerjaar, gezien=None, rng=None):
        """[(tekst, stand)]: eerst wat het kind nooit las (NIEUW, door elkaar), dan wat het las maar waar nog andere
        vragen bij horen (ANDERE), dan de rest (GELEZEN); telkens wat het langst geleden is eerst."""
        rng = rng or random
        gelezen = self.gelezen(gezien or {})
        alle = self.teksten_voor(self.parameters(self.jaar_voor(leerjaar)))
        rng.shuffle(alle)

        def stand(t):
            dagen = gelezen.get(t["id"])
            if not dagen:
                return NIEUW, ""
            return GELEZEN if self.reeks_van(t, dagen)[1] else ANDERE, max(dagen.values())
        return [(t, stand(t)[0]) for t in sorted(alle, key=stand)]

    def keuze(self, leerjaar, gezien=None, rng=None, aantal=3):
        """De teksten waaruit het kind kiest, [(tekst, stand)]: nieuwe teksten eerst, en liefst elk een ander
        thema (nooit een oude tekst om een ander thema te hebben). Er is altijd een gewone tekst bij, desnoods een die
        het al las: niet elk kind heeft tijd of zin voor een lange."""
        rij = self.op_volgorde(leerjaar, gezien, rng)
        nieuw = [x for x in rij if x[1] == NIEUW]
        uit = []
        for x in nieuw:
            if x[0].get("thema") not in {t.get("thema") for t, _ in uit}:
                uit.append(x)
        uit += [x for x in nieuw if x not in uit] + rij[len(nieuw):]
        gewoon = next((i for i, (t, _) in enumerate(uit) if not t.get("paginas")), 0)
        if gewoon >= aantal:
            uit.insert(aantal - 1, uit.pop(gewoon))
        return uit[:aantal]

    def keuze_tekst(self, rij):
        """Wat het kind bij de keuze leest: ([(titel, uitleg)], een zin erboven of None)."""
        opties = [(t["titel"], " · ".join(x for x in (t.get("thema"), LANG.format(t["paginas"]) if t.get("paginas") else "",
                                                      STAND_TEKST[stand]) if x)) for t, stand in rij]
        return opties, KEUZE_INFO.get(min(stand for _, stand in rij))

    def reeks_vragen(self, leerjaar, gezien=None, rng=None, tekst=None):
        """De vragen van één tekst, in volgorde (met 'waar staat het?' na een vraag met waar): de reeks die aan de beurt
        is. tekst = wat het kind
        koos; anders een die het nog niet las, of die het langst geleden las."""
        rng = rng or random
        leerjaar = self.jaar_voor(leerjaar)
        t = tekst or self.op_volgorde(leerjaar, gezien, rng)[0][0]
        return self.vragen_van(t, self.reeks_van(t, self.gelezen(gezien or {}).get(t["id"], {}))[0], rng, leerjaar)

    def vragen_van(self, t, reeks, rng, leerjaar):
        """De vragen van één reeks (t["vragen"] of t["vragen_b"]) van deze tekst, in volgorde."""
        uit = []
        for q in reeks:
            uit.append(self.vraag(t, q, rng, leerjaar=leerjaar))
            if q.get("waar"):
                uit[-1].data["waar_volgt"] = True  # na het nakijken nog niet tonen waar het staat
                uit.append(self.vraag(t, q, rng, waar=True, leerjaar=leerjaar))
        return uit

    def weetje(self, vragen):
        """Het weetje bij de tekst van deze vragen ("Wist je dat?"), of None."""
        ids = {v.data.get("tekst") for v in vragen}
        t = self.zoek_tekst(ids.pop()) if len(ids) == 1 else None
        return t.get("weetje") if t else None

    def maak_met(self, p, rng, data=None):
        groep = (data or {}).get("onderwerp") or ""
        delen = groep.split("/")
        t = self.zoek_tekst(delen[1]) if len(delen) >= 3 and delen[0] == self.prefix else None
        q = next((x for x in alle_vragen(t) if x["id"] == delen[2]), None) if t else None
        waar = len(delen) == 4 and delen[3] == "waar" and q is not None and bool(q.get("bron"))
        if q is None:  # een willekeurige vraag (Herhalen met oude data, of zonder data)
            t = rng.choice(self.teksten_voor(p))
            q = rng.choice(alle_vragen(t))
            waar = False
        return self.vraag(t, q, rng, waar=waar)

    def vraag(self, t, q, rng, waar=False, leerjaar=None):
        groep = f"{self.prefix}/{t['id']}/{q['id']}" + ("/waar" if waar else "")
        d = {"onderwerp": groep, "tekst": t["id"], "vraag": q["id"], "soort": "waar" if waar else q["soort"],
             "waar": waar}
        sleutel = f"{self.id}:{groep}"
        m = model_van(t, q, waar)
        if waar:
            juist = m.bron[0]
            zin = eenheden(t)[juist][1]
            v = Vraag(self.id, sleutel, self.WAAR_VRAAG.format(vraag=q["vraag"]), juist, "", d, invoer="leestekst_zin",
                      model=m, verwacht_tekst=f"‘{zin}’")
        else:
            mk = meerkeuze([q["juist"], *q["fout"]], q["juist"], rng)
            m.opties, m.juist = mk["model"].opties, mk["model"].juist
            v = Vraag(self.id, sleutel, q["vraag"], q["juist"], "", d, invoer="leestekst", model=m,
                      verwacht_tekst=mk["verwacht_tekst"])
        if leerjaar:
            v.leerjaar = leerjaar
        return v

    def tq(self, v):
        t = self.zoek_tekst(v.data["tekst"])
        return t, next(q for q in alle_vragen(t) if q["id"] == v.data["vraag"])

    def onderwerp_van_sleutel(self, sleutel):
        return self.groep_van_sleutel(sleutel, self.prefix)

    # ---- nakijken ------------------------------------------------------------------
    def lees_vraag(self, v, tekst_):
        if v.invoer == "leestekst_zin":
            t = (tekst_ or "").strip().lower().removeprefix("zin").strip()
            return int(t) - 1 if t.isdigit() else None
        opties = list(v.model.opties)
        t = (tekst_ or "").strip()
        if t[:1].lower() in "abcd"[:len(opties)] and (len(t) == 1 or t[1:2] == ")"):
            return opties["abcd".index(t[0].lower())]
        return t if t in opties else None

    def nakijken(self, v, getal):
        if v.invoer == "leestekst_zin":
            return getal in v.model.bron
        return getal == v.antwoord

    def diagnose(self, v, getal):
        t, q = self.tq(v)
        if v.invoer == "leestekst_zin":
            if getal is None or getal in v.model.bron:
                return None
            zinnen = eenheden(t)
            gekozen = zinnen[getal][1] if 0 <= getal < len(zinnen) else ""
            code = self.ZIN_FOUT[0] if woorden(gekozen) & woorden(q["vraag"]) else self.ZIN_FOUT[1]
        else:
            code = q["fout"].get(getal)
        return (code, self.DENKFOUT_TEKST[code]) if code in self.DENKFOUT_TEKST else None

    def uitleg(self, v):
        t, q = self.tq(v)
        if v.data["waar"]:
            return [q.get("uitleg") or f"Het antwoord staat in de zin {met_punt(v.verwacht)}"]
        if v.data.get("waar_volgt"):  # de uitleg citeert de zin: die zoekt het kind nu zelf
            return ["Waar staat dat in de tekst? Dat zoek je in de volgende vraag."]
        return [q.get("uitleg") or f"Het juiste antwoord is {met_punt(q['juist'])}"]

    # ---- hulp ----------------------------------------------------------------------
    def alinea(self, v):
        """De alinea (vanaf 1) waar het antwoord staat, of None."""
        if not v.model.bron:
            return None
        t, _ = self.tq(v)
        return eenheden(t)[v.model.bron[0]][0] + 1

    def tips(self, v):
        soort = v.data["soort"]
        n = self.alinea(v)
        blokken = self.tq(v)[0]["alineas"]
        blok = blokken[n - 1] if n else None
        kop = next((a["kop"] for a in reversed(blokken[:n - 1]) if isinstance(a, dict) and "kop" in a), None) \
            if n else None
        if isinstance(blok, dict) and blok.get("vorm") == "regels":  # een kop van een e-mail, een woordenboek …
            tweede = "Het staat in de regels onder elkaar. Kijk daar nog eens goed."
        elif isinstance(blok, dict) and "lijst" in blok:  # een lijstje of een tabel telt een kind niet als een alinea
            lijstje = all(r.startswith("- ") or re.match(r"\d+\. ", r) for r in blok["lijst"][1:])  # opsomming, stappen
            tweede = f"Het staat in {'het lijstje' if lijstje else 'de tabel'}. Kijk daar nog eens goed."
        elif isinstance(blok, dict) and "strofe" in blok:  # een gedicht: de hoeveelste strofe
            nr = sum(isinstance(a, dict) and "strofe" in a for a in blokken[:n])
            tweede = f"Het staat in strofe {nr}. Lees die strofe nog eens goed."
        elif isinstance(blok, dict):
            tweede = "Het staat in een tussentitel. Lees de vette titels in de tekst."
        elif kop:  # een tekst met tussentitels: de tussentitel wijst de weg (zo zoek je ook in een echte tekst)
            tweede = f"Het staat onder de tussentitel ‘{kop}’. Lees dat stuk nog eens goed."
        elif n:  # het hoeveelste stuk gewone tekst (een lijstje of een tabel telt niet mee)
            nr = sum(not isinstance(a, dict) for a in blokken[:n])
            tweede = f"Het staat in alinea {nr}. Lees die alinea nog eens goed."
        else:
            tweede = self.TIP_ZONDER_BRON.get(soort, "Lees de vraag en de tekst nog eens rustig.")
        return [self.TIPS.get(soort, self.TIPS["letterlijk"]), tweede]

    def tip(self, v):
        return self.tips(v)[0]

    def spiekbrief(self):
        return self.SPIEKBRIEF

    def kop_op_spiekbrief(self, v):
        return self.KOP.get(v.data.get("soort"))


TEKSTEN_LEZEN = TekstenLezen()


def stuk_van_spiekbrief(kop):
    """De regels van één stuk van de spiekbrief (de kop, de regels eronder en een lege regel)."""
    i = SPIEKBRIEF.index((kop, "accent"))
    j = next((k for k in range(i + 1, len(SPIEKBRIEF)) if SPIEKBRIEF[k][1] == "accent"), len(SPIEKBRIEF))
    stuk = SPIEKBRIEF[i:j]
    return stuk if stuk[-1] == ("", "") else stuk + [("", "")]


SPIEKBRIEF_SOORTEN = [("Tekstsoorten", "accent"), ("", "")] + [
    r for kop in ("SOORTEN TEKSTEN", "LEESDOELEN", "FEIT OF MENING", "SOORTEN VRAGEN", "TIJDENS HET LEZEN",
                  "VERHALEN EN GEDICHTEN", "VOOR HET LEZEN") for r in stuk_van_spiekbrief(kop)][:-1]


class Tekstsoorten(TekstenLezen):
    """Taal › Begrijpend lezen › Tekstsoorten (T9, 0.63): een kort stukje (een recept, een inhoudstafel, een kaart met
    een legende, een e-mail …) met een vraag: wat voor tekst is het, waarvoor dient het, wat lees je eruit? Elke vraag
    apart (geen hele tekst, geen 'waar staat het?'); de titel verklapt de soort niet. Ook in Gemengd."""
    id = "taal.lezen.tekstsoorten"
    naam = "Tekstsoorten"
    omschrijving = "herkennen wat voor tekst het is en waarvoor hij dient"
    hele_tekst = False
    zelf_kiezen = False
    prefix = "ts"
    pad = PAD_SOORTEN

    def spiekbrief(self):
        return SPIEKBRIEF_SOORTEN

    def kop_op_spiekbrief(self, v):
        kop = KOP.get(v.data.get("soort"))
        return kop if (kop, "accent") in SPIEKBRIEF_SOORTEN else None


TEKSTSOORTEN = Tekstsoorten()
