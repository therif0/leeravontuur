# Verhoudingen, verhoudingstabel en de regel van drie

**Status:** gebouwd in 0.49.0 (W4), volgens de kaart [wiskunde/README.md](../../wiskunde/README.md) (de keuzes en afwijkingen staan daar). Wat niet op de computer kan, is geschrapt; de L1–L2-stukken komen na de demo.
Hieronder het oorspronkelijke voorstel (idee, uit het leerplan Op.stap).
**Vak › domein:** Wiskunde › Vraagstukken of Breuken en procenten (nieuw onderwerp) · **Leerjaren:** L3–L6 ·
**Op.stap:** Getallenkennis › "een getal interpreteren als een verhouding", Breuk/procent als verhouding; Meten ›
Indirect meten (verhoudingstabel); Vraagstukken (verhoudingen) · **Minimumdoelen:** 4-2.3.x (verhoudingstabellen),
6-2.1.x (verhouding, relatief en absoluut vergelijken), 6-2.6.x (recht, omgekeerd en niet-evenredig; regel van drie)

## Waarom
Verhoudingen komen bij Op.stap in 4 domeinen terug, maar het programma heeft er geen eigen oefening voor (alleen
"per kg" en "recept" als vraagstuk). Het is de rode draad van L4–L6: de **verhoudingstabel** (L4), de **regel van
drie** (L5), **omgekeerd evenredig** (L5), een **verhouding als breuk** en **relatief vergelijken** (L6).

## Wat het kind moet kennen en kunnen
| Leerjaar | Kunnen |
|---|---|
| L3 | vraagstukken met recht evenredige grootheden (2 pakken kosten 6 €, 4 pakken?) |
| L4 | verhoudingstabel met vaste verhoudingen; gelijkwaardige verhoudingen; het ontbrekende getal |
| L5 | regel van drie; recht, omgekeerd en niet-evenredig herkennen |
| L6 | een verhouding als breuk noteren (2 : 3 = 2/3); ontbrekende verhoudingsgetallen; absoluut en relatief vergelijken met een tabel, een breuk of een procent |

## Oefeningen (voorstel)
| Oefening | Voorbeeld |
|---|---|
| Verhoudingstabel aanvullen | 3 kg – € 7,50 · 1 kg – ▢ · 5 kg – ▢ |
| Regel van drie | 6 schriften kosten € 9. Wat kosten er 10? (via 1 schrift) |
| Recht, omgekeerd of geen van beide? | meer werkers → minder dagen (omgekeerd) · leeftijd en lengte (niet-evenredig) |
| Gelijkwaardige verhoudingen | 2 : 5 = 6 : ▢ |
| Relatief vergelijken | team A wint 12 van 20 matchen, team B 15 van 30 |

## Leerstof
- **Verhoudingstabel:** wat je met de ene rij doet (× of :), doe je met de andere.
- **Regel van drie:** eerst naar 1, dan naar het gevraagde (6 → 1 → 10).
- **Recht evenredig:** dubbel zoveel → dubbel zoveel. **Omgekeerd evenredig:** dubbel zoveel → de helft.
  **Niet-evenredig:** geen vaste regel (je leeftijd en je lengte).
- **Relatief vergelijken:** maak er procenten van.

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `vh_optellen` | 3 kg – 7,50 → 5 kg – 9,50 (+ 2 bij beide) | "In een verhoudingstabel vermenigvuldig of deel je, je telt niet op." |
| `vh_omgekeerd` | rekent omgekeerd evenredig als recht | zie Vraagstukken |

## Gekozen
- (nog niets)

## Open vragen
1. **Waar:** een onderwerp "Verhoudingen" in Vraagstukken (dan 4 onderwerpen) of in Breuken en procenten?
   **Aanbeveling:** in Vraagstukken; de verhoudingstabel als klad kan ook in Oplossen gebruikt worden.
2. **De verhoudingstabel als invoer** (een tabel met lege vakjes): `terminal/tabel.py` bestaat. **Aanbeveling:**
   hergebruiken.

## Fasen
Pas als alles gekozen is.
