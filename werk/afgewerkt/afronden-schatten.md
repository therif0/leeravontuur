# Afronden, schatten en grootteorde

**Status:** gebouwd tot en met 0.53.0 (W8), volgens de kaart [wiskunde/README.md](../wiskunde/README.md) (de keuzes en afwijkingen staan daar). Wat niet op de computer kan, is geschrapt; de L1–L2-stukken komen na de demo.
**Vak › domein:** Wiskunde › Getallen › Afronden (bestaat) · **Leerjaren:** L3–L6 · **Op.stap:** Getallenkennis ›
Natuurlijke getallen › "afronden en schatten" (≤ 1 000 tot ≤ 10 miljard); Positieve rationale getallen (decimale
getallen en procenten afronden) · **Minimumdoelen:** 4-2.1.x, 6-2.1.x · **Zie ook:**
[wiskunde-schattend-rekenen.md](../afgewerkt/schattend-rekenen.md)

## Waarom
✔ `wiskunde.getallen.afronden` rondt af op een gevraagde plaats (L6 tot op 1 d). Nog niet:
- **aantallen schatten** uit een beeld of een context ("hoeveel bladeren? ongeveer 200 of 2 000?");
- **grootteorde inschatten** (L5–L6): "de bevolking van België: 12 duizend, 12 miljoen of 12 miljard?";
- afronden **tot op een miljoen en een miljard** (L6) en **procenten tot op een eenheid** (L5).

## Wat het kind moet kennen en kunnen
| Leerjaar | Afronden tot op | Schatten |
|---|---|---|
| L3 | T, H | aantallen tot 1 000 in een context |
| L4 | T, H, D | aantallen tot 10 000 |
| L5 | + TD, HD; decimale getallen en procenten tot op E | grootteorde tot 1 000 000 |
| L6 | + M, Md | grootteorde tot 10 miljard |

## Oefeningen (voorstel)
| Oefening | Voorbeeld | Nu |
|---|---|---|
| Afronden | 47 683 tot op een duizendtal = ▢ | ✔ |
| Afronden met een afgerond getal in een zin | "Er kwamen 48 000 mensen." Hoeveel kunnen er echt gekomen zijn: 47 400, 48 600, 47 600? | nieuw |
| Aantal schatten | een veld met ▪-jes, 5 seconden: ongeveer 50, 150 of 500? | nieuw |
| Grootteorde | Hoe zwaar is een olifant: 5 kg, 5 000 kg, 5 000 000 kg? | nieuw |

## Leerstof
- **Kijk naar het cijfer rechts van de plaats:** 0–4 → naar beneden, 5–9 → naar boven. Alles rechts wordt 0.
- **Afgerond is niet juist**, maar dichtbij: ≈ (ongeveer gelijk aan).
- **Schatten:** tel een klein stukje en vermenigvuldig (10 in één vakje, 20 vakjes → ongeveer 200).

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `af_verkeerde_plaats` | rondt af op de plaats ernaast | bestaat al in de diagnose van Afronden |
| `af_9_naar_boven` | 4 970 tot op een honderdtal → 4 1000 of 4 900 | "9 H + 1 H = 10 H = 1 D: 5 000." |
| `af_rest_niet_0` | 4 970 → 5 070 | "Alles rechts van de plaats wordt 0." |

## Gekozen
- (nog niets)

## Open vragen
1. **Aantal schatten met een beeld dat verdwijnt:** **Aanbeveling:** zoals het getalbeeld (wiskunde-getallen-tot-100):
   eerst zonder timer, en een antwoord in een zone (marge van 20 %) goedrekenen.
2. **Grootteorde-vragen** vragen kennis van de wereld (bevolking, gewicht). **Aanbeveling:** een nagekeken lijst
   (`inhoud/`), zoals de nagekeken zinnen bij Taal; Claude schrijft, de vader kijkt na.

## Fasen
Pas als alles gekozen is.
