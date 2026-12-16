"""Frans › Voornaamwoorden (F5, 0.70; werk/afgewerkt/frans/voornaamwoorden.md). Zonder curses.

Zes onderwerpen uit nagekeken lijsten van kaartjes (inhoud/frans/, gemaakt met de woorden van de woordenlijst: het
geslacht komt altijd uit de lijst en staat tussen haakjes, het kind moet nooit raden):
- Il, elle, ils, elles (`vo`, onderwerp.json): een onderwerp vervangen (ook dingen; een gemengde groep = ils);
- Moi, toi, lui (`vb`, beklemtoond.json): na avec, pour, chez, alleen of vooraan (Moi, je …);
- Mon, ma, mes (`vz`, bezittelijk.json): het bezittelijk voornaamwoord (sa maison = zijn én haar huis);
- Ce, cet, cette, ces (`va`, aanwijzend.json);
- Quel, quelle (`vq`, vragend.json);
- Le, la, les (`vl`, lijdend.json, 6de): het lijdend voorwerp vóór het werkwoord (je la mange).
Altijd kiezen met één klik; elke foute keuze is een denkfout met haar eigen uitleg (die het antwoord niet zegt).
"""

from ..kaartjes import opties
from . import consignes as C
from . import taalniveau as T
from .kaartjes import FransKaartjes, invullen
from .lidwoorden import TEKST as TEKST_LIDWOORDEN

DENKFOUTEN = {
    "fr_vnw_ding": "il of elle verward bij een ding (il voor la voiture)",
    "fr_vnw_gemengd": "elles voor een groep met een jongen of een mannelijk woord (Léa et Lucas = ils)",
    "fr_vnw_geslacht": "il en elle (of ils en elles, eux en elles) verward bij mensen",
    "fr_vnw_getal": "enkelvoud en meervoud verward (il voor les chiens)",
    "fr_vnw_nous_vous": "nous, vous en ils verward (Ma sœur et moi = nous, Toi et Léa = vous)",
    "fr_vnw_moi": "je, tu, il of ils waar moi, toi, lui of eux hoort (avec je)",
    "fr_vnw_persoon": "de verkeerde persoon (toi voor met hem)",
    "fr_vnw_eux": "ils na een voorzetsel (avec ils in plaats van avec eux)",
    "fr_bez_geslacht": "mon en ma (ton/ta, son/sa) verward: mannelijk of vrouwelijk",
    "fr_sa_son": "son of sa gekozen naar de bezitter (son maison voor zijn huis)",
    "fr_bez_klinker": "ma voor een klinker (ma école in plaats van mon école)",
    "fr_bez_getal": "enkelvoud en meervoud verward (mon livres)",
    "fr_bez_persoon": "de verkeerde bezitter (ton voor mijn, son voor hun)",
    "fr_ce_geslacht": "ce en cette verward: mannelijk of vrouwelijk",
    "fr_cet": "ce en cet verward (ce arbre, cet livre)",
    "fr_cet_vrouwelijk": "cet bij een vrouwelijk woord (cet école)",
    "fr_ce_getal": "enkelvoud en meervoud verward (ce livres)",
    "fr_h_aspire": "cet voor een woord met een h die als medeklinker telt (cet hamster)",
    "fr_quel_geslacht": "quel en quelle verward: mannelijk of vrouwelijk",
    "fr_quel_getal": "enkelvoud en meervoud verward (quel livres)",
    "fr_lv_geslacht": "le en la verward als lijdend voorwerp",
    "fr_lv_klinker": "le of la voor een klinker (je le aime)",
    "fr_lv_getal": "enkelvoud en meervoud verward (je la mange bij les frites)",
    "fr_lv_onderwerp": "il, elle, ils of elles als lijdend voorwerp (je elle mange)",
    "fr_lv_plaats": "le, la of les ná het werkwoord (je mange la)",
}
TEKST = {
    "fr_vnw_ding": "Ook een dier of een ding is il of elle: mannelijk (le, un) → il, vrouwelijk (la, une) → elle.",
    "fr_vnw_gemengd": "Is er één jongen (of één mannelijk woord) bij? Dan gebruik je de mannelijke vorm.",
    "fr_vnw_geslacht": "Gaat het over een jongen of een meisje (of over jongens of meisjes)?",
    "fr_vnw_getal": "Is het één, of zijn het er meer?",
    "fr_vnw_nous_vous": "Hoort moi (ik) erbij? Dan is het nous. Hoort toi (jij) erbij? Dan is het vous.",
    "fr_vnw_moi": "Na avec, pour, chez, alleen of vooraan voor de nadruk: moi, toi, lui … (niet je, tu, il).",
    "fr_vnw_persoon": "Lees het Nederlands tussen haakjes: over wie gaat het?",
    "fr_vnw_eux": "Na een voorzetsel (avec, pour, chez) of na c'est wordt ils: eux.",
    "fr_bez_geslacht": "Kijk naar het woord tussen haakjes: is het mannelijk of vrouwelijk?",
    "fr_sa_son": "Son en sa kijken naar het woord, niet naar de bezitter: sa maison = zijn én haar huis.",
    "fr_bez_klinker": "Begint het woord met een klinker of een h? Dan wordt ma: mon (mon amie), ook al is het vrouwelijk.",
    "fr_bez_getal": "Is het één ding, of zijn het er meer?",
    "fr_bez_persoon": "Lees het Nederlands tussen haakjes: van wie is het?",
    "fr_ce_geslacht": "Kijk naar het woord tussen haakjes: is het mannelijk (ce) of vrouwelijk (cette)?",
    "fr_cet": "Cet staat alleen voor een mannelijk woord dat met een klinker of een h begint (cet ami).",
    "fr_cet_vrouwelijk": "Cet is alleen voor een mannelijk woord; bij een vrouwelijk woord is het altijd cette.",
    "fr_ce_getal": "Is het één, of zijn het er meer? In het meervoud is het ces (ook bij een vrouwelijk woord).",
    "fr_h_aspire": TEKST_LIDWOORDEN["fr_h_aspire"],
    "fr_quel_geslacht": "Quel past zich aan het woord aan: is het mannelijk of vrouwelijk (kijk tussen haakjes)?",
    "fr_quel_getal": "Quel past zich aan het woord aan: is het één, of zijn het er meer?",
    "fr_lv_geslacht": "Kijk naar het woord dat je vervangt: le voor een mannelijk woord, la voor een vrouwelijk.",
    "fr_lv_klinker": "Begint het werkwoord met een klinker of een h? Dan wordt le of la: l'.",
    "fr_lv_getal": "Kijk naar het woord dat je vervangt: is het één, of zijn het er meer?",
    "fr_lv_onderwerp": "Il, elle, ils en elles doen iets (het onderwerp). Wat je eet, ziet of zoekt: le, la, les.",
    "fr_lv_plaats": "Le, la en les staan in het Frans vóór het werkwoord: je le vois (ik zie hem).",
}


