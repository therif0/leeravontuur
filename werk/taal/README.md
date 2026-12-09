# Taal: de kaart (L3–L6, tot de demo en daarna)

**Status:** in overleg (10/12/2026). De vader koos op 10/12 dat de weken die over zijn na Wiskunde ook naar Taal gaan.
Deze kaart legt de 24 bronbestanden in deze map en het plan [docs/taal.md](../../docs/taal.md) samen, zoals
[werk/wiskunde/README.md](../wiskunde/README.md) dat deed voor Wiskunde. **Er wordt niets gebouwd voor de vader de
vragen onderaan beantwoordt en "actie" zegt.**

## Hervatten (na een compact: lees eerst dit)
- **Nu:** de kaart ligt bij de vader (de vragen per cluster). Wiskunde W8 en W9 worden ondertussen gebouwd.
- **Wacht op de vader:** de antwoorden op "De vragen" hieronder, en welke clusters vóór 31/1 komen.
- **Bewijs per versie:** zoals bij Wiskunde (de suite, de lange aapjestest, Gemengd, tmux 80×24 en 120×40).
- **Valkuilen:** een woordenlijst of tekst voor het kind wordt altijd door de vader nagekeken vóór ze in `main` komt;
  geen geluid; ASCII-modus zet accenten om (oefeningen met é, ë werken daar niet); hoogstens 10 per menu.

## Wat er al is
- **Zinsontleding › Zinsdelen** (0.25): pv, o, lv, mv, wwg, nwg, bwb; stap voor stap of vrij kleuren; de zinnenmachine
  + een nagekeken lijst + eigen zinnen van de ouder. De woorden van een zin kennen al (deels) hun woordsoort.
- **Werkwoordspelling** (0.26): tegenwoordige tijd, verleden tijd zwak en sterk, voltooid deelwoord, zet in de
  verleden tijd; een lijst van 144 werkwoorden met alle vormen.
- In het menu staan al (grijs, "komt binnenkort"): **Woordsoorten**, **Spelling**, **Woordenschat**, **Begrijpend
  lezen**.

## De bouwstenen (wat overal terugkomt)
| | Bouwsteen | Waarvoor | Bestaat? |
|---|---|---|---|
| TB1 | **Woorden aanduiden in een zin** (spatie per woord, kleuren) | woordsoorten, hoofdletters en leestekens, de foutenjager | ja, het invoer-object van Zinsdelen |
| TB2 | **Een gatenwoord** (typ wat ontbreekt: `de kip_en`, `hij word_`) | spelling, werkwoorden | ja, het gewone antwoordvak; een gatenwoord-weergave is nieuw (klein) |
| TB3 | **Meerkeuze** (B1) en de **ordenlijst** (B2) | woordenschat, alfabetisch ordenen, een zin bouwen | ja (Wiskunde W1) |
| TB4 | **Een woordenlijst met een regel per woord** + herhalen per woord | alle spelling | nieuw: een JSON per regel (`inhoud/taal/…`), de herhaalbak met het woord als sleutel |
| TB5 | **Een leestekst** (tekst + vragen, "waar staat het?" licht op) | begrijpend lezen, tekstsoorten, literatuur | nieuw, het grootste stuk |

## De clusters (L3–L6)
| | Cluster | Bronbestanden | Bouwstenen | Grootte |
|---|---|---|---|---|
| **TC1** | **Woordsoorten** (het grijze domein) | [woordsoorten](woordsoorten.md) | TB1 | middel: het ontwerp staat al in taal.md (T2) |
| **TC2** | **Spelling van woorden** (regels) | [meervoud](meervoud.md), [verkleinwoord](verkleinwoord.md), [open-gesloten lettergreep](spelling-open-gesloten-lettergreep.md), [eindletters](spelling-eindletters.md), [ei-ij-au-ou](spelling-ei-ij-au-ou.md), [doffe klank](spelling-doffe-klank.md) | TB2, TB4 | groot (6 regels, woordenlijsten om na te kijken) |
| **TC3** | **Spelling: tekens en leenwoorden** | [hoofdletters-leestekens](hoofdletters-leestekens.md), [apostrof-trema-koppelteken](apostrof-trema-koppelteken-afkortingen.md), [leenwoorden](leenwoorden.md) | TB1, TB2, TB3 | middel |
| **TC4** | **Woordenschat** | [betekenisrelaties](betekenisrelaties.md), [figuurlijk taalgebruik](figuurlijk-taalgebruik.md), [samenstellingen-afleidingen](samenstellingen-afleidingen.md), [taalgebruik](taalgebruik.md) | TB3 | middel (lijsten om na te kijken: ±150 uitdrukkingen, ±50 spreekwoorden) |
| **TC5** | **Werkwoordspelling+** | [werkwoordspelling](werkwoordspelling.md) | bestaat | klein: "Alle tijden" (hebben/zijn erbij) |
| **TC6** | **Zinsontleding+** | [zinsontleding](zinsontleding.md) | TB1, TB3 | klein–middel: soorten zinnen, een zin bouwen en zinsdelen verplaatsen |
| **TC7** | **Begrijpend lezen** | [begrijpend-lezen](begrijpend-lezen.md), [tekstsoorten-conventies](tekstsoorten-conventies.md), [literatuur](literatuur.md) | TB5 | groot: Claude schrijft ±10 teksten per leerjaar, de vader leest ze na |

