# Weergave (vroeger Opties)

**Waar:** [ouder/leraar](ouderdeel.md) → **Kinderen** → een kind → **Weergave**; de schermkleuren kiest het kind zelf bij
[Mijn avatar](avatar-en-winkel.md#schermkleuren) (`L`) · [← terug naar de inhoud](README.md)

Hoe het programma eruitziet voor één kind. Elk kind heeft zijn eigen weergave; een keuze wordt meteen bewaard en geldt
meteen als dat kind aan het oefenen is. Kies een regel met `↑` `↓` en druk Enter (of klik erop) om te wisselen.
`Esc` = klaar. Wat vroeger ook bij Opties stond: de **naam** en het **leerjaar** wijzigt de ouder bij Kinderen, de
**kleuren** het kind zelf bij Mijn avatar.

![Weergave](beelden/opties.svg)

| Keuze | Waarden | Wat het doet |
|---|---|---|
| **Eenvoudige tekens** | automatisch, aan (ASCII), uit | Voor oude terminals die lijnen en symbolen niet goed tonen: dan worden het gewone tekens (`+`, `-`, `#`). "Automatisch" kiest zelf. |
| **Muis** | aan, uit | Klikken en het scrollwiel. Uit = tekst selecteren en kopiëren werkt gewoon in de terminal. |
| **Typrichting in tabellen** | → naar rechts, ← naar links | In welke richting de cursor gaat in de eenhedentabel (ook met `r` tijdens de oefening). |
| **Avatar** | aan, uit | De pixel-avatar in het hoofdmenu en als oefenmaatje. Uit = een klein tekstgezichtje. |
| **Dagboek** | aan, uit | Elke oefendag een bladzijde bij in het [dagboek](avatar-en-winkel.md#dagboek). Uit = er is niets van te zien; wat er al in staat, blijft bewaard. |
| **Animaties** | aan, uit | De avatar springt even bij een juist antwoord. |
| **Klok in een eigen venster** | aan, uit | Bij [De klok](wiskunde/tijd-geld-snelheid.md#het-klokvenster) staat een echte wijzerklok in een apart venster. Uit (of als het niet kan) = de klok in de terminal. |
| **Plaatswaarden bij cijferen** | aan, uit | De letters E, T, H … boven de kolommen bij [Cijferen](wiskunde/cijferen.md). Uit = het kind zet ze zelf aan met `p`. |
| **Leerstof naast een vraag** | gaat stap voor stap dicht als het goed gaat, altijd helemaal open | Bij de 12 onderwerpen van Wiskunde met *Kijk* en *Probeer* in de Leerstof. Het voorbeeld naast de vraag krijgt eerst gaten, dan blijft er een geheugensteuntje over, en dan gaat het dicht. "Altijd helemaal open" is handig voor een kind dat de hulp nodig blijft hebben. |

Dezelfde keuzes bestaan ook als **startargument** voor één keer (bv. `--ascii`, `--kleurenblind`); die worden niet
bewaard en gaan voor zolang het programma loopt. Zie [Startargumenten](startargumenten.md).

## Welke terminal?

Zevenmijl werkt in elke gewone terminal van Windows of Linux: minstens 120 × 30 tekens, UTF-8 en liefst 256 kleuren. Is je terminal zwart of donker, dan houdt ze haar achtergrond. Is ze
wit, groen of een andere kleur, dan tekent Zevenmijl zijn eigen donkere achtergrond, zodat alles leesbaar blijft. Op Windows doet het dat altijd: daar kan het de kleur niet opvragen. Alleen het smalle randje rond de tekst houdt de kleur van de terminal.

- Kies **geen kleur** als je de kleuren van je eigen terminal wil houden.
- Een oude terminal met 8 kleuren werkt ook, maar zonder achtergrond achter de avatar, en met minder verschil tussen de kleuren.
- Kan een terminal geen lijnen en symbolen tonen, zet dan **Eenvoudige tekens** aan.

## De thema's naast elkaar

Zo ziet hetzelfde scherm eruit in elk thema (een fout antwoord op de breukbalk):

| Thema | Beeld |
|---|---|
| standaard | ![standaard](beelden/start-standaard.svg) |
| kleurenblind (rood-groen) | ![kleurenblind rood-groen](beelden/start-kleurenblind.svg) |
| kleurenblind (blauw-geel) | ![kleurenblind blauw-geel](beelden/start-blauw-geel.svg) |
| hoog contrast | ![hoog contrast](beelden/start-contrast.svg) |
| geen kleur | ![geen kleur](beelden/start-geen-kleur.svg) |
| eenvoudige tekens (ASCII) | ![ASCII](beelden/start-ascii.svg) |
