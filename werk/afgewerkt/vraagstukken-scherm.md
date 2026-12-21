# Vraagstukken in vakken (schermen 1.0, fase 5): de schets

**Status:** gebouwd. Akkoord en "actie" van de ontwikkelaar (4/12/2026); 5a gebouwd (0.33.0), 5b gebouwd (0.34.0).

## Gekozen (de ontwikkelaar, 4/12)
De 5 aanbevelingen hieronder: het verhaal zonder band met de vraagzin in het oranje (rol `vraagzin`); het klad op
80×24 onder het verhaal met Tip ernaast, op 120×40 een kolom; Tab = het klad en terug, ↑↓ = een andere stap,
Shift-Tab vervalt; een korte samenvatting in Stappen; geen Stappen bij Schatten en controleren.
Ook: in een examen niets verklappen, ook op het oude scherm.

**Zie ook:** [vraagstukken.md](wiskunde/vraagstukken.md) (de inhoud uit Op.stap). Het scherm past daarbij:
de 4 stappen zijn die van Polya (begrijpen, plannen, uitvoeren, terugblikken); nieuwe soorten vraagstukken
(signaalwoorden, ongelijke verdeling, mengsels …) zijn inhoud in de kern en vragen geen ander scherm; een heuristiek
als tip ("Een tekening helpt hier", aanbeveling daar) komt in het vak Tip.

## Al beslist (de ontwikkelaar, 22/11; inventaris vraag 8 en 9)
- Het **verhaal** in het vak Vraag; gegevens aanduiden zoals nu. Plan en Controle staan ook in dat vak.
- De **stappen** in een vak **Stappen** rechts (✔ gedaan, ▸ nu), zoals scherm 3 (zinsdelen).
- **Geen eigen klad meer:** stap 3 Reken gebruikt het gewone klad; **Tab = het klad** en terug, zoals overal.
- De **tips** in het gewone vak Tip, met "Tip 1 van n" in de rand; na de laatste tip de leerstof.
- **De pijltjes** = naar een andere stap: ↓ voorbij het laatste in een stap = volgende stap, ↑ bovenaan = vorige.
  Een klik werkt overal (een klik op een stap = naar die stap).

## Wat er nu is
Het vraagstuk tekent het hele scherm zelf (`terminal/vraagstuk.py`): een kader "Het verhaal", daaronder de 4 stappen
als kopjes (Lees, Plan, Reken, Controle) met een eigen klad van hoogstens 8 regels in stap 3, Tab/Shift-Tab = volgende
of vorige stap, de tip als losse regels onder de stappen. Speurneus en Schatten en controleren: het verhaal, de keuzes
en een eigen tipregel.

## De schetsen (80×24, het kleinste scherm)
Het voorbeeld is een echt vraagstuk uit het programma (5de leerjaar). Het maatje is hier een tekstgezicht; in het
programma is het de getekende avatar. De tekst van de leerstof en de tips is hier ingekort. De spiekbrief heet
**Leerstof** (de ontwikkelaar, 3/12, [overzicht.md](../overzicht.md)); het hernoemen in de bestaande schermen is een eigen taak.

1 · Stap 1 Lees: het verhaal in Vraag, de stappen rechts onder een korter maatje
```
 Leeravontuur › Wiskunde › Vraagstukken › Oplossen › Reeks van 10
 Reeks   ✔✘◉○○○○○○○   vraag 3 van 10  ·  punten +12         ╭─┤ Maatje ├───────╮
╭─┤ Vraag 3 van 10 ├───────────────────────────┤ Normaal ├─╮│                  │
│  Op maandag legt metselaar Ali 578 bakstenen, op dinsdag ││                  │
│  393 en op woensdag 298. Hoeveel bakstenen legt          ││      [o_o]       │
│  metselaar Ali gemiddeld per dag?                        ││                  │
│                                                          ││                  │
│  Gegeven:   578 ✔   393 ✔   [298]                        ││                  │
│  Gevraagd:  ◂ het aantal bakstenen op maandag ▸  1/3     ││ Ik denk mee      │
│                                                          ││                  │
│  ←→ getal · Spatie = aanduiden · ↓ = gevraagd            │╰──────────────────╯
│  Wat heb je nodig? Duid de getallen aan.                 │╭─┤ Stappen ├──────╮
│                                                          ││ ▸ 1 Lees         │
╰────────────────────────────────────────────┤ F3 rustig ├─╯│     2 van 3 ✔    │
╭─┤ Tip ├──────────────────────────────────────────────────╮│   2 Plan         │
│  F1 = tip 1 van 4                                        ││   3 Reken        │
│                                                          ││   4 Controle     │
╰───────────────────────────────────────────────────┤ F1 ├─╯│                  │
╭─┤ Leerstof ├───────────────────┤ Vraagstukken oplossen ├─╮│                  │
│ ▸ 1 LEES: wat weet je (gegeven)? wat wil je weten?       ││                  │
│   2 PLAN: welke bewerking? welke eerst?                  ││                  │
│   3 REKEN: één stap per regel in je klad                 ││                  │
╰──────────────────────────────────────────────────────────╯╰──────────────────╯
 [Spatie] aanduiden  [Tab] klad  [F1] tip  [↓] gevraagd  [Esc] stoppen
```

