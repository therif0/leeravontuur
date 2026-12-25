"""Woordsoorten aanduiden: de stappen, het nakijken, de denkfouten, de tips (de proefjes) en de uitleg. Zonder curses.

De ontwikkelaar (9/12, werk/taal/README.md T1; het ontwerp in docs/taal.md T2):
- **stap voor stap** (Makkelijk en Normaal): "Duid alle zelfstandige naamwoorden aan" (Spatie = aan of uit, Enter =
  klaar), dan het lidw, het bn, het ww, en daarna **de rest**: de woorden die overblijven krijgen zelf hun soort
  (een cijfer: 5 telw, 6 vz …). Zo volgt het kind een vaste denkvolgorde, zoals op school;
- **vrij kleuren** met Tab (op Moeilijk altijd): elk woord een cijfer (1 zn · 2 lidw · 3 bn · 4 ww · 5 telw · 6 vz ·
  7 bijw · 8 vw · 9 vnw);
- de leerlijn zegt welke woordsoorten gevraagd worden. Een woord van een soort die niet gevraagd wordt, staat er al
  gekleurd ("gegeven"); de machine zoekt eerst een zin zonder zulke woorden.
De zinnen komen van de zinnenmachine en de nagekeken lijst (dezelfde als bij Zinsdelen): elk woord kent zijn soort.
"""

import textwrap

from .zinnen import WOORDSOORTEN

SOORTEN = ("zn", "lidw", "bn", "ww", "telw", "vz", "bijw", "vw", "vnw")  # ook de volgorde van de cijfers (1–9)
assert set(SOORTEN) == set(WOORDSOORTEN)
TOETS = {str(i): s for i, s in enumerate(SOORTEN, 1)}  # het cijfer van een woordsoort bij vrij kleuren
CIJFER = {s: c for c, s in TOETS.items()}
STAP_SOORTEN = ("zn", "lidw", "bn", "ww")  # stap voor stap: deze eerst, elk een eigen stap
REST = "rest"                              # daarna: de woorden die overblijven, elk zijn soort
NAAM = dict(WOORDSOORTEN)
MEERVOUD = {"zn": "zelfstandige naamwoorden", "lidw": "lidwoorden", "bn": "bijvoeglijke naamwoorden",
            "ww": "werkwoorden", "telw": "telwoorden", "vz": "voorzetsels", "bijw": "bijwoorden",
            "vw": "voegwoorden", "vnw": "voornaamwoorden"}

DENKFOUTEN = {
    "ws_bn_bijw": "bijvoeglijk naamwoord en bijwoord verward (snel: de snelle auto, hij loopt snel)",
    "ws_telw_lidw": "telwoord en lidwoord verward (een)",
    "ws_vz_bijw": "voorzetsel en bijwoord verward (op: op de tafel, hij staat op)",
    "ws_zn_ww": "zelfstandig naamwoord en werkwoord verward (fietsen: de fietsen, wij fietsen)",
    "ws_vnw": "een voornaamwoord (hij, het, dat) voor een zelfstandig naamwoord of een lidwoord gehouden",
    "ws_vergeten": "een woord van deze woordsoort niet gevonden",
    "ws_ander": "een woord een verkeerde woordsoort gegeven",
}

# de proefjes (werk/afgewerkt/taal/woordsoorten.md): tip 1 van een stap, en de Leerstof
PROEF = {
    "zn": "Kan er de of het voor? Dan is het een zelfstandig naamwoord. Ook een naam is een zn (Tom, Gent).",
    "lidw": "Er zijn maar drie lidwoorden: de, het en een. Ze staan voor een zelfstandig naamwoord.",
    "bn": "Zegt het hoe een zelfstandig naamwoord is? de rode jas, de jas is rood: rood is een bn.",
    "ww": "Kan je het vervoegen (ik …, hij …, gisteren …)? Dan is het een werkwoord.",
    "telw": "Zegt het hoeveel of de hoeveelste? twee vogels, de derde dag, alle kinderen.",
    "vz": "Een klein woord vóór een woordgroep, vaak een plaats of tijd: op de tafel, na school.",
    "bijw": "Zegt het hoe, waar of wanneer iets gebeurt, en kan je het niet vervoegen? snel, buiten, morgen.",
    "vw": "Verbindt het twee zinnen of twee woorden? en, maar, want, omdat, dat, als.",
    "vnw": "Staat het in de plaats van een zelfstandig naamwoord, of zegt het van wie? hij, we, mijn, die.",
}


