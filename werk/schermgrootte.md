# Schermgrootte: een groter minimum dan 80×24

**Status:** in overleg (8/12/2026). De vader: "80 × 24 lijkt me erg klein (zeker in het jaar 2026), ik denk dat we
dan onze minimum requirements hoger kunnen zetten." Er wordt niets gebouwd voor hij "actie" zegt.

## Waarom
De vader testte Vraagstukken › Oplossen op 80×24: de melding ("! Dit kan ik niet lezen. Kijk je getallen en tekens
na.") en de hint eten de plaats op in het vak Vraag, en een lange melding valt na 2 regels weg (issue #102).
Windows Terminal en het gewone Windows-venster openen standaard op **120×30**; Linux-terminals vaak op 80×24.
De schermen zijn gemaakt om te groeien tot **120×40** (`GRENS_B, GRENS_H` in `terminal/indeling.py`); daarboven
blijft het blok zo groot en staat het in het midden.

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
2. **Vraagstukken blijven afkappen, ook op 120×40.** Het vak Vraag blijft daar even breed (de extra breedte gaat
   naar het klad) en de grens van 2 regels staat vast. Een groter minimum lost #102 dus **niet** op; daarvoor is
   keuze 1 van #102 nodig (de melding krijgt de rijen die er zijn). Voorbeeld op 120×30: "Typ uren en minuten, bv.
   1 u 35 min (of 95 voor 95 minuten), en druk Enter. · ↑ = Reken": "↑ = Reken" valt weg.
3. **Vanaf 120 breed** staat het klad altijd als kolom naast de vraag. De indeling "klad onder de vraag" kan dan weg.
4. **Vanaf 30 rijen** staat de reeks altijd in een eigen vak (`GROOT_H = 30`). De indeling op één regel kan weg.

## Inventaris (wat er verandert bij een nieuw minimum)
- [ ] `MIN_B, MIN_H = 80, 24`: twee keer (`terminal/indeling.py`, `terminal/scherm.py`) → één plaats.
- [ ] Het scherm "Het venster is te klein. Maak het minstens …x… (nu …)." (`scherm.py`): blijft, met de nieuwe maat.
- [ ] De kleine indelingen die dan nooit meer gebruikt worden: het klad onder de vraag (`KLAD_ONDER`,
      `KLAD_ONDER_B`, `krap`), de reeks op één regel (`GROOT_H`). Eerst meten, dan weg.
- [ ] Tests: `NepScherm` start standaard op 24×80, dus bijna elke schermtest draait op 80×24 → de nieuwe maat.
      `test_vakken.py` test 80×24, 100×30, 120×40 en 240×67. `tests/vast/bewaard_vroeger.json` blijft geldig (wat
      bewaard wordt, hangt niet van de grootte af).
- [ ] De beeldvergelijking en de tmux-test (CLAUDE.md: "tmux 80×24") → de nieuwe maat.
- [ ] Documenten die 80×24 noemen: `CLAUDE.md`, `README.md`, `docs/architectuur.md`, `docs/plan.md`, `docs/taal.md`,
      `docs/testlijst.md`, `docs/handleiding/README.md`, `docs/handleiding/problemen-oplossen.md`.
- [ ] De schermafdrukken van de handleiding (`docs/tools/schermafdrukken.py`, op 80×24): pas in het
      handleidingproject.
- [ ] De startbestanden: `leeravontuur-win.bat` kan het venster misschien groter openen (zie vraag 3).

## Vragen voor de vader (met aanbeveling)
1. **Het nieuwe minimum?**
   - **120×30 (aanbeveling):** zo opent Windows het venster al, niemand moet iets doen. Het klad staat altijd naast
     de vraag, de reeks in een vak; Taal en de gewone vragen kappen niets meer af.
   - 100×30: dezelfde hoogte, maar het klad komt dan nog soms onder de vraag (die indeling blijft dus bestaan).
   - 120×40: alles open, maar bijna iedereen moet het venster eerst groter maken.
2. **Een kleiner venster?** Zoals nu: het scherm "Het venster is te klein" met de maat erbij, tot het venster groot
   genoeg is (aanbeveling). Er gaat niets verloren: het programma wacht.
3. **Het startbestand op Windows** vraagt een venster van 120×40 (de beste maat) als dat lukt (aanbeveling: ja,
   eerst uitproberen op het gewone venster en op Windows Terminal; lukt het niet, dan niet).
4. **#102 meteen mee?** Aanbeveling: ja, als laatste fase (keuze 1 van #102: de melding krijgt de rijen die er
   zijn, tot 4). Een groter minimum alleen lost het bij Vraagstukken niet op (gemeten, punt 2).

## Fasen (na de keuzes en "actie")
- **G1 · 0.44.0 — Het nieuwe minimum.** Eén plaats voor de maat, het scherm "te klein", de tests en de
  beeldvergelijking op de nieuwe maat, de documenten. Bewijs: elk beeld op 120×30 en 120×40 hetzelfde als nu.
- **G2 · 0.44.1 — Opruimen.** De kleine indelingen weg (eerst meten dat ze nooit meer gebruikt worden). Niets
  verandert voor het kind op de nieuwe maat.
- **G3 · 0.44.2 — #102** (als de vader het kiest): de melding en de hint bij Vraagstukken en Taal helemaal in beeld.