class _Voornaamwoorden(FransKaartjes):
    denkfouten = DENKFOUTEN
    DENKFOUT_TEKST = TEKST

    @staticmethod
    def _haakjes(*delen):
        if not any(delen):
            return ""
        return "   (" + "; ".join(d for d in delen if d) + ")"


def _fr(lidwoord):
    """Een lidwoord met het geslacht erbij in het Frans (#180): "les voitures: vrouwelijk" → "les voitures: féminin"."""
    if not lidwoord:
        return lidwoord
    return lidwoord.replace("vrouwelijk", "féminin").replace("mannelijk", "masculin")


# ---- Il, elle, ils, elles --------------------------------------------------------------------------------------------
class Onderwerpen(_Voornaamwoorden):
    id = "frans.voornaamwoorden.onderwerp"
    naam = "Il, elle, ils, elles"
    omschrijving = "een onderwerp vervangen: Léa et Lucas → ils, la voiture → elle"
    lijst_pad = "frans/onderwerp.json"
    prefix = "vo"
    TIPS = {s: ["Is het één of zijn het er meer? Is het mannelijk of vrouwelijk?",
                "Ook een ding is il of elle: le vélo → il, la table → elle."] for s in ("mensen", "groepen", "dingen")}
    TIPS["nous_vous"] = ["Hoort moi (ik) erbij? Dan nous. Hoort toi (jij) erbij? Dan vous.",
                         "Kijk ook naar het werkwoord: -ons hoort bij nous, -ez bij vous."]
    KOP = {s: "IL, ELLE, ILS, ELLES" for s in ("mensen", "groepen", "dingen")} | {"nous_vous": "NOUS EN VOUS"}
    SPIEKBRIEF = [
        ("Frans: il, elle, ils, elles", "accent"), ("", ""),
        ("IL, ELLE, ILS, ELLES", "accent"),
        ("  il    = hij, een mannelijk ding   le vélo → il", ""),
        ("  elle  = zij, een vrouwelijk ding  la table → elle", ""),
        ("  ils   = zij (meer), mannelijk     les chiens → ils", ""),
        ("  elles = zij (meer), vrouwelijk    les filles → elles", ""),
        ("", ""),
        ("  Een groep met één jongen of één mannelijk", "dim"),
        ("  woord erbij: ils (Léa et Lucas → ils).", "dim"),
        ("", ""),
        ("NOUS EN VOUS", "accent"),
        ("  Ma sœur et moi → nous (ik hoor erbij)", ""),
        ("  Toi et Léa → vous (jij hoort erbij)", ""),
    ]

    def tekst(self, k):
        haakjes = self._haakjes(k["lidwoord"]) if k.get("lidwoord") else ""   # bij l' en les: het geslacht
        return f"Welk woord past?   {k['zin']}  →  {k['gat']}{haakjes}"

    def frans(self, k, v, taal):
        haakjes = self._haakjes(_fr(k["lidwoord"])) if k.get("lidwoord") else ""
        return f"{C.fr('woord')}   {k['zin']}  →  {k['gat']}{haakjes}"

    def uitleg_auto(self, k):
        j, d = k["juist"].lower(), k["deel"]
        uit = [f"{k['zin']} → {invullen(k['gat'], k['juist'])}"]
        if k["soort"] == "nous_vous":
            uit.append(f"{d}: {'moi (ik) hoort erbij: nous' if j == 'nous' else 'toi (jij) hoort erbij: vous'}.")
        elif j == "ils" and " et " in d:
            uit.append(f"{d}: meer dan één, en er is een jongen of een mannelijk woord bij: ils.")
        elif k["soort"] == "dingen":
            uit.append(f"{d}: {'meervoud' if j.endswith('s') else 'één ding'}, "
                       f"{'mannelijk' if j.startswith('il') else 'vrouwelijk'}: {j}.")
        else:   # mensen en groepen zonder et
            uit.append(f"{d}: " + {"il": "één jongen of man", "elle": "één meisje of vrouw",
                                   "ils": "meer dan één, met minstens één jongen of man",
                                   "elles": "meer dan één, alleen meisjes of vrouwen"}[j] + f": {j}.")
        return uit


