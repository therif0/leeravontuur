# Deelbaarheid, delers, veelvouden, ggd en kgv

**Status:** gebouwd in 0.47.0–0.48.0 (W2–W3), volgens de kaart [wiskunde/README.md](../../wiskunde/README.md) (de keuzes en afwijkingen staan daar). Wat niet op de computer kan, is geschrapt; de L1–L2-stukken komen na de demo.
Hieronder het oorspronkelijke voorstel (idee, uit het leerplan Op.stap).
**Vak › domein:** Wiskunde › Getallen › Deelbaarheid (bestaat) · **Leerjaren:** L2–L6 · **Op.stap:** Getallenkennis
› Natuurlijke getallen › "eigenschappen van getallen" (≤ 10 000 en ≤ 1 000 000) · **Minimumdoelen:** 4-2.1.x
(deelbaar door 2, 5, 10, 100, 1 000), 6-2.1.x (door 4, 25, 3, 9; ggd en kgv tot 100)

## Waarom
✔ `wiskunde.getallen.deelbaarheid` heeft deelbaar, delers, priem, ggd en kgv. Vergeleken met Op.stap:
- **de rest bepalen met een kenmerk** ontbreekt ("Wat is de rest van 4 738 : 5?" → kijk naar de 8: 3);
- de app geeft **3 en 9 al in L5**, Op.stap pas in **L6** (in L5: 4 en 25; + 8 en 125);
- **priemgetallen** zijn in Op.stap een +doel in L5, **priemfactoren** en de **negenproef** +doelen in L6.

## Wat het kind moet kennen en kunnen
| Leerjaar | Kennen | Kunnen |
|---|---|---|
| L2 | deelbaar, deler, rest, veelvoud; even en oneven | – |
| L4 | kenmerken voor 2, 5, 10, 100, 1 000 | delers en veelvouden van een getal; deelbaarheid en de rest bepalen |
| L5 | kenmerken voor 4 en 25; ggd en kgv | ggd en kgv van 2 getallen tot 100; + 8 en 125; + priemgetal herkennen; + negenproef |
| L6 | + kenmerken voor 3 en 9 | idem; + 6, 12, 15; + priemfactoren; + ggd en kgv met priemfactoren; + negenproef |

## Oefeningen (voorstel)
| Oefening | Voorbeeld | Nu |
|---|---|---|
| Deelbaar? | Is 3 474 deelbaar door 9? ja/nee | ✔ |
| Rest met het kenmerk | 7 043 : 25, de rest is ▢ (43 − 25 = 18) | nieuw |
| Delers en veelvouden | alle delers van 36 · de eerste 5 veelvouden van 12 | ✔ |
| ggd en kgv | ggd(24, 36) = ▢ · kgv(6, 8) = ▢ | ✔ |
| Priemfactoren (+) | 60 = 2 × 2 × 3 × 5 | nieuw |
| Negenproef (+) | is 347 × 26 = 9 022 juist? | nieuw (past bij Cijferen) |

## Leerstof
| Door | Kijk naar | Voorbeeld |
|---|---|---|
| 2 | het laatste cijfer even | 3 47**4** |
| 5 | laatste cijfer 0 of 5 | 1 23**5** |
| 10, 100, 1 000 | 1, 2 of 3 eindnullen | 4 **000** |
| 4 | de laatste 2 cijfers deelbaar door 4 | 7 1**32** |
| 25 | de laatste 2 cijfers 00, 25, 50, 75 | 3 **75** |
| 3, 9 | de som van de cijfers deelbaar door 3, 9 | 3 474: 3 + 4 + 7 + 4 = 18 |

- **De rest** bij 2, 5, 10, 4, 25: de rest van het stukje waar je naar kijkt.
- **ggd:** de grootste deler van allebei; **kgv:** het kleinste veelvoud van allebei (nodig voor gelijknamig maken).

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `db_som_bij_4` | gebruikt de som van de cijfers voor 4 | "Bij 4 kijk je naar de laatste 2 cijfers." |
| `db_laatste_bij_3` | kijkt naar het laatste cijfer voor 3 | "Bij 3 en 9 tel je alle cijfers op." |
| `db_ggd_kgv` | verwisselt ggd en kgv | "De ggd is kleiner dan (of gelijk aan) beide getallen, het kgv groter." |

## Gekozen
- (nog niets)

## Open vragen
1. **3 en 9 in L5** laten (zoals nu) of naar L6 schuiven (zoals Op.stap)? **Aanbeveling:** laten: het kind kent ze
   al, en Normaal mag voorlopen. Wel 4 en 25 eerst laten komen in L5.
2. **Rest met het kenmerk** als nieuwe soort. **Aanbeveling:** ja, vanaf L4.
3. **Negenproef:** hier of als controle in Cijferen? **Aanbeveling:** in Cijferen, als tip "controleer met de
   negenproef" op Moeilijk.

## Fasen
Pas als alles gekozen is.
