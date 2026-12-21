# Opruimen van `werk/`: elke status juist, het afgewerkte in `werk/afgewerkt/`

**Status:** afgewerkt (16/12/2026, deze pull request; de ontwikkelaar: "Subfolders per vak" en "actie" via het plan).

## Waarom
De ontwikkelaar (16/12): "heel wat nog niet verplaatst in 'afgewerkt', hoe komt het?"

**Oorzaak (een fout van Claude):** de regel van 7/12 (gebouwd en niets meer open → `werk/afgewerkt/`) werd alleen
toegepast bij de wiskunde van 9/12. Tijdens het zelfstandige werk (T1–T11, F1–F9, de PDCA, #180) werkte Claude alleen
de kaarten bij (`taal/README.md`, `frans/README.md`, `werk/README.md`), niet de statusregel van elk bronbestand, en
verhuisde niets. Zo stonden gebouwde bestanden nog als "idee" of "in aanbouw".

**Zodat het niet opnieuw gebeurt:** een regel in [werk/README.md](../README.md): in dezelfde pull request die iets
bouwt, wordt de status van het bronbestand "afgewerkt: gebouwd in (versie, PR)" en verhuist het bestand.

## Gekozen (de ontwikkelaar, 16/12)
- Submappen per vak: `afgewerkt/wiskunde/`, `afgewerkt/taal/`, `afgewerkt/frans/`; wat bij geen vak hoort, blijft
  direct in `afgewerkt/`.

## Inventaris (nagekeken tegen de CHANGELOG en de samengevoegde pull requests)
**Verhuisd naar `afgewerkt/taal/`** (21, elk met de versie en de PR in de statusregel):
- [x] T1 · 0.55.0 (#137): woordsoorten, werkwoordspelling (ook T11: de toekomende tijd; de rest in #157)
- [x] T2 · 0.56.0 (#138): meervoud, verkleinwoord, spelling-open-gesloten-lettergreep
- [x] T3 · 0.57.0 (#139): spelling-eindletters, spelling-ei-ij-au-ou, spelling-doffe-klank
- [x] T4 · 0.58.0 (#140): hoofdletters-leestekens, apostrof-trema-koppelteken-afkortingen, leenwoorden
- [x] T5 · 0.59.0 (#147): betekenisrelaties, samenstellingen-afleidingen
- [x] T6 · 0.60.0 (#148, #149): figuurlijk-taalgebruik, taalgebruik
- [x] T7 · 0.61.0 (#151, #152): zinsontleding
- [x] T8–T10 · 0.62.0–0.64.0 (#153, #154, #156): begrijpend-lezen, literatuur, tekstsoorten-conventies,
  zinnen-en-teksten-schrijven (vrij schrijven: #144)
- [x] T11 · 0.65.0 (#160): taal-check-en-act

**Verhuisd naar `afgewerkt/frans/`** (de hele map, 11): de kaart (README) en woordenschat, lidwoorden-naamwoorden
(#179), werkwoorden, voornaamwoorden, zinnen-vragen-ontkenning, lezen-vertalen-schrijven (#168, #143), cultuur, check,
compleet, in-het-frans (F1–F9, 0.99.0, 0.99.9–0.99.14).

**Verhuisd naar `afgewerkt/wiskunde/`** (42): de 40 bronbestanden die al plat in `afgewerkt/` stonden (W1–W9 en de
staartdeling), plus gemengd (0.99.8, #200) en getallenkennis (0.99.12, #207).

**Verhuisd naar `afgewerkt/`:** autonoom.md (het zelfstandige plan: klaar), windows-uitgave.md (0.75.0, #174).

**Blijft in `werk/`** (er is nog iets open; het open stuk staat in de statusregel):
- [x] `taal/README.md`: de kaart; alleen de ideeën "Niet nu" blijven: technisch-lezen, spelling-klankzuivere-woorden
  (#142), klanken-alfabet (alfabetisch ordenen gebouwd in 0.65.0; L1–L2 in #142), luisteren-spreken (#143)
- [x] `wiskunde/`: de kaart, breuken.md (A en B gebouwd in 0.49.0; C geparkeerd), getallen-tot-100,
  optellen-aftrekken-tot-100, tafels (L1–L2, na de demo), rekentaal (idee), splitsen (geparkeerd, #193)
- [x] `pdca.md`: gebouwd; open: het voorstel voor 1.0.0 (de ontwikkelaar beslist)
- [x] `avatar-aanpassen.md` (Fase D), `avatar-ouders`, `hervatten`, `windows-scholen`, `vaardigheidspunten`,
  `overzicht`, `licentie`, `issues` (#95), `structuur` (wacht op het nakijken)

## Ook rechtgezet
- [x] Statusregels: `wiskunde/breuken.md` ("GO"), `getallenkennis.md` ("klaar"), `structuur.md` (tot 0.99.14), de
  blokken **Nu** van autonoom, pdca, taal/README, windows-uitgave en avatar-aanpassen; de vinkjes van T10, T11, F2 en
  de PDCA.
- [x] Alle links: md-bestanden, CLAUDE.md, `docs/` en 23 docstrings in `kern/`, `terminal/` en `tests/`. Een
  linkcontrole (elke relatieve link en elk pad `werk/….md` bestaat): 0 fouten. Ook 3 oude kapotte links hersteld
  (`figuurpatronen.py`, `consistentie.md`, `vraagstukken-scherm.md`).
- [x] De structuurkaart (`leeravontuur structuur/`): de tegenhangers mee verhuisd.
