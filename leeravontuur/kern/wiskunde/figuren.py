"""Meetkunde › Figuren (W6, 0.51): vlakke figuren benoemen bij een tekening (bouwsteen B6), wie ben ik
(eigenschappen), evenwijdig en loodrecht, ruimtefiguren (ribben, zijvlakken, hoekpunten), een grondplan met getallen
en de ontvouwing van een kubus (op het rasterveld, B5).
"""

from decimal import Decimal

from ..modellen import Grondplan, Invultabel, Rasterveld, invul_tekst, invul_waarden, meerkeuze
from ..onderwerp import Onderwerp, Vraag

D = Decimal


def _driehoek_recht(n):
    return [f"│{' ' * (2 * i)}╲" for i in range(n)] + ["└" + "─" * (2 * n)]


def _driehoek_gelijkbenig(n):
    return [" " * (n - i) + "╱" + " " * (2 * i) + "╲" for i in range(n)] + [" " + "─" * (2 * n)]


def _rechthoek(b, h):
    return ["┌" + "─" * b + "┐", *["│" + " " * b + "│" for _ in range(h)], "└" + "─" * b + "┘"]


def _parallellogram(b, h):
    return [" " * (h + 1) + "─" * b] + [" " * (h - i) + "╱" + " " * (b - 1) + "╱" for i in range(h)] + \
        [" " + "─" * b]


def _trapezium(b, h):
    return [" " * (h + 1) + "─" * b] + [" " * (h - i) + "╱" + " " * (b + 2 * i) + "╲" for i in range(h)] + \
        [" " + "─" * (b + 2 * h)]


def _ruit(n):
    boven = [" " * (n - 1 - i) + "╱" + " " * (2 * i) + "╲" for i in range(n)]
    onder = [" " * i + "╲" + " " * (2 * (n - 1 - i)) + "╱" for i in range(n)]
    return boven + onder


def _vijfhoek(n):
    dak = [" " * (n - i) + "╱" + " " * (2 * i) + "╲" for i in range(n)]
    return dak + [" │" + " " * (2 * n - 2) + "│"] * 2 + [" └" + "─" * (2 * n - 2) + "┘"]


def _zeshoek(n):
    return ([" " * (n + 1) + "─" * (2 * n)] + [" " * (n - i) + "╱" + " " * (2 * n + 2 * i) + "╲" for i in range(n)]
            + [" " * i + " ╲" + " " * (4 * n - 2 * i - 2) + "╱" for i in range(n)][:-1]
            + [" " * n + "╲" + " " * (2 * n) + "╱"] + [" " * (n + 1) + "─" * (2 * n)])


# de tekeningen per figuur (een paar maten); de naam is ook het juiste antwoord
TEKENINGEN = {
    "vierkant": [_rechthoek(8, 3), _rechthoek(10, 4)],
    "rechthoek": [_rechthoek(16, 3), _rechthoek(6, 5), _rechthoek(20, 2)],
    "rechthoekige driehoek": [_driehoek_recht(4), _driehoek_recht(5)],
    "gelijkbenige driehoek": [_driehoek_gelijkbenig(4), _driehoek_gelijkbenig(5)],
    "parallellogram": [_parallellogram(12, 3), _parallellogram(10, 4)],
    "trapezium": [_trapezium(8, 3), _trapezium(6, 4)],
    "ruit": [_ruit(3), _ruit(4)],
    "vijfhoek": [_vijfhoek(4)],
    "zeshoek": [_zeshoek(2)],
}
DRIEHOEKEN = ("rechthoekige driehoek", "gelijkbenige driehoek")

