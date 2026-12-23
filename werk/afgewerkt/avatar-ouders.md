# Avatar en winkel: de ouder (of de leerkracht) beslist

**Status:** afgewerkt: gebouwd in 1.4.0 (de winkel na het dagdoel) en 1.19.0 (de winkel dicht, de klasstand). Vaste dagen en uren: pas als een
school erom vraagt.

**Zo is het geworden:** de keuze staat bij *Kinderen › kind › Dagdoel en winkel*, en *Voor een klas* onderaan *Kinderen*. "Avatar tonen" bleef bij
Weergave, en het dagdoel telt minuten (1.4.0). In het hoofdmenu blijft de winkel kiesbaar, met de reden waarom ze dicht is.

## Waarom
Leerkrachten vinden de avatar en de winkel tegenstrijdig met "zonder afleiding" (het motto). Ze willen het kunnen
uitzetten, of alleen op bepaalde momenten toelaten: de avatar mag er zijn, maar zonder winkelen of knutselen aan de
avatar.

## Wat er nu is
- **Ouders › Weergave › Avatar** (aan/uit, per kind, `Instellingen.avatar`): dat verbergt alleen de avatar (in het
  hoofdmenu en het maatje in de oefeningen).
- In het hoofdmenu staan onder JIJ altijd **Mijn avatar** (kast, schermkleuren) en **Winkel** (kopen met punten),
  ook als de avatar uit staat.
- **Ouders › Winkel: 2x een foute som** (de straf). De punten tellen altijd.
- Het ouderdeel zit achter een wachtwoord; het hoofdmenu kan een item grijs tonen met een uitleg (zoals "komt
  binnenkort").

## Voorstel
Een nieuw item in het ouderdeel, per kind: **Ouders › Avatar en winkel**, met twee keuzes.

1. **Avatar tonen:** aan / uit (die keuze schuift hierheen uit Weergave).
2. **Winkel en kast:**
   - **open** (zoals nu);
   - **na het werk:** open zodra het doel van vandaag gehaald is (bv. 20 vragen of 15 minuten, de ouder kiest),
     tot middernacht;
   - **op vaste momenten:** dagen en uren die de ouder kiest (bv. woensdag 13–17 u, het weekend);
   - **dicht.**

Als de winkel dicht is:
- staan **Mijn avatar** en **Winkel** grijs in het hoofdmenu, met de reden ("De winkel is open na je doel van
  vandaag: nog 8 vragen." of "De winkel is open op woensdag vanaf 13 u.");
- blijft de avatar zichtbaar zoals hij is (als "Avatar tonen" aan staat), maar het kind kan niets kopen of
  veranderen;
- **tellen de punten gewoon verder** en blijft alles bewaard: niets gaat verloren, de winkel is alleen dicht;
- komen pakjes onderweg nog aan (ze zijn al betaald).

Een **snelle stand voor school of coach:** "Klas" = avatar aan, winkel dicht, animaties uit, in één keuze, voor
alle kinderen tegelijk.

## Open vragen (met een aanbeveling)
1. **Per kind, of voor alle kinderen samen?** Aanbeveling: per kind, met een knop "voor alle kinderen" (een
   leerkracht heeft veel kinderen; een gezin wil soms verschillen per kind).
2. **Welke momenten?** Aanbeveling: eerst alleen **open / na het werk / dicht** (eenvoudig en het beloont het
   werk). Vaste dagen en uren pas later, als een school erom vraagt.
3. **Wat is "het doel van vandaag"?** Aanbeveling: een aantal juiste antwoorden (standaard 20), want dat meet werk
   en geen tijd aan het scherm. Een andere keuze is minuten.
4. **Mag het kind zien waarom het dicht is?** Aanbeveling: ja, een korte reden bij het grijze item (zo vraagt het
   kind het niet steeds aan de ouder).
5. **De keuze "Klas" nu al?** Aanbeveling: ja, het is maar een snelkoppeling naar de drie bestaande instellingen.
6. **De punten zelf ook uitzetten?** Aanbeveling: nee; de punten horen bij het rapport en de herhaalbak. Wie geen
   punten wil zien, kan dat later als een aparte keuze krijgen.

## Fasen (pas als alles gekozen is)
- **Eén kleine versie:** Ouders › Avatar en winkel (avatar aan/uit, winkel open / na het werk / dicht, "Klas"),
  de grijze items met de reden, tests (dicht = niet kopen en niet veranderen; de punten tellen verder; een pakje komt
  nog aan). Nieuwe velden in `Instellingen` met een standaard (open), dus waarschijnlijk geen migratie (nog na te
  kijken).
- **Later (als het gevraagd wordt):** vaste dagen en uren, via `kern/klok.py`.

## Past in de koers?
Het product (scholen en coaches) vraagt erom, voor het testkind is het niet nodig. Volgens `docs/koers.md`: in de rij
voor de periode van het product, of geparkeerd in `docs/todo.md` tot de ontwikkelaar beslist.
