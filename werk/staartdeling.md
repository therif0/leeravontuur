# Staartdeling: zelf nadenken en zelf navigeren (#17)

**Status:** in aanbouw ("actie" voor S2, 7/12). **Nu:** S2 gebouwd (branch `staartdeling-s2`, pull request); wacht op het
akkoord van de vader. Daarna is #17 af. Uit `werk/issues.md` (de vader, 7/12: "#17: eerst een schets").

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
5. **Wanneer:** wiskunde is niet meer bevroren ("unfreeze it", 7/12; `docs/koers.md` aangepast). Volgorde zoals
   voorgesteld: S1 (Normaal) eerst, S2 (Moeilijk) daarna.

6. **Makkelijk = het stappenplan** (zoals nu): de vraag per stap, ook "Haal de 2 neer. Welk getal krijg je?"; geen
   spatie. Wel de stippellijn.
7. **Moeilijk:** hij typt het neergehaalde cijfer zelf, en **de stippellijn staat er ook**, ook als hij een fout cijfer
   neerhaalt. Is de uitkomst fout, dan licht de stippellijn op waar het misging (bv. het verkeerde cijfer
   neergehaald, of in de verkeerde kolom): leren uit fouten.

## Fasen (na "actie")
- [x] **S1 · 0.42.0 — Normaal:** de vraag wordt de soort stap; de cursor staat in de staartdeling; neer = spatie, met de
  stippellijn; de stappen en het nakijken blijven. Makkelijk blijft het stappenplan (+ de stippellijn).
  Klein (alleen `StaartInvoer` en de kern geeft de soort stap).
- [x] **S2 · 0.43.0 — Moeilijk en Heel moeilijk:** het nieuwe rooster voor de staartdeling (zelf navigeren met de
  pijltjes, de komma met `,`), de stippellijn, nakijken bij Enter (fout = de eerste foute tussenregel, en de
  stippellijn licht op waar het misging), F1 per blok. Groot: eerst
  een korte inventaris (wat de staartdeling nu kan: rest, komma, nullen in het
  quotiënt, lange delers).
### S2: inventaris (wat de staartdeling nu kan, 7/12)
- [x] Soorten: met rest (de rest staat onderaan), zonder rest, kommagetal (de nullen staan al in het deeltal).
- [x] Nullen in het quotiënt (een 0 = geen maal- en minregel, het volgende cijfer komt gewoon mee naar beneden).
- [x] Delers met 1 en 2 cijfers; hoogstens 6 cijfers in het deeltal, 5 cijfers in het quotiënt, 10 tussenregels.
- [x] Elke staartdeling begint met een maalregel (2000 van 2000 nagekeken): de regels zijn altijd maal, min, maal, min…
- [x] Bewaard: het getypte antwoord, de diagnose (staart_te_veel, staart_te_weinig, staart_maal, staart_min,
  staart_neer) en `stapfouten`. Geen nieuwe diagnose, geen migratie.
- [x] Herhalen en Gemengd oefenen gebruiken hetzelfde invoer-object: Moeilijk werkt daar ook.

### S2: hoe het werkt (keuzes van Claude, in de pull request)
- De regels wisselen vast af: maalregel (het − en de streep komen vanzelf), minregel (met de neergehaalde cijfers).
- Typrichting ← zoals bij Cijferen (r = omdraaien); het quotiënt typ je altijd van links naar rechts.
- Tab = volgende regel; ↑ boven de eerste regel = het quotiënt; → voorbij de laatste kolom = het quotiënt.
- Juist = het quotiënt klopt, en bij een rest staat die rest onderaan. Tussenfouten bij een juiste uitkomst tellen
  niet (beslissing 3).
- Fout: de eerste foute plaats (in het quotiënt, een maal-, min- of neerhaalfout) staat in het rood met ✘; bij
  neerhalen licht de stippellijn op. F1 zegt alleen in welk blok een redeneringsfout zit.

- Elke fase: tests, beelden vergeleken (alleen de staartdeling mag verschillen), tmux 80×24, pull request.
- Geen databankmigratie: het antwoord wordt bewaard zoals nu (`stapfouten` in extra).