def _w(zin, p):
    return zin.woorden[p].tekst


def woorden(zin):
    """De posities van de woorden (geen leestekens)."""
    return [i for i, w in enumerate(zin.woorden) if not w.leesteken]


def gegeven(zin, soorten):
    """De woorden van een soort die deze oefening niet vraagt: die staan er al gekleurd. {positie: soort}."""
    return {p: zin.woorden[p].soort for p in woorden(zin) if zin.woorden[p].soort not in soorten}


def gevraagd(zin, soorten):
    """De woorden die het kind een soort moet geven."""
    return [p for p in woorden(zin) if zin.woorden[p].soort in soorten]


def stap_soorten(soorten):
    """De woordsoorten die stap voor stap een eigen stap krijgen (zn, lidw, bn, ww: wat de leerlijn vraagt)."""
    return [s for s in STAP_SOORTEN if s in soorten]


def stappen(zin, soorten):
    """De stappen van deze zin: zn, lidw, bn, ww (wat gevraagd wordt; ook als de zin er geen heeft: dan zegt het
    kind dat er geen is), daarna "rest" als er nog woorden overblijven."""
    eigen = stap_soorten(soorten)
    rest = [p for p in gevraagd(zin, soorten) if zin.woorden[p].soort not in eigen]
    return eigen + ([REST] if rest else [])


def verwacht(zin, stap, soorten):
    """De posities van de woorden van deze stap (een soort), of {positie: soort} van de rest."""
    if stap == REST:
        eigen = stap_soorten(soorten)
        return {p: zin.woorden[p].soort for p in gevraagd(zin, soorten) if zin.woorden[p].soort not in eigen}
    return tuple(p for p in woorden(zin) if zin.woorden[p].soort == stap)


def rest_soorten(soorten):
    """De woordsoorten die in de stap "rest" gekozen kunnen worden."""
    eigen = stap_soorten(soorten)
    return [s for s in SOORTEN if s in soorten and s not in eigen]


def nakijken(zin, stap, gekozen, soorten):
    """Een stap: gekozen = de posities die het kind aanduidde (een soort), of {positie: soort} (de rest)."""
    if stap == REST:
        return not fout_gekleurd(zin, verwacht(zin, REST, soorten), gekozen)
    return set(gekozen) == set(verwacht(zin, stap, soorten))

# het proefje kort, als vraag: in de melding na een fout (hoogstens 2 regels in het vak Vraag, een test bewaakt het)
KORT = {
    "zn": "Kan er de of het voor?",
    "lidw": "De lidwoorden zijn de, het en een.",
    "bn": "Zegt het hoe een zelfstandig naamwoord is?",
    "ww": "Kan je het vervoegen (ik …, hij …)?",
    "telw": "Zegt het hoeveel of de hoeveelste?",
    "vz": "Staat het vóór een woordgroep (op de tafel)?",
    "bijw": "Zegt het hoe, waar of wanneer iets gebeurt?",
    "vw": "Verbindt het twee zinnen of twee woorden?",
    "vnw": "Staat het in de plaats van een zelfstandig naamwoord?",
}
assert set(KORT) == set(SOORTEN)


def fout_gekleurd(zin, posities, markering):
    """De woorden (posities) die niet of fout gekleurd zijn, in de volgorde van de zin."""
    return [p for p in sorted(posities) if markering.get(p) != zin.woorden[p].soort]


