# Tekstsoorten en tekstconventies: leesdoel, titels, alinea's, inhoudsopgave, legende

**Status:** afgewerkt: gebouwd in T9 · 0.63.0 (therif0/leeravontuur#154). Uit het leerplan Op.stap; de keuzes staan in
`docs/taal.md` en op [de kaart van Taal](../../taal/README.md).
**Vak › domein:** Taal › Begrijpend lezen (grijs) · **Leerjaren:** L1–L6 · **Op.stap:** Lezen › Tekstsoorten en
tekstconventies (conventies en kenmerken; soorten teksten) · **Minimumdoelen:** 4-1.1.12 (interpunctie, hoofdletters,
structuuraanduiders, titels, tussentitels, alinea's), 4-1.1.13 (doelen herkennen aan kenmerken), 6-1.1.8 (index,
inhoudsopgave, legende, tabellen en figuren), 6-1.1.9 (doelen analyseren)

## Waarom
Elke tekst heeft een **doel** (informeren, instructies geven, overtuigen, laten genieten) en **kenmerken** die dat
doel tonen (een recept heeft stappen, een reclame spreekt je aan). Op.stap: de doelen al vanaf L1, kenmerken
herkennen (L3–L4) en analyseren (L5–L6); in L5 ook de **index, de inhoudsopgave, de legende, tabellen en figuren**
en het beletselteken en de puntkomma.

## Wat het kind moet kennen en kunnen
| Leerjaar | Kunnen |
|---|---|
| L1–L2 | teksten hebben een doel (4 doelen); titel, hoofdletter, punt, vraagteken, uitroepteken; L2 lay-out, tussentitels, witruimte |
| L3 | doelen herkennen aan kenmerken (met hulp); alinea's, tussentitels; komma, dubbele punt, aanhalingsteken |
| L4 | idem zelfstandig; lay-out; tekst en beeld horen samen |
| L5–L6 | doelen analyseren; index, inhoudsopgave, legende, tabellen en figuren; beletselteken (…) en puntkomma (;) |

## Oefeningen (voorstel)
| Oefening | Voorbeeld |
|---|---|
| Welk doel? | een recept · een reclame · een gedicht · een nieuwsbericht |
| Welk kenmerk verraadt het? | "Stap 1, stap 2" → instructie |
| Inhoudsopgave gebruiken | Op welke bladzijde staat het hoofdstuk over vulkanen? |
| Index gebruiken | Waar vind je "lava"? (blz. 12, 18) |
| Legende lezen | een kaartje met tekens: wat betekent ▲? |
| Titel en tussentitels | zet de 3 tussentitels bij de juiste alinea |

## Leerstof
| Doel | Voorbeelden | Kenmerken |
|---|---|---|
| informeren | nieuws, info over dieren | feiten, tussentitels |
| instructie | recept, handleiding | stappen, gebiedende wijs, lijstjes |
| overtuigen | reclame, mening | jij-vorm, uitroepen, argumenten |
| genieten | verhaal, gedicht, strip | personages, spanning, rijm |
- **Inhoudsopgave** vooraan (hoofdstukken in volgorde), **index** achteraan (woorden alfabetisch), **legende** bij een
  kaart of grafiek (wat de tekens betekenen).

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `ts_onderwerp_doel` | verwart onderwerp en doel (een verhaal over dieren = informeren) | "Wil de tekst je iets leren of je laten genieten?" |
| `ts_index_inhoud` | zoekt een woord in de inhoudsopgave | "Een los woord zoek je in de index, achteraan." |

## Gekozen (Claude, zelfstandig, 12/12/2026; de ontwikkelaar kijkt na)
- **Een eigen onderwerp** `taal.lezen.tekstsoorten` "Tekstsoorten" in Begrijpend lezen (naast Teksten lezen), met
  korte **stukjes** (een recept, een uitnodiging, een affiche, een inhoudstafel, een register, een kaart met legende,
  een dienstregeling, een e-mail, een dagboek, een krantenartikel, een woordenboek, een interview, reclame …): 21
  stukjes, 61 vragen (`inhoud/taal/lezen/tekstsoorten.json`). Zelfde scherm als Teksten lezen (TB5), maar elke vraag
  apart (geen hele tekst, geen "waar staat het?"), en ook in Gemengd.
- **Waarom apart** (de aanbeveling was: dezelfde teksten): een inhoudstafel, een register of een kaart is geen tekst
  om 6 vragen bij te lezen; korte stukjes laten veel soorten zien in één reeks. Bij de lange teksten (Teksten lezen)
  zit "welk doel?" of "waaraan zie je dat?" wel bij bijna elke tekst.
- **Vragen:** wat voor tekst is dit? · waaraan zie je dat? · waarom schreef iemand dit (doel, niet het onderwerp)? ·
  op welke bladzijde (inhoudstafel, register)? · wat betekent dit teken (legende)? · en een vraag over de inhoud.
  De titel verklapt de soort nooit (een test bewaakt dat).
- **Leerlijn:** 4de: 7 stukjes van het 4de · 5de: die van het 4de en het 5de · 6de en m1: 5de en 6de.
- **Denkfouten:** `ts_onderwerp_doel`, `ts_kenmerk`, `ts_index_inhoud`, `ts_bladzijde`, `ts_legende`.
- **Tussentitels en leesaanpak** zitten in de teksten van het 6de (Teksten lezen): "onder welke tussentitel zoek
  je?" (`bl_leesaanpak`), en de tweede tip zegt onder welke tussentitel het antwoord staat.
- **Leerstof:** een stuk SOORTEN TEKSTEN op de spiekbrief (instructie, brief, affiche, artikel, inhoudstafel,
  register, kaart).
- **Niet:** het beletselteken en de puntkomma (horen bij Leestekens); tekst en beeld (er zijn geen prenten).

## Open vragen
1. **Samen met Begrijpend lezen** (dezelfde teksten, andere vragen) of apart? **Aanbeveling:** dezelfde teksten;
   "welk doel?" wordt een vaste vraag bij elke tekst, inhoudsopgave en index een kleine eigen oefening.

## Fasen
Pas als alles gekozen is.
