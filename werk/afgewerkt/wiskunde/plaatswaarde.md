# Plaatswaarde: splitsen, samenstellen en herstructureren

**Status:** gebouwd in 0.46.0–0.47.0 (W1–W2), volgens de kaart [wiskunde/README.md](../../wiskunde/README.md) (de keuzes en afwijkingen staan daar). Wat niet op de computer kan, is geschrapt; de L1–L2-stukken komen na de demo.
Hieronder het oorspronkelijke voorstel (idee, uit het leerplan Op.stap).
**Vak › domein:** Wiskunde › Getallen › Plaatswaarde (bestaat) · **Leerjaren:** L1–L6 · **Op.stap:**
Getallenkennis › Natuurlijke getallen › "(her)structureren" en "begrippen" (elk bereik), Positieve rationale getallen
› decimaal getal · **Minimumdoelen:** 4-2.1.x, 6-2.1.1 (tot 10 miljard)

## Waarom
✔ Er is al `wiskunde.getallen.plaatswaarde` (L3: 4 cijfers, L4–L6: 7 cijfers en 3 decimalen). Op.stap vraagt meer:
- **(her)structureren:** 340 = 3 H 4 T, maar ook = 34 T of 2 H 14 T (nodig voor lenen bij aftrekken);
- **splitsen en samenstellen** in alle richtingen (6 D 3 E = 6 003);
- **bereik:** L5 tot 1 000 000 (HD, M), L6 tot 10 miljard (TM, HM, Md).

## Wat het kind moet kennen en kunnen
| Leerjaar | Plaatsen | Kunnen |
|---|---|---|
| L1 | E, T | 14 = 1 T 4 E |
| L2 | + H | splitsen in T en E en anders (45 = 30 + 15) |
| L3 | + D | splitsen in H, T, E en anders herstructureren |
| L4 | + TD; t, h | splitsen in D, H, T, E; kommagetallen tot 1 h splitsen |
| L5 | + HD, M; d | miljoenen met minstens 3 eindnullen splitsen; kommagetallen tot 1 d |
| L6 | + TM, HM, Md | idem tot 10 miljard |

## Oefeningen (voorstel)
| Oefening | Voorbeeld | Nu |
|---|---|---|
| Waarde van een cijfer | in 4 **7**05 is de 7 … (700) | ✔ |
| Samenstellen | 5 HD 3 D 8 E = ▢ (500 008 + 3 000 = 503 008) | nieuw |
| Splitsen | 60 450 = ▢ TD ▢ D ▢ H ▢ T | ◐ |
| Herstructureren | 5 H 2 T = ▢ T (52) · 3 H = 2 H ▢ T | nieuw |
| Door elkaar | 4 E 3 H 2 D = ▢ (de plaatsen niet in volgorde) | nieuw |
| Kommagetal | 3,07 = 3 E ▢ t ▢ h | ◐ |

## Leerstof
- **De plaatswaardetabel:** Md | HM TM M | HD TD D | H T E , t h d, met de kolommen in groepjes van 3.
- **Elke plaats is 10 keer zoveel** als die rechts ervan: 1 H = 10 T = 100 E.
- **Een lege plaats krijgt een 0** (7 D 5 E = 7 005).
- **Herstructureren** = één groot blokje inruilen voor 10 kleine (1 H → 10 T): dat doe je bij lenen.

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `pw_lege_plaats` | 7 D 5 E → 75 | "Er zijn geen H en geen T: zet daar een 0. 7 005." |
| `pw_volgorde` | 4 E 3 H 2 D → 432 | "Zet elk cijfer op zijn eigen plaats in de tabel." |
| `pw_ruilen` | 3 H = 2 H ▢ T → 1 | "1 H is 10 T." |

## Gekozen
- (nog niets)

## Open vragen
1. **Herstructureren** als nieuwe soort in hetzelfde onderwerp? **Aanbeveling:** ja (`soorten` in de leerlijn, zoals
   bij Getallenlijn), met de tabel als klad.
2. **Bereik L6 tot 10 miljard:** de leerlijn heeft nu `max_cijfers: 7`. **Aanbeveling:** L6 naar 11 cijfers, maar
   alleen met eindnullen (zoals Op.stap: "miljoenen met minstens 3 eindnullen"), zodat het op 80 kolommen past.

## Fasen
Pas als alles gekozen is.
