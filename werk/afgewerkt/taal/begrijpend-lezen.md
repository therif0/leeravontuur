# Begrijpend lezen

**Status:** afgewerkt: gebouwd in T8 · 0.62.0 (therif0/leeravontuur#153), T9 · 0.63.0 (therif0/leeravontuur#154) en T10
· 0.64.0 (Tekst ordenen en verbeteren, therif0/leeravontuur#156). Uit het leerplan Op.stap; de keuzes staan in
`docs/taal.md` en op [de kaart van Taal](../../taal/README.md). De teksten schreef Claude; elk werd nagekeken door een
tweede agent. Zie ook [literatuur](literatuur.md) en [tekstsoorten](tekstsoorten-conventies.md).
**Vak › domein:** Taal › Begrijpend lezen · **Leerjaren:** L1–L6 · **Op.stap:** Lezen › Zinnen en teksten
lezen › Tekstbegrip (expliciete informatie, conclusies, interpretatie, evaluatie, informatie gebruiken, het leesproces
reguleren) · **Minimumdoelen:** 4-1.1.5–1.1.11, 6-1.1.3–1.1.7 · **Zie ook:** `docs/todo.md` (geparkeerd: wie schrijft
de leesteksten?), `docs/koers.md` (begrijpend lezen in de dagtaak van de zomer)

## Waarom
Begrijpend lezen staat grijs in het menu en is gepland voor de dagtaak (juni 2027). In de Vlaamse toetsen haalt
69 % van de leerlingen in het 6de de doelen voor leesbegrip. Op.stap verdeelt het in vragen die een programma met
meerkeuze goed kan stellen:
- **expliciete informatie** vinden (wat staat er letterlijk?);
- **verbanden** leggen: volgorde, oorzaak en gevolg, probleem en oplossing, middel en doel, hoofd- en bijpersonage;
- **verwijs- en signaalwoorden** volgen (L3–L6);
- **een conclusie** trekken uit wat er niet letterlijk staat (impliciet, L5–L6);
- **evalueren**: past de titel, wat denkt de auteur, is de tekst betrouwbaar (L5), vergelijk 2 auteurs (L5–L6);
- **leesstrategieën**: voor, tijdens en na het lezen.

## Wat het kind moet kennen en kunnen
| Leerjaar | Kunnen |
|---|---|
| L1–L2 | met hulp, bij een (voor)gelezen tekst: expliciete informatie; volgorde van gebeurtenissen; past de titel; een mening |
| L3 | met hulp: informatie uit verschillende delen combineren met verwijs- en signaalwoorden; verbanden (oorzaak-gevolg, probleem-oplossing, middel-doel, deel-geheel); wat denkt de auteur; past de titel |
| L4 | zelfstandig: expliciete informatie weergeven; een logische conclusie; wat denkt de auteur; past de titel; leesstrategieën |
| L5 | expliciet **en impliciet**; illustraties, schema's, grafieken in de tekst verklaren; standpunt van de auteur; **betrouwbaarheid**; 2 auteurs vergelijken; beïnvloedt de tekst mijn mening |
| L6 | idem; leesaanpak kiezen volgens het leesdoel |

## Oefeningen (voorstel)
Een korte tekst (± 150–400 woorden volgens het leerjaar, op 80 × 24 met scrollen) met 4–6 meerkeuzevragen:
| Soort vraag | Voorbeeld |
|---|---|
| Letterlijk | Hoe oud is Lotte? |
| Volgorde | Wat gebeurde eerst? |
| Oorzaak en gevolg | Waarom kwam de brandweer? |
| Verwijswoord | In zin 4 staat "hij". Wie is hij? (het programma licht de zin op) |
| Signaalwoord | "Toch ging ze naar buiten." Wat betekent *toch* hier? |
| Conclusie (impliciet) | Hoe voelde Lotte zich op het einde? (staat er niet letterlijk) |
| Titel | Welke titel past het best? |
| Auteur | Is de schrijver voor of tegen ...? |
| Betrouwbaar? (L5) | Welke bron is het betrouwbaarst: een reclamefolder, een encyclopedie, een blog? |
| Waar staat het? | het kind duidt de zin aan waar het antwoord staat (terugzoeken) |

## Leerstof
- **Voor het lezen:** titel en prentjes bekijken, wat weet ik al, waarom lees ik dit?
- **Tijdens:** stop bij een moeilijk woord (de zin rond het woord), volg verwijswoorden terug.
- **Na:** wat is het belangrijkste? kan ik het in één zin zeggen?
- **Signaalwoorden** (zie [taal-zinnen-en-teksten-schrijven.md](zinnen-en-teksten-schrijven.md)).
- **Terugzoeken:** het antwoord op een letterlijke vraag staat in de tekst; zoek het woord uit de vraag.

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `bl_eigen_kennis` | kiest wat hij zelf weet, niet wat in de tekst staat | "Wat zegt de tekst? Zoek de zin." |
| `bl_verwijs_dichtstbij` | neemt het dichtstbijzijnde naamwoord als verwijzing | "Lees de zin ervoor: wie past bij *hij*?" |
| `bl_letterlijk_impliciet` | zoekt letterlijk naar een antwoord dat afgeleid moet worden | "Het staat er niet letterlijk. Wat kan je eruit afleiden?" |

## Gekozen (Claude, zelfstandig, 12/12/2026; de ontwikkelaar kijkt na)
Gebouwd in T8 · 0.62.0 (`kern/taal/lezen.py`, `terminal/leestekst.py`, `inhoud/taal/lezen/teksten.json`).
- **Onderwerp:** Taal › Begrijpend lezen › **Teksten lezen** (`taal.lezen.teksten`). Alleen "reeks"; geen vrij
  oefenen. Niet in Gemengd (één vraag uit een lange tekst is te weinig per keer lezen; `gemengd=False` in het
  leerplan). Een foute vraag komt wel terug bij Herhalen, met de hele tekst.
- **Een reeks = één tekst** (de broodkruimel zegt "Een tekst", niet "Reeks van 10"): 6 vragen en 1–2 keer "Waar
  staat het?", dus 7–8 vragen. Eerst een tekst die het kind nog niet las. Alles juist = de bonus van een volle reeks.
- **Wie schrijft de teksten?** Claude: 10 teksten voor het 5de in de 4 leesdoelen (informeren 3: de bever, de
  sportdag met een tabel, het Atomium; instructie 2: pannenkoeken, een boon zien groeien; overtuigen 2: een brief aan
  de burgemeester, reclame voor SLIMMO; genieten 3: de verloren sleutel, de laatste penalty, kamperen in de tuin).
  115–190 woorden: op 80 × 24 is dat 2 à 3 keer scrollen. Een reviewer-agent keek alles na (feiten, één juist
  antwoord, verklapt niets, Vlaams); zijn verbeteringen zitten erin. De ontwikkelaar leest ze later na (de tabel in de PR).
- **Soorten vragen:** letterlijk, tabel, volgorde, oorzaak, verwijswoord, signaalwoord, woordbetekenis, conclusie
  (impliciet), hoofdgedachte/titel, doel van de tekst, feit of mening, betrouwbaar (reclame, welke bron). Altijd
  meerkeuze met 4 keuzes, elke foute keuze met een denkfout.
- **Waar staat het?** Na een letterlijke vraag (en een paar andere) kiest het kind de zin waar het antwoord staat
  (↑↓, Enter, of een klik op de zin). Daar wel een tweede kans (veel zinnen, raden lukt niet). Zolang die vraag nog
  volgt, toont het programma de zin niet en citeert de uitleg ze niet.
- **Het scherm** (80 × 24): bovenaan de tekst in een vak (de titel in de rand, PgUp/PgDn, het wieltje of een klik op
  PgUp/PgDn), daaronder de vraag en de keuzes, onderaan Tip. De zin waarover de vraag gaat ("de gekleurde zin")
  licht op, met ▸ in de kantlijn, en komt vanzelf in beeld. Na het nakijken licht de zin met het antwoord op. Het
  maatje staat er alleen als de tekst dan nog breed genoeg is (vanaf ±100 kolommen).
- **Tips:** 1 = de aanpak voor die soort vraag; 2 = "Het staat in alinea n" (alleen de alinea's met gewone tekst
  tellen; anders "in de tabel" of "in het lijstje"; de tekst scrolt ernaartoe) of een tweede aanpak; daarna de Leerstof (voor, tijdens en na het lezen, soorten vragen, signaalwoorden, feit of mening,
  leesdoelen).
- **Denkfouten (16):** `bl_eigen_kennis` en `bl_verwijs_dichtstbij` van hierboven; `bl_letterlijk_impliciet` werd
  twee codes: `bl_te_ver` (te ver afgeleid) en `bl_niet_alles` (maar een stukje gelezen). Verder
  `bl_woorden_uit_tekst`, `bl_volgorde`, `bl_oorzaak_gevolg`, `bl_signaal`, `bl_feit_mening`, `bl_betrouwbaar`,
  `bl_doel`, `bl_detail`, `bl_woord`, `bl_tabel`; bij "Waar staat het?" `bl_zelfde_woord` (een zin met een woord uit
  de vraag, maar zonder het antwoord) of `bl_terugzoeken`.
- **Leerjaren:** in T8 alleen teksten van het 5de; het 4de (Makkelijk voor het 5de) en het 6de (Moeilijk) krijgen
  die ook tot T9 hun eigen teksten brengt.
- **Open vraag 1–3:** beantwoord zoals de aanbeveling (Claude schrijft, 10 per leerjaar, waar staat het bij de
  letterlijke vragen).

## Open vragen
1. **Wie schrijft de teksten?** (geparkeerd in `docs/todo.md`) **Aanbeveling:** Claude schrijft per leerjaar teksten
   in de 4 leesdoelen (informeren, instructie, overtuigen, genieten), met de vragen en de zin waar elk antwoord
   staat; de ontwikkelaar leest ze na. Teksten van school kunnen er later bij (zoals de eigen zinnen bij Zinsontleding).
2. **Hoeveel teksten?** **Aanbeveling:** eerst 10 per leerjaar (L4–L6), genoeg voor de dagtaak van de zomer.
3. **Waar staat het antwoord** (een zin aanduiden) bij elke vraag als tweede stap? **Aanbeveling:** ja bij
   letterlijke vragen; het leert terugzoeken.

## Fasen
- [x] T8 · 0.62.0: het scherm Leestekst (TB5), Teksten lezen, 10 teksten 5de, Waar staat het?
- [x] T9 · 0.63.0: 10 teksten 4de en 10 teksten 6de, tekstsoorten en kenmerken, literatuur bij de verhalen
- [x] T10 · 0.64.0: Tekst ordenen en verbeteren (in dit domein)
