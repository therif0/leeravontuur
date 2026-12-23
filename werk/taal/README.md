# Taal: de kaart (L3–L6, tot de demo)

**Status:** afgewerkt: T1–T11 gebouwd (0.55.0–0.65.0, 9–12/12/2026). De bronbestanden staan nu in
[afgewerkt/taal/](../afgewerkt/taal/); hier blijven alleen de ideeën die niet gekozen zijn ("Niet nu"). De ontwikkelaar koos op
9/12 alle aanbevelingen hieronder en schoof de demo 6 maanden op. Deze kaart legt de bronbestanden en het plan
[docs/taal.md](../../docs/taal.md) samen, zoals [werk/wiskunde/README.md](../wiskunde/README.md) dat deed voor Wiskunde.

## Hervatten (na een compact: lees eerst dit)
- **Nu:** klaar: T1–T11 gebouwd en samengevoegd (0.55.0–0.65.0). Hier blijven alleen de ideeën onder "Niet nu".
- **Wacht op de ontwikkelaar:** niets; sinds 12/12 zelfstandig volgens [werk/afgewerkt/autonoom.md](../afgewerkt/autonoom.md) (de versies hieronder werden daar herverdeeld: T5–T11).
- **T3 in 3 commits:** (1) de lijsten `inhoud/taal/spelling/{eindletters,ei_au,doffe_klank}.json` (een gat als
  `"hon[d|t]"`, de eerste keuze is juist; `gat_uit` in `kern/taal/spelling.py`) + 3 onderwerpen (`taal.spelling.
  eindletters` prefix `el`, `taal.spelling.ei_au` prefix `ei`, `taal.spelling.doffe_klank` prefix `dk`) + leerlijnen +
  `tests/test_t3_spelling.py`; (2) de verlengstap (Makkelijk en Normaal: eerst het langere woord typen, dan het gat),
  Gemengd (een reeks over de 6 onderwerpen van Spelling), het menu (7 items), schermtests; (3) bewijs, documenten, PR.
- **Bewijs per versie:** de suite, de lange aapjestest, Gemengd, tmux 120×30 en 120×40 (toetsen en muis); VERSIE,
  CHANGELOG, README, `python3 docs/tools/handleiding.py`; een nieuw onderwerp in `NOG_TE_BESCHRIJVEN`.
- **Valkuilen:** een woordenlijst of tekst voor het kind wordt altijd door de ontwikkelaar nagekeken vóór ze in `main` komt;
  geen geluid; ASCII-modus zet accenten om (oefeningen met é, ë werken daar niet); hoogstens 10 per menu; bewaarde
  ids nooit hernoemen (de kern-ids van Zinsdelen en Werkwoordspelling blijven).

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
| **TC1** | **Woordsoorten** (het grijze domein) | [woordsoorten](../afgewerkt/taal/woordsoorten.md) | TB1 | middel: het ontwerp staat al in taal.md (T2) |
| **TC2** | **Spelling van woorden** (regels) | [meervoud](../afgewerkt/taal/meervoud.md), [verkleinwoord](../afgewerkt/taal/verkleinwoord.md), [open-gesloten lettergreep](../afgewerkt/taal/spelling-open-gesloten-lettergreep.md), [eindletters](../afgewerkt/taal/spelling-eindletters.md), [ei-ij-au-ou](../afgewerkt/taal/spelling-ei-ij-au-ou.md), [doffe klank](../afgewerkt/taal/spelling-doffe-klank.md) | TB2, TB4 | groot (6 regels, woordenlijsten om na te kijken) |
| **TC3** | **Spelling: tekens en leenwoorden** | [hoofdletters-leestekens](../afgewerkt/taal/hoofdletters-leestekens.md), [apostrof-trema-koppelteken](../afgewerkt/taal/apostrof-trema-koppelteken-afkortingen.md), [leenwoorden](../afgewerkt/taal/leenwoorden.md) | TB1, TB2, TB3 | middel |
| **TC4** | **Woordenschat** | [betekenisrelaties](../afgewerkt/taal/betekenisrelaties.md), [figuurlijk taalgebruik](../afgewerkt/taal/figuurlijk-taalgebruik.md), [samenstellingen-afleidingen](../afgewerkt/taal/samenstellingen-afleidingen.md), [taalgebruik](../afgewerkt/taal/taalgebruik.md) | TB3 | middel (lijsten om na te kijken: ±150 uitdrukkingen, ±50 spreekwoorden) |
| **TC5** | **Werkwoordspelling+** | [werkwoordspelling](../afgewerkt/taal/werkwoordspelling.md) | bestaat | klein: "Alle tijden" (hebben/zijn erbij) |
| **TC6** | **Zinsontleding+** | [zinsontleding](../afgewerkt/taal/zinsontleding.md) | TB1, TB3 | klein–middel: soorten zinnen, een zin bouwen en zinsdelen verplaatsen |
| **TC7** | **Begrijpend lezen** | [begrijpend-lezen](../afgewerkt/taal/begrijpend-lezen.md), [tekstsoorten-conventies](../afgewerkt/taal/tekstsoorten-conventies.md), [literatuur](../afgewerkt/taal/literatuur.md) | TB5 | groot: Claude schrijft ±10 teksten per leerjaar, de ontwikkelaar leest ze na |

