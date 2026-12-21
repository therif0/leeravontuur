# Zinnen en teksten schrijven: zinsbouw, structuur, signaalwoorden, samenvatten

**Status:** afgewerkt: gebouwd in T10 · 0.64.0 (therif0/leeravontuur#156) en 0.64.1 (therif0/leeravontuur#159). Uit het
leerplan Op.stap; de keuzes staan in `docs/taal.md` en op [de kaart van Taal](../../taal/README.md). Vrij schrijven
(niet na te kijken): geparkeerd in therif0/leeravontuur#144.
**Vak › domein:** Taal › Zinsontleding en Begrijpend lezen (geen nieuw domein, 9/12) · **Leerjaren:** L1–L6 · **Op.stap:** Schrijven › Zinnen en teksten
schrijven; Schrijven om te leren; Schrijven om te delen (zich oriënteren, tot schrijven komen, bijsturen) ·
**Minimumdoelen:** 4-1.2.8–1.2.19, 6-1.2.6–1.2.18

## Waarom
Schrijven is het grootste domein van Op.stap na lezen, en het programma heeft er niets van. Een volledige tekst
nakijken kan een programma zonder AI niet. Wel kan het de **bouwstenen** oefenen die Op.stap uitdrukkelijk noemt:
- zinnen met de juiste **leestekens** en **hoofdletters**;
- **samengestelde zinnen** maken met een voegwoord (L3–L6);
- **structuur**: begin, midden, slot (L3–L4); titels, tussentitels, alinea's en **structuuraanduiders**
  (verwijs-, verbindings- en signaalwoorden; L5–L6);
- **kernwoorden** aanduiden, een **kernidee** in één zin kiezen, een **samenvatting** beoordelen (L1–L6);
- **ideeën ordenen** in een woordspin of schema (L3–L5);
- een tekst **herlezen en verbeteren** op aanwijzing (L3–L6).

## Wat het kind moet kennen en kunnen
| Leerjaar | Zinnen en teksten | Schrijven om te leren |
|---|---|---|
| L1 | korte zinnen "wie doet wat"; punt, vraagteken, uitroepteken | samen gezochte kernwoorden overschrijven; hoofdgedachte in 1–2 zinnen |
| L2 | woordkeuze, zinsbouw; hoofdletters | kernwoorden noteren tijdens het lezen; een schema aanvullen |
| L3 | enkelvoudige en eenvoudig samengestelde zinnen; begin, midden, slot; woordspin | kernwoorden en lijstjes; zelf een schema |
| L4 | inhoud en woordkeuze voor de lezer; verzorgde opmaak | samenvatten in korte zinnen |
| L5 | samengestelde zinnen met komma, dubbele punt, aanhalingstekens, haakjes; titels, tussentitels, alinea's, signaalwoorden; variatie in zinsbouw; figuurlijk taalgebruik, register | kernidee in eigen woorden; samenvatting met kernidee, argumenten, details; aantekeningen |
| L6 | idem zelfstandig; een digitale tekst | idem |

## Oefeningen (voorstel)
| Oefening | Voorbeeld |
|---|---|
| Plak de zinnen met een voegwoord | *Ik blijf thuis. Het regent.* → *Ik blijf thuis ▢ het regent.* (omdat · maar · en) |
| Signaalwoord kiezen | *Eerst … Daarna … Tot slot …* · *Toch* · *Daarom* |
| Zinnen in de juiste volgorde | 5 zinnen van een kort verhaal of een recept |
| Begin, midden of slot? | waar hoort deze zin? |
| Kernwoorden aanduiden | duid in een alinea de 3 belangrijkste woorden aan |
| Het beste kernidee | 3 zinnen: welke vat de tekst het best samen? |
| Verbeter de tekst | 4 fouten (hoofdletter, leesteken, herhaling van een woord, een *en toen*-ketting) |
| Verwijswoord | *Lisa had een hond. **Hij** heette Max.* → hij = ▢ |

## Leerstof
- **Een goede zin:** hoofdletter, één gedachte, een leesteken op het einde.
- **Signaalwoorden:** opsomming (*eerst, daarna, ook*), tegenstelling (*maar, toch*), oorzaak (*omdat, want*),
  gevolg (*daarom, dus*), tijd (*toen, later*), conclusie (*kortom*).
- **Een tekst:** titel, inleiding, midden (een alinea per idee), slot.
- **Samenvatten:** het kernidee + de belangrijkste details, in je eigen woorden, korter dan de tekst.

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `sc_voegwoord_betekenis` | *Ik blijf thuis maar het regent.* | "De regen is de reden: omdat." |
| `sc_detail_kernidee` | kiest een detail als kernidee | "Gaat de hele tekst daarover, of maar één zin?" |

## Gekozen (Claude, zelfstandig, 12/12/2026; de ontwikkelaar kijkt na)
Geen nieuw domein (de keuze van 9/12: 6 domeinen). Twee onderwerpen uit nagekeken lijsten (kaartjes, zoals T5–T7),
elk kaartje met een leerjaar en een vaste id. Het kind schrijft niet vrij: het kiest of ordent, en leert uit de fout.
Wat al elders zit, komt hier niet nog eens: verwijswoorden en het kernidee van een lange tekst (Begrijpend lezen),
hoofdletters en leestekens (Spelling), zinsdelen verplaatsen (Zin bouwen).

**1. Zinnen verbinden** (Zinsontleding › `taal.zinsontleding.verbinden`; komt in Gemengd van Zinsontleding)
| Soort | Leerjaar | Vorm | Voorbeeld |
|---|---|---|---|
| `voegwoord` | L3+ | kies 1 van 3 | *Ik blijf thuis … ik ben ziek.* (want · maar · toen) |
| `signaal` | L4+ | kies 1 van 3 | *We trainden elke dag. … verloren we de finale.* (Toch · Daarom · Eerst) |
| `plakken` | L5+ | kies de juiste zin | *Maak één zin met ‘omdat’.* → de pv schuift naar achteren |
| `functie` | L5+ | kies 1 van 3 | *Wat zegt ‘daardoor’?* (een gevolg · een reden · een tegenstelling) |
- Er past altijd maar één woord: ook de woordvolgorde telt (*want ik ben ziek* · *omdat ik ziek ben*). Nooit
  *want* en *omdat* samen als keuze bij een zin waar beide passen.
- Leerlijn: L3 voegwoord · L4 + signaal · L5–L6 alles (een kaartje van het hoogste leerjaar komt dubbel zo vaak).

**2. Tekst ordenen en verbeteren** (Begrijpend lezen › `taal.lezen.ordenen`)
| Soort | Leerjaar | Vorm | Voorbeeld |
|---|---|---|---|
| `volgorde` | L3+ | ordenlijst in een kolom (B2) | 4 zinnen (L3–L4) of 5 (L5–L6) van een verhaal, recept, uitleg |
| `bms` | L3–L4 | kies | *Waar hoort deze zin: in het begin, het midden of het slot?* |
| `kernidee` | L4+ | kies, het stukje staat erboven | *Welke zin vat het stukje het best samen?* · *Welke titel past?* |
| `verbeteren` | L4+ | kies, het stukje staat erboven | *Wat kan er beter?* (een hoofdletter, een leesteken, een woord dat te vaak terugkomt, *en toen*) |
| `beter` | L5+ | kies, het stukje staat erboven | *Welke versie is het best?* (een verwijswoord, signaalwoorden, de zin splitsen) |
- Ordenen: er is maar één juiste volgorde (tijd, signaalwoorden, verwijswoorden: de reviewer kijkt elke reeks na).
  Na het nakijken staat de lijst **in de juiste volgorde**, met ✔ waar het kind het goed had en ✘ waar niet (de
  hele tekst in de kop paste niet in het vak "Wat ging er mis?" op 80×24). Een zin hoogstens 56 tekens.
- Het stukje boven de keuzes: hoogstens 4 regels van 60 tekens, zodat alles past op 80×24.
- Leerlijn: L3 volgorde, bms · L4 + kernidee, verbeteren · L5–L6 volgorde, kernidee, verbeteren, beter.

**Denkfouten** (verklappen niets, hoogstens 2 regels)
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `zv_betekenis` | *Ik blijf thuis maar ik ben ziek.* | "Lees de zin met jouw woord. Klopt het verband: een reden, een tegenstelling, een tijd?" |
| `zv_volgorde` | *omdat* waar de pv vooraan staat | "Kijk waar de pv staat na het gat: meteen na het onderwerp, of helemaal achteraan?" |
| `zv_oorzaak_gevolg` | *daarom* waar een reden hoort | "Reden of gevolg? De reden zegt waarom; het gevolg zegt wat er daarna van komt." |
| `zv_signaal` | *Daarom* waar een tegenstelling hoort | "Wat is het verband tussen de twee zinnen: een tegenstelling, een gevolg, een tijd …?" |
| `zv_bijzin_pv` | *… omdat ik ben ziek.* | "Na omdat, als, terwijl … schuift de pv naar het einde van de zin." |
| `zv_hoofdzin_pv` | *… want ik ziek ben.* | "Na want, maar, en, dus blijft de zin gewoon: de pv schuift niet." |
| `zv_punt` | twee zinnen met een punt ertussen | "Je moest er één zin van maken: geen punt in het midden." |
| `zv_inversie` | *Omdat het regent, we blijven binnen.* | "Staat de bijzin vooraan? Dan komt daarna meteen de pv." |
| `to_begin` | een verkeerde eerste zin | "Hoe begint de tekst? Welke zin vertelt wie, waar of waarover het gaat?" |
| `to_slot` | een verkeerde laatste zin | "Welke zin rondt het af? Die komt helemaal achteraan." |
| `to_signaal` | de rest | "Kijk naar de signaalwoorden en verwijswoorden: eerst, daarna, toen, hij, dat …" |
| `to_detail` | een detail als kernidee | "Gaat het hele stukje daarover, of maar één zin?" |
| `to_niet_in_tekst` | een kernidee dat er niet staat | "Staat dat echt in het stukje? Kijk wat er staat, niet wat je denkt." |
| `to_nieuwe_fout` | een versie met een nieuwe fout | "Kijk goed: staat er in die versie geen nieuwe fout?" |
| `to_betekenis` | een versie die iets anders zegt | "Zegt die versie nog hetzelfde als het stukje?" |
| `to_en_toen` | een versie met nog altijd *en toen* | "Staat er in die versie nog altijd ‘en toen’?" |

**Tips → spiekbrief.** Tip 1 = de aanpak (lees de zin met elk woord; zoek de eerste zin), tip 2 = de regel; dan
de spiekbrief: VOEGWOORDEN (en, maar, want, of, dus; omdat, als, toen, terwijl, zodat, hoewel: de pv achteraan),
SIGNAALWOORDEN (per verband één voorbeeld; de vragen gebruiken ook andere), EEN TEKST (begin, midden, slot;
alinea's; titel), HERLEZEN (de checklist: hoofdletter, leesteken, herhaling, *en toen*).

## Open vragen (beantwoord in Gekozen; de ontwikkelaar kijkt na)
1. **Een domein "Schrijven"** in Taal (dan 7 domeinen) met de bouwstenen? **Aanbeveling:** ja, en de tekstoefening
   (T6 in `docs/taal.md`) hoort hier ook.
2. **Vrije teksten** schrijven (een verhaal, een brief) kan het programma niet nakijken. **Aanbeveling:** een
   schrijfopdracht met een checklist die het kind zelf afvinkt en die de ouder in het ouderdeel kan lezen; later.

## Fasen
- [x] T10 · 0.64.0: Zinnen verbinden en Tekst ordenen en verbeteren (branch `t10-schrijven`)
