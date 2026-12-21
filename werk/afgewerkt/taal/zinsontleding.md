# Zinsontleding: wat er nog ontbreekt (soorten zinnen, zinsdelen, L1–L6)

**Status:** afgewerkt: gebouwd in T7 · 0.61.0 (therif0/leeravontuur#151) en 0.61.1 (therif0/leeravontuur#152). Uit het
leerplan Op.stap; de keuzes staan in `docs/taal.md` en op [de kaart van Taal](../../taal/README.md).
**Vak › domein:** Taal › Zinsontleding › Zinsdelen (bestaat, 0.25) · **Leerjaren:** L1–L6 · **Op.stap:** Taalsysteem ›
Zinnen en zinsdelen · **Minimumdoelen:** 4-1.4.10 (zin, onderwerp, persoonsvorm, zinsdeel, gezegde; mededelende,
vragende, uitroepende zin), 6-1.4.8 (lv, mv, nwg, wwg; enkelvoudige en samengestelde zin; ontkennende zin; gebiedende
wijs) · **Zie ook:** `docs/taal.md` (T1)

## Waarom
✔ Zinsdelen aanduiden (pv, o, lv, mv; op Moeilijk wwg, nwg, bwb en zinnen met 2 pv's) bestaat. Op.stap vraagt ook:
- **een zin bouwen** met woorden in de juiste volgorde (L1) en **zinnen korter en langer maken** (L2);
- **soorten zinnen**: mededelend, vragend, uitroepend (L2), enkelvoudig of samengesteld en ontkennend (L5);
- **zinsdelen verplaatsen** terwijl de zin juist blijft (L3: de verplaatsproef);
- **de gebiedende wijs** vormen (L5).
Let op de timing: Op.stap legt het **lv en mv pas in L6** (de app: L5, op vraag van de ontwikkelaar), wwg en nwg in L5.

## Wat het kind moet kennen en kunnen
| Leerjaar | Kunnen |
|---|---|
| L1 | woorden in de juiste volgorde tot een zin |
| L2 | zinnen korter en langer maken; mededelende, vragende, uitroepende zin herkennen |
| L3 | zinsdeel = woord of woordgroep; zinsdelen verplaatsen; een zin opdelen in zinsdelen |
| L4 | pv, o, gezegde; o en pv horen samen; pv vervoegen bij het o; pv ≠ andere werkwoordvormen |
| L5 | wwg en nwg; enkelvoudige en samengestelde zin; ontkennende zin; gebiedende wijs |
| L6 | lv en mv in een enkelvoudige zin |

## Oefeningen (voorstel)
| Oefening | Voorbeeld | Nu |
|---|---|---|
| Zinsdelen aanduiden | | ✔ |
| Zin bouwen | *fiets · een · krijgt · Noor · nieuwe* → ▢ | nieuw |
| Verplaatsproef | zet *morgen* vooraan: *Morgen ▢* | nieuw |
| Soort zin | *Wat een mooi weer!* → uitroepende zin | nieuw |
| Enkelvoudig of samengesteld? | *Ik lees en mijn zus speelt.* | nieuw |
| Maak de zin ontkennend | *Ik heb honger.* → *Ik heb ▢ honger.* | nieuw |

## Leerstof
- **Zinsdeel:** wat je samen kan verplaatsen.
- **Soorten zinnen:** mededelend (.), vragend (?), uitroepend (!), gebiedend (*Kom hier!*), ontkennend (*niet, geen,
  nooit*).
- **Enkelvoudig:** één pv. **Samengesteld:** 2 of meer pv's.

## Denkfouten
De diagnose van Zinsdelen heeft al 8 denkfouten (`zo_…`). Nieuw:
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `zo_verplaats_stuk` | verplaatst maar een deel van een zinsdeel | "*haar kleinzoon* hoort samen: verplaats het samen." |
| `zo_soort_teken` | kiest de soort alleen op het leesteken | "*Kom je?* is een vraag, *Kom!* is een bevel." |

## Gekozen (Claude, zelfstandig, 12/12/2026; de ontwikkelaar kijkt na)
Twee nieuwe onderwerpen in **Taal › Zinsontleding** (naast Zinsdelen), en Gemengd. Alles kiezen of ordenen, niets
vrij typen: een zin kan op te veel manieren juist zijn.

**1. Soorten zinnen** (`taal.zinsontleding.soorten`, een nagekeken lijst van kaartjes zoals Woordenschat,
`inhoud/taal/zinsontleding/soorten_zinnen.json`):
| Soort | Vraag | Leerjaar |
|---|---|---|
| `soort` | *Wat een mooie tekening!* Wat voor zin is dit? mededelend · vragend · uitroepend (· gebiedend) | L3 (3 keuzes), L4+ (4) |
| `enkel` | *Papa kookt en mama dekt de tafel.* enkelvoudig of samengesteld? | L5 |
| `ontkennend` | Niet of geen? *Ik heb ▢ honger.* | L5 |
| `gebiedend` | Maak er een bevel van: *Jij loopt naar de deur.* → *Loop naar de deur!* | L5 |

*nooit* valt weg bij niet/geen: het past bijna overal, dus er zou vaak een tweede juist antwoord zijn.

Denkfouten: `zs_teken` (een bevel, maar het teken misleidde), `zs_eerste_woord` (*Wat een …!* of *Ik vraag me af
…* voor een vraag gehouden), `zs_pv_tellen` (de pv's niet geteld), `zs_niet_geen`, `zs_gebied_t` (een t achter het
bevel), `zs_gebied_inf` (*Lopen naar de deur!*), `zs_geen_bevel` (de zin niet veranderd). *Wil je de deur
dichtdoen?* valt weg: een beleefd bevel in de vorm van een vraag is voor beide te verdedigen (de reviewer).

**2. Zin bouwen** (`taal.zinsontleding.bouwen`, de zinnenmachine, dus geen lijst om na te kijken):
- **Ordenen** (L3+): de stukken van de zin staan door elkaar; zet ze in de juiste volgorde. De opdracht noemt het
  eerste stuk (het onderwerp: "Begin met ‘Tom’."), en er zijn alleen zinsbouwen die met het onderwerp beginnen. Zo
  is er altijd maar één juiste volgorde (een zin als *In het park toont onze buurman de oude foto* kan ook *… toont
  de oude foto onze buurman* zijn: zo'n zin komt er niet in). Een tweede werkwoord (*gekocht*) is een eigen stuk.
  De ordenlijst staat verticaal (B2, nieuw: `Ordenlijst(kolom=True)`, één stuk per rij, ↑↓, spatie of klik =
  oppakken en neerleggen), zodat lange zinsdelen ook in 80×24 passen. Hoofdletters tellen niet mee. Met een
  meewerkend voorwerp is het lijdend voorwerp altijd onbepaald (*een bal*): *geeft de kinderen de bal* kan ook
  *geeft de bal de kinderen* zijn.
  Denkfouten: `zb_begin`, `zb_pv_tweede`, `zb_ww_achteraan`, `zb_mv_lv`.
- **Verplaatsproef** (L3+): "Zet ‘na school’ vooraan. Welke zin is juist?" (de zin staat boven de keuzes). De foute
  keuzes zijn altijd echt fout: de pv niet meteen na het eerste zinsdeel (`zb_inversie`, twee keuzes). Een zinsdeel
  uit elkaar halen valt weg: *De tuin koopt mama brood in.* is een echt werkwoord (inkopen) (de reviewer).

Leerlijn ordenen: L3 o-pv-lv; L4 + mv, nwg; L5 + vd; L6 en 1ste middelbaar de langste zinnen (mv én vd).

**Leerstof:** zinsdeel = wat je samen kan verplaatsen; de pv staat op plaats 2; een tweede werkwoord achteraan; aan
wie vóór wat; de soorten zinnen; enkelvoudig/samengesteld; niet/geen; de gebiedende wijs = de ik-vorm.

## Open vragen
1. **Lv en mv in L5 houden** (de keuze van de ontwikkelaar 7/11) terwijl Op.stap ze in L6 zet? **Aanbeveling:** houden; het
   kind kent ze, en Normaal mag voorlopen.
2. **Zin bouwen en verplaatsen** als nieuw onderwerp "Zinnen bouwen" in Zinsontleding? **Aanbeveling:** ja, met de
   zinnenmachine (die al weet welke woorden een zinsdeel vormen).

## Fasen
Pas als alles gekozen is.
