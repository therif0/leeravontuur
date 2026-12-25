# Melden met F12: een tekst van een paar regels, en een pakje om te mailen

**Status:** voorstel (25/12/2026). Wacht op "actie" van de ontwikkelaar.

## Waarom
De ontwikkelaar (25/12): eerst een soort kiezen, dan vrije tekst; de tekst mag over meer dan 1 regel; en F12 neemt eerst een schermafdruk van alleen
de terminal. Gaat het kind door tot het einde, dan komt er een zip om te mailen.

## Hoe het nu is
- Eerst de soort, dan de tekst: zo werkt het al sinds 1.2.0. Dat blijft.
- De tekst staat op 1 regel die opschuift (hoogstens 500 tekens). Wat je al schreef, verdwijnt links.
- F12 bewaart al wat er op het scherm stond, maar alleen als tekst: zonder kleuren.
- Ouder/leraar › Opmerkingen › `V` maakt één tekstbestand of een mail zonder bijlage.

## Voorstel
1. **Schrijven:** een vak van 6 regels. `Enter` = een nieuwe regel, `F2` = bewaren, `Esc` = toch niet, zoals bij het versje om van buiten te leren
   (`Scherm.regels_invoer`). Regels en streepjes blijven bewaard, ook in Opmerkingen en in de mail.
2. **De schermafdruk:** F12 onthoudt eerst elk teken met zijn kleur, voor het berichtvak opent. Zo komt er nooit iets anders van de computer op, en het werkt
   gelijk op Windows en Linux. Ze wordt een `.svg`: een tekening die elke browser opent. Een `.png` kan niet zonder extra programma's.
3. **Het pakje:** `zevenmijl-melding-<datum>.zip` met per melding de afdruk en de tekst, en `gegevens.json` (versie, systeem, vraag, stappen).
4. **Mailen:** een mailprogramma kan je openen met een adres en een tekst, maar niet met een bijlage: dat laat geen enkel systeem toe. Het programma opent daarom de map met het
   pakje en de mail, en zegt: sleep het bestand in de mail.

## Open vragen
1. **Wie maakt het pakje?** Aanbeveling: ouder/leraar, bij Opmerkingen › `V`, met alle nieuwe meldingen in één pakje. Dan blijft de regel van 1.0.2 gelden: een kind verstuurt
   niets zelf. Anders: meteen na elke F12, één pakje per melding in Documenten.
2. **`.zip` of `.zm`?** Aanbeveling: `.zip`. Een `.zm` opent niet met een dubbelklik, en een mailfilter vertrouwt een onbekend soort bestand minder.
3. **De naam van het kind** staat soms op het scherm (*Hallo Mila!*). Aanbeveling: in het pakje overal *het kind*.

## Opslag
De afdruk past in de context van een opmerking (JSON): geen migratie nodig.

## Fasen
1. Het schrijfvak van 6 regels.
2. De schermafdruk met kleuren en het pakje.
