# Massa: wegen, herleiden, ton, bruto, netto, tarra

**Status:** gebouwd in 0.50.0 (W5), volgens de kaart [wiskunde/README.md](../../wiskunde/README.md) (de keuzes en afwijkingen staan daar). Wat niet op de computer kan, is geschrapt; de L1–L2-stukken komen na de demo.
Hieronder het oorspronkelijke voorstel (idee, uit het leerplan Op.stap).
**Vak › domein:** Wiskunde › Meten › Massa (bestaat) · **Leerjaren:** L1–L6 · **Op.stap:** Meten en metend rekenen ›
Massa (begrippen, maateenheden, meten met standaardmaten, herleidingen, samengestelde grootheden) ·
**Minimumdoelen:** 4-2.3.x (kg tot g; wegen tot op 0,01 kg), 6-2.3.x (ton, dg, cg, mg; 1 l water = 1 dm³ = 1 kg;
bruto, netto, tarra)

## Waarom
✔ Massa in de eenhedentabel. Nog niet:
- **ton** en **mg** (L5) met hun grootteorde ("een auto weegt ongeveer 1 ton");
- **bruto, netto, tarra** (L5–L6): 2 van de 3 gegeven, de derde berekenen;
- **massa ↔ inhoud** (L6): 1 l water = 1 dm³ = 1 kg; + massadichtheid (kg/dm³);
- **referentiematen** en schatten ("een pak suiker = 1 kg"); massa heet in het dagelijks leven "gewicht";
- **massa hangt niet alleen af van de grootte** (een grote ballon is lichter dan een kleine steen; L2).

## Wat het kind moet kennen en kunnen
| Leerjaar | Eenheden | Kunnen |
|---|---|---|
| L1 | kg; balans, weegschaal | wegen tot op 1 kg; schatten met referentiematen |
| L2 | – | massa ≠ grootte |
| L3 | + hg, dag, g | wegen tot op 100 g; herleiden tot 1 000 |
| L4 | – | wegen tot op 1 g, afwegen tot op 0,01 kg; herleiden tot 10 000 en tot 1 h |
| L5 | + dg, cg, mg; ton | grootteorde van mg en ton; bruto, netto, tarra |
| L6 | kg/dm³, g/cm³ | herleiden ook met inhoud en volume; 1 l water = 1 kg; + massadichtheid |

## Oefeningen (voorstel)
| Oefening | Voorbeeld | Nu |
|---|---|---|
| Herleiden | 2,5 t = ▢ kg · 450 mg = ▢ g | ◐ (zonder t en mg) |
| Weegschaal aflezen | een wijzer tussen 1 kg en 2 kg, 10 streepjes: ▢ kg | nieuw |
| Bruto, netto, tarra | bruto 1,25 kg, tarra 150 g → netto ▢ g | nieuw |
| Grootteorde | een olifant: 5 t, 50 kg, 500 g | nieuw |
| Water | een fles van 1,5 l water weegt ongeveer ▢ kg | nieuw (L6) |

## Leerstof
- **kg hg dag g dg cg mg**: elke stap × 10. **1 t = 1 000 kg.**
- **Bruto = netto + tarra** (tarra = de verpakking).
- **1 l water = 1 dm³ = 1 kg.**
- **Referentiematen:** een appel ± 150 g, een pak suiker 1 kg, een fiets ± 15 kg, een auto ± 1 t.

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `ms_netto_bruto` | netto = bruto + tarra | "Netto is wat er in zit, zonder de verpakking: bruto − tarra." |
| `ms_ton_100` | 1 t = 100 kg | "1 ton = 1 000 kg." |

## Gekozen
- (nog niets)

## Open vragen
1. **t en mg in de eenhedentabel** (t is geen kolom: 1 t = 1 000 kg). **Aanbeveling:** t als aparte stap vóór kg in
   de tabel tonen.
2. **Bruto, netto, tarra** hier of als vraagstukstructuur? **Aanbeveling:** beide: een soort hier, en de structuur
   `bruto_netto` in Vraagstukken (L5–L6).

## Fasen
Pas als alles gekozen is.
