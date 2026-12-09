"""Meetkunde › Spiegelen (W6, 0.51): een figuur spiegelen over een as op het rasterveld (bouwsteen B5), zeggen of
een figuur symmetrisch is, symmetrieassen tellen en draaien (een kwartslag, een halve draai).
"""

from decimal import Decimal

from ..modellen import Rasterveld, meerkeuze, raster_tekst
from ..onderwerp import Onderwerp, Vraag

RIJEN, KOLOMMEN = 8, 12  # het rasterveld: past in het vak Vraag bij 80 × 24, met de tekst ernaast

# symmetrieassen: (figuur, aantal)
ASSEN = [("een vierkant", "4"), ("een rechthoek (geen vierkant)", "2"), ("een gelijkzijdige driehoek", "3"),
         ("een gelijkbenige driehoek", "1"), ("een ruit (geen vierkant)", "2"),
         ("een parallellogram (geen rechthoek)", "0"), ("een regelmatige zeshoek", "6"), ("een cirkel", "oneindig veel"),
         ("de hoofdletter A", "1"), ("de hoofdletter H", "2"), ("de hoofdletter F", "0"), ("de hoofdletter E", "1")]
AANTALLEN = ["0", "1", "2", "3", "4", "6", "oneindig veel"]

RICHTINGEN = ["naar boven", "naar rechts", "naar onder", "naar links"]
DRAAIEN = [("een kwartslag naar rechts (met de klok mee)", 1), ("een kwartslag naar links (tegen de klok in)", -1),
           ("een halve draai", 2)]
GRADEN = [("een kwartslag", "90°"), ("een halve draai", "180°"), ("driekwart draai", "270°"), ("een hele draai", "360°")]

SPIEKBRIEF = [
    ("SPIEGELEN", "accent"),
    ("  Elk vakje komt even ver aan de andere kant van de as.", ""),
    ("  Dicht bij de as blijft dicht bij de as; ver weg blijft ver weg.", ""),
    ("  ■ ■ ┆ □ □        ■ □ ┆ □ ■", ""),
    ("  Links wordt rechts: de figuur draait om, ze schuift niet op.", ""),
    ("", ""),
    ("VERSCHUIVEN", "accent"),
    ("  De figuur schuift op: ze draait niet om. Elk vakje gaat even ver.", ""),
    ("  3 naar rechts en 2 naar onder: tel per vakje 3 vakjes opzij en 2 omlaag.", ""),
    ("", ""),
    ("SYMMETRIE", "accent"),
    ("  Een figuur is symmetrisch als je ze kan dichtvouwen op een as", ""),
    ("  en beide helften precies op elkaar passen.", ""),
    ("  vierkant 4 assen · rechthoek 2 · gelijkzijdige driehoek 3", ""),
    ("  cirkel: oneindig veel · parallellogram: geen", ""),
    ("", ""),
    ("DRAAIEN", "accent"),
    ("  een kwartslag = 90°   een halve draai = 180°   een hele draai = 360°", ""),
    ("  met de klok mee = naar rechts; tegen de klok in = naar links", ""),
]


def figuur(rng, rijen, kolommen, n):
    """Een samenhangende figuur van n vakjes binnen rijen × kolommen (begint ergens en groeit vakje per vakje)."""
    vak = (rng.randrange(rijen), rng.randrange(kolommen))
    vakjes = {vak}
    while len(vakjes) < n:
        r, k = rng.choice(sorted(vakjes))
        dr, dk = rng.choice([(0, 1), (0, -1), (1, 0), (-1, 0)])
        nieuw = (r + dr, k + dk)
        if 0 <= nieuw[0] < rijen and 0 <= nieuw[1] < kolommen:
            vakjes.add(nieuw)
    return vakjes


def spiegel(vakjes, as_kolom=None, as_rij=None):
    if as_kolom is not None:
        return {(r, 2 * as_kolom - 1 - k) for r, k in vakjes}
    return {(2 * as_rij - 1 - r, k) for r, k in vakjes}


def vorm(vakjes):
    """De vorm zonder plaats (om een verschuiving te herkennen)."""
    r0, k0 = min(r for r, _ in vakjes), min(k for _, k in vakjes)
    return frozenset((r - r0, k - k0) for r, k in vakjes)  # frozenset: ook als element van een verzameling


