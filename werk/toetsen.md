# Toetsen: overhoring, toets en examen

**Status:** in aanbouw ("actie" op 23/12/2026 voor E1, en daarna voor alle volgende fasen: na elkaar, elk een eigen versie en pull request).

## Hervatten (na een compact: lees eerst dit)
- **Klaar:** E1 (1.26.0, de kern), E2 (1.27.0, branch `toetsen-e2`: het kind maakt een toets), E3 (1.28.0, branch `toetsen-e3`: tijd en toezicht) en
  E4 (1.29.0, branch `toetsen-e4`: de leraar maakt een toets), E5 (1.30.0, branch `toetsen-e5`: het verslag), E6 (1.31.0, branch `toetsen-e6`: delen), E7
  (1.32.0, branch `toetsen-e7`: de klas), E8 (1.33.0, branch `toetsen-e8`: de andere aanpassingen), E9 (1.34.0, branch `toetsen-e9`: automatisch
  samenstellen).
- **Nu:** alles tot en met E9 is gebouwd. Alleen E10 blijft, en die vraagt echte kinderen: laat er een paar een toets maken en leg hun tijd naast de raming.
  Zit ze er meer dan 20 % naast, dan nieuwe waarden in `raming.py`. Pas daarna verhuist dit bestand naar `werk/afgewerkt/`.
- **Voorstel:** E11, onderwerpen door elkaar in een examen (24/12), wacht op de antwoorden van de ontwikkelaar.
- **Bewijs:** `python3 -m unittest tests.test_toets_kern`, en 1000 toetsen per leerjaar met `LEERAVONTUUR_TOETSEN=1000` ervoor. E2:
  `tests.test_toets_afname`, lang met `LEERAVONTUUR_AAP_RONDES=20` ervoor. E3: `tests.test_toets_toezicht`, een test per rij van de 2 tabellen.
  E4: `tests.test_toets_bouwer`. E5: `tests.test_toets_verslag`. E6: `tests.test_toets_delen`. E7: `tests.test_toets_klas`. E8:
  `tests.test_toets_aanpassing`. E9: `tests.test_toets_automatisch`.
- **Valkuilen:** een toets hangt nooit af van wat een kind deed; het toeval komt altijd uit het startgetal, nooit uit `random` zelf.

## Waarom
De ontwikkelaar (23/12): het programma is vrij volledig; tijd voor een echt plan voor de examens, zo volledig mogelijk. Een ouder of leraar moet geen
toetsexpert zijn: het programma stelt een goede toets voor en zegt wat eraan ontbreekt. De leraar kiest, kijkt na en houdt toezicht; het
programma houdt alles bij. **Het verslag is dus minstens zo belangrijk als de toets zelf.**

## Gekozen (de ontwikkelaar, 23/12)
1. **Een aparte start**, los van het oefenen: `--toets` voor de leraar (met wachtwoord), `--toetsid K7M4P` om een toets meteen te openen.
2. **De leraar kiest** wat erin zit en hoeveel vragen, en ziet per soort oefening hoe lang dat duurt.
3. **Eerst nakijken:** alle vragen met oplossing en uitwerking (in het klad), daarna een volledig overzicht, dan pas publiceren.
4. **Automatisch samenstellen** uit wat het kind oefende; ook die toets kan gedeeld worden.
5. **Vooraf klaarzetten** met een tijdvenster of een exact uur. Vroeger of later: wachtwoord en reden. Te vroeg klaargezet = een aftelklok.
6. **Met tijdslimiet**, of zonder als de leraar dat kiest.
7. **Gestopt = dicht.** Alleen de leraar hervat, met wachtwoord en reden. De tijd eruit en weer erin staan in het verslag.
8. **Pauze** (toilet) met een toets en het wachtwoord: leeg scherm, de tijd loopt zichtbaar mee.
9. **Meer tijd of hulp** voor een kind met dyslexie of dyscalculie.
10. **Elke toets heeft een unieke titel en een ID**, en staat onder die titel in een eigen lijst in de rapporten.
11. **Delen met een deelcode**, met één klik op het klembord. Alleen als de andere versie hem precies zo begrijpt.
12. **De leraar kan de toets zelf proberen** (proefrit).
13. **Een rustig scherm:** geen avatar, de vraag in het midden. Overslaan mag, bladeren met `PgUp` en `PgDn`.

De 8 keuzes van ronde 2 en 3 (de ontwikkelaar, 23/12: akkoord met de aanbevelingen):
14. **Het slot op de deelcode is de vingerafdruk**, niet het versienummer.
15. **De toetsmap** brengt toetsen en resultaten van een klas samen, vóór de demo. Niet wachten op de Servermodus.
16. **Dezelfde vragen voor iedereen, in een andere volgorde per kind.** Voor wie ziek was of ernaast zit: variant B.
17. **De toetstijd staat stil** tijdens een pauze of onderbreking. Onderbrekingen staan daarom bovenaan in het verslag.
18. **Overhoring zonder tijdslimiet;** toets en examen standaard met.
19. **Het gewone programma toont niet dat er een toets klaarstaat.** Eén weg naar de toets, voor thuis en school.
20. **50 punten voor het inleveren,** nooit voor de score, en alleen als minstens de helft is ingevuld. In de klasstand geen.
21. **Eerst deze aanpassingen:** meer tijd, in delen, spelfout telt niet, en de vinkjes. Rekenhulp later: die vraagt nieuwe schermen.

