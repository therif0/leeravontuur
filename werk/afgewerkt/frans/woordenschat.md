# Frans: woordenschat (de woordenlijst Frans)

**Status:** afgewerkt: gebouwd in F1 · 0.66.0 (therif0/leeravontuur#162) en F2 · 0.67.0 (therif0/leeravontuur#163);
nagekeken in F9 · 0.77.0 (therif0/leeravontuur#183).
**Vak › domein:** Frans (nieuw vak) · **Leerjaren:** L5–L6 · **Op.stap:** Frans › Taalgebruik en taalsysteem › Kennis
en toepassing van woorden en lexicale structuren; Bijlage 1 – Woordenlijst (23/2/2026) · **Minimumdoelen:** 6-10.6.1–
10.6.3 (minimumdoelen Frans, verplicht vanaf 1/9/2027) · **Bron in de repo (niet in git):** `Frans_Bijlage_1-woordenlijst.pdf`

## Waarom
Frans staat in `docs/koers.md` bij "later" en is een van de 2 doelen van het product. Het kind zit in het 5de, het
eerste jaar Frans. De **woordenlijst** is het hart: het minimumdoel is dat het kind de woorden op het einde van L6
**actief en in een zin** kan gebruiken (niveau A1). De lijst is ingedeeld volgens het Drempelniveau en zegt zelf:
nooit "woordjes op zich", altijd in een zin en een context.

## Wat het kind moet kennen en kunnen
| Leerjaar | Kunnen |
|---|---|
| L5 | de al aangeleerde woorden en structuren uit de lijst kennen, begrijpen (luisteren, lezen) en gebruiken (spreken, schrijven) |
| L6 | alle woorden en structuren uit de lijst |

**De woordvelden** (Bijlage 1):
| Algemeen | Specifiek |
|---|---|
| 1.1 bestaan (*être, il y a, qui?*) | 2.1 persoon: gegevens, familie, uiterlijk, persoonlijkheid en gevoelens |
| 1.2 ruimte (*devant, à côté de, loin*) | 2.2 huis, streek en land, flora en fauna |
| 1.3 tijd: indeling (*lundi, janvier, le matin*), verloop (*hier, souvent*) | 2.3 dagelijks leven · 2.4 vrije tijd (spel, sport) |
| 1.4 hoeveelheid: telwoorden, maten, *beaucoup, assez* | 2.5 verplaatsingen, transport, verkeer · 2.6 relaties met anderen |
| 1.5 kwaliteit: waarneming, waardering (*bon, difficile*) | 2.7 lichaam en gezondheid · 2.8 onderwijs |
| 1.6 relaties (*et, ou, parce que*) | 2.9 winkelen, kleding · 2.10 eten en drinken |
| 1.7 deixis (*le, la, je, moi*) | 2.11 diensten · 2.12 taal · 2.13 weer |
Bij sommige woorden staan structuren (*au printemps, à vélo, avoir envie de*) en vormen (*je voudrais*): die horen bij
de leerstof.

## Oefeningen (voorstel)
| Oefening | Voorbeeld |
|---|---|
| Woord in een zin (FR → NL) | *J'ai un **chien**.* → hond (kies of typ) |
| Woord in een zin (NL → FR) | *Ik heb een **kat**.* → *J'ai un ▢* (*chat*) |
| Met het lidwoord | ▢ *maison* (la) · ▢ *livre* (le) |
| Woordveld | welk woord hoort niet bij *le petit-déjeuner*: *pain, beurre, vélo, lait*? |
| Structuur | *Je vais à l'école ▢ vélo.* (à) |
| Getallen | *quarante-sept* = ▢ |
| Herhaalbak per woord | woorden die fout gingen komen terug (zoals de sterke werkwoorden) |

## Leerstof
- Per woordveld een blad: het woord met zijn lidwoord (*le/la*), de vertaling en een voorbeeldzin uit de lijst.
- **Leer een zelfstandig naamwoord altijd met le of la.**
- **Telwoorden (Belgisch Frans, zoals de woordenlijst):** 70 = *septante*, 80 = *quatre-vingts*, 90 = *nonante*.

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `fr_lidwoord_vergeten` | *maison* zonder *la* | "Leer het woord met zijn lidwoord: la maison." |
| `fr_valse_vriend` | *la tante* = de taart | "Une tante is een tante. Een taart is une tarte." |

## Gekozen (Claude, autonoom, 13/12/2026; de ontwikkelaar kijkt na)
- **Frans als derde vak** in het hoofdmenu (de ontwikkelaar, 12/12): Wiskunde · Taal · Frans, met 8 domeinen; wat nog niet
  gebouwd is, zegt "komt binnenkort". Stoppen kreeg toets 0.
- **De lijst:** `inhoud/frans/woorden.json`, 377 woorden in 8 thema's uit de woordvelden (familie, thuis en dieren,
  tijd, school, lichaam en kleren, eten, vrije tijd en verkeer, weer en natuur), elk met lidwoord, geslacht,
  vertalingen, een Franse en een Nederlandse zin en het leerjaar (4 = begin 5de, 5, 6). Een reviewer-agent keek de
  lijst na; de vergelijking met Bijlage 1 wacht op de ontwikkelaar (issue).
- **Vier vormen per woord, altijd in een zin:** lezen (de Franse zin, "Wat betekent ‘chien’?") en schrijven (de
  Nederlandse zin, "Hoe zeg je ‘de hond’ in het Frans?"), elk kiezen of typen. Makkelijk = vooral lezen en kiezen,
  Normaal = alle vier, Moeilijk = meer typen.
- **Juist is ook:** de vorm uit de zin (*mange* = eet, *les oreilles*), een vrouwelijke vorm (*verte*), Belgisch Frans
  (*le bic*, *le prof*, *la toilette*), *oe* voor *œ*, *le lundi* voor *lundi*.
- **Accenten:** snelcodes (e' → é, e` → è, e^ → ê, c, → ç …) en een rij letters om op te klikken onder het vak. Een
  vergeten accent = "Bijna!" + de tweede kans (`fr_accent`). In de ASCII-modus tellen accenten niet.
- **Het lidwoord:** een zn schrijf je met le, la, l' of les. Denkfouten: vergeten, verkeerd geslacht, le/la voor een
  klinker, l zonder apostrof, un/une in plaats van le/la, meervoud zonder les.
- **Kleuren:** le blauw, la rood, l' en les paars (en altijd ook het lidwoord en (m)/(v) zelf, dus ook zonder kleur
  leesbaar); in kleurenblind en contrast eigen tinten.
- **De Leerstof** (de woordenlijst per thema) staat niet open naast een vraag: ze verklapt het antwoord. Ze komt na de
  tips (F1) en na het antwoord.
- **Herhaalbak per woord** (`fr/<id>`): een fout woord komt terug, in een andere vorm.

## Open vragen
1. **Frans als derde vak** in het hoofdmenu? Dat is een verandering aan het hoofdmenu (CLAUDE.md: Claude stopt en
   vraagt). **Aanbeveling:** ja, maar pas na Taal T2; eerst alleen Woordenschat en Lidwoorden.
2. **De woordenlijst in de repo:** de PDF is van Katholiek Onderwijs Vlaanderen. **Aanbeveling:** de PDF niet in de
   repo; Claude zet de woorden over naar `inhoud/frans/woorden.json` (woord, lidwoord, vertaling, woordveld,
   voorbeeldzin, structuur), de ontwikkelaar kijkt een steekproef na.
3. **Septante en nonante:** de woordenlijst gebruikt het Belgische *septante* en *nonante*. **Aanbeveling:** die
   aanleren, en *soixante-dix* en *quatre-vingt-dix* ook goedrekenen (met een opmerking).
4. **Accenten typen** (*é, è, ç, à*): niet elk toetsenbord heeft ze. **Aanbeveling:** het programma aanvaardt de
   letter zonder accent met een opmerking ("Bijna: *élève* heeft accenten"), en toont een rij knoppen é è ê à ç.

## Fasen
- [x] F1 · 0.66.0: de lijst, lezen en schrijven per thema.
- [x] F2 · 0.67.0 (Claude, 13/12): **De getallen tot 100** (begin 5de: 0–20; 5de: tot 69 en de tientallen; 6de: alles,
  Belgisch: *septante, quatre-vingts, nonante*; *soixante-dix* is ook juist, met een opmerking; koppeltekens: *dix-sept*,
  *vingt et un* of *vingt-et-un*); lezen (*quarante-sept* = ▢) en schrijven (47 = ▢), kiezen en typen. **Wat hoort er
  niet bij?** 3 woorden uit één groepje (dieren, kleren, kleuren, dagen …) en 1 uit een ander. De structuren
  (*à vélo, en été*) staan bij Lidwoorden en naamwoorden (zie daar). Woordenschat heeft dan 10 onderwerpen: vol.
