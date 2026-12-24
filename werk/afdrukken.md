# Afdrukken: reeksen, gemengde reeksen en toetsen op A4

**Status:** in aanbouw. Fase 1 (het blad) gebouwd in 1.40.0; meer schrijfruimte in 1.40.1. Fase 2a (klok, getallenlijn, breuken) in 1.41.0, 2b (roosters en kaarten) in 1.42.0, 2c (de andere tekeningen) in 1.43.0. Fase 3 (*Verfijnen*) in 1.44.0. Fase 4: het logo in 1.45.0, de toets en de verbetersleutel in 1.46.0. Fase 5 (de noodmap) in 1.47.0. Fase 6 is geparkeerd.

## Hervatten (na een compact: lees eerst dit)
- **Nu:** fase 1 tot 5 zijn gebouwd; het laatst de noodmap (1.47.0). Helemaal op papier: 123 onderwerpen; alleen op het scherm: 9. **Gestopt.**
- **Wacht op de ontwikkelaar:** bladen afdrukken en de noodmap testen (docs/testlijst.md), en fase 6: kan er een koppeling met de software van de school?
- **Bewijs:** `tests/test_afdrukken.py`: elk onderwerp × leerjaar × niveau geeft een blad en komt met de code precies terug. Bladen als pdf bekeken.
- **Valkuilen:** een nieuwe soort invoer beslis je in `kern/bladvorm.py`. Een andere volgorde of een extra trekking in `kern/blad.py` maakt oude codes
  onbruikbaar (het programma merkt dat en zegt het).

## Waarom
De ontwikkelaar (24/12): als de computers op school uitvallen, moet een klas verder kunnen. Ook los daarvan is afdrukken de meest gevraagde functie: een reeks,
een gemengde reeks of een toets op A4, met een antwoordblad naar keuze.

**Let op:** als de computers uitvallen, kan je ook niet meer afdrukken. Het echte noodplan is dus een map die op voorhand klaarligt (de noodmap, fase 5).

## De balans
Sommenmaker en Klokrekenen maken bladen om één ding te drillen, met veel schakelaars. Leeravontuur is veel breder: Wiskunde, Taal en Frans, gemengd, met
uitwerking. Daarom:

1. **Breed is de gewone weg.** Afdrukken werkt zoals oefenen: kies een onderwerp of *gemengd*, het leerjaar en hoe moeilijk. Zonder verdere keuze is het blad
   al goed.
2. **Drillen is een extra**, met de naam *Verfijnen*, en alleen waar het zin heeft. **Hoogstens 3 keuzes per onderwerp.** Een onderwerp zonder zinvolle keuze
   toont niets.
3. **Een keuze hoort bij het onderwerp, niet bij het papier.** Ze staat in de kern, naast de leerlijn. Zo kan dezelfde keuze later ook op het scherm.

De keuzes per vak staan onder *Fase 3: het plan*.

**Niet overgenomen:** getal 1 en 2 van en tot, uitkomst alleen vijftallen of tientallen, 6 kleuren, en veel soorten wijzerplaten.

## Het blad
- A4, zwart-wit (kopieert goed). Bovenaan een plaats voor het logo, naam, voornaam, datum, klas en de code (1.44.0), een lijn om te rekenen, de opdracht één keer boven een groep gelijke vragen.
- **Gewoon blad:** 1 bladzijde, ongeveer 12 tot 20 vragen. **Drilblad:** tot 100 korte sommen in kolommen.
- **Keuzes voor elk blad:** hoeveel vragen, groot lettertype, een voorbeeld bovenaan (de leerstof, met andere getallen).
- **Antwoordblad:** geen, alleen de antwoorden, of met alle stappen. Altijd op een aparte bladzijde.
- **De code** (bovenaan) maakt precies hetzelfde blad opnieuw. De toetsen doen dat al met een startgetal en een recept (`kern/toetsen/recept.py`).
- **Echt getekend, niet met terminaltekens:** klok, getallenlijn, breukbalk en rasters als tekening. Het model in de kern (`kern/modellen.py`) weet al wat
  erop staat; alleen het tekenen is nieuw, één keer per soort (ongeveer 20). Een proefblad met klokken, getallenlijnen en een breukbalk is gemaakt en werkt.
