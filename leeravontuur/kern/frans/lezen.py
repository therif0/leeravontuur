"""Frans › Lezen en vertalen (F7, 0.72; werk/afgewerkt/frans/lezen-vertalen-schrijven.md). Zonder curses.

Zes onderwerpen:
- Korte teksten (`fl`, inhoud/frans/teksten.json): een Franse tekst met vragen in het Nederlands, op het scherm van
  Taal › Begrijpend lezen (TB5, kern/taal/lezen.py): het kind kiest een tekst (1.11, 15 per leerjaar), een reeks = één tekst, na een letterlijke vraag "Waar staat het?";
  Frans in het Frans (#180, 0.99.12): elke vraag heeft ook `vraag_fr`, `keuzes_fr` en `uitleg_fr`; op Normaal de
  vraag in het Frans (de keuzes Nederlands), op Moeilijk ook de keuzes en de uitleg; F4 toont het Nederlands;
- Naar het Nederlands (`vn`, naar_nl.json): de juiste vertaling kiezen (Op.stap: 4–6 woorden in het 5de, 6–8 in het 6de);
- Naar het Frans (`vf`, naar_fr.json): de juiste Franse zin kiezen; in het 6de ook zelf typen (3–5 woorden, met een
  lijst van alle juiste vormen; een vergeten accent is "Bijna!");
- Raad het woord (`rw`, raden.json): een doorzichtig woord (la girafe) of een woord dat je uit de zin raadt; op Heel
  moeilijk valse vrienden (le pain is geen pijn).
- Uit het geheugen (`gh`, geheugen.json, 1.17, #168): de Franse zin staat er, en verdwijnt zodra het kind begint te typen
  (`v.data["verdwijnt"]`; geen klok: elk kind leest op zijn tempo). Bij de tweede kans staat hij er weer even;
- Vul de tekst aan (`va`, aanvullen.json, 1.17): een bericht met vier genummerde gaten; elk gat is een kaartje, en de
  keuzes zijn de vier woorden van het bericht.
De denkfouten van Frans die al bestaan (de plaats van het bijvoeglijk naamwoord, pas de …) worden hergebruikt.
"""

import re
from functools import lru_cache
from pathlib import Path

from ..kaartjes import _woorden, juiste, laad_lijst
from ..taal import spelling as SP
from ..taal.lezen import TekstenLezen
from . import lidwoorden as L, tijden as T, voornaamwoorden as V, werkwoorden as W, zinnen as Z
from . import accenten as A
from . import consignes as C
from . import taalniveau as FT
from .kaartjes import FransKaartjes
from .woordenschat import JAAR_NAAM

