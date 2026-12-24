# Dagboek: de schermen, om na te bouwen

**Status:** ontwerp, versie 2 (24/12/2026), om samen te bekijken. Nog niet gekozen of gebouwd. Het hoort bij [avontuur.md](../avontuur.md).
**Let op:** de teksten in `dagboek_beelden.json` bevatten ook de oplossing.

## Bekijken
`python3 werk/dagboek/dagboek_demo.py` toont alle schermen in een venster van minstens 120 × 31 tekens met 256 kleuren. `loop` toont de wandeling, `lijst`
alle namen, `controle` kijkt de afspraken hieronder na. Er zijn geen extra pakketten nodig.

## Wat veranderd is in versie 2
| Wat | Waarom |
|---|---|
| De vuurtoren op bladzijde 1 staat in het **daglicht** | In versie 1 was de lamp uit bij volle maan. De oplossing is net dat ze in het donker altijd brandt. |
| Het **zwarte staafje** zit in de lamp | Dat is de belangrijkste aanwijzing. Ze staat nu ook in het verhaal van bladzijde 1. |
| De vogelrots: de lamp is **aan** | Het verhaal zegt dat ze net aanspringt. |
| Het bos bij het kiezen: **geen paddenstoelen** | Er stonden er 2 in beeld. Dat verklapte de verrassing (regel 8). |
| De teksten zijn die van de verbeterde bladzijden | Versie 1 gebruikte de oude. Een test in `controle` vergelijkt ze. |
| De brief, het logboek en het dagboek staan tussen **aanhalingstekens** | In een terminal is er geen cursief. Zonder tekens leest een kind *Ik was hier 30 jaar wachter* alsof het over zichzelf gaat. |
| Na de reeks: **één regel en één knop** in het scherm dat er al is | Een apart vak nam 8 rijen weg van de uitleg bij de fouten, en Enter kreeg een andere betekenis. |
| Een nieuwe bladzijde heeft de knop **Enter: waar ga je naartoe?** | Er was geen weg van de bladzijde naar het kiezen. |
| Nieuw: een klik op de lamp, **na het einde** | Een grapje om zelf te vinden (regel 11). |
| Een voorbeeld toonde 2 plaatsen die al bezocht waren | De voorbeelden volgen nu dezelfde regel als het programma (`keuze`). |

## De bestanden
- `dagboek_demo.py`: tekent elk scherm. Het is een voorbeeld van het ontwerp, geen module voor in het programma.
- `dagboek_beelden.json`: per plaats de naam, het verhaal, het weetje, het beeld en de kleurensleutel. Een beeld is 52 regels van 56 letters: elke letter is één
  pixel, en `kleuren` geeft het xterm-nummer. De beelden staan alleen hier, niet meer ook in dit bestand.
- `dagboek-schermen.md`: dit bestand. De tabellen onder *Elk scherm* schrijft `dagboek_demo.py beschrijf` zelf.

## Wanneer je wat ziet
1. **Na de eerste reeks van de dag** staat er één regel in *Resultaat*, op de eerste pagina: *Er staat een nieuwe bladzijde in je dagboek.* De knop **D** komt
   tussen de knoppen die er al zijn. Enter blijft *nieuw*.
2. **D** toont de wandeling en dan de nieuwe bladzijde. Is er nog niets gekozen (*later kiezen*), dan komt eerst het kiezen.
3. **Enter** op een nieuwe bladzijde: het kiezen. Een bladzijde die je opnieuw leest, heeft die knop niet.
4. **Is er nog maar één plaats over**, dan valt er niets te kiezen: de knop en het scherm zijn er niet. Daarna komt de boot.
5. **De laatste dag:** eerst de vraag, dan de laatste bladzijde.
6. *Dag 4* is de vierde bladzijde, niet de vierde dag op de kalender. Wegblijven kost dus niets.
7. **D in het hoofdmenu** opent de kaart.

## Hoe een pixel werkt
Een teken `▀` is 2 pixels: de voorgrondkleur is de bovenste, de achtergrondkleur de onderste. Een beeld van 56 × 52 pixels is dus 56 kolommen × 26 rijen.
Rijen en kolommen tellen vanaf 0.

## De kleuren
In het programma krijgt alles buiten een beeld of de kaart een **rol** uit `terminal/thema.py`, geen nummer. Anders klopt het niet in de andere thema's: in
*rood-groen* is oranje bijvoorbeeld de kleur van *fout*. De nummers hieronder zijn die van het voorbeeld.

