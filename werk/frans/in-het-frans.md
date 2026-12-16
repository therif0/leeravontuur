# Frans in het Frans: minder Nederlands naarmate het moeilijker wordt (#180)

**Status:** in overleg (voorstel van Claude, 16/12). Er wordt niets gebouwd zonder "actie".

## Waarom
De vader (14/12, na een test van Cultuur met de zoon): "De module is goed in elkaar gestoken, maar nog te veel vanuit
het Nederlands uitgewerkt. De bedoeling is dat ze Frans leren."

## Gekozen (de vader, 14/12)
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
| **D. Nederlands als leerstof** | Woordenschat ("Hoe zeg je 'de fles' in het Frans?", "Wat betekent 'thé'?"), Naar het Frans, Naar het Nederlands | het Nederlandse woord of de zin zelf | een andere vorm van de vraag (zie hieronder) |

Altijd Nederlands, op elk niveau: de **hulp** (tips F1, de denkfout na een fout, de uitleg, de spiekbrief) en de
**bediening** (de hint onder het vak "Typ de letter …", de menu's, de knoppen).

## Voorstel
| | Makkelijk | Normaal | Moeilijk |
|---|---|---|---|
| A. opdracht | Nederlands | **Frans**, met het Nederlands zwak erachter: "Complète : (vul aan)" | **Frans**: "Complète :" |
| B. vertaling tussen haakjes | blijft | alleen waar de betekenis anders niet duidelijk is (bv. mijn/haar bij mon, ma, mes) | **weg**; waar nodig een Franse aanwijzing: "(à moi)", "(à elle)", "(la glace)" |
| C. vraag over Cultuur en teksten | Nederlands | **Frans** (eenvoudig), keuzes Frans waar het kan, het weetje in het Nederlands | **alles Frans**: vraag, keuzes en weetje |
| D. woordenschat | zoals nu | zoals nu, de opdracht in het Frans ("Comment dit-on « la bouteille » … ?" blijft "Hoe zeg je 'de fles'": zie vraag 3) | **de Franse zin met een gat**: "Une ___ d'eau, s'il vous plaît." → kies uit 3 Franse woorden van hetzelfde thema |
| hulp (F1, denkfout, uitleg, spiekbrief) | Nederlands | Nederlands | zie vraag 2 |
| bediening (hint, menu, knoppen) | Nederlands | Nederlands | Nederlands |

**De Franse opdrachten leren:** in de Leerstof van elk Frans onderwerp één kaartje **Les consignes** (Complète = vul
aan, Choisis = kies, Traduis = vertaal …). Zo leert het kind de opdrachten zelf, en op Normaal staat de vertaling er
zwak achter tot het ze kent.

**Belgisch Frans** (zoals altijd): septante, nonante, le déjeuner (ontbijt), le dîner (middagmaal), le souper
(avondmaal), un GSM. Wat de Fransen anders zeggen, mag in het weetje.

**Hoe het gebouwd wordt (de regels van de code blijven):** de Franse opdrachten op één plaats in de kern
(`kern/frans/consignes.py`, met per opdracht het Frans en het Nederlands); de Franse vragen van Cultuur en de teksten
als een extra veld per kaartje in `inhoud/frans/*.json` (`vraag_fr`, `keuzes_fr`, `uitleg_fr`). Een nieuwe test
bewaakt de regel: op Moeilijk staat in de vraag van een Frans onderwerp geen Nederlands woord meer (behalve bij
Naar het Nederlands, zie vraag 4). Een onafhankelijke agent leest elke nieuwe Franse zin na (zoals bij de lijsten van
0.99.0).

## Open vragen (met de aanbeveling van Claude)
1. **Per niveau of per leerjaar?** De kern kent nu alleen het leerjaar van de vraag (Makkelijk = 4, Normaal = 5,
   Moeilijk = 6 voor een kind van het 5de). Voor de zoon is dat hetzelfde. Voor een kind van het 6de zou "per leerjaar"
   betekenen: Normaal is al 100 % Frans.
   **Aanbeveling: per niveau** (zoals de vader het zei: het niveau dat het kind kiest). Dat vraagt dat het niveau
   mee met de vraag gaat (een klein stuk code, geen migratie).
2. **De hulp op Moeilijk: Frans of Nederlands?** **Aanbeveling: Nederlands.** De hulp is er als het kind vastzit; in
   het Frans blijft het dan vastzitten. Wel: de eerste zin van de uitleg na een fout wordt de Franse regel
   ("la maison → sa maison"), de rest Nederlands.
3. **Woordenschat op Normaal:** de Nederlandse vraag "Hoe zeg je 'de fles' in het Frans?" blijft (het Nederlandse
   woord ís de vraag), alleen de opdracht wordt Frans? **Aanbeveling: ja**, en op Moeilijk de Franse zin met een gat
   (vorm D hierboven).
4. **Naar het Nederlands op Moeilijk:** vertalen naar het Nederlands is net de oefening. **Aanbeveling: het blijft**
   (de opdracht wordt "Que veut dire … ?", de keuzes blijven Nederlands). Alternatief: op Moeilijk verborgen.
5. **Van buiten leren** ("Typ het woord op de plaats van [?]"): alleen de opdracht wordt Frans ("Écris le mot qui
   manque."). **Aanbeveling: ja.**

## Fasen (pas na "actie"; elke fase een eigen versie en pull request)
1. **De opdrachten** (A + B + de consignes in de Leerstof + vraag 1 + de test die het bewaakt).
2. **Cultuur in het Frans** (C): 83 kaartjes met een Franse vraag, keuzes en weetje; nagelezen door een agent.
3. **Korte teksten en Raad het woord in het Frans** (C): de vragen bij de 18 teksten.
4. **Woordenschat op Moeilijk** (D): de Franse zin met een gat.
5. **Controle** (PDCA): de hele Frans-tour in tmux op 3 niveaus, de testlijst bijgewerkt.

Hoort bij: issue #180.
