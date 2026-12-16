# Handig rekenen: compenseren, schakelen, × en : met 10 en andere handige getallen

**Status:** gebouwd in 0.47.0–0.48.0 (W2–W3), volgens de kaart [wiskunde/README.md](../../wiskunde/README.md) (de keuzes en afwijkingen staan daar). Wat niet op de computer kan, is geschrapt; de L1–L2-stukken komen na de demo.
Hieronder het oorspronkelijke voorstel (idee, uit het leerplan Op.stap).
**Vak › domein:** Wiskunde › Hoofdrekenen (× en : met 10, 100, 1000; Verdubbelen en halveren; Slim × en : bestaan) ·
**Leerjaren:** L1–L6 · **Op.stap:** Bewerkingen › Hoofdrekenen: handig rekenen (eigenschappen en relaties,
analogieën met parate kennis) · **Minimumdoelen:** 4-2.2.x (van plaats wisselen, schakelen, compenseren, × en : 10,
100, 1 000), 6-2.2.x (factoren ontbinden; × en : 0,1 · 0,01 · 0,001 · 0,2 · 0,5 · 2 · 5 · 25 · 50 · 10 000 · 4 · 8)
· **Zie ook:** [rekentaal.md](../../wiskunde/rekentaal.md) (helft, dubbel, drievoud)

## Waarom
◐ Het programma heeft × en : met 10/100/1 000 (vanaf L4, met 0,1 en 0,01 in m1), Verdubbelen en halveren, en Slim × en :
(splitsen en compenseren met 9, 19, 99 …). Wat Op.stap nog vraagt:
- **van plaats wisselen en schakelen** (25 + 38 + 75 = 25 + 75 + 38; 4 × 17 × 25 = 4 × 25 × 17);
- **compenseren met de omgekeerde bewerking** (L3–L4: 456 − 199 = 456 − 200 + 1);
- **× en : met 2, 5, 25, 50, 4, 8 en 10 000** (L5: × 5 = × 10 : 2; × 25 = × 100 : 4);
- **× 0,1 · 0,01 · 0,001 · 0,2 · 0,5** (L5: × 0,5 = de helft); de app heeft dit pas in m1;
- **een factor of de deler ontbinden** (L6: 36 × 15 = 36 × 3 × 5; 840 : 24 = 840 : 8 : 3);
- **de som, het verschil, het product blijven gelijk** (L5–L6: 398 + 247 = 400 + 245; 52 − 19 = 53 − 20);
- **kommagetallen × en : door ze om te zetten naar breuken** (L5–L6: 0,5 × 48 = 1/2 × 48).

## Wat het kind moet kennen en kunnen
| Leerjaar | Handig |
|---|---|
| L1–L2 | van plaats wisselen; aanvullen tot het tiental; L2 schakelen; compenseren voor de tafels (een keer meer/minder, verdubbelen, halveren) |
| L3 | × en : 10, 100; compenseren met de omgekeerde bewerking; analogie met de tafels (6 × 7 → 6 × 70) |
| L4 | × en : 10, 100, 1 000; aftrekken door aanvullen |
| L5 | × en : 2, 5, 25, 50, 4, 8, 10 000; × 0,1 · 0,01 · 0,001 · 0,2 · 0,5; "blijft gelijk"-eigenschappen; kommagetallen als breuk |
| L6 | + factor ontbinden, deler ontbinden |

## Oefeningen (voorstel)
| Oefening | Voorbeeld | Nu |
|---|---|---|
| Schakelen | 4 × 17 × 25 = ▢ (zoek de handige paren) | nieuw |
| Compenseren | 456 − 199 · 38 × 99 | ◐ |
| × 5, × 25, × 50 | 48 × 25 = 48 × 100 : 4 | nieuw |
| × 0,5 · × 0,2 · × 0,1 | 84 × 0,5 = ▢ | nieuw in L5 (bestaat in m1) |
| Factor ontbinden | 36 × 15 = 36 × 3 × 5 | nieuw |
| Gelijk houden | 398 + 247 = 400 + ▢ · 52 − 19 = 53 − ▢ | nieuw |
| Welke truc? | na het antwoord: "Hoe deed je het?" met 3 keuzes | nieuw |

## Leerstof
| Truc | Zo | Voorbeeld |
|---|---|---|
| × 5 | × 10 : 2 | 48 × 5 = 480 : 2 = 240 |
| × 25 | × 100 : 4 | 48 × 25 = 4 800 : 4 = 1 200 |
| × 50 | × 100 : 2 | 36 × 50 = 1 800 |
| : 5 | : 10 × 2 | 340 : 5 = 34 × 2 = 68 |
| × 4, × 8 | 2 of 3 keer verdubbelen | 37 × 8 = 74, 148, 296 |
| × 0,5 / × 0,1 | de helft / : 10 | 84 × 0,5 = 42 |
| compenseren | rond af, reken, verbeter | 456 − 199 = 456 − 200 + 1 |
| som gelijk | wat je bij de ene term doet, doe je omgekeerd bij de andere | 398 + 247 = 400 + 245 |
| verschil gelijk | bij beide termen hetzelfde | 52 − 19 = 53 − 20 |

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `hd_comp_teken` | 456 − 199 = 456 − 200 − 1 | "Je haalde er 1 te veel af: tel die 1 er weer bij." |
| `hd_verschil_gelijk` | 52 − 19 = 53 − 18 | "Bij min doe je bij beide hetzelfde: 53 − 20." |
| `hd_maal_klein` | 84 × 0,5 = 840 of 4,2 | "× 0,5 is de helft nemen." |

## Gekozen
- (nog niets)

## Open vragen
1. **Een domein Handig rekenen** in plaats van losse onderwerpen? **Aanbeveling:** de bestaande onderwerpen houden
   (× en : met 10 wordt "× en : handig", met 2, 5, 25 … erbij) en één nieuw onderwerp "Schakelen en gelijk houden";
   Hoofdrekenen heeft dan 7 onderwerpen (max. 10).
2. **× 0,5 enz. van m1 naar L5** zoals Op.stap? **Aanbeveling:** ja (wiskunde v2).

## Fasen
Pas als alles gekozen is.