| Waarvoor | Nummer (xterm) | Rol in het programma |
|---|---|---|
| titelbalk | 16 op 38 | `titel` |
| toetsenbalk | 16 op 38 | `voet`, de toets `knop` |
| gewone tekst | 252 | geen |
| titel van een bladzijde, de regel na de reeks | 187 | `bold` |
| kopje *Echt waar* | 220 | `accent` |
| vraag | 208 | `vraagzin` |
| kaders, lijntjes, *dag* | 144, 101 | `rand` |
| gekozen plaats | 16 op 220 | `cursor` |
| namen op de kaart, vakje met `?` | 255 op 233, 187 op 237 | hoort bij de kaart |
| achtergrond, onbekend land | 233 | hoort bij de kaart |
| zee op de kaart, golfjes | 17, 18 | hoort bij de kaart |
| kustlijn, stippen van een onbekende kust, de weg | 187, 101, 222 | hoort bij de kaart |

**Kleurenblind:** de beelden en de kaart blijven zoals ze zijn. Kleur zegt er nooit juist of fout, en namen, `?`, `▸ ◂` en vormen dragen alles wat je moet weten.
Nagekeken met een nabootsing van 3 soorten kleurenblindheid (rood, groen, blauw): de kaart, de vuurtoren, het bos en het moeras blijven duidelijk.

## Genoeg kleurparen
Een terminal geeft een kleur op een achtergrond als een *paar*. De volledige kaart vraagt er 146, en met de lamp aan 148. Het programma houdt de eerste 40 voor
zichzelf (`_EERSTE` in `thema.py`), dus op een terminal met 256 paren zijn er 216 vrij. `nieuw_beeld()` begint pas opnieuw als meer dan de helft op is: na een
paar bladzijden is er dan te weinig over voor de kaart, en verliezen de laatste pixels hun kleur.

**Oplossing:** teken zuinig. Bestaat het omgekeerde paar al, gebruik dan `▄`. Zijn boven en onder gelijk, zet dan een spatie. Zo vraagt geen enkel scherm er meer
dan 98 (met dit figuurtje; met een andere avatar enkele meer of minder), en dat past. `controle` telt ze.
De kaart is op 24/12 bekeken op Windows: goed in Windows Terminal. In het programma zelf nog na te kijken.

## De regels van de kaart
1. Elke pixel land hoort bij de dichtste plaats (`LAND`). Daardoor klopt de kaart bij elke volgorde. `controle` loopt 400 willekeurige wegen van 12 dagen:
   nergens valt een naam over een andere naam, of het figuurtje over een naam.
2. Een bezochte plaats krijgt haar kleur, haar tekening, haar naam en een kustlijn. De rand naar het onbekende is rafelig.
3. Een onbekende plaats is zwart met een `?`. Van de kust zie je alleen stippen.
4. Alleen het laatste stuk van de weg is gestippeld.
5. Het figuurtje staat bij de **laatst bezochte** plaats. De pijltjes verplaatsen alleen het gele naamplaatje (`▸ ◂`), nooit het figuurtje.
6. De wandeling is 3 stille beelden: hier, halfweg, daar. Ze komt wanneer de nieuwe bladzijde opengaat, niet bij het kiezen. Staat *Animaties* uit, dan zie je
   meteen het derde beeld.
7. Na de laatste bladzijde staat de vraag niet meer op de kaart.
8. Het beeld bij het kiezen is een uitsnede die de verrassing van de bladzijde niet verklapt. `controle` kijkt of de kleuren van de verrassing erin staan.
9. **De lamp klopt altijd met de oplossing:** uit in het licht, aan in het donker. Dat geldt voor elk beeld en voor de tekening op de kaart.
10. **Het huisje, de vogelrots en de uitkijkpost komen laat** (`LAAT`): ze verklappen bijna de oplossing. Je kan ze pas kiezen als er geen 2 andere plaatsen
    meer over zijn, dus ten vroegste op dag 8.
11. **Een grapje na het einde** (idee van de ontwikkelaar, 24/12): een klik op de lamp van de vuurtoren maakt het nacht op de kaart, en dan springt de lamp aan.
    Nog een klik, en het is weer dag. **L** doet hetzelfde.
    - Alleen op de volledige kaart, na de laatste bladzijde. Eerder zou het verwarren: dan is net de vraag wie de lamp aansteekt.
    - Het wordt nacht omdat de lamp alleen in het donker brandt (regel 9). Het kind doet dus zelf wat de zon in het verhaal doet.
    - Er staat nergens iets over: het is leuk omdat je het zelf vindt. Er zijn geen punten voor, er wordt niets bewaard, en de kaart opent altijd overdag.