DENKFOUTEN = {
    # lezen
    "fl_woord_uit_tekst": "kiest iets dat in de tekst staat, maar de vraag niet beantwoordt",
    "fl_eigen_kennis": "kiest iets dat niet in de tekst staat",
    "fl_ontkenning": "ziet ne … pas (niet, geen) niet staan",
    "fl_getal": "leest een getal verkeerd",
    "fl_tijd": "haalt de dag, het uur of de volgorde door elkaar",
    "fl_persoon": "haalt de personen door elkaar (wie is wie?)",
    "fl_te_klein": "kiest een stukje in plaats van het geheel",
    "fl_te_ver": "leest er meer in dan er staat",
    "fl_zelfde_woord": "Waar staat het?: kiest een zin met een woord uit de vraag, zonder het antwoord",
    "fl_terugzoeken": "Waar staat het?: kiest een andere zin",
    # vertalen
    "fl_woord_voor_woord": "vertaalt woord voor woord (ik heb tien jaren, il est beau)",
    "fl_woord": "één woord verkeerd vertaald",
    "fl_etre_avoir": "avoir (hebben) en être (zijn) verward",
    "fl_vraagwoord": "het vraagwoord verkeerd vertaald (où = waar, quand = wanneer)",
    "fl_voegwoord": "het voegwoord verkeerd vertaald (parce que = omdat, mais = maar)",
    "fl_volgorde": "de juiste woorden, maar in een andere volgorde",
    "fr_jouer_a": "jouer le foot in plaats van jouer au foot",
    "fr_ans_weg": "bij de leeftijd ans vergeten (j'ai onze)",
    # uit het geheugen en aanvullen
    "fl_geheugen_weg": "bij het schrijven uit het geheugen een woord vergeten",
    "fl_geheugen_woord": "bij het schrijven uit het geheugen één woord anders geschreven",
    "fl_gat": "kiest bij een tekst met gaten een woord dat op een andere plaats hoort",
    # raden
    "fl_klank": "kiest een woord dat er alleen een beetje op lijkt",
    "fl_context": "kiest een woord dat niet in de zin past",
    "fl_valse_vriend": "een valse vriend: het lijkt op een Nederlands woord, maar betekent iets anders",
}
TEKST = {
    "fl_woord_uit_tekst": "Dat staat wel in de tekst, maar het antwoordt niet op de vraag. Lees de vraag nog eens.",
    "fl_eigen_kennis": "Dat staat niet in de tekst. Zoek het antwoord in de Franse tekst zelf.",
    "fl_ontkenning": "Kijk goed: staat er ne … pas (n' … pas)? Dan is het juist niet zo.",
    "fl_getal": "Lees het getal nog eens goed. Twijfel je? Kijk bij de getallen in je woordenlijst.",
    "fl_tijd": "Kijk nog eens naar de dag, het uur of het moment: lundi, le matin, d'abord, hier, demain …",
    "fl_persoon": "Over wie gaat het? Kijk naar de naam of naar je, tu, il, elle, nous.",
    "fl_te_klein": "Dat is maar een stukje. Kijk naar het geheel: alles samen, of de hele tekst.",
    "fl_te_ver": "Dat staat er niet. Lees de zin nog eens: wat staat er echt?",
    "fl_zelfde_woord": "In die zin staat wel een woord uit de vraag, maar staat het antwoord er ook in? Zoek verder.",
    "fl_terugzoeken": "Zoek de Franse woorden die bij de vraag passen, en lees die zin nog eens goed.",
    "fl_woord_voor_woord": "Woord voor woord werkt hier niet: in het Frans en het Nederlands zeg je dit anders.",
    "fl_woord": "Eén woord klopt niet. Kijk elk woord nog eens na: wat betekent het?",
    "fl_etre_avoir": "Kijk naar het werkwoord: j'ai, tu as, il a = hebben; je suis, tu es, il est = zijn.",
    "fl_vraagwoord": "Kijk naar het vraagwoord: où = waar, quand = wanneer, qui = wie, comment = hoe.",
    "fl_voegwoord": "Kijk naar het woordje tussen de twee delen: parce que = omdat, mais = maar, et = en.",
    "fl_volgorde": "De woorden kloppen, de volgorde niet. Denk aan: un vélo rouge (de kleur na het woord).",
    "fr_jouer_a": "Een sport spelen is jouer à. Denk eraan: à + le wordt au.",
    "fr_ans_weg": "Bij je leeftijd zeg je ook het woord ans (jaar) erbij.",
    "fl_geheugen_weg": "Er ontbreekt een woord. Lees de zin nog eens en tel de woorden.",
    "fl_geheugen_woord": "Eén woord is anders geschreven. Kijk goed naar elke letter.",
    "fl_gat": "Dat woord hoort op een andere plaats. Lees de zin met jouw woord erin.",
    "fl_klank": "Het lijkt er een beetje op, maar lees de hele zin: past dat woord daar?",
    "fl_context": "Lees de hele zin nog eens. Welke betekenis past daar echt?",
    "fl_valse_vriend": "Opgelet, een valse vriend: het lijkt op een Nederlands woord, maar betekent iets anders.",
}
# denkfouten die al bestaan in de andere onderwerpen van Frans (dezelfde code, dezelfde uitleg)
GELEEND = ("fr_bn_plaats_na", "fr_lidwoord", "fr_lidwoord_l", "fr_avoir", "fr_ww_uitgang", "fr_pas_de",
           "fr_ne_vergeten", "fr_ne_elisie", "fr_pas_plaats", "fr_bn_vrouwelijk", "fr_pc_avoir_etre",
           "fr_pc_deelwoord", "fr_futur_infinitief", "fr_plus_jamais", "fr_que_elisie", "fr_je_elisie",
           "fr_deel_bepaald", "fr_aimer", "fr_land_stad", "fr_bez_geslacht")
