"""Zinsontleding+ (Taal T7, 0.61): Soorten zinnen en Zin bouwen.

Soorten zinnen (een nagekeken lijst van kaartjes, kern/kaartjes.py, inhoud/taal/zinsontleding/soorten_zinnen.json, en
sinds 1.2.1 zinnen uit sjablonen × taferelen, kern/kaartjesmaker.py, inhoud/taal/zinsontleding/taferelen.json):
- soort:      mededelend, vragend, uitroepend (L3); + gebiedend (L4+). Ook zinnen waar het leesteken misleidt.
- enkel:      enkelvoudig (één pv) of samengesteld (twee of meer pv's) (L5+)
- ontkennend: niet of geen? (L5+)
- gebiedend:  maak er een bevel van: de gebiedende wijs = de ik-vorm (L5+)

Zin bouwen (de zinnenmachine, kern/taal/zinnenmachine.py: elke zin is al ontleed, dus er is geen lijst om na te kijken):
- ordenen:     de stukken van de zin staan door elkaar; zet ze in de juiste volgorde (de ordenlijst in een kolom, B2).
               De opdracht zegt waar de zin begint (het onderwerp), en er zijn alleen zinsbouwen die met het onderwerp
               beginnen: dan is er maar één juiste volgorde (pv op plaats 2, het meewerkend vóór het lijdend
               voorwerp, het tweede werkwoord achteraan). Een zin als "In het park
               toont onze buurman de oude foto" kan ook "… toont de oude foto onze buurman" zijn: zo'n zin komt er
               niet in, zodat een juiste zin nooit fout gerekend wordt.
               Met een meewerkend voorwerp is het lijdend voorwerp altijd onbepaald ("een bal", "twee boeken"):
               "geeft de kinderen de bal" kan ook "geeft de bal de kinderen" zijn.
- verplaatsen: de verplaatsproef: "Zet ‘in de tuin’ vooraan. Welke zin is juist?" (kiezen; de zin staat boven de
               keuzes). De foute keuzes zijn altijd echt fout: de pv niet meteen na het verplaatste zinsdeel. (Een
               zinsdeel uit elkaar halen, "De tuin koopt mama brood in.", geeft soms een echt werkwoord: inkopen.)
"""

import re
from functools import lru_cache

from .. import kaartjesmaker as KM
from ..kaart_les import met_les
from ..kaartjes import Kaartjes
from ..modellen import Ordenlijst, meerkeuze, orden_tekst
from ..onderwerp import Onderwerp, Vraag
from ..werkwijze import hoofdletter
from . import zinnen_les as ZL
from . import zinnenmachine as M

# ---- Soorten zinnen -------------------------------------------------------------------------------------------------

DENKFOUTEN_SZ = {
    "zs_teken": "alleen naar het leesteken gekeken om de soort zin te kiezen",
    "zs_eerste_woord": "alleen naar het eerste woord gekeken (wat, hoe) of naar het woord vragen",
    "zs_pv_tellen": "enkelvoudig en samengesteld verward (de persoonsvormen niet geteld)",
    "zs_niet_geen": "niet en geen verward",
    "zs_gebied_t": "een t achter het bevel gezet (gebiedende wijs = de ik-vorm)",
    "zs_gebied_inf": "het hele werkwoord gebruikt als bevel (gebiedende wijs = de ik-vorm)",
    "zs_geen_bevel": "de zin niet veranderd in een bevel",
}
TEKST_SZ = {
    "zs_teken": "Kijk niet alleen naar het teken: moet iemand iets doen? Dan is het een bevel.",
    "zs_eerste_woord": "Lees de hele zin, niet alleen het eerste woord: vraag je echt iets?",
    "zs_pv_tellen": "Tel de persoonsvormen in de zin. Hoeveel zijn het er?",
    "zs_niet_geen": "Staat er een zelfstandig naamwoord zonder de of het na het gat? Kijk goed.",
    "zs_gebied_t": "Een bevel is de ik-vorm: wat zeg je bij ik …?",
    "zs_gebied_inf": "Dat is het hele werkwoord. Een bevel is de ik-vorm: wat zeg je bij ik …?",
    "zs_geen_bevel": "Dat is nog geen bevel: waar staat het werkwoord in een bevel?",
}