## Zonder beelden
In hoog contrast en in ASCII komt links op een bladzijde een kaartje in tekens, in plaats van het beeld. `@` = jij bent hier, `*` = bezocht, `?` = nog niet
gevonden, `#` = kust. Op de grote kaart staat ook *(jij bent hier)* bij de naam. In ASCII wordt é een gewone e, zoals in `terminal/tekens.py`. Hetzelfde kaartje
komt er zonder kleur, met maar 8 kleuren, of met minder dan 256 kleurparen.

## Nog te kiezen
1. **Zee of nacht als achtergrond van de kaart?** Aanbeveling: zee. Je ziet op dag 1 al dat het een eiland is, en het is dag, dus de lamp is uit.
2. **De kleuren van het figuurtje:** vast, of die van de eigen avatar? Aanbeveling: die van de avatar. Dat kan sinds 1.49.0: `teken_klein` in `kern/avatar.py`
   (14 × 10 pixels, het midden van het lijf is punt 8, 5). Het voorbeeld toont zo'n avatar, met een poes.
3. **Komen het huisje, de vogelrots en de uitkijkpost laat** (regel 10)? Aanbeveling: ja. Zo staat het nu ook in [avontuur.md](../avontuur.md).
4. **Een bladzijde die niet gelezen is:** komt er de volgende dag nog een bij? Aanbeveling: nee, er wacht er hoogstens één. Er gaat niets verloren, het verhaal
   duurt alleen langer.
5. **Een groter venster** (tot 120 × 40): groeit het beeld mee? Aanbeveling: nee, het scherm blijft 30 rijen hoog en staat in het midden.

## Elk scherm: rij, kolom, hoogte, breedte

### na-de-reeks
| Onderdeel | Rij | Kolom | Hoogte | Breedte | Kleur |
|---|---|---|---|---|---|
| titelbalk | 0 | 0 | 1 | 76 | 16 op 38 |
| bestaand scherm (titel: Resultaat) | 1 | 1 | 28 | 118 | 144 |
| de ene nieuwe regel | 6 | 5 | 1 | 44 | 187, vet |
| toetsenbalk (elke knop is klikbaar) | 29 | 0 | 1 | 120 | 16 op 38, toets 38 op 16 vet |

### bladzijde-01-vuurtoren
| Onderdeel | Rij | Kolom | Hoogte | Breedte | Kleur |
|---|---|---|---|---|---|
| titelbalk | 0 | 0 | 1 | 39 | 16 op 38 |
| linkerblad | 1 | 1 | 28 | 58 | 144 |
| beeld vuurtoren | 2 | 2 | 26 | 56 | zie de kleurensleutel |
| rechterblad | 1 | 59 | 28 | 60 | 144 |
| plaats | 3 | 63 | 1 | 12 | 187, vet |
| dag | 3 | 111 | 1 | 5 | 144 |
| lijn | 4 | 63 | 1 | 53 | 101 |
| verhaal | 6 | 63 | 7 | 53 | 252 |
| vraag | 14 | 63 | 1 | 53 | 208, vet |
| stippellijn | 20 | 63 | 1 | 53 | 101 |
| kopje | 22 | 63 | 1 | 10 | 220, vet |
| echt waar | 23 | 63 | 2 | 53 | 252 |
| toetsenbalk (elke knop is klikbaar) | 29 | 0 | 1 | 120 | 16 op 38, toets 38 op 16 vet |

### kiezen-dag-1
| Onderdeel | Rij | Kolom | Hoogte | Breedte | Kleur |
|---|---|---|---|---|---|
| titelbalk | 0 | 0 | 1 | 46 | 16 op 38 |
| vraag | 3 | 4 | 1 | 37 | 208, vet |
| kader (titel: Het strand) | 5 | 8 | 20 | 50 | 144 |
| uitsnede van strand vanaf pixel (4, 20), 48 x 30 | 6 | 9 | 15 | 48 | zie de kleurensleutel |
| knop 1 | 22 | 11 | 1 | 3 | 38 op 16, vet |
| naam 1 | 22 | 16 | 1 | 10 | 255, vet |
| kader (titel: Het bos) | 5 | 62 | 20 | 50 | 144 |
| uitsnede van bos vanaf pixel (4, 0), 48 x 30 | 6 | 63 | 15 | 48 | zie de kleurensleutel |
| knop 2 | 22 | 65 | 1 | 3 | 38 op 16, vet |
| naam 2 | 22 | 70 | 1 | 7 | 255, vet |
| uitleg | 26 | 4 | 1 | 53 | 252 |
| toetsenbalk (elke knop is klikbaar) | 29 | 0 | 1 | 120 | 16 op 38, toets 38 op 16 vet |