- **Hoe:** het programma maakt een HTML-bestand en opent het in de browser. Afdrukken of bewaren als pdf doet de browser. Geen internet, geen extra software.
- **Plaats in de code:** een nieuwe laag `papier/` naast `terminal/` en `venster/`. Ze kent alleen de kern.

## Wie mag wat? (zie ook [ouder-en-leraar.md](ouder-en-leraar.md))
| | Ouder | Leraar |
|---|---|---|
| Reeks of gemengde reeks, met antwoordblad | ja | ja |
| Een blad volgens wat dit kind moeilijk vindt | ja | ja |
| Een toets, met variant B | nee | ja |
| De noodmap voor een klas | ja, voorlopig | ja |

## Gekozen (de ontwikkelaar, 24/12)
1. Breed is de gewone weg; *Verfijnen* is een extra met hoogstens 3 keuzes per onderwerp.
2. Een kind drukt niet zelf af: alleen achter het wachtwoord, door het antwoordblad.
3. Het antwoordblad staat standaard op *alle stappen*.
4. Een blad mag vrij gekopieerd worden, met *Leeravontuur · Solve It Now* onderaan elke bladzijde.
5. Een ouder drukt voorlopig geen toets af.

## Fasen (elke fase pas na "actie")
Breed komt eerst: daarin verschilt Leeravontuur van de andere sites.
1. ✔ **Het blad** (1.40.0): een reeks en een gemengde reeks met vragen in tekst en cijfers, het antwoordblad en de code. Kan een onderwerp nog niet op papier, dan zegt
   het menu dat.
2. **De tekeningen**, in 3 stappen:
   - ✔ **2a** (1.41.0): klok, getallenlijn, breukbalken, snijbalken, en een rooster om te kleuren (figuur 4, breuk × breuk).
   - ✔ **2b** (1.42.0): honderdveld, cm²-rooster (omtrek en oppervlakte), schatkaart, spiegelen.
   - ✔ **2c** (1.43.0): hoeken, figuren, grafieken, kans, logica, meetschalen, schatten (stippen).
3. ✔ **Verfijnen** (1.44.0): zie *Fase 3*. Ook de kop, de lijst met gemaakte bladen en de code kopiëren.
4. ✔ **Toetsen en examens**, met variant B: zie *Fase 4: het plan*. Het logo in 1.45.0, de rest in 1.46.0.
   - **Een hoofding met plaats voor de school** (de ontwikkelaar, 24/12): links een vak voor het logo, daarnaast de naam van de school, en de gegevens van het
     kind: naam, klas, klasnummer en datum. Rechts een vak voor de punten (*… / 50*), onderaan een lijn voor de handtekening van een ouder.
   - De leraar stelt het logo (png of jpg) en de naam van de school één keer in. Het logo gaat mee in het bestand, dus geen internet nodig. Is er niets ingesteld, dan
     blijft er een leeg vak: voor een stempel of een sticker, of om zelf in te vullen.
   - De gegevens van het kind blijven lijnen om met de hand in te vullen. Later te kiezen: per kind al ingevuld.
5. ✔ **De noodmap** (1.47.0): per klas een map met bladen voor een week en de antwoordbladen, op papier of op een USB-stick. Zie *Fase 5: het plan*.
6. **Resultaten invoeren:** geparkeerd (de ontwikkelaar, 24/12). Een school houdt haar punten in eigen software bij; hij bekijkt eerst of een koppeling kan.

## Het logo
De plaats staat er sinds 1.44.0 op elk blad: 40 × 20 mm, links bovenaan. Zonder logo blijft ze leeg, voor een stempel of een sticker. De eisen aan een logo:
- **png of jpg.** Geen svg: daar kan een script in zitten.
- **Minstens 480 beeldpunten breed of 240 hoog** (300 per duim, anders ziet het er op papier korrelig uit; "of", want een vierkant logo vult het vak enkel in de hoogte) en hoogstens 1 MB, want het gaat mee in elk blad.
- **Een lichte of doorzichtige achtergrond**, en leesbaar in zwart-wit. Dat is raad: het programma kijkt het niet na.
- De verhouding blijft: het logo wordt nooit uitgerekt, het past in zijn vak.