Dit vervangt uit ronde 1: de toets bij *▶ Verder*, zelf verdergaan na een onderbreking, standaard geen tijdslimiet, andere vragen per kind, en
"een antwoord veranderen komt later" en "de laatste vraag mag nog af". Wie vrij mag bladeren, wil een antwoord ook verbeteren: dat kan tot het inleveren.

## 3 soorten, één bouwer
| | Overhoring | Toets | Examen |
|---|---|---|---|
| Waarvoor | zit de les van deze week erin? | een hoofdstuk afsluiten | een heel vak, na een periode |
| Stof | 1 of 2 onderwerpen | 2 tot 5 onderwerpen | hoogstens 8 domeinen |
| Voorstel | 10 vragen, ± 10 min | 20 tot 30 vragen, ± 30 min | 40 vragen in 2 delen, 2 × ± 30 min |
| Tijdslimiet | uit | aan | aan |
| Zegt iets over | dat onderwerp | elk onderwerp apart | elk domein, niet elk onderwerp |

Alles is te veranderen. De soort vult alleen het voorstel in.

## Hoeveel vragen heeft een onderwerp nodig? (berekend)
Regel "80 % juist = het kind kan het". Hoe vaak is dat oordeel fout?

| Vragen per onderwerp | kan het echt (90 %), maar zakt | kan het niet (50 %), maar slaagt |
|---|---|---|
| 3 | 27 % | 12 % |
| 5 | 8 % | 19 % |
| 6 | 11 % | 11 % |
| 10 | 7 % | 5 % |
| 20 | 4 % | 1 % |

- **Minder dan 5: geen oordeel. 5 tot 9: een aanwijzing. Vanaf 10: een oordeel.** De leraar mag eronder gaan, maar ziet dan wat het kost.
- **Eén leestekst, of één verhaal van het taaldossier, geeft hoogstens een aanwijzing,** ook met 10 vragen of meer: wie die ene tekst niet begrijpt,
  mist alles samen. Daarom telt één tekst voor hoogstens 5 vragen mee. Twee teksten kunnen dus wel een oordeel geven.
- Het resultaat staat **per onderwerp** voorop, de som erachter: wie 70 % haalt op 20 vragen, kan ook 50 of 90 % halen.

## De levensloop van een toets
```
ontwerp ─▶ nagekeken ─▶ gepubliceerd (krijgt een ID)
                              │
per kind:   wacht (aftelklok) ─▶ bezig ─▶ ingeleverd ─▶ nagekeken ─▶ vrijgegeven
                                 ▲   ▲        ▲
                     pauze ◀─────┘   │        └── tijd om
                  onderbroken ◀──────┘
```
- **Gepubliceerd = vast.** Iets veranderen maakt een kopie met een nieuw ID. Zo hoort elk resultaat bij precies één toets. Wat bij het ID hoort, staat bij
  *Delen*.
- **Eén poging per kind.** Een nieuwe poging geeft alleen de leraar, met een reden. De oude blijft staan.

## De leraar maakt een toets (`--toets`)
Het scherm na het wachtwoord: **Nieuwe toets · Mijn toetsen · Toets openen met een code · Resultaten**.

1. **Zelf of automatisch?** Soort, leerjaar, titel.
2. **De stof:** vak, dan onderwerpen aanvinken; ernaast *geoefend*, *beheerst*, *nog niet gezien* of *nog niet geleerd* (als het kind op deze computer oefent).
3. **De matrijs:** per onderwerp het aantal vragen (+ en −), het niveau en de punten. De raming telt meteen mee. Bij Teksten lezen, Korte teksten en
   het Taaldossier kiest de leraar het aantal **teksten**; ernaast staat hoeveel vragen dat zijn (meestal 8 of 9, in de tweede reeks 5 tot 7, een
   verhaal van het taaldossier 10). Een tekst komt altijd met al zijn vragen.
4. **Nakijken:** elke vraag met haar oplossing. Een vraag die je niet wil, wissel je of haal je weg.
5. **Opties:** wanneer, tijdslimiet, wanneer het kind zijn score ziet.
6. **Het overzicht**, dan publiceren. Daar staan het ID en de knop **Deelcode kopiëren**.

