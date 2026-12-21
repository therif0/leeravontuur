# Frans in het Frans: minder Nederlands naarmate het moeilijker wordt (#180)

**Status:** afgewerkt: gebouwd in 0.99.9–0.99.14 (therif0/leeravontuur#204–therif0/leeravontuur#209; de antwoorden van
de ontwikkelaar: 16/12/2026); therif0/leeravontuur#180 is gesloten.

## Hervatten
Lees "Gekozen (16/12)" en "Fasen" hieronder. Elke fase is een eigen versie, branch en pull request; samenvoegen als de
CI groen is. De taken in de sessie: #87 (F0) tot #92 (F5).

**Nu:** klaar. Fasen 0–5 samengevoegd (0.99.9–0.99.14). De controle (de tour van alle 57 Frans-onderwerpen op 3
niveaus in tmux) vond 3 dingen, opgelost in 0.99.14: foute keuzes van een andere woordsoort in het gat, de
Nederlandse zin onder Être en avoir op Moeilijk, "Jij:" in een gesprekje op Moeilijk.

## Waarom
De ontwikkelaar (14/12, na een test van Cultuur met het testkind): "De module is goed in elkaar gestoken, maar nog te veel vanuit
het Nederlands uitgewerkt. De bedoeling is dat ze Frans leren."

## Gekozen (de ontwikkelaar, 14/12)
- **Makkelijk:** het Nederlands mag nog (de opdracht).
- **Normaal:** stukken minder Nederlands.
- **Moeilijk:** 100 % in het Frans.

## Inventaris: welk Nederlands ziet een kind nu? (gemeten op 16/12, alle 45 onderwerpen, 3 niveaus)
Vier soorten Nederlands, op alle niveaus hetzelfde:

