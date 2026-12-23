"""Is een fout antwoord misschien alleen een spelfout? Voor een kind bij wie een spelfout niet telt (aanpassing.py).

Het programma beslist dat nooit zelf: "bijna juist" gaat naar de leraar. Waar spelling is wat de toets meet, geldt het niet."""

SPELLING = ("taal.spelling", "taal.werkwoordspelling", "frans.werkwoorden")      # hier is een letter net het antwoord
GETYPT = ("woord", "klokwoord", "tekst", "spelling", "frans")                   # soorten invoer waar het kind woorden typt
KORTST = 4                                                                      # letters: bij "le" en "la" is één letter een ander woord


def misschien(vraag, vaardigheid, antwoord):
    """antwoord = wat de afname bewaarde. Herkent het programma een denkfout, dan is het geen spelfout."""
    if vraag.invoer not in GETYPT or vaardigheid.startswith(SPELLING) or antwoord["goed"] or antwoord["diagnose"]:
        return False
    typte, juist = antwoord["gegeven"].casefold().strip(), vraag.verwacht.casefold().strip()
    if min(len(typte), len(juist)) < KORTST or any(c.isdigit() for c in typte + juist):
        return False
    return verschil(typte, juist) <= (1 if len(juist) <= 5 else 2)


def verschil(a, b):
    """Hoeveel letters je moet toevoegen, weglaten of veranderen; 2 letters omgewisseld is er ook één."""
    vorige2, vorige = [], list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        rij = [i]
        for j, y in enumerate(b, 1):
            rij.append(min(vorige[j] + 1, rij[-1] + 1, vorige[j - 1] + (x != y)))
            if i > 1 and j > 1 and x == b[j - 2] and a[i - 2] == y:
                rij[-1] = min(rij[-1], vorige2[j - 2] + 1)
        vorige2, vorige = vorige, rij
    return vorige[-1]