def denkfout(zin, p, als):
    """(code, uitleg) als het kind woord p de soort `als` gaf (en dat is fout)."""
    w, echt = _w(zin, p), zin.woorden[p].soort
    paar = {als, echt}
    if paar == {"bn", "bijw"}:
        if echt == "bijw":
            return "ws_bn_bijw", f"‘{w}’ zegt hier hoe iets gebeurt, niet hoe een zn is: dan is het een bijwoord."
        return "ws_bn_bijw", f"‘{w}’ zegt hier hoe een zelfstandig naamwoord is: dan is het een bijvoeglijk naamwoord."
    if paar == {"telw", "lidw"}:
        if echt == "lidw":
            return "ws_telw_lidw", f"‘{w}’ is hier een lidwoord, zoals de en het. Een telwoord zegt hoeveel."
        return "ws_telw_lidw", f"‘{w}’ zegt hoeveel: dat is een telwoord. De lidwoorden zijn de, het en een."
    if paar == {"vz", "bijw"}:
        if echt == "bijw":
            return "ws_vz_bijw", f"‘{w}’ hoort hier bij het werkwoord (opstaan, rondkijken): dan is het een bijwoord."
        return "ws_vz_bijw", f"‘{w}’ staat hier vóór een woordgroep ({w.lower()} de …): dan is het een voorzetsel."
    if paar == {"zn", "ww"}:
        if echt == "ww":
            return "ws_zn_ww", f"‘{w}’ is hier een werkwoord: je kan het vervoegen (ik …, hij …)."
        return "ws_zn_ww", f"‘{w}’ is hier een zelfstandig naamwoord: er kan de of het voor."
    if echt == "vnw" and als in ("zn", "lidw"):
        return "ws_vnw", f"‘{w}’ staat in de plaats van een zelfstandig naamwoord: dat is een voornaamwoord."
    if als == REST or als is None:
        return "ws_ander", f"Kijk nog eens naar ‘{w}’."
    return "ws_ander", f"‘{w}’ is hier geen {NAAM[als]}. {KORT[als]}"


def diagnose(zin, stap, gekozen, soorten):
    """(code, uitleg) bij een foute stap, of None als de stap juist is."""
    if nakijken(zin, stap, gekozen, soorten):
        return None
    if stap == REST:
        fout = fout_gekleurd(zin, verwacht(zin, REST, soorten), gekozen)
        p = fout[0]
        if p not in gekozen:
            return "ws_vergeten", f"‘{_w(zin, p)}’ heeft nog geen kleur: geef elk woord zijn woordsoort."
        return denkfout(zin, p, gekozen[p])
    juist, keuze = set(verwacht(zin, stap, soorten)), set(gekozen)
    te_veel = sorted(keuze - juist)
    if te_veel:
        return denkfout(zin, te_veel[0], stap)
    n, k = len(juist), len(keuze & juist)
    if n == 1:
        return "ws_vergeten", f"Er staat een {NAAM[stap]} in de zin. {KORT[stap]}"
    return "ws_vergeten", f"Deze zin heeft {n} {MEERVOUD[stap]}; je vond er {k}. {KORT[stap]}"


def nakijken_vrij(zin, soorten, markering):
    """Vrij kleuren: (de foute woorden, de diagnose van het eerste of None)."""
    fout = fout_gekleurd(zin, gevraagd(zin, soorten), markering)
    if not fout:
        return [], None
    p = fout[0]
    if p not in markering:
        return fout, ("ws_vergeten", f"‘{_w(zin, p)}’ heeft nog geen kleur: geef elk woord zijn woordsoort.")
    return fout, denkfout(zin, p, markering[p])


# ---- de tips, de uitleg ---------------------------------------------------------------------------------------

def _aantal(n, soort):
    if n == 0:
        return f"Deze zin heeft geen {NAAM[soort]}: dan duid je niets aan en druk je Enter."
    return f"Deze zin heeft {'één ' + NAAM[soort] if n == 1 else f'{n} {MEERVOUD[soort]}'}. Zoek ze woord per woord."


def tips(zin, stap, soorten, markering=None):
    """[tip 1 (het proefje), tip 2 (op deze zin, zonder het antwoord te zeggen)]. Bij de rest en vrij kleuren gaan
    de tips over het eerste woord dat nog niet juist is."""
    if stap in SOORTEN:
        return [PROEF[stap], _aantal(len(verwacht(zin, stap, soorten)), stap)]
    posities = verwacht(zin, REST, soorten) if stap == REST else gevraagd(zin, soorten)
    fout = fout_gekleurd(zin, posities, markering or {})
    if not fout:
        return ["Alles ziet er juist uit. Druk Enter om na te kijken."]
    p = fout[0]
    keuze = rest_soorten(soorten) if stap == REST else [s for s in SOORTEN if s in soorten]
    return [f"Neem één woord tegelijk, en stel bij elk woord de vragen: {' · '.join(NAAM[s] for s in keuze)}?",
            f"Kijk naar ‘{_w(zin, p)}’. {PROEF[zin.woorden[p].soort]}"]