# ---- Moi, toi, lui ---------------------------------------------------------------------------------------------------
class Beklemtoond(_Voornaamwoorden):
    id = "frans.voornaamwoorden.beklemtoond"
    naam = "Moi, toi, lui"
    omschrijving = "moi, toi, lui, elle, nous, vous, eux, elles: avec moi, c'est toi"
    lijst_pad = "frans/beklemtoond.json"
    prefix = "vb"
    TIPS = {s: ["Na avec, pour, chez, na c'est, alleen of vooraan: moi, toi, lui, elle …",
                "Lees het Nederlands tussen haakjes: over wie gaat het?"] for s in ("moi_toi", "lui_elle", "meervoud")}
    KOP = {s: "MOI, TOI, LUI …" for s in ("moi_toi", "lui_elle", "meervoud")}
    SPIEKBRIEF = [
        ("Frans: moi, toi, lui", "accent"), ("", ""),
        ("MOI, TOI, LUI …", "accent"),
        ("  je → moi      nous  → nous", ""),
        ("  tu → toi      vous  → vous", ""),
        ("  il → lui      ils   → eux", ""),
        ("  elle → elle   elles → elles", ""),
        ("", ""),
        ("  na avec, pour, chez:  avec moi, pour toi", ""),
        ("  na c'est:             c'est lui", ""),
        ("  alleen of vooraan:    Moi aussi! Moi, je …", ""),
    ]

    def tekst(self, k):
        return f"Vul aan: {k['zin']}{self._haakjes(k['zin_nl'])}"

    # de Nederlandse hint (ik, met jou …) zegt wie: in het Frans het onderwerp dat erbij hoort (je → moi)
    PERSOON = {"moi": "je", "toi": "tu", "lui": "il", "elle": "elle", "nous": "nous", "vous": "vous", "eux": "ils",
               "elles": "elles"}

    def frans(self, k, v, taal):
        return f"{C.fr('vul_aan')} {k['zin']}{self._haakjes(self.PERSOON[k['juist'].lower()])}"

    def uitleg_auto(self, k):
        return [f"{invullen(k['zin'], k['juist'])}  ({k['zin_nl']})",
                "Na avec, pour, chez, na c'est, alleen of vooraan: moi, toi, lui, elle, nous, vous, eux, elles."]