MEDEDELEND, VRAGEND, UITROEPEND, GEBIEDEND = (
    f"een {s} zin" for s in ("mededelende", "vragende", "uitroepende", "gebiedende"))
GEWICHT_SOORT = 15   # hoe zwaar de taferelen per soort zin wegen tegenover de geschreven kaartjes (elk 1)


# De velden van een tafereel: wie (het onderwerp), pv, rest, vooraan (een bepaling), vraagwoord; en volledige zinnen die
# een regel niet kan maken: weet (een vraagwoord in een mededelende zin), wat (Wat een …!), roep (Oei, …!), bevel
# (rustig, met een punt) en bevel_roep (met een !: dan is "uitroepend" ook juist, zeiden de zes lezers van 1.2.1).
SJABLONEN_SZ = (
    KM.Sjabloon("gewoon", 3, lambda t: hoofdletter(f"{t['wie']} {t['pv']} {t['rest']}."), MEDEDELEND,
                "Je vertelt iets: een mededelende zin.", {VRAGEND: "", UITROEPEND: ""}),
    KM.Sjabloon("vooraan", 3, lambda t: hoofdletter(f"{t['vooraan']} {t['pv']} {t['wie']} {t['rest']}."), MEDEDELEND,
                "Je vertelt iets, en er staat een punt: een mededelende zin.", {VRAGEND: "", UITROEPEND: ""}),
    KM.Sjabloon("weet", 3, lambda t: t["weet"], MEDEDELEND,
                "Je vertelt iets; je stelt zelf geen vraag. Er staat een punt.",
                {VRAGEND: "zs_eerste_woord", UITROEPEND: ""}),
    KM.Sjabloon("janee", 3, lambda t: hoofdletter(f"{t['pv']} {t['wie']} {t['rest']}?"), VRAGEND,
                "Het werkwoord staat vooraan en je vraagt iets: een vragende zin.", {MEDEDELEND: "", UITROEPEND: ""}),
    KM.Sjabloon("wie", 3, lambda t: f"Wie {t.get('pv_ev', t['pv'])} {t['rest']}?", VRAGEND,
                "Je vraagt wie het doet: een vragende zin.", {MEDEDELEND: "", UITROEPEND: ""}),
    KM.Sjabloon("vraagwoord", 3, lambda t: hoofdletter(f"{t['vraagwoord']} {t['pv']} {t['wie']} {t['rest']}?"),
                VRAGEND, "Je vraagt iets, met een vraagwoord vooraan: een vragende zin.",
                {MEDEDELEND: "", UITROEPEND: ""}),
    KM.Sjabloon("wat", 3, lambda t: t["wat"], UITROEPEND,
                "Je roept iets uit. De zin begint met 'wat', maar je vraagt niets.",
                {MEDEDELEND: "", VRAGEND: "zs_eerste_woord"}),
    KM.Sjabloon("roep", 3, lambda t: t["roep"], UITROEPEND,
                "Je roept uit wat je voelt: een uitroepende zin.", {MEDEDELEND: "", VRAGEND: ""}),
    KM.Sjabloon("bevel", 4, lambda t: t["bevel"], GEBIEDEND,
                "Je zegt wat iemand moet doen: een gebiedende zin (een bevel).",
                {MEDEDELEND: "zs_teken", VRAGEND: "", UITROEPEND: ""}),
    KM.Sjabloon("bevelroep", 4, lambda t: t["bevel_roep"], GEBIEDEND,
                "Je zegt wat iemand moet doen (gebiedend), en je roept het uit (uitroepend).",
                {MEDEDELEND: "", VRAGEND: ""}, ook=(UITROEPEND,)),
)


