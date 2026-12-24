# Afdrukken: reeksen, gemengde reeksen en toetsen op A4

**Status:** in aanbouw. Fase 1 (het blad) gebouwd in 1.40.0; meer schrijfruimte in 1.40.1. Fase 2a (klok, getallenlijn, breuken) in 1.41.0, 2b (roosters en kaarten) in 1.42.0, 2c (de andere tekeningen) in 1.43.0.

## Hervatten (na een compact: lees eerst dit)
- **Nu:** fase 1 en 2 zijn gebouwd (1.43.0). Helemaal op papier: 123 onderwerpen; alleen op het scherm: 9. **Gestopt.**
- **Wacht op de ontwikkelaar:** bladen met tekeningen afdrukken (docs/testlijst.md), en "actie" voor fase 3 (*Verfijnen*).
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

| Onderwerp | Verfijnen (hoogstens 3) |
|---|---|
| Tafels | welke tafels · maal, delen of allebei |
| Optellen en aftrekken | tot welk getal · met of zonder brug · plus, min of allebei |
| De klok | hele uren, halve uren, kwartieren, 5 minuten of 1 minuut · aflezen, wijzers tekenen of in woorden |
| Cijferen | hoeveel cijfers · met of zonder kommagetallen |
| Maten | welke soort (lengte, gewicht, inhoud, oppervlakte) |
| Al de rest | geen: het leerjaar en hoe moeilijk volstaan |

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
3. **Verfijnen:** de keuzes uit de tabel hierboven.
4. **Toetsen en examens**, met variant B.
   - **Een hoofding met plaats voor de school** (de ontwikkelaar, 24/12): links een vak voor het logo, daarnaast de naam van de school, en de gegevens van het
     kind: naam, klas, klasnummer en datum. Rechts een vak voor de punten (*… / 50*), onderaan een lijn voor de handtekening van een ouder.
   - De leraar stelt het logo (png of jpg) en de naam van de school één keer in. Het logo gaat mee in het bestand, dus geen internet nodig. Is er niets ingesteld, dan
     blijft er een leeg vak: voor een stempel of een sticker, of om zelf in te vullen.
   - De gegevens van het kind blijven lijnen om met de hand in te vullen. Later te kiezen: per kind al ingevuld.
5. **De noodmap:** per klas een map met bladen voor een week en de antwoordbladen, op papier of op een USB-stick.
6. **Resultaten invoeren:** de code typen en aanduiden wat fout was. Zo komt papier ook in het rapport.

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
