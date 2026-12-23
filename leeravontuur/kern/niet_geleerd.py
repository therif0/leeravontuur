"""Nog niet geleerd in de klas: iets anders dan moeilijk (1.24.0, werk/nog-niet-geleerd.md).

Elke klas volgt haar eigen volgorde, dus het programma vraagt het. Bewaard per kind als {onderwerp-id: dag} in de
instellingen (`niet_geleerd`, de vaste menu-ids van het leerplan): per onderwerp, want een klas ziet een domein vaak in
stukken. Een heel domein aanvinken = al zijn onderwerpen.

Wat nog niet geleerd is, vraagt het programma niet uit zichzelf: niet in Voor jou, Gemengd oefenen, de herhaalvragen, de
instaptoets of de uitdaging. Het menu blijft open. De bewaarde antwoorden en de herhaalbak veranderen niet: zegt het kind
dat het geleerd is, dan doet alles weer mee.

De kern kent het leerplan niet: wie dit aanroept, geeft de domeinen mee als [(domein-id, [onderwerp-ids])] en de onderwerpen
als [(onderwerp-id, bewaarde ids)].
"""

from . import klok


def zet(niet, erbij=(), weg=(), dag=None):
    """De nieuwe waarde van Instellingen.niet_geleerd. Wat er al stond, houdt zijn dag."""
    dag = dag or klok.dag()
    uit = {o: d for o, d in niet.items() if o not in set(weg)}
    for o in erbij:
        uit.setdefault(o, dag)
    return uit


def hele_domeinen(niet, domeinen):
    """De domeinen waarvan het kind nog geen enkel onderwerp leerde."""
    return [d for d, onderwerpen in domeinen if onderwerpen and all(o in niet for o in onderwerpen)]


def zet_domeinen(niet, gekozen, domeinen, dag=None):
    """Het kind vinkte hele domeinen aan. Alleen wat veranderde, telt: een domein waarvan maar een deel nog niet geleerd
    is, staat niet aangevinkt en blijft zoals het is."""
    eerst, erbij, weg = set(hele_domeinen(niet, domeinen)), [], []
    for d, onderwerpen in domeinen:
        if d in gekozen and d not in eerst:
            erbij += onderwerpen
        elif d not in gekozen and d in eerst:
            weg += onderwerpen
    return zet(niet, erbij, weg, dag)


def bewaarde_ids(niet, onderwerpen):
    """De bewaarde ids (vaardigheden) die het programma niet vraagt. Een id die ook bij een geleerd onderwerp hoort (de maten
    delen er één), blijft meedoen."""
    weg = {i for o, ids in onderwerpen if o in niet for i in ids}
    return weg - {i for o, ids in onderwerpen if o not in niet for i in ids}


def zonder(themas, weg):
    """De thema's [(…, bewaarde ids)] zonder die ids; een thema waar niets van overblijft, valt weg."""
    uit = []
    for *kop, ids in themas:
        if over := tuple(i for i in ids if i not in weg):
            uit.append((*kop, over))
    return uit