for _code in GELEEND:
    for _m in (Z, L, T, W, V):   # Zinnen eerst: de uitleg van pas de … gaat over zinnen
        if _code in _m.TEKST:
            TEKST[_code], DENKFOUTEN[_code] = _m.TEKST[_code], _m.DENKFOUTEN[_code]
            break
    else:   # pragma: no cover (een test bewaakt dat elke code een uitleg heeft)
        raise KeyError(_code)
# de uitleg van Voornaamwoorden spreekt over "het woord tussen haakjes", dat hier niet staat
TEKST["fr_bez_geslacht"] = "Mon of ma? Kijk of het woord mannelijk (le frère) of vrouwelijk (la sœur) is."


# ---- Korte teksten ---------------------------------------------------------------------------------------------------
LEES_TIPS = {
    "letterlijk": "Zoek in de tekst een Frans woord dat bij de vraag past (een dag, een naam, een plaats …).",
    "getal": "Zoek het getal in de tekst. Lees het Franse getal rustig: septante = 70, nonante = 90.",
    "woord": "Lees de hele zin met het woord. Lijkt het op een woord dat je kent? Wat past er?",
    "onderwerp": "Waarover gaan bijna alle zinnen? Dat is het onderwerp.",
    "soort_tekst": "Hoe ziet de tekst eruit: een lijstje, stappen, een aanspreking (Chère …), een groet?",
    "waar": "Zoek het Franse woord dat bij de vraag past. Kies de zin waar het antwoord staat.",
}
LEES_ZONDER_BRON = {
    "onderwerp": "Lees de titel en de eerste zin nog eens. Waarover gaat het telkens?",
    "soort_tekst": "Een brief begint met Cher of Chère; een recept heeft stappen; een menu een lijstje.",
}
LEES_TIPS_FR = {
    "letterlijk": "Cherche dans le texte un mot français qui va avec la question (un jour, un nom, un lieu …).",
    "getal": "Cherche le nombre dans le texte. Lis calmement le nombre en français: septante = 70, nonante = 90.",
    "woord": "Lis toute la phrase avec le mot. Il ressemble à un mot que tu connais? Qu'est-ce qui va?",
    "onderwerp": "De quoi parlent presque toutes les phrases? C'est le sujet du texte.",
    "soort_tekst": "Comment est le texte: une liste, des étapes, un début comme ‘Chère …’, des bisous à la fin?",
    "waar": "Cherche le mot français qui va avec la question. Choisis la phrase où est la réponse.",
}
LEES_ZONDER_BRON_FR = {
    "onderwerp": "Relis le titre et la première phrase. De quoi parle-t-on chaque fois?",
    "soort_tekst": "Une lettre commence par Cher ou Chère; une recette a des étapes; un menu, une liste.",
}
FT.registreer(LEES_TIPS, LEES_TIPS_FR)
FT.registreer(LEES_ZONDER_BRON, LEES_ZONDER_BRON_FR)
WAAR_VRAAG_FR = "Où est la réponse? Choisis la phrase. ({vraag})"
LEES_KOP = {s: "LEZEN IN HET FRANS" for s in ("letterlijk", "getal", "woord", "onderwerp", "waar")}
LEES_KOP["soort_tekst"] = "SOORTEN TEKSTEN"
LEES_SPIEKBRIEF = [
    ("Frans: een tekst lezen", "accent"), ("", ""),
    ("LEZEN IN HET FRANS", "accent"),
    ("  Lees eerst de titel: waarover zal het gaan?", ""),
    ("  Je kent niet elk woord? Geen probleem.", ""),
    ("  Zoek de woorden die je wel kent.", ""),
    ("  Lijkt een woord op het Nederlands of het Engels?", ""),
    ("  le zèbre, la radio, la musique", ""),
    ("  ne … pas = niet, geen: het is juist níet zo", ""),
    ("", ""),
    ("SOORTEN TEKSTEN", "accent"),
    ("  een kaart of brief: Cher, Chère … Bisous", ""),
    ("  een menu of lijstje: woorden onder elkaar", ""),
    ("  een recept: il faut … en dan de stappen", ""),
    ("  een affiche: ouvert, fermé, euros, heures", ""),
]