| Soort | Waar | Voorbeeld (Moeilijk, nu) | Hoeveel werk om te veranderen |
|---|---|---|---|
| **A. De opdracht** (een vaste zin) | bijna overal | "Vul aan:", "Welk lidwoord past?", "Maak ontkennend:", "Zet de stukken in de juiste volgorde:", "Vervoeg 'aimer'", "Welke tijd?", "Typ het woord op de plaats van [?]." | klein: ± 25 vaste zinnen, op één plaats in de kern |
| **B. De vertaling tussen haakjes** | Lidwoorden, Voornaamwoorden, Zinnen | "Je mange un peu ___ fromage. (Ik eet een beetje kaas.)", "___ couleur (mijn kleur; la couleur)" | klein: het veld `zin_nl`/`nl` bestaat al; per soort beslissen of het nodig is |
| **C. Een vraag in het Nederlands** | Cultuur (83 kaartjes), Korte teksten (18 teksten), Raad het woord | "Wat is 'la Marseillaise'?", "Hoeveel eieren heb je nodig?" | groot: per kaartje een Franse vraag (en Franse keuzes, en het weetje) |
| **D. Nederlands als leerstof** | Woordenschat ("Hoe zeg je 'de fles' in het Frans?", "Wat betekent 'thé'?"), Naar het Frans, Naar het Nederlands | het Nederlandse woord of de zin zelf | een andere vorm van de vraag (zie hieron## Gekozen (de ontwikkelaar, 16/12)
1. **Per niveau**: het niveau dat het kind kiest (Makkelijk, Normaal, Moeilijk) beslist, niet zijn leerjaar.
2. **De hulp op Moeilijk eerst in het Frans**, met een schakelaar naar het Nederlands: de tips (F1), de melding na een
   fout en de uitleg "Zo kan het". De spiekbrief blijft Nederlands (ze is de samenvatting van de regels).
3. **Woordenschat op Normaal**: het Nederlandse woord blijft (het ís de leerstof), de opdracht wordt Frans, met
   dezelfde schakelaar.
4. **Naar het Nederlands blijft op elk niveau.** Op Moeilijk is de opdracht Frans ("Que veut dire … ?"), de keuzes
   blijven Nederlands.
5. **Van buiten leren**: alleen de opdracht wordt Frans ("Écris le mot qui manque.").
6. **De schakelaar** (één toets, overal dezelfde): op Normaal en Moeilijk staat eerst het Frans; **F4** (of een klik
   op de knop "NL") toont de opdracht en de hulp van die vraag in het Nederlands, nog eens F4 terug in het Frans. Dat
   vervangt het eerdere idee van "het Nederlands zwak erachter" op Normaal. Makkelijk blijft Nederlands.

| | Makkelijk | Normaal | Moeilijk |
|---|---|---|---|
| A. opdracht | Nederlands | **Frans** (F4: Nederlands) | **Frans** (F4: Nederlands) |
| B. vertaling tussen haakjes | blijft | alleen waar de betekenis anders niet duidelijk is (mijn/haar bij mon, ma, mes) | **weg**; waar nodig een Franse aanwijzing: "(à moi)", "(à elle)" |
| C. vraag over Cultuur en teksten | Nederlands | **Frans** (eenvoudig), keuzes Frans waar het kan, het weetje Nederlands | **alles Frans**: vraag, keuzes en weetje (F4: Nederlands) |
| D. woordenschat | zoals nu | het Nederlandse woord blijft, de opdracht Frans | **de Franse zin met een gat**: kies uit 3 Franse woorden van hetzelfde thema |
| hulp (F1, denkfout, uitleg) | Nederlands | Nederlands | **Frans** (F4: Nederlands) |
| spiekbrief, bediening (hint, menu, knoppen) | Nederlands | Nederlands | Nederlands |

**De Franse opdrachten leren:** in de Leerstof van elk Frans onderwerp één kaartje **Les consignes** (Complète = vul
aan, Choisis = kies, Traduis = vertaal …).

**Belgisch Frans** (zoals altijd): septante, nonante, le déjeuner (ontbijt), le dîner (middagmaal), le souper
(avondmaal), un GSM. Wat de Fransen anders zeggen, mag in het weetje.

**Hoe het gebouwd wordt (de regels van de code blijven):**
- Het niveau gaat mee met de vraag (alleen tijdens de reeks, niet bewaard: geen migratie).
- De Franse opdrachten staan op één plaats in de kern (`kern/frans/consignes.py`, per opdracht Frans en Nederlands).
- De Franse vragen van Cultuur en de teksten komen als extra velden per kaartje in `inhoud/frans/*.json`
  (`vraag_fr`, `keuzes_fr`, `uitleg_fr`).
- Een test bewaakt de regel: op Moeilijk staat in de vraag van een Frans onderwerp geen Nederlands meer, behalve de
  leerstof zelf (Naar het Nederlands).
- Een onafhankelijke agent leest elke nieuwe Franse zin na.

## Fasen (elke fase een eigen versie en pull request)
0. **Dit werkbestand** met de antwoorden.
1. **0.99.9 De basis:** het niveau bij de vraag, de opdrachten (A + B), de schakelaar F4/NL, het kaartje Les
   consignes en de test die het bewaakt.
2. **0.99.10 De hulp op Moeilijk in het Frans:** tips, melding na een fout, uitleg (F4: Nederlands).
3. **0.99.11 Cultuur in het Frans** (C): 83 kaartjes; nagelezen door een agent.
4. **0.99.13 Korte teksten en Raad het woord in het Frans** (C).
5. **0.99.14 Woordenschat op Moeilijk** (D) en **controle** (PDCA): de hele Frans-tour in tmux op 3 niveaus, de
   testlijst bijgewerkt, #180 dicht.
   Gekozen (de ontwikkelaar, 16/12): het Nederlandse woord als aanwijzing in het gat ("Mon ___ (neef) a douze ans."),
   anders passen er vaak meer woorden.

Hoort bij: issue #180.
