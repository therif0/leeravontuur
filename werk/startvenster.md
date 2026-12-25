# Het startvenster

**Status:** gebouwd voor Windows in 1.67.0 ("actie" van de ontwikkelaar op 25/12/2026). Open: de proef met een dubbelklik op een echte
Windows-computer, en later hetzelfde venster voor Linux.

## Hervatten (na een compact: lees eerst dit)
- **Nu:** de versie voor Windows is gebouwd. Hoe ze werkt: [`startvenster/README.md`](../startvenster/README.md).
- **Wacht op de ontwikkelaar:** de proef in `docs/testlijst.md` (0ag). Dan pas Linux.
- **Bewijs:** `tests/test_startvenster.py`; op GitHub `startvenster/proef.ps1` op elke Windows-bouw, met beelden (`startvenster-beelden`).
- **Valkuilen:** GitHub kan de vraag van Windows om toestemming niet beantwoorden: dat deel test alleen een mens. Het wissen in de gegevens van een andere
  account (het kind gewoon, de ouder beheerder) test `proef.ps1` wel.

## Waarom
Een ouder dubbelklikt op een programma en verwacht een venster, geen terminal. En wie het wachtwoord vergeet, moet dat zelf kunnen oplossen,
zonder op een mail te wachten.

## Gekozen (de ontwikkelaar, 25/12)
- C#, gewoon Windows, in de stijl van Zevenmijl. De keuzes staan in een ini-bestand.
- Alles staat goed zonder iets te kiezen. Alleen *Kleuren* staat vooraan; tekens, muis, klok, venster en terminal staan achter *Geavanceerd*.
- **Wachtwoord vergeten:** wie het startvenster als beheerder van de computer opent, kan het wissen. Al het werk van het kind blijft.
  - Wie het niet als beheerder opent, ziet er niets van. Zevenmijl zegt alleen: *Vergeten? Kijk op zevenmijl.be bij Hulp.*
  - Ouders hoeven zich nergens te registreren, en niemand moet op Solve It Now wachten.
  - De codes `HV-…` en `HO1-…` blijven bestaan, voor Linux en als het anders niet lukt.
- De uitgave bevat geen uitleg uit de code meer (commentaar zat er nooit in).

## Kleine keuzes van Claude
- Het programma zelf kijkt nog eens na of Windows echt toestemming vroeg. Een beheerdersaccount alleen is niet genoeg.
- Heeft de computer meer accounts met Zevenmijl, dan kiest de ouder welke.
- Het startvenster sluit na *Start*: het kind ziet alleen Zevenmijl.
