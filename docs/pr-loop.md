# De PR-lus

Een korte controle vóór elke pull request met code. Later komt er misschien een tweede voorkant (web, aanraken) naast de
terminal. Nieuw werk mag dat niet moeilijker maken.

## 1. Structuur
De lagen staan in [`architectuur.md`](architectuur.md) (Lagen, De vaste werkwijze). Van vraag tot bewaard antwoord:

| Stap | Wie |
|---|---|
| De vraag, de tips, de uitleg en de teksten voor het kind maken | `kern/` (met data uit `inhoud/`) |
| Tekenen, en een toets of klik lezen | `terminal/` (de klok: `venster/`) |
| Nakijken en de denkfout zoeken | `kern/` |
| Beslissen of er een tweede kans of een tip komt | nu nog deels `terminal/`; nieuwe regels in `kern/` |
| De punten geven en bewaren | `kern/` (`sessie.py`, `opslag.py`); `terminal/` roept het alleen op |

## 2. Controle
Overal is **ja** in orde. Een zoekopdracht toont verdachte regels: geen uitvoer = in orde, anders zelf kijken.
`tests/test_pr_lus.py` bewaakt punt 1 helemaal, en punt 2 en 4 voor een deel. Punt 3 moet je altijd zelf lezen.
Eerst committen, dan:
```
BASIS=origin/main   # of de branch waarop deze pull request verder bouwt
nieuw() { git diff -U0 "$BASIS...HEAD" -- "$@" | grep -E '^\+([^+]|$)'; }
```
1. **Blijft de kern los van het scherm?** Geen `print()` of `input()`, niets uit `terminal/`, `venster/` of `papier/`.
   `nieuw leeravontuur/kern | grep -E '(^|[^.[:alnum:]_])(print|input)\(|(from|import) .*(terminal|venster|papier|curses|tkinter)'`
2. **Staat elke nieuwe toets of klik in een tekst op de vaste plaats?** Hoe je iets bedient ("druk Enter", "F1 = tip"), staat
   alleen in `kern/werkwijze.py`, en in het Frans in `kern/frans/hulp_fr.py`. Een vraag, tip of uitleg zegt wat het kind moet
   doen, niet met welke toets. (In `kern/toetsen/` is een *toets* een test van het kind: dat telt niet.)
   `nieuw leeravontuur/kern leeravontuur/inhoud ':!*/werkwijze.py' ':!*/hulp_fr.py' | grep -E '\b(F[0-9]{1,2}|Tab|Enter|Esc|Backspace|PgUp|PgDn|[Ss]patie|[Kk]lik|[Mm]uis|[Tt]oets|[Pp]ijltjes?)\b|←|→|↑|↓'`
3. **Staat elke nieuwe regel over wat er na een antwoord gebeurt in `kern/`?** Juist of fout, tweede kans, tips, punten, wat
   er bewaard wordt. `terminal/` roept de regel op en toont wat eruit komt.
   `nieuw leeravontuur/terminal | grep -E 'tweede_kans|pogingen|punten|goed =|juist =|\.antwoord\('`
4. **Bewaart dit niets nieuws als toets of plaats op het scherm?** Er zijn 3 uitzonderingen: de vraag van nu in een lopende
   reeks (`kern/lopend.py`; een nieuwe soort vraag gaat vanzelf mee), de vragen van een toets die een kind maakt
   (`kern/toetsen/afname.py`; het antwoord zelf staat er los van de toetsen naast) en de plek van het klokvenster.
   `nieuw leeravontuur | grep -E 'zet_algemeen|json.dumps|INSERT|UPDATE'`

## 3. De lus
- **Echt uitvoeren, elke keer** (de ontwikkelaar, 23/12): draai de 4 zoekopdrachten op de gecommitte wijzigingen en lees zelf punt 3. Uit het hoofd
  "in orde" schrijven telt niet. Komt er na de lus nog code bij, dan draai je ze opnieuw.
- Alleen voor een pull request die een `.py`-bestand verandert. Alleen documenten: overslaan.
- Kijk alleen naar de regels die deze pull request toevoegt of verandert, niet naar de hele code.
- Iets niet in orde: oplossen en de verschillen opnieuw nakijken, tot alles in orde is, of tot blijkt dat het niet of niet
  eenvoudig op te lossen is.
- Oude code die tegen een punt ingaat, blijft zoals ze is. Los ze niet onderweg op.
- Zet in de beschrijving van de pull request "PR-lus: in orde" of wat nog openstaat en waarom, met de commit waarop je ze draaide en per punt wat
  de zoekopdracht gaf: "PR-lus (abc1234): 1 geen · 2 geen · 3 twee regels, alleen tekenen · 4 geen. In orde."