**Gekozen (de ontwikkelaar, 24/12):** het logo komt samen met fase 4. Je kiest het niet in het programma: je zet het in een vaste map, en het programma gebruikt het van daar.

## Fase 4: het plan ("actie" op 24/12)
**Dezelfde toets.** Een gepubliceerde toets heeft al haar vragen, haar punten, haar uitwerking en een variant B. Op papier komt precies die toets, met hetzelfde ID. Er
komt dus geen tweede toetsenmaker: `papier/` krijgt de vragen van `kern/toetsen/` in plaats van die van `kern/blad.py`.

### Wat de leraar doet
*Leeravontuur Toetsen* › Voor de leraar › Mijn toetsen › een toets › **Afdrukken**. Dan kiest hij: gewone of grote letters, en welk deel hij afdrukt: *de toets*, *de
verbetersleutel*, of *allebei*. Standaard *de toets*: zo ligt de sleutel nooit per ongeluk in de klas.

### De toets op papier ✔ (1.46.0)
- **De kop** van elk blad (logo, naam, voornaam, datum, klas), met rechts een vak voor de punten: *… / 50*. Eronder de titel, het leerjaar, de tijd en het ID.
- **Punten bij elke vraag:** in de rechterkant *… / 2*, zodat de leraar ze meteen kan invullen.
- **Een examen in 2 delen:** elk deel begint op een nieuwe bladzijde, met zijn eigen punten.
- **Bladzijde 2 van 4** onderaan, want bladen raken los. Dat lukt niet in elke browser, dus staan de titel en het ID onderaan elke bladzijde.
- **Onderaan het laatste blad:** een lijn voor de handtekening van een ouder.
- **Geen voorbeeld, geen tips.** De volgorde is voor iedereen dezelfde (de vaste nummers), want de leraar verbetert met 1 sleutel. Wie naast elkaar zit, krijgt variant B.
- **Variant B** is al een eigen toets. Hij krijgt een duidelijke *B* naast de titel.

### De verbetersleutel ✔ (1.46.0)
Per vraag het antwoord, de punten en de stappen. Bovenaan de titel, het ID en *Alleen voor de leraar*.

### Het logo ✔ (1.45.0)
- **De map:** `Documenten/Leeravontuur/Logo`, naast de map *Afdrukken*. Er staat 1 afbeelding in. De naam maakt niet uit, want Windows verbergt `.png`: *logo.png.png* is snel gebeurd. Het programma maakt de map zelf, met een `lees mij.txt`
  waarin de eisen staan.
- **Gebruiken:** staat er een goed logo, dan komt het op elk blad en elke toets. Een nieuw logo = het bestand vervangen. Staat er niets, dan blijft het vak leeg.
- **Voldoet het bestand niet?** Het blad wordt toch gemaakt, met een leeg vak. Het scherm zegt welke eis, bv. *Je logo is 200 × 90 beeldpunten. Het moet minstens 480 breed of 240 hoog zijn.*
- *Afdrukken* toont 1 regel uitleg met de map. Er komt geen keuze bij in het menu, en er wordt niets in de databank bewaard.
- **Meer computers:** zet het bestand op elke computer in die map.

### In de code
- `kern/toetsen/papier.py`: van een toets naar groepen vragen (`BV.vorm`), met de punten. Zo blijft de kern zonder HTML.
- `kern/logo.py`: zoekt het bestand in de map, leest de soort en de maten uit het bestand zelf (niet uit de naam) en geeft het logo of de eis die niet klopt.
- `papier/pagina.py`: de kop met punten, de punten per vraag en de sleutel. De rest is wat er al is.
- De tests: elke vraag van een toets staat 1 keer op papier; op de toets staat geen enkel antwoord; de som van de punten klopt; elke eis van het logo wordt geweigerd.

