"""Frans › Lidwoorden en naamwoorden › De -e en de -s (1.14.0, #179; werk/frans/aanvullen.md). Zonder curses.

Duid in een zin de woorden aan met een markeerder: de -e van het vrouwelijk (une petite table verte) of de -s van het
meervoud (les petits chats). Hetzelfde aanduiden als de hoofdletters bij Taal (invoer "spellingstappen", één stap van
de soort "woorden"; kern/taal/spelling.py). De zinnen staan in inhoud/frans/markeerders.json:
- `mannelijk` of `enkelvoud`: {woord: hoe het is zonder de markeerder} = de juiste woorden;
- `valkuil`: {woord: "woord" of "ww"}: eindigt op dezelfde letter, maar die hoort bij het woord zelf (table, dans) of
  is de uitgang van een werkwoord (il mange, tu manges).
Elk woord van de zin dat op die letter eindigt, staat in een van de twee (tests/test_f2_frans.py).
"""

from ..onderwerp import Vraag
from ..taal import spelling as SP
from ..taal.werkwoorden import Stap
from ..taal.zinnen import LT, Woord, Zin
from . import taalniveau as T
from .kaartjes import FransKaartjes

DENKFOUTEN = {
    "fr_mark_letter": "een woord aangeduid dat niet op -e (of -s) eindigt",
    "fr_mark_eigen": "een -e of -s aangeduid die bij het woord zelf hoort (une table, dans)",
    "fr_mark_ww": "de uitgang van een werkwoord aangeduid (il mange, tu manges)",
    "fr_mark_vergeten": "een markeerder overgeslagen (vaak het lidwoord: une, les, des)",
}
TEKST = {
    "fr_mark_letter": "Kijk naar de laatste letter van elk woord dat je aanduidde.",
    "fr_mark_eigen": "Bij een van je woorden hoort die letter bij het woord zelf. Haal ze weg: wat blijft er over?",
    "fr_mark_ww": "Een van je woorden is een werkwoord: die letter is de uitgang van het werkwoord.",
    "fr_mark_vergeten": "Je mist er nog een. Kijk ook naar de kleine woorden vooraan.",
}
OPDRACHT = {
    "vrouwelijk": ("Welke woorden hebben een -e van het vrouwelijk?", "Quels mots ont le -e du féminin?"),
    "meervoud": ("Welke woorden hebben een -s van het meervoud?", "Quels mots ont le -s du pluriel?"),
}


def zonder(k):
    """{woord: hoe het is zonder de markeerder} van een kaartje."""
    return k["mannelijk"] if k["soort"] == "vrouwelijk" else k["enkelvoud"]


