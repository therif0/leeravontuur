# Avontuur: tegenvoorstel, een eiland met een dagboek

**Status:** tegenvoorstel bij [avontuur.md](avontuur.md) (24/12/2026), in overleg. Vraag 1 is gekozen, vraag 2 tot 5 staan open. Er wordt nog
niets gebouwd.

## Waarom
- Het testkind sprak zelf over een **eiland**. Dat idee was er nog niet toen [avontuur.md](avontuur.md) geschreven werd.
- Het dagboek blijft, maar het krijgt een plaats: op het eiland ga je op ontdekking, in het dagboek staat wat je vond.
- [avontuur.md](avontuur.md) zegt dat beloningen nog geen avontuur zijn, maar noemt het weetje daarna zelf de beloning (vraag 5). Een weetje over een
  octopus omdat je *Breuken herkennen* kan, is een sticker met tekst. Je gaat nergens naartoe en je kiest niets.

## Gekozen
- **Een bladzijde per oefendag**, niet per beheerst onderwerp (de ontwikkelaar, 24/12). Dit vervangt de tabel *Onbekend, Een spoor, Ontdekt* in
  [avontuur.md](avontuur.md).

## Wat blijft uit avontuur.md
- **Het avontuur begint waar de oefening stopt.** Tijdens een vraag is er niets van te zien.
- Niets loopt af, niets gaat verloren, en er is geen geluk mee gemoeid.
- Een vondst geeft geen punten, elk weetje heeft een bron, en ouder/leraar kan het uitzetten.
- De letter **D** in het hoofdmenu, en bewaren zoals de badges (geen migratie).

## Wat verandert: een bladzijde per oefendag
In [avontuur.md](avontuur.md) komt een weetje vrij als een onderwerp *beheerst* is. Dat is nagerekend met de echte regel uit `kern/herhaling.py`
(minstens 10 vragen, 80 % juist), voor de 61 onderwerpen van Wiskunde, met 3 reeksen van 10 per dag en hoogstens 6 reeksen per onderwerp. De kinderen
zijn **verzonnen**; het toont dus een richting, geen voorspelling voor het testkind.

| Kind (juist bij de start) | Ontdekt in de eerste 5 dagen | Meteen in de eerste reeks | Alle onderwerpen gehad na | Ontdekt |
|---|---|---|---|---|
| sterk (92 %) | 13 à 14 | 57 van 61 | 23 dagen | 61 van 61 |
| gemiddeld (78 %) | 7 à 8 | 37 van 61 | 39 dagen | 60 van 61 |
| heeft het moeilijk (62 %) | 2 à 3 | 13 van 61 | 84 dagen | 42 van 61 |

- Een sterk kind slaat het spoor bijna altijd over en is er snel door. Een kind dat het moeilijk heeft, wacht het langst en krijgt het minst.
- De bladzijden worden ook gevuld uit oude antwoorden. Wie al veel kan, opent het dagboek en ziet meteen een hoop weetjes, zonder vraag of spoor.

**Daarom: elke dag dat het kind oefent, komt er één bladzijde bij, wat de score ook is.** Een dag niet oefenen kost niets: het eiland wacht.

## Zo ziet het eruit
1. De kaart begint bijna leeg. **Elke** reeks die af is, maakt een stukje van het eiland zichtbaar.
2. Na de **eerste** reeks van de dag vindt het kind een plaats: een paar regels verhaal en iets dat echt waar is en bij die plaats past.
3. Het kind kiest waar het de volgende keer naartoe gaat. De andere plaats blijft op de kaart staan. De keuze verandert dus de volgorde, en er gaat
   geen verhaal verloren.