### kaart-dag-1
| Onderdeel | Rij | Kolom | Hoogte | Breedte | Kleur |
|---|---|---|---|---|---|
| titelbalk | 0 | 0 | 1 | 32 | 16 op 38 |
| kader (titel: Het eiland) | 1 | 1 | 28 | 118 | 144 |
| kaart | 2 | 2 | 24 | 116 | zie de kleurensleutel |
| gekozen plaats vuurtoren | 9 | 90 | 1 | 14 | 16 op 220, vet |
| onbekend strand | 17 | 19 | 1 | 3 | 187 op 237, vet |
| onbekend bos | 9 | 45 | 1 | 3 | 187 op 237, vet |
| onbekend grot | 10 | 71 | 1 | 3 | 187 op 237, vet |
| onbekend bron | 15 | 57 | 1 | 3 | 187 op 237, vet |
| onbekend huisje | 12 | 89 | 1 | 3 | 187 op 237, vet |
| onbekend wrak | 10 | 13 | 1 | 3 | 187 op 237, vet |
| onbekend vogelrots | 15 | 107 | 1 | 3 | 187 op 237, vet |
| onbekend moeras | 15 | 38 | 1 | 3 | 187 op 237, vet |
| onbekend uitkijkpost | 5 | 76 | 1 | 3 | 187 op 237, vet |
| onbekend kreek | 20 | 66 | 1 | 3 | 187 op 237, vet |
| onbekend boot | 21 | 98 | 1 | 3 | 187 op 237, vet |
| de vraag van het eiland | 27 | 4 | 1 | 34 | 208, vet |
| toetsenbalk (elke knop is klikbaar) | 29 | 0 | 1 | 120 | 16 op 38, toets 38 op 16 vet |

### kaart-dag-6
| Onderdeel | Rij | Kolom | Hoogte | Breedte | Kleur |
|---|---|---|---|---|---|
| titelbalk | 0 | 0 | 1 | 32 | 16 op 38 |
| kader (titel: Het eiland) | 1 | 1 | 28 | 118 | 144 |
| kaart | 2 | 2 | 24 | 116 | zie de kleurensleutel |
| naam vuurtoren | 9 | 90 | 1 | 14 | 255 op 233, vet |
| naam strand | 18 | 14 | 1 | 12 | 255 op 233, vet |
| naam bos | 11 | 42 | 1 | 9 | 255 op 233, vet |
| naam grot | 12 | 68 | 1 | 9 | 255 op 233, vet |
| onbekend bron | 15 | 57 | 1 | 3 | 187 op 237, vet |
| onbekend huisje | 12 | 89 | 1 | 3 | 187 op 237, vet |
| naam wrak | 12 | 9 | 1 | 10 | 255 op 233, vet |
| onbekend vogelrots | 15 | 107 | 1 | 3 | 187 op 237, vet |
| gekozen plaats moeras | 17 | 33 | 1 | 12 | 16 op 220, vet |
| onbekend uitkijkpost | 5 | 76 | 1 | 3 | 187 op 237, vet |
| onbekend kreek | 20 | 66 | 1 | 3 | 187 op 237, vet |
| onbekend boot | 21 | 98 | 1 | 3 | 187 op 237, vet |
| de vraag van het eiland | 27 | 4 | 1 | 34 | 208, vet |
| toetsenbalk (elke knop is klikbaar) | 29 | 0 | 1 | 120 | 16 op 38, toets 38 op 16 vet |