**Niet nu** (na de demo, of niet op de computer): [technisch-lezen](technisch-lezen.md) en
[klanken-alfabet](klanken-alfabet.md) en [klankzuivere woorden](spelling-klankzuivere-woorden.md) (vooral L1–L3,
samen met Wiskunde L1–L2); [luisteren-spreken](luisteren-spreken.md) (geluid); [zinnen-en-teksten-schrijven](zinnen-en-teksten-schrijven.md)
(vrije teksten kan het programma niet nakijken; later een checklist).

## Menu's (voorstel; de vader beslist)
De 6 domeinen van taal.md blijven (geen nieuw domein vóór de demo):
- **Woordsoorten:** Woordsoorten aanduiden (TC1).
- **Spelling:** Meervoud · Verkleinwoord · Open en gesloten lettergreep · d/t, b/p, ch/g aan het eind · ei/ij, au/ou
  · De doffe klank (-ig, -lijk) · Hoofdletters en leestekens · Trema, apostrof, koppelteken · Leenwoorden ·
  Gemengd (= 10).
- **Woordenschat:** Synoniemen en tegenstellingen · Uitdrukkingen en spreekwoorden · Woorden maken (samenstellingen,
  afleidingen) · Taal en mensen.
- **Werkwoordspelling:** + Alle tijden. **Zinsontleding:** + Soorten zinnen, + Zin bouwen.
- **Begrijpend lezen:** Teksten lezen (TC7).

## Planning tot de demo (3 weken, 11–31 januari; elke versie een eigen branch en PR)
| Versie | Wat (aanbeveling) | Waarom eerst |
|---|---|---|
| **T1 · 0.55.0** | TC1 Woordsoorten + TC5 Alle tijden | het ontwerp ligt klaar, de zinnen en werkwoorden bestaan; het grijze domein wordt het eerst echt |
| **T2 · 0.56.0** | TC2 Spelling van woorden (TB2, TB4) | wat het kind van het 4de–6de het meest oefent; de woordenlijsten kijkt de vader na in de PR |
| **T3 · 0.57.0** | TC4 Woordenschat + TC3 Hoofdletters en leestekens | lijsten, weinig nieuwe schermen |
| na de demo | TC6, TC3 (rest), TC7 Begrijpend lezen | TC7 vraagt eerst nagekeken teksten (tijd van de vader) |

Snijlijn als het krap wordt (in deze volgorde schrappen, nooit de stabiliteit): T3, dan de doffe klank en ei/ij uit
T2. Lukt alles sneller (W8–W9 vroeger af), dan schuift T1 naar december.

## De vragen (met de aanbeveling van Claude)
| # | Vraag | Aanbeveling |
|---|---|---|
| 1 | Welke clusters vóór de demo? | **T1, T2, T3** zoals hierboven; Begrijpend lezen na de demo |
| 2 | Woordsoorten op Makkelijk (4de) al met vz en vw (zoals Op.stap)? ([woordsoorten](woordsoorten.md)) | ja |
| 3 | Wie maakt de woordenlijsten (spelling, woordenschat)? | Claude, met per woord de regel en het leerjaar; de vader kijkt ze na in de PR |
| 4 | Spelling zonder dictee: welke vormen? | gatenwoord (TB2), foutenjager in een zin (TB1) en "welke schrijfwijze is juist?" (meerkeuze) |
| 5 | Herhalen per woord (een fout woord komt terug)? ([ei-ij-au-ou](spelling-ei-ij-au-ou.md)) | ja, de herhaalbak met het woord als sleutel |
| 6 | Lettergrepen splitsen als stap? ([open-gesloten](spelling-open-gesloten-lettergreep.md)) | ja op Makkelijk en Normaal; Moeilijk typt meteen |
| 7 | Verlengen als stap bij d/t aan het eind (hond → honden)? ([eindletters](spelling-eindletters.md)) | ja op Makkelijk en Normaal |
| 8 | Accenten en trema: typen of kiezen? ([apostrof-trema](apostrof-trema-koppelteken-afkortingen.md)) | kiezen (meerkeuze); typen alleen waar geen teken nodig is |
| 9 | Werkwoordspelling: een 6de onderwerp "Alle tijden"? ([werkwoordspelling](werkwoordspelling.md)) | ja (hebben/zijn erbij in de lijst) |
| 10 | Samenstellingen en afleidingen: Woordenschat of Spelling? ([samenstellingen](samenstellingen-afleidingen.md)) | Woordenschat, met de tussenletters (-s-, -e(n)-) op Moeilijk |
| 11 | Taalgebruik (formeel, dialect): een onderwerp "Taal en mensen" in Woordenschat? ([taalgebruik](taalgebruik.md)) | ja, maar na de demo; tussentaal alleen herkennen, nooit als juist antwoord |
| 12 | Begrijpend lezen: wie schrijft de teksten, hoeveel? ([begrijpend-lezen](begrijpend-lezen.md)) | Claude, 10 per leerjaar (L4–L6), de vader leest na; na de demo |
