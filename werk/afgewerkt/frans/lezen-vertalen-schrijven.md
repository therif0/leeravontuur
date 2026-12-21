# Frans: lezen, vertalen en schrijven (en luisteren)

**Status:** afgewerkt: gebouwd in F7 · 0.72.0 (therif0/leeravontuur#169). Uit het geheugen schrijven en luisteren:
geparkeerd in therif0/leeravontuur#168 en therif0/leeravontuur#143.
**Vak › domein:** Frans (nieuw) · **Leerjaren:** L5–L6 · **Op.stap:** Frans › Schriftelijke taalvaardigheid (lezen,
schrijven); Mondelinge taalvaardigheid (luisteren, spreken); Strategieën · **Minimumdoelen:** 6-10.1.x (luisteren),
6-10.2.x (lezen), 6-10.5.x (schrijven), 6-10.9.x (strategieën)

## Waarom
De vaardigheden waarin woordenschat en grammatica samenkomen. Op.stap geeft precieze lengtes: een zin van **4 à 6
woorden** (L5) en **6 à 8 woorden** (L6) **vlot begrijpen en vertalen** naar het Nederlands; een Nederlandse zin van
**3 à 5 woorden** naar het Frans vertalen; een gelezen zin **uit het geheugen** schrijven; een tekst begrijpen door
het **onderwerp, de gedachtegang en specifieke informatie** te herkennen. Luisteren en spreken vragen geluid.

## Wat het kind moet kennen en kunnen
| | L5 | L6 |
|---|---|---|
| Lezen | woorden decoderen; zin van 4–6 woorden begrijpen en vertalen; onderwerp, gedachtegang, specifieke info | zin van 6–8 woorden |
| Schrijven | markeerders (vrouwelijk, meervoud) en uitgangen; zin van 3–5 woorden uit het geheugen; NL-zin van 3–5 woorden vertalen; een zin of tekst aanvullen; een opsomming; vragen stellen en informatie geven | zin van 5–7 woorden uit het geheugen; vlot vertalen; een tekst aanvullen of samenstellen |
| Luisteren (geluid) | zin van 4–6 woorden; onderwerp, gedachtegang, info | zin van 6–8 woorden |
| Spreken (geluid) | zin van 3–5 woorden nazeggen; 4–6 woorden luidop lezen | 5–7 nazeggen; 6–8 luidop lezen |
| Strategieën | woordenlijst of woordenboek; doorzichtige woorden uit de context raden (*le zoo, la musique*) | idem |

## Oefeningen (voorstel)
| Oefening | Voorbeeld |
|---|---|
| Vertaal naar het Nederlands | *Le samedi, je joue au foot avec mon frère.* (meerkeuze of typen) |
| Vertaal naar het Frans | *Ik heb een rode fiets.* → *J'ai un vélo rouge.* (woorden ordenen of typen) |
| Uit het geheugen | de zin staat 5 seconden op het scherm, verdwijnt, het kind typt hem |
| Korte tekst met vragen | een menu, een kaartje, een mailtje: *À quelle heure? Combien?* |
| Doorzichtig woord | *la girafe*: wat betekent het? |
| Tekst aanvullen | een mailtje met gaten, de woorden staan eronder |

## Leerstof
- **Vertalen:** niet woord voor woord; let op de volgorde (*un vélo rouge* = een rode fiets).
- **Een onbekend woord:** lijkt het op een Nederlands of Engels woord? Wat past in de zin? Anders: de woordenlijst.

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `fr_bn_plaats_na` | *un rouge vélo* | "De meeste bijvoeglijke naamwoorden (zoals de kleuren) staan in het Frans ná het woord." |
| `fl_woord_voor_woord` | *Ik heb tien jaren.* | "Woord voor woord werkt hier niet: in het Frans en het Nederlands zeg je dit anders." |

## Gekozen (Claude, autonoom, 13/12/2026; de ontwikkelaar kijkt na)
Een domein **Lezen en vertalen** met 4 onderwerpen (ids nooit hernoemen):
| Onderwerp | id | Wat | Niveaus |
|---|---|---|---|
| Korte teksten | `frans.lezen.teksten` | een kaartje, menu, mail, affiche of verhaaltje in het Frans; 4 à 6 vragen in het Nederlands, daarna "Waar staat het?" (het scherm van Begrijpend lezen, TB5) | 6 teksten per leerjaar (begin Frans, 5de, 6de); Heel moeilijk: 5de en 6de |
| Naar het Nederlands | `frans.lezen.naar_nl` | de juiste vertaling kiezen (33 zinnen) | 3–5 woorden, 4–6 (5de), 6–8 (6de) |
| Naar het Frans | `frans.lezen.naar_fr` | de juiste Franse zin kiezen (20); in het 6de ook typen (15, met een lijst van juiste vormen) | Heel moeilijk: alles typen |
| Raad het woord | `frans.lezen.raden` | een doorzichtig woord of een woord uit de zin raden (31) | Heel moeilijk: ook valse vrienden (le pain, le magasin, le cours, brave) |

- **Belgisch:** Ostende, Gand, Liège, Wavre, De Panne; septante, nonante; pistolets, friterie, classes vertes, la boîte à
  tartines niet (wel *les tartines*), souper en dîner (avondmaal en middagmaal).
- **Typen nakijken:** hoofdletter, punt en de komma na *Hier, Demain* tellen niet; *oe* mag voor *œ*; een vergeten accent
  is "Bijna!" met een tweede kans; dezelfde woorden in een andere volgorde krijgen `fl_volgorde`.
- **Het antwoordvak** is breed (44 tekens) bij een Franse zin; de Leerstof staat niet naast de vraag (de voorbeelden
  zouden het antwoord verklappen), wel na F1.
- **Denkfouten:** eigen codes `fl_…` (lezen, vertalen, raden); de bestaande uitleg van Frans wordt hergebruikt
  (`fr_bn_plaats_na`, `fr_pas_de`, `fr_avoir` …). Elke uitleg past in 2 regels.
- **Reviewer:** een onafhankelijke reviewer las alle teksten en kaartjes (21 verplichte punten: een tweede juist
  antwoord, een onnatuurlijke Franse zin, ontbrekende juiste vormen, een echt gsm-nummer, verkeerde denkfouten …):
  alles verwerkt.
- **Niet nu** (geparkeerd in therif0/leeravontuur#168): luisteren en spreken (geluid), "uit het geheugen" (een zin die verdwijnt) en een
  tekst aanvullen.

## Open vragen
1. **Luisteren en spreken** vragen geluid (afspelen) en een microfoon (opnemen). **Aanbeveling:** niet nu; zie de
   algemene vraag over geluid in [overzicht.md](../../overzicht.md). Voor Frans is luisteren wel belangrijk: bij de
   beslissing over geluid eerst aan Frans denken.
2. **Vertalen nakijken** (typen) heeft veel juiste varianten. **Aanbeveling:** eerst woorden ordenen of meerkeuze;
   typen alleen voor korte zinnen met een lijst van toegelaten antwoorden.

## Fasen
- [x] F7 · 0.72.0: de 4 onderwerpen, leerlijnen, menu, tests (`tests/test_f7_frans.py`), tmux 80×24 en 120×40 ASCII.