# ---- Mon, ma, mes ----------------------------------------------------------------------------------------------------
BEZIT = (("mon", "ma", "mes", "mijn"), ("ton", "ta", "tes", "jouw"), ("son", "sa", "ses", "zijn, haar"),
         ("notre", "notre", "nos", "ons, onze"), ("votre", "votre", "vos", "jullie"), ("leur", "leur", "leurs", "hun"))


class Bezittelijk(_Voornaamwoorden):
    id = "frans.voornaamwoorden.bezittelijk"
    naam = "Mon, ma, mes"
    omschrijving = "het bezittelijk voornaamwoord: mon vélo, ma sœur, mes amis"
    lijst_pad = "frans/bezittelijk.json"
    prefix = "vz"
    TIPS = {s: ["Van wie is het (het Nederlands)? En dan: is het woord mannelijk, vrouwelijk of meervoud?",
                "Voor een klinker of h wordt ma, ta, sa: mon, ton, son (mon amie)."]
            for s in ("mijn", "jouw", "ons_hun")}
    TIPS["zijn_haar"] = ["Son en sa kijken naar het woord, niet naar wie het heeft.",
                         "sa maison = zijn huis én haar huis (maison is vrouwelijk)."]
    KOP = {"mijn": "MON, MA, MES", "jouw": "MON, MA, MES", "zijn_haar": "ZIJN OF HAAR?", "ons_hun": "MON, MA, MES"}
    SPIEKBRIEF = [
        ("Frans: mon, ma, mes", "accent"), ("", ""),
        ("MON, MA, MES", "accent"),
        ("             mannelijk  vrouwelijk  meervoud", "dim"),
        ("  mijn       mon        ma          mes", ""),
        ("  jouw       ton        ta          tes", ""),
        ("  zijn/haar  son        sa          ses", ""),
        ("  ons        notre      notre       nos", ""),
        ("  jullie     votre      votre       vos", ""),
        ("  hun        leur       leur        leurs", ""),
        ("", ""),
        ("  Voor een klinker of h: mon amie, ton école", ""),
        ("", ""),
        ("ZIJN OF HAAR?", "accent"),
        ("  Het woord beslist, niet wie het heeft:", ""),
        ("  sa maison = zijn huis én haar huis", ""),
        ("  son vélo  = zijn fiets én haar fiets", ""),
    ]

    def tekst(self, k):
        return f"Welk woord past?   ___ {k['woord']}{self._haakjes(k['nl'], k['lidwoord'])}"

    # van wie? mijn = à moi … (het Nederlandse eerste woord zegt het; zijn of haar: à lui of à elle)
    VAN_WIE = {"mijn": "à moi", "jouw": "à toi", "je": "à toi", "zijn": "à lui", "haar": "à elle", "ons": "à nous",
               "onze": "à nous", "jullie": "à vous", "hun": "à eux"}

    def frans(self, k, v, taal):
        wie = self.VAN_WIE.get(k["nl"].split()[0].lower())
        return f"{C.fr('woord')}   ___ {k['woord']}{self._haakjes(wie, _fr(k['lidwoord']))}"

    def uitleg_auto(self, k):
        j, w, lw = k["juist"], k["woord"], k["lidwoord"]
        uit = [f"{j} {w} = {k['nl']}"]
        if j in ("mes", "tes", "ses", "nos", "vos", "leurs"):
            uit.append(f"{lw}: meervoud, dus {j}.")
        elif lw.startswith("une ") and j in ("mon", "ton", "son"):
            uit.append(f"{w} is vrouwelijk, maar begint met een klinker of h: {j} (zoals mon amie).")
        elif j in ("notre", "votre", "leur"):
            uit.append(f"{lw}: één ding, dus {j}.")
        else:
            uit.append(f"{lw}: {'mannelijk' if j in ('mon', 'ton', 'son') else 'vrouwelijk'}, dus {j}.")
        if k["soort"] == "zijn_haar" and j in ("son", "sa"):
            nl = k["nl"].split(" ", 1)[-1]   # "haar winterjas" → "winterjas"
            uit.append(f"Zijn {nl} of haar {nl}: in het Frans allebei {j} {w}.")
        return uit


