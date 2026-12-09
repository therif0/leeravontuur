# Vraagstukken en probleemoplossend denken

**Status:** gebouwd tot en met 0.53.0 (W8), volgens de kaart [wiskunde/README.md](../wiskunde/README.md) (de keuzes en afwijkingen staan daar). Wat niet op de computer kan, is geschrapt; de L1–L2-stukken komen na de demo.
**Vak › domein:** Wiskunde › Vraagstukken (Oplossen, Speurneus, Schatten en controleren bestaan) · **Leerjaren:**
L1–L6 · **Op.stap:** Probleemoplossend denken (denkstappen, heuristieken); Vraagstukken · **Minimumdoelen:** 4-2.6.x
(enkelvoudige vraagstukken; denkstappen; heuristieken: tekening, schema, tabel, patroon, gissen en missen), 6-2.6.x
(samengestelde vraagstukken; Polya; extra heuristieken) · **Zie ook:** [wiskunde-verhoudingen.md](../afgewerkt/verhoudingen.md)

## Waarom
✔ Vraagstukken in 4 stappen met klad, Speurneus en Schatten (L3–m1), met structuren als samen, verschil, groepen,
rest, wisselgeld, 2 soorten, per kg, korting, sparen, recept, breuk van. Vergeleken met Op.stap ontbreken
vooral **soorten vraagstukken** in L5–L6 en een paar **denkvaardigheden**:
- **misleidende signaalwoorden** ("meer" bij een aftrekking) en **omgekeerd redeneren** (vanaf L1);
- **overbodige gegevens** (vanaf L1);
- L5–L6: **ongelijke verdeling** (som en verschil; som en verhouding), **mengsels**, **regel van drie**, **omgekeerd
  evenredig**, **enkelvoudige intrest**, **bruto/netto/tarra**, **bevolkingsdichtheid**, **groeipercentage**,
  **absoluut/relatief vergelijken**, **statistiek** (gemiddelde, mediaan), **meetkundige figuren**;
- **heuristieken** als keuze: een tekening, een schema, een tabel, gissen en missen, een patroon zoeken, een
  eenvoudiger getal nemen (tijdelijk vervangen).

## Wat het kind moet kennen en kunnen
| Leerjaar | Vraagstukken |
|---|---|
| L1 | enkelvoudig, + en −, alle betekenissen; rechtdoor en omgekeerd; met overbodige gegevens en misleidende signaalwoorden; lengte, inhoud, massa, geld |
| L2 | + × en :; het dubbel, de helft, een kwart |
| L3 | breuk als operator (noemer ≤ 20); één grootheid (+ tijd); recht evenredige verhoudingen |
| L4 | ± met kommagetallen en breuken; verhoudingstabel; ontbrekend verhoudingsgetal; + oppervlakte, temperatuur |
| L5 | **samengestelde** vraagstukken; regel van drie; recht, omgekeerd en niet-evenredig; delers, veelvouden, rest; winst, verlies, korting, prijsstijging, enkelvoudige intrest; bruto, tarra, netto; afstand, snelheid, tijd; schaal; bevolkingsdichtheid; meetkundige figuren; statistiek en gemiddelde |
| L6 | idem met × en : van breuken en kommagetallen; groeipercentages; absoluut en relatief vergelijken; **ongelijke verdeling** (som en verschil; som en verhouding); **mengsels**; percentages bij winst, korting, bruto/netto; mediaan; + massadichtheid |
| Denken | L1–L4: denkstappen (herformuleren, gegeven en gevraagd, overbodig weglaten, controleren) en heuristieken bij minstens 1 bewerking; L5–L6: bij meerdere bewerkingen (Polya: begrijpen, plannen, uitvoeren, terugblikken) |

## Oefeningen (voorstel)
| Oefening | Voorbeeld | Nu |
|---|---|---|
| Oplossen in 4 stappen | | ✔ |
| Misleidend signaalwoord | "Tom heeft 12 knikkers. Dat zijn er 5 **meer** dan Lies. Hoeveel heeft Lies?" | nieuw (omgekeerd redeneren) |
| Wat is overbodig? | duid het gegeven aan dat je niet nodig hebt | nieuw |
| Ongelijke verdeling | samen € 50, Ann krijgt € 8 meer dan Bert | nieuw (L6) |
| Verhouding van de delen | € 60 verdelen in de verhouding 2 : 3 | nieuw (L6) |
| Mengsel | 3 kg koffie van € 8 en 2 kg van € 13: prijs per kg van het mengsel? | nieuw (L6) |
| Omgekeerd evenredig | 4 schilders doen 6 dagen over een huis; 3 schilders? | nieuw (L5) |
| Intrest | € 500 tegen 2 % per jaar: intrest na 1 jaar? | nieuw (L5) |
| Bevolkingsdichtheid | 12 000 inwoners op 40 km² | nieuw (L5) |
| Welke heuristiek helpt? | kies: tekening, tabel, gissen en missen | nieuw |

## Leerstof
- **De 4 stappen** (bestaan): lezen, plannen, rekenen in het klad, controleren (kan dat kloppen?).
- **Pas op met signaalwoorden:** "meer" betekent niet altijd +. Vraag: wie heeft er meer? Wat zoek ik?
- **Ongelijke verdeling (som en verschil):** haal het verschil eraf, deel door 2, tel het verschil terug bij de
  grootste (50 − 8 = 42, : 2 = 21; Bert 21, Ann 29).
- **Verhouding 2 : 3:** 5 gelijke delen; € 60 : 5 = € 12; 2 delen = 24, 3 delen = 36.
- **Heuristieken:** maak een tekening · zet het in een tabel · probeer een getal en verbeter (gissen en missen) ·
  neem eerst een makkelijker getal · zoek een patroon.

## Denkfouten
De diagnose van Vraagstukken heeft al denkfouten per structuur. Nieuw:
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `vs_signaalwoord` | 12 + 5 bij "5 meer dan Lies" | "Wie heeft er meer: Tom of Lies? Dan heeft Lies er minder." |
| `vs_ongelijk_helft` | samen 50, 8 meer → 25 en 33 | "Samen moet 50 blijven: 25 + 33 = 58." |
| `vs_omgekeerd_evenredig` | 3 schilders → 4,5 dagen (recht evenredig gedacht) | "Minder schilders: doen ze er langer of korter over?" |

## Gekozen
- (nog niets)

## Open vragen
1. **Nieuwe structuren** in de vraagstukmachine (`inhoud/vraagstukken/`, `kern/wiskunde/vraagstukken.py`): eerst de
   L5–L6-soorten die het kind nu nodig heeft. **Aanbeveling:** in deze volgorde: misleidende signaalwoorden en
   omgekeerd redeneren (alle jaren), ongelijke verdeling, omgekeerd evenredig, intrest, mengsels, bevolkingsdichtheid.
2. **Heuristiek kiezen** als extra stap in "plannen"? **Aanbeveling:** alleen een tip ("Een tekening helpt hier"),
   geen extra stap; het klad bestaat al.
3. **Verhoudingen en de regel van drie** krijgen een eigen bestand ([wiskunde-verhoudingen.md](../afgewerkt/verhoudingen.md));
   hier alleen de vraagstukken.

## Fasen
Pas als alles gekozen is.