**Niet nu** (na de demo, of niet op de computer): [technisch-lezen](technisch-lezen.md) en
[klanken-alfabet](klanken-alfabet.md) en [klankzuivere woorden](spelling-klankzuivere-woorden.md) (vooral L1–L3,
samen met Wiskunde L1–L2); [luisteren-spreken](luisteren-spreken.md) (geluid); [zinnen-en-teksten-schrijven](../afgewerkt/taal/zinnen-en-teksten-schrijven.md)
(vrije teksten kan het programma niet nakijken; later een checklist).

## Menu's (gekozen 9/12: het voorstel van Claude)
De 6 domeinen van taal.md blijven (geen nieuw domein vóór de demo):
- **Woordsoorten:** Woordsoorten aanduiden (TC1).
- **Spelling:** Meervoud · Verkleinwoord · Open en gesloten lettergreep · d/t, b/p, ch/g aan het eind · ei/ij, au/ou
  · De doffe klank (-ig, -lijk) · Hoofdletters en leestekens · Trema, apostrof, koppelteken · Leenwoorden ·
  Gemengd (= 10).
- **Woordenschat:** Synoniemen en tegenstellingen · Uitdrukkingen en spreekwoorden · Woorden maken (samenstellingen,
  afleidingen) · Taal en mensen.
- **Werkwoordspelling:** + Alle tijden. **Zinsontleding:** + Soorten zinnen, + Zin bouwen.
- **Begrijpend lezen:** Teksten lezen (TC7).

## Fasen (▶ = nu; elke versie een eigen branch en PR, gestapeld zoals W8–W9)
De demo schoof 6 maanden op (de ontwikkelaar, 9/12): alle clusters komen vóór de demo, in deze volgorde. Elke versie stopt
pas als het bewijs er is; meerdere versies na elkaar mag ("meerdere versies tegelijk") zodra de ontwikkelaar dat zegt.
- [x] **T1 · 0.55.0 · `t1-woordsoorten`** (in `main` 9/12, therif0/leeravontuur#137): TC1 Woordsoorten + TC5 Alle tijden.
  **Deelplan:** (1) De zinnen: elk woord van de nagekeken zinnen en van de zinnenmachine krijgt zijn woordsoort
  (vandaag deels; een test bewaakt dat er geen woord zonder soort meer is). (2) **Woordsoorten aanduiden**
  (`taal.woordsoorten.aanduiden`, het grijze domein wordt echt): het invoer-object van Zinsdelen (TB1), stap voor stap
  per woordsoort (zn → lidw → bn → ww → de rest; Makkelijk en Normaal) en vrij kleuren met Tab (altijd op Moeilijk),
  de kleuren per woordsoort uit taal.md. Leerlijn: Makkelijk (4de) zn, lidw, bn, ww, telw, vz, vw (vraag 2); Normaal
  + bijw; Moeilijk + vnw; Heel moeilijk alles. Denkfouten bn ↔ bijw (*snel*), telw ↔ lidw (*een*), vz ↔ bijw (*op*).
  Tips = de proefjes (*de/het* ervoor, kan je het vervoegen …), de Leerstof per woordsoort. (3) **Alle tijden**
  (`taal.werkwoordspelling.alle_tijden`, het 6de onderwerp, vraag 9): welke tijd is het (ott, ovt, vtt, vvt; keuze),
  zet in de tijd, hebben of zijn (denkfout `ww_hulpww`), de gebiedende wijs; de werkwoordenlijst (144) krijgt per
  werkwoord het hulpwerkwoord (Claude vult in, de ontwikkelaar kijkt na in de PR).
- [x] **T2 · 0.56.0 · `t2-spelling`** (in `main` 10/12, therif0/leeravontuur#138): TC2 Spelling (1): de woordenlijst met een regel per woord (TB4, `inhoud/taal/spelling/…`, met
  het leerjaar) en de herhaalbak per woord (vraag 5); het gatenwoord (TB2), de foutenjager in een zin (TB1) en "welke
  schrijfwijze is juist?" (vraag 4). Onderwerpen: Meervoud, Verkleinwoord, Open en gesloten lettergreep (splitsen als
  stap op Makkelijk en Normaal, vraag 6).