# wie ben ik: de eigenschappen per figuur ("Ik heb ...")
EIGENSCHAPPEN = {
    "vierkant": "4 rechte hoeken en 4 even lange zijden",
    "rechthoek": "4 rechte hoeken, maar niet al mijn zijden zijn even lang",
    "ruit": "4 even lange zijden, maar geen rechte hoeken",
    "parallellogram": "2 paar evenwijdige zijden, maar geen rechte hoeken en niet 4 even lange zijden",
    "trapezium": "4 zijden en precies 1 paar evenwijdige zijden",
    "rechthoekige driehoek": "3 zijden en 1 rechte hoek",
    "gelijkbenige driehoek": "3 zijden, waarvan precies 2 even lang",
    "gelijkzijdige driehoek": "3 zijden en ze zijn alle 3 even lang",
    "vijfhoek": "5 zijden en 5 hoeken",
    "zeshoek": "6 zijden en 6 hoeken",
}
NAMEN = ["vierkant", "rechthoek", "ruit", "parallellogram", "trapezium", "rechthoekige driehoek",
         "gelijkbenige driehoek", "gelijkzijdige driehoek", "vijfhoek", "zeshoek"]

# evenwijdig en loodrecht: tekeningen met twee lijnen
EVENWIJDIG, LOODRECHT, GEEN = "evenwijdig (∥)", "loodrecht (⊥)", "geen van beide"
LIJNEN = {
    EVENWIJDIG: [["──────────", "", "──────────"], ["│    │", "│    │", "│    │", "│    │"],
                 ["   ╱    ╱", "  ╱    ╱", " ╱    ╱", "╱    ╱"]],
    LOODRECHT: [["    │", "    │", "────┼────", "    │"], ["│", "│", "│", "└────────"],
                ["────────┬", "        │", "        │", "        │"]],
    GEEN: [["   ╱", "  ╱", " ╱", "╱────────"], ["╲", " ╲", "  ╲", "   ╲", "────────"],
           ["│  ╱", "│ ╱", "│╱", "│"]],
}

# ruimtefiguren: (ribben, zijvlakken, hoekpunten)
RUIMTE = {"kubus": (12, 6, 8), "balk": (12, 6, 8), "piramide met een vierkant grondvlak": (8, 5, 5),
          "driezijdig prisma": (9, 5, 6), "driezijdige piramide": (6, 4, 4)}
TELLEN = ("ribben", "zijvlakken", "hoekpunten")

# een vierkant is ook een rechthoek, een ruit, ...: die namen zijn geen foute keuze bij die figuur
OOK = {"vierkant": {"rechthoek", "ruit", "parallellogram", "trapezium"}, "rechthoek": {"parallellogram", "trapezium"},
       "ruit": {"parallellogram", "trapezium"}, "parallellogram": {"trapezium"},
       "rechthoekige driehoek": {"gelijkbenige driehoek"},
       "gelijkbenige driehoek": {"gelijkzijdige driehoek"}, "gelijkzijdige driehoek": {"gelijkbenige driehoek"}}


def is_kubusnet(vakjes):
    """Rol een dobbelsteen over de vakjes: een ontvouwing is juist als elk vakje een ander vlak van de kubus is."""
    rol = {(0, 1): ("oost", "west"), (0, -1): ("west", "oost"), (1, 0): ("zuid", "noord"), (-1, 0): ("noord", "zuid")}
    begin = min(vakjes)
    vlak = {begin: {n: n for n in ("onder", "boven", "noord", "zuid", "oost", "west")}}
    rij = [begin]
    while rij:
        r, k = rij.pop()
        for (dr, dk), (voor, achter) in rol.items():
            nb = (r + dr, k + dk)
            if nb in vakjes and nb not in vlak:  # kantelen over de rand: voor → onder → achter → boven → voor
                o = vlak[(r, k)]
                vlak[nb] = {**o, "onder": o[voor], voor: o["boven"], "boven": o[achter], achter: o["onder"]}
                rij.append(nb)
    return len(vlak) == len(vakjes) == 6 and len({v["onder"] for v in vlak.values()}) == 6


def _zeshokjes():
    """Alle 35 vormen van 6 vakjes (zonder draaiingen en spiegelingen): 11 zijn een ontvouwing van een kubus."""
    vormen = {frozenset([(0, 0)])}
    for _ in range(5):
        vormen = {frozenset(normaal(set(v) | {(r + dr, k + dk)})) for v in vormen for r, k in v
                  for dr, dk in ((0, 1), (1, 0), (0, -1), (-1, 0)) if (r + dr, k + dk) not in v}
    uniek = {}
    for v in vormen:
        varianten = []
        w = set(v)
        for spiegel in range(2):
            for _ in range(4):
                w = {(k, -r) for r, k in w}
                varianten.append(tuple(sorted(normaal(w))))
            w = {(r, -k) for r, k in w}
        uniek[min(varianten)] = True
    return sorted(uniek)