```
┌─ Nakijken voor je publiceert ─────────────────────────────────────── vraag 7 van 20 ─┐
│ Vraag 7 · Breuken optellen · Normaal · 2 min · 1 punt                                │
│                                                                                      │
│ 3/4 + 2/3 =                          Juist: 17/12  (ook goed: 1 5/12)                │
│                                                                                      │
│ Klad, zo kan het:                    Denkfouten die we herkennen:                    │
│   3/4 + 2/3                            5/7   tellers en noemers opgeteld             │
│   = 9/12 + 8/12                        5/12  gelijknamig, maar de tellers vergeten   │
│   = 17/12                                                                            │
│                                                                                      │
│ [W] andere vraag   [X] weg   [PgDn] volgende                                         │
└──────────────────────────────────────────────────────────────────────────────────────┘
```
```
┌─ Voor je publiceert ─────────────────────────────────────────────────────────────────┐
│ Titel      Breuken hoofdstuk 4                      ID  K7M4P   (na publiceren)      │
│ Soort      toets · 5de leerjaar · 20 vragen · 20 punten                              │
│ Duur       raming 28 min · tijdslimiet 35 min · Tom (aanpassing) 44 min              │
│ Wanneer    di 12/1/2027, start tussen 9.00 en 9.15 u.                                │
│                                                                                      │
│ Onderwerp                 vragen   niveau             punten   raming                │
│ Breuken herkennen              5   1 makkelijk, 4 n.       5    5 min                │
│ Breuken vergelijken            5   1 makkelijk, 4 n.       5    3 min                │
│ Optellen en aftrekken         10   3 makkelijk, 7 n.      10   20 min                │
│                                                                                      │
│ ✔ elk onderwerp al geoefend     ✔ minstens 5 vragen per onderwerp                    │
│ ✔ alle 20 vragen nagekeken      ! 5 van 20 zijn meerkeuze (gokkans 25 %)             │
│                                                                                      │
│ [P] proefrit   [T] terug   [Enter] publiceren                                        │
└──────────────────────────────────────────────────────────────────────────────────────┘
```

### De controles
| Controle | Als het niet klopt |
|---|---|
| Elk onderwerp is al geleerd (de lijst *Nog niet geleerd*, 1.24.0) | "Mila leerde *Procenten* nog niet in de klas." |
| Elk onderwerp is al geoefend | "Mila oefende *Procenten* nog niet." |
| Minstens 5 vragen per onderwerp (een examen: per domein) | "Met 3 vragen weet je nog niets over *Breuken vergelijken*." |
| ± 1 op 4 *Makkelijk*, de rest *Normaal*; de eerste 2 vragen makkelijk | stelt de verdeling voor |
| *Makkelijk* bestaat voor dit onderwerp | "*Procenten* heeft geen Makkelijk in het 4de leerjaar: alle vragen zijn Normaal." |
| Niet alleen meerkeuze, als het onderwerp ook typen heeft | kiest eerst getypte vragen, tot minstens de helft getypt is |
| De duur past: hoogstens 40 minuten per deel | "± 50 minuten: maak er 2 delen van, of haal 12 vragen weg." |
| Genoeg verschillende vragen: nooit 2 keer dezelfde in één toets | "Van *Breuk en kommagetal* zijn er hier maar 5 verschillende vragen." |
| Genoeg verschillende vragen voor een variant B zonder herhaling | "Voor een variant B van *Breuk en kommagetal* zijn er te weinig verschillende vragen." |
| Geen vragen die het kind deze week al kreeg | wisselt ze |
| De titel van een nieuwe toets bestaat nog niet | vraagt een andere titel |

Alleen een dubbele titel van een **nieuwe** toets houdt je tegen; bij al de rest beslist de leraar. Wat hij negeerde, staat in het overzicht. Een
geïmporteerde toets houdt altijd zijn titel en ID, ook als die titel hier al bestaat: de lijst toont dan het ID ernaast.

**Zonder Makkelijk.** *Makkelijk* is de leerstof van een jaar lager. In het 3de bestaat het dus voor geen enkel onderwerp. Is de leerstof van een jaar lager
precies dezelfde (bv. *Teksten lezen* in het 4de), dan bestaat het ook niet echt; Frans heeft het dan wel, want daar staat de vraag op Makkelijk in het
Nederlands. Geteld in 1.26.0: in het 4de hebben 22 van de 116 onderwerpen geen Makkelijk, in het 5de 6 van de 121 en in het 6de 6 van de 123. Zonder Makkelijk zijn alle vragen Normaal en begint de toets met de 2 kortste vragen.

### Hoe lang duurt een vraag?
Eerst een vaste waarde per soort, zodat de raming er altijd is. Dit zijn **schattingen**, nog niet gemeten:

| Soort | Min | Bijvoorbeeld |
|---|---|---|
| kort | 0,5 | meerkeuze, vergelijken, een tafel, ja of nee |
| gewoon | 1 | een getal of een woord typen, ordenen, spelling |
| met klad | 2 | breuken optellen, cijferen, een tabel invullen, een zin ontleden |
| lang | 4 | vraagstuk, staartdeling |
| leestekst | 5 + 1 per vraag | de tekst telt als één geheel met al zijn vragen |