2 · Stap 3 Reken: het klad onder de vraag, Tip ernaast (op 80×24 is er naast het verhaal geen plaats voor een
klad-kolom); Lees en Plan staan in één regel samengevat
```
 Leeravontuur › Wiskunde › Vraagstukken › Oplossen › Reeks van 10
 Reeks   ✔✘◉○○○○○○○   vraag 3 van 10  ·  punten +12         ╭─┤ Maatje ├───────╮
╭─┤ Vraag 3 van 10 ├───────────────────────────┤ Normaal ├─╮│                  │
│  Op maandag legt metselaar Ali 578 bakstenen, op dinsdag ││                  │
│  393 en op woensdag 298. Hoeveel bakstenen legt          ││      [^_^]       │
│  metselaar Ali gemiddeld per dag?                        ││                  │
│                                                          ││                  │
│  Gegeven 578 · 393 · 298   Plan: eerst +, dan :          ││                  │
│                                                          ││ Goed bezig!      │
╰──────────────────────────────────────────────────────────╯│                  │
╭─┤ Klad ├───────────────────────╮╭─┤ Tip 2 van 4  ●●○○ ├──╮╰──────────────────╯
│  1  578 + 393 + 298 = 1269  ✔  ││  Gemiddeld: tel alles  │╭─┤ Stappen ├──────╮
│  2  1269 : 3 = 423          ✔  ││  op en deel door het   ││ ✔ 1 Lees         │
│  3  ▌                          ││  aantal dagen.         ││     3 van 3      │
│  4                             ││                        ││ ✔ 2 Plan         │
│  5                             ││                        ││     + dan :      │
│  6                             ││                        ││ ▸ 3 Reken        │
│  7                             ││                        ││   4 Controle     │
│  8                             ││                        ││                  │
│                                ││                        ││                  │
│  Enter = nakijken · ↑ = Plan   ││                        ││                  │
│                                ││                        ││                  │
╰────────────────────────┤ Tab ├─╯╰─────────────────┤ F1 ├─╯╰──────────────────╯
 [Enter] nakijken  [Tab] uit het klad  [F1] tip  [↑↓] stap  [Esc] stoppen
```

3 · Stap 4 Controle: de antwoordzin in Vraag, het klad blijft zichtbaar
```
 Leeravontuur › Wiskunde › Vraagstukken › Oplossen › Reeks van 10
 Reeks   ✔✘◉○○○○○○○   vraag 3 van 10  ·  punten +12         ╭─┤ Maatje ├───────╮
╭─┤ Vraag 3 van 10 ├───────────────────────────┤ Normaal ├─╮│                  │
│  Op maandag legt metselaar Ali 578 bakstenen, op dinsdag ││                  │
│  393 en op woensdag 298. Hoeveel bakstenen legt          ││      [^_^]       │
│  metselaar Ali gemiddeld per dag?                        ││                  │
│                                                          ││                  │
│  Dat is gemiddeld ┃ 423      ┃ bakstenen per dag.        ││                  │
│                                                          ││ Bijna!           │
│  Typ je antwoord (een getal, met een komma).             ││                  │
│  Enter = controleren · ↑ = Reken                         │╰──────────────────╯
│                                                          │╭─┤ Stappen ├──────╮
│                                                          ││ ✔ 1 Lees         │
│                                                          ││ ✔ 2 Plan         │
╰────────────────────────────────────────────┤ F3 rustig ├─╯│ ✔ 3 Reken        │
╭─┤ Klad ├───────────────────────╮╭─┤ Tip ├────────────────╮│     2 regels ✔   │
│  1  578 + 393 + 298 = 1269  ✔  ││  F1 = tip 3 van 4      ││ ▸ 4 Controle     │
│  2  1269 : 3 = 423          ✔  ││                        ││                  │
│                                ││                        ││                  │
│                                ││                        ││                  │
│                                ││                        ││                  │
│                                ││                        ││                  │
╰────────────────────────┤ Tab ├─╯╰─────────────────┤ F1 ├─╯╰──────────────────╯
 [Enter] controleren  [Tab] klad  [F1] tip  [↑↓] stap  [Esc] stoppen
```