class KorteTeksten(TekstenLezen):
    id = "frans.lezen.teksten"
    naam = "Korte teksten"
    omschrijving = "een Franse tekst kiezen, lezen en vragen beantwoorden"
    hele_tekst = True
    prefix = "fl"   # nooit hernoemen (bewaarde sleutels)
    pad = Path(__file__).resolve().parent.parent.parent / "inhoud" / "frans" / "teksten.json"
    denkfouten = DENKFOUTEN
    DENKFOUT_TEKST, TIPS, TIP_ZONDER_BRON, KOP, SPIEKBRIEF = TEKST, LEES_TIPS, LEES_ZONDER_BRON, LEES_KOP, LEES_SPIEKBRIEF
    ZIN_FOUT = ("fl_zelfde_woord", "fl_terugzoeken")

    jaar_namen = JAAR_NAAM

    def vraag(self, t, q, rng, waar=False, leerjaar=None):
        """Frans in het Frans: Normaal = de vraag in het Frans; Moeilijk = ook de keuzes (taalniveau.zet_talen)."""
        v = super().vraag(t, q, rng, waar=waar, leerjaar=leerjaar)
        if q.get("vraag_fr"):
            if waar:   # Waar staat het antwoord? De keuzes zijn de zinnen van de tekst zelf
                FT.zet_talen(v, WAAR_VRAAG_FR.format(vraag=q["vraag_fr"]))
            else:
                FT.zet_talen(v, q["vraag_fr"], {"tekst": q["vraag_fr"], **FT.opties_in(v, q.get("keuzes_fr", {}))})
        return v

    def diagnose(self, v, getal):
        """Een Franse keuze is dezelfde denkfout als de Nederlandse (de lijst fout heeft de Nederlandse keuzes)."""
        if v.invoer != "leestekst_zin":
            terug = {fr: nl for nl, fr in self.tq(v)[1].get("keuzes_fr", {}).items()}
            getal = terug.get(getal, getal)
        return super().diagnose(v, getal)

    def uitleg(self, v):
        """De uitleg van de vraag: op Moeilijk in het Frans (uitleg_fr); F4 toont het Nederlands."""
        _, q = self.tq(v)
        uit = super().uitleg(v)
        if q.get("uitleg_fr") and uit == [q.get("uitleg")]:
            return [FT.tweetalig(uit[0], q["uitleg_fr"])]
        return uit


# ---- Vertalen en raden (kaartjes) ------------------------------------------------------------------------------------
class _Lezen(FransKaartjes):
    denkfouten = DENKFOUTEN
    DENKFOUT_TEKST = TEKST
    leerstof_tijdens_vraag = False   # de spiekbrief staat dicht bij de vraag: pas na de tips (F1)

    def vraag(self, k, rng):
        v = super().vraag(k, rng)
        v.data["zin_vraag"] = True   # de vraag is al een zin: in het resultaat geen " ?" erachter
        return v


class NaarNederlands(_Lezen):
    id = "frans.lezen.naar_nl"
    naam = "Naar het Nederlands"
    omschrijving = "een Franse zin vertalen: kies wat hij betekent"
    lijst_pad = "frans/naar_nl.json"
    prefix = "vn"
    _TIPS = ["Lees de hele zin eerst. Wie doet het? Wat gebeurt er? Wanneer?",
             "Kijk naar de kleine woordjes: ne … pas (niet), j'ai (ik heb), je suis (ik ben)."]
    TIPS = dict.fromkeys(("kort", "zin", "lang"), _TIPS)
    KOP = dict.fromkeys(("kort", "zin", "lang"), "VERTALEN")
    SPIEKBRIEF = [
        ("Frans: vertalen", "accent"), ("", ""),
        ("VERTALEN", "accent"),
        ("  niet woord voor woord: wat betekent de hele zin?", ""),
        ("  J'ai douze ans. = Ik ben twaalf jaar.", ""),
        ("  Il fait chaud. = Het is warm.", ""),
        ("  une voiture noire = een zwarte auto", ""),
        ("", ""),
        ("KLEINE WOORDJES", "accent"),
        ("  ne … pas = niet, geen   ne … plus = niet meer", ""),
        ("  ne … jamais = nooit", ""),
        ("  hier = gisteren   demain = morgen", ""),
        ("  où = waar   quand = wanneer   parce que = omdat", ""),
    ]

    def tekst(self, k):
        return f"Wat betekent:   {k['zin']}"

    def frans(self, k, v, taal):   # de keuzes blijven Nederlands: vertalen naar het Nederlands is de oefening
        return f"{C.fr('betekent')}   {k['zin']}"

    def uitleg_auto(self, k):
        return [f"{k['zin']}  =  {k['juist']}"]


