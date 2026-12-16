# Schattend rekenen, controleren en de rekenmachine

**Status:** gebouwd in 0.47.0–0.48.0 (W2–W3), volgens de kaart [wiskunde/README.md](../../wiskunde/README.md) (de keuzes en afwijkingen staan daar). Wat niet op de computer kan, is geschrapt; de L1–L2-stukken komen na de demo.
Hieronder het oorspronkelijke voorstel (idee, uit het leerplan Op.stap).
**Vak › domein:** Wiskunde › Vraagstukken › Schatten en controleren (bestaat) en Hoofdrekenen · **Leerjaren:** L3–L6
· **Op.stap:** Bewerkingen › Andere rekenwijzen (schattend rekenen, controlestrategieën, digitale rekentool, ≈);
Flexibel rekenen · **Minimumdoelen:** 4-2.2.x (schatten met afrondingsregels, controle met de omgekeerde bewerking),
6-2.2.x (schattend rekenen, digitale rekentool voor complexe berekeningen, rest en procenten)

## Waarom
◐ "Schatten en controleren" in Vraagstukken vraagt "ongeveer hoeveel?" en "kan dat kloppen?". Nog niet:
- **schatten bij een kale bewerking** (L3–L4: 487 + 312 ≈ 500 + 300);
- **schatten als de context erom vraagt** (L5–L6: genoeg geld bij je? geen exact antwoord nodig);
- **controleren** met de omgekeerde bewerking of een schatting;
- **de digitale rekentool** (L5–L6): wanneer gebruik je hem, en hoe vind je er de **rest** en een **procent** mee.
- **een methode kiezen** (hoofdrekenen, schatten, cijferen of rekenmachine) en zeggen waarom.

## Wat het kind moet kennen en kunnen
| Leerjaar | Kunnen |
|---|---|
| L3 | ≈ kennen; schatten met afrondingsregels; controleren met de omgekeerde bewerking |
| L4 | idem; een schatting als controle |
| L5 | schattend rekenen in contexten; rekentool voor grote getallen en veel decimalen; controle met rekentool en eigenschappen; een methode kiezen |
| L6 | idem; met de rekentool de rest en een procent bepalen |

## Oefeningen (voorstel)
| Oefening | Voorbeeld | Nu |
|---|---|---|
| Schat de bewerking | 487 + 312 ≈ ▢ (kies 700, 800, 900) | nieuw |
| Is het genoeg? | Je hebt € 20. Brood € 3,85, kaas € 6,20, fruit € 8,90: genoeg? (zonder exact te rekenen) | ◐ |
| Kan dat kloppen? | 49 × 21 = 10 290? | ✔ (in Vraagstukken) |
| Welke manier? | 1 000 − 999 · 3 847 × 692 · 50 × 4: hoofdrekenen, cijferen of rekenmachine? | nieuw |
| Rekenmachine: de rest | 1 000 : 7 = 142,857… → de rest is ▢ (1 000 − 142 × 7 = 6) | nieuw (een rekenmachine in het programma) |

## Leerstof
- **≈ = ongeveer gelijk aan.** Rond eerst af, reken dan.
- **Wanneer schatten:** je hebt geen exact antwoord nodig, of je wil controleren.
- **Controle:** de omgekeerde bewerking (735 − 248 = 487 ↔ 487 + 248 = 735), of een schatting.
- **Rekenmachine en de rest:** neem het gehele deel, vermenigvuldig met de deler, trek af van het deeltal.

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `sr_exact` | rekent exact in plaats van te schatten (te traag, of een "raar" getal) | "Je mag afronden: 500 + 300." |
| `sr_rest_komma` | neemt de decimalen als rest (142,857 → rest 857) | "De rest is wat overblijft: 1 000 − 142 × 7." |

## Gekozen
- (nog niets)

## Open vragen
1. **Een rekenmachine in het programma** (een klein venster met + − × : en een geheugen), alleen bij bepaalde
   oefeningen? **Aanbeveling:** ja, maar later en alleen bij "Rekenmachine"-oefeningen; elders nooit (dan zou het
   hoofdrekenen omzeild worden).
2. **Schat de bewerking** hier of in Hoofdrekenen? **Aanbeveling:** in "Schatten en controleren" (één plaats voor
   schatten), met een nieuwe soort "kaal".

## Fasen
Pas als alles gekozen is.