- Heeft het kind genoeg eigen tijden (`tijd_ms` staat bij elk antwoord), dan telt zijn eigen mediaan. Genoeg = 10 antwoorden op dat onderwerp. Bij een
  klas: het traagste kwart. Een leestekst houdt de vaste waarde: het lezen zelf zit alleen in de tijd van de eerste vraag.
- **Tijdslimiet = raming + 25 %**, naar boven afgerond op 5 minuten. De leraar kan dat veranderen.
- **Tijd en punten zijn 2 dingen.** Elke vraag is één punt, tenzij de leraar iets anders kiest. Anders weegt één vraagstuk 8 keer zo zwaar als een
  meerkeuzevraag, alleen omdat het langer duurt.

### Automatisch
De leraar geeft een vak en een duur ("Wiskunde, 30 minuten"); het programma vult de matrijs in en gaat naar stap 3. Alles blijft te veranderen.
- **Alleen wat geoefend is, en nooit wat bij *Nog niet geleerd* staat.** Ongeveer de helft *bezig*, een kwart *fris houden* (lang niet geoefend), een kwart *beheerst*. De standen
  bestaan al (`reeks.stand`).
- **Voor meer kinderen:** onderwerpen die minstens 3 op de 4 kinderen oefenden.
- **Grens:** wat geoefend en geleerd is, staat per kind op deze computer. Bij een ouder of coach klopt dat; in een klas met 20 computers weet de
  computer van de leraar niets, tenzij de kinderen er ook op staan. Anders start "automatisch" vanaf het leerjaar, en zegt het overzicht dat
  *geleerd* en *geoefend* niet nagekeken zijn.
- In de deelcode zit nooit een naam of een resultaat van een kind.

### Proefrit
Precies wat het kind ziet, met klok, bladeren en inleveren, maar er wordt niets bewaard (zoals `--demo`). Het programma vergelijkt de tijd van de
leraar met de raming; de tijd van een volwassene zegt niets over die van een kind, dus de raming verandert er niet door.

## Delen: de deelcode en het ID
**De code is een recept, geen kopie.** Ze bevat de matrijs, de opties en per vraag een startgetal; het programma maakt er dezelfde vragen mee.
Gemeten op 1.23.2, alle 126 onderwerpen, 5de leerjaar:

| | 20 vragen | 30 vragen | 40 vragen |
|---|---|---|---|
| recept (deelcode) | ± 340 tekens | ± 430 | ± 510 |
| de vragen zelf (bestand) | ± 2800, tot 9000 | ± 3900 | ± 4900, tot 13 700 |

- **Zelfde recept, zelfde vragen:** ja, voor 126 van de 126, ook op Python 3.11, 3.12 en 3.13.
- **Een oudere versie, zelfde recept:**

| Gemaakt in | Onderwerpen met precies dezelfde vragen in 1.23.2 |
|---|---|
| 1.21 tot 1.23.1 | 126 van 126 |
| 1.15 | 118 van 121 |
| 1.10 | 107 van 120 |
| 1.4 | 95 van 120 |

De zorg van de ontwikkelaar klopt dus: een andere versie kan stil andere vragen maken. Maar het versienummer is een te grof slot: dan werkt een
code na elke kleine update niet meer.

**Daarom een vingerafdruk.** In de code zit een controlegetal van alle vragen, keuzes en oplossingen. De andere computer maakt de vragen en
rekent het na. Klopt het: identieke toets. Klopt het niet: weigeren, met "Deze toets is gemaakt met 1.24.0. Jij hebt 1.31.0, en die maakt vraag 3 en 9
anders. Werk bij, of vraag het toetsbestand."

**Het toetsbestand** (`Breuken hoofdstuk 4.toets`) bevat de vragen zelf en hangt niet af van het recept. Vragen van 1.4.0 zijn in 1.23.2 allemaal nog
leesbaar. Een gepubliceerde toets wordt ook lokaal zo bewaard: een update tussen het klaarzetten en de dag zelf verandert niets.

**Het ID** komt uit de vingerafdruk: dezelfde toets heeft op elke computer hetzelfde ID. Daarom 5 tekens zonder O, 0, I en 1 (`K7M4P`), geen 4
cijfers: bij 50 toetsen is de kans op 2 dezelfde nummers met 4 cijfers al 12 %, met 5 tekens zelfs bij 200 toetsen minder dan 0,1 %.
- **Hoort bij het ID:** de vingerafdruk van de vragen, de titel, de soort, het leerjaar, de punten en de tijdslimiet. Eén daarvan anders = een ander ID.
- **Hoort er niet bij:** de dag, het venster om te starten en het toetswachtwoord. Een collega neemt dezelfde toets dus op een andere dag af, met
  hetzelfde ID.
- **Het slot op de deelcode kijkt alleen naar de vragen,** niet naar de titel of de tijd.

**De code is de oplossingensleutel.** Wie ze opent in het deel van de leraar, ziet alle antwoorden, en thuis heeft een ouder zijn eigen wachtwoord.
Kinderen krijgen alleen het ID. Dat staat bij de knop.