class Spiegelen(Onderwerp):
    id = "wiskunde.meetkunde.spiegelen"
    naam = "Spiegelen"
    spiek_kop = "SPIEGELEN"
    omschrijving = "spiegelen over een as, symmetrie, verschuiven en draaien"
    denkfouten = {"spiegel_geschoven": "de figuur verschoven in plaats van gespiegeld",
                  "spiegel_half": "maar een deel van de figuur gespiegeld",
                  "draai_verkeerd": "naar de verkeerde kant gedraaid",
                  "schuif_gespiegeld": "gespiegeld in plaats van verschoven",
                  "schuif_afstand": "verschoven, maar niet zo ver als gevraagd"}
    vast = ("soort",)

    def onderwerp_van_sleutel(self, sleutel):
        delen = sleutel.split(":")
        return delen[1] if len(delen) >= 3 and delen[0] == self.id else None

    def maak_met(self, p, rng, data=None):
        soort = data["soort"] if data and data.get("soort") in p["soorten"] else rng.choice(p["soorten"])
        return getattr(self, "_" + soort)(p, rng)

    # ---- de vragen ---------------------------------------------------------------------------------------------
    def _spiegel(self, p, rng, verticaal):
        n = rng.randint(p["min_vakjes"], p["max_vakjes"])
        if verticaal:
            as_kolom, as_rij = KOLOMMEN // 2, None
            vakjes = figuur(rng, RIJEN, as_kolom, n)
            start = (min(r for r, _ in vakjes), as_kolom)
        else:
            as_kolom, as_rij = None, RIJEN // 2
            vakjes = figuur(rng, as_rij, KOLOMMEN, n)
            start = (as_rij, min(k for _, k in vakjes))
        juist = spiegel(vakjes, as_kolom, as_rij)
        m = Rasterveld(RIJEN, KOLOMMEN, vakjes, as_kolom, as_rij)
        soort = "spiegel_v" if verticaal else "spiegel_h"
        d = {"soort": soort, "onderwerp": soort, "vast": raster_tekst(vakjes), "start": list(start)}
        kant = "rechts van de as" if verticaal else "onder de as"
        return Vraag(self.id, f"{self.id}:{soort}:{raster_tekst(vakjes).replace(' ', '_')}",
                     f"Spiegel de figuur over de stippellijn: kleur de vakjes {kant}.", raster_tekst(juist),
                     data=d, invoer="raster", model=m,
                     verwacht_tekst=f"de groene vakjes (rij,kolom: {raster_tekst(juist)})")

    def _spiegel_v(self, p, rng):
        return self._spiegel(p, rng, True)

    def _spiegel_h(self, p, rng):
        return self._spiegel(p, rng, False)

    def _verschuiven(self, p, rng):
        """W9 (0.54): schuif de figuur zoveel vakjes naar rechts (of naar onder; vanaf het 5de soms beide). De
        figuur blijft staan, het kind kleurt waar ze terechtkomt; de twee raken elkaar niet."""
        n = rng.randint(p["min_vakjes"], p["max_vakjes"])
        twee = p.get("schuif_twee") and rng.random() < 0.5
        richting = "beide" if twee else rng.choice(["rechts", "onder"])
        for _ in range(200):
            vakjes = figuur(rng, RIJEN // 2 if richting != "rechts" else RIJEN,
                            KOLOMMEN // 2 - 1 if richting != "onder" else KOLOMMEN, n)
            hoog = max(r for r, _ in vakjes) - min(r for r, _ in vakjes) + 1
            breed = max(k for _, k in vakjes) - min(k for _, k in vakjes) + 1
            ruimte_k = KOLOMMEN - 1 - max(k for _, k in vakjes)
            ruimte_r = RIJEN - 1 - max(r for r, _ in vakjes)
            dk = rng.randint(breed, ruimte_k) if richting != "onder" and ruimte_k >= breed else 0
            dr = rng.randint(hoog, ruimte_r) if richting != "rechts" and ruimte_r >= hoog else 0
            if twee:  # schuin: de twee figuren raken elkaar niet, ook als één afstand kleiner is
                dr = rng.randint(1, ruimte_r) if ruimte_r >= 1 else 0
            if (richting == "rechts" and dk) or (richting == "onder" and dr) or (twee and dk and dr):
                break
        juist = {(r + dr, k + dk) for r, k in vakjes}
        m = Rasterveld(RIJEN, KOLOMMEN, vakjes)
        delen = ([f"{dk} {'vakje' if dk == 1 else 'vakjes'} naar rechts"] if dk else []) + \
                ([f"{dr} {'vakje' if dr == 1 else 'vakjes'} naar onder"] if dr else [])
        d = {"soort": "verschuiven", "onderwerp": "verschuiven", "vast": raster_tekst(vakjes), "dr": dr, "dk": dk,
             "start": list(min(vakjes))}  # de cursor begint op de figuur (niet op het antwoord)
        return Vraag(self.id, f"{self.id}:verschuiven:{raster_tekst(vakjes).replace(' ', '_')}:{dr}_{dk}",
                     f"Schuif de figuur {' en '.join(delen)}: kleur waar ze terechtkomt.", raster_tekst(juist),
                     data=d, invoer="raster", model=m,
                     verwacht_tekst=f"de groene vakjes (rij,kolom: {raster_tekst(juist)})")

    def _symmetrisch(self, p, rng):
        as_kolom = KOLOMMEN // 2
        helft = figuur(rng, RIJEN, as_kolom, rng.randint(p["min_vakjes"], p["max_vakjes"]))
        if not any(k == as_kolom - 1 for _, k in helft):  # de figuur raakt de as: één figuur, geen twee
            helft.add((min(r for r, _ in helft), as_kolom - 1))
        vakjes = helft | spiegel(helft, as_kolom)
        symmetrisch = rng.random() < 0.5
        if not symmetrisch:  # één vakje rechts op een andere plaats
            weg = rng.choice(sorted(v for v in vakjes if v[1] >= as_kolom))
            vrij = [(r, k) for r in range(RIJEN) for k in range(as_kolom, KOLOMMEN) if (r, k) not in vakjes
                    and any((r + dr, k + dk) in vakjes - {weg} for dr, dk in ((0, 1), (0, -1), (1, 0), (-1, 0)))]
            vakjes = (vakjes - {weg}) | {rng.choice(vrij)}
            symmetrisch = vakjes == spiegel(vakjes, as_kolom)
        m = Rasterveld(RIJEN, KOLOMMEN, vakjes, as_kolom)
        d = {"soort": "symmetrisch", "onderwerp": "symmetrisch", "klad": "nee", "vast": raster_tekst(vakjes)}
        return Vraag(self.id, f"{self.id}:symmetrisch:{raster_tekst(vakjes).replace(' ', '_')}",
                     "Is de figuur symmetrisch? De stippellijn is de as.", "ja" if symmetrisch else "nee",
                     data=d, invoer="janee", model=m)

    def _assen(self, p, rng):
        fig, juist = rng.choice(ASSEN)
        fout = rng.sample([a for a in AANTALLEN if a != juist], 3)
        opties = sorted([juist, *fout], key=AANTALLEN.index)
        d = {"soort": "assen", "onderwerp": "assen", "klad": "nee", "figuur": fig}
        return Vraag(self.id, f"{self.id}:assen:{fig.replace(' ', '_')}",
                     f"Hoeveel symmetrieassen heeft {fig}?", invoer="meerkeuze", data=d,
                     **meerkeuze(opties, juist))

    def _draaien(self, p, rng):
        if rng.random() < 0.3:
            naam, juist = rng.choice(GRADEN)
            d = {"soort": "draaien", "onderwerp": "draaien_graden", "klad": "nee", "graden": True}
            return Vraag(self.id, f"{self.id}:draaien:{juist}", f"Hoeveel graden is {naam}?", invoer="meerkeuze",
                         data=d, **meerkeuze([g for _, g in GRADEN], juist))
        begin = rng.randrange(4)
        draai, stap = rng.choice(DRAAIEN)
        juist = RICHTINGEN[(begin + stap) % 4]
        d = {"soort": "draaien", "onderwerp": "draaien_pijl", "klad": "nee", "begin": begin, "stap": stap}
        return Vraag(self.id, f"{self.id}:draaien:{begin}_{stap}",
                     f"Een pijl wijst {RICHTINGEN[begin]}. Hij draait {draai}. Waar wijst hij nu?",
                     invoer="meerkeuze", data=d, **meerkeuze(list(RICHTINGEN), juist))

    # ---- nakijken en uitleg -------------------------------------------------------------------------------------
    def diagnose(self, v, gegeven):
        d, s = v.data, v.data["soort"]
        if gegeven is None or gegeven == v.antwoord:
            return None
        if s.startswith("spiegel"):
            vast, juist = lees(d["vast"]), lees(v.antwoord)
            kind = lees(gegeven)
            if kind and kind < juist:
                return "spiegel_half", "Je kleurde maar een deel: elk vakje van de figuur krijgt een spiegelbeeld."
            if kind and vorm(kind) == vorm(vast) and vorm(vast) != vorm(juist):
                return "spiegel_geschoven", ("Je schoof de figuur op. Bij spiegelen draait ze om: wat dicht bij de as "
                                             "is, blijft dicht bij de as.")
            return None
        if s == "verschuiven":
            vast, juist, kind = lees(d["vast"]), lees(v.antwoord), lees(gegeven)
            gespiegeld = {vorm(spiegel(vast, as_kolom=0)), vorm(spiegel(vast, as_rij=0))}
            if kind and vorm(kind) != vorm(vast) and vorm(kind) in gespiegeld:
                return "schuif_gespiegeld", "Je spiegelde de figuur. Bij verschuiven blijft ze precies hetzelfde."
            if kind and vorm(kind) == vorm(vast) and kind != juist:
                return "schuif_afstand", "De figuur klopt, maar ze staat niet op de juiste plaats: tel de vakjes."
            return None
        if s == "draaien" and "stap" in d and d["stap"] != 2 and gegeven == RICHTINGEN[(d["begin"] - d["stap"]) % 4]:
            return "draai_verkeerd", "Je draaide naar de andere kant. Met de klok mee = naar rechts."
        return None

    def uitleg(self, v):
        d, s = v.data, v.data["soort"]
        if s.startswith("spiegel"):
            return ["Groen = het spiegelbeeld: elk vakje even ver van de as, aan de andere kant."]
        if s == "verschuiven":
            stap = " en ".join(t for t in (f"{d['dk']} naar rechts" if d["dk"] else "",
                                           f"{d['dr']} naar onder" if d["dr"] else "") if t)
            return [f"Groen = de verschoven figuur: elk vakje gaat {stap}. De figuur draait niet om."]
        if s == "symmetrisch":
            if v.antwoord == "ja":
                return ["Vouw je de figuur dicht op de stippellijn, dan passen beide helften precies op elkaar."]
            return ["Vouw je de figuur dicht op de stippellijn, dan passen de helften niet: één vakje staat anders."]
        if s == "assen":
            assen = "1 symmetrieas" if v.antwoord == "1" else f"{v.antwoord} symmetrieassen"
            return [f"{d['figuur'][:1].upper()}{d['figuur'][1:]} heeft {assen}.",
                    "Zo vaak kan je de figuur dichtvouwen zodat beide helften precies op elkaar passen."]
        if d.get("graden"):
            return [f"Een kwartslag = 90°, een halve draai = 180°, een hele draai = 360°. Het antwoord: {v.antwoord}."]
        draai = {1: "een kwartslag met de klok mee", -1: "een kwartslag tegen de klok in", 2: "een halve draai"}
        return [f"De pijl wees {RICHTINGEN[d['begin']]}. Na {draai[d['stap']]} wijst hij {v.antwoord}.",
                "Met de klok mee: boven → rechts → onder → links. Tegen de klok in: andersom."]

    def tip(self, v):
        s = v.data["soort"]
        if s.startswith("spiegel"):
            return "Tel voor elk vakje hoe ver het van de as staat. Zet het spiegelbeeld even ver aan de andere kant."
        if s == "verschuiven":
            return "Kies één vakje van de figuur en tel de stappen. Teken de rest van de figuur daar precies na."
        if s == "symmetrisch":
            return "Vergelijk vakje per vakje: staat er aan de andere kant van de as, even ver, ook een vakje?"
        if s == "assen":
            return "Stel je voor dat je de figuur dichtvouwt. Op hoeveel manieren passen de helften precies?"
        return "Draai je hoofd mee: met de klok mee gaat het van boven naar rechts, naar onder, naar links."

    def spiekbrief(self):
        return SPIEKBRIEF

    def kop_op_spiekbrief(self, v):
        s = v.data.get("soort", "")
        if s == "verschuiven":
            return "VERSCHUIVEN"
        return "DRAAIEN" if s == "draaien" else "SYMMETRIE" if s in ("symmetrisch", "assen") else self.spiek_kop


def lees(tekst):
    return {tuple(int(g) for g in stuk.split(",")) for stuk in (tekst or "").split()}


SPIEGELEN = Spiegelen()
