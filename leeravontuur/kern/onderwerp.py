"""Het gemeenschappelijke model voor een oefenonderwerp (vraag → antwoord).

Een onderwerp hoort bij één vaardigheid en weet: hoe het een vraag maakt (volgens de leerlijn van een
leerjaar), hoe het nakijkt, welke denkfouten het herkent, hoe het uitlegt en hoe het een gelijkaardige vraag
maakt voor de herhaalbak. De terminal (terminal/oefenaar.py) gebruikt alleen deze methodes.
"""

import random
import re
from dataclasses import dataclass, field
from decimal import Decimal
from fractions import Fraction

from . import foutlog, leerlijnen, licht
from .leerjaren import LEERJAREN, NAMEN
from .modellen import LETTERS
from .getal import ENKELVOUD, GetypteBreuk, fmt, fmt_breuk, lees_breuk, lees_getal, met_punt_als_komma
from .vaardigheden import DENKFOUTEN, Vaardigheid, registreer
from .werkwijze import NOG_NIET, met_punt

ONDERWERPEN = {}  # vaardigheid-id -> Onderwerp
# vergelijken met ≤ en ≥ (bouwsteen B3, 0.46; een vraag met data["met_gelijk"]): zo typt het kind ze
GELIJK_TEKENS = {"<=": "≤", "=<": "≤", ">=": "≥", "=>": "≥"}
VERGELIJK_TEKENS = ("<", "=", ">")


def teken_klopt(a, b, teken):
    """Klopt "a teken b"? (<, >, =, ≤, ≥)"""
    return {"<": a < b, ">": a > b, "=": a == b, "≤": a <= b, "≥": a >= b}.get(teken, False)


def begin_van(reken):
    """Het begin van een klad-regel, zonder de uitkomst: '91 : 7 = 70 : 7 + 21 : 7 = …' of '24 : 4 = …'."""
    delen = [d.strip() for d in reken.split("=")]
    if len(delen) < 2:
        return ""
    return " = ".join(delen[:2 if len(delen) >= 3 else 1]) + " = …"


def _zonder_punt(tekst):
    """Een regel om te vergelijken: één spatie tussen de woorden, zonder punt op het einde."""
    return " ".join(tekst.split()).rstrip(".").strip()


def _berekening_in(regel, zo):
    """Staat de berekening van deze regel al in de stappen zo? Het begin "a = b" telt: "5/6 + 3/6 = 8/6 = 1 1/3" staat
    in "5/6 + 1/2 = 5/6 + 3/6 = 8/6 = 4/3", ook al eindigt het anders (#187)."""
    delen = [d.strip() for d in _zonder_punt(regel).split("=")]
    return len(delen) >= 2 and " = ".join(delen[:2]) in zo


def verklapt(v, tekst):
    """Staat het juiste antwoord van v in deze tekst, terwijl het niet in de vraag staat? Een antwoord van één teken telt niet: 5 staat
    ook in "tel per 5"."""
    antwoord = v.verwacht if isinstance(v.antwoord, str) or not v.eenheid else v.verwacht.rsplit(" ", 1)[0]
    zoek = re.compile(rf"(?<![\w,/]){re.escape(antwoord)}(?![\w/]|,\d)", re.IGNORECASE)
    return len(antwoord) > 1 and bool(zoek.search(tekst)) and not zoek.search(v.tekst)