- [x] **T3 · 0.57.0 · `t3-spelling`** (in `main` 10/12, therif0/leeravontuur#139): TC2 Spelling (2): d/t, b/p, ch/g aan het eind (verlengen als stap op Makkelijk en Normaal,
  vraag 7), ei/ij en au/ou, de doffe klank (-ig, -lijk), Gemengd (spelling).
- [x] **T4 · 0.58.0 · `t4-spelling`** (in `main` 12/12, therif0/leeravontuur#140): TC3 Tekens en leenwoorden:
  Hoofdletters en leestekens (TB1: de woorden aanduiden), Trema, apostrof, koppelteken (kiezen, vraag 8; met het
  accent en de afkortingen, de ontwikkelaar 12/12), Leenwoorden. Daarmee telt Spelling 10 items.
- [x] **T5 · 0.59.0 · `t5-woordenschat`** (therif0/leeravontuur#147): TC4 Woordenschat (1): Synoniemen en tegenstellingen (+ trappen van
  vergelijking, overkoepelende woorden), Woorden maken (samenstellingen en afleidingen, de tussenletters op Moeilijk;
  vraag 10).
- [x] **T6 · 0.60.0 · `t6-woordenschat`** (therif0/leeravontuur#148): TC4 Woordenschat (2): Uitdrukkingen en spreekwoorden, Taal en mensen (vraag 11; tussentaal
  alleen herkennen, nooit als juist antwoord), Gemengd.
- [x] **T7 · 0.61.0** (in `main` 12/12, therif0/leeravontuur#151): TC6 Zinsontleding+: Soorten zinnen, Zin bouwen (de ordenlijst, B2), zinsdelen verplaatsen.
- [x] **T8 · 0.62.0** (in `main` 12/12, therif0/leeravontuur#153): TC7 Begrijpend lezen (1): het scherm Leestekst (TB5: de tekst, de vragen, "waar staat het?"
  licht op) + de teksten van het 5de (10).
- [x] **T9 · 0.63.0** (in `main` 12/12, therif0/leeravontuur#154): TC7 Begrijpend lezen (2): de teksten van het 4de en het 6de (10 + 10), tekstsoorten en
  literatuur (vraag 12).
- [x] **T10 · 0.64.0** (in `main` 12/12, therif0/leeravontuur#156): nakijkbaar schrijven ([zinnen-en-teksten-schrijven](../afgewerkt/taal/zinnen-en-teksten-schrijven.md)): Zinnen
  verbinden (in Zinsontleding), Tekst ordenen en verbeteren (in Begrijpend lezen); geen nieuw domein.
- [x] **T11 · 0.65.0** (branch `t11-taal-check`, [taal-check-en-act](../afgewerkt/taal/taal-check-en-act.md)): Taal: check + act (heel
  Taal nagekeken; de toekomende tijd en Alfabet en woordenboek erbij; #157 en #158 geparkeerd).
- [ ] **Bevroren (de laatste 2 weken vóór de demo):** alleen fouten; volledige test; generale repetitie.

Elke lijst voor het kind (woorden, uitdrukkingen, teksten) schrijft Claude met per stuk de regel en het leerjaar; de
ontwikkelaar kijkt ze na in de PR (vraag 3). Wat er al is, blijft werken; geen migratie (alleen nieuwe kern-ids).

## Gekozen (de ontwikkelaar, 9/12/2026: "Let's do your recommendations")
| # | Vraag | Gekozen |
|---|---|---|
| 1 | Welke clusters vóór de demo? | **alle**: T1–T8 hierboven (de demo schoof 6 maanden op) |
| 2 | Woordsoorten op Makkelijk (4de) al met vz en vw (zoals Op.stap)? ([woordsoorten](../afgewerkt/taal/woordsoorten.md)) | ja |
| 3 | Wie maakt de woordenlijsten (spelling, woordenschat)? | Claude, met per woord de regel en het leerjaar; de ontwikkelaar kijkt ze na in de PR |
| 4 | Spelling zonder dictee: welke vormen? | gatenwoord (TB2), foutenjager in een zin (TB1) en "welke schrijfwijze is juist?" (meerkeuze) |
| 5 | Herhalen per woord (een fout woord komt terug)? ([ei-ij-au-ou](../afgewerkt/taal/spelling-ei-ij-au-ou.md)) | ja, de herhaalbak met het woord als sleutel |
| 6 | Lettergrepen splitsen als stap? ([open-gesloten](../afgewerkt/taal/spelling-open-gesloten-lettergreep.md)) | ja op Makkelijk en Normaal; Moeilijk typt meteen |
| 7 | Verlengen als stap bij d/t aan het eind (hond → honden)? ([eindletters](../afgewerkt/taal/spelling-eindletters.md)) | ja op Makkelijk en Normaal |
| 8 | Accenten en trema: typen of kiezen? ([apostrof-trema](../afgewerkt/taal/apostrof-trema-koppelteken-afkortingen.md)) | kiezen (meerkeuze); typen alleen waar geen teken nodig is |
| 9 | Werkwoordspelling: een 6de onderwerp "Alle tijden"? ([werkwoordspelling](../afgewerkt/taal/werkwoordspelling.md)) | ja (hebben/zijn erbij in de lijst) |
| 10 | Samenstellingen en afleidingen: Woordenschat of Spelling? ([samenstellingen](../afgewerkt/taal/samenstellingen-afleidingen.md)) | Woordenschat, met de tussenletters (-s-, -e(n)-) op Moeilijk |
| 11 | Taalgebruik (formeel, dialect): een onderwerp "Taal en mensen" in Woordenschat? ([taalgebruik](../afgewerkt/taal/taalgebruik.md)) | ja, vóór de demo (T5); tussentaal alleen herkennen, nooit als juist antwoord |
| 12 | Begrijpend lezen: wie schrijft de teksten, hoeveel? ([begrijpend-lezen](../afgewerkt/taal/begrijpend-lezen.md)) | Claude, 10 per leerjaar (L4–L6), de ontwikkelaar leest na; vóór de demo (T7–T8) |
| | De menu's | het voorstel hierboven (geen nieuw domein, het hoofdmenu blijft) |

## Afwijkingen en kleine keuzes (bijhouden per versie)
**T1 · 0.55.0**
- Woordsoorten volgens de schoolgrammatica: *op*, *open*, *rond* bij een werkwoord (opstaan, opengaan) = bijw; een bn
  dat bij het werkwoord hoort (hij loopt *snel*) = bijw; *alle* = telw; *elk(e)*, *die*, *dat* (aanwijzend), *het*
  (als onderwerp) = vnw; *waar* = bijw; *dus* = vw. De persoonsvorm is altijd een ww.
- Losse woorden zonder soort in de zinnenlijsten kregen een eigen lijst `losse_woorden` in `woorden.json`.
- De denkfout van hebben of zijn heet `ws_hulpww` (niet `ww_hulpww`): alle nieuwe denkfouten van T1 beginnen met `ws_`.
- `min_woorden` in de leerlijn: een zin van 3 woorden ("Papa lacht.") is te kort om woordsoorten te zoeken.
- Het vak Stappen past niet voor 9 woordsoorten onder elkaar bij 80×24: de legende staat dan per twee, zonder
  klikzones; met de muis klik je dan nog eens op het woord en de woordsoort wisselt (zn → lidw → …).
- De melding na een fout heeft hoogstens 2 regels: daarvoor een korte vorm van elk proefje (`KORT`); het volledige
  proefje staat in de tip en de Leerstof. Een test bewaakt het.
- Alle tijden: het veld `hulp` bestond al voor de 144 werkwoorden (129 hebben, 15 zijn); nieuw zijn `hulp_beide`
  (vergeten, klimmen, kruipen, glijden, reizen: kan allebei, die komen niet in "hebben of zijn") en `geen_bevel`
  (25 werkwoorden waar een bevel vreemd is: zijn, weten, verliezen, vallen …). Hebben of zijn: de helft van de
  vragen met een zijn-werkwoord. Heel moeilijk heeft geen gebiedende wijs (te makkelijk); Makkelijk heeft geen vvt.
- Het antwoordvak van Alle tijden is 24 tekens breed (nieuwe invoer `tekst`; "hadden gesprongen").

**T2 · 0.56.0**
- De lijsten: meervoud 111, verkleinwoord 78, lettergreep 60 woorden. Leerjaar 2 = al gekend uit het 2de (komt
  vanaf Makkelijk). De leerlijn filtert alleen op `max_leerjaar` (geen aparte lijst `regels`): de regel staat per
  woord en het leerjaar beslist.
- De foutenjager staat vanaf het 4de (2 op 10 vragen in het 4de en 5de, 3 in het 6de, 4 in m1), niet in het 3de.
  De foutenjager kiest de typische fout (autos, tante's, baltje, autotje), niet een rare vorm.
- Bij de lettergreep staat de vraag altijd mee ("één pot → twee po_en"): *poten* en *potten*, *bomen* en *bommen*
  zijn allebei een woord. Bij het gat telt ook het hele woord als juist.
- Een vrije klinker (piano, menu) heeft geen splitsstap: daar is niets te splitsen tussen lang en kort.
- Een fout in een stap (het foute woord, het splitsen) telt zoals bij de werkwoordmachine: juist met een tweede
  kans (`eerste_fout` in het antwoord), de vraag komt in de herhaalbak.
- De denkfoutteksten bij een eerste fout noemen de regel, nooit het woord; de uitleg erna wel. Een test bewaakt dat.
- De spiekbrief toont alle regels van het onderwerp (niet gefilterd per leerjaar): kort genoeg, en een kind van het
  5de mag de uitzonderingen al zien.
- Het groepje van de herhaalbak heeft het onderwerp ervoor (`mv/stad`, `vk/stad`): zo tellen ze apart. Geen migratie.
- Het gewone antwoordvak neemt een apostrof alleen bij Spelling (`EXTRA_TEKENS`); de andere vakken veranderen niet.

**T3 · 0.57.0**
- De lijsten: eindletters 68, ei/ij-au/ou 69, doffe klank 52 woorden (wat minder dan de ±80/90/70 van het plan: geen
  woorden die je met de andere letters ook kan schrijven, zoals reis/rijs, eis/ijs, wei/wij).
- De keuzes in het gat staan op alfabet ("d of t", "ei of ij"): de volgorde verklapt niets.
- Het gat toont het lidwoord ("de kra_ (b of p?)"): *krab* en *krap* zijn allebei een woord. Kiezen toont de zin
  met ___ op de plaats van het woord.
- De verlengstap alleen bij d, t, b, p, g en ch met een langer woord (dag, lach); bij -cht (nacht), -ds (steeds) en
  woorden die je niet langer kan maken (toch, pech) meteen het gat. Een bijvoeglijk naamwoord verlengt met "een"
  (rond → een ronde), een werkwoord met "wij" (lach → wij lachen).
- Typen alleen bij de eindletters ("twee honden → één …", "wij lachen → ik …"); bij ei/ij en de doffe klank geen
  typvraag (het woord staat er niet zonder gat).
- De familie (ei/ij, au/ou) staat in de uitleg na het antwoord, niet in de tip: "treinen" zou het antwoord verklappen.
- *belangrijk* staat bij -lijk (het klinkt ook als -uk); de uitleg zegt "met ij".
- Doffe klank in het 3de: Makkelijk gebruikt de woorden van het 4de (er zijn geen woorden van het 3de of lager).
- Denkfouten: `el_d_t`, `el_dt` (hondt), `el_b_p`, `el_g_ch`, `el_cht`, `el_ds`, `el_woordbeeld`, `ei_woordbeeld`,
  `dk_ig_lijk`, `dk_uk`, `dk_ich`, `dk_heid`, `dk_voorvoegsel`, `sp_verleng`.
- Spelling › Gemengd: een reeks van **10** (`DOMEIN_AANTAL`, zoals een gewone reeks; Gemengd oefenen blijft 20), met
  de bestaande reeks van Gemengd oefenen (alleen wat al geoefend werd). Met één thema geldt "hoogstens 2 na elkaar"
  per onderwerp. Geen nieuwe opslag-id; Verder op het beginscherm kent de reeks ("spelling gemengd · 10 vragen").

**T4 · 0.58.0**
- Gekozen (de ontwikkelaar 12/12): hoofdletters = de woorden aanduiden die een hoofdletter krijgen (←→ en Spatie, of een
  klik); "Trema, apostrof, koppelteken" krijgt ook het accent (kiezen, 5de) en de afkortingen (typen, 6de); de
  menunaam blijft.
- De lijsten: hoofdletters 64 zinnen, leestekens 40 zinnen (in één lijst, `hoofdletters.json`), tekens 75
  woorden, leenwoorden 118 woorden.
- Hoofdletters en leestekens heeft drie vormen: aanduiden, de foutenjager (één woord met een hoofdletter te veel of te
  weinig; alleen aanwijzen, geen typstap: de verbetering is dan duidelijk) en het leesteken kiezen. Het leesteken
  is meerkeuze (. ? ! of , : geen); aanhalingstekens staan al in de zin (L5: de dubbele punt vóór wat iemand zegt).
  Haakjes zitten er niet in. Een hele zin is ook een geldig antwoord (het rapport toont de zin).
- Valkuilen in de zinnen: dagen, maanden, seizoenen, windrichtingen en *kerstboom* blijven klein; elk krijgt zijn eigen
  denkfout. Titels: alleen het eerste woord met een hoofdletter (*De verdwenen fiets*; verzonnen titels).
- Trema, apostrof, koppelteken: een woord zonder gat met zijn fouten (`{"woord": "zee-egel", "fouten": …}`) voor het
  koppelteken, de namen (Oost-Vlaanderen) en de afkortingen. Typen met de vraag "de jas van Mila = ___ jas. Wat komt
  op ___?". Bij *bv.* is *b.v.* ook juist. Hoofdletters tellen bij het typen niet mee (navo = NAVO), zoals overal in
  Spelling. In het 3de en 4de gebruikt het de woorden van het 5de (Op.stap begint pas in het 5de).
- Leenwoorden: het gat zit op de klank ("ca_ (deau of do?)"); een gat mag nu meer dan 2 keuzes hebben
  (`gat_fouten`). De foute vorm die kinderen schrijven komt eerst (*kado*). Weggelaten: /ee/ als *ai* (twijfel) en
  *hockey*. In het 4de de woorden van het 5de (anders maar 6 woorden).
- ASCII-modus (geen UTF-8): woorden met een trema of accent komen niet (de keuzes zouden er hetzelfde uitzien); het
  scherm zet `spelling.ZONDER_TEKENS`. Dat geldt ook voor *knieën* in Meervoud.
- Kiezen heeft geen tweede kans (zoals bij T2 en T3).
- Denkfouten: `ap_vergeten`, `ap_overal`, `ap_s_klank`, `ap_weglating`, `ac_vergeten`, `tr_vergeten`, `tr_koppel`,
  `kt_vergeten`, `kt_naam`, `af_punt`, `af_initiaal`, `af_letterwoord`, `lw_klank`, `hl_begin`, `hl_vergeten`,
  `hl_afleiding`, `hl_dag_maand`, `hl_richting`, `hl_klein`, `lt_einde`, `lt_komma`, `lt_komma_en`,
  `lt_dubbele_punt`, `lt_geen`.