class Markeerders(FransKaartjes):
    id = "frans.lidwoorden.markeerders"
    naam = "De -e en de -s"
    omschrijving = "de markeerders van het vrouwelijk en het meervoud aanduiden in een zin"
    lijst_pad = "frans/markeerders.json"
    prefix = "mk"
    denkfouten = DENKFOUTEN
    DENKFOUT_TEKST = TEKST
    alleen_zin = True        # het werk is de zin zelf (terminal/spellingstappen.py)
    na_kop = "Zo is het juist:"
    TIPS = {
        "vrouwelijk": ["Zoek eerst alle woorden die op een -e eindigen.",
                       "Haal de -e weg. Blijft er een goed mannelijk woord over (grande → grand)? Dan is het een markeerder."],
        "meervoud": ["Zoek eerst alle woorden die op een -s eindigen.",
                     "Staat die -s er omdat er meer dan één is? Dan is het een markeerder. Kijk ook naar les, des en mes."],
    }
    KOP = {"vrouwelijk": "DE -E VAN HET VROUWELIJK", "meervoud": "DE -S VAN HET MEERVOUD"}
    SPIEKBRIEF = [
        ("Frans: de markeerders", "accent"), ("", ""),
        ("DE -E VAN HET VROUWELIJK", "accent"),
        ("  un → une, petit → petite, cousin → cousine", ""),
        ("  Zonder de -e blijft er een mannelijk woord over.", ""),
        ("  Geen markeerder: une table, le père, rouge", "dim"),
        ("  (die -e hoort bij het woord), il mange (werkwoord)", "dim"),
        ("", ""),
        ("DE -S VAN HET MEERVOUD", "accent"),
        ("  le chat → les chats, petit → petits", ""),
        ("  De -s staat er omdat er meer dan één is.", ""),
        ("  Geen markeerder: dans, sous, gris, la souris", "dim"),
        ("  (die -s hoort bij het woord), tu manges (werkwoord)", "dim"),
    ]

    def tekst(self, k):
        return k["zin"]

    def frans(self, k, v, taal):
        return {}     # de zin is al Frans; de opdracht en de hulp hebben een Franse vorm

    def vraag(self, k, rng):
        d = {"onderwerp": f"{self.prefix}/{k['id']}", "id": k["id"], "soort": k["soort"], "vorm": "aanduiden"}
        zin = Zin([Woord(t, LT if lt else None) for t, lt in SP.stukken(k["zin"])], [])
        v = Vraag(self.id, f"{self.id}:{d['onderwerp']}", zin.tekst, self._posities(k, k["juist"]), "", d,
                  invoer="spellingstappen", model=zin, verwacht_tekst=", ".join(k["juist"]))
        return T.zet_talen(v, {})

    @staticmethod
    def _posities(k, woorden):
        return SP.hl_antwoord(i for i, (t, lt) in enumerate(SP.stukken(k["zin"])) if not lt and t in woorden)

    def stappen(self, v, direct=False):
        soort = v.data["soort"]
        nl, fr = OPDRACHT[soort]
        return [Stap("markeerders", "woorden", nl, juist=v.antwoord, tips=tuple(self.TIPS[soort]), kop=self.KOP[soort],
                     vraag_fr=fr)]

    def diagnose_stap(self, v, stap, antwoord):
        return self.diagnose(v, antwoord)

    def juiste_zin(self, v):
        """[(woord, is het een markeerder?)] van de hele zin."""
        k = self.k(v)
        return [(t, not lt and t in k["juist"]) for t, lt in SP.stukken(k["zin"])]

    @staticmethod
    def gemerkt(tekst):
        return tekst

    def gegeven_tekst(self, v, getypt):
        """De aangeduide woorden (zo staan ze in het rapport)."""
        return ", ".join(v.model.woorden[i].tekst for i in sorted(SP.hl_posities(getypt)) if i < len(v.model.woorden))

    # ---- nakijken: de posities van de woorden ("0 1 4"), of de woorden zelf (het rapport) ------------------------
    def lees_vraag(self, v, tekst):
        t = (tekst or "").strip()
        if t and not all(c.isdigit() or c.isspace() for c in t):
            return self._posities(self.k(v), t.replace(",", " ").split()) or None
        return t or None

    def nakijken(self, v, getal):
        return bool(getal) and SP.hl_posities(getal) == SP.hl_posities(v.antwoord)

    def diagnose(self, v, getal):
        if self.nakijken(v, getal):
            return None
        k, toks = self.k(v), SP.stukken(v.tekst)
        te_veel = [toks[p][0] for p in sorted(SP.hl_posities(getal) - SP.hl_posities(v.antwoord)) if p < len(toks)]
        if not te_veel:
            code = "fr_mark_vergeten"
        elif any(t not in k["valkuil"] for t in te_veel):
            code = "fr_mark_letter"
        else:
            code = "fr_mark_ww" if any(k["valkuil"][t] == "ww" for t in te_veel) else "fr_mark_eigen"
        return code, TEKST[code]

    def uitleg_auto(self, k):
        letter, wat, fr = ("-e", "vrouwelijk", "féminin") if k["soort"] == "vrouwelijk" else ("-s", "meervoud", "pluriel")
        paren = ", ".join(f"{w} ({z})" for w, z in zonder(k).items())
        uit = [T.tweetalig(f"De {letter} van het {wat}: {paren}.", f"Le {letter} du {fr}: {paren}.")]
        for reden, nl, fr in (("woord", "die {} hoort bij het woord zelf", "ce {} fait partie du mot"),
                              ("ww", "de uitgang van het werkwoord", "la terminaison du verbe")):
            ws = ", ".join(w for w, r in k["valkuil"].items() if r == reden)
            if ws:
                uit.append(T.tweetalig(f"Geen markeerder: {ws} ({nl.format(letter)}).",
                                       f"Pas un marqueur: {ws} ({fr.format(letter)})."))
        return [*uit, f"{k['zin']} = {k['zin_nl']}"]


MARKEERDERS = Markeerders()