4 · Na een fout: jouw klad naast "Zo kan het" (het vraagstuk heeft altijd een juiste oplossing), de uitleg apart
```
 Leeravontuur › Wiskunde › Vraagstukken › Oplossen › Reeks van 10
 Reeks   ✔✘✘○○○○○○○   vraag 3 van 10  ·  juist 1 van 3      ╭─┤ Maatje ├───────╮
╭─┤ Vraag 3 van 10 ├───────────────────────────┤ Normaal ├─╮│                  │
│  Op maandag legt metselaar Ali 578 bakstenen, op dinsdag ││                  │
│  393 en op woensdag 298. Hoeveel bakstenen legt          ││      [o_o]       │
│  metselaar Ali gemiddeld per dag?                        ││                  │
│                                                          ││                  │
│  ✘ Niet juist. Juist is 423 bakstenen per dag.  (1:40)   ││                  │
│                                                          ││ Volgende lukt!   │
╰──────────────────────────────────────────────────────────╯│                  │
╭─┤ Jouw klad ├──────────────╮╭─┤ Zo kan het ├─────────────╮╰──────────────────╯
│ 578 + 393 + 298 = 1269  ✔  ││ 578 + 393 + 298 = 1269     │╭─┤ Stappen ├──────╮
│ 1269 : 3 = 432          ✘  ││ 1269 : 3 = 423             ││ ✔ 1 Lees         │
│                            ││                            ││ ✔ 2 Plan         │
│                            ││                            ││ ! 3 Reken        │
╰────────────────────────────╯╰────────────────────────────╯│ ✘ 4 Controle     │
╭─┤ Wat ging er mis? ├─────────────────────────────────────╮│                  │
│  ! Regel 2: 1269 : 3 is 423, niet 432.                   ││ Herhaalbak       │
│    De cijfers 2 en 3 zijn van plaats gewisseld.          ││ +1 vraag         │
│  Gemiddeld = alles optellen, dan delen door het aantal.  ││                  │
│                                                          ││                  │
│                                                          ││                  │
╰──────────────────────────────────────────────────────────╯╰──────────────────╯
 [Enter] volgende vraag  [Esc] stoppen
```

5 · Speurneus: dezelfde vakken; Stappen = de twee vragen (welke regel, waarom fout)
```
 Leeravontuur › Wiskunde › Vraagstukken › Speurneus › Reeks van 10
 Reeks   ✔◉○○○○○○○○   vraag 2 van 10  ·  punten +5          ╭─┤ Maatje ├───────╮
╭─┤ Vraag 2 van 10 ├───────────────────────────┤ Normaal ├─╮│                  │
│  Op maandag legt metselaar Ali 578 bakstenen, op dinsdag ││                  │
│  393 en op woensdag 298. Hoeveel bakstenen legt          ││      [o_o]       │
│  metselaar Ali gemiddeld per dag?                        ││                  │
│                                                          ││                  │
│  Ella loste het zo op. Zit er een fout in?               ││                  │
│                                                          ││ Speur maar!      │
│    1  393 : 3 = 131                                      ││                  │
│  ▸ 2  Dat is gemiddeld 131 bakstenen per dag.            │╰──────────────────╯
│    0  Alles is juist!                                    │╭─┤ Stappen ├──────╮
│                                                          ││ ▸ 1 Welke regel? │
│  ↑↓ = kies een regel · Enter = hier zit de fout          ││   2 Waarom fout? │
│                                                          ││                  │
╰────────────────────────────────────────────┤ F3 rustig ├─╯│                  │
╭─┤ Tip ├──────────────────────────────────────────────────╮│                  │
│  F1 = een tip.                                           ││                  │
│                                                          ││                  │
│                                                          ││                  │
│                                                          ││                  │
│                                                          ││                  │
╰───────────────────────────────────────────────────┤ F1 ├─╯╰──────────────────╯
 [↑↓] kiezen  [Enter] ok  [F1] tip  [Esc] stoppen
```