# ---- Ce, cet, cette, ces ---------------------------------------------------------------------------------------------
class Aanwijzend(_Voornaamwoorden):
    id = "frans.voornaamwoorden.aanwijzend"
    naam = "Ce, cet, cette, ces"
    omschrijving = "het aanwijzend voornaamwoord: ce livre, cet ami, cette école, ces chats"
    lijst_pad = "frans/aanwijzend.json"
    prefix = "va"
    TIPS = {s: ["Is het woord mannelijk (ce) of vrouwelijk (cette)? Meervoud: altijd ces.",
                "Een mannelijk woord met een klinker of h: cet (cet ami, cet homme)."]
            for s in ("enkelvoud", "meervoud", "cet")}
    KOP = {s: "CE, CET, CETTE, CES" for s in ("enkelvoud", "meervoud", "cet")}
    SPIEKBRIEF = [
        ("Frans: ce, cet, cette, ces", "accent"), ("", ""),
        ("CE, CET, CETTE, CES", "accent"),
        ("  ce    mannelijk          ce livre, ce garçon", ""),
        ("  cet   mannelijk + klinker  cet ami, cet homme", ""),
        ("  cette vrouwelijk         cette école, cette fille", ""),
        ("  ces   meervoud           ces livres, ces filles", ""),
        ("", ""),
        ("  dit, dat, deze, die: altijd ce, cet, cette, ces", "dim"),
        ("  ce matin = vanmorgen, ce soir = vanavond", "dim"),
        ("  ce hamster: die h telt als een medeklinker", "dim"),
    ]

    def tekst(self, k):
        return f"Welk woord past?   ___ {k['woord']}{self._haakjes(k['nl'], k['lidwoord'])}"

    def frans(self, k, v, taal):   # deze, dit … zegt niets meer: het lidwoord zegt het geslacht
        return f"{C.fr('woord')}   ___ {k['woord']}{self._haakjes(_fr(k['lidwoord']))}"

    def uitleg_auto(self, k):
        j, w, lw = k["juist"], k["woord"], k["lidwoord"]
        reden = {"ces": "meervoud", "cette": "vrouwelijk", "cet": "mannelijk, en het begint met een klinker of h",
                 "ce": "mannelijk"}[j]
        uit = [f"{j} {w} = {k['nl']}", f"{lw}: {reden}, dus {j}."]
        if j == "ce" and w == "hamster":
            uit.append(TEKST["fr_h_aspire"])
        return uit


# ---- Quel, quelle ----------------------------------------------------------------------------------------------------
class Vragend(_Voornaamwoorden):
    id = "frans.voornaamwoorden.vragend"
    naam = "Quel, quelle"
    omschrijving = "het vragend voornaamwoord: quel âge, quelle heure, quels livres"
    lijst_pad = "frans/vragend.json"
    prefix = "vq"
    TIPS = {s: ["Quel past zich aan het woord aan, zoals een lidwoord: mannelijk of vrouwelijk, één of meer?",
                "Je hoort het niet: quel, quelle, quels en quelles klinken hetzelfde."] for s in ("enkelvoud", "meervoud")}
    KOP = {"enkelvoud": "QUEL, QUELLE", "meervoud": "QUEL, QUELLE"}
    SPIEKBRIEF = [
        ("Frans: quel, quelle", "accent"), ("", ""),
        ("QUEL, QUELLE", "accent"),
        ("  quel     mannelijk        Quel âge as-tu?", ""),
        ("  quelle   vrouwelijk       Quelle heure est-il?", ""),
        ("  quels    meervoud, man.   Quels livres?", ""),
        ("  quelles  meervoud, vrouw. Quelles fleurs?", ""),
        ("", ""),
        ("  Ze klinken alle vier hetzelfde: kijk naar", "dim"),
        ("  het woord dat erbij hoort.", "dim"),
    ]

    def tekst(self, k):
        return f"Vul aan: {k['zin']}{self._haakjes(k['zin_nl'], k.get('lidwoord'))}"

    def frans(self, k, v, taal):   # het lidwoord zegt het geslacht; de Nederlandse vraag alleen op Normaal
        zin_nl = None if taal == T.MOEILIJK else k["zin_nl"]
        return f"{C.fr('vul_aan')} {k['zin']}{self._haakjes(zin_nl, _fr(k.get('lidwoord')))}"

    def voor_niveau(self, k, p):
        """Vanaf het 6de staan quels en quelles ook bij de keuzes van een woord in het enkelvoud (5de: quel, quelle)."""
        if k["soort"] != "enkelvoud" or (p or {}).get("max_leerjaar", 5) < 6:
            return k
        meer = {v + "s": "fr_quel_getal" for v in opties(k) if not v.lower().endswith("s")}
        return {**k, "fout": {**k["fout"], **{v: c for v, c in meer.items() if v not in k["fout"]}}}

    def diagnose_extra(self, k, getal):
        if k["soort"] == "enkelvoud" and (getal or "").strip().lower() in ("quels", "quelles"):
            return "fr_quel_getal"
        return None

    def uitleg_auto(self, k):
        j, lw = k["juist"].lower(), k.get("lidwoord", "")
        reden = {"quel": "mannelijk", "quelle": "vrouwelijk", "quels": "meervoud, mannelijk",
                 "quelles": "meervoud, vrouwelijk"}[j]
        return [f"{invullen(k['zin'], k['juist'])}  ({k['zin_nl']})", f"{lw}: {reden}, dus {j}."]


