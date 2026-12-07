# Staartdeling: zelf nadenken en zelf navigeren (#17)

**Status:** in overleg: vraag 1–4 beantwoord door de vader (7/12); wacht op vraag 5–7 en "actie". Geen code. Uit
`werk/issues.md` (de vader, 7/12: "#17: eerst een schets").

**Het issue:** de stappen zijn té duidelijk ("Hoeveel keer gaat 7 in 45?"): goed voor Makkelijk, maar daarboven
denkt het kind niet meer na. En het kind moet zelf kunnen navigeren in de staartdeling.

## Nu (op elk niveau hetzelfde)
De vraag van de stap staat onder de deling; het kind typt het antwoord in een vakje; Enter = de volgende stap.
```
│      4 5 2  │ 7                       │
│    − 4 2    ├─────                    │
│      ───    │ 6                       │
│        3 2  │                         │
│                                       │
│  Stap 5: Hoeveel keer gaat 7 in 32? [  ]
│  ✔ Haal de 2 neer. Welk getal krijg je → 32
╰──────────────────┤ deel → maal → min → neer ├─╯
```

## Voorstel per niveau
| Niveau | Wat het kind ziet | Wie navigeert | Nakijken |
|---|---|---|---|
| **Makkelijk** | zoals nu: de vraag per stap ("Hoeveel keer gaat 7 in 45?") | het programma | elke stap |
| **Normaal** | alleen de soort stap, **geen getallen**: "Stap 5: deel"; je typt **in de staartdeling zelf**, op de plaats waar de cursor staat | het programma zet de cursor op de juiste plaats | elke stap (fout = de tip van die stap) |
| **Moeilijk, Heel moeilijk** | de lege staartdeling, zoals op papier | **het kind**: pijltjes, Tab = volgende regel, klik op een vakje | pas bij Enter (het quotiënt en de rest); F1 zegt of een blok een redeneringsfout heeft (zoals #19) |

### Normaal (schets, 80×24)
```
│      4 5 2  │ 7                       │
│    − 4 2    ├─────                    │
│      ───    │ 6▮      ← de cursor: hier komt het volgende cijfer
│        3 2  │                         │
│                                       │
│  Stap 5: deel  (deel → maal → min → neer)
│  Typ het cijfer op de plaats van de cursor en druk Enter.
```

### Moeilijk (schets, 80×24)
```
│      4 5 2  │ 7                       │
│    − 4 2    ├─────                    │
│      ───    │ 6 4                     │
│        3 2  │                         │
│      − 2 8▮ │                         │
│        ───  │                         │
│                                       │
│  Pijltjes = verplaatsen · Tab = volgende regel · - = min-teken
│  r = rest · Enter = klaar
```
Het kind schrijft alles zelf: het quotiënt rechts, de producten en verschillen links (een regel per stap). Een
nieuw invoer-object (een rooster voor de staartdeling), met dezelfde toetsen als Cijferen (cijfers, pijltjes, Tab,
Backspace, klik op een vakje).

## Beslist (de vader, 7/12)
1. **Normaal:** ja: alleen de soort stap ("deel", "maal", "min", "neer"), en je typt in de staartdeling zelf. **Neer:**
   je typt het getal niet, je drukt op een toets (voorstel: spatie) en het cijfer daalt. Een stippellijn in de kolom
   toont welk cijfer naar beneden komt:
```
│      4 5 2  │ 7                       │
│    − 4 2 ┆  ├─────                    │
│      ─── ┆  │ 6                       │
│        3 ▮  │                         │
│                                       │
│  Stap 4: neer  (deel → maal → min → neer)
│  Spatie = het volgende cijfer naar beneden halen.
```
2. **Moeilijk en Heel moeilijk:** ja: helemaal zelf, zoals op papier; navigeren met de pijltjes, alle kanten op;
   nagekeken bij Enter; F1 = redeneringsfout per blok.
3. **Nakijken bij Moeilijk:** het quotiënt en de rest bepalen juist of fout. Klopt de uitkomst niet, dan kijkt het
   programma naar de tussenregels en zegt waar de eerste fout zit ("Je eerste fout zit bij 45 − 42."). Geen
   tussenregels ingevuld: gewoon fout (met de uitwerking eronder, zoals nu).
4. **De komma:** bij Moeilijk zet het kind de komma in het quotiënt zelf met `,` (zoals bij ×).

## Te beslissen (de vader)
5. **Wanneer?** `docs/koers.md` zegt "wiskunde bevroren"; dit is een verbetering, geen fout. **Aanbeveling:** S1
   (Normaal) nu, want klein; S2 (Moeilijk) na de audit, voor Taal verdergaat.
6. **Neer met spatie, ook op Makkelijk?** **Aanbeveling:** nee, Makkelijk blijft zoals nu ("Haal de 2 neer. Welk getal
   krijg je?"): daar leert hij wat neerhalen is. De stippellijn wel, op Makkelijk en Normaal.
7. **Neer op Moeilijk:** typt hij het cijfer zelf (zoals op papier), of mag spatie ook? **Aanbeveling:** zelf typen,
   en geen stippellijn: op Moeilijk geen hulp.

## Fasen (na "actie")
- **S1 · 0.42.0 — Normaal:** de vraag wordt de soort stap; de cursor staat in de staartdeling; neer = spatie, met de
  stippellijn; de stappen en het nakijken blijven. Makkelijk blijft zoals nu (+ de stippellijn, als vraag 6 ja is).
  Klein (alleen `StaartInvoer` en de kern geeft de soort stap).
- **S2 · 0.43.0 — Moeilijk en Heel moeilijk:** het nieuwe rooster voor de staartdeling (zelf navigeren met de
  pijltjes, de komma met `,`), nakijken bij Enter (fout = de eerste foute tussenregel), F1 per blok. Groot: eerst
  een korte inventaris (wat de staartdeling nu kan: rest, komma, nullen in het
  quotiënt, lange delers).
- Elke fase: tests, beelden vergeleken (alleen de staartdeling mag verschillen), tmux 80×24, pull request.
- Geen databankmigratie: het antwoord wordt bewaard zoals nu (`stapfouten` in extra).