### kaart-volledig
| Onderdeel | Rij | Kolom | Hoogte | Breedte | Kleur |
|---|---|---|---|---|---|
| titelbalk | 0 | 0 | 1 | 32 | 16 op 38 |
| kader (titel: Het eiland) | 1 | 1 | 28 | 118 | 144 |
| kaart | 2 | 2 | 24 | 116 | zie de kleurensleutel |
| naam vuurtoren | 9 | 90 | 1 | 14 | 255 op 233, vet |
| naam strand | 18 | 14 | 1 | 12 | 255 op 233, vet |
| naam bos | 11 | 42 | 1 | 9 | 255 op 233, vet |
| naam grot | 12 | 68 | 1 | 9 | 255 op 233, vet |
| naam bron | 17 | 51 | 1 | 15 | 255 op 233, vet |
| naam huisje | 14 | 77 | 1 | 27 | 255 op 233, vet |
| naam wrak | 12 | 9 | 1 | 10 | 255 op 233, vet |
| naam vogelrots | 17 | 101 | 1 | 14 | 255 op 233, vet |
| naam moeras | 17 | 33 | 1 | 12 | 255 op 233, vet |
| naam uitkijkpost | 8 | 69 | 1 | 16 | 255 op 233, vet |
| naam kreek | 22 | 62 | 1 | 10 | 255 op 233, vet |
| gekozen plaats boot | 23 | 95 | 1 | 9 | 16 op 220, vet |
| klikzone van de lamp (L doet hetzelfde; er staat niets van op het scherm) | 4 | 94 | 2 | 6 | geen |
| toetsenbalk (elke knop is klikbaar) | 29 | 0 | 1 | 120 | 16 op 38, toets 38 op 16 vet |

### laatste-vraag
| Onderdeel | Rij | Kolom | Hoogte | Breedte | Kleur |
|---|---|---|---|---|---|
| titelbalk | 0 | 0 | 1 | 47 | 16 op 38 |
| linkerblad | 1 | 1 | 28 | 58 | 144 |
| beeld vuurtoren | 2 | 2 | 26 | 56 | zie de kleurensleutel |
| rechterblad | 1 | 59 | 28 | 60 | 144 |
| vraag | 9 | 63 | 1 | 34 | 208, vet |
| tekst | 12 | 63 | 1 | 39 | 252 |
| tekst | 14 | 63 | 1 | 42 | 252 |
| toetsenbalk (elke knop is klikbaar) | 29 | 0 | 1 | 120 | 16 op 38, toets 38 op 16 vet |

### laatste-antwoord
| Onderdeel | Rij | Kolom | Hoogte | Breedte | Kleur |
|---|---|---|---|---|---|
| titelbalk | 0 | 0 | 1 | 34 | 16 op 38 |
| linkerblad | 1 | 1 | 28 | 58 | 144 |
| beeld boot | 2 | 2 | 26 | 56 | zie de kleurensleutel |
| rechterblad | 1 | 59 | 28 | 60 | 144 |
| plaats | 3 | 63 | 1 | 7 | 187, vet |
| dag | 3 | 110 | 1 | 6 | 144 |
| lijn | 4 | 63 | 1 | 53 | 101 |
| verhaal | 6 | 63 | 13 | 53 | 252 |
| stippellijn | 20 | 63 | 1 | 53 | 101 |
| kopje | 22 | 63 | 1 | 10 | 220, vet |
| echt waar | 23 | 63 | 3 | 53 | 252 |
| toetsenbalk (elke knop is klikbaar) | 29 | 0 | 1 | 120 | 16 op 38, toets 38 op 16 vet |

### contrast-bladzijde
| Onderdeel | Rij | Kolom | Hoogte | Breedte | Kleur |
|---|---|---|---|---|---|
| titelbalk | 0 | 0 | 1 | 34 | 16 op 38 |
| linkerblad | 1 | 1 | 28 | 58 | 144 |
| kaart in tekens | 3 | 3 | 20 | 54 |  |
| uitleg | 24 | 4 | 1 | 41 | 252 |
| uitleg | 25 | 4 | 1 | 21 | 252 |
| rechterblad | 1 | 59 | 28 | 60 | 144 |
| plaats | 3 | 63 | 1 | 7 | 187, vet |
| dag | 3 | 111 | 1 | 5 | 144 |
| lijn | 4 | 63 | 1 | 53 | 101 |
| verhaal | 6 | 63 | 5 | 53 | 252 |
| stippellijn | 20 | 63 | 1 | 53 | 101 |
| kopje | 22 | 63 | 1 | 10 | 220, vet |
| echt waar | 23 | 63 | 2 | 53 | 252 |
| toetsenbalk (elke knop is klikbaar) | 29 | 0 | 1 | 120 | 16 op 38, toets 38 op 16 vet |