## Volgorde en variant B
- **De volgorde verschilt per kind**, binnen grenzen: de eerste 2 vragen blijven makkelijk (zonder Makkelijk: de 2 kortste), en een leestekst blijft samen
  met al zijn vragen, in hun eigen volgorde.
- **Elke vraag heeft een vast nummer**, dat van de oplossingensleutel. Het kind ziet zijn eigen telling ("vraag 7 van 20"); het verslag, de klaslijst en het
  bespreken met de klas gebruiken het vaste nummer.
- **Variant B:** zelfde matrijs, andere vragen. De leraar kijkt ze apart na. Ze heeft een eigen ID en staat in de lijst onder dezelfde titel, met een B.
  Ze komt in E4; de controle of er genoeg verschillende vragen voor zijn, zit al in E1.

## Het toetswachtwoord
- **Thuis** volstaat het wachtwoord van ouder/leraar.
- **In een klas** kiest de leraar een apart toetswachtwoord, **minstens 10 tekens**, nooit dat van ouder/leraar (dat mag 4 tekens zijn). Het zit
  gehasht in het toetsbestand, dus op 20 computers. Wie dat bestand heeft, kan het proberen te kraken; lukt dat, dan liggen alleen de toetsen open.
- Overal waar hieronder "wachtwoord" staat, werkt het toetswachtwoord van die toets, of op die computer dat van ouder/leraar.
- Het zit nooit in de deelcode: leraar B kiest zijn eigen.

## De toets starten
| Wanneer | Wat er gebeurt |
|---|---|
| Binnen het venster | het kind start zelf, zonder wachtwoord |
| Te vroeg | wachtwoord en reden, dan **klaarzetten** (aftelklok, start vanzelf om 9.00 u.) of **nu starten** |
| Te laat | wachtwoord en reden, dan **volle tijd** of **stoppen samen met de klas** |
| Geen venster ingesteld | altijd wachtwoord |

- De redenen staan klaar: *klas voorbereiden · te laat · ziek geweest · technisch probleem · andere* (dan typen). 20 keer een zin typen op 20
  computers doet niemand.
- Het venster gaat over het **starten**. Wie om 9.14 u. start, krijgt zijn volle tijd.
- Het uur komt van de computer en kan fout staan; het startscherm toont het groot. De duur wordt apart gemeten: aan de klok draaien geeft geen extra
  tijd.

## De toets maken
```
┌─ Toets: Breuken hoofdstuk 4 ──────────────────────────────────────────── nog 22 min ─┐
│ Mila                                                                  vraag 7 van 20 │
│              ●  ●  ●  ○  ●  ●  ▶  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·              │
│                                                                                      │
│                                                                                      │
│                                                                                      │
│                                 3       2                                            │
│                                ───  +  ───  =  ▁▁▁▁▁                                 │
│                                 4       3                                            │
│                                                                                      │
│                                                                                      │
│                                                                                      │
│ [PgUp] vorige  [PgDn] volgende  [Enter] bewaren  [Tab] klad                          │
└──────────────────────────────────────────────────────────────────────────────────────┘
```
- **De vraag in het midden**, ook horizontaal; het klad gaat rechts open als de vraag er een heeft. Dit bouwt verder op *Rustig* (`F3`), dat al
  alleen vraag, antwoord en klad toont. Leestekst, tabel en cijferen houden hun eigen plaats: die hebben de breedte nodig.
- **Uit tijdens de toets:** avatar, beweging, winkel, punten, badges, tips, leerstof, `F5` (*nog niet geleerd*), ✔ en ✘ in het klad. De eigen instellingen van het kind veranderen
  niet.
- **De balk:** ● ingevuld, ○ overgeslagen, · nog niet gezien, ▶ hier. Geen kleur voor juist of fout. Klikken mag.
- **De tijd** in minuten, zonder seconden. Bij 5 minuten één rustige melding. Het kind kan de tijd verbergen.
- **Na de laatste vraag** komt het overzicht. Inleveren kan alleen daar, dus nooit per ongeluk.
```
┌─ Inleveren? ─────────────────────────────────────────────────────────────────────────┐
│                                                                                      │
│                  17 vragen ingevuld, 3 nog leeg: vraag 4, 12 en 19                   │
│                                                                                      │
│                          [1] naar vraag 4     [2] inleveren                          │
│                                                                                      │
└──────────────────────────────────────────────────────────────────────────────────────┘
```
- **Leestekst:** daar bladert `PgDn` nu door de tekst. In een toets wisselt `Tab` tussen tekst en vraag: in de tekst blader je de tekst, in de vraag
  de vragen.
- **De tijd is om:** wat getypt is, telt, ook zonder Enter. De rest is *niet gemaakt*, niet *fout*.

## Toezicht: pauze, stoppen, hervatten
- **Pauzetoets: `F9`.** `Ctrl+Alt+Pause` komt niet aan in een terminal, `F11` is daar meestal volledig scherm, en `F1` tot `F5` en `F12` zijn al bezet. Geheim
  hoeft niet: zonder wachtwoord gebeurt er niets. `F9` staat niet op het scherm, wel in de handleiding.