6 · Schatten en controleren: één keuze, dus geen vak Stappen (het maatje heeft de hele kolom)
```
 Leeravontuur › Wiskunde › Vraagstukken › Schatten en controleren › Reeks
 Reeks   ◉○○○○○○○○○   vraag 1 van 10  ·  punten +0          ╭─┤ Maatje ├───────╮
╭─┤ Vraag 1 van 10 ├───────────────────────────┤ Normaal ├─╮│                  │
│  Op maandag legt metselaar Ali 578 bakstenen, op dinsdag ││                  │
│  393 en op woensdag 298. Hoeveel bakstenen legt          ││      [o_~]       │
│  metselaar Ali gemiddeld per dag?                        ││                  │
│                                                          ││                  │
│  Aya zegt: "Dat is gemiddeld 423 bakstenen per dag."     ││                  │
│  Kan dat kloppen? (Je hoeft het niet uit te rekenen.)    ││ Even schatten…   │
│                                                          ││                  │
│  ▸ a) ja, dat kan kloppen                                ││                  │
│    b) nee, dat kan niet                                  ││                  │
│                                                          ││                  │
│  a, b (of ↑↓ en Enter, of klik) = kies                   ││                  │
╰────────────────────────────────────────────┤ F3 rustig ├─╯│                  │
╭─┤ Tip ├──────────────────────────────────────────────────╮│                  │
│  Rond de getallen af en reken ruw:                       ││                  │
│  600 + 400 + 300 = 1300, en 1300 : 3 is ongeveer 430.    ││                  │
│                                                          ││                  │
│                                                          ││                  │
│                                                          ││                  │
│                                                          ││                  │
╰───────────────────────────────────────────────────┤ F1 ├─╯╰──────────────────╯
 [↑↓] kiezen  [Enter] ok  [F1] leerstof    [Esc] stoppen
```

## Op een groter scherm (120×40): het klad als kolom naast de vraag, de leerstof open
```
 Leeravontuur › Wiskunde › Vraagstukken › Oplossen › Reeks van 10
╭─┤ Reeks ├────────────────────────────────────────────────────────────────────────────────────────╮╭─┤ Maatje ├───────╮
│  ✔✘◉○○○○○○○   vraag 3 van 10  ·  punten +12                                                      ││                  │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯│                  │
╭─┤ Vraag 3 van 10 ├────────────────┤ Normaal (5de leerjaar) ├─╮╭─┤ Klad ├─────────────────────────╮│                  │
│                                                              ││  1  578 + 393 + 298 = 1269    ✔  ││      [^_^]       │
│  Op maandag legt metselaar Ali 578 bakstenen, op dinsdag     ││  2  1269 : 3 = 423            ✔  ││                  │
│  393 en op woensdag 298. Hoeveel bakstenen legt metselaar    ││  3  ▌                            ││                  │
│  Ali gemiddeld per dag?                                      ││  4                               ││                  │
│                                                              ││  5                               ││                  │
│  Gegeven:   578 ✔   393 ✔   298 ✔                            ││  6                               ││ Goed bezig!      │
│  Gevraagd:  het gemiddelde aantal bakstenen per dag ✔        ││  7                               ││                  │
│  Plan:      eerst +, dan :                                   ││  8                               │╰──────────────────╯
│                                                              ││  9                               │╭─┤ Stappen ├──────╮
│                                                              ││  10                              ││ ✔ 1 Lees         │
│                                                              ││  11                              ││     3 van 3      │
│                                                              ││  12                              ││ ✔ 2 Plan         │
╰────────────────────────────────────────────────┤ F3 rustig ├─╯│                                  ││     + dan :      │
╭─┤ Tip 2 van 4  ●●○○ ├────────────────────────────────────────╮│                                  ││ ▸ 3 Reken        │
│  Gemiddeld: tel alles op en deel door het aantal dagen.      ││                                  ││     2 regels ✔   │
│                                                              ││                                  ││   4 Controle     │
│                                                              ││                                  ││                  │
│                                                              ││  Eén stap per regel              ││                  │
│                                                              ││  Enter = nakijken · ↑ = Plan     ││                  │
│                                                              ││                                  ││                  │
╰──────────────────────────────────────────────┤ F1 volgende ├─╯╰──────────────────────────┤ Tab ├─╯│                  │
╭─┤ Leerstof ├───────────────────────────────────────────────────────────┤ Vraagstukken oplossen ├─╮│                  │
│   1 LEES: wat weet je (gegeven)? wat wil je weten (gevraagd)?                                    ││                  │
│   2 PLAN: welke bewerking? welke eerst?                                                          ││                  │
│ ▸ 3 REKEN: één stap per regel in je klad; schrijf de uitkomst achter =                           ││                  │
│   4 CONTROLE: kan het antwoord kloppen? schat ruw.                                               ││                  │
│                                                                                                  ││                  │
│                                                                                                  ││                  │
│                                                                                                  ││                  │
│                                                                                                  ││                  │
│                                                                                                  ││                  │
│                                                                                                  ││                  │
│                                                                                                  ││                  │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯╰──────────────────╯
 [Enter] nakijken  [Tab] uit het klad  [F1] tip  [↑↓] stap  [F3] rustig  [Esc] stoppen
```

