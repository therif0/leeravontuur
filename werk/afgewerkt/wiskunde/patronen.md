# Patronen en rijen: getallen en figuren

**Status:** gebouwd tot en met 0.54.0 (W9), volgens de kaart [wiskunde/README.md](../../wiskunde/README.md) (de keuzes en afwijkingen staan daar). Wat niet op de computer kan, is geschrapt; de L1–L2-stukken komen na de demo.
**Vak › domein:** Wiskunde › Getallen (nieuw onderwerp) · **Leerjaren:** L1–L6 · **Op.stap:** Getallenkennis ›
Natuurlijke getallen › Patronen (L2+–L4+) en "orde, regelmaat, verbanden en patronen tussen getallen" (L5, L6);
Meetkunde › Vormleer › Patronen · **Minimumdoel:** 6-2.1.x (patronen herkennen, beschrijven, verderzetten)

## Waarom
In L5 en L6 is patronen herkennen, beschrijven, verderzetten en **opvullen** een gewoon doel (G), daarvoor een
uitdaging (+). In de meetkunde komen patronen van figuren al vanaf de kleuterschool. Het programma heeft geen enkele
reeks-oefening. Het past ook bij de rekenpuzzels uit `docs/koers.md`.

## Wat het kind moet kennen en kunnen
| Leerjaar | Getallen | Figuren |
|---|---|---|
| L1–L2 | + rijen met een vaste sprong (+2, +5, +10) | herhalende patronen (▲●▲●) verderzetten |
| L3–L4 | + rijen met +, −, × (2, 4, 8, 16) | patronen met 2 kenmerken (kleur en vorm) |
| L5–L6 | G: patronen herkennen, beschrijven, maken, verderzetten, opvullen (ook een gat in het midden); kwadraten, driehoeksgetallen, wisselende sprong (+1, +2, +3) | groeipatronen (1, 3, 5 blokjes) en de regel beschrijven |

## Oefeningen (voorstel)
| Oefening | Voorbeeld |
|---|---|
| Zet verder | 3, 7, 11, 15, ▢ |
| Vul het gat | 2, 6, ▢, 54, 162 |
| Wat is de regel? | 1, 4, 9, 16, 25: kies "telkens + 3", "de getallen maal zichzelf", "telkens × 2" |
| Figurenpatroon | ■□□■□□■ ▢ (blokjes in de terminal) |
| Groeipatroon | figuur 1 heeft 3 stokjes, figuur 2 heeft 5, figuur 3 heeft 7: hoeveel heeft figuur 10? |

## Leerstof
- **Zoek het verschil** tussen 2 buren. Is het altijd hetzelfde: + of −. Wordt het groter en groter: misschien × .
- **Kijk ook naar het verschil van de verschillen** (1, 2, 4, 7, 11: +1, +2, +3, +4).
- **Een groeipatroon:** wat komt er telkens bij? Figuur 10 = begin + 9 × wat erbij komt.

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `pt_eerste_sprong` | gebruikt alleen de eerste sprong bij een wisselende rij | "Kijk naar alle sprongen: worden ze groter?" |
| `pt_plus_ipv_maal` | 2, 6, 18 → 30 (+12) | "Van 2 naar 6 is +4, van 6 naar 18 is +12: dat is telkens × 3." |
| `pt_figuur_tellen` | figuur 10 = 10 × 3 | "Figuur 1 heeft 3, daarna komen er telkens 2 bij." |

## Gekozen
- (nog niets)

## Open vragen
1. **Waar in het menu:** Getallen (Patronen) of bij de rekenpuzzels later? **Aanbeveling:** een onderwerp
   "Patronen" in Getallen; de rekenpuzzels krijgen later een eigen bestand.
2. **Figurenpatronen** met kleur zijn lastig in het kleurenblindthema. **Aanbeveling:** alleen vormen (■ □ ▲ ●), nooit
   alleen kleur.

## Fasen
Pas als alles gekozen is.