- **Pauze:** `F9`, wachtwoord, reden (*toilet · even rust · andere*). Leeg scherm met alleen de pauzetijd. Verder ook met het wachtwoord.
- **Stoppen** (`Esc`): "Als je stopt, kan alleen je leraar je weer laten beginnen." Standaard staat op *Verder werken*.
- **Kruisje, crash of stroom weg:** elke 5 seconden wordt "nog bezig" bewaard. Tijd eruit = het laatste teken van leven, dus hoogstens 5 seconden ernaast.
- **Hervatten:** wachtwoord en reden, dan verder bij dezelfde vraag met alle antwoorden en het klad.
- **De toetstijd staat stil** tijdens een pauze of onderbreking.
- **Zolang een toets onderbroken is**, zijn *Leerstof* en de onderwerpen van die toets dicht in het gewone programma op die computer.
  Daar staat dan: "Je toets is nog niet klaar. Vraag je leraar om verder te doen." Dat is de enige plaats waar het gewone programma een toets noemt.
- **Nooit voor altijd dicht:** de leraar kan een onderbroken toets **afsluiten** (inleveren zoals hij is, met een reden). Doet niemand iets, dan gaan die
  onderwerpen na 7 dagen vanzelf open; de toets blijft onderbroken en het verslag zegt het.
- **`F12`** (melden) zet de tijd van een vraag stil. In een toets niet, anders is het een gratis pauze. Het toont er ook geen oplossing.
- **Een 2de venster:** nu mag "toch starten". Loopt er een toets, dan niet.

**Wat het programma niet kan:** een ander venster of de browser blokkeren. Een programma in een terminal ziet niet betrouwbaar dat een kind naar
een ander venster gaat. Dat is toezicht door de leraar, of een kioskstand door ICT. Dit hoort eerlijk in de handleiding.

## Aanpassingen: dyslexie, dyscalculie, zorg
**Bij het kind, niet bij de start.** De leraar stelt ze één keer in (Kinderen › kind › Aanpassingen); elke toets neemt ze over. Bij het klaarzetten
staan ze op het scherm en kan hij ze voor die ene keer veranderen. Alleen bij de start vergeet iemand het op een drukke ochtend.