@met_les(**ZL.SOORTEN_ZINNEN, stappen=ZL.soorten_zinnen)
class SoortenZinnen(Kaartjes):
    id = "taal.zinsontleding.soorten"
    naam = "Soorten zinnen"
    omschrijving = "mededelend, vragend, gebiedend …; niet of geen"
    lijst_pad = "taal/zinsontleding/soorten_zinnen.json"
    prefix = "sz"
    denkfouten = DENKFOUTEN_SZ
    DENKFOUT_TEKST = TEKST_SZ
    TIPS = {
        "soort": ["Wat wil de zin? Iets vertellen, iets vragen, iets uitroepen of iemand iets laten doen?",
                  "Een bevel begint met het werkwoord. Wie het moet doen, staat er niet in: er is geen onderwerp.",
                  "Het leesteken alleen zegt niet alles: lees de hele zin."],
        "enkel": ["Zoek de persoonsvormen: verander de tijd, welke werkwoorden veranderen mee?",
                  "Eén pv: enkelvoudig. Twee of meer pv's: samengesteld."],
        "ontkennend": ["Kijk naar het woord na het gat: is het een zelfstandig naamwoord zonder de of het?",
                       "Zo'n naamwoord krijgt geen; bij al de rest gebruik je niet."],
        "gebiedend": ["Een bevel begint met het werkwoord, zonder jij.",
                      "Zeg de ik-vorm: ik … Dat is het bevel."],
    }
    KOP = {"soort": "SOORTEN ZINNEN", "enkel": "ENKELVOUDIG OF SAMENGESTELD", "ontkennend": "NIET OF GEEN",
           "gebiedend": "BEVELEN"}
    SPIEKBRIEF = [
        ("Soorten zinnen", "accent"),
        ("", ""),
        ("SOORTEN ZINNEN", "accent"),
        ("  Mededelend: je vertelt iets.", ""),
        ("      Het regent.", "dim"),
        ("  Vragend: je vraagt iets.", ""),
        ("      Regent het?", "dim"),
        ("  Uitroepend: je roept iets uit.", ""),
        ("      Wat een regen!", "dim"),
        ("  Gebiedend: iemand moet iets doen (een bevel),", ""),
        ("  met een punt. Met een ! is ze ook uitroepend.", ""),
        ("      Neem je regenjas mee!", "dim"),
        ("", ""),
        ("ENKELVOUDIG OF SAMENGESTELD", "accent"),
        ("  Tel de persoonsvormen (pv's).", ""),
        ("  Eén pv: enkelvoudig.", ""),
        ("      Ik zing een lied.", "dim"),
        ("  Twee of meer pv's: samengesteld.", ""),
        ("      Ik zing en jij danst.", "dim"),
        ("", ""),
        ("NIET OF GEEN", "accent"),
        ("  geen: vóór een zelfstandig naamwoord zonder", ""),
        ("  de, het, mijn, die …", ""),
        ("      een appel → geen appel, water → geen water", "dim"),
        ("  niet: bij al de rest", ""),
        ("      niet groot, niet vandaag, niet de appel", "dim"),
        ("", ""),
        ("BEVELEN", "accent"),
        ("  De gebiedende wijs = de ik-vorm, vooraan.", ""),
        ("      jij springt → Spring!", "dim"),
        ("  Let op: zijn heeft een eigen bevel.", ""),
    ]

    @lru_cache(maxsize=None)
    def alle(self):
        return super().alle() + KM.schrijf_uit(SJABLONEN_SZ, KM.taferelen("taal/zinsontleding/taferelen.json"), "soort")

    def gewicht(self, k, p):
        """De taferelen wegen per soort zin even zwaar, hoeveel sjablonen of taferelen er ook zijn."""
        w = super().gewicht(k, p)
        if "patroon" not in k:
            return w
        return w * GEWICHT_SOORT / self._aantal(k["juist"])

    @lru_cache(maxsize=None)
    def _aantal(self, juist):
        """Hoeveel zinnen uit een tafereel van deze soort zijn."""
        return sum("patroon" in k and k["juist"] == juist for k in self.alle())

    def voor_niveau(self, k, p):
        """Vanaf L4 is er altijd de keuze gebiedend, ook bij een zin van L3 (anders verklapt een ontbrekende keuze iets)."""
        if k["soort"] == "soort" and p["max_leerjaar"] >= 4 and k["juist"] != GEBIEDEND:
            return {**k, "fout": {**k["fout"], GEBIEDEND: k["fout"].get(GEBIEDEND, "")}}
        return k

    def tekst(self, k):
        s, zin = k["soort"], k["zin"]
        if s == "soort":
            return f"{zin}   Wat voor zin is dit?"
        if s == "enkel":
            return f"{zin}   Is deze zin enkelvoudig of samengesteld?"
        if s == "ontkennend":
            return f"Niet of geen?   {zin}"
        return f"Maak er een bevel van:   {zin}"


