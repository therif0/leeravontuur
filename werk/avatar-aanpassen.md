# Meer keuze voor de avatar

**Status:** idee; voorstel voor de vader. Niet bouwen voor "actie".

## Wat er nu is

De avatar is een raster van 16×16 pixels. De onderdelen en winkelprijzen staan in JSON; de kern tekent vaste lagen
in een vaste volgorde. Er zijn 4 vormen, 9 lichaamskleuren, 6 ogen, 4 oren, 3 kapsels, 6 hoofddeksels en 11
accessoires. Alle accessoires delen één plek. De duurste keuze is de kroon (300 punten).

Het oefenmaatje gebruikt dezelfde avatar en wisselt van uitdrukking bij antwoorden. De prijsuitbreiding kan dus
dezelfde punten en winkel gebruiken. De gerichte tests voor avatar en winkel zijn groen (22 tests).

## Voorstel

Maak van de avatar iets dat kinderen echt naar hun smaak kunnen samenstellen, maar behoud de huidige 16×16-stijl,
de bestaande bewaarde ids en de huidige puntenregels.

1. **Eerst nieuwe keuzes in bestaande lagen:** extra kapsels, ogen, oren en hoofddeksels. Zo komen er meteen meer
   looks zonder de bestaande items te vervangen.
2. **Dan aparte, combineerbare versieringen:** gezichtstekens, hals/kleding en handvoorwerpen krijgen elk een eigen
   plek. Een bril, sproeten en een sjaal kunnen dan tegelijk gedragen worden. Een achtergrond of aura kan later als
   die ook netjes zichtbaar blijft in de kleine weergave.
3. **Een herkenbare zeldzame reeks:** enkele opvallende uiterlijke items om lang voor te sparen. Geen betaalde
   voordelen: alles blijft uiterlijk.

### Concrete kandidaten (voorstel, niet vastgelegd)

De patronen worden pixel-art in de bestaande 16×16-stijl; namen en prijzen hieronder zijn voorbeelden om op te
beslissen, geen toezegging dat elk item gebouwd wordt.

| Nieuwe plek | Concrete keuzes | Voorbeeldprijzen |
|---|---|---:|
| Kapsel | Krullen, vlechten, paardenstaart, lang haar, zijscheiding | 200–350 |
| Ogen | Lachende spleetoogjes, vierkante pixelogen, twee verschillende ogen | 120–250 |
| Gezichtstekens (nieuw) | Sproeten, blozende wangen, stersticker, pleister, kattenstrepen, schminkstreep | 77–250 |
| Hoofddeksel | Bloemenkrans, koptelefoon, tovenaarshoed, cowboyhoed, ruimtehelm | 333–1.111 |
| Hals/kleding (nieuw) | Sjaal, vlinderdas, hoodieboord, korte cape | 150–900 |
| Handvoorwerp (nieuw) | Boekje, bloem, kompas | 77–444 |
| Zeldzame reeks | Sterrenbeeldschmink, aurora-aura, komeetkroon | 2.000 / 3.000 / 5.000 |

De drie nieuwe plekken laten combinaties toe zonder dat de huidige bril, rekenbril, stropdas of andere bewaarde
items verdwijnen. Een aparte mondkeuze kan later worden bekeken: de mond moet nog altijd kunnen veranderen wanneer
het oefenmaatje reageert (blij, oeps, denken).

De tweede stap vraagt nieuwe lagen en ankers in de renderer; alleen JSON toevoegen volstaat daar niet. De pixelruimte
is klein, dus elke combinatie moet nagekeken worden op overlap en leesbaarheid. De huidige test bewaakt rastergrootte
en gezichtsankers, maar niet hoe mooi alle nieuwe lagen samen ogen.

## Prijzen om te bespreken

De huidige basis is 10 punten voor een nieuw juist antwoord op het eigen niveau, met extra punten voor reeksen en
bonussen. Als grove richtlijn is 300 punten ongeveer 30 juiste antwoorden vóór bonussen; zeldzame items mogen dus
een echte spaaropdracht zijn.

| Soort | Voorstel | Richtwaarde |
|---|---:|---|
| Gewoon | 30–150 | meteen bereikbaar |
| Bijzonder | 150–500 | enkele oefenreeksen |
| Zeldzaam | 700–1.500 | merkbaar sparen |
| Legendarisch | 2.000–5.000 | lange spaardoel-items, alleen een paar |

Voor grappige, bewust onregelmatige prijzen kunnen een paar speciale items **77, 333, 777 of 1.111** kosten. Dat
maakt de winkelrekensom wat minder voorspelbaar. Niet elk item hoeft zo'n prijs te hebben. De bestaande korting toont
alleen percentages die een geheel aantal punten opleveren; dat gedrag blijft behouden.

## Open keuzes van de vader

1. Welke concrete kandidaten mogen blijven, en welke moeten weg of vervangen worden?
   **Aanbeveling:** start met alle rijen hierboven; de vader kiest de definitieve namen en voorbeelden.
2. Mondkeuze in deze uitbreiding? **Aanbeveling:** nog niet; eerst oog/haar/gezichtstekens, zodat reacties van het
   maatje hetzelfde blijven.
3. Hoe ver mag de spaartop gaan? **Aanbeveling:** drie items tot 5.000; hou gewone items onder 500.
4. Onregelmatige prijzen? **Aanbeveling:** ja: 77 voor een bloem of sproeten, 333 voor de bloemenkrans,
   777 voor de tovenaarshoed en 1.111 voor de ruimtehelm.

## Mogelijke fasen (na akkoord)

- **A:** extra kapsels, ogen, oren en hoofddeksels; bestaande ids en gedrag behouden.
- **B:** aparte gezicht-, hals/kleding- en handvoorwerplagen, volgorde/ankers en combinatietests; oude accessoires
  blijven bruikbaar.
- **C:** de drie zeldzame items, met een controle of de spaartijd bij de werkelijke puntenverdeling redelijk voelt.

Per fase: gerichte tests en visuele controle van de avatar in de kast, de winkel en als klein oefenmaatje.
