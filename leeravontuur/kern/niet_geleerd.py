"""Nog niet geleerd in de klas: iets anders dan moeilijk (1.24.0, werk/afgewerkt/nog-niet-geleerd.md).

Elke klas volgt haar eigen volgorde, dus het programma vraagt het. Bewaard per kind als {onderwerp-id: dag} in de
instellingen (`niet_geleerd`, de vaste menu-ids van het leerplan): per onderwerp, want een klas ziet een domein vaak in
stukken. Een heel domein aanvinken = al zijn onderwerpen.

Wat nog niet geleerd is, vraagt het programma niet uit zichzelf: niet in Voor jou, Gemengd oefenen, de herhaalvragen, de
instaptoets of de uitdaging. Het menu blijft open. De bewaarde antwoorden en de herhaalbak veranderen niet: zegt het kind
dat het geleerd is, dan doet alles weer mee.

De kern kent het leerplan niet: wie dit aanroept, geeft de domeinen mee als [(domein-id, [onderwerp-ids])] en de onderwerpen
als [(onderwerp-id, bewaarde ids)].

Wanneer het weer meedoet: het kind opent het zelf, ouder/leraar past het aan, of het programma vraagt het na WACHT dagen
(te_vragen). En omgekeerd: een kind dat de eerste vragen van een nieuw onderwerp fout heeft, krijgt de vraag ook (vangnet).
"""

from datetime import date

from . import klok

VANGNET = 3     # zoveel eerste antwoorden, allemaal fout: dan vraagt het programma of het kind dit al leerde
WACHT = 28      # na zoveel dagen vraagt het programma of het intussen geleerd is …
TUSSEN = 7      # … maar niet vaker dan om de zoveel dagen, ook als er veel staat …
HOOGSTENS = 3   # … en met hoogstens zoveel regels (een heel domein is één regel)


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


def is_nieuw_en_fout(antwoorden):
    """Het vangnet. antwoorden = de nieuwste antwoorden van het kind op dit onderwerp (minstens VANGNET + 1 gevraagd): zijn
    het er precies zoveel en allemaal fout? Zo komt de vraag maar één keer."""
    return len(antwoorden) == VANGNET and not any(a["juist"] for a in antwoorden)


def _dagen(van, tot):
    """Hoeveel dagen tussen twee bewaarde dagen; een onleesbare dag is lang geleden."""
    try:
        return (date.fromisoformat(tot) - date.fromisoformat(van)).days
    except (TypeError, ValueError):
        return WACHT


def _datum(d):
    try:
        return klok.datum(d)
    except (TypeError, ValueError):
        return "?"


def te_vragen(niet, gevraagd, domeinen, dag=None):
    """Wat het programma nu zelf nog eens vraagt: [(id, [onderwerp-ids])], een heel domein als één regel (dan is id het
    domein). gevraagd = {onderwerp-id: dag van de laatste keer}. Wat het langst wacht, staat eerst."""
    dag = dag or klok.dag()
    if any(_dagen(d, dag) < TUSSEN for d in gevraagd.values()):
        return []
    regels = []
    for d, onderwerpen in domeinen:
        weg = [o for o in onderwerpen if o in niet]
        regels += [(d, weg)] if weg == onderwerpen and weg else [(o, [o]) for o in weg]

    def sinds(ids):
        return min(_dagen(max(niet[o], gevraagd.get(o, "")), dag) for o in ids)
    rijp = [x for x in regels if sinds(x[1]) >= WACHT]
    return sorted(rijp, key=lambda x: -sinds(x[1]))[:HOOGSTENS]


def na_vraag(niet, gevraagd, ids, dag=None):
    """De nieuwe waarde van Instellingen.niet_geleerd_gevraagd: deze onderwerpen zijn vandaag gevraagd. Wat geleerd is en
    langer geleden gevraagd werd, valt weg."""
    dag = dag or klok.dag()
    uit = {o: d for o, d in gevraagd.items() if o in niet or _dagen(d, dag) < TUSSEN}
    return {**uit, **{o: dag for o in ids}}


def rapport_regels(niet, naam, domeinen):
    """Het lijstje in het rapport van ouder/leraar: [(tekst, rol)]. domeinen = [(label, [(onderwerp-id, label)])]."""
    uit = []
    for label, onderwerpen in domeinen:
        rij = [(o, niet[i]) for i, o in onderwerpen if i in niet]
        if rij and len(rij) == len(onderwerpen):
            rij = [("alles", min(d for _, d in rij))]
        uit += [(f"  {label} › {o}" if o != "alles" else f"  {label}: alles", d) for o, d in rij]
    if not uit:
        return []
    breed = max(len(t) for t, _ in uit)
    return [(f"NOG NIET GELEERD IN DE KLAS (zegt {naam} of ouder/leraar)", "accent"),
            *((f"{t:<{breed}}   sinds {_datum(d)}", "") for t, d in uit),
            ("  Dit vraagt het programma niet uit zichzelf.", "dim"), ("", "")]
