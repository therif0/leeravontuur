"""Instellingen van een kind (naam, leerjaar, kleuren, muis …). Ze worden bewaard via kern/opslag.py."""

import json
from dataclasses import dataclass, field, fields

from .leerjaren import LEERJAREN
from .paden import data_map
from .winkeltijd import KEUZES as WINKELTIJDEN
from .winkeltijd import STANDAARD as WINKELTIJD

THEMAS = {
    "standaard": "standaard",
    "rood-groen": "kleurenblind (rood-groen)",
    "blauw-geel": "kleurenblind (blauw-geel)",
    "contrast": "hoog contrast",
    "geen-kleur": "geen kleur",
}


# Gemengd oefenen: een thema (domein-id) dat gesplitst werd, staat in de bewaarde keuze voor de nieuwe thema's
# (0.46: Breuken en procenten werd Breuken + Procenten). De bewaarde instellingen zelf veranderen niet.
GESPLITSTE_THEMAS = {"wiskunde.breuken_procenten": ("wiskunde.breuken", "wiskunde.procenten")}


def nieuwe_themas(themas):
    """De thema's met de gesplitste vervangen door hun nieuwe (de volgorde blijft, geen dubbels)."""
    uit = []
    for t in themas:
        for n in GESPLITSTE_THEMAS.get(t, (t,)):
            if n not in uit:
                uit.append(n)
    return uit


STRAFFEN = {
    "pakje": "pakje komt na 10 juiste antwoorden",
    "tijd": "pakje komt na 15 minuten oefenen",
    "kosten": "5 punten verzendkosten",
    "geen": "geen straf",
}


# wanneer het kind in de winkel mag (ouder/leraar kiest); de punten tellen altijd verder
WINKEL_OPEN, WINKEL_NA_DOEL, WINKEL_DICHT = "open", "doel", "dicht"
WINKEL = {WINKEL_OPEN: "altijd open", WINKEL_NA_DOEL: "open na het dagdoel", WINKEL_DICHT: "dicht, de kast ook"}


MAX_TITEL = 30   # de titel van de eigen tekst (Frans › Van buiten leren)