### contrast-kaart
| Onderdeel | Rij | Kolom | Hoogte | Breedte | Kleur |
|---|---|---|---|---|---|
| titelbalk | 0 | 0 | 1 | 32 | 16 op 38 |
| kader (titel: Het eiland) | 1 | 1 | 28 | 118 | 144 |
| kaart in tekens | 2 | 2 | 24 | 116 |  |
| naam vuurtoren | 9 | 90 | 1 | 14 | 255 op 233, vet |
| naam strand | 18 | 14 | 1 | 12 | 255 op 233, vet |
| gekozen plaats bos | 11 | 42 | 1 | 9 | 16 op 220, vet |
| naam grot | 12 | 68 | 1 | 9 | 255 op 233, vet |
| naam wrak | 12 | 9 | 1 | 10 | 255 op 233, vet |
| naam moeras | 17 | 25 | 1 | 28 | 255 op 233, vet |
| de vraag van het eiland | 27 | 4 | 1 | 34 | 208, vet |
| toetsenbalk (elke knop is klikbaar) | 29 | 0 | 1 | 120 | 16 op 38, toets 38 op 16 vet |

De ASCII-schermen hebben dezelfde plaatsen als die in hoog contrast. De andere bladzijden verschillen alleen in de lengte van de tekst.

## De plaatsen op de kaart
De kaart is 116 × 48 pixels en begint op rij 2, kolom 2.

| Plaats | Midden (pixel x, y) | Grond | Naam: rijen eronder | Figuurtje: verschuiving in pixels | ASCII |
|---|---|---|---|---|---|
| De vuurtoren | 95, 8 | 242 | 3 | 11, 0 | `^` |
| Het strand | 18, 30 | 180 | 1 | 7, 9 | `.` |
| Het bos | 44, 14 | 22 | 2 | 0, -8 | `T` |
| De grot | 70, 16 | 240 | 2 | -10, 0 | `^` |
| De warme bron | 56, 26 | 65 | 2 | 1, -8 | `o` |
| Het huisje van de wachter | 88, 21 | 64 | 2 | 0, 10 | `:` |
| Het wrak | 12, 17 | 180 | 2 | 0, -8 | `.` |
| De vogelrots | 106, 27 | 244 | 2 | 4, -8 | `^` |
| Het moeras | 37, 27 | 29 | 2 | -3, -7 | `"` |
| De uitkijkpost | 75, 7 | 95 | 3 | -9, 0 | `n` |
| De kreek | 65, 37 | 23 | 2 | -11, 0 | `=` |
| De boot | 97, 38 | 137 | 2 | -4, -7 | `.` |

## De tekeningen op de kaart
Een spatie is doorzichtig.

**vuurtoren**: r = 131, g = 236, w = 253
```
  rr  
 rrrr 
 gggg 
 wwww 
  ww  
  rr  
  ww  
 wrrw 
 wwww 
```

**strand**: s = 94
```
  s  s
 s  s 
s  s  
```

**bos**: d = 28, b = 94, g = 120
```
  d   d  
 ddd ddd 
ddddddddd
 ddd ddd 
ddddddddd
  b g b  
 g  b  g 
```

**grot**: h = 244, z = 233, w = 24
```
  hhhh  
 hhhhhh 
hhzzzzhh
hzzzzzzh
hzwwwwzh
```

**wrak**: m = 187, b = 94
```
   m    
 m m  m 
 m mmmm 
bbbbbbb 
 bbbbbb 
  bbbb  
```

**moeras**: p = 174, w = 71, o = 23
```
 p  p   
 w  w p 
ooooo w 
 ooooooo
  ooo   
```

**bron**: w = 253, v = 250, h = 22
```
  ww  
 wvww 
  wwv 
 vww  
  ww  
hhhhhh
```

**huisje**: r = 131, m = 180, g = 17, d = 58
```
   rr   
  rrrr  
 rrrrrr 
 mmmmmm 
 mgmdmm 
 mmmdmm 
```

**vogelrots**: w = 255, h = 239
```
  w   w 
   hh   
 whhhh w
 hhhhhh 
hhwhhwhh
hhhhhhhh
```

**uitkijkpost**: m = 180, b = 94
```
mmmmmmm
m  m  m
mmmmmmm
 b   b 
  b b  
  bbb  
 b   b 
```

**kreek**: r = 101, w = 67, g = 72, k = 180
```
r      r
r r  r r
wwggkwww
wwwwwwww
 wwwwww 
```

**boot**: w = 253, r = 131
```
    w   
   ww   
   ww   
rrrrrrrr
 rrrrrr 
```

**figuurtje**: a = 233, b = 167, c = 88, d = 41, e = 231, f = 209, g = 214, h = 29, i = 235
```
              
      aaaa    
     abbbbaa  
     abbbbbca 
    acdededca 
 a aacdadadca 
afafacdddddgga
afffacahhhabga
afifaaahahaaa 
 aaa   a a    
```