## Kleuren (alleen bestaande rollen van `terminal/thema.py`)
- **Het verhaal:** gewone tekst, **geen band** (een band van 3 tot 5 rijen is zwaar). De vraagzin (de laatste zin)
  in de rol van de vraag (oranje, zoals de band bij een gewone vraag): zo valt op wat er gevraagd wordt.
- **Gegevens:** het getal onder de cursor in `invulcursor` (donkergeel, zoals in het rooster); een aangeduid getal in
  `accent` met ✔; na het nakijken van stap 1 een fout aangeduid getal in `fout` met ✘.
- **Stappen:** ▸ de stap van nu in `bold`, ✔ in `goed`, ✘ in `fout`, ! in `accent`, wat nog komt in `dim`.
- **Het klad:** zoals bij de gewone vragen (de rand in `rand_focus` als je erin typt, ✔ ✘ ! per regel).
- **Andere thema's:** dezelfde rollen, dus kleurenblind (wit op grijs voor de vraag), hoog contrast en zonder kleur
  werken vanzelf; juist/fout heeft altijd ook een symbool (✔ ✘ !).

## Vragen voor de ontwikkelaar (met een aanbeveling)
1. **Het verhaal zonder band, de vraagzin in oranje?** Aanbeveling: ja (zie Kleuren). Anders: de hele tekst op de
   band, zoals bij een gewone vraag.
2. **Het klad op 80×24 onder de vraag, met Tip ernaast** (schets 2), en op 120×40 als kolom naast de vraag (schets 7)?
   Aanbeveling: ja; zo blijft het verhaal leesbaar (een klad-kolom zou het verhaal op 80×24 tot 30 kolommen smal maken).
3. **De toetsen.** Aanbeveling:
   - **Tab** = naar het klad (stap 3) en terug naar waar je was; Shift-Tab vervalt.
   - **↑↓** = naar de vorige of volgende stap (het klad gebruikt ↑↓ niet). In stap 1 blijft ↓ eerst naar "Gevraagd"
     gaan, nog eens ↓ = stap 2 (zoals nu).
   - **←→** blijven binnen de stap (naar het volgende gegeven, of een knop in Plan).
   - Zoals nu: een getal typen in Lees of Plan = meteen in het klad; Enter op een lege kladregel = naar Controle;
     a = meteen antwoorden.
4. **In Stappen een korte samenvatting** onder elke gedane stap ("3 van 3", "+ dan :", "2 regels ✔")? Aanbeveling: ja;
   het past in 16 kolommen en je ziet in één oogopslag hoe ver je bent.
5. **Schatten en controleren zonder vak Stappen** (één vraag)? Aanbeveling: ja.

## Fasen na akkoord (elk een branch en een pull request, hetzelfde bewijs als fase 4)
- **5a · Oplossen** (0.33.0): het verhaal, Stappen, het klad, Tip en "Wat ging er mis?" in vakken; dezelfde
  bewaarde antwoorden als het oude scherm (een test vergelijkt ze); elk vraagstuk in elk leerjaar past op 80×24,
  120×40 en 240×67.
- **5b · Speurneus en Schatten en controleren** (0.34.0): dezelfde vakken; de eigen tipregel (`_MetTip`) gaat naar
  het vak Tip.
- Zonder `LEERAVONTUUR_BETA=1` verandert er niets; geen migratie.

## Gezien (de inhoud, niet in deze fase)
- Schatten en controleren: de tip zegt "4 × € 2,95 is ongeveer 4 × € 3", ook bij een verhaal over bakstenen (een
  vaste voorbeeldtip). Voorstel: een tip met de getallen van het verhaal (aparte kleine fix).