@dataclass
class Vraag:
    vaardigheid: str
    sleutel: str           # uniek per vraag (bv. "wiskunde.hoofdrekenen.tafels:7x8")
    tekst: str             # zoals getoond, bv. "7 × 8 ="
    antwoord: Decimal
    eenheid: str = ""      # achter het antwoordvak (bv. "cm")
    data: dict = field(default_factory=dict)   # om uitleg en herhaling te maken
    leerjaar: str = "5"
    invoer: str = "getal"  # "getal", "janee" (typ ja of nee), "lijn" (aanduiden op de getallenlijn),
    #                        "rooster" (cijferen onder elkaar), "staart" (staartdeling stap voor stap),
    #                        "breuk" (typ een breuk), "vergelijk" (<, > of =), "balk" (arceren op de breukbalk), "snij" (balken snijden)
    #                        "veld" (kleuren in het honderdveld), "duur" (typ 2 u 15 min), "klok" (typ 11.15),
    #                        "woord" (een hoek benoemen), "plek" (typ C4) of "coord" (kruisje op de schatkaart),
    #                        "meerkeuze" (a, b, c of d kiezen: modellen.meerkeuze) en "orden" (getallen in
    #                        volgorde zetten: modellen.Ordenlijst), "invultabel" (de lege cellen van
    #                        een tabel invullen: modellen.Invultabel), "rest" (typ 7 r 1), "tekst" (typ een of meer
    #                        woorden, bv. "heeft gefietst": Taal); bij "vergelijk" mogen ≤ en ≥
    #                        met data["met_gelijk"]
    model: object = None   # een visueel model (bv. kern.modellen.Getallenlijn)
    verwacht_tekst: str = ""  # zo tonen we het juiste antwoord, als het anders is dan het getal (bv. "64 rest 4")
    model_na: object = None   # een model dat pas na het nakijken getoond wordt (uitleg die het antwoord verklapt)
    nadruk: tuple = ()        # plaatsen (indexen in tekst) van tekens die opvallen, bv. welke 2 bedoeld is (#75)
    gestapeld: bool = False   # breuken zoals op papier (teller boven de streep): Onderwerp.gestapeld, gezet in maak()
    # Frans in het Frans (#180, kern/frans/taalniveau.py): de Franse vorm per niveau ({"normaal": {...}, "moeilijk":
    # {...}}, elk met de velden die anders zijn), de taal die nu getoond wordt en de Franse taal van dit niveau
    talen: dict = None
    taal: str = ""
    taal_fr: str = ""

    @property
    def verwacht(self):
        if self.verwacht_tekst:
            return self.verwacht_tekst
        if isinstance(self.antwoord, str):
            tekst = self.antwoord
        elif isinstance(self.antwoord, Fraction):
            tekst = fmt_breuk(self.antwoord)
        else:
            tekst = fmt(self.antwoord)
        if not self.eenheid:
            return tekst
        eenheid = ENKELVOUD.get(self.eenheid, self.eenheid) if self.antwoord == 1 else self.eenheid
        return tekst + (eenheid if eenheid == "°" else f" {eenheid}")  # een hoek: 180°, niet 180 °


