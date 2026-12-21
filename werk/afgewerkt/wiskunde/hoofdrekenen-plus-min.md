# Hoofdrekenen: optellen en aftrekken tot 10 000 en met kommagetallen

**Status:** gebouwd in 0.47.0–0.48.0 (W2–W3), volgens de kaart [wiskunde/README.md](../../wiskunde/README.md) (de keuzes en afwijkingen staan daar). Wat niet op de computer kan, is geschrapt; de L1–L2-stukken komen na de demo.
Hieronder het oorspronkelijke voorstel (idee, uit het leerplan Op.stap).
**Vak › domein:** Wiskunde › Hoofdrekenen › Optellen en aftrekken (bestaat) · **Leerjaren:** L3–L6 · **Op.stap:**
Bewerkingen › Hoofdrekenen: standaardprocedures (tot 1 000, tot 10 000 met eindnullen, decimale getallen); handig
rekenen; flexibel rekenen · **Minimumdoelen:** 4-2.2.x, 6-2.2.x

## Waarom
✔ `wiskunde.hoofdrekenen.plusmin` (L3 tot 100, L4 1 000, L5 10 000, L6 met 2 decimalen) en snelrekenen bestaan. De
leerlijn van L3 blijft onder Op.stap (tot 1 000). Wat ontbreekt:
- de **vaste types** met hun denkstap: H ± H, HTE ± H, HTE ± T (met brug over het honderdtal), HTE ± HTE door de
  **tweede term te splitsen in opeenvolgende rangen**;
- **aftrekken door aanvullend optellen** (L4: 1 003 − 998: tel op van 998 naar 1 003);
- **kommagetallen tot op 1 d** (L5–L6; nu tot 2 decimalen in L6);
- **een handige methode kiezen en zeggen waarom** (L4–L6: "flexibel rekenen").

## Wat het kind moet kennen en kunnen
| Leerjaar | Bereik | Typisch |
|---|---|---|
| L3 | tot 1 000 | 600 + 300 · 457 + 300 · 457 + 60 (brug) · 457 + 286 = 457 + 200 + 80 + 6; analogie met sommen tot 20 |
| L4 | tot 1 000 en grotere getallen met eindnullen (4 500 + 3 800); kommagetallen tot 1 h | splitsen in opeenvolgende rangen; aanvullend optellen; compenseren (+ 99 = + 100 − 1) |
| L5 | tot 10 000; kommagetallen tot 1 d | idem; een methode kiezen en verantwoorden |
| L6 | idem | idem (herhaling) |

## Oefeningen (voorstel)
| Oefening | Voorbeeld | Nu |
|---|---|---|
| Uit het hoofd | 3 457 + 2 300 | ✔ |
| Met tussenstappen | 457 + 286 → 457 + 200 = ▢ → + 80 = ▢ → + 6 = ▢ | nieuw (stappenhulp) |
| Aanvullend optellen | 1 003 − 996 = ▢ (de getallenas tussen 996 en 1 003) | nieuw |
| Welke manier is handig? | 2 000 − 1 998: kies "splitsen", "aanvullen", "cijferen" | nieuw |
| Kommagetallen | 4,25 + 3,8 · 7 − 2,365 | ◐ |

## Leerstof
- **Splits de tweede term** in H, T, E en tel ze een voor een bij.
- **Liggen de getallen dicht bij elkaar? Vul aan:** 1 003 − 996: van 996 naar 1 000 is 4, naar 1 003 is nog 3 → 7.
- **Kommagetallen:** tel eenheden bij eenheden, tienden bij tienden (4,25 + 3,8: 4 + 3 = 7, 0,25 + 0,8 = 1,05 → 8,05).
- **Zo kies je:** dichtbij elkaar → aanvullen; bijna een rond getal → compenseren; anders splitsen; heel moeilijk → cijferen.

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `hr_komma_rechts` | 4,25 + 3,8 = 4,63 (de cijfers rechts uitlijnen) | "Tienden bij tienden: 0,8 = 0,80." |
| `hr_aftrekken_omgedraaid` | 1 003 − 996 = 1 993 of 13 | "Liggen ze dicht bij elkaar? Tel op van 996 naar 1 003." |

## Gekozen
- (nog niets)

## Open vragen
1. **L3 terug naar 1 000** zoals Op.stap (nu: tot 100 in L3)? Dat is een fout in de leerlijn, geen nieuwe functie.
   **Aanbeveling:** ja, in wiskunde v2 (wiskunde is niet meer bevroren sinds 7/12: de ontwikkelaar kiest wanneer).
2. **"Welke manier is handig?"** als meerkeuzevraag na het antwoord, zoals de "leg uit"-vragen in breuken.md.
   **Aanbeveling:** ja, af en toe (1 op 5), zonder punten te verliezen.

## Fasen
Pas als alles gekozen is.
