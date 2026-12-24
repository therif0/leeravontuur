# Afdrukken: reeksen, gemengde reeksen en toetsen op A4

**Status:** voorstel, wacht op de keuzes van de ontwikkelaar (24/12/2026). Er wordt nog niets gebouwd.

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

## Vragen voor de ontwikkelaar
1. **Klopt de balans:** breed als gewone weg, en hoogstens 3 keuzes bij *Verfijnen*? Aanbeveling: ja.
2. **Mag een kind zelf afdrukken?** Aanbeveling: nee, alleen achter het wachtwoord, door het antwoordblad.
3. **Wat staat er standaard op het antwoordblad?** Aanbeveling: alle stappen. Dan kan een ouder ook uitleggen.
4. **Mag een blad vrij gekopieerd worden?** Aanbeveling: ja, met *Leeravontuur · Solve It Now* onderaan elke bladzijde.
5. **Mag een ouder een toets afdrukken?** Aanbeveling: nu niet; de reeksen volstaan thuis.

## Fasen (pas na de keuzes en "actie")
Breed komt eerst: daarin verschilt Leeravontuur van de andere sites.
1. **Het blad:** een reeks en een gemengde reeks met vragen in tekst en cijfers, het antwoordblad en de code. Kan een onderwerp nog niet op papier, dan zegt
   het menu dat.
2. **De tekeningen:** klok, getallenlijn, breukbalk, cijferraster, en dan de andere.
3. **Verfijnen:** de keuzes uit de tabel hierboven.
4. **Toetsen en examens**, met variant B.
5. **De noodmap:** per klas een map met bladen voor een week en de antwoordbladen, op papier of op een USB-stick.
6. **Resultaten invoeren:** de code typen en aanduiden wat fout was. Zo komt papier ook in het rapport.

Sommige oefeningen kunnen alleen op een scherm (bv. *Uit het geheugen*). Fase 1 begint met een lijst: wat kan op papier, wat na een aanpassing, wat niet.