def opsomming(zin, posities):
    """‘man’, ‘krant’ en ‘tas’."""
    stukken = [f"‘{_w(zin, p)}’" for p in posities]
    return " en ".join([", ".join(stukken[:-1]), stukken[-1]] if len(stukken) > 1 else stukken)


def uitleg(zin, stap, soorten):
    """Na het nakijken (of na de tweede kans): het juiste antwoord van een stap."""
    if stap == REST:
        rest = verwacht(zin, REST, soorten)
        return "De andere woorden: " + ", ".join(f"‘{_w(zin, p)}’ {s}" for p, s in rest.items()) + "."
    posities = verwacht(zin, stap, soorten)
    if not posities:
        return f"Deze zin heeft geen {NAAM[stap]}."
    if len(posities) == 1:
        return f"Het {NAAM[stap]}: {opsomming(zin, posities)}."
    return f"De {MEERVOUD[stap]}: {opsomming(zin, posities)}."


def uitleg_vrij(zin, soorten):
    """Na vrij kleuren: per woordsoort de woorden (alleen de soorten die in de zin staan)."""
    uit = []
    for s in SOORTEN:
        posities = [p for p in gevraagd(zin, soorten) if zin.woorden[p].soort == s]
        if posities:
            uit.append(f"{s}: {opsomming(zin, posities)}")
    return uit


def samenvatting(zin):
    """Elk woord met zijn soort, zoals de haakjes het schrijven (voor het rapport): "De/lidw oude/bn man/zn …"."""
    return " ".join(w.tekst if w.leesteken else f"{w.tekst}/{w.soort}" for w in zin.woorden)


# ---- de spiekbrief (Leerstof › Taal › Woordsoorten, en na de laatste tip) ------------------------------------

SPIEK_KOP = {s: f"{NAAM[s].upper()} ({s})" for s in SOORTEN}
SPIEK_KOP[REST] = SPIEK_KOP["telw"]
VOORBEELD = {
    "zn": "de juf, het boek, Tom, Gent", "lidw": "de juf, het boek, een fiets",
    "bn": "de oude man, een rode jas, de jas is rood", "ww": "leest, gaf, heeft gelezen, spelen",
    "telw": "twee vogels, de derde dag, alle kinderen", "vz": "in de klas, na school, op de tafel",
    "bijw": "morgen, buiten, altijd, hij loopt snel, hij staat op", "vw": "en, maar, want, omdat, dat, als, toen",
    "vnw": "hij, we, ons, mijn, die, niemand, iedereen",
}
SPIEKBRIEF = [
    ("Woordsoorten: zo vind je ze", "accent"),
    ("Stap voor stap: eerst de zn, dan de lidw, de bn, de ww, en dan de rest.", "dim"),
    ("", ""),
]
for _s in SOORTEN:
    SPIEKBRIEF += [(SPIEK_KOP[_s], "accent"), *((f"  {r}", "") for r in textwrap.wrap(PROEF[_s], 52)),
                   (f"    {VOORBEELD[_s]}", "dim"), ("", "")]
SPIEKBRIEF += [
    ("LASTIGE WOORDEN", "accent"),
    ("  snel: de snelle auto (bn, bij een zn), hij loopt snel (bijw, bij het ww).", ""),
    ("  een: een boek (lidw), één boek (telw: hoeveel).", ""),
    ("  op: op de tafel (vz, vóór een woordgroep), hij staat op (bijw, bij het ww).", ""),
    ("  het: het boek (lidw), het regent (vnw).", ""),
    ("  dat: dat boek (vnw), ik weet dat je komt (vw).", ""),
    ("", ""),
    ("DE KLEUREN EN DE CIJFERS (vrij kleuren)", "accent"),
    *[(f" {CIJFER[s]} {s:<5}{NAAM[s]:<24}", f"w_{s}") for s in SOORTEN],
]
del _s


# ---- het onderwerp (voor de Oefenaar: reeks, vrij oefenen, herhaalbak, punten, rapport) ------------------------

from ..onderwerp import Onderwerp, Vraag  # noqa: E402 (onderaan: de functies hierboven hebben dit niet nodig)
from . import zinnen_les as ZL  # noqa: E402
from . import zinsontleding as ZO  # noqa: E402

