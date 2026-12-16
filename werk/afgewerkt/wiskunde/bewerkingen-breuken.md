# Bewerkingen met breuken: optellen, aftrekken, vermenigvuldigen, delen

**Status:** gebouwd tot en met 0.54.0 (W9), volgens de kaart [wiskunde/README.md](../../wiskunde/README.md) (de keuzes en afwijkingen staan daar). Wat niet op de computer kan, is geschrapt; de L1–L2-stukken komen na de demo.
**Vak › domein:** Wiskunde › Breuken en procenten (Optellen en aftrekken, Breuk van een getal bestaan) ·
**Leerjaren:** L4–L6 · **Op.stap:** Bewerkingen › Bewerkingen met breuken en procenten (basisregels, schematische
voorstellingen, breuk van een getal, bewerkingen met omzetten) · **Minimumdoelen:** 4-2.2.x (gelijknamig ±; breuk van
een getal, noemer tot 20), 6-2.2.x (ongelijknamig ±; × en : breuken, noemer tot 100) · **Zie ook:**
[breuken.md](../../wiskunde/breuken.md) (gestapelde breuken, denkfouten bij aftrekken)

## Waarom
✔ Optellen en aftrekken (gelijknamig vanaf L4, ongelijknamig L5, gemengd L6) en Breuk van een getal (× natuurlijk
getal in L5, × breuk en : natuurlijk getal in L6) bestaan. Vergeleken met Op.stap:
- **ongelijknamig ± al in L4** (noemer tot 20);
- **breuk × breuk in L5** (de app: L6) en **breuk : breuk in L6** (de app: m1), met een natuurlijk getal als quotiënt;
- **een schema** voor elke strategie (strook of rooster): Op.stap wil dat het kind het schema kent, niet alleen de regel;
- **de drie basisregels** samen kennen (L6);
- **kommagetallen × en : door ze om te zetten naar breuken** (L5–L6: 0,25 × 36 = 1/4 × 36).

## Wat het kind moet kennen en kunnen
| Leerjaar | Kunnen | Schema |
|---|---|---|
| L4 | gelijk- en ongelijknamige breuken ± (noemer ≤ 20); breuk van een getal | strook voor ± |
| L5 | idem; (oneigenlijke) breuken × (noemer ≤ 100); natuurlijk getal × breuk, breuk × breuk; 'van' = 'maal' | rooster voor breuk × breuk |
| L6 | idem; breuken : (noemer ≤ 100): breuk : natuurlijk getal, natuurlijk getal : breuk, breuk : breuk; de 3 basisregels | strook "hoeveel keer past 1/4 in 3?" |

## Oefeningen (voorstel)
| Oefening | Voorbeeld | Nu |
|---|---|---|
| ± gelijk/ongelijknamig | 2/3 − 1/9 | ✔ (L4: alleen gelijknamig) |
| Breuk van een getal | 3/4 van 28 | ✔ |
| Breuk × breuk met rooster | 2/3 × 3/4: kleur het rooster | nieuw |
| Delen met de strook | 3 : 1/4 = ▢ (hoeveel kwartjes in 3?) | nieuw (L6) |
| Kommagetal als breuk | 0,25 × 36 = 1/4 × 36 = ▢ | nieuw |
| Welke regel? | 2/5 + 1/3: "noemers gelijk maken", "teller × teller", "omkeren en vermenigvuldigen" | nieuw |

## Leerstof
1. **Optellen en aftrekken:** maak de noemers gelijk (kgv), tel of trek de tellers, vereenvoudig.
2. **Vermenigvuldigen:** teller × teller, noemer × noemer (2/3 × 3/4 = 6/12 = 1/2).
3. **Delen:** vermenigvuldig met de omgekeerde breuk (3 : 1/4 = 3 × 4 = 12).
- **'van' = 'maal':** 3/4 van 28 = 3/4 × 28 = 21.

## Denkfouten
De diagnose kent al fouten bij ± (noemers optellen). breuken.md voegt "plus en min verwisseld" en "omgedraaid" toe. Nieuw:
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `bw_maal_gelijknamig` | maakt eerst gelijknamig bij × (mag, maar onnodig) en vergist zich | "Bij maal mag je meteen teller × teller en noemer × noemer." |
| `bw_delen_niet_omkeren` | 3 : 1/4 = 3/4 | "Hoeveel keer past een kwart in 3? Dat is meer dan 3." |

## Gekozen
- (nog niets)

## Open vragen
1. **Leerlijn naar Op.stap schuiven** (ongelijknamig in L4, breuk × breuk in L5, breuk : breuk in L6)? **Aanbeveling:**
   ja, in wiskunde v2, samen met breuken.md.
2. **Rooster en strook** in de terminal: met halve blokjes zoals de breukbalk. **Aanbeveling:** eerst de strook (bestaat
   al), het rooster als tweede stap.

## Fasen
Pas als alles gekozen is.
