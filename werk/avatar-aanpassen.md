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

1. **Eerst veel meer keuzes in de bestaande lagen:** extra vormen, kleuren, ogen, oren, kapsels, hoofddeksels en
   accessoires. Denk aan krullen, vlechten, stekels, sproeten, wangetjes, maskers, linten, helmen en feesthoeden.
2. **Daarna aparte, combineerbare versieringen:** splits accessoires op in minstens gezicht (bril/markeringen),
   hals/kleding (sjaal, das, kraag) en extra voorwerpen. Zo kan een kind bijvoorbeeld een bril én een sjaal dragen.
   Voeg eventueel een achtergrond of aura toe als die ook netjes zichtbaar blijft in de kleine weergave.
3. **Een herkenbare zeldzame reeks:** enkele opvallende sets of speciale items om lang voor te sparen; gewone
   personalisatie blijft betaalbaar. Geen betaalde voordelen: alles is uiterlijk.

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
| Bijzonder | 200–500 | enkele oefenreeksen |
| Zeldzaam | 700–1.500 | merkbaar sparen |
| Legendarisch | 2.000–5.000 | lange spaardoel-items, alleen een paar |

Voor grappige, bewust onregelmatige prijzen kunnen een paar speciale items **77, 333, 777 of 1.111** kosten. Dat
maakt de winkelrekensom wat minder voorspelbaar. Niet elk item hoeft zo'n prijs te hebben. De bestaande korting toont
alleen percentages die een geheel aantal punten opleveren; dat gedrag blijft behouden.

## Open keuzes van de vader

1. Is het doel vooral **veel extra keuzes in de huidige lagen**, of mogen we ook aparte combineerbare lagen bouwen?
   **Aanbeveling:** beide, na elkaar; eerst veel keuze, dan de nieuwe lagen.
2. Welke nieuwe soorten passen bij het kind, en welke liever niet? **Aanbeveling:** eerst haar/kop, gezicht,
   hals/kleding en enkele grappige voorwerpen; geen achtergrond tot het pixelbeeld getest is.
3. Hoe ver mag de spaartop gaan? **Aanbeveling:** een paar items tot 5.000; hou gewone items onder 500.
4. Onregelmatige prijzen? **Aanbeveling:** ja, maar slechts voor enkele grap-/verrassingsitems.

## Mogelijke fasen (na akkoord)

- **A:** veel nieuwe items in bestaande lagen, met prijzen; bestaande ids en gedrag behouden.
- **B:** aparte accessoirelagen, volgorde/ankers en tests voor combinaties; oude accessoires blijven bruikbaar.
- **C:** enkele zeldzame spaardoel-items en prijsafstemming op basis van de werkelijke puntenverdeling.

Per fase: gerichte tests en visuele controle van de avatar in de kast, de winkel en als klein oefenmaatje.