# ---- Le, la, les (lijdend voorwerp) ----------------------------------------------------------------------------------
class Lijdend(_Voornaamwoorden):
    id = "frans.voornaamwoorden.lijdend"
    naam = "Le, la, les"
    omschrijving = "het lijdend voorwerp vóór het werkwoord: je le vois, je la mange"
    lijst_pad = "frans/lijdend.json"
    prefix = "vl"
    TIPS = {"vorm": ["Welk woord vervang je? le (mannelijk), la (vrouwelijk), les (meervoud).",
                     "Voor een klinker of h: l' (je l'aime)."],
            "plaats": ["Le, la en les staan vóór het werkwoord.",
                       "je le vois = ik zie hem; je la mange = ik eet ze (la soupe = de soep)."]}
    KOP = {"vorm": "LE, LA, LES", "plaats": "LE, LA, LES"}
    SPIEKBRIEF = [
        ("Frans: le, la, les (lijdend voorwerp)", "accent"), ("", ""),
        ("LE, LA, LES", "accent"),
        ("  Tu manges le gâteau?  Oui, je le mange.", ""),
        ("  Tu manges la pomme?   Oui, je la mange.", ""),
        ("  Tu manges les frites? Oui, je les mange.", ""),
        ("  Tu aimes la musique?  Oui, je l'aime.", ""),
        ("", ""),
        ("  le, la, les staan vóór het werkwoord", ""),
        ("  voor een klinker of h: l'", ""),
        ("  il, elle = wie het doet, niet wat je eet", "dim"),
    ]

    def tekst(self, k):
        if k["soort"] == "plaats":
            return f"Kies het juiste antwoord:   {k['zin']}"
        return f"Vul aan: {k['zin']}"

    def frans(self, k, v, taal):
        if k["soort"] == "plaats":
            return f"{C.fr('antwoord')}   {k['zin']}"
        return f"{C.fr('vul_aan')} {k['zin']}"

    def uitleg_auto(self, k):
        if k["soort"] == "plaats":
            return [k["zin"].replace("___", k["juist"]), "Le, la en les staan vóór het werkwoord."]
        j = k["juist"]
        reden = {"le": "een mannelijk woord", "la": "een vrouwelijk woord", "les": "meervoud",
                 "l'": "het werkwoord begint met een klinker of h"}[j]
        return [invullen(k["zin"], j), f"{j}: {reden}."]


ONDERWERP, BEKLEMTOOND, BEZITTELIJK, AANWIJZEND, VRAGEND, LIJDEND = (
    Onderwerpen(), Beklemtoond(), Bezittelijk(), Aanwijzend(), Vragend(), Lijdend())
ONDERWERPEN = (ONDERWERP, BEKLEMTOOND, BEZITTELIJK, AANWIJZEND, VRAGEND, LIJDEND)
