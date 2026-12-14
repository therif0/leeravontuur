# Meer keuze voor de avatar

**Status:** afgewerkt (Fasen A–C: 0.73.0 en 0.74.0, PR #171 en #172; Fase D staat geparkeerd).

## Hervatten (na een compact: lees eerst dit)
- **Nu:** Fasen B+C samen bouwen in 0.74.0; Fase D blijft voorstel.
- **Wacht op de vader:** niets voor B+C; na deze versie beslissen of Fase D uitgewerkt wordt.
- **Bewijs:** gerichte avatartests en winkel-/schermtests, volledige suite, `git diff --check`, visuele terminalcontrole op 80×24.
- **Valkuilen:** bestaande avatar-ids en outfits behouden; nieuwe lagen zijn optioneel en geven oude configuraties een standaard; geen schemawijziging; patroon blijft 16×16.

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

- Fase A is samengevoegd in 0.73.0.
- Fasen B+C samen in 0.74.0: gezichtstekens, hals/kleding, handvoorwerpen, een aura-laag en de zeldzame
  sterrenbeeldschmink, aurora-aura en komeetkroon. De drie zeldzame items kosten respectievelijk 2.000, 3.000 en
  5.000 punten; dit zijn uiterlijkheden, geen spelvoordeel.
- Oude items blijven bestaan. Nieuwe lagen worden onafhankelijk gecombineerd, zodat bijvoorbeeld een bril,
  sproeten en sjaal samen kunnen.
- Geen aparte mondkeuze; de uitdrukkingen van het oefenmaatje blijven leidend.
- Fase D staat als geparkeerd idee in `docs/todo.md`: Achievements-unlocks (Achievement Mode staat nog op papier,
  met voortgang op basis van punten en vaardigheidspunten) en eigen avatar-/cosmetica voor scholen.

## Resultaat Fase A

Er zijn nu 4 vormen, 9 lichaamskleuren, 9 ogen, 7 oren, 8 kapsels, 11 hoofddeksels en 11 accessoires. De nieuwe
hoeden kosten 333, 555, 777, 444 en 1.111 punten. De ruimtehelm is ook in de echte terminal bekeken op 80×24;
het sparen voor 1.111 punten past en rekent juist.

- **Gebouwd:** krullen, vlechten, paardenstaart, lang haar, zijscheiding; lachende, vierkante en verschillende ogen;
  flap-, blad- en vleermuisoren; bloemenkrans, koptelefoon, tovenaarshoed, cowboyhoed en ruimtehelm.
- **Afwijkingen:** geen. Bestaande ids, outfits, lagen en opslag bleven ongewijzigd; er is geen migratie.
- **Bewijs:** 24 gerichte tests; volledige suite 1.438 geslaagd, 1 overgeslagen; `git diff --check`; terminaltest op
  80×24.

## Resultaat Fasen B+C (PR #172)

- **Gebouwd:** onafhankelijke lagen voor gezichtstekens, kleding, handvoorwerpen en aura; sterrenbeeldschmink
  (2.000), aurora-aura (3.000) en komeetkroon (5.000) als cosmetische spaardoelen.
- **Bewaard:** bestaande ids, avatarconfiguraties en outfits blijven geldig; een oude outfit trekt de later toegevoegde
  lagen weer uit. Geen databankmigratie.
- **Bewijs:** 33 gerichte avatar-/winkeltests; volledige suite 1.447 geslaagd, 1 overgeslagen; 5
  handleidingtests; JSON en `git diff --check`; echte terminalcontrole op 80×24 van de gecombineerde avatar,
  garderobe, versieringen en lange winkelnaam.
- **Afwijkingen:** de winkel bundelt accessoires, gezicht, kleding en handvoorwerpen onder **Versieringen** zodat het
  hoofdmenu onder de limiet van tien keuzes blijft. De kast toont de elf lagen compact, één per regel.
- **PR:** [#172](https://github.com/therif0/leeravontuur/pull/172).

## Fasen

- **A (0.73.0):** extra kapsels, ogen, oren en hoofddeksels; bestaande ids en gedrag behouden. Gebouwd.
- **B+C (0.74.0, samen):** sproeten, blozende wangen, stersticker, pleister, kattenstrepen, schminkstreep en
  sterrenbeeldschmink; sjaal, vlinderdas, hoodieboord, korte cape; boekje, bloem, kompas; aurora-aura en
  komeetkroon. Losse lagen laten items combineren met de oude accessoires. De zeldzame reeks kost 2.000, 3.000 en
  5.000 punten. Gebouwd in [PR #172](https://github.com/therif0/leeravontuur/pull/172).
- **D (geparkeerd in `docs/todo.md`):** Achievements-unlocks op basis van punten en vaardigheidspunten zodra
  Achievement Mode gebouwd en afgesproken is; daarnaast maatwerkavatar(s) voor scholen.

Per fase: gerichte tests en visuele controle van de avatar in de kast, de winkel en als klein oefenmaatje.