class Onderwerp:
    """Basis: een subklasse vult id, naam, omschrijving en maak_met() in (en liefst uitleg en diagnose)."""

    gestapeld = False   # True: breuken in de vraag, het antwoord en de uitleg zoals op papier (Breuken, Procenten)

    id = ""
    naam = ""
    omschrijving = ""
    denkfouten = {}
    klad = None  # de vaste werkwijze: None (niets te rekenen), "ja" (klad mag) of "verplicht" (klad moet)
    in_toets = True  # mee in een toets (kern/toetsen); False = een andere manier van meten (van buiten leren)
    lang = False  # een vraag duurt lang (vraagstuk, staartdeling): in een gemengde reeks er hoogstens een paar

    def __init__(self):
        self.vaardigheid = registreer(Vaardigheid(self.id, self.naam, self.omschrijving))
        DENKFOUTEN.update(self.denkfouten)
        ONDERWERPEN[self.id] = self

    # ---- te overschrijven ------------------------------------------------------
    def maak_met(self, p, rng, data=None):
        """Maak een vraag met de parameters p van de leerlijn. data = vaste kenmerken (herhaling). Standaard heeft de
        leerlijn `soorten` en maakt `_<soort>(p, rng)` de vraag; een ander onderwerp maakt zijn eigen maak_met."""
        soort = data["soort"] if data and data.get("soort") in p["soorten"] else rng.choice(p["soorten"])
        return getattr(self, "_" + soort)(p, rng)

    def soort(self, p, rng, data):
        """De soort van een herhaling, of een nieuwe uit de leerlijn."""
        return data["soort"] if data and "soort" in data else rng.choice(p["soorten"])

    def uitleg(self, v):
        return [f"Het juiste antwoord is {met_punt(v.verwacht)}"]

    def reeks_klaar(self, vragen):
        """Na een reeks (ook een gestopte): opruimen wat alleen tijdens de reeks gold, vóór het resultaat en Fouten
        opnieuw (Begrijpend lezen: 'Waar staat het?' volgt niet meer)."""

    def tip(self, v):
        uitleg = self.uitleg(v)
        return uitleg[0] if len(uitleg) > 1 else "Denk rustig na en reken stap voor stap."

    def bij_juist(self, v, getal):
        """Een opmerking bij een juist antwoord (regels), bv. Frans: "Zo zeggen ze het in Frankrijk." Standaard niets."""
        return []

    def diagnose(self, v, getal):
        return None

    def hint_bij_fout(self, v, d):
        """Wat het kind leest vóór de tweede kans: de herkende denkfout (d van diagnose), zonder een zin met het antwoord. "Bijna!"
        blijft heel: daar is het antwoord er al, op de schrijfwijze na."""
        if not d or d[1].startswith("Bijna!"):
            return d[1] if d else NOG_NIET
        zinnen = re.split(r"(?<=[.!?]) (?=\S)", d[1])
        return " ".join(z for z in zinnen if not verklapt(v, z)) or NOG_NIET

    def oplossing(self, v):
        """De oplossing in klad-regels (kern.modellen.Oplossing, met kern.klad.stap en fout_pad), of None.
        Elk onderwerp met klad geeft er een: ze is de uitwerking na het nakijken ("Zo kan het:") en de maat voor het
        klad van het kind."""
        return None

    def oplossing_of_niets(self, v):
        """oplossing(v), maar nooit een fout: lukt het niet, dan staat het in het foutenlogboek en is er geen
        uitwerking (de oefening gaat gewoon verder). Een vraag zonder klad heeft er geen."""
        try:
            return self.oplossing(v) if self.klad_voor(v) else None
        except Exception as e:  # het kind mag hier nooit iets van merken
            foutlog.schrijf(f"oplossing van {self.id}: {v.sleutel}", e)
            return None

    def waarom_na(self, v, opl):
        """Het waarom onder "Zo kan het" (de stappen van opl): de waarom-regels van de stappen, anders de eerste twee
        regels van de uitleg, zonder een berekening die al in de stappen staat (#187: "9/12 + 8/12 = 17/12" stond er
        twee keer)."""
        waarom = [st.waarom for st in opl.stappen if st.waarom]
        if waarom:
            return waarom
        zo = " ".join(_zonder_punt(st.reken) for st in opl.stappen)
        return [r for r in self.uitleg(v)[:2] if isinstance(r, tuple) or not _berekening_in(r, zo)]

    def klad_voor(self, v):
        """Klad bij deze vraag: None, "ja" of "verplicht" (een vraag kan het overschrijven met data["klad"])."""
        k = v.data.get("klad", self.klad) if isinstance(v.data, dict) else self.klad
        return k if k in ("ja", "verplicht") else None

    def klad_klaar(self, v, regels):
        """Bij klad "verplicht": staat er genoeg in het klad (KladRegel's) om het antwoord na te kijken?
        Geeft (ok, wat er nog moet)."""
        return True, ""

    def tips(self, v):
        """De getrapte tips: ? geeft telkens de volgende. Eerst de aanpak, dan het begin van het klad; de terminal
        voegt er hulp bij de eerste foute klad-regel aan toe. Nooit het antwoord."""
        uit = []
        t = self.tip(v)
        if t:
            uit.append(t)
        opl = self.oplossing_of_niets(v)
        if opl and opl.stappen:
            b = begin_van(opl.stappen[0].reken)
            if b:
                uit.append(f"Begin je klad zo: {b}")
        return uit

    def nakijken(self, v, getal):
        """Is het (gelezen) antwoord juist? Een GetypteBreuk telt op zijn waarde, tenzij de vraag de
        eenvoudigste vorm eist (data["vereenvoudigd"])."""
        if isinstance(getal, GetypteBreuk):
            if getal.waarde != v.antwoord:
                return False
            return getal.eenvoudigst or not v.data.get("vereenvoudigd")
        return getal == v.antwoord

    def diagnose_rijen(self, v, rijen):
        """Bij een rooster: diagnose uit alle ingevulde rijen (tekst of None per rij). None = gebruik diagnose()."""
        return None

    def kolom_hulp(self, v, rij, kolom):
        """Bij een rooster: hulp voor één vakje (rij = index in model.invul, −1 = onthouden-rij)."""
        return self.tip(v)

    def onderwerp(self, v):
        """Groepje voor herhaling en gewichten (bv. 'tafel 7')."""
        return v.data.get("onderwerp", v.sleutel.split(":", 1)[-1])

    def herhaal_data(self, v):
        return {"onderwerp": self.onderwerp(v), **{k: w for k, w in v.data.items() if k in self.vast}}

    vast = ()  # welke data-velden een gelijkaardige vraag behoudt
    # de Leerstof open naast een vraag die nog bezig is; False als ze het antwoord verklapt (een woordenlijst): dan
    # komt ze pas na de tips (F1) en na het antwoord
    leerstof_tijdens_vraag = True

    def spiekbrief(self):
        return []

    les = {}  # Kijk en Probeer in de Leerstof (kern/les.py): {soort: (naam, een voorbeeld)}, voor soorten met een oplossing(v)

    # een les over regels met voorbeelden (Spelling): naast een vraag vervaagt het blad zelf, en bij Probeer komen de regels door elkaar
    les_met_regels = False
    les_door_elkaar = True      # met regels: komen ze bij Probeer door elkaar? Niet als elke les iets heel anders toont (een klok, een kaart)
    blad_kort = ()         # het blad zonder voorbeelden, als je ze er niet gewoon af kan knippen (een tabel met werkwoorden)
    les_wat = "getallen"   # wat er anders is in een ander voorbeeld

    def les_regels(self, v, p):
        """Eigen regels voor het voorbeeld v ([kern.les.Regel]), of None: ze komen uit oplossing(v). Een lege lijst: dit voorbeeld
        past niet, neem een ander. p = de parameters van het leerjaar."""
        return None

    def les_beeld(self, v):
        """Het beeld van de vraag zelf naast de regels: (tijdens, als alles gevonden is), modellen uit kern/modellen.py, of None."""
        return None

    les_getekend = ()   # de soorten met een tekening per regel (kern/tekeningen/)

    def les_tekening(self, v):
        """De tekening bij het voorbeeld v (een soort uit les_getekend), of None als de getallen er niet in passen."""
        return None

    def les_soorten(self, p):
        """De soorten vragen van dit leerjaar, zoals `les` ze noemt."""
        return p.get("soorten", ())

    def les_soort(self, v):
        """De soort van deze vraag, zoals `les` en `steun` ze noemen."""
        return v.data.get("soort")

    def les_data(self, soort):
        """De data waarmee `maak` een vraag van deze soort maakt."""
        return {"soort": soort}

    def les_parameters(self, p, soort):
        """De parameters voor een voorbeeld van deze soort: kleinere getallen als de uitwerking anders te lang wordt (Cijferen)."""
        return p

    def les_vorm(self, v):
        """Wat het voorbeeld naast een vraag met die vraag gemeen moet hebben, buiten de soort (42 : 6 krijgt een deling, geen maal)."""
        return None

    def les_uitleg(self, v, regels):
        """Wat er in elke regel van het voorbeeld gebeurt ([tekst], korter mag), of None: de tip en het waarom van de
        oplossing. Bij Probeer staat dit er al vóór het kind het getal invult: verklap het niet."""
        return None

    def les_speel(self, v, p):
        """Speel in de Leerstof (kern/les.py): (wat het kind kan zoeken, een Draai per getal in de vraag v dat kan veranderen,
        van links naar rechts), of None: bij deze soort kan het geen getallen veranderen. p = de parameters van het leerjaar."""
        return None

    # de leerstof naast een vraag vervaagt als het goed gaat (kern/vervagen.py): {soort: het geheugensteuntje, één zin zonder
    # getallen van de vraag}; leeg = ze staat er altijd
    steun = {}

    spiek_kop = None  # het kopje op de spiekbrief waar dit onderwerp staat (daar opent ze vanuit de oefening, #20)

    def kop_op_spiekbrief(self, v):
        """Het kopje van de spiekbrief bij deze vraag (de spiekbrief opent daar), of None (bovenaan)."""
        return self.spiek_kop

    def regels_bij(self, v):
        """Hoe de regels van dat stuk beginnen die bij precies deze vraag horen (kern/licht.py), of () = het hele stuk."""
        return ()

    def regels_vanaf(self, v):
        """Wanneer die regels oplichten: meteen, of pas na een tip of het nakijken als ze iets verklappen (kern/licht.py)."""
        return licht.ALTIJD

    # ---- algemeen ----------------------------------------------------------------
    def parameters(self, leerjaar):
        return leerlijnen.parameters(self.id, leerjaar)

    jaar_namen = NAMEN  # Frans: "begin Frans, 5de leerjaar" voor 4

    def jaar_naam(self, jaar):
        """Hoe het leerjaar van een niveau heet in "Hoe moeilijk?"."""
        return self.jaar_namen.get(jaar) or NAMEN.get(jaar, jaar)

    def aangeboden(self, leerjaar):
        return self.parameters(leerjaar) is not None

    def jaar_voor(self, leerjaar):
        """Het leerjaar om een vraag te maken: dit leerjaar, of (als het onderwerp daar nog niet bestaat) het
        eerste hogere leerjaar waar het wel bestaat, anders het dichtste lagere."""
        if self.aangeboden(leerjaar):
            return leerjaar
        i = LEERJAREN.index(leerjaar) if leerjaar in LEERJAREN else 0
        for jaar in LEERJAREN[i + 1:] + LEERJAREN[:i][::-1]:
            if self.aangeboden(jaar):
                return jaar
        return leerjaar

    pogingen = 400   # zo vaak zoekt maak naar een vraag die het kind niet net zag

    def maak(self, leerjaar, vermijd=(), gewichten=None, rng=random, data=None, p=None):
        leerjaar = self.jaar_voor(leerjaar)
        p = p or self.parameters(leerjaar)
        laatste = None
        for _ in range(self.pogingen):
            v = self.maak_met(p, rng, data or (self.kies_onderwerp(gewichten, p, rng) if gewichten else None))
            v.leerjaar = leerjaar
            v.gestapeld = self.gestapeld
            laatste = v
            if v.sleutel not in vermijd:
                return v
        return laatste

    def kies_onderwerp(self, gewichten, p, rng):
        """Met gewichten {onderwerp: gewicht}: kies een moeilijk onderwerp vaker. None = vrij."""
        return None

    def maak_herhaling(self, data, leerjaar, vermijd=()):
        """Een gelijkaardige vraag. Mag nooit crashen: past de bewaarde data niet (meer), bv. uit een oudere
        versie, dan komt er een gewone vraag van dit onderwerp (en een melding in het foutenlogboek)."""
        try:
            return self.maak(leerjaar, vermijd, data=data)
        except Exception as e:
            foutlog.schrijf(f"herhaling {self.id} met {data!r}", e)
            return self.maak(leerjaar, vermijd)

    def lees(self, tekst):
        return lees_getal(tekst)

    def kleine_keuze(self, v):
        """Heeft de vraag maar een paar mogelijke antwoorden, dan staan die hier, zoals je ze typt: ze komen onder het
        antwoordvak om uit te kiezen (1.76). Anders ()."""
        if v.invoer == "janee":
            return "ja", "nee"
        if v.invoer == "vergelijk":
            from .taal import spelling as SP   # hier, niet bovenaan: spelling gebruikt dit bestand al bij het laden
            gelijk = ("<=", ">=") if SP.ZONDER_TEKENS else ("≤", "≥")   # in ASCII ziet ≤ eruit als <
            return VERGELIJK_TEKENS + (gelijk if v.data.get("met_gelijk") else ())
        return ()

    def gekozen_nr(self, v, tekst):
        """Het hoeveelste antwoord van kleine_keuze er getypt staat, of None."""
        keuzes = self.kleine_keuze(v)
        getypt = self.lees_vraag(v, tekst) if keuzes and tekst.strip() else None
        return next((i for i, keuze in enumerate(keuzes) if getypt is not None and self.lees_vraag(v, keuze) == getypt), None)

    def lees_vraag(self, v, tekst):
        """Leest het antwoord voor deze vraag (getal, of ja/nee)."""
        if v.invoer == "janee":
            t = tekst.strip().lower()
            return {"ja": "ja", "j": "ja", "nee": "nee", "n": "nee", "neen": "nee"}.get(t)
        if v.invoer == "vergelijk":
            t = tekst.replace(" ", "")
            if v.data.get("met_gelijk"):
                t = GELIJK_TEKENS.get(t, t)
                return t if t in (*VERGELIJK_TEKENS, "≤", "≥") else None
            return t if t in VERGELIJK_TEKENS else None
        if v.invoer in ("breuk", "balk"):
            return lees_breuk(tekst)
        if v.invoer == "meerkeuze":  # "b", "b) 1 250" of "1 250": de tekst van de optie
            opties = list(getattr(v.model, "opties", []))
            t = tekst.strip()
            letter = t[:1].lower()
            if letter and LETTERS.find(letter) in range(len(opties)) and (len(t) == 1 or t[1] == ")"):
                return opties[LETTERS.index(letter)]
            if t in opties:
                return t
            gelijk = [o for o in opties if o.lower() == t.lower()]  # "frankrijk" = de optie "Frankrijk"
            return gelijk[0] if len(gelijk) == 1 else None
        if v.invoer == "rest":  # "7 r 1" of "7 rest 1" (delen met rest bij Hoofdrekenen)
            from .wiskunde.inzicht import lees_rest
            return lees_rest(tekst)
        if v.invoer == "orden":  # "1 025 < 1 205 < 1 250": zoals de ordenlijst het geeft
            return " ".join(tekst.split()) or None
        if v.invoer == "raster":  # "0,3 1,3": de gekleurde vakjes van het rasterveld (B5)
            from .modellen import lees_raster
            return lees_raster(tekst)
        if v.invoer == "invultabel":  # "6 en 9": de lege cellen van de tabel, rij per rij
            from .modellen import lees_invul
            return lees_invul(tekst, len(v.model.lege()) if hasattr(v.model, "lege") else None)
        if isinstance(v.antwoord, Decimal) and met_punt_als_komma(tekst) == v.antwoord:
            return v.antwoord
        return self.lees(tekst)

    def onderwerp_van_sleutel(self, sleutel):
        """Het onderdeel (bv. "tafel 7") uit een sleutel `<id>:<onderdeel>:…`, of None."""
        delen = sleutel.split(":")
        return delen[1] if len(delen) >= 3 and delen[0] == self.id else None

    def groep_van_sleutel(self, sleutel, prefix):
        """Hetzelfde voor een sleutel `<id>:<prefix>/<groep>` (kaartjes, teksten, woorden): "<prefix>/<groep>", of None."""
        begin, _, groep = sleutel.partition(":")
        return groep if begin == self.id and groep.startswith(prefix + "/") else None