class NaarFrans(_Lezen):
    id = "frans.lezen.naar_fr"
    naam = "Naar het Frans"
    omschrijving = "een Nederlandse zin in het Frans: kiezen, in het 6de ook typen"
    lijst_pad = "frans/naar_fr.json"
    prefix = "vf"
    _TIPS = ["Vertaal niet woord voor woord. Wie doet het? Welk werkwoord? Dan de rest.",
             "Denk aan: une voiture noire (de kleur na het woord), j'ai douze ans, je n'ai pas de …"]
    TIPS = dict.fromkeys(("kies", "typ", "typ_lang"), _TIPS)
    KOP = dict.fromkeys(("kies", "typ", "typ_lang"), "IN HET FRANS")
    SPIEKBRIEF = [
        ("Frans: een zin in het Frans", "accent"), ("", ""),
        ("IN HET FRANS", "accent"),
        ("  wie → werkwoord → de rest", ""),
        ("  Ik ben twaalf jaar. = J'ai douze ans.", ""),
        ("  Ik heb het koud. = J'ai froid.", ""),
        ("  Het is warm. = Il fait chaud.", ""),
        ("  een zwarte auto = une voiture noire", ""),
        ("  Ik heb geen fiets. = Je n'ai pas de vélo.", ""),
        ("  Ik hou van appels. = J'aime les pommes.", ""),
        ("", ""),
        ("TYPEN", "accent"),
        ("  e' → é, e` → è, c, → ç (of klik op de letter)", ""),
        ("  œ: typ oe (soeur wordt vanzelf sœur)", ""),
        ("  hoofdletter en punt op het einde tellen niet", ""),
    ]

    def spiekbrief(self):
        if SP.ZONDER_TEKENS:   # ASCII: accenten tellen niet, dus geen snelcodes (#177)
            return [r for r in self.SPIEKBRIEF if "e' →" not in r[0] and "œ" not in r[0]]
        return self.SPIEKBRIEF

    def tekst(self, k):
        return (f"Typ in het Frans:   {k['nl']}" if k["soort"] in ("typ", "typ_lang")
                else f"Hoe zeg je in het Frans:   {k['nl']}")

    def frans(self, k, v, taal):   # de Nederlandse zin is de opdracht zelf
        return f"{C.fr('vertaal_fr')}   {k['nl']}"

    def vraag(self, k, rng):
        v = super().vraag(k, rng)   # _Lezen.vraag
        if v.invoer == "frans":
            v.data["zin_typen"] = True   # een zin: het scherm geeft een breed antwoordvak
        return v

    def diagnose(self, v, getal):
        uit = super().diagnose(v, getal)
        if uit is None and v.invoer == "frans" and getal:   # getypt en niet in de lijst: de volgorde?
            code = self.diagnose_extra(self.k(v), getal)
            return (code, self.DENKFOUT_TEKST[code]) if code else None
        return uit

    def diagnose_extra(self, k, getal):
        """Twee woorden naast elkaar omgewisseld (un bleu vélo, getypt): de volgorde. Een andere volgorde van hele
        stukken (Parce qu'il fait beau, je suis content.) kan ook juist zijn: die staat dan in de lijst."""
        w = [x.lower().strip(".,!?") for x in _woorden(getal or "")]
        for j in juiste(k):
            jw = [x.lower().strip(".,!?") for x in _woorden(j)]
            verschil = [i for i in range(min(len(w), len(jw))) if w[i] != jw[i]]
            if len(w) == len(jw) and len(verschil) == 2 and verschil[1] == verschil[0] + 1 \
                    and w[verschil[0]] == jw[verschil[1]] and w[verschil[1]] == jw[verschil[0]]:
                return "fl_volgorde"
        return None

    OOK_GOED_MAX = 2   # F9: een muur van 8 varianten leest een kind niet; de rest telt wel als juist

    def uitleg_auto(self, k):
        eerste, *ook = juiste(k)
        gezien, anders = {eerste.replace(",", "")}, []
        for j in ook:   # zonder komma: geen andere vorm (Demain, j'irai = Demain j'irai)
            if j.replace(",", "") not in gezien:
                gezien.add(j.replace(",", ""))
                anders.append(j)
        if not anders:
            return [f"{k['nl']}  =  {eerste}"]
        rest = len(anders) - self.OOK_GOED_MAX
        return [f"{k['nl']}  =  {eerste}",
                "Ook goed: " + " · ".join(anders[:self.OOK_GOED_MAX]) + (f" (en nog {rest} andere)" if rest > 0 else "")]


