"""Een onderwerp uit een nagekeken lijst van kaartjes (Taal T5: Woordenschat; ook voor Frans). Zonder curses.

Een kaartje (een object in de JSON-lijst onder "kaartjes") is één vraag, met de hand geschreven en nagekeken:
- `id` (vast: de herhaalbak onthoudt het kaartje, nooit hernoemen), `soort` (een deeloefening), `leerjaar` (3–6);
- `juist`: het juiste antwoord (een tekst), of bij typen een lijst van alle juiste vormen (de eerste wordt getoond);
- `fout`: {foute keuze of foute vorm: denkfout-code of ""}; bij kiezen zijn dat de andere keuzes (1 tot 3;
  1 alleen bij "welke schrijfwijze is juist?", waar er maar twee schrijfwijzen zijn);
- `ook` (niet verplicht, bij kiezen): andere keuzes die ook juist zijn, dus niet in `fout` (1.2.1: "Zet je helm op!" is
  gebiedend en uitroepend). Ze tellen volledig mee, en het kind leest dat het andere antwoord ook juist was;
- `vorm`: "kies" (een meerkeuze), "typ" of "orden" (T10: `juist` = de stukken in de juiste volgorde, ze komen door
  elkaar in een kolom; na het nakijken staat de kolom in de juiste volgorde); zonder `vorm`: typ als `juist` een
  lijst is, anders kies;
- `tekst` (niet verplicht, bij kiezen): de regels van een stukje dat boven de keuzes staat (T10), elk ≤ 60 tekens;
- `uitleg` (niet verplicht): de uitleg na het nakijken;
- de andere velden (`zin`, `woord`, `woorden`, `delen` …) gebruikt de subklasse om de vraag te maken (`tekst`).
De leerlijn geeft `max_leerjaar` en `soorten`. Een kaartje van het hoogste leerjaar komt dubbel zo vaak (zo oefent
het kind vooral wat nieuw is), een kaartje uit de herhaalbak volgens zijn gewicht.
"""

import json
from functools import lru_cache
from pathlib import Path

from . import onthouden_les as OL
from .modellen import Ordenlijst, juiste_opties, meerkeuze, orden_tekst
from .onderwerp import Onderwerp, Vraag
from .werkwijze import met_punt
from .taal import spelling as SP

PAD = Path(__file__).resolve().parent.parent / "inhoud"


@lru_cache(maxsize=None)
def laad_lijst(pad, naam):
    """Eén lijst uit een JSON-bestand (pad tegenover inhoud/), als tuple."""
    return tuple(json.loads((PAD / pad).read_text(encoding="utf-8"))[naam])


def laad(pad):
    """De kaartjes van een lijst (pad tegenover inhoud/), als tuple."""
    return laad_lijst(pad, "kaartjes")


def juiste(k):
    """Alle juiste antwoorden van een kaartje (een lijst)."""
    return list(k["juist"]) if isinstance(k["juist"], list) else [k["juist"]]


def vorm(k):
    return k.get("vorm") or ("typ" if isinstance(k["juist"], list) else "kies")


def opties(k):
    """De keuzes bij kiezen: het juiste antwoord, wat ook juist is en de foute keuzes."""
    return [k["juist"], *k.get("ook", ()), *k.get("fout", {})]


def teksten(k):
    """Alle antwoorden en keuzes van een kaartje (om na te gaan of er een é of ë in staat)."""
    return [*juiste(k), *k.get("ook", ()), *k.get("fout", {})]


def _letter_met_teken(tekst):
    return any(not c.isascii() and c.isalpha() for c in tekst)


normaal = SP.normaal
MEESTE_LES = 104    # zo breed zijn een rij van een les en haar uitleg samen
TEKEN = "/"   # tussen de stukken van een volgorde (orden)


def _woorden(tekst):
    return [w for w in (tekst or "").split() if w != TEKEN]