**Bewaar de maatregel, nooit de diagnose.** "25 % meer tijd" zegt genoeg. "Dyslexie" is een gezondheidsgegeven van een minderjarige en maakt elke
export en elk resultaatbestand gevoelig. Het is ook niet nodig: volgens [HOGENT](https://www.hogent.be/sites/hogent/assets/File/Pdf_4-ReDiCoDi-wat.pdf)
vragen zulke maatregelen geen officiële diagnose, en [Vlaanderen](https://www.vlaanderen.be/onderwijs-en-vorming/ondersteuning-en-begeleiding-voor-leerlingen-cursisten-en-studenten/basis-en-secundair-onderwijs/redelijke-aanpassingen)
heeft geen vaste lijst van wat redelijk is.

| Maatregel | Vooral bij | Hoe |
|---|---|---|
| **Meer tijd** | allebei | + 25 %, + 50 %, eigen getal, of geen limiet. [Gezondheid en Wetenschap](https://www.gezondheidenwetenschap.be/richtlijnen/leerstoornissen) noemt 20 à 30 % bij dyslexie |
| **In delen** | allebei | na elk deel vanzelf een pauze |
| **Spelfout telt niet** | dyslexie | buiten Spelling en Werkwoordspelling: bijna juist gaat naar de leraar, niet naar *fout* |
| **Meer lucht** | dyslexie | een leestekst met een lege regel tussen de zinnen |
| **Voorgelezen** | dyslexie | alleen een vinkje voor het verslag: het programma heeft geen geluid |
| **Rekenhulp** | dyscalculie | later: tafelkaart, maattabel, E T H boven de kolommen (bestaat al bij Cijferen) |
| **Rekenmachine mag** | dyscalculie | alleen een vinkje voor het verslag |

- **De hulp mag niet meten wat de toets meet.** Een tafelkaart bij *Tafels*: het programma waarschuwt en zet ze bij die vragen uit, tenzij de leraar
  ze toch wil.
- **Niet minder vragen per onderwerp:** onder 5 is er geen oordeel meer. Liever in delen.
- Het verslag toont wat er gold ("44 min in plaats van 35, rekenhulp aan"). Het kind en zijn buur zien daar niets van.

## Het verslag
```
┌─ Toetsen › Breuken hoofdstuk 4 (K7M4P) › Mila ───────────────────────────────────────┐
│ 16 op 20 · 32 van 35 min gewerkt                                                     │
│ ! 1 onderbreking, 3 min · 1 pauze, 4 min                                             │
│                                                                                      │
│ Breuken herkennen         5/5    aanwijzing: zit goed                                │
│ Breuken vergelijken       4/5    aanwijzing: zit goed                                │
│ Optellen en aftrekken     7/10   bijna · 2 keer tellers en noemers opgeteld          │
│                                                                                      │
│  8.52  klaargezet door de leraar            "klas voorbereiden"                      │
│  9.00  gestart (aftelklok)                                                           │
│  9.17  pauze · 9.21 verder                  4 min   "toilet"                         │
│  9.30  venster gesloten · 9.33 hervat       3 min   "per ongeluk op het kruisje"     │
│  9.39  ingeleverd                           vraag 12 leeg                            │
└──────────────────────────────────────────────────────────────────────────────────────┘
```
- **Rapporten › Toetsen:** een lijst per titel, met datum, ID en hoeveel kinderen klaar zijn. Open je er een, dan zie je de kinderen; daarna één kind.
- **Onderbrekingen en pauzes bovenaan,** met hoe vaak en hoe lang. De toetstijd staat dan stil, dus wie de stekker uittrekt, wint denktijd. De leraar
  moet dat meteen zien.
- **Per kind:** score, oordeel per onderwerp, denkfouten, elk antwoord met het klad, de tijd per vraag, veranderde antwoorden, de tijdlijn met alle redenen,
  de aanpassingen, de versie van het programma.
- **Per klas:** welke vraag ging bij bijna iedereen fout? Dat zegt meer over de les of de vraag dan over het kind.
- **Alsnog goed of half goed**, met een reden. Bewaarde antwoorden kunnen niet veranderen (de databank weigert het), dus de verbetering komt ernaast:
  het verslag toont allebei.
- **Kind:** ziet zijn resultaat na het vrijgeven, als "16 op 20" en per onderwerp *zit goed · bijna · nog oefenen*. Daarna **bespreken**: de foute vragen
  met uitleg, en ze gaan in de herhaalbak.
- **Vrijgeven = meetellen.** Tot dan weten het niveau, *★ Voor jou* en de herhaalvragen niets van de toets: anders ziet het kind daar al hoe het ging. Bij
  het vrijgeven tellen de antwoorden mee zoals de leraar ze verbeterde.
- **Export** zoals het rapport (CSV en JSON), plus een verslag om af te drukken.

## In een klas: 20 computers
Dit is het grootste gat. Alles staat op de computer waar het gebeurt: de leraar maakt de toets op de zijne, de kinderen werken op 20 andere, en
de resultaten blijven daar.

**De oplossing: een toetsmap** (een gedeelde map van de school, of een USB-stick), één keer ingesteld.
1. Publiceren zet het toetsbestand in de map. `--toetsid K7M4P` zoekt eerst op de computer, dan in de map. Niemand plakt 20 keer een code.
2. In het bestand zit het gehashte toetswachtwoord. Zo werkt zijn wachtwoord op elke computer.
3. Inleveren schrijft een **resultaatbestand** in de map. Lukt dat niet, dan blijft het op de computer staan en probeert het programma later opnieuw.
4. *Resultaten* bij de leraar leest de map: één lijst, wie klaar is en wie niet.
5. Vrijgeven schrijft het verbeterde resultaat terug in de map. De computer van het kind haalt het op bij de volgende start; pas dan telt het daar mee.

Een kind dat op die computer niet bestaat, typt voornaam en klasnummer. In een map die kinderen kunnen lezen, mogen geen oplossingen of resultaten
zichtbaar staan: ICT stelt de rechten in, het programma maakt de inhoud onleesbaar voor wie het bestand gewoon opent. Een echte kluis is dat
niet. De *Servermodus* (docs/koers.md) lost dit later helemaal op; de toetsmap is de weg tot dan.

## Zo bouwen we het, tenzij de ontwikkelaar nee zegt
- Alles in `algemeen`: **geen migratie**. Tot het vrijgeven staan de antwoorden daar, bij de toets.
- **Pas bij het vrijgeven gaan ze naar `antwoorden`,** met modus `toets`, de verbetering van de leraar en de dag van de toets zelf. Nooit vroeger: het
  niveau en *★ Voor jou* lezen die tabel, en een rij erin kan niet meer veranderen. `bewaar_antwoord` neemt nu altijd het uur van nu; daar komt een
  uur bij. *Half goed* telt daar als *niet juist* (de tabel kent alleen juist of fout); het verslag toont de halve punten.
- Nieuw in `kern/lopend.py`: een reeks onthoudt nu alleen de vraag van nu. Vrij bladeren vraagt antwoord, klad en tijd **per vraag**. Dit is het
  zwaarste stuk.
- Vragen in een toets hangen niet af van wat een kind eerder deed (nu wel: gewichten en *recent gezien*). Anders maakt een recept op 2 computers iets
  anders.
- De vingerafdruk rekent op wat het kind ziet en wat juist is, niet op alle interne velden. Tussen 1.10 en 1.23 kregen veel vragen een extra leeg veld:
  dezelfde vraag, andere gegevens.
- Een test in de CI bewaart enkele oude deelcodes en toetsbestanden. Breekt een versie ze, dan staat dat in de CHANGELOG.
- *Snelrekenen* en *van buiten leren* doen niet mee (een andere manier van meten), en *Uit het geheugen* (Frans) ook niet: wie vrij mag bladeren, kan de
  zin opnieuw lezen. *Zelf schrijven* kan later, met punten door de leraar.
- Windows: een 2de snelkoppeling **Leeravontuur Toetsen**. Een leraar typt geen argumenten.
- Een toets heet nooit een voorspelling van de [Vlaamse toetsen](https://www.vlaanderen.be/onderwijs-en-vorming/vlaamse-toetsen).

## Voorstel: onderwerpen door elkaar (E11, wacht op "actie")
De ontwikkelaar (24/12): "Examens moeten onderwerpen kunnen mengen."

**Wat er nu is**
| | Nu |
|---|---|
| Scherm, overhoring en toets | al door elkaar, voor elk kind in een andere volgorde |
| Scherm, examen in 2 delen | door elkaar binnen een deel; deel 1 heeft dus andere onderwerpen dan deel 2 |
| Papier | altijd per onderwerp |
| Meer vakken in één toets | kan al, als de leraar de onderwerpen zelf aanvinkt; *Automatisch* neemt één vak |

**Voorstel:** één keuze bij *5. Opties*: **Volgorde** · *door elkaar* of *per onderwerp*. Ze geldt op het scherm en op papier.
- **Door elkaar:** elk onderwerp komt in elk deel (als het meer dan één vraag heeft), en op papier staan de vragen ook gemengd. Elke vraag krijgt daar
  haar eigen opdracht erbij, dus het zijn iets meer bladen.
- **Per onderwerp:** de vragen van één onderwerp staan samen, ook op het scherm. Handig voor jonge kinderen of een eerste overhoring.
- Een leestekst blijft altijd samen met zijn vragen, en elk deel begint met 2 makkelijke vragen.
- De nummers blijven dezelfde als in de verbetersleutel. Het verslag blijft per onderwerp.
- Een toets van vroeger verandert niet: zelfde vragen, zelfde volgorde, zelfde code.

**Vragen voor de ontwikkelaar**
1. Eén keuze voor scherm en papier samen? Aanbeveling: ja.
2. Wat staat er vooraf gekozen? Aanbeveling: *door elkaar*, bij alle 3 de soorten. Zo is het op het scherm al.
3. Mag *Automatisch* ook meer vakken nemen (bv. Wiskunde en Taal in één examen)? Aanbeveling: nee, een examen is per vak. Zelf aanvinken kan al.
4. Een heel domein in één keer aanvinken (bv. alles van Breuken)? Aanbeveling: ja, op de titel van het domein.

**Klaar als:** 1000 toetsen per leerjaar kloppen in beide volgordes, elk onderwerp met 2 vragen of meer staat in beide delen van een examen, en de
sleutel op papier heeft dezelfde nummers als het scherm.

## Fasen (na "actie")
| Fase | Wat | Klaar als |
|---|---|---|
| E1 | de kern: matrijs, controles, raming, recept, vingerafdruk, ID, volgorde per kind | 1000 toetsen per leerjaar kloppen met hun matrijs; elk recept geeft 2 keer dezelfde vragen |
| E2 | het kind maakt een toets: midden, bladeren, overslaan, verbeteren, inleveren | de lange aapjestest, met het venster dicht bij elke vraag |
| E3 | tijd en toezicht: limiet, venster, aftelklok, pauze, stoppen, hervatten, redenen | elke rij uit "De toets starten" en "Toezicht" heeft een test |
| E4 | de leraar: `--toets`, matrijs, nakijken met klad, variant B, overzicht, proefrit | een leraar zonder uitleg heeft een toets in 5 minuten |
| E5 | het verslag: lijst, tijdlijn, alsnog goed, vrijgeven, bespreken, export | de ontwikkelaar vindt elke pauze en reden terug |
| E6 | delen: deelcode, klembord, toetsbestand | een toets van Linux opent op Windows met hetzelfde ID |
| E7 | de klas: toetsmap, toetswachtwoord, resultaatbestanden, vrijgeven terug naar het kind, **meer tijd** per kind | 3 computers, één map, één lijst; daarna getest op echte schoolcomputers |
| E8 | de andere aanpassingen: in delen, spelfout telt niet, meer lucht, de vinkjes | elke maatregel staat in het verslag, nergens een diagnose |
| E9 | automatisch samenstellen | het voorstel voor het testkind klopt volgens de ontwikkelaar |
| E10 | nakijkronde met echte kinderen | de raming zit er hoogstens 20 % naast, anders nieuwe waarden |
| later | rekenhulp: tafelkaart en maattabel | |

Na E5 kan een kind thuis een echte toets maken. Na E7 kan een klas het. E7 staat daarom vóór E8 en E9 en moet ruim vóór augustus klaar zijn.
De demo is rond half augustus 2027.
