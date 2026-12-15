# Zelfstandig: heel Taal, dan heel Frans, dan een PDCA

**Status:** in aanbouw (goedgekeurd door de vader op 12/12/2026). De vader is een tijd weg en kan niet testen. Claude
werkt dit plan zelfstandig af: analyseren, bouwen, nakijken, pull requests, samenvoegen. De voortgang voor de vader
staat in het issue therif0/leeravontuur#141.

## Hervatten (na een compact: lees eerst dit)
- **Nu:** de PDCA naar 1.0.0 ([pdca.md](pdca.md)), module 0 (de basis, `pdca-0-basis`). 0.99.0 is samengevoegd
  (#184), mijlpaal 1 is gesloten. De agent van de vader nam 0.73–0.75 (avatar, Windows; nagekeken in #141).
- **Wacht op de vader:** niets (zie "Afspraken"). Wat hij later moet nakijken, staat per PR onder "Keuzes" en in de
  lijsttabellen.
- **Bewijs per versie:** `timeout 900 python3 -m unittest discover -s tests` · de lange aapjestest
  (`LEERAVONTUUR_AAP=3000 LEERAVONTUUR_AAP_SEEDS=20 LEERAVONTUUR_AAP_RONDES=3 … -p test_stabiliteit.py`) · Gemengd
  (`-p test_gemengd.py -k aapjes`) · tmux 80×24 en 120×40 (toetsen en muis, ASCII met `LANG=C`) ·
  `python3 docs/tools/handleiding.py` · `/code-review` · CI groen.
- **Valkuilen:**
  - deze sessie mag geen tags pushen, geen branches verwijderen en geen releases maken (proxy 403): zet ze in het
    issue #141 voor het script van de vader;
  - niets aan de repo veranderen terwijl de suite loopt;
  - op 120×40 valt het scherm Venster weg (één Enter minder in tmux);
  - de meerkeuze kiest met letters (a, b, c) en heeft geen tweede kans;
  - de Leerstof staat op 120×40 altijd naast de vraag: geen voorbeeldwoord dat het antwoord verklapt waar dat te
    vermijden is.

## Afspraken (de vader, 12/12/2026)
- Claude voegt elke versie zelf samen (merge-commit) na het volledige bewijs en een groene CI.
- Frans komt als derde vak in het hoofdmenu met de eerste Frans-versie (de enige verandering aan het hoofdmenu).
- Elke lijst of tekst voor het kind: Claude schrijft, een **onafhankelijke reviewer-agent** kijkt na (juist,
  eenduidig, de juiste regel, past bij het leerjaar, geen tweede juist antwoord, verklapt niets, Vlaams), Claude
  verbetert. De tabellen blijven in de PR; wat de vader later vindt, wordt een issue en een herstel.
- De Franse woordenlijst komt uit de woordvelden van [frans/woordenschat.md](frans/woordenschat.md); later
  vergelijken met Bijlage 1 (een issue).
- **Niet stoppen, parkeren:** een migratie, iets tegen een eerdere keuze, of een test die niet netjes lukt, wordt
  een issue met een voorstel; de rest gaat door. Een fout die blokkeert: meteen oplossen. Een fout die niet
  blokkeert: meteen een issue, opgelost in de volgende herstelversie (0.x.1, om de 2–3 versies).

## Buiten dit plan (elk een geparkeerd issue)
Taal L1–L2 (technisch lezen, klanken, klankzuivere woorden: na Wiskunde L1–L2) · luisteren, spreken en dictee
(geen geluid) · vrij schrijven (niet na te kijken) · de 3 vragen van W9. Issues: #142, #143, #144, #145.

## Open issues voor een herstelversie
- #155 zit in 0.64.1. #146 en #133 waren al opgelost in 0.60.1 en zijn nu gesloten.

## Versies (▶ = nu)
- [x] T4 · 0.58.0 Spelling (3) (therif0/leeravontuur#140)
- [x] T5 · 0.59.0 Woordenschat (1) (therif0/leeravontuur#147): Synoniemen en tegenstellingen (+ trappen van vergelijking, overkoepelende
  woorden), Woorden maken (samenstellingen, afleidingen; tussenletters op Moeilijk)
- [x] T6 · 0.60.0 Woordenschat (2) (therif0/leeravontuur#148): Uitdrukkingen en spreekwoorden, Taal en mensen, Gemengd
- [x] 0.60.1 herstel: #146 (Leerstof van Spelling), #133 (aanzicht) (therif0/leeravontuur#149)
- [x] T7 · 0.61.0 Zinsontleding+: Soorten zinnen, Zin bouwen, Gemengd (therif0/leeravontuur#151)
- [x] 0.61.1 herstel: #150 (zinnenmachine) (therif0/leeravontuur#152)
- [x] T8 · 0.62.0 Begrijpend lezen (1): de leestekst (TB5) + 10 teksten 5de (therif0/leeravontuur#153)
- [x] T9 · 0.63.0 Begrijpend lezen (2): 10 teksten 4de en 6de, tekstsoorten, literatuur (therif0/leeravontuur#154)
- [x] T10 · 0.64.0 Nakijkbaar schrijven: Zinnen verbinden (Zinsontleding), Tekst ordenen en verbeteren
  (Begrijpend lezen) (therif0/leeravontuur#156)
- [x] 0.64.1 herstel: #155 (een gat … in de ASCII-modus) (therif0/leeravontuur#159)
- [x] T11 · 0.65.0 Taal: check + act (therif0/leeravontuur#160)
- [x] F1 · 0.66.0 Frans: basis (hoofdmenu, `kern/frans/`, accentbalk, "bijna", le/la-kleuren) + Woordenschat (1)
- [x] F2 · 0.67.0 Frans: Woordenschat (2) (getallen, woordveld, structuren) + Lidwoorden en naamwoorden
- [x] F3 · 0.68.0 Frans: Werkwoorden (1) (être, avoir, -er, aller, faire; de vervoegtabel) (therif0/leeravontuur#164)
- [x] F4 · 0.69.0 Frans: Werkwoorden (2) (futur proche, passé composé) (therif0/leeravontuur#165)
- [x] F5 · 0.70.0 Frans: Voornaamwoorden (therif0/leeravontuur#166)
- [x] F6 · 0.71.0 Frans: Zinnen, vragen, ontkenning (therif0/leeravontuur#167)
- [x] F7 · 0.72.0 Frans: Lezen en vertalen (therif0/leeravontuur#169)
- [x] (agent van de vader) 0.73.0–0.74.0 avatar aanpassen, 0.75.0 Windows-uitgave (#170–#174; nagekeken in #141)
- [x] F8 · 0.76.0 Frans: Cultuur, Van buiten leren, Door elkaar (therif0/leeravontuur#178)
- [x] F9 · 0.77.0 Frans: check + act ([check](frans/check.md)) — #183
- [x] 0.99.0 Frans compleet ([compleet](frans/compleet.md)): #184, mijlpaal #1 gesloten
- [ ] ▶ PDCA naar 1.0.0 ([pdca.md](pdca.md)): module per module (handleidingproject; 1.0.0 kiest de vader)

## Werkwijze per versie
1. **Analyse** in het bronbestand: "Gekozen (Claude, zelfstandig, datum; de vader kijkt na)": de oefenvormen, de
   leerlijn per leerjaar, de denkfouten (≤ 2 regels, verklapt niets), tips → spiekbrief, de Leerstof, het scherm op
   80×24. De vraag bij elke keuze: wat is de beste ervaring voor een kind van 9–12? Wat leert het uit een fout?
2. **Inhoud:** de lijsten (regel + leerjaar per stuk) → de reviewer-agent → verbeteren.
3. **Bouwen** met de bestaande stukken (`Onderwerp` + leerlijn + `kern/catalogus.py` + `terminal/curriculum/`).
4. **Nakijken:** het bewijs hierboven, nieuwe tests, `/code-review`.
5. **Uitbrengen:** VERSIE, CHANGELOG, README; PR (Keuzes, bewijs, lijsten); groene CI → samenvoegen; het issue #141
   bijwerken (vinkje, tag en branch voor het script).

## Beslissingen onderweg (kort, per versie; de details in de PR onder "Keuzes")
- 12/12: de recurring "heartbeat" (een geplande taak om de 4 uur) werd door de sessie geweigerd; bij het wachten op
  de CI gebruik ik een eenmalige herinnering.
- T8: een reeks = één tekst (6 vragen + 1–2 keer *Waar staat het?*); eerst een ongelezen tekst; niet in Gemengd
  (wel in Herhalen, met de hele tekst); het 4de en 6de krijgen de teksten van het 5de tot T9; tip 2 noemt de alinea
  (alleen gewone tekst telt) of de tabel/het lijstje. De lange aapjestest vond een te lange vraag bij Synoniemen (T5):
  meteen hersteld, en een test kijkt nu elk kaartje na.
- T9: Tekstsoorten is een eigen onderwerp met korte stukjes (niet dezelfde teksten: een inhoudstafel of een kaart is
  geen tekst voor 6 vragen); literatuurvragen bij de verhalen (tot 8 vragen); de review vond geen fout antwoord, wel
  een spellingfout (plasticsoep) en feiten: het gsm-verbod geldt sinds 2025 in elke lagere school in Vlaanderen, dus
  de tekst van het 6de gaat over een gsm op zeeklassen; data kloppen met 2027.
- T10: twee onderwerpen uit kaartjes, geen nieuw domein; de nieuwe vorm "orden" in kern/kaartjes.py (Frans F6
  hergebruikt ze); na een fout staat de kolom in de juiste volgorde (de hele tekst in de kop paste niet op 80×24). De
  review vond een tweede juist antwoord (zv22: "maar") en een verkeerde denkfout (zv02): verbeterd.
- T11: de check (elk Taal-onderwerp × leerjaar × 300 vragen) vond geen fout; het leerplan naast wat er is: de ottt
  (L6) en het woordenboek/alfabet (L3, L5) ontbraken: gebouwd. *Alfabetisch ordenen* stond bij "niet nu" (samen met
  L1–L2), maar het is L3 en het woordenboek is een doel van L5: dat telt als ontbrekend, niet als een andere keuze. Wat
  docs/taal.md "later" noemt (scheidbare ww, bijvoeglijk vd, tekstoefening) bleef later: #157. Een herstel uit T1:
  hulp_beide telde in "zet" maar één hulpwerkwoord goed (verkeerd nakijken = meteen).
- F1: Frans = derde vak (Stoppen kreeg toets 0, het hoofdmenu is nu vol). 8 thema's i.p.v. ±450 woorden: 377, uit
  de woordvelden (de vergelijking met Bijlage 1: #161). De review vond o.a. dat de vorm uit de zin (*mange*, *oreilles*)
  fout gerekend werd en dat het gemarkeerde woord niet altijd het gevraagde was (*woensdagnamiddag*, *hoofdpijn*):
  alles verbeterd; *de morgen* bleef weg bij *le matin* (*morgen* = demain). De tests vonden te weinig keuzes bij de
  werkwoorden van een thema: aangevuld uit de andere thema's. De Leerstof (de woordenlijst) staat niet naast de vraag:
  ze verklapt het antwoord (`Onderwerp.leerstof_tijdens_vraag`).
