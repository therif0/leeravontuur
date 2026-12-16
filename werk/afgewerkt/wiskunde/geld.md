# Geld: betalen, teruggeven, prijzen, winst en verlies

**Status:** gebouwd in 0.50.0 (W5), volgens de kaart [wiskunde/README.md](../../wiskunde/README.md) (de keuzes en afwijkingen staan daar). Wat niet op de computer kan, is geschrapt; de L1–L2-stukken komen na de demo.
Hieronder het oorspronkelijke voorstel (idee, uit het leerplan Op.stap).
**Vak › domein:** Wiskunde › Tijd, geld en snelheid › Geld (bestaat) · **Leerjaren:** L1–L6 · **Op.stap:** Meten en
metend rekenen › Geld (begripsvorming, maateenheden, berekeningen met geld) · **Minimumdoelen:** 4-2.3.x (alle munten
en biljetten; 1 € = 100 cent; tot op 1 cent betalen en teruggeven; totaalprijs), 6-2.3.x (inkoop, verkoop, winst,
verlies, korting)

## Waarom
✔ `wiskunde.eenheden.geld`: euro ↔ cent, wisselgeld, samen. Nog niet:
- **een bedrag samenstellen met munten en biljetten** ("betaal € 37,45 met zo weinig mogelijk stukken");
- **de waarde van elk biljet en elke munt** (L1: 5, 10, 20 €, 1 en 2 €; tot L4 alle);
- **inkoopprijs, verkoopprijs, winst, verlies, korting** (L5) en hun **percentages** (L6); + intrest;
- **inschatten** ("heb ik genoeg met € 20?").

## Wat het kind moet kennen en kunnen
| Leerjaar | Munten en biljetten | Kunnen |
|---|---|---|
| L1 | 5, 10, 20 €; 1 en 2 € | tot op 1 € betalen, wisselen, teruggeven; totaalprijs met ronde prijzen |
| L2 | + 50 en 100 €; 50 cent | 1 € = 100 cent; tot op 50 cent |
| L3 | + 200 € | bedrag samenstellen; eurocent |
| L4 | + 20, 10, 5 cent (alle) | tot op 1 cent betalen, wisselen, teruggeven, inschatten; totaalprijs; + zo weinig mogelijk stukken |
| L5 | – | inkoop, verkoop, winst, verlies, oude/nieuwe prijs, korting: 2 van 3 gegeven |
| L6 | – | idem met percentages (winst-, verlies-, kortingpercentage); + kapitaal en intrest |

## Oefeningen (voorstel)
| Oefening | Voorbeeld | Nu |
|---|---|---|
| Wisselgeld | je betaalt € 20 voor € 13,65 | ✔ |
| Samenstellen | leg € 37,45 met de munten en biljetten (een beurs met knoppen) | nieuw |
| Zo weinig mogelijk stukken (+) | teruggeven op € 50 voor € 32,80 | nieuw |
| Winst en verlies | inkoop € 120, verkoop € 150: winst ▢ | nieuw |
| Winstpercentage | idem: ▢ % winst | nieuw (L6) |
| Genoeg? | zie Schattend rekenen | nieuw |

## Leerstof
- **Munten:** 1, 2, 5, 10, 20, 50 cent, 1 €, 2 €. **Biljetten:** 5, 10, 20, 50, 100, 200 €.
- **1 € = 100 cent**; € 3,05 = 3 euro en 5 cent.
- **Teruggeven:** tel op van de prijs naar wat je kreeg (€ 13,65 → 14 → 20: 0,35 + 6 = € 6,35).
- **Verkoopprijs = inkoopprijs + winst** (of − verlies). **Nieuwe prijs = oude prijs − korting.**

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `gd_cent_komma` | € 3,5 = 3 euro 5 cent | "0,5 € = 50 cent." |
| `gd_winst_verlies` | rekent winst als verkoop lager is | "Je verkoopt goedkoper dan je kocht: dat is verlies." |

## Gekozen
- (nog niets)

## Open vragen
1. **De beurs** (munten en biljetten met een knop of klik): een nieuw invoer-object. **Aanbeveling:** ja, ook voor
   L1–L3; tekens zoals [2€] [50c], geen afbeeldingen.
2. **Winst, verlies, korting** hier of in Korting en btw? **Aanbeveling:** hier; Korting en btw blijft voor procenten.

## Fasen
Pas als alles gekozen is.