### Gekozen (de ontwikkelaar, 24/12: alle aanbevelingen)
1. Het menu van een toets zit vol: 10 keuzes. *Aanbeveling: "Variant B" en "Kopie maken" samen onder "Nieuwe toets hiervan" (allebei beginnen ze een nieuwe toets). Dan is
   er plaats voor "Afdrukken".*
2. Een vraag die niet op papier kan, bv. van *Snel gemengd*? *Aanbeveling: het programma zegt welke vragen het zijn, en drukt pas af als de leraar ze vervangt. Nooit
   stil een vraag weglaten: dan klopt het totaal niet.*
3. De punten en de handtekening: altijd erop, of te kiezen? *Aanbeveling: altijd bij een toets en een examen; bij een overhoring geen handtekening.*
4. De volgorde van de vragen: per onderwerp samen (minder papier, minder opdrachten te lezen), of zoals op het scherm door elkaar? *Aanbeveling: in de volgorde van de toets,
   dus met dezelfde nummers als op het scherm. Zo kan een klas half op papier en half op de computer werken.*
5. Punten van papier invoeren in het rapport? *Aanbeveling: niet nu, dat is fase 6.*

**Omvang:** 2 versies. Eerst het logo (1.45.0), dan de toets en de sleutel (1.46.0).

## Fase 5: het plan ("actie" op 24/12) ✔ (1.47.0)
**Waarvoor:** de computers of het internet vallen uit, en de klas moet verder. Dan kan je ook niets meer maken. De noodmap ligt dus op voorhand klaar: bladen voor 5 dagen, met de
antwoorden. Ze zegt niets over één kind; ze is voor een hele klas van hetzelfde leerjaar.

### Wat de leraar doet
*Ouder/leraar* › *Afdrukken* › **De noodmap**. Daar staan 4 keuzes, en alles staat al goed:

| Keuze | Standaard |
|---|---|
| Leerjaar | dat van het eerste kind, zoals bij een blad |
| Leerstof | alles van dat leerjaar; je vinkt uit wat de klas nog niet leerde |
| Hoe moeilijk | gewoon |
| Letters | gewoon |

Enter maakt de map. Dat duurt enkele seconden (15 gemengde bladen: ongeveer 1,5 seconde, gemeten op 24/12).

### Wat er in de map zit
`Documenten/Leeravontuur/Noodmap/5de leerjaar/`, met 3 bestanden:
- **`1 bladen.html`**: *Dag 1* tot *Dag 5*. Per dag 1 blad Wiskunde en 1 blad Taal, en op dag 2 en 4 ook 1 blad Frans. Dat zijn 12 bladen. *Dag 1* en niet *Maandag*,
  want een panne begint op elke dag.
- **`2 antwoorden.html`**: van elk blad de antwoorden met alle stappen, met *Alleen voor de leraar*. Apart, zodat je de bladen kan kopiëren zonder de antwoorden.
- **`lees mij.txt`**: druk ze nu af, niet pas bij een panne; 1 keer afdrukken en dan kopiëren; op een USB-stick opent elke computer met een browser ze, ook zonder Leeravontuur.

Vooraan in de antwoorden staat een **overzicht**: per dag de bladen, hun onderwerpen en hun code, en de datum waarop de map gemaakt is.

### Goed om te weten
- **Geen vraag 2 keer** in dezelfde map, en van een domein komt elke dag iets anders aan bod, zodat 5 dagen niet hetzelfde zijn.
- **Alles is een gewoon blad**: zelfde kop, zelfde logo, zelfde code. Raakt er 1 kwijt, dan maakt *Een blad opnieuw* het nog eens.
- **Opnieuw maken** vervangt de map, na een vraag. De keuzes (ook wat uitgevinkt is) blijven bewaard per leerjaar. Het scherm toont wanneer de map gemaakt is. Het programma
  herinnert er nooit aan.
- Staat er een map op een plaats die er niet meer is, dan verandert er niets en zegt het scherm dat.

