# Frans: de kaart (F1–F9, L5–L6)

**Status:** afgewerkt: F1–F9 (0.66.0–0.77.0), Frans compleet (0.99.0, therif0/leeravontuur#184) en Frans in het Frans
(0.99.9–0.99.14, therif0/leeravontuur#204–therif0/leeravontuur#209). Wat niet gebouwd is, staat geparkeerd in een issue
(zie onderaan). De keuzes en de lijsttabellen staan per versie in de pull request.

Frans is het derde vak (Wiskunde · Taal · Frans), voor L5–L6 (A1, Drempelniveau). Bron: de 7 werkbestanden hieronder
(uit Op.stap en de minimumdoelen; de bronbestanden van KOV staan niet in git).

## Domeinen en versies
| Domein (menu) | Werkbestand | Versie | Wat |
|---|---|---|---|
| Woordenschat | [woordenschat](woordenschat.md) | F1 · 0.66.0 ✔ | 8 thema's, 377 woorden, lezen en schrijven in een zin, accenten, lidwoord |
| | | F2 · 0.67.0 ✔ | getallen (septante, nonante), wat hoort er niet bij; structuren staan bij Lidwoorden |
| Lidwoorden en naamwoorden | [lidwoorden-naamwoorden](lidwoorden-naamwoorden.md) | F2 · 0.67.0 ✔ | le/la/un/une, du/de la, au/du, petit/petite, à vélo/en été |
| Werkwoorden | [werkwoorden](werkwoorden.md) | F3 · 0.68.0 ✔ | être, avoir, -er (stap voor stap), aller, faire, wie doet het?, de tabel |
| | | F4 · 0.69.0 ✔ | futur proche, passé composé, welke tijd?, omzetten |
| Voornaamwoorden | [voornaamwoorden](voornaamwoorden.md) | F5 · 0.70.0 ✔ | je/tu …, moi/toi, mon/ma/mes, ce/cette, quel |
| Zinnen en vragen | [zinnen-vragen-ontkenning](zinnen-vragen-ontkenning.md) | F6 · 0.71.0 ✔ | zinnen maken, ne … pas, vragen, antwoorden, et/mais/parce que |
| Lezen en vertalen | [lezen-vertalen-schrijven](lezen-vertalen-schrijven.md) | F7 · 0.72.0 ✔ | korte teksten, vertalen naar het Nederlands en het Frans, woorden raden |
| Cultuur, Van buiten leren | [cultuur](cultuur.md) | F8 · 0.76.0 ✔ | 41 weetjes, een tekstje stap voor stap (ook een eigen tekst); Gemengd, Door elkaar |
| (alles) | [check](check.md) | F9 · 0.77.0 ✔ | Frans: check + act |
| (alles) | [compleet](compleet.md) | 0.99.0 | Frans compleet: geen herhaling meer, jij en u, de open issues |
| (alles) | [aanvullen](aanvullen.md) | 1.8.0–1.14.0 | minstens 60 verschillende vragen per onderwerp en per leerjaar (#226) |
| Woordenschat | [woordenlijst](woordenlijst.md) | 1.36.0 | alle woorden van de officiële lijst (Bijlage 1), 620 in totaal, en haar spelling (#161) |
| (alles) | [in-het-frans](in-het-frans.md) | #180 · 0.99.9–0.99.14 ✔ | minder Nederlands op Normaal, 100 % Frans op Moeilijk: de keuzes van de ontwikkelaar en de fasen |

## Wat overal geldt (F1)
- Typen: `kern/frans/accenten.py` (snelcodes, de rij letters met een accent, nakijken zonder hoofdletters; in ASCII
  tellen accenten niet). Een vergeten accent of lidwoord = "Bijna!" + de tweede kans.
- Een zelfstandig naamwoord altijd met zijn lidwoord, in de kleur van het lidwoord (le blauw, la rood, l'/les paars).
- Elk woord in een zin; de woorden van later (werkwoorden, zinnen) komen uit dezelfde lijst `inhoud/frans/woorden.json`.

## Buiten dit plan
Luisteren, spreken en dictee (geen geluid) · vrij schrijven (niet na te kijken): geparkeerde issues.