class Raden(_Lezen):
    id = "frans.lezen.raden"
    naam = "Raad het woord"
    omschrijving = "een woord raden: het lijkt op het Nederlands, of de zin helpt; valse vrienden"
    lijst_pad = "frans/raden.json"
    prefix = "rw"
    TIPS = {"doorzichtig": ["Zeg het woord zacht. Lijkt het op een Nederlands of Engels woord?",
                            "Past dat woord ook in de zin?"],
            "context": ["Lees de hele zin: wat gebeurt er? Welk woord past op die plaats?",
                        "Kijk naar de woorden die je wel kent in de zin."],
            "valse_vriend": ["Opgelet: het lijkt op een Nederlands woord, maar is het dat ook?",
                             "Lees de hele zin: welke betekenis past daar echt?"]}
    KOP = {"doorzichtig": "WOORDEN RADEN", "context": "WOORDEN RADEN", "valse_vriend": "VALSE VRIENDEN"}
    SPIEKBRIEF = [
        ("Frans: een woord raden", "accent"), ("", ""),
        ("WOORDEN RADEN", "accent"),
        ("  Lijkt het op Nederlands of Engels?", ""),
        ("  le zèbre, la radio, le docteur", ""),
        ("  Lees de zin: wat past er?", ""),
        ("  Il pleut: je prends mon parapluie.", ""),
        ("", ""),
        ("VALSE VRIENDEN", "accent"),
        ("  Ze lijken op Nederlands, maar zijn het niet:", ""),
        ("  le crayon = het potlood (geen krijtje)", ""),
        ("  large = breed (niet lang)", ""),
        ("  la journée = de dag (geen reis)", ""),
    ]

    def tekst(self, k):
        return f"{k['zin']}   Wat betekent ‘{k['woord']}’?"

    def frans(self, k, v, taal):
        return f"{k['zin']}   {C.fr('betekent_woord', k['woord'])}"

    def uitleg_auto(self, k):
        uit = [f"{k['woord']}  =  {k['juist']}"]
        if k["soort"] == "valse_vriend":
            uit.append("Een valse vriend: het lijkt op een Nederlands woord, maar betekent iets anders.")
        return uit


