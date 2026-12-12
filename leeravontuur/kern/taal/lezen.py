"""Taal › Begrijpend lezen (T8, 0.62; werk/taal/begrijpend-lezen.md): een leestekst met vragen. Zonder curses.

De teksten staan in inhoud/taal/lezen/teksten.json (Claude schreef ze, een reviewer keek ze na, de vader leest ze na).
Een reeks = één tekst: al zijn vragen na elkaar (Oefenaar: `reeks_vragen`), en na een vraag met "waar": true meteen
"Waar staat het?": het kind duidt de zin aan waar het antwoord staat (terugzoeken).
- Een meerkeuzevraag bij de tekst: invoer "leestekst" (zoals de meerkeuze: geen tweede kans, raden is te makkelijk).
- Waar staat het?: invoer "leestekst_zin"; het antwoord is het nummer van een zin (vanaf 0, over de hele tekst; een
  regel van een lijst telt als een zin). Hier wel een tweede kans: er zijn veel zinnen.
Na het nakijken licht de zin op waar het antwoord staat (`bron`); tijdens de vraag de zin waarover het gaat (`licht`).
De tweede tip zegt in welke alinea het staat (de terminal scrolt ernaartoe).
"""

import json
import re
from functools import lru_cache
from pathlib import Path

from ..modellen import Leestekst, meerkeuze
from ..onderwerp import Onderwerp, Vraag
from ..werkwijze import met_punt

PAD = Path(__file__).resolve().parent.parent.parent / "inhoud" / "taal" / "lezen" / "teksten.json"
PREFIX = "lt"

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
}
TIP_ZONDER_BRON = {
    "hoofdgedachte": "Lees de titel, de eerste en de laatste alinea nog eens. Waarover gaat het telkens?",
    "doel": "Kijk hoe de tekst eruitziet: een lijst met stappen, een brief, een verhaal, reclame?",
    "mening": "Zoek woorden die zeggen wat iemand vindt, zoals prachtig, vinden of moet.",
    "betrouwbaar": "Zou de maker van het product ooit zeggen dat het niet werkt?",
    "signaal": "Lees de zin ervoor en de gekleurde zin na elkaar. Hoe hangen ze samen?",
    "conclusie": "Lees het stuk rond de gekleurde zin nog eens. Wat volgt eruit?",
}
KOP = {"letterlijk": "SOORTEN VRAGEN", "tabel": "SOORTEN VRAGEN", "conclusie": "SOORTEN VRAGEN",
       "volgorde": "SIGNAALWOORDEN", "oorzaak": "SIGNAALWOORDEN", "signaal": "SIGNAALWOORDEN",
       "verwijs": "TIJDENS HET LEZEN", "woord": "TIJDENS HET LEZEN", "hoofdgedachte": "NA HET LEZEN",
       "doel": "LEESDOELEN", "mening": "FEIT OF MENING", "betrouwbaar": "FEIT OF MENING", "waar": "SOORTEN VRAGEN"}
SPIEKBRIEF = [
    ("Begrijpend lezen", "accent"),
    ("", ""),
    ("VOOR HET LEZEN", "accent"),
    ("  Lees de titel. Waarover zal het gaan?", ""),
    ("  Wat weet je er al over?", ""),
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
    ("", ""),
    ("LEESDOELEN", "accent"),
    ("  informeren: je leert iets", ""),
    ("  instructie: je leest hoe je iets doet", ""),
    ("  overtuigen: de schrijver wil je iets laten vinden", ""),
    ("  genieten: een verhaal of gedicht", ""),
]
WAAR_VRAAG = "Waar staat het antwoord? Kies de zin. ({vraag})"
STOPWOORDEN = {"waarom", "wanneer", "hoeveel", "welke", "wordt", "werd", "deze", "die", "het", "een", "zich",
               "staat", "zijn", "haar", "hebben", "heeft", "moet", "doen", "deed", "nadat", "meteen", "tekst"}


@lru_cache(maxsize=None)
def teksten():
    """Alle teksten (uit de JSON), als tuple."""
    return tuple(json.loads(PAD.read_text(encoding="utf-8"))["teksten"])


def tekst(id_):
    return next((t for t in teksten() if t["id"] == id_), None)


def eenheden(t):
    """[(alinea, zin)]: alle zinnen van de tekst op een rij (een regel van een lijst telt als een zin)."""
    uit = []
    for i, a in enumerate(t["alineas"]):
        for z in (a["lijst"] if isinstance(a, dict) else a):
            uit.append((i, z))
    return uit


def zoek(t, fragmenten):
    """De nummers van de zinnen waar deze stukjes tekst in staan."""
    if isinstance(fragmenten, str):
        fragmenten = [fragmenten]
    zinnen = eenheden(t)
    return tuple(sorted({n for f in fragmenten for n, (_, z) in enumerate(zinnen) if f in z}))


def model_van(t, q=None, waar=False):
    alineas = [(isinstance(a, dict), list(a["lijst"] if isinstance(a, dict) else a)) for a in t["alineas"]]
    licht = zoek(t, q["licht"]) if q and q.get("licht") and not waar else ()
    bron = zoek(t, q["bron"]) if q and q.get("bron") else ()
    return Leestekst(t["titel"], alineas, licht=licht, bron=bron)