SOORTEN_ZINNEN = SoortenZinnen()


# ---- Zin bouwen ----------------------------------------------------------------------------------------------------

ORDENEN = ("o_pv_lv", "o_pv_mv_lv", "o_pv_nwg", "o_pv_lv_vd", "o_pv_mv_lv_vd")  # begint met het o: één volgorde
VERPLAATSEN = ("o_pv_lv_bwb",)
TEKEN = "/"

DENKFOUTEN_ZB = {
    "zb_begin": "de zin niet begonnen met het stuk dat de opdracht noemt",
    "zb_pv_tweede": "de pv niet op de tweede plaats gezet",
    "zb_ww_achteraan": "het tweede werkwoord niet achteraan gezet",
    "zb_mv_lv": "het lijdend voorwerp vóór het meewerkend voorwerp gezet",
    "zb_inversie": "na het eerste zinsdeel niet meteen de pv gezet",
}
TEKST_ZB = {
    "zb_begin": "Lees de opdracht nog eens: met welk stuk begint de zin?",
    "zb_pv_tweede": "De pv staat altijd op plaats 2, meteen na het eerste zinsdeel.",
    "zb_ww_achteraan": "Het tweede werkwoord staat helemaal achteraan.",
    "zb_mv_lv": "Aan wie? (het meewerkend voorwerp) komt vóór wat? (het lijdend voorwerp).",
    "zb_inversie": "Na het eerste zinsdeel komt meteen de pv.",
}


def stukken(zin):
    """De zinsdelen in de volgorde van de zin: [(label, tekst)]. Het werkwoordelijk deel na de pv (een voltooid
    deelwoord) en het naamwoordelijk deel zijn een eigen stuk; het leesteken telt niet mee."""
    uit, vorig = [], None
    for i, w in enumerate(zin.woorden):
        if w.leesteken:
            continue
        lab = zin.label_van(i)
        if uit and lab == vorig and lab != "pv":
            uit[-1] = (lab, uit[-1][1] + " " + w.tekst)
        else:
            uit.append((lab, w.tekst))
        vorig = lab
    return uit


def _klein(tekst, eerste):
    """Het eerste woord zoals in de woordenlijst (de juf, maar Noor met een hoofdletter)."""
    woord, _, rest = tekst.partition(" ")
    return f"{eerste} {rest}".strip() if woord.lower() == eerste.lower() else tekst


def _woorden(tekst):
    """De woorden van een antwoord, zonder schuine strepen, leestekens of hoofdletters."""
    return re.sub(rf"[{TEKEN}.!?]", " ", tekst or "").lower().split()


def _zin(delen, leesteken="."):
    return hoofdletter(" ".join(delen)) + leesteken


