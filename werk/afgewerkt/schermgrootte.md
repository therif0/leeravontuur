# Schermgrootte: bij het opstarten helpen om de beste grootte te kiezen

**Status:** gebouwd (0.44.0–0.44.1, samengevoegd 8/12/2026: therif0/leeravontuur#110, #111). Release v0.44.0.
- **0.44.0:** het scherm Venster bij het opstarten (onder 120×40), de maten op één plaats (`kern/schermmaat.py`).
- **0.44.1:** elke melding van Oplossen helemaal in het vak Klad (#102). Afwijking van het plan: op een smal venster
  staat het klad in elke stap onder Vraag (anders paste de lange melding na een fout antwoord in stap 1 nergens).
  Gevolg: op 80×24 geen spiekbrief in stap 1 en 2. De ontwikkelaar voegde het zo samen (variant A).
- Na 0.44.1 nog afgekapt (gemeten): de hint bij Vraagstukken op elke grootte (2 regels), de melding bij Taal en bij
  een gewone vraag alleen op 80×24. De ontwikkelaar beslist of de hint meer regels krijgt.

## Waarom
De ontwikkelaar testte Vraagstukken › Oplossen op 80×24: de melding ("! Dit kan ik niet lezen. Kijk je getallen en tekens
na.") en de hint eten de plaats op in het vak Vraag, en een lange melding valt na 2 regels weg (issue #102). Op een
groter venster gebeurt dat minder. De schermen groeien mee tot **120×40** (`GRENS_B, GRENS_H` in
`terminal/indeling.py`); daarboven blijft het blok zo groot en staat het in het midden.

## Gekozen (de ontwikkelaar, 8/12)
- **Het minimum niet verhogen.** In de plaats: bij het opstarten een scherm **Venster** dat de grootte van nu toont
  (live, terwijl je de rand sleept), met per maat wat dat betekent. **Alleen als het venster niet 120×40 (of groter)
  is**; op 120×40 start het programma gewoon.
- De tekst bij 120×40: **"Optimale grootte. Beste ervaring."**
- Een hulpje om te meten tijdens het overleg: `venstermaat.py` (niet in de repo).
- **Alleen bij het opstarten**, **vóór het titelscherm** (het eerste wat je ziet). Tijdens het oefenen niet: de vakken
  passen zich al aan.
- **Wordt het 120×40 terwijl het scherm openstaat:** "✔ Zo is het goed!", en Enter = verder (niet vanzelf).
- **Geen toets "niet meer tonen":** "we zijn in 2026", elke computer haalt 120×40.
- **#102 samen, maar anders dan de keuzes in de issue:** elke melding van Oplossen (ook "Dit kan ik niet lezen.")
  komt **helemaal in het vak Klad**, niet meer in Vraag. Zo blijft Vraag rustig, zeker op de optimale grootte. De
  korte hint (de toetsen) blijft in Vraag. De Speurneus en Schatten hebben geen klad: hun melding blijft in Vraag.

## Gemeten (8/12, `main` 4c6fffc)
Alle schermtests (375 tests, ±31 700 beelden) gespeeld op elke grootte. Geteld: hoe vaak een tekst afgekapt wordt
(tekenbeurten, niet verschillende teksten) en waar het klad staat.

| Waar valt tekst weg | 80×24 | 100×30 | 120×30 | 120×40 |
|---|---|---|---|---|
| Taal: de melding (`taalvakken`) | 33 | 0 | 0 | 0 |
| Gewone vraag: melding en kop (`vraag_gewoon`) | 13 | 0 | 0 | 0 |
| Vraagstukken: de melding (`vraagstukvakken`) | 22 | 16 | 16 | 16 |
| Vraagstukken: de hint (`vraagstukvakken`) | 300 | 220 | 300 | 300 |
| **Het klad onder de vraag** (geen kolom) | 2 183 beelden | 2 183 | 0 | 0 |

Wat dat zegt:
1. **Vanaf 100×30** valt bij Taal en bij een gewone vraag niets meer weg.
2. **Vraagstukken kappen af op elke grootte, ook op 120×40:** het vak Vraag blijft daar even breed (de extra
   breedte gaat naar het klad) en de grens van 2 regels staat vast. Dat is #102, niet de grootte. Zolang #102 niet
   opgelost is, klopt "Beste ervaring" bij Vraagstukken niet helemaal.
3. **Vanaf 120 breed** staat het klad altijd als kolom naast de vraag.

## Schets (het scherm Venster moet zelf in 80×24 passen)
```
 Leeravontuur › Venster

    Je venster is nu 100 × 30.  Het best is 120 × 40.
    Sleep de rand van het venster groter, of zet het op volledig scherm.

    ✔ 80 × 24    het kleinste: lange zinnen vallen soms weg,
                 het klad staat onder de vraag
    ✔ 100 × 30   beter: alleen bij Vraagstukken valt soms nog tekst weg
    ✘ 120 × 30   het klad staat altijd naast de vraag
    ✘ 120 × 40   Optimale grootte. Beste ervaring.

 [Enter] toch verder  [Esc] stoppen
```
De teksten (behalve die van 120×40) zijn een voorstel; de ontwikkelaar beslist. Kleiner dan 80×24: zoals nu het scherm
"Het venster is te klein".

## Vragen voor de ontwikkelaar
Geen: alle vragen zijn beantwoord (zie Gekozen).

## Inventaris (wat er verandert)
- [ ] Een nieuw scherm Venster in de terminal, vóór het titelscherm; de teksten en de maten uit de kern (welke maat wat betekent), zoals
      de andere teksten voor het kind (`kern/werkwijze.py` of een eigen bestand).
- [ ] `MIN_B, MIN_H` staat twee keer (`terminal/indeling.py`, `terminal/scherm.py`) → één plaats, met de beste maat
      (`GRENS_B, GRENS_H`) erbij.
- [ ] De klik: Enter en Esc krijgen een klikzone zoals elke knop.
- [ ] Tests: het scherm verschijnt alleen onder 120×40, verdwijnt op 120×40 ("✔ Zo is het goed!"), Enter gaat verder, Esc
      stopt; op 80×24 past alles. De bestaande schermtests (op 80×24) mogen het scherm niet zien → een
      startargument of instelling om het over te slaan in tests.
- [ ] Documenten: `docs/architectuur.md`, `docs/testlijst.md`, de handleiding (in `NOG_TE_BESCHRIJVEN` of
      `problemen-oplossen.md`).

## Fasen (na de keuzes en "actie")
- **V1 · 0.44.0 — Het scherm Venster.** Met tests, tmux op 80×24, 100×30 en 120×40.
- **V2 · 0.44.1 — #102:** de meldingen van Oplossen helemaal in het vak Klad (op elke grootte: als kolom naast de
  vraag of eronder). Bewijs: de meting van hierboven geeft 0 afgekapte meldingen bij Oplossen; de beelden van de
  andere oefeningen blijven gelijk.
- Daarna: de afgekapte hint bij Vraagstukken (gemeten, ook op 120×40) en de melding bij Taal op 80×24 opnieuw
  meten en aan de ontwikkelaar tonen.
