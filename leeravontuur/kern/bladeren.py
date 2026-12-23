"""Bladeren (1.4.2, werk/afgewerkt/bladeren.md): wat het kind leest, staat op pagina's, overal op dezelfde manier.

Een pagina toont hele stukken: een alinea, een kopje met zijn regels, een fout met haar uitleg. `paginas` zoekt de beste
verdeling: eerst zo weinig mogelijk stukken doorknippen, dan zo weinig mogelijk pagina's, dan pagina's die ongeveer even
vol zijn (geen laatste pagina met één regel). Een stuk dat langer is dan een pagina, wordt geknipt waar dat het minst
stoort (`knippen`). Hier staat alleen de verdeling; het tekenen en de toetsen staan in de terminal (vak.blad_rand).
"""

# hoe erg is een nieuwe pagina vóór deze regel?
HEEL = 0          # na een lege regel, of vóór een kopje: de stukken blijven heel
NIEUWE_REGEL = 1  # binnen een stuk, vóór een regel die vooraan begint
INGESPRONGEN = 10  # vóór een regel die bij de regel erboven hoort
MIDDEN_IN = 100   # midden in een zin (de regel werd afgebroken)
NA_KOPJE = 1000   # een kopje alleen onderaan de pagina
DUN = 30          # een pagina met 1 of 2 regels, terwijl er veel meer op past (DUN_VANAF)
DUN_VANAF = 8


def is_leeg(regel):
    return not regel[0].strip()


def is_kopje(regel):
    return regel[1] in ("accent", "bold") and not is_leeg(regel) and not regel[0].startswith(" ")


def knippen(regels, vervolg=()):
    """Per regel (tekst, rol) hoe erg een nieuwe pagina ervoor is. vervolg = de nummers van de regels die het vervolg
    zijn van een afgebroken regel."""
    vervolg, uit = set(vervolg), []
    for i, regel in enumerate(regels):
        vorige = regels[i - 1] if i else None
        if vorige is None or is_leeg(vorige):
            uit.append(HEEL)
        elif i in vervolg:
            uit.append(MIDDEN_IN)
        elif is_kopje(vorige):
            uit.append(NA_KOPJE)
        elif is_kopje(regel):
            uit.append(HEEL)
        else:
            uit.append(INGESPRONGEN if regel[0].startswith(" ") else NIEUWE_REGEL)
    return uit


def paginas(leeg, plaats, knip=None):
    """De pagina's als [(van, tot)] over de regels (tot telt niet mee). leeg = per regel of ze leeg is: een lege regel
    staat nooit boven of onder aan een pagina. plaats = zoveel regels passen er. knip = per regel hoe erg een nieuwe
    pagina ervoor is (`knippen`); zonder: alleen na een lege regel zonder straf."""
    n, plaats = len(leeg), max(1, plaats)
    einde = n
    while einde and leeg[einde - 1]:
        einde -= 1
    if not einde:
        return [(0, n)]
    if knip is None:
        knip = [HEEL if i == 0 or leeg[i - 1] else MIDDEN_IN for i in range(n)]
    # vanaf deze regel: ((de straf, het aantal pagina's, de lege plaats), het einde van de pagina)
    beste = {einde: ((0, 0, 0), None)}

    def begin_van(i):
        while i < einde and leeg[i]:
            i += 1
        return i

    for van in range(einde - 1, -1, -1):
        if leeg[van]:
            continue
        keuzes = []
        for tot in range(van + 1, min(einde, van + plaats) + 1):
            if leeg[tot - 1]:
                continue
            volgende = begin_van(tot)
            straf, aantal, ruimte = beste[volgende][0]
            straf += knip[volgende] if volgende < einde else 0
            straf += DUN if tot - van <= 2 and plaats >= DUN_VANAF else 0
            keuzes.append(((straf, aantal + 1,
                            ruimte + (plaats - (tot - van)) ** 2), tot))
        beste[van] = min(keuzes, key=lambda k: (k[0], -k[1]))
    uit, van = [], begin_van(0)
    while van < einde:
        tot = beste[van][1]
        uit.append((van, tot))
        van = begin_van(tot)
    return uit


def stuk_van(regels, begin):
    """Het stuk dat met dit kopje begint: (van, tot), tot de volgende lege regel."""
    tot = begin + 1
    while tot < len(regels) and not is_leeg(regels[tot]):
        tot += 1
    return begin, tot


def pagina_van(paginas_, regel):
    """Het nummer van de pagina waar deze regel op staat (een lege regel ertussen: de pagina erna)."""
    return next((i for i, (_, tot) in enumerate(paginas_) if regel < tot), len(paginas_) - 1)
