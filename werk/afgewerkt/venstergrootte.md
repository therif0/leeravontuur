# De kleinste venstergrootte omhoog

**Status:** afgewerkt in 1.4.3 ("Yes to all three, Actie for 120x30", 22/12/2026).
**Gevraagd door de ontwikkelaar:** weg met 80×24, een hogere minimummaat; bijna iedereen heeft een scherm van 1280 of meer.

## Wat past er op een scherm?
Schatting: een teken is in een gewoon terminalvenster ongeveer 9 × 19 punten. Nakijken op een echte laptop (testlijst).

| Scherm | Tekens (vol scherm, ongeveer) | 120×30 | 120×40 |
|---|---|---|---|
| 1280×720, of 1920×1080 op 150 % | 140 × 34 | ja | **nee** |
| 1366×768 | 150 × 36 | ja | **nee** |
| 1920×1080 op 100 % | 210 × 53 | ja | ja |

120×30 is ook de maat waarmee Windows Terminal standaard opent. Op Linux opent een terminal vaak op 80×24.

## Voorstel
- **Minimum 120×30**, het beste blijft 120×40.
- **Het programma vraagt zelf de goede maat** bij het opstarten (op Windows en Linux). Lukt dat niet, dan zegt het scherm Venster wat te doen, en gaat
  het vanzelf verder zodra het venster groot genoeg is. "Toch verder" onder het minimum verdwijnt.
- **Wordt het venster tijdens een oefening te klein,** dan blijft alles bewaard (zoals nu bij minder dan 80×24).

## Wat het oplost, en wat niet
- Lange zinnen vallen niet meer weg, het klad staat altijd naast de vraag, en de code voor smalle schermen kan weg.
- **Niet** het kleine vak Leerstof: dat hangt af van de hoogte. Gemeten op een derde van de onderwerpen: op 120×30 heeft het vak 2 tot 9 rijen en
  2 tot 12 pagina's, op 120×36 7 tot 15 rijen en 2 tot 7 pagina's. Dus ook dan: in een klein vak alleen het stuk van de vraag
  ([bladeren.md](bladeren.md), open vraag).
- **Nadeel:** wie de letters groter zet om beter te lezen, heeft minder tekens op zijn scherm. Op een kleine laptop kan dat dan bijna niet meer.

## Keuzes (aanbeveling tussen haakjes)
1. Het minimum: 100×30, 120×30 of 120×40? (120×30)
2. Vraagt het programma zelf de goede maat? (ja)
3. In een klein vak Leerstof alleen het stuk van de vraag? (ja)

## Fasen
- **V1:** het minimum, zelf de maat vragen, het scherm Venster; de tests en de schermafdrukken op 120×30; `CLAUDE.md` en de README.
- **V2:** het vak Leerstof met alleen het stuk van de vraag.
- **V3:** de code die alleen voor smalle schermen bestond, weg.