class ZinBouwen(Onderwerp):
    id = "taal.zinsontleding.bouwen"
    naam = "Zin bouwen"
    omschrijving = "de zinsdelen in volgorde, de verplaatsproef"
    denkfouten = DENKFOUTEN_ZB
    DENKFOUT_TEKST = TEKST_ZB
    les, steun, les_wat, les_met_regels = ZL.ZIN_BOUWEN["lessen"], ZL.ZIN_BOUWEN["steun"], "zinnen", True

    def les_data(self, soort):
        return None

    def les_parameters(self, p, soort):
        return {**p, "soorten": [soort]}

    def les_regels(self, v, p):
        return ZL.zin_bouwen(v, TEKEN)

    def soorten(self, p):
        return [(s, zb) for s in p["soorten"] for zb in (p["ordenen"] if s == "ordenen" else VERPLAATSEN)
                if zb in (ORDENEN if s == "ordenen" else VERPLAATSEN)]

    def kies_onderwerp(self, gewichten, p, rng):
        groepen = [f"{s}/{zb}" for s, zb in self.soorten(p)]
        return {"onderwerp": rng.choices(groepen, weights=[gewichten.get(g, 1.0) for g in groepen], k=1)[0]}

    def maak_met(self, p, rng, data=None):
        groep = (data or {}).get("onderwerp") or ""
        soort, _, zb = groep.partition("/")
        if (soort, zb) not in self.soorten(p):     # bv. een herhaling uit een ander leerjaar
            soort, zb = rng.choice(self.soorten(p))
        if soort == "ordenen":
            return self.ordenen(zb, p, rng)
        return self.verplaatsen(zb, p, rng)

    # ---- ordenen ---------------------------------------------------------------------------------------------------
    def ordenen(self, zb, p, rng):
        for _ in range(100):   # met een mv: het lv onbepaald (een bal), anders kan het ook omgekeerd
            zin = M.maak(zb, rng, p["tijden"], p["max_woorden"])
            st = stukken(zin)
            lv = dict(st).get("lv", "")
            if "mv" not in dict(st) or lv.split()[0] in ("een", *M.TELWOORDEN):
                break
        else:   # geen onbepaald lv gevonden: liever een zin zonder mv dan twee juiste volgordes
            return self.ordenen("o_pv_lv", p, rng)
        juist = [t for _, t in st]
        items = list(juist)
        while items == juist:
            rng.shuffle(items)
        d = {"onderwerp": f"ordenen/{zb}", "soort": "ordenen", "zinsbouw": zb, "labels": [lab for lab, _ in st]}
        tekst = f"Bouw de zin: zet de stukken in de juiste volgorde. Begin met ‘{juist[0]}’."
        return Vraag(self.id, f"{self.id}:ordenen/{zb}:{zin.tekst}", tekst, orden_tekst(juist, TEKEN), "", d,
                     invoer="orden", model=Ordenlijst(items, TEKEN, kolom=True), verwacht_tekst=zin.tekst)

    # ---- verplaatsen -----------------------------------------------------------------------------------------------
    def verplaatsen(self, zb, p, rng):
        zin = M.maak(zb, rng, p["tijden"], p["max_woorden"] + 3)   # + de bepaling (na school, in de tuin)
        st = dict((lab, t) for lab, t in stukken(zin))
        o = _klein(st["o"], zin.data["eerste"])
        bwb, pv, lv = st["bwb"], st["pv"], st["lv"]
        goed = _zin([bwb, pv, o, lv])
        fout = {_zin([bwb, o, pv, lv]): "zb_inversie", _zin([bwb, o, lv, pv]): "zb_inversie"}
        fout.pop(goed, None)
        d = {"onderwerp": f"verplaatsen/{zb}", "soort": "verplaatsen", "zinsbouw": zb, "fout": fout,
             "deel": bwb, "zin": zin.tekst}
        tekst = f"Zet ‘{bwb}’ vooraan. Welke zin is juist?"
        opties = [goed, *fout]
        return Vraag(self.id, f"{self.id}:verplaatsen/{zb}:{zin.tekst}", tekst, goed, "", d, invoer="meerkeuze",
                     **{x: y for x, y in meerkeuze(opties, goed, rng, boven=[f"  {zin.tekst}", ""]).items()
                        if x != "antwoord"})

    def onderwerp_van_sleutel(self, sleutel):
        delen = sleutel.split(":", 2)
        return delen[1] if len(delen) == 3 and delen[0] == self.id and "/" in delen[1] else None

    # ---- nakijken --------------------------------------------------------------------------------------------------
    def lees_vraag(self, v, tekst):
        if v.invoer == "orden":
            return " ".join(tekst.split()) or None
        return super().lees_vraag(v, tekst)

    def nakijken(self, v, getal):
        if v.invoer == "orden":   # de woorden in volgorde: "Tom / bakt / een taart" en "Tom bakt een taart." zijn gelijk
            return _woorden(getal) == _woorden(v.antwoord)
        return getal == v.antwoord

    def diagnose(self, v, getal):
        code = self.diagnose_code(v, getal)
        return (code, TEKST_ZB[code]) if code else None

    def diagnose_code(self, v, getal):
        if v.data["soort"] == "verplaatsen":
            return v.data["fout"].get(getal)
        juist = v.antwoord.split(f" {TEKEN} ")
        gekozen = (getal or "").split(f" {TEKEN} ")
        if len(gekozen) != len(juist) or gekozen == juist:
            return None
        labels = dict(zip(juist, v.data["labels"]))
        lab = [labels.get(t) for t in gekozen]
        if lab[0] != "o":
            return "zb_begin"
        if lab[1] != "pv":
            return "zb_pv_tweede"
        if "wwg" in lab and lab[-1] != "wwg":
            return "zb_ww_achteraan"
        if "mv" in lab and "lv" in lab and lab.index("lv") < lab.index("mv"):
            return "zb_mv_lv"
        return None

    def uitleg(self, v):
        if v.data["soort"] == "verplaatsen":
            return [f"De pv staat op plaats 2, meteen na ‘{v.data['deel']}’: {v.antwoord}"]
        return [f"Zo is de zin juist: {v.verwacht}",
                "Het onderwerp vooraan, dan de pv; aan wie vóór wat; een tweede werkwoord achteraan."]

    def tips(self, v):
        if v.data["soort"] == "verplaatsen":
            return ["Wat komt er meteen na het stuk dat je vooraan zet?",
                    "De pv staat altijd op plaats 2."]
        return ["Begin met het stuk dat de opdracht noemt. Wat komt er op plaats 2?",
                "Lees de zin hardop: klinkt hij goed?"]

    def tip(self, v):
        return self.tips(v)[0]

    def spiekbrief(self):
        return SPIEKBRIEF_ZB

    def kop_op_spiekbrief(self, v):
        return "DE VERPLAATSPROEF" if v.data["soort"] == "verplaatsen" else "ZIN BOUWEN"


SPIEKBRIEF_ZB = [
    ("Zin bouwen", "accent"),
    ("", ""),
    ("ZIN BOUWEN", "accent"),
    ("  Een zinsdeel = de woorden die je samen", ""),
    ("  kan verplaatsen.", ""),
    ("  De pv staat op plaats 2, na het eerste zinsdeel.", ""),
    ("      Ik ga morgen naar zee.", "dim"),
    ("      Morgen ga ik naar zee.", "dim"),
    ("  Een tweede werkwoord staat achteraan.", ""),
    ("      Ik heb een strip gelezen.", "dim"),
    ("  Aan wie (mv) komt vóór wat (lv).", ""),
    ("      Ik geef mijn neef een strip.", "dim"),
    ("", ""),
    ("DE VERPLAATSPROEF", "accent"),
    ("  Zet een zinsdeel vooraan: het blijft heel,", ""),
    ("  en meteen daarna komt de pv.", ""),
]

ZIN_BOUWEN = ZinBouwen()
