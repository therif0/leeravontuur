# Cijferen: onder elkaar optellen, aftrekken, vermenigvuldigen, delen

**Status:** gebouwd tot en met 0.53.0 (W8), volgens de kaart [wiskunde/README.md](../../wiskunde/README.md) (de keuzes en afwijkingen staan daar). Wat niet op de computer kan, is geschrapt; de L1–L2-stukken komen na de demo.
**Vak › domein:** Wiskunde › Cijferen (4 onderwerpen bestaan) · **Leerjaren:** L3–L6 · **Op.stap:** Bewerkingen ›
Andere rekenwijzen › Cijferen · **Minimumdoelen:** 4-2.2.x (+ en − tot 10 000), 6-2.2.x (× en : met vermenigvuldiger
en deler (T)E)

## Waarom
✔ Optellen, aftrekken, vermenigvuldigen en de staartdeling bestaan, met kolommen en hulp. Vergeleken met Op.stap:
- Op.stap begint × en : **onder elkaar pas in L4**, met een **deler en vermenigvuldiger van één cijfer** (E); in L5–L6
  **(T)E**, getallen tot 10 000. De app geeft × al in L3 (2 × 1 cijfer) en deelt in L5 met 2 cijfers: dat past.
- **Kommagetallen cijferen** is in Op.stap alleen voor + en − ; × en : met kommagetallen is een +doel (L6). De app
  heeft decimalen bij alle vier vanaf L4–L5.
- **Controle**: de omgekeerde bewerking, een schatting, + de negenproef.
- Inzicht: **waarom** je leent en onthoudt (plaatswaarde).

## Wat het kind moet kennen en kunnen
| Leerjaar | + en − | × | : |
|---|---|---|---|
| L3 | tot 1 000 | – | – |
| L4 | tot 10 000 | tot 1 000, vermenigvuldiger E | tot 1 000, deler E |
| L5 | (getallen tot 10 000, rekentool tot 1 000 000) | tot 10 000, vermenigvuldiger (T)E | deler (T)E |
| L6 | idem | idem; + kommagetallen | idem; + kommagetallen |

## Oefeningen (voorstel)
| Oefening | Voorbeeld | Nu |
|---|---|---|
| Onder elkaar | 4 507 − 2 869 | ✔ |
| Schat eerst | ≈ 4 500 − 2 900 = 1 600, dan cijferen | nieuw (verbinden met Schattend rekenen) |
| Controleer met de omgekeerde bewerking | 1 638 + 2 869 = ? | nieuw |
| Waar zit de fout? | een uitgewerkte aftrekking met een leenfout (zoals Speurneus) | nieuw |

## Leerstof
- **Rechts beginnen**, kolom per kolom: E onder E, T onder T; bij kommagetallen **komma onder komma**.
- **Onthouden** (10 E = 1 T) en **lenen** (1 T = 10 E): plaatswaarde.
- **Staartdeling:** delen, vermenigvuldigen, aftrekken, bijhalen (DVAB).
- **Controle:** schat vooraf; doe de omgekeerde bewerking.

## Denkfouten
De diagnose van Cijferen heeft al eigen codes (lenen vergeten, kleinste van grootste …). Nieuw:
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `cf_schatting_ver` | antwoord ligt ver van de schatting | "Je schatte 1 600. Kan 2 638 kloppen?" |

## Gekozen
- (nog niets)

## Open vragen
1. **Kommagetallen bij × en :** (een +doel in Op.stap) laten zoals nu? **Aanbeveling:** laten, maar alleen op Normaal
   en hoger vanaf L5.
2. **"Waar zit de fout?"** in Cijferen (zoals Speurneus bij Vraagstukken). **Aanbeveling:** ja, één nieuw onderwerp
   "Foutenjager" voor alle vier de bewerkingen.
3. De gevonden fout in `structuur.md` (de tip zegt "Druk ?", de hulptoets is F1) hoort niet hier: melden aan de ontwikkelaar.

## Fasen
Pas als alles gekozen is.
