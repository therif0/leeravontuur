# Afdrukken: reeksen, gemengde reeksen en toetsen op A4

**Status:** in aanbouw. Fase 1 (het blad) gebouwd in 1.40.0; meer schrijfruimte in 1.40.1. Fase 2a (klok, getallenlijn, breuken) in 1.41.0, 2b (roosters en kaarten) in 1.42.0, 2c (de andere tekeningen) in 1.43.0.

## Hervatten (na een compact: lees eerst dit)
- **Nu:** fase 1 en 2 zijn gebouwd (1.43.0). Helemaal op papier: 123 onderwerpen; alleen op het scherm: 9. **Gestopt.**
- **Wacht op de ontwikkelaar:** de 4 vragen onder *Fase 3: het plan*, en "actie". Bladen met tekeningen afdrukken (docs/testlijst.md).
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
- A4, zwart-wit (kopieert goed). Naam en datum bovenaan, een lijn om te rekenen, de opdracht één keer boven een groep gelijke vragen.
- **Gewoon blad:** 1 bladzijde, ongeveer 12 tot 20 vragen. **Drilblad:** tot 100 korte sommen in kolommen.
- **Keuzes voor elk blad:** hoeveel vragen, groot lettertype, een voorbeeld bovenaan (de leerstof, met andere getallen).
- **Antwoordblad:** geen, alleen de antwoorden, of met alle stappen. Altijd op een aparte bladzijde.
- **De code onderaan** maakt precies hetzelfde blad opnieuw. De toetsen doen dat al met een startgetal en een recept (`kern/toetsen/recept.py`).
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
| De noodmap voor een klas | nee | ja |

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
3. **Verfijnen:** zie *Fase 3: het plan*. Wacht op de antwoorden en op "actie".
4. **Toetsen en examens**, met variant B.
   - **Een hoofding met plaats voor de school** (de ontwikkelaar, 24/12): links een vak voor het logo, daarnaast de naam van de school, en de gegevens van het
     kind: naam, klas, klasnummer en datum. Rechts een vak voor de punten (*… / 50*), onderaan een lijn voor de handtekening van een ouder.
   - De leraar stelt het logo (png of jpg) en de naam van de school één keer in. Het logo gaat mee in het bestand, dus geen internet nodig. Is er niets ingesteld, dan
     blijft er een leeg vak: voor een stempel of een sticker, of om zelf in te vullen.
   - De gegevens van het kind blijven lijnen om met de hand in te vullen. Later te kiezen: per kind al ingevuld.
5. **De noodmap:** per klas een map met bladen voor een week en de antwoordbladen, op papier of op een USB-stick.
6. **Resultaten invoeren:** de code typen en aanduiden wat fout was. Zo komt papier ook in het rapport.

## Fase 3: het plan (24/12, nog niet gebouwd)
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
- `kern/blad.py` zeeft daarmee. De code onderaan krijgt alleen letters bij als er verfijnd is: de codes van nu blijven werken.
- De tests: elke keuze geeft enkel vragen die passen, in elk leerjaar waar ze te zien is, en het blad komt met de code precies terug.

### Vragen voor de ontwikkelaar
1. Zijn dit de juiste 17 onderwerpen en keuzes? *Aanbeveling: ja. Meer pas als een ouder of leraar erom vraagt.*
2. Een drilblad met 50 of 100 korte sommen, enkel bij *Tafels* en *Optellen en aftrekken*? *Aanbeveling: ja, 50 en 100, in 4 kolommen.*
3. Kies je een tafel, dan enkel kale sommen (dus geen verhaaltjes of woorden als *quotiënt*)? *Aanbeveling: ja.*
4. Dezelfde keuzes ook op het scherm, bij het oefenen? *Aanbeveling: nu niet. De zeef staat in de kern, dus het kan later zonder herwerk.*

**Omvang:** 1 versie (1.44.0).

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