### In de code
- `kern/noodmap.py`: van leerjaar en leerstof naar 5 dagen met `blad.Keuze`s (`blad.maak` doet de rest). Zonder HTML.
- `papier/pagina.py`: veel bladen in 1 bestand (`_document` kan dat al), en het overzicht.
- `terminal/schermen/noodmap.py`: het scherm, met het aanvinken dat er al is.
- Geen migratie: de keuzes komen onder 1 nieuwe sleutel per leerjaar in `algemeen`.
- De tests: 5 dagen per leerjaar; geen vraag 2 keer; niets van wat uitgevinkt is; geen antwoord in `1 bladen.html`; elke code geeft hetzelfde blad terug.

### Anders dan het plan
- Op dag 3 is het blad Taal een leestekst: op een gemengd blad komen die nooit, dus anders las de klas 5 dagen niets.
- Een blad neemt 3 domeinen (meer past niet in een code). Zo komt elk domein aan bod voor er een terugkomt. Taal heeft er 6: die komen op 5 dagen 2 keer.
- *Geen vraag 2 keer* geldt niet als er bijna niets aangevinkt is: dan zijn er te weinig verschillende vragen.
- De bladen staan niet in de lijst bij *Een blad opnieuw* (12 regels per map zou die lijst vullen); hun codes staan in het overzicht en werken daar wel.

### Gekozen (de ontwikkelaar, 24/12: alle aanbevelingen)
1. **De leerstof.** In oktober heeft een klas nog niet alles geleerd. *Aanbeveling: aanvinken per domein (Breuken, Cijferen …), alles staat aan. Per onderwerp zou een te lange lijst zijn.*
2. **Hoeveel per dag?** *Aanbeveling: 2 bladen, en 3 op de dagen met Frans. Dat is ongeveer een uur werk. Geen keuze: wie meer wil, maakt losse bladen bij.*
3. **Frans in het 3de en 4de leerjaar?** *Aanbeveling: standaard alleen in het 5de en 6de. In het 3de en 4de staat het uit, en kan je het aanvinken.*
4. **Ook voor ouders?** In de tabel hierboven staat *nee*, maar ouder en leraar delen nu 1 wachtwoord en 1 menu. *Aanbeveling: gewoon in Afdrukken zetten. Er zit niets in dat een ouder niet mag zien.
   Splitsen we ouder en leraar later, dan verhuist ze.*
5. **Een toets in de noodmap?** *Aanbeveling: nee. Een toets druk je apart af (fase 4), en ze hoort niet in een map die in de klas ligt.*

**Omvang:** 1 versie (1.47.0).

## Fase 3: gebouwd (24/12, 1.44.0)
**Anders dan het plan:** *hele uren, ook halve uren, ook kwartieren* in plaats van *enkel halve uren*. Bij getallen met veel cijfers staan de korte sommen in 2 of 3 kolommen in
plaats van 4. Het antwoordblad van korte sommen toont nooit stappen. Op vraag van de ontwikkelaar erbij: de kop, de code bovenaan, de code kopiëren en de lijst.

**Dezelfde motor.** Een blad vraagt zijn vragen aan dezelfde onderwerpen als het scherm: dezelfde leerlijn, dezelfde niveaus, dezelfde stappen. *Verfijnen* is alleen een
zeef: het programma maakt vragen zoals altijd, en houdt over wat past. Elke vraag weet zelf al over welke tafel, welk uur of welk soort getal ze gaat. Er komt dus
geen tweede vragenmaker, en geen enkele leerlijn verandert.

### Wiskunde (7 onderwerpen)
| Onderwerp | Keuze 1 | Keuze 2 | Keuze 3 |
|---|---|---|---|
| Tafels | welke tafels (een of meer) | maal, delen, allebei | |
| Optellen en aftrekken | plus, min, allebei | tot 100, tot 1000, alles | zonder brug, met brug, allebei |
| De klok | uren, halve uren, kwartieren, 5 minuten, elke minuut | aflezen, wijzers tekenen, in woorden, alles | |
| Cijferen: optellen, aftrekken, vermenigvuldigen | zonder komma, met komma, allebei | | |
| Cijferen: staartdeling | zonder rest, met rest, met komma, alles | | |