SPIEKBRIEF = [
    ("VLAKKE FIGUREN", "accent"),
    ("  vierkant: 4 rechte hoeken, 4 even lange zijden", ""),
    ("  rechthoek: 4 rechte hoeken; ruit: 4 even lange zijden", ""),
    ("  parallellogram: 2 paar evenwijdige zijden; trapezium: 1 paar", ""),
    ("  driehoek: rechthoekig (1 rechte hoek), gelijkbenig (2 even lange zijden)", ""),
    ("", ""),
    ("LIJNEN", "accent"),
    ("  evenwijdig (∥): ze snijden elkaar nooit, ook niet als je ze verlengt", ""),
    ("  loodrecht (⊥): ze vormen een rechte hoek", ""),
    ("", ""),
    ("RUIMTEFIGUREN", "accent"),
    ("  ribben = de randen · zijvlakken = de vlakken · hoekpunten = de hoeken", ""),
    ("  kubus en balk: 12 ribben, 6 zijvlakken, 8 hoekpunten", ""),
    ("  Een grondplan: het getal = zoveel blokjes op elkaar.", ""),
    ("  Van voren gezien: per kolom het grootste getal (de hoogste toren).", ""),
]


def normaal(vakjes):
    r0, k0 = min(r for r, _ in vakjes), min(k for _, k in vakjes)
    return {(r - r0, k - k0) for r, k in vakjes}


def draai(vakjes, rng):
    """Een willekeurige draaiing en spiegeling van een ontvouwing."""
    for _ in range(rng.randrange(4)):
        vakjes = {(k, -r) for r, k in vakjes}
    if rng.random() < 0.5:
        vakjes = {(r, -k) for r, k in vakjes}
    return normaal(vakjes)


