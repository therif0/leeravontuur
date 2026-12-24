# Vraagstukkenbouwer: een eigen wereld

**Status:** idee, uitgewerkt op 24/12/2026. Bouwen na de mijlpaal van de examens, en pas na "actie".

## Waarom
De ontwikkelaar (24/12): *"Een Vraagstukken Builder? Een ouder kan het maken, en/of een leraar."* Een vraagstuk over de eigen scouts, bakkerij of
klasuitstap spreekt een kind meer aan. Het stond al als idee in [leerkracht-coach.md](../docs/leerkracht-coach.md) (6. Eigen inhoud).

## Wat er al is
- De verhaalmachine (`kern/wiskunde/vraagstukken.py`) combineert 22 **werelden** (`inhoud/vraagstukken/werelden.json`) met de rekenstructuren.
  Een wereld is alleen data: wie, welke dingen, en van hoeveel tot hoeveel.
- Stappen, tips, uitleg, klad, nakijken en afdrukken hangen aan de structuur, niet aan de wereld. Ze werken dus meteen voor een eigen wereld.
- Het menu Ouder/leraar › **Eigen inhoud** bestaat (nu: een Franse tekst).

## Het voorstel
Ouder/leraar › Eigen inhoud › **Mijn wereld**, in 4 stappen:
1. **Naam:** *de scouts*, *onze bakkerij*, *de klasuitstap naar Gent*.
2. **Wie:** 1 tot 6 namen of personen (*oma, juf Ann, de leiding*).
3. **Dingen:** 3 tot 8, elk met *de* of *het*, het meervoud, wat je ermee doet (kopen, verdelen, tellen) en **van … tot …**.
4. **Voorbeeld:** 5 vraagstukken. Klopt een zin niet, dan ga je terug naar dat ding.

```
Ding 2 van 8      pannenkoek
  de of het?      de pannenkoek             (voorstel, Enter = juist)
  meer dan 1      pannenkoeken              (voorstel, Enter = juist)
  wat doe je?     ✔ kopen    ✔ verdelen     tellen
  prijs           van € 2 tot € 4
  Zo klinkt het:  Oma koopt 6 pannenkoeken. Eén pannenkoek kost € 2,50.
```

## Regels
- **Eén verhaalmachine.** Een eigen wereld heeft precies de vorm van een ingebouwde. Er komt geen tweede soort vraagstuk.
- **De grenzen zijn verplicht**, zoals bij elk verhaaltje sinds 1.48.1.
- **Elke zin past.** De bouwer weigert een woord dat een zin te lang maakt, en zegt waarom.
- **Privacy:** een naam van een echt kind blijft op de computer. Ze komt niet in een opmerking (F12), het gebruikslog of een rapport voor anderen.
- **Een toets of blad met een eigen wereld** neemt die wereld mee in het toetsbestand. Een korte code kan dat niet; het programma zegt dat.
- Een wereld die al gebruikt werd, verandert niet meer: wie ze aanpast, maakt een nieuwe versie. Anders kloppen oude vragen niet meer.

## Vragen, met een aanbeveling
1. **Voor wie geldt een wereld?** Aanbeveling: aanvinken per kind, of voor alle kinderen.
2. **Hoe vaak komt ze?** Aanbeveling: ongeveer 1 op 3 vraagstukken. Alleen de eigen wereld gaat snel vervelen.
3. **Hoeveel werelden?** Aanbeveling: hoogstens 9, zodat het menu past.
4. **Delen met een andere ouder of leraar?** Aanbeveling: ja, met een bestand, in fase 2.
5. **Een eigen vraag met een eigen antwoord?** Aanbeveling: fase 3, vooral voor toetsen. Het programma kan daar geen denkfout herkennen.
6. **Een eigen leestekst met vragen?** Aanbeveling: later en apart. De maker moet dan elke vraag en elk fout antwoord zelf schrijven.

## Fasen
1. **Mijn wereld:** de kern (nakijken, bewaren, meenemen in de verhaalmachine), de 4 stappen, de keuze per kind.
2. **Delen:** een wereld als bestand, en ze reist mee met een toets.
3. **Eigen vragen** voor een toets of blad.

## Klaar als
- Elke combinatie van een proefwereld met elke structuur die ervoor open staat, is gemaakt en nagekeken: juiste zin, past in het vak, binnen de grenzen.
- Vreemde invoer (leeg, heel lang, tekens, een prijs van € 0) geeft altijd een duidelijke melding.
- Dezelfde vragen als vroeger voor een kind zonder eigen wereld.
