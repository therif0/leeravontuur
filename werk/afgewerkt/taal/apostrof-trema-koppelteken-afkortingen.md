# Apostrof, trema, koppelteken, accent en afkortingen

**Status:** afgewerkt: gebouwd in T4 · 0.58.0 (therif0/leeravontuur#140). Uit het leerplan Op.stap; de keuzes staan in
`docs/taal.md` en op [de kaart van Taal](../../taal/README.md).
**Vak › domein:** Taal › Spelling (grijs) · **Leerjaren:** L5–L6 · **Op.stap:** Schrijven › Correct schrijven › woorden
met koppelteken, apostrof, trema en accent; afkortingen, letterwoorden en initiaalwoorden; Taalsysteem › Spelling ·
**Minimumdoelen:** 6-1.2.4, 6-1.4.5

## Waarom
De kleine tekens van de spelling. Op.stap: L5 de apostrof voor bezit (*Mila's jas*) en bij
samentrekking (*'s morgens, zo'n*), het accent; L6 trema, koppelteken, afkortingen, initiaal- en letterwoorden.

## Wat het kind moet kennen en kunnen
| Leerjaar | Kunnen |
|---|---|
| L5 | **apostrof** bij bezit (*Mila's jas, oma's tuin*) en bij weglating (*'s avonds, zo'n, m'n*); **accent** (*café, één, hé*) |
| L6 | **trema** (*ruïne, België, ideeën*); **koppelteken** (*zee-egel, Oost-Vlaanderen, auto-ongeluk*); **afkortingen** (*bv., enz., blz.*), **initiaalwoorden** (*tv, wc, vrt*), **letterwoorden** (*NAVO, aids*) |

## Oefeningen (voorstel)
| Oefening | Voorbeeld |
|---|---|
| Apostrof of niet? | de fiets van Mila = Mila ▢ fiets (*Mila's*) · van Bram = *Brams* |
| Trema of koppelteken? | zee + egel → ▢ · ruine → ▢ |
| Afkorting | bijvoorbeeld → ▢ · en zovoort → ▢ |
| Accent | Ik heb (een · één) broer, niet twee. |

## Leerstof
- **Bezit:** -s eraan (*Brams fiets*); na a, i, o, u, y een apostrof (*Mila's*); na een s-klank alleen een apostrof
  (*Kees' fiets*).
- **Trema** als twee klinkers anders samen gelezen zouden worden: *ruïne* (niet "ruine"), *België*.
- **Koppelteken** bij samenstellingen met klinkerbotsing (*zee-egel*) en bij samengestelde aardrijkskundige namen
  (*Oost-Vlaanderen*).
- **Afkorting** met een punt (*bv.*); initiaalwoord zonder punten (*tv*); letterwoord lees je als een woord (*NAVO*).
- **Accent** om klemtoon of uitspraak te tonen: *één* (het getal), *café*.

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `ap_overal` | *Bram's fiets* | "Na een gewone medeklinker: zonder apostrof. Brams fiets." |
| `tr_koppel` | *zeeëgel* | "Bij een samenstelling: een koppelteken. Zee-egel." |

## Gekozen
- (de ontwikkelaar 12/12/2026) één onderwerp "Trema, apostrof, koppelteken" met ook het accent (kiezen, 5de) en de afkortingen (typen, 6de); trema en accent altijd kiezen (vraag 8).

## Open vragen
1. **Accenten typen** in de terminal: niet elk toetsenbord heeft é. **Aanbeveling:** meerkeuze voor woorden met een
   accent of trema; typen alleen waar het teken niet nodig is. (`terminal/tekens.py` zet accenten in ASCII-modus om
   naar gewone letters: dan werkt deze oefening niet in ASCII-modus.)

## Fasen
Pas als alles gekozen is.
