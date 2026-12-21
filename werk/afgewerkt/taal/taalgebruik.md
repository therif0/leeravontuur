# Taalgebruik: formeel en informeel, dialect, communicatie, taalfamilie

**Status:** afgewerkt: gebouwd in T6 · 0.60.0 (therif0/leeravontuur#148) en 0.60.1 (therif0/leeravontuur#149). Uit het
leerplan Op.stap; de keuzes staan in `docs/taal.md` en op [de kaart van Taal](../../taal/README.md).
**Vak › domein:** Taal (nieuw; misschien bij Woordenschat) · **Leerjaren:** L1–L6 · **Op.stap:** Taalsysteem en
taalgebruik › Taalgebruik en taalwetenschap; Woordenschat (formeel en informeel) · **Minimumdoelen:** 4-1.4.12–1.4.17
(dialect en Standaardnederlands, communicatiemodel, registers, non-verbale communicatie, jongerentaal en vaktaal,
taal verandert), 6-1.4.10–1.4.15 (uitgebreid communicatiemodel, tussentaal, vreemde taal, plaats en cultuur,
informatiebronnen door de tijd, taalfamilie, schrifttekens)

## Waarom
Kennis over taal, geen vaardigheid: ideaal voor korte meerkeuzevragen. Het programma heeft het niet. Op.stap: dialect
en Standaardnederlands, formeel en informeel (L3), het communicatiemodel (zender, ontvanger, boodschap, kanaal; L3),
jongerentaal en vaktaal (L4), tussentaal, taalfamilie, informatiebronnen door de tijd (L5).

## Wat het kind moet kennen en kunnen
| Leerjaar | Kennen |
|---|---|
| L1–L2 | communicatie kan gesproken, geschreven en zonder woorden; taal verschilt per plaats en spreker; er is een Nederlands dat iedereen begrijpt |
| L3 | dialect en Standaardnederlands; zender, ontvanger, boodschap, kanaal; formeel en informeel |
| L4 | non-verbale communicatie; jongerentaal, vaktaal; leeftijd en beroep beïnvloeden taal; taal verandert |
| L5 | doel, medium, effect; tussentaal; plaats en cultuur; van vertelcultuur tot digitale media; taalfamilie; andere schrifttekens |
| L6 | formeel en informeel gepast gebruiken |

## Oefeningen (voorstel)
| Oefening | Voorbeeld |
|---|---|
| Formeel of informeel? | *Geachte mevrouw* · *Hoi Lien!* |
| Herschrijf beleefd (meerkeuze) | *Geef me die pen.* → (*Mag ik die pen, alstublieft?*) |
| Dialect, tussentaal of standaard? | *Ge moet da ni doen.* |
| Communicatiemodel | Oma stuurt een kaartje naar Noor: wie is de zender? wat is het kanaal? |
| Welke taal is familie van het Nederlands? | Duits · Fins · Hongaars |

## Leerstof
- **Standaardnederlands:** iedereen begrijpt het (nieuws, school). **Tussentaal:** tussen dialect en standaard
  (*ge, da, ni*). **Dialect:** de taal van een streek.
- **Formeel** (u, beleefd, volledige zinnen) tegenover **informeel** (jij, losser).
- **Zender → boodschap → kanaal → ontvanger**; L5: doel, medium, effect.
- **Taalfamilie:** Nederlands, Duits, Engels, Fries zijn Germaanse talen; Frans, Italiaans, Spaans Romaanse.

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `tg_beleefd_lang` | denkt dat een lange zin altijd formeel is | "Kijk naar u/jij en de begroeting." |

## Gekozen (Claude, zelfstandig, 12/12/2026; de ontwikkelaar kijkt na)
- Een onderwerp **Taal en mensen** in Woordenschat (`taal.woordenschat.taal_en_mensen`; de aanbeveling van vraag 1),
  altijd kiezen.
- Soorten en leerlijn: L3 *formeel* (formeel of informeel, wat zeg je tegen wie), *communicatie* (zender, ontvanger,
  boodschap, kanaal), *taalsoort* (Standaardnederlands en dialect); L4 + *beleefd* (vraag het beleefd) en
  *lichaamstaal*, en in *taalsoort* jongerentaal en vaktaal; L5 + *taalfamilie* (Germaans en Romaans, schriften, van
  vertellen tot smartphone), in *communicatie* doel en medium, in *taalsoort* tussentaal herkennen; L6 formeel gepast
  gebruiken, taal verandert.
- Vraag 2 (tussentaal): alleen herkennen. Een zin in tussentaal of dialect is nooit het juiste antwoord op "hoe zeg je
  het"; een test bewaakt dat. De voorbeelden (*Ge moet da ni doen*, *Kunde gij mij efkes helpen?*) staan in de PR voor
  de ontwikkelaar.
- De lijst (`inhoud/taal/woordenschat/taal_en_mensen.json`): 81 kaartjes, nagekeken door een reviewer-agent.
- L1–L2 vallen buiten het plan (#142).

## Open vragen
1. **Plaats:** een eigen domein (Taal heeft er nu 6) of een onderwerp in Woordenschat? **Aanbeveling:** onderwerp in
   Woordenschat ("Taal en mensen"), met een korte vragenlijst per leerjaar.
2. **Tussentaal als voorbeeld** tonen: sommige ouders willen dat niet zien. **Aanbeveling:** alleen herkennen, nooit
   als "juist" antwoord; de ontwikkelaar beslist over de voorbeelden.

## Fasen
Pas als alles gekozen is.