```
╭─┤ Dagboek ├────────────────────────────────────────────────────────────────╮
│                                                                            │
│  ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~     DAG 4 · DE VUURTOREN                            │
│  ~ ~ ~   ^ ^   . ? ~ ~     Je klimt het pad op. Boven staat een            │
│  ~ ~   ^ ^ ^ ^ . . . ~     vuurtoren. De deur is open, en de lamp          │
│  ~   . . . ^   T T   ~     is nog warm. Maar er woont hier niemand.        │
│  ~ X . .     T T T ? ~                                                     │
│  ~ ~             T ~ ~     Echt waar: in Egypte stond 2.000 jaar           │
│  ~ ~ ~     ?     ~ ~ ~     geleden al een vuurtoren van wel 100 meter.     │
│  ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~                                                     │
│                            Volgende keer: 1. het strand  2. het bos        │
│                                                                            │
╰────────────────────────────────────────────────────────────────────────────╯
```
(Een voorbeeld. De bron van het weetje moet er nog bij.)

**Waarom het niet gaat vervelen:** elk eiland heeft één open vraag. *Wie stak die lamp aan?* Op de bladzijden staan aanwijzingen, en na 2 à 3 weken kan
het kind het zelf uitzoeken. Daarna komt er een andere plaats: een schip in het ijs, een piramide, een ruimtestation.

**Het eiland is geen menu.** Er komt geen hut voor Wiskunde en geen hut voor Taal. Een eiland als menu bestaat al in andere leerprogramma's, en het zou
het hoofdmenu dubbel maken. Hier is het een onbekende plaats die het kind zelf in kaart brengt.

## De weetjes
- Een weetje past bij de **plaats**, zoals de vuurtoren hierboven.
- Het mag nog niet in het programma staan. De twee voorbeelden in [avontuur.md](avontuur.md) staan er al: *De octopus: drie harten en acht armen* is de titel
  van een leestekst, en de haaientanden komen uit *Het internet ligt op de zeebodem*. Die tekst legt ook uit dat haaien niet de grote vijand van de
  kabels zijn.

## Vragen, met een aanbeveling
1. ✔ **Een bladzijde per oefendag, of per beheerst onderwerp?** Gekozen: per oefendag (24/12).
2. **Wanneer telt een dag?** Aanbeveling: zodra de eerste reeks af is, dus niet pas bij het dagdoel.
3. **Doet beheersen nog iets?** Aanbeveling: ja, in fase 2. Een heel domein onder de knie geeft een herkenningspunt op de kaart, zoals een brug.
4. **De eindproef en de rang?** Aanbeveling: nu niet. Een proef die je niet haalt, past niet in het avontuur, en een rang volgens beheerste onderwerpen
   geeft weer het meest aan wie al sterk is.
5. **Voor of na de demo?** In [koers.md](../docs/koers.md) staat Avontuur geparkeerd tot na de demo. Aanbeveling: eerst de proef op papier (fase 0), en
   daarna beslissen.

## Fasen
0. **Op papier, zonder code:** het testkind tekent het eiland. Wie woont er, wat ligt er verborgen? Een volwassene leest een week lang na de eerste reeks
   van de dag één bladzijde voor.
1. **Eén eiland:** 12 bladzijden, de kaart, de regel na een reeks, de keuze voor ouder/leraar. Dat is ongeveer 600 woorden en 12 weetjes met een bron.
   Ter vergelijking: fase 1 van [avontuur.md](avontuur.md) vraagt 61 vragen, 61 hints en 61 weetjes.
2. **Meer afwisseling:** vraagstukken die zich op het eiland afspelen (een wereld in `werelden.json` is alleen data), een leestekst als gevonden brief, het
   huisdier dat meegaat, een eigen zin in het dagboek die niemand nakijkt.
3. **Een tweede plaats**, als het testkind ernaar vraagt.

## Klaar als
- Een test bewaakt dat er tijdens een vraag niets van het eiland of het dagboek op het scherm staat.
- Een reeks met alleen fouten geeft dezelfde bladzijde als een reeks zonder fouten.
- Elke bladzijde past in 120×30 en ook met `--ascii`, en elk weetje heeft een bron.
- Het testkind maakt niet meer fouten en antwoordt niet sneller dan ervoor. Anders haast het zich naar het verhaal.
- Het testkind vraagt zelf hoe het verdergaat.