### Taal (1 onderwerp)
| Onderwerp | Keuze 1 |
|---|---|
| Teksten lezen | welke tekst (met de titel): zo leest een hele klas dezelfde |

Spelling en werkwoordspelling hebben geen keuze nodig: elk onderwerp is daar al 1 regel.

### Frans (9 onderwerpen)
| Onderwerp | Keuze 1 |
|---|---|
| Woordenschat (elke woordenlijst) | naar het Nederlands, naar het Frans, allebei |

### Wat geen keuze krijgt
Al de rest: het onderwerp, het leerjaar en hoe moeilijk volstaan. De maten ook: lengte, massa en inhoud zijn al aparte onderwerpen. Een gemengd blad heeft geen
*Verfijnen*.

### Hoe het eruitziet
Op het scherm *Afdrukken* komt 1 regel bij: *Verfijnen: alles*. Ze staat er alleen als het onderwerp keuzes heeft. Doe je niets, dan is het blad zoals nu.
Bestaat een keuze niet in het gekozen leerjaar (kommagetallen in het 3de), dan staat ze er niet. Zijn er te weinig vragen, dan zegt het programma hoeveel er wel zijn.

### In de code
- `kern/verfijnen.py`: per onderwerp de keuzes, elk met een naam en een test op een gemaakte vraag. Meer niet.
- `kern/blad.py` zeeft daarmee. De code krijgt alleen letters bij als er verfijnd is: de codes van nu blijven werken.
- De tests: elke keuze geeft enkel vragen die passen, in elk leerjaar waar ze te zien is, en het blad komt met de code precies terug.

### Gekozen (de ontwikkelaar, 24/12: alle aanbevelingen)
1. Zijn dit de juiste 17 onderwerpen en keuzes? *Aanbeveling: ja. Meer pas als een ouder of leraar erom vraagt.*
2. Een drilblad met 50 of 100 korte sommen, enkel bij *Tafels* en *Optellen en aftrekken*? *Aanbeveling: ja, 50 en 100, in 4 kolommen.*
3. Kies je een tafel, dan enkel kale sommen (dus geen verhaaltjes of woorden als *quotiënt*)? *Aanbeveling: ja.*
4. Dezelfde keuzes ook op het scherm, bij het oefenen? *Aanbeveling: nu niet. De zeef staat in de kern, dus het kan later zonder herwerk.*



## Fase 1: gebouwd (1.40.0)
**Wat kon er in 1.40.0 op papier?** Van de 132 onderwerpen:
- **106 helemaal.**
- **13 zonder de vragen met een tekening:** getallenlijn, breuken herkennen, vereenvoudigen, breuk van een getal, maten gemengd, de klok, hoeken, spiegelen,
  figuren, tabellen en grafieken, kans, logica, schatten en controleren.
- **4 later, want alles is een tekening:** breuken zien, honderdveld, oppervlakte en omtrek, schatkaart.
- **9 alleen op het scherm:** snelrekenen gemengd, *Uit het geheugen* en *Van buiten leren* (7).

**Schrijfruimte** (de ontwikkelaar, 24/12: "genoeg plaats om te antwoorden"; 1.40.1): `papier/pagina.py`, bovenaan in mm (`HAND`, `GAT_MINST`, `RUIMTE`). Een
nieuwe tekening of vorm krijgt vanaf het begin plaats volgens die maten.

**Anders dan het plan**
- Het aantal vragen is 10, 15, 20 of 30. Een drilblad tot 100 sommen past beter bij *Verfijnen* (fase 3).
- Een gemengd blad neemt een paar vragen na elkaar uit hetzelfde onderwerp: zo staat de opdracht er maar één keer boven.
- Lange teksten staan niet op een gemengd blad, wel op een blad van dat onderwerp.
- Het menu Ouder/leraar heeft nu 10 keuzes. Staan de licenties aan, dan valt *Sluiten* weg en sluit Esc.
