# Meer keuze voor de avatar

**Status:** in aanbouw (Fase A gebouwd in 0.73.0; wacht op akkoord voor Fase B).

## Hervatten (na een compact: lees eerst dit)
- **Nu:** Fase A is gebouwd op branch `avatar-aanpassen-fase-a`; Fase B en C wachten.
- **Wacht op de vader:** de Fase A nakijken en beslissen of Fase B start.
- **Bewijs:** gerichte tests 24 geslaagd; `python3 -m unittest discover -s tests` 1.438 tests geslaagd (1 overgeslagen); tmux 80×24, inclusief ruimtehelm-spaarvraag.
- **Valkuilen:** bestaande avatar-ids en opgeslagen outfits behouden; patronen blijven 16×16, ankers en uitdrukkingen blijven werken; gewone prijzen geven afgeronde kortingsvragen.

## Wat er nu is

De avatar is een raster van 16×16 pixels. De onderdelen en winkelprijzen staan in JSON; de kern tekent vaste lagen
in een vaste volgorde. Bij de start waren er 4 vormen, 9 lichaamskleuren, 6 ogen, 4 oren, 3 kapsels, 6 hoofddeksels
en 11 accessoires. Alle accessoires delen één plek. De duurste keuze was de kroon (300 punten).

Het oefenmaatje gebruikt dezelfde avatar en wisselt van uitdrukking bij antwoorden. De nieuwe keuzes gebruiken
dezelfde punten en winkel.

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

## Gekozen na "Actie"

- Fase A: voer alle genoemde kapsel-, oog-, oor- en hoofddekselideeën in; geen bestaande items of ids vervangen.
- Prijzen in Fase A: gewone uitbreidingen 120–350; bloemenkrans 333, koptelefoon 555, tovenaarshoed 777,
  ruimtehelm 1.111 punten. Dit zijn cosmetische items; geen spelvoordeel.
- Geen aparte mondkeuze in deze fase: de uitdrukkingen van het oefenmaatje blijven leidend.
- Fase B (gezichtstekens, hals/kleding, handvoorwerpen) en C (spaardoelen 2.000–5.000) zijn niet in deze fase
  gebouwd.

## Resultaat Fase A

Er zijn nu 4 vormen, 9 lichaamskleuren, 9 ogen, 7 oren, 8 kapsels, 11 hoofddeksels en 11 accessoires. De nieuwe
hoeden kosten 333, 555, 777, 444 en 1.111 punten. De ruimtehelm is ook in de echte terminal bekeken op 80×24;
het sparen voor 1.111 punten past en rekent juist.

- **Gebouwd:** krullen, vlechten, paardenstaart, lang haar, zijscheiding; lachende, vierkante en verschillende ogen;
  flap-, blad- en vleermuisoren; bloemenkrans, koptelefoon, tovenaarshoed, cowboyhoed en ruimtehelm.
- **Afwijkingen:** geen. Bestaande ids, outfits, lagen en opslag bleven ongewijzigd; er is geen migratie.
- **Bewijs:** 24 gerichte tests; volledige suite 1.438 geslaagd, 1 overgeslagen; `git diff --check`; terminaltest op
  80×24.

## Mogelijke fasen (na akkoord)

- **A (0.73.0):** extra kapsels, ogen, oren en hoofddeksels; bestaande ids en gedrag behouden. Gebouwd.
- **B:** aparte gezicht-, hals/kleding- en handvoorwerplagen, volgorde/ankers en combinatietests; oude accessoires
  blijven bruikbaar.
- **C:** de drie zeldzame items, met een controle of de spaartijd bij de werkelijke puntenverdeling redelijk voelt.

Per fase: gerichte tests en visuele controle van de avatar in de kast, de winkel en als klein oefenmaatje.