@dataclass
class Instellingen:
    naam: str = ""
    leerjaar: str = "5"
    thema: str = "standaard"
    ascii: bool | None = None  # None = automatisch kiezen
    muis: bool = True
    typrichting: int = 1  # in roosters: 1 = naar rechts, -1 = naar links
    timer_zichtbaar: bool = True  # de ouder kiest of het kind zijn tijd ziet (bewaard wordt ze altijd)
    avatar: bool = True
    dagboek: bool = True  # elke oefendag een bladzijde erbij (kern/dagboek.py)
    animaties: bool = True
    winkel_straf: str = "pakje"  # bij 2x een foute som in de winkel: pakje / tijd / kosten / geen
    klokvenster: bool = True  # de wijzerklok in een eigen venster (tkinter), als dat kan
    plaatswaarden: bool = False  # bij cijferen: E T H … boven de kolommen (#18; het kind zet ze aan met p)
    nieuwe_schermen: bool = True  # niet meer gebruikt sinds 0.39.0 (altijd de nieuwe schermen); blijft bewaard (regel 4)
    rustig: bool = False  # nieuwe schermen (werk/afgewerkt/schermen.md): F3 = alleen Vraag, Antwoord en Klad (het kind kiest)
    stoppen_slot: bool = False  # de ouder zette Stoppen op slot: start meteen bij dit kind (kern/stopslot.py)
    # Gemengd oefenen (kern/reeks.py): de thema's die het kind koos (None = alles), en wat de ouder koos
    gemengd_themas: list | None = None
    gemengd_ouder: dict = field(default_factory=lambda: {"stand": "kind", "themas": []})
    # Frans › Van buiten leren › Mijn eigen tekst (F8): de tekst die de ouder klaarzette (titel, regels)
    eigen_titel: str = ""
    eigen_tekst: list = field(default_factory=list)
    # de eerste start (kern/onboarding.py): wat het kind moeilijk vindt (thema-ids), en of het die vraag al kreeg
    moeilijk: list = field(default_factory=list)
    moeilijk_klaar: bool = False
    # nog niet geleerd in de klas (kern/niet_geleerd.py): {onderwerp-id: dag}, en of het kind die vraag al kreeg
    niet_geleerd: dict = field(default_factory=dict)
    niet_geleerd_klaar: bool = False
    niet_geleerd_gevraagd: dict = field(default_factory=dict)  # wanneer het programma vroeg of het intussen geleerd is
    # de instaptoets (kern/instaptoets.py): {thema-id: {"staat": …, "dag": …}}, en of het kind ze nog krijgt
    instap: dict = field(default_factory=dict)
    instap_klaar: bool = False
    # stap 3 (kern/voorstel.py): een eigen leerjaar per vak ({vak-id: leerjaar}; geen = het leerjaar van het kind) en
    # het niveau dat ouder/leraar per domein koos ({thema-id: index in leerjaren.NIVEAUS}; geen = Normaal)
    leerjaar_vak: dict = field(default_factory=dict)
    niveaus: dict = field(default_factory=dict)
    # de korte check na 6 weken (kern/instaptoets.py): niet vóór deze dag opnieuw vragen (JJJJ-MM-DD, of "")
    check_later: str = ""

    # regelmaat (kern/regelmaat.py): het dagdoel in minuten (0 = uit), vanaf welke dag het telt, en wanneer de winkel
    # open is (WINKEL; "" = nog niet gekozen)
    dagdoel: int = 20
    dagdoel_sinds: str = ""
    winkel: str = ""
    winkel_na_doel: bool = False  # 1.4.0–1.18.0; sinds 1.19.0 alleen nog gelezen om `winkel` in te vullen (regel 4)

    winkeltijd: int = WINKELTIJD   # minuten per dag in de winkel en de kast samen (0 = geen grens; kern/winkeltijd.py)
    # onderwerpen (menu-ids) die ouder/leraar uitzette: ze staan niet in het menu en niet in Leerstof (nu enkel Zelf schrijven)
    verborgen: list = field(default_factory=list)

    # de leerstof naast een vraag blijft altijd helemaal open, ook als het goed gaat (kern/vervagen.py; ouder/leraar kiest)
    leerstof_open: bool = False

    # wat dit kind bij een toets anders krijgt, bv. {"tijd": 25} (kern/toetsen/aanpassing.py): de maatregel, nooit waarom
    aanpassing: dict = field(default_factory=dict)

    def zet_zichtbaar(self, menu_id, zichtbaar):
        """Een onderwerp in het menu van dit kind zetten, of eruit. Wat het kind al deed, blijft bewaard."""
        self.verborgen = [m for m in self.verborgen if m != menu_id] + ([] if zichtbaar else [menu_id])

    def leerjaar_voor(self, vak_id):
        """Het leerjaar voor dit vak: het eigen leerjaar van dat vak, anders het leerjaar van het kind."""
        return self.leerjaar_vak.get(vak_id) or self.leerjaar

    def gecontroleerd(self):
        """Zet ongeldige waarden terug op de standaard."""
        std = Instellingen()
        if not isinstance(self.naam, str):
            self.naam = std.naam
        self.naam = self.naam.strip()[:20]
        if self.leerjaar not in LEERJAREN:
            self.leerjaar = std.leerjaar
        if self.thema not in THEMAS:
            self.thema = std.thema
        if self.ascii not in (None, True, False):
            self.ascii = std.ascii
        if not isinstance(self.muis, bool):
            self.muis = std.muis
        if self.typrichting not in (1, -1):
            self.typrichting = std.typrichting
        if self.winkel_straf not in STRAFFEN:
            self.winkel_straf = std.winkel_straf
        if self.winkel not in WINKEL:
            self.winkel = WINKEL_NA_DOEL if self.winkel_na_doel is True else WINKEL_OPEN
        if isinstance(self.winkeltijd, bool) or self.winkeltijd not in WINKELTIJDEN:
            self.winkeltijd = std.winkeltijd
        if self.gemengd_themas is not None and not (isinstance(self.gemengd_themas, list) and
                                                     all(isinstance(t, str) for t in self.gemengd_themas)):
            self.gemengd_themas = None
        if self.gemengd_themas is not None:
            self.gemengd_themas = nieuwe_themas(self.gemengd_themas)
        if not isinstance(self.gemengd_ouder, dict):
            self.gemengd_ouder = Instellingen().gemengd_ouder
        elif isinstance(self.gemengd_ouder.get("themas"), list):
            self.gemengd_ouder = {**self.gemengd_ouder, "themas": nieuwe_themas(
                [t for t in self.gemengd_ouder["themas"] if isinstance(t, str)])}
        if not isinstance(self.eigen_titel, str):
            self.eigen_titel = std.eigen_titel
        self.eigen_titel = " ".join(self.eigen_titel.split())[:MAX_TITEL]
        if not isinstance(self.eigen_tekst, list):
            self.eigen_tekst = []
        if not (isinstance(self.moeilijk, list) and all(isinstance(t, str) for t in self.moeilijk)):
            self.moeilijk = []
        self.moeilijk = nieuwe_themas(self.moeilijk)
        if not (isinstance(self.verborgen, list) and all(isinstance(m, str) for m in self.verborgen)):
            self.verborgen = []
        if not isinstance(self.moeilijk_klaar, bool):
            self.moeilijk_klaar = False
        for veld in ("niet_geleerd", "niet_geleerd_gevraagd"):
            w = getattr(self, veld)
            setattr(self, veld, {o: d for o, d in w.items() if isinstance(o, str) and isinstance(d, str)}
                    if isinstance(w, dict) else {})
        if not isinstance(self.niet_geleerd_klaar, bool):
            self.niet_geleerd_klaar = False
        if not isinstance(self.instap, dict):
            self.instap = {}
        self.instap = {t: w for t, w in self.instap.items() if isinstance(t, str) and isinstance(w, dict)}
        if not isinstance(self.instap_klaar, bool):
            self.instap_klaar = False
        if not isinstance(self.check_later, str):
            self.check_later = ""
        if isinstance(self.dagdoel, bool) or self.dagdoel not in (0, 10, 20, 30, 40):   # regelmaat.KEUZES
            self.dagdoel = std.dagdoel
        if not isinstance(self.aanpassing, dict):
            self.aanpassing = {}
        if not isinstance(self.dagdoel_sinds, str):
            self.dagdoel_sinds = ""
        if not isinstance(self.leerjaar_vak, dict):
            self.leerjaar_vak = {}
        self.leerjaar_vak = {v: j for v, j in self.leerjaar_vak.items() if isinstance(v, str) and j in LEERJAREN}
        if not isinstance(self.niveaus, dict):
            self.niveaus = {}
        self.niveaus = {t: n for t, n in self.niveaus.items()
                        if isinstance(t, str) and isinstance(n, int) and not isinstance(n, bool) and 0 <= n <= 3}
        from .frans.uit_het_hoofd import schoon   # hier: de kern van Frans laadt pas als het nodig is
        self.eigen_tekst = schoon([r for r in self.eigen_tekst if isinstance(r, str)])
        for veld in ("timer_zichtbaar", "avatar", "dagboek", "animaties", "klokvenster", "plaatswaarden", "rustig", "stoppen_slot",
                     "nieuwe_schermen", "winkel_na_doel"):
            if not isinstance(getattr(self, veld), bool):
                setattr(self, veld, getattr(std, veld))
        return self


def zet_klas(inst, aan):
    """De klasstand, voor een klas of een coach: de avatar blijft, maar zonder winkelen en zonder beweging. Uit = de
    winkel weer open en de beweging terug."""
    inst.winkel = WINKEL_DICHT if aan else WINKEL_OPEN
    inst.animaties = not aan
    if aan:
        inst.avatar = True


def pad():
    """Het instellingenbestand van fase 1. Wordt bij de eerste start overgezet naar de databank."""
    return data_map() / "instellingen.json"


def wis_oud(naam):
    """Het instellingenbestand van fase 1 van dit kind (bij "Alles van dit kind wissen"). Geeft het pad als wissen niet lukte, anders None."""
    oud = pad().with_name(pad().name + ".oud")
    try:
        if oud.exists() and laad_json(oud).naam == naam:
            oud.unlink()
    except OSError:
        return oud
    return None


def laad_json(bestand):
    try:
        data = json.loads(bestand.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return Instellingen()
    namen = {f.name for f in fields(Instellingen)}
    return Instellingen(**{k: v for k, v in data.items() if k in namen}).gecontroleerd()