class Figuren(Onderwerp):
    id = "wiskunde.meetkunde.figuren"
    naam = "Figuren"
    spiek_kop = "VLAKKE FIGUREN"
    omschrijving = "vlakke figuren, evenwijdig en loodrecht, ruimtefiguren"
    denkfouten = {"fig_tellen_verwisseld": "ribben, zijvlakken en hoekpunten verwisseld",
                  "grondplan_vakjes": "de vakjes van het grondplan geteld in plaats van de blokjes",
                  "aanzicht_opgeteld": "bij een aanzicht de blokjes van een kolom opgeteld in plaats van de hoogste",
                  "aanzicht_voorste_rij": "bij een aanzicht alleen de voorste rij overgenomen"}
    vast = ("soort",)

    def onderwerp_van_sleutel(self, sleutel):
        delen = sleutel.split(":")
        return delen[1] if len(delen) >= 3 and delen[0] == self.id else None

    def maak_met(self, p, rng, data=None):
        soort = data["soort"] if data and data.get("soort") in p["soorten"] else rng.choice(p["soorten"])
        return getattr(self, "_" + soort)(p, rng)

    # ---- de vragen ---------------------------------------------------------------------------------------------
    def _benoemen(self, p, rng):
        naam = rng.choice(p["figuren"])
        tekening = rng.choice(TEKENINGEN[naam])
        kan = [n for n in p["figuren"] if n != naam and n not in OOK.get(naam, ())]
        opties = [naam, *rng.sample(kan, min(3, len(kan)))]
        d = {"soort": "benoemen", "onderwerp": "benoemen", "klad": "nee", "figuur": naam}
        return Vraag(self.id, f"{self.id}:benoemen:{naam.replace(' ', '_')}_{TEKENINGEN[naam].index(tekening)}",
                     "Welke figuur is dit?", invoer="meerkeuze", data=d,
                     **meerkeuze(sorted(opties, key=NAMEN.index), naam, boven=[*tekening, ""]))

    def _wie(self, p, rng):
        naam = rng.choice([n for n in EIGENSCHAPPEN if n in p["figuren"] or n == "gelijkzijdige driehoek"])
        zin = f"Ik heb {EIGENSCHAPPEN[naam]}."
        opties = [naam, *rng.sample([n for n in NAMEN if n != naam and n not in OOK.get(naam, ())], 3)]
        d = {"soort": "wie", "onderwerp": "wie", "klad": "nee", "figuur": naam}
        return Vraag(self.id, f"{self.id}:wie:{naam.replace(' ', '_')}", f"Wie ben ik? {zin}", invoer="meerkeuze",
                     data=d, **meerkeuze(sorted(opties, key=NAMEN.index), naam))

    def _lijnen(self, p, rng):
        juist = rng.choice([EVENWIJDIG, LOODRECHT, GEEN])
        tekening = rng.choice(LIJNEN[juist])
        d = {"soort": "lijnen", "onderwerp": "lijnen", "klad": "nee"}
        return Vraag(self.id, f"{self.id}:lijnen:{juist[:4]}_{LIJNEN[juist].index(tekening)}",
                     "Hoe staan de twee lijnen ten opzichte van elkaar?", invoer="meerkeuze", data=d,
                     **meerkeuze([EVENWIJDIG, LOODRECHT, GEEN], juist, boven=[*tekening, ""]))

    def _ruimte(self, p, rng):
        fig = rng.choice(p["ruimtefiguren"])
        wat = rng.choice(p["tellen"])
        aantal = RUIMTE[fig][TELLEN.index(wat)]
        d = {"soort": "ruimte", "onderwerp": f"ruimte_{wat}", "figuur": fig, "wat": wat, "klad": "nee"}
        return Vraag(self.id, f"{self.id}:ruimte:{fig.replace(' ', '_')}_{wat}", f"Hoeveel {wat} heeft een {fig}?",
                     D(aantal), data=d)

    def _grondplan(self, p, rng):
        rijen, kolommen = rng.choice([(2, 2), (2, 3), (3, 3)])
        getallen = [[rng.randint(0, p["hoogste"]) for _ in range(kolommen)] for _ in range(rijen)]
        if not any(any(rij) for rij in getallen):
            getallen[0][0] = 1
        plan = Grondplan(getallen)
        d = {"soort": "grondplan", "onderwerp": "grondplan", "getallen": getallen}
        sleutel = "_".join("".join(str(g) for g in rij) for rij in getallen)
        return Vraag(self.id, f"{self.id}:grondplan:{sleutel}",
                     "Een grondplan: het getal zegt hoeveel blokjes er op elkaar staan. Hoeveel blokjes zijn er samen?",
                     D(plan.blokjes()), data=d, model=plan)

    def _aanzicht(self, p, rng):
        """W7 (0.52): een grondplan met getallen; hoe hoog is elke kolom als je van voren kijkt? Het grondplan staat in
        een invultabel (B4): achteraan bovenaan, vooraan onderaan, en daaronder de rij die het kind invult."""
        rijen, kolommen = rng.choice([(2, 3), (3, 3), (3, 2), (2, 4)])
        while True:
            getallen = [[rng.randint(0, p["hoogste"]) for _ in range(kolommen)] for _ in range(rijen)]
            hoog = [max(rij[k] for rij in getallen) for k in range(kolommen)]
            som = [sum(rij[k] for rij in getallen) for k in range(kolommen)]
            if min(hoog) > 0 and som != hoog and getallen[-1] != hoog:  # elke kolom heeft blokjes; geen weggever
                break
        koppen = (["achteraan", "vooraan"] if rijen == 2 else ["achteraan", "midden", "vooraan"]) + ["van voren"]
        tabel = Invultabel(koppen, [[str(g) if g else "" for g in rij] for rij in getallen] + [[None] * kolommen])
        d = {"soort": "aanzicht", "onderwerp": "aanzicht", "klad": "nee", "getallen": getallen}
        sleutel = "_".join("".join(str(g) for g in rij) for rij in getallen)
        return Vraag(self.id, f"{self.id}:aanzicht:{sleutel}",
                     "Een grondplan: het getal = zoveel blokjes op elkaar. Hoeveel blokjes hoog is elke kolom, van "
                     "voren gezien?", invul_tekst(str(h) for h in hoog), invoer="invultabel", model=tabel, data=d)

    def _aanzicht_rechts(self, p, rng):
        """W8 (0.53): hetzelfde grondplan, maar van rechts gezien: hoe hoog is elke rij? Het kind vult de lege kolom
        rechts van het grondplan in (rij per rij, van boven naar onder)."""
        rijen, kolommen = rng.choice([(2, 3), (3, 3), (3, 2), (2, 4)])
        while True:
            getallen = [[rng.randint(0, p["hoogste"]) for _ in range(kolommen)] for _ in range(rijen)]
            hoog = [max(rij) for rij in getallen]
            som = [sum(rij) for rij in getallen]
            rechts = [rij[-1] for rij in getallen]
            if min(hoog) > 0 and som != hoog and rechts != hoog:  # elke rij heeft blokjes; geen weggever
                break
        koppen = ["achteraan", "vooraan"] if rijen == 2 else ["achteraan", "midden", "vooraan"]
        tabel = Invultabel(koppen, [[str(g) if g else "" for g in rij] + [None] for rij in getallen])
        d = {"soort": "aanzicht_rechts", "onderwerp": "aanzicht", "klad": "nee", "getallen": getallen}
        sleutel = "_".join("".join(str(g) for g in rij) for rij in getallen)
        return Vraag(self.id, f"{self.id}:aanzicht_rechts:{sleutel}",
                     "Een grondplan: het getal = zoveel blokjes op elkaar. Je kijkt van rechts. Hoeveel blokjes hoog "
                     "is elke rij? Vul de lege kolom rechts in.", invul_tekst(str(h) for h in hoog),
                     invoer="invultabel", model=tabel, data=d)

    def _ontvouwing(self, p, rng):
        geldig = rng.random() < 0.5
        vakjes = draai(set(rng.choice(NETTEN if geldig else GEEN_NETTEN)), rng)
        rijen, kolommen = max(r for r, _ in vakjes) + 1, max(k for _, k in vakjes) + 1
        m = Rasterveld(rijen, kolommen, vakjes)
        d = {"soort": "ontvouwing", "onderwerp": "ontvouwing", "klad": "nee"}
        tekst = "_".join(f"{r}{k}" for r, k in sorted(vakjes))
        return Vraag(self.id, f"{self.id}:ontvouwing:{tekst}", "Kun je van deze ontvouwing een kubus vouwen?",
                     "ja" if geldig else "nee", data=d, invoer="janee", model=m)

    # ---- nakijken en uitleg -------------------------------------------------------------------------------------
    def diagnose(self, v, gegeven):
        if gegeven is None or gegeven == v.antwoord:
            return None
        d, s = v.data, v.data["soort"]
        if s == "ruimte" and gegeven in [D(a) for a in RUIMTE[d["figuur"]]]:
            wat = TELLEN[[D(a) for a in RUIMTE[d["figuur"]]].index(gegeven)]
            return "fig_tellen_verwisseld", f"Dat zijn de {wat}. De {d['wat']} zijn iets anders (zie de spiekbrief)."
        if s == "aanzicht":
            kolommen = list(zip(*d["getallen"]))
            if invul_waarden(gegeven) == [str(sum(k)) for k in kolommen]:
                return "aanzicht_opgeteld", "Je telde op. Van voren zie je alleen de hoogste toren per kolom."
            if invul_waarden(gegeven) == [str(g) for g in d["getallen"][-1]]:
                return "aanzicht_voorste_rij", "Een hogere toren achteraan steekt boven de voorste rij uit."
            return None
        if s == "aanzicht_rechts":
            if invul_waarden(gegeven) == [str(sum(rij)) for rij in d["getallen"]]:
                return "aanzicht_opgeteld", "Je telde op. Van rechts zie je alleen de hoogste toren per rij."
            if invul_waarden(gegeven) == [str(rij[-1]) for rij in d["getallen"]]:
                return "aanzicht_voorste_rij", "Een hogere toren verder links steekt boven de toren rechts uit."
            return None
        if s == "grondplan" and gegeven == sum(1 for rij in d["getallen"] for g in rij if g):
            return "grondplan_vakjes", "Je telde de vakjes. Het getal in een vakje zegt hoeveel blokjes op elkaar staan."
        return None

    def uitleg(self, v):
        d, s = v.data, v.data["soort"]
        if s in ("benoemen", "wie"):
            return [f"Een {d['figuur']} heeft {EIGENSCHAPPEN[d['figuur']].replace('mijn', 'zijn')}."]
        if s == "lijnen":
            return {EVENWIJDIG: ["Evenwijdige lijnen blijven overal even ver uit elkaar: ze snijden nooit."],
                    LOODRECHT: ["Loodrechte lijnen vormen een rechte hoek (90°)."],
                    GEEN: ["De lijnen snijden elkaar, maar niet in een rechte hoek: geen van beide."]}[v.antwoord]
        if s == "ruimte":
            r, z, h = RUIMTE[d["figuur"]]
            return [f"Een {d['figuur']} heeft {r} ribben, {z} zijvlakken en {h} hoekpunten."]
        if s == "aanzicht":
            kolommen = list(zip(*d["getallen"]))
            return ["Van voren zie je in elke kolom alleen de hoogste toren: het grootste getal van die kolom.",
                    "  " + " · ".join(f"kolom {i + 1}: {' en '.join(str(g) for g in k)} → {max(k)}"
                                      for i, k in enumerate(kolommen))]
        if s == "aanzicht_rechts":
            return ["Van rechts zie je per rij de hoogste toren: " +
                    ", ".join(f"{k} {max(rij)}" for k, rij in zip(v.model.koppen, d["getallen"])) + "."]
        if s == "grondplan":
            som = " + ".join(str(g) for rij in d["getallen"] for g in rij if g)
            return [f"Tel alle getallen op: {som} = {v.antwoord}."]
        if v.antwoord == "ja":
            return ["Vouw de vakjes rond het middelste vlak: elk vlak van de kubus komt precies één keer."]
        return ["Twee vlakken komen op dezelfde plaats terecht (of er blijft een gat): geen kubus."]

    def tip(self, v):
        s = v.data["soort"]
        if s in ("benoemen", "wie"):
            return "Tel de zijden en kijk naar de hoeken: zijn er rechte hoeken? Zijn er zijden even lang?"
        if s == "lijnen":
            return "Snijden de lijnen elkaar als je ze verlengt? En vormen ze dan een rechte hoek?"
        if s == "ruimte":
            return "Ribben zijn de randen, zijvlakken de vlakken, hoekpunten de punten waar ribben samenkomen."
        if s == "grondplan":
            return "Het getal in een vakje = zoveel blokjes op elkaar. Tel alle getallen op."
        if s == "aanzicht":
            return "Kijk kolom per kolom van voren: een hoge toren achteraan steekt boven een lage vooraan uit."
        if s == "aanzicht_rechts":
            return "Kijk rij per rij van rechts: een hoge toren links steekt boven een lage toren rechts uit."
        return "Stel je voor dat je de vakjes omhoog plooit. Komt elk vlak van de kubus één keer?"

    def spiekbrief(self):
        return SPIEKBRIEF

    def kop_op_spiekbrief(self, v):
        s = v.data.get("soort", "")
        ruimte = ("ruimte", "grondplan", "aanzicht", "aanzicht_rechts", "ontvouwing")
        return "LIJNEN" if s == "lijnen" else "RUIMTEFIGUREN" if s in ruimte else self.spiek_kop


ZESHOKJES = _zeshokjes()
NETTEN = [v for v in ZESHOKJES if is_kubusnet(set(v))]
GEEN_NETTEN = [v for v in ZESHOKJES if not is_kubusnet(set(v))]
FIGUREN = Figuren()
