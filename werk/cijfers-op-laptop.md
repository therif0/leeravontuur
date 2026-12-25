# Cijfers typen op een laptop

**Status:** voorstel (gevraagd door de ontwikkelaar op 25/12/2026). Er wordt pas gebouwd na "actie".

## Waarom
Veel laptops hebben geen numeriek klavier. Op een Belgisch AZERTY-toetsenbord geeft de rij boven de letters zonder Shift geen cijfers maar `& é " ' ( § è ! ç à`.
Een kind moet dan voor elk cijfer Shift ingedrukt houden. Bij rekenen is dat de hele tijd.

## Voorstel
### 1. De cijferrij werkt zonder Shift (aanbevolen, eerst)
Waar het kind alleen een getal kan typen, leest het programma `&` als 1, `é` als 2, `"` als 3, en zo verder tot `à` = 0. Met Shift werkt het ook nog.

- Het kind merkt er niets van: het typt gewoon op de toets waar het cijfer op staat.
- Alleen in een vak voor een getal, en bij een menunummer. In het klad heeft `(` een eigen betekenis: daar blijven `(`, `"` en `!` wat ze zijn. Te bekijken: welke van de
  10 tekens daar wel veilig zijn.
- Bij een woord verandert er niets: `é` blijft `é`.
- Met een ander toetsenbord (QWERTY) staan de cijfers er al zonder Shift. Ook daar verandert er niets.
- Eén plaats in de code (`terminal/scherm.py`, waar ook het numeriek klavier vertaald wordt), met een test per teken.

### 2. Een cijferblok op het scherm (daarna)
Een klein vak met 0–9, komma, min, wissen en *Enter*, zoals een rekenmachine. Elke knop is een klikzone met dezelfde actie als de toets.

- **In het scherm zelf, niet als apart venster.** Een apart venster (zoals de klok) neemt de invoer over van het programma, komt op een kleine laptop boven de
  oefening te liggen, en werkt niet overal op Linux.
- Het staat er alleen als er plaats is, en als het aanstaat bij *Weergave*. Te beslissen: standaard aan of uit. Aanbeveling: uit, want met punt 1 is het zelden nodig.
- Te onderzoeken: op 120×30 is bij *Cijferen* en bij vraagstukken alle plaats al gebruikt.

### 3. Het zeggen (samen met 1)
Op de website en bij de veelgestelde vragen: *Een numeriek klavier is handig, maar het moet niet. Heeft je laptop er geen? De cijfers boven de letters werken ook,
zonder Shift. Een los numeriek klavier met USB kan ook.*

## Beslissen (de ontwikkelaar)
1. Actie voor 1 en 3, samen in één versie, vóór de testers het programma krijgen? Aanbeveling: ja.
2. Punt 2 pas bouwen als een tester erom vraagt? Aanbeveling: ja.
