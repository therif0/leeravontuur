# Kommagetallen: tienden, honderdsten, duizendsten

**Status:** gebouwd in 0.46.0–0.47.0 (W1–W2), volgens de kaart [wiskunde/README.md](../../wiskunde/README.md) (de keuzes en afwijkingen staan daar). Wat niet op de computer kan, is geschrapt; de L1–L2-stukken komen na de demo.
Hieronder het oorspronkelijke voorstel (idee, uit het leerplan Op.stap).
**Vak › domein:** Wiskunde › Getallen (of Breuken en procenten) · **Leerjaren:** L4–L6 · **Op.stap:** Getallenkennis
› Positieve rationale getallen › "decimaal getal als rationaal getal (tot op 1 h)" (L4) en
"breuk/procent/decimaal getal" (L5–L6) · **Minimumdoelen:** 4-2.1.x (tot 1/100), 6-2.1.x (tot 1/1 000)

## Waarom
◐ Kommagetallen zitten verspreid: in Plaatswaarde (decimalen), de Getallenlijn (decimalen), Afronden en Breuk en
kommagetal. Wat Op.stap apart vraagt en ontbreekt:
- **tellen in tienden en honderdsten** (2,8 · 2,9 · 3 · 3,1);
- **vergelijken en ordenen** (0,45 en 0,5: welk is groter? de klassieke fout);
- **splitsen en samenstellen** (3,25 = 3 + 0,2 + 0,05);
- kommagetallen **in een context** (prijs, lengte, tijd bij sport).

## Wat het kind moet kennen en kunnen
| Leerjaar | Kennen | Kunnen |
|---|---|---|
| L4 | komma, tiende (t), honderdste (h); kommagetal = uitbreiding van de plaatswaarde met 1/10 en 1/100; paraat 1/2 = 0,5 · 1/4 = 0,25 · 3/4 = 0,75 · 1/5 = 0,2 · 1/10 = 0,1 · 1/100 = 0,01 | lezen en noteren tot 1 h; tellen, doortellen, terugtellen in t en h; vergelijken, ordenen, getallenas; splitsen; in contexten |
| L5 | duizendste (d) | tot 1 d lezen, splitsen, samenstellen; afronden tot op E (en t, h) |
| L6 | – | idem; + een breuk via een deling omzetten naar een kommagetal (1/3 ≈ 0,333) |

## Oefeningen (voorstel)
| Oefening | Voorbeeld |
|---|---|
| Tellen in tienden | 4,7 · 4,8 · 4,9 · ▢ · ▢ |
| Vergelijken | 0,45 ▢ 0,5 |
| Ordenen | 2,05 · 2,5 · 2,15 · 2,051 |
| Splitsen | 7,306 = 7 + ▢ + ▢ |
| Hoeveel tienden? | 3,4 = ▢ tienden |
| Context | Lisa sprong 2,35 m, Noor 2,4 m: wie sprong het verst? |

## Leerstof
- **De plaatswaardetabel na de komma:** E , t h d. 0,4 = 4 t; 0,04 = 4 h.
- **Vergelijken:** maak ze even lang met nullen achteraan: 0,45 en 0,50 → 0,50 is groter.
- **Een 0 achteraan verandert niets** (2,5 = 2,50), een 0 vlak na de komma wel (2,05 ≠ 2,5).

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `kg_langer_is_groter` | 0,45 > 0,5 | "Maak ze even lang: 0,45 en 0,50." |
| `kg_na_09` | na 4,9 komt 4,10 | "10 tienden = 1 heel: na 4,9 komt 5." |
| `kg_nul_na_komma` | 2,05 = 2,5 | "De 5 staat bij de honderdsten: 5 h, niet 5 t." |

## Gekozen
- (nog niets)

## Open vragen
1. **Eigen onderwerp "Kommagetallen"** in Getallen, of verdeeld over de bestaande onderwerpen? **Aanbeveling:** eigen
   onderwerp, omdat vergelijken en tellen in tienden een eigen denkstap is; de rest blijft waar het staat.

## Fasen
Pas als alles gekozen is.
