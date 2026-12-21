# Getallen tot 100: tellen, splitsen, tientallen en eenheden (L1–L2)

**Status:** idee (3/12/2026). Uit het leerplan Op.stap; de ontwikkelaar koos nog niets.
**Vak › domein:** Wiskunde › Getallen · **Leerjaren:** L1, L2 · **Op.stap:** Getallenkennis › Natuurlijke getallen
(≤ 20 en ≤ 100: hoeveelheid, rangorde, (her)structureren; begrippen) · **Minimumdoel:** 4-2.1.1 (splitsingen tot 10 paraat)

## Waarom
Het programma begint in het 3de leerjaar (`kern/leerjaren.py`). Alles wat een kind in L1 en L2 over getallen leert,
ontbreekt dus. Op.stap noemt de splitsingen tot 10 en de getalbeelden **paraat** [F]: dat is de basis van al het
rekenen erna. Voor het product (andere Vlaamse kinderen) is dit het eerste wat een ouder van een kind in L1 zoekt.
Hangt af van de vraag "L1 en L2 in het programma?" in [overzicht.md](../overzicht.md).

## Wat het kind moet kennen en kunnen
| | L1 (tot 20) | L2 (tot 100) |
|---|---|---|
| Tellen | telrij tot 100 opzeggen; tot 20 tellen, doortellen, terugtellen; + turven, sprongen van 2 en 5 | doortellen en terugtellen per 1, 2, 5, 10; sprongen van 1 tot 10 (voor de tafels); + sprongen buiten de tafels |
| Hoeveelheid | getallen lezen en schrijven; een aantal groeperen in 1 T en E, koppelen aan telwoord en cijfers (alle richtingen); een aantal blijft gelijk als je het verschuift | lezen en schrijven; aantallen groeperen per 10; waarde van een cijfer volgens zijn plaats |
| Splitsen | **paraat** de splitsingen tot 10 en de getalbeelden tot 10; getallen tot 20 splitsen in T en E | splitsingen tot 10 paraat (herhaling); tot 100 splitsen in T en E en op andere manieren (45 = 40 + 5 = 30 + 15) |
| Rangorde | rangtelwoorden 1ste tot 20ste; vergelijken, ordenen, plaatsen op de getallenas | rangtelwoorden tot 100ste; vergelijken, ordenen, getallenas tot 100 |
| Begrippen | E, T; =, ≠, <, >; getallenas; cijfer en getal | H; aantal, rangorde, **even, oneven**; deelbaar, deler, rest, veelvoud |

## Oefeningen (voorstel)
| Oefening | Voorbeeld | Leerjaar |
|---|---|---|
| Getalbeeld flitsen | een dobbelsteen- of rekenrekbeeld verschijnt 1 seconde: hoeveel? | L1 |
| Splitshuisje | 8 = 3 + ▢ ; het dak is 8, één kamer is 3 | L1, L2 (sneller) |
| Tientallen en eenheden | ▮▮▮▮▮▮▮▮▮▮ ▪▪▪▪ = ▢ T ▢ E = ▢ | L1, L2 |
| Telrij aanvullen | 46, 47, ▢, ▢, 50 · 70, 65, ▢, 55 | L1, L2 |
| Vergelijken | 38 ▢ 83 (kies <, >, =) | L1, L2 |
| Getallenas tot 20 / 100 | waar staat 14? welk getal staat bij de pijl? | L1, L2 (bestaat al vanaf L3: uitbreiden) |
| Rangtelwoord | de 7de in de rij is …? (een rij figuurtjes) | L1, L2 |
| Even of oneven | 37: even of oneven? | L2 |

## Leerstof
- **Splitsingen tot 10** als tabel van huisjes (10 = 1 + 9, 2 + 8 …) en "de vriendjes van 10".
- **T en E:** 1 T = 10 E. Het tiental schrijf je eerst: 1 T en 4 E = 14 (niet 41).
- **Vergelijken:** het open bekje van < en > eet het grootste getal.
- **Even:** eindigt op 0, 2, 4, 6, 8; je kan het eerlijk in 2 verdelen.

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `g100_omgedraaid` | schrijft 41 voor 1 T 4 E (of leest 14 als "veertien" en schrijft 41) | "Het tiental komt eerst: 1 T 4 E = 14." |
| `g100_teken_om` | kiest < waar > moet | "Het bekje is open naar het grootste getal." |
| `g100_tel_een_te_veel` | telt de beginwaarde mee bij doortellen (5, 6, 7 → antwoord 3 sprongen te veel) | "Begin te tellen na het getal waar je staat." |

## Gekozen
- (nog niets)

## Open vragen
1. **Komt L1–L2 in het programma?** Dat vraagt `L1` en `L2` in `kern/leerjaren.py` en leerlijnen voor die jaren.
   **Aanbeveling:** ja voor het product, maar pas na de vaste datum (1/9/2027); het kind van nu heeft het niet nodig.
2. **Een eigen domein "Getallen tot 100"** of dezelfde onderwerpen (Plaatswaarde, Getallenlijn) met een leerlijn voor
   L1–L2? **Aanbeveling:** dezelfde onderwerpen uitbreiden (één codepad), behalve Splitshuisje en Getalbeeld flitsen,
   die nieuw zijn.
3. **Getalbeeld flitsen** met een timer: in de terminal goed te tonen met blokjes, maar het kind moet weten dat het
   beeld verdwijnt. **Aanbeveling:** eerst zonder timer (beeld blijft staan), de timer als optie.

## Fasen
Pas als alles gekozen is.