class UitHetGeheugen(NaarFrans):
    """Een Franse zin lezen, onthouden en typen. Nakijken en de volgorde: zoals bij Naar het Frans."""
    id = "frans.lezen.geheugen"
    in_toets = False   # wie vrij mag bladeren, leest de zin gewoon opnieuw
    naam = "Uit het geheugen"
    omschrijving = "lees een Franse zin, onthoud hem en typ hem"
    lijst_pad = "frans/geheugen.json"
    prefix = "gh"
    _TIPS = ["Lees de zin twee keer, zeg hem zacht en tel de woorden. Begin dan pas te typen.",
             "Onthoud wat de zin betekent. Kijk ook naar de accenten en de letters die je niet hoort."]
    TIPS = dict.fromkeys(("kort", "lang"), _TIPS)
    KOP = dict.fromkeys(("kort", "lang"), "ONTHOUDEN")
    SPIEKBRIEF = [
        ("Frans: een zin uit het geheugen", "accent"), ("", ""),
        ("ONTHOUDEN", "accent"),
        ("  1. Lees de zin en denk aan wat hij betekent.", ""),
        ("  2. Zeg hem zacht en tel de woorden.", ""),
        ("  3. Zoek wat je niet hoort: ils jouent, petits.", ""),
        ("  4. Typ. De zin verdwijnt bij de eerste letter.", ""),
        *NaarFrans.SPIEKBRIEF[NaarFrans.SPIEKBRIEF.index(("TYPEN", "accent")) - 1:],
    ]

    def tekst(self, k):
        return f"Lees, onthoud en typ:   {juiste(k)[0]}"

    def frans(self, k, v, taal):
        return f"{C.fr('onthoud')}   {juiste(k)[0]}"

    def vraag(self, k, rng):
        v = super().vraag(k, rng)
        v.data["verdwijnt"] = juiste(k)[0]
        return v

    def diagnose_extra(self, k, getal):
        code = super().diagnose_extra(k, getal)
        if code:
            return code
        w, j = (_woorden(A.normaal(x)) for x in (getal, juiste(k)[0]))
        if len(w) == len(j) - 1 and any(j[:i] + j[i + 1:] == w for i in range(len(j))):
            return "fl_geheugen_weg"
        if len(w) == len(j) and sum(a != b for a, b in zip(w, j)) == 1:
            return "fl_geheugen_woord"
        return None


@lru_cache(maxsize=None)
def berichten():
    """De kaartjes van Vul de tekst aan: één per gat. In het bericht staan de vier woorden tussen [ ]."""
    uit = []
    for b in laad_lijst("frans/aanvullen.json", "berichten"):
        woorden = re.findall(r"\[(.+?)\]", "\n".join(b["regels"]))
        nrs = iter(range(1, len(woorden) + 1))
        regels = [re.sub(r"\[.+?\]", lambda _: f"({next(nrs)})___", r) for r in b["regels"]]
        zinnen = [r for r in b["regels"] for _ in re.findall(r"\[", r)]
        for i, w in enumerate(woorden):
            uit.append({"id": f"{b['id']}_{i + 1}", "soort": "bericht", "leerjaar": b["leerjaar"], "nr": i + 1,
                        "tekst": regels, "zin": zinnen[i].replace("[", "").replace("]", ""), "juist": w,
                        "fout": {x: "fl_gat" for x in woorden if x != w}})
    return tuple(uit)


class VulAan(_Lezen):
    id = "frans.lezen.aanvullen"
    naam = "Vul de tekst aan"
    omschrijving = "een Frans bericht met gaten: welk woord hoort waar?"
    lijst_pad = "frans/aanvullen.json"
    prefix = "va"
    TIPS = {"bericht": ["Lees eerst het hele bericht. Waarover gaat het?",
                        "Welk soort woord past op het gat: iets dat je doet, een ding, of hoe iets is?"]}
    KOP = {"bericht": "EEN TEKST AANVULLEN"}
    SPIEKBRIEF = [
        ("Frans: een tekst aanvullen", "accent"), ("", ""),
        ("EEN TEKST AANVULLEN", "accent"),
        ("  1. Lees het hele bericht.", ""),
        ("  2. Kijk naar het woord vóór het gat:", ""),
        ("     na un, une, le, la, mon: een ding of een dier", ""),
        ("     na je, tu, il, elle, nous: een werkwoord", ""),
        ("     na est of sont: hoe iets of iemand is", ""),
        ("  3. Lees de zin met jouw woord erin.", ""),
    ]

    def alle(self):
        return berichten()

    def tekst(self, k):
        return f"Welk woord hoort op plaats {k['nr']}?"

    def frans(self, k, v, taal):
        return C.fr("plaats", k["nr"])

    def uitleg_auto(self, k):
        return [k["zin"]]


KORTE_TEKSTEN, NAAR_NL, NAAR_FR, RADEN = KorteTeksten(), NaarNederlands(), NaarFrans(), Raden()
GEHEUGEN, AANVULLEN = UitHetGeheugen(), VulAan()
ONDERWERPEN = (KORTE_TEKSTEN, NAAR_NL, NAAR_FR, RADEN, GEHEUGEN, AANVULLEN)
