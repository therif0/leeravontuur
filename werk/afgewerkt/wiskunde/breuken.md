# Breuken: zoals op papier, en begrijpen in plaats van een truc

**Status:** afgewerkt: A en B gebouwd in W4 · 0.49.0 (therif0/leeravontuur#125), C (breuken leren zien) in 1.20.0 ("actie" voor alles wat geparkeerd
was, 22/12/2026, met de aanbevelingen). Zie [de kaart](../../wiskunde/README.md).

## Waarom (12/11/2026)
- **Een werkblad van school** (ongelijknamige breuken gelijknamig maken, dan optellen of aftrekken): 21 van de 22 juist.
  De fout: 2/3 − 1/9 werd 6/9 **+** 1/9 = 7/9 (opgeteld in plaats van afgetrokken).
- **Bij aftrekken** wisselt hij soms de eerste en de tweede breuk om.
- **In het programma** staat een breuk op één regel (1/2). Op school staat de teller boven een streep en de noemer
  eronder. Dat vond hij moeilijk om te herkennen.
- **Een truc in plaats van begrijpen:** de ontwikkelaar leerde hem een truc, en nu gebruikt hij die zonder te begrijpen wat
  een breuk is.

Het programma heeft de oefening al: Wiskunde › Breuken en procenten › Optellen en aftrekken. Op Normaal (5de) mengt het
gelijknamige met ongelijknamige breuken waarbij de ene noemer een veelvoud is van de andere, zoals op het werkblad.

## A. Breuken zoals op papier (gekozen 12/11)
- **Gestapeld** in de vraag, in het antwoord en in de uitleg na de vraag: teller, streep, noemer.
- **Het antwoord in twee vakjes:** de teller boven, ↓ (of /) naar de noemer onder, zoals op papier. Een vakje links
  voor het gehele getal van een gemengd getal.
- **Het klad blijft op één regel** (5/9): dat is vrij typen.
- Waar: elke breukoefening (Breuken en procenten, ook Procent ↔ breuk). Niet in de lijst op het einde van een reeks
  en niet in het logboek van de ouder (dat zijn samenvattingen).
- Voorbeeld:
  ```
      1     2           ┌───┐
     ─── + ─── =        │ 5 │  ← teller (↓ of / = naar de noemer)
      3     9           ├───┤
                        │ 9 │
                        └───┘
  ```

## B. Twee nieuwe denkfouten bij aftrekken (gekozen 12/11)
- **Plus en min verwisseld:** "Kijk naar het teken: hier moet je aftrekken." (zijn fout op het werkblad)
- **Omgedraaid:** de tweede breuk min de eerste, het antwoord wordt negatief: "Begin bij de eerste breuk."
- Draait hij de breuken alleen in zijn hoofd om en typt hij toch het juiste antwoord, dan kan het programma dat niet
  zien.

## C. Breuken leren zien (gebouwd in 1.20.0)
Doel: dat hij een breuk **ziet** als een deel van een geheel, en zelf ontdekt waarom gelijknamig maken werkt, zodat hij
de truc niet meer nodig heeft. Zoals de klok: iets dat je kan zetten en bekijken.

Wat er al is: de breukbalk (arceren, Herkennen), de balken na het nakijken van een optelling (`model_na`), het
honderdveld (procenten).

**Ideeën** (alles kan in de terminal met halve blokjes, zoals de avatar en de klok):
1. **De breukenmuur:** balken onder elkaar, 1 heel, 1/2, 1/3 … 1/12, allemaal even lang. Hij ziet meteen dat 2/6 even
   lang is als 1/3. Vragen: "Welke breuken zijn even lang als 1/2?"
2. **Zelf verdelen:** een balk van 1/3; hij drukt op een toets en elk stuk wordt in 2 (of 3) gesneden: 1/3 wordt 2/6,
   dan 4/12. Zo ziet hij wat "teller en noemer maal 2" betekent. Dit is precies de stap van het werkblad.
3. **Gelijknamig maken met balken:** 1/3 + 2/9. Hij snijdt de balk van 1/3 tot de stukken even groot zijn als die
   van 2/9 (in 3). Pas dan mag hij optellen: de stukken liggen naast elkaar.
4. **Vergelijken zonder rekenen:** twee balken onder elkaar, welke is langer? Dan pas de vraag "waarom?".
5. **Taart of pizza:** een cirkel in stukken. Mooi, maar in de terminal minder scherp dan een balk; een balk is
   makkelijker om te verdelen en te vergelijken.
6. **Aftrekken als wegnemen:** 2/3 − 1/9: de balk van 2/3 in negenden, dan 1 stukje weg (het verdwijnt). Zo kan plus
   en min niet meer verwisseld worden: je ziet iets bijkomen of weggaan.
7. **"Leg uit"-vragen:** na een juist antwoord soms: "Waarom mag je 1/3 als 3/9 schrijven?" met 3 keuzes. Toont of hij
   begrijpt of een truc gebruikt.
8. **De truc ontmaskeren:** een vraag waar de truc niet werkt of een fout geeft, zodat hij merkt dat begrijpen nodig
   is. (Welke truc leerde de ontwikkelaar hem? Dan kan het programma die herkennen.)

**Gekozen en gebouwd (1.20.0):** een eigen onderwerp, *Breuken › Breuken zien*, vlak na *Herkennen*, meteen met vragen en alleen met balken.
| Vraag | Idee | Vanaf |
|---|---|---|
| Kijk naar de muur: welke breuk is even lang? | 1, 4 | 3de |
| Snijd 1/3 in twaalfden | 2 | 3de |
| 1/3 + 2/9 of 2/3 − 1/9: snijd tot alle stukken even groot zijn; dan verschijnt de uitkomst | 3, 6 | 5de (beide balken snijden: 6de) |
| Waarom? Twee balken en 3 of 4 redenen; de foute redenen zijn trucs en misverstanden | 4, 7, 8 | 4de |

- **Taart of pizza** (idee 5) niet: een balk is in een terminal scherper.
- **Een truc herkennen** (idee 8) zit in de foute keuzes: "er komt boven en onder evenveel bij" en "grotere getallen, dus een grotere breuk". Beide
  krijgen hun eigen uitleg en staan in het rapport.
