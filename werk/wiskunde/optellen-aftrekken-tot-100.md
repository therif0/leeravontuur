# Optellen en aftrekken tot 20 en tot 100 (L1–L2)

**Status:** idee (4/12/2026). Uit het leerplan Op.stap; de ontwikkelaar koos nog niets.
**Vak › domein:** Wiskunde › Hoofdrekenen · **Leerjaren:** L1, L2 · **Op.stap:** Bewerkingen › Hoofdrekenen:
standaardprocedures (tot 20, tot 100); handig rekenen; begripsvorming · **Minimumdoel:** 4-2.2.x (optellen en
aftrekken tot 20 paraat)

## Waarom
Hoofdrekenen › Optellen en aftrekken begint in L3 (tot 100). Op.stap legt in L1 de **sommen tot 20 paraat** [F] en de
vaste **types** met een vaste denkstap (splits de tweede term). In L2 komen die types tot 100. Zonder deze basis kan
een jonger kind het programma niet gebruiken. Hangt af van "L1–L2 in het programma" ([overzicht.md](../overzicht.md)).

## Wat het kind moet kennen en kunnen
| Leerjaar | Types (in de volgorde van Op.stap) | Handig |
|---|---|---|
| L1 | E ± E tot 10 · TE ± E zonder brug (13 + 4) · E + E en TE − E **met brug over 10** door de tweede term te splitsen (8 + 5 = 8 + 2 + 3) · T ± T (10 + 10) · T(E) − TE (20 − 13) | van plaats wisselen (3 + 15 = 15 + 3); aanvullen tot het volgende tiental |
| L2 | T ± T (40 + 30) · TE ± T · TE ± E met en zonder brug · TE ± TE door de tweede term te splitsen in T en E (47 + 25 = 47 + 20 + 5) | van plaats wisselen, schakelen; naar analogie met de sommen tot 10 (7 + 2 → 47 + 2) |
| Begrippen | +, −, =, ≠, ( ); optellen, aftrekken, plus, min, som, verschil, aanvullen, wegdoen | L2: omgekeerde bewerking |

## Oefeningen (voorstel)
| Oefening | Voorbeeld | Leerjaar |
|---|---|---|
| Sommen tot 20 snel (60 s, 20 sommen) | 9 + 6 · 14 − 8 | L1, L2 (snelrekenen bestaat al) |
| Brug over 10 met de splitsstap | 8 + 5 → 8 + ▢ = 10, + ▢ = ▢ | L1 |
| Tweede term splitsen | 47 + 25 → 47 + 20 = ▢, ▢ + 5 = ▢ | L2 |
| Aanvullen | 36 + ▢ = 40 · 13 + ▢ = 20 | L1, L2 |
| Analogie | 7 + 2 = 9 dus 57 + 2 = ▢ | L2 |
| Rekenverhaal → som | "Er zitten 12 vogels, er vliegen er 5 weg." Kies 12 + 5 of 12 − 5 | L1, L2 |

## Leerstof
- **De brug over 10:** eerst naar 10 (de vriendjes van 10), dan de rest. 8 + 5 = 8 + 2 + 3 = 13.
- **Splits de tweede term:** de eerste term blijft heel, de tweede splits je in T en E.
- **Aftrekken = het verschil** of **wegdoen**; controle met de omgekeerde som (13 − 5 = 8, want 8 + 5 = 13).

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `pm20_brug_vergeten` | 8 + 5 = 3 of 12 | "Ga eerst naar 10: 8 + 2. Hoeveel blijft er van de 5 over?" |
| `pm20_omgekeerd_aftrekken` | 13 − 5 → 12 (3 − 5 wordt 5 − 3) | "Je kan 5 niet van 3 halen: ga eerst naar 10. 13 − 3 − 2." |
| `pm20_tientallen` | 47 + 25 = 612 | "Tel de tientallen bij de tientallen: 47 + 20." |

## Gekozen
- (nog niets)

## Open vragen
1. **Hetzelfde onderwerp** (Optellen en aftrekken) met een leerlijn voor L1 en L2, of apart? **Aanbeveling:**
   hetzelfde onderwerp; de splitsstap als stappenhulp (`terminal/stappenhulp.py`), zoals bij Werkwoordspelling.
2. **Paraat:** een L1-leerlijn voor snelrekenen (tot 20). **Aanbeveling:** ja, met een ruimere tijd.

## Fasen
Pas als alles gekozen is.