def woorden(tekst):
    return {w for w in re.findall(r"[^\W\d_]+", tekst.lower()) if len(w) >= 4 and w not in STOPWOORDEN}


class TekstenLezen(Onderwerp):
    id = "taal.lezen.teksten"
    naam = "Teksten lezen"
    omschrijving = "een tekst lezen en vragen beantwoorden"
    denkfouten = DENKFOUTEN
    hele_tekst = True  # Oefenaar: een reeks = de vragen van één tekst (reeks_vragen)

    # ---- de teksten en de vragen --------------------------------------------------
    def teksten_voor(self, p):
        return [t for t in teksten() if int(t["leerjaar"]) in p["leerjaren"]]

    def reeks_klaar(self, vragen):
        for v in vragen:  # in het resultaat en bij Fouten opnieuw volgt 'Waar staat het?' niet meer
            v.data.pop("waar_volgt", None)

    def reeks_vragen(self, leerjaar, vermijd=(), rng=None):
        """Alle vragen van één tekst, in volgorde (met 'waar staat het?' na een vraag met waar). Eerst een tekst die
        het kind nog niet (of lang niet meer) las."""
        import random as _r
        rng = rng or _r
        leerjaar = self.jaar_voor(leerjaar)
        p = self.parameters(leerjaar)
        alle = self.teksten_voor(p)
        nieuw = [t for t in alle if not any(s.startswith(f"{self.id}:{PREFIX}/{t['id']}/") for s in vermijd)]
        t = rng.choice(nieuw or alle)
        uit = []
        for q in t["vragen"]:
            uit.append(self.vraag(t, q, rng, leerjaar=leerjaar))
            if q.get("waar"):
                uit[-1].data["waar_volgt"] = True  # na het nakijken nog niet tonen waar het staat
                uit.append(self.vraag(t, q, rng, waar=True, leerjaar=leerjaar))
        return uit

    def maak_met(self, p, rng, data=None):
        groep = (data or {}).get("onderwerp") or ""
        delen = groep.split("/")
        t = tekst(delen[1]) if len(delen) >= 3 and delen[0] == PREFIX else None
        q = next((x for x in t["vragen"] if x["id"] == delen[2]), None) if t else None
        waar = len(delen) == 4 and delen[3] == "waar" and q is not None and bool(q.get("bron"))
        if q is None:  # een willekeurige vraag (Herhalen met oude data, of zonder data)
            t = rng.choice(self.teksten_voor(p))
            q = rng.choice(t["vragen"])
            waar = False
        return self.vraag(t, q, rng, waar=waar)

    def vraag(self, t, q, rng, waar=False, leerjaar=None):
        groep = f"{PREFIX}/{t['id']}/{q['id']}" + ("/waar" if waar else "")
        d = {"onderwerp": groep, "tekst": t["id"], "vraag": q["id"], "soort": "waar" if waar else q["soort"],
             "waar": waar}
        sleutel = f"{self.id}:{groep}"
        m = model_van(t, q, waar)
        if waar:
            juist = m.bron[0]
            zin = eenheden(t)[juist][1]
            v = Vraag(self.id, sleutel, WAAR_VRAAG.format(vraag=q["vraag"]), juist, "", d, invoer="leestekst_zin",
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
        t = tekst(v.data["tekst"])
        return t, next(q for q in t["vragen"] if q["id"] == v.data["vraag"])

    def onderwerp_van_sleutel(self, sleutel):
        delen = sleutel.split(":", 1)
        return delen[1] if len(delen) == 2 and delen[0] == self.id and delen[1].startswith(PREFIX + "/") else None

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
            code = "bl_zelfde_woord" if woorden(gekozen) & woorden(q["vraag"]) else "bl_terugzoeken"
        else:
            code = q["fout"].get(getal)
        return (code, DENKFOUT_TEKST[code]) if code in DENKFOUT_TEKST else None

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
        blok = self.tq(v)[0]["alineas"][n - 1] if n else None
        if isinstance(blok, dict):  # een lijstje of een tabel telt een kind niet als een alinea
            lijstje = all(r.startswith("- ") for r in blok["lijst"][1:])
            tweede = f"Het staat in {'het lijstje' if lijstje else 'de tabel'}. Kijk daar nog eens goed."
        elif n:  # het hoeveelste stuk gewone tekst (een lijstje of een tabel telt niet mee)
            nr = sum(not isinstance(a, dict) for a in self.tq(v)[0]["alineas"][:n])
            tweede = f"Het staat in alinea {nr}. Lees die alinea nog eens goed."
        else:
            tweede = TIP_ZONDER_BRON.get(soort, "Lees de vraag en de tekst nog eens rustig.")
        return [TIPS.get(soort, TIPS["letterlijk"]), tweede]

    def tip(self, v):
        return self.tips(v)[0]

    def spiekbrief(self):
        return SPIEKBRIEF

    def kop_op_spiekbrief(self, v):
        return KOP.get(v.data.get("soort"))


TEKSTEN_LEZEN = TekstenLezen()