class Kaartjes(Onderwerp):
    """De basis: een subklasse zet `lijst_pad` en `prefix`, en vult `tekst()` in (de vraag bij een kaartje)."""
    lijst_pad = ""
    prefix = ""
    DENKFOUT_TEKST = {}   # code -> wat het kind ziet (hoogstens 2 regels, verklapt het antwoord niet)
    TIPS = {}             # soort -> [tip, tip]: de aanpak, nooit het antwoord
    KOP = {}              # soort -> het kopje op de spiekbrief
    SPIEKBRIEF = []

    # ---- de lijst ------------------------------------------------------------------
    def alle(self):
        return laad(self.lijst_pad)

    def kaartje(self, id_):
        return next((k for k in self.alle() if k["id"] == id_), None)

    def kaartjes(self, p):
        uit = [k for k in self.alle() if k["leerjaar"] <= p["max_leerjaar"] and k["soort"] in p["soorten"]]
        if SP.ZONDER_TEKENS:  # ASCII-modus: geen kaartje met é of ë in een keuze (ze zouden er gelijk uitzien;
            # een ‘aanhalingsteken’ of … wordt gewoon ' of _, dat mag)
            uit = [k for k in uit if not any(_letter_met_teken(t) for t in teksten(k))] or uit
        return uit

    def gewicht(self, k, p):
        return 2.0 if k["leerjaar"] >= p["max_leerjaar"] else 1.0

    def kies_onderwerp(self, gewichten, p, rng):
        ks = self.kaartjes(p)
        groepen = [f"{self.prefix}/{k['id']}" for k in ks]
        w = [gewichten.get(g, 1.0) * self.gewicht(k, p) for g, k in zip(groepen, ks)]
        return {"onderwerp": rng.choices(groepen, weights=w, k=1)[0]}

    # ---- Kijk en Probeer bij wat je onthoudt (kern/onthouden_les.py) -----------------
    def les_parameters(self, p, soort):
        return {**p, "soorten": [soort]}

    def les_regel(self, k):
        """(wat er vooraan staat, wat erbij hoort, uitleg) van dit kaartje, of een Regel om te typen."""
        raise NotImplementedError

    def les_past(self, a, b):
        """Mogen deze twee kaartjes samen in een rijtje?"""
        return True

    def _les_samen(self, a, b):
        """Passen deze twee samen: elk zijn eigen antwoord, en de zin erbij nog op 2 regels naast het langste antwoord?"""
        x, y = self.les_regel(a), self.les_regel(b)
        if not isinstance(x, tuple):
            return a is b or x.tekst != y.tekst
        plaats = MEESTE_LES - max(len(x[0]), len(y[0])) - max(len(x[1]), len(y[1]))
        return max(len(x[2]), len(y[2])) + 12 <= 2 * plaats and (a is b or x[1] != y[1] and self.les_past(a, b))

    def les_regels(self, v, p):
        eerste, groep = self.kaartje(v.data["id"]), self.kaartjes(self.les_parameters(p, v.data["soort"]))
        rij = OL.rijtje(eerste, groep, self._les_samen) if self._les_samen(eerste, eerste) else []
        regels = [self.les_regel(k) for k in rij]
        return OL.les(OL.kiezen(regels) if regels and isinstance(regels[0], tuple) else regels)

    # ---- de vraag ------------------------------------------------------------------
    def tekst(self, k):
        """De vraag bij dit kaartje (de subklasse)."""
        return k.get("vraag", "")

    def maak_met(self, p, rng, data=None):
        groep = (data or {}).get("onderwerp") or ""
        k = self.kaartje(groep.partition("/")[2]) if groep.startswith(self.prefix + "/") else None
        if k is None:
            ks = self.kaartjes(p)
            k = rng.choices(ks, weights=[self.gewicht(x, p) for x in ks], k=1)[0]
        return self.vraag(self.voor_niveau(k, p), rng)

    def voor_niveau(self, k, p):
        """Het kaartje zoals het op dit niveau gevraagd wordt (de subklasse: bv. meer keuzes in een hoger leerjaar)."""
        return k

    def vraag(self, k, rng):
        d = {"onderwerp": f"{self.prefix}/{k['id']}", "id": k["id"], "soort": k["soort"]}
        sleutel = f"{self.id}:{d['onderwerp']}"
        if vorm(k) == "kies":
            goed = k["juist"]
            boven = [*k["tekst"], ""] if k.get("tekst") else []
            mk = meerkeuze(opties(k), goed, rng, boven=boven, ook=k.get("ook", ()))
            return Vraag(self.id, sleutel, self.tekst(k), eenheid="", data=d, invoer="meerkeuze", **mk)
        if vorm(k) == "orden":
            juist = juiste(k)
            items = list(juist)
            while items == juist:
                rng.shuffle(items)
            return Vraag(self.id, sleutel, self.tekst(k), orden_tekst(juist, TEKEN), "", d, invoer="orden",
                         model=Ordenlijst(items, TEKEN, kolom=True, toon_juist=True), verwacht_tekst=" ".join(juist))
        d["vorm"] = "kaartje"  # het gewone antwoordvak voor één woord (werkwijze.soort_hint: "Typ het woord …")
        return Vraag(self.id, sleutel, self.tekst(k), juiste(k)[0], "", d, invoer="spelling")

    def bij_juist(self, v, getal):
        """Zijn er twee juiste keuzes (`ook`), dan zegt het programma dat de andere ook juist was."""
        ander = [a for a in juiste_opties(v.model) if a != getal] if v.invoer == "meerkeuze" else []
        return [f"En {' en '.join(ander)} was ook juist. Goed gedaan!"] if ander else []

    def k(self, v):
        return self.kaartje(v.data["id"])

    def les_kaartje(self, v, p):
        """Het kaartje waar een les haar stappen uit haalt (kern/kaart_les.py)."""
        return self.voor_niveau(self.k(v), p)

    def onderwerp_van_sleutel(self, sleutel):
        return self.groep_van_sleutel(sleutel, self.prefix)

    # ---- nakijken ------------------------------------------------------------------
    def lees_vraag(self, v, tekst):
        if v.invoer == "meerkeuze":
            return super().lees_vraag(v, tekst)
        if v.invoer == "orden":
            return " ".join(tekst.split()) or None
        return normaal(tekst) or None

    def nakijken(self, v, getal):
        if v.invoer == "meerkeuze":
            return getal in juiste_opties(v.model)
        if v.invoer == "orden":   # de woorden in volgorde: "Ik kom. / Jij gaat." en "Ik kom. Jij gaat." zijn gelijk
            return _woorden(getal) == _woorden(v.antwoord)
        return normaal(getal) in {normaal(a) for a in juiste(self.k(v))}

    def diagnose(self, v, getal):
        """(code, melding) bij een gekende foute keuze of vorm, anders None."""
        k = self.k(v)
        fout = {normaal(a): c for a, c in k.get("fout", {}).items()}
        code = fout.get(normaal(getal or "")) or self.diagnose_extra(k, getal)
        if code and code in self.DENKFOUT_TEKST:
            return code, self.DENKFOUT_TEKST[code]
        return None

    def diagnose_extra(self, k, getal):
        """Een denkfout die niet in de lijst staat (de subklasse), of None."""
        return None

    def uitleg(self, v):
        k = self.k(v)
        if k.get("uitleg"):
            return [k["uitleg"]]
        return self.uitleg_auto(k)

    def uitleg_auto(self, k):
        return [f"Het juiste antwoord is {met_punt(juiste(k)[0])}"]

    def tips(self, v):
        return list(self.TIPS.get(v.data["soort"], []))

    def tip(self, v):
        t = self.tips(v)
        return t[0] if t else ""

    def spiekbrief(self):
        return self.SPIEKBRIEF

    def kop_op_spiekbrief(self, v):
        return self.KOP.get(v.data.get("soort"))