POGINGEN = 40  # zoveel zinnen probeert de machine voor een zin met alleen gevraagde woordsoorten


class Woordsoorten(Onderwerp):
    """Taal › Woordsoorten › Woordsoorten aanduiden: elk woord van een zin zijn woordsoort geven (het invoer-object
    terminal/woordsoorten.py doet de stappen en geeft "juist" of "fout" terug). De zinnen kiest het zoals Zinsdelen
    (de zinnenmachine en de nagekeken lijst; kern/taal/zinsontleding.py)."""
    id = "taal.woordsoorten.aanduiden"
    naam = "Woordsoorten aanduiden"
    omschrijving = "elk woord van een zin zijn woordsoort geven (zn, lidw, bn, ww …)"
    denkfouten = DENKFOUTEN
    les, steun, les_wat, les_met_regels = ZL.WOORDSOORTEN["lessen"], ZL.WOORDSOORTEN["steun"], "zinnen", True

    def les_soorten(self, p):
        return tuple(self.les)

    def les_soort(self, v):
        return "zin"

    def les_data(self, soort):
        return None

    def les_parameters(self, p, soort):
        return {**p, "twee_op_tien": 0}

    def les_regels(self, v, p):
        return ZL.woordsoorten(v.model, p["soorten"], SOORTEN, NAAM, PROEF)
    vast = ("zinsbouw",)

    def kies_onderwerp(self, gewichten, p, rng):
        return {"zinsbouw": ZO.ZINSONTLEDING.kies_zinsbouw(p, rng, gewichten or {})}

    def maak_zin(self, zb, p, rng):
        """Een zin van deze zinsbouw, liefst met alleen woordsoorten die gevraagd worden (anders zijn die gegeven) en
        minstens `min_woorden` woorden (‘Papa lacht.’ is te kort om woordsoorten te zoeken). Een zin met een woord
        zonder soort (dat mag niet, een test bewaakt het) wordt nooit gekozen."""
        beste, score = None, None
        for _ in range(POGINGEN):
            zin = ZO.ZINSONTLEDING.maak_zin(zb, p, rng)
            if zin is None or any(zin.woorden[q].soort is None for q in woorden(zin)):
                continue
            s = (len(gegeven(zin, p["soorten"])), max(0, p.get("min_woorden", 0) - len(woorden(zin))))
            if s == (0, 0):
                return zin
            if score is None or s < score:
                beste, score = zin, s
        return beste or ZO.ZINSONTLEDING.maak_zin(ZO.ZINSONTLEDING.kies_zinsbouw(p, rng), p, rng)

    def maak_met(self, p, rng, data=None):
        zb = (data or {}).get("zinsbouw")
        if not ZO.ZINSONTLEDING.past(zb, p):  # bv. een herhaling uit een ander leerjaar
            zb = ZO.ZINSONTLEDING.kies_zinsbouw(p, rng)
        zin = self.maak_zin(zb, p, rng)
        data = {"zinsbouw": zb, "onderwerp": zb, "soorten": list(p["soorten"]), "stap_voor_stap": p["stap_voor_stap"]}
        return Vraag(self.id, f"{self.id}:{zb}:{zin.tekst}", zin.tekst, "juist", "", data, invoer="woordsoorten",
                     model=zin, verwacht_tekst=samenvatting(zin))

    def onderwerp_van_sleutel(self, sleutel):
        delen = sleutel.split(":", 2)
        return delen[1] if len(delen) == 3 and delen[0] == self.id and delen[1] in ZO.ZINSBOUW else None

    def lees_vraag(self, v, tekst):
        """Het object geeft "juist" of "fout"; de juiste soorten getypt (zoals in het rapport) tellen ook als juist."""
        if tekst in ("juist", "fout"):
            return tekst
        return "juist" if tekst == v.verwacht else None

    def uitleg(self, v):
        return uitleg_vrij(v.model, v.data.get("soorten", SOORTEN))

    def tip(self, v):
        return PROEF["zn"]

    def spiekbrief(self):
        return SPIEKBRIEF

    def kop_op_spiekbrief(self, v):
        """Het kopje van de stap waar het kind is (het invoer-object zet v.data["spiek_kop"])."""
        return v.data.get("spiek_kop", SPIEK_KOP["zn"])


WOORDSOORTEN_AANDUIDEN = Woordsoorten()
