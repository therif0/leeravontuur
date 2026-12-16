# Tijdsduur, kalender en jaartallen

**Status:** gebouwd in 0.50.0 (W5), volgens de kaart [wiskunde/README.md](../../wiskunde/README.md) (de keuzes en afwijkingen staan daar). Wat niet op de computer kan, is geschrapt; de L1–L2-stukken komen na de demo.
Hieronder het oorspronkelijke voorstel (idee, uit het leerplan Op.stap).
**Vak › domein:** Wiskunde › Tijd, geld en snelheid › Tijd (bestaat) · **Leerjaren:** L1–L6 · **Op.stap:** Meten en
metend rekenen › Tijdstip en tijdsduur (tijdsduur, tijdstip: kalender, begrippen) · **Minimumdoelen:** 4-2.3.x (uur,
minuut, seconde; maanden, datums, schrikkeljaar; tijdsduur in dagen, maanden, jaren, uren en minuten), 6-2.3.x
(trimester, semester, decennium, eeuw, millennium; jaartal in een eeuw; tijdsduur in u, min, s) · **Zie ook:**
[rekentaal.md](../../wiskunde/rekentaal.md) (het sprongenschema, "ongeveer": een maand ≈ 30 dagen)

## Waarom
✔ `wiskunde.eenheden.tijd`: omrekenen, tijdsduur, eindtijd. Nog niet:
- de **kalender**: dagen van de week, maanden, aantal dagen per maand, datum lezen en noteren, schrikkeljaar;
- **tijdsduur in dagen, maanden, jaren** "van … tot en met …" (L4: van 3 maart tot en met 10 maart = 8 dagen);
- **trimester, semester, decennium, eeuw, millennium** en **een jaartal in een eeuw situeren** (L5: 1830 ligt in de
  19de eeuw);
- **eergisteren, overmorgen, weekend, weekdag** (L1).

## Wat het kind moet kennen en kunnen
| Leerjaar | Kennen | Kunnen |
|---|---|---|
| L1 | dagen van de week in volgorde; 1 dag = 24 uur; gisteren, eergisteren, overmorgen | een dag- en weekkalender gebruiken; welke activiteit duurt het langst |
| L2 | maanden; aantal dagen per maand; 1 uur = 60 min, half uur = 30 min | datum lezen en noteren; tijdsduur in dagen (< 1 week) |
| L3 | kwartier = 15 min; 1 jaar = 365 dagen; schrikkeljaar | tijdsduur in dagen |
| L4 | 1 min = 60 s; chronometer | tijdsduur in dagen, maanden, jaren (van … tot en met …); in uren en minuten |
| L5 | trimester, semester, decennium, eeuw, millennium | jaartal in een eeuw; tijdsduur in u, min, s |
| L6 | idem | idem |

## Oefeningen (voorstel)
| Oefening | Voorbeeld | Nu |
|---|---|---|
| Omrekenen | 135 min = ▢ u ▢ min | ✔ |
| Hoe lang duurt het? | 9:45 tot 11:20 | ✔ |
| Kalender | Welke dag is het 3 dagen na vrijdag? · Hoeveel dagen heeft april? | nieuw |
| Van … tot en met … | van 26 juni tot en met 3 juli: ▢ dagen | nieuw |
| Datum noteren | de vijfde mei 2027 = ▢/▢/▢ | nieuw |
| Welke eeuw? | 1302 ligt in de ▢de eeuw | nieuw |
| Schrikkeljaar | Is 2028 een schrikkeljaar? | nieuw |

## Leerstof
- **Maanden met 31 dagen:** tel op je knokkels (een knokkel = 31, een dal = 30, februari 28 of 29).
- **Schrikkeljaar:** het jaartal is deelbaar door 4 (februari heeft 29 dagen). (Eeuwjaren: alleen als ze deelbaar zijn
  door 400; dat is extra.)
- **Tot en met:** tel de laatste dag mee (3 tot en met 10 maart = 8 dagen).
- **Eeuw:** 1301–1400 is de 14de eeuw: de eeuw is het honderdtal + 1.
- **Decennium** = 10 jaar, **eeuw** = 100, **millennium** = 1 000; **trimester** = 3 maanden, **semester** = 6.

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `td_tot_en_met` | 3 t.e.m. 10 maart = 7 | "Tot en met: de laatste dag telt mee." |
| `td_eeuw` | 1830 → 18de eeuw | "1801 tot 1900 is de 19de eeuw." |
| `td_100_min` | 1 u 30 min = 130 min | "1 uur = 60 minuten: 90." (bestaat al) |

## Gekozen
- (nog niets)

## Open vragen
1. **Kalender als nieuw onderwerp** "Kalender" in Tijd, geld en snelheid (dan 5 onderwerpen). **Aanbeveling:** ja.
2. **Eeuwen en jaartallen** zijn ook geschiedenis (later een vak?). **Aanbeveling:** hier, in Kalender.

## Fasen
Pas als alles gekozen is.
