"""Kijk, Probeer en vervagen bij Werkwoordspelling (werk/leerstof.md, vorm B). De regels van een voorbeeld zijn de stappen van het
denkschema (werkwoorden.stappen): bij Kijk staat elk antwoord er met de reden, bij Probeer kiest of typt het kind het zelf."""

from ..les import Keuzeregel, Regel, Woordregel

# het geheugensteuntje naast een vraag, per onderwerp (het verklapt niets)
STEUN = {
    "tt": "Wie doet het: ik, jij, hij of meer dan één? Wat schrijf je dan achter de stam?",
    "vt": "Welke letter staat er vóór -en? Zit die in 't kofschip? En is het één, of meer dan één?",
    "vd": "Welke letter staat er vóór -en: een t of een d op het einde? En komt er ge- vooraan?",
    "naar_vt": "Welk woord verandert als je ‘gisteren’ zegt? Blijft de klank dezelfde, of verandert ze?",
}
# {soort: (de naam in het menu, een voorbeeld)}
LESSEN = {
    "tt": {"stam": ("ik: de stam", "ik werk"), "stam_t": ("jij, hij, zij: de stam + t", "hij werkt"),
           "jij_achter": ("jij achter het werkwoord", "werk jij?"), "heel": ("Meer dan één", "we werken"),
           "homofoon": ("Verhuist of verhuisd?", "opa is verhuisd")},
    "vt": {"te": ("Met -te of -ten", "werkte"), "de": ("Met -de of -den", "speelde")},
    "vd": {"t": ("Met een t", "gewerkt"), "d": ("Met een d", "gespeeld"), "zonder_ge": ("Zonder ge-", "verteld")},
    "naar_vt": {"te": ("Zwak: -te of -ten", "werkte"), "de": ("Zwak: -de of -den", "speelde"), "sterk": ("Sterk: de klank verandert", "liep")},
}
TT_SOORT = {"ik": "stam", "jij": "stam_t", "hij": "stam_t", "jij_inv": "jij_achter", "mv": "heel"}

VOOR = {"wie": "wie: ", "getal": "hoeveel: ", "regel": "je schrijft: ", "soort": "", "pv": "persoonsvorm: "}
KOMT_ER_GE = "Komt er ge- vooraan?"
GE = ("ja, met ge-", "nee, er staat al een stukje vooraan")
WAAROM_GE = ("Dit werkwoord heeft geen stukje vooraan zoals be- of ver-.", "Na be-, ver-, ont-, her- of ge- komt er geen ge- bij.")

_STAM = [("DE STAM", "accent"), ("  De stam is de ik-vorm. Hoor je een lange klank? Schrijf twee klinkers.", ""),
         ("  Op het einde nooit twee dezelfde medeklinkers, en nooit een v of z.", ""), ("", "")]
_KOFSCHIP = [("'T KOFSCHIP", "accent"), ("  Staat de letter vóór -en in 't kofschip (t, k, f, s, ch, p)?", "")]
_TE_DE = [("  Ja: de stam + te. Nee: de stam + de.", ""), ("", "")]
_GETAL = [("EEN OF MEER", "accent"), ("  Eén: -te of -de. Meer dan één: -ten of -den.", "")]
# het blad zonder voorbeelden: de tweede stap van het vervagen. Dezelfde kopjes als het volle blad (het licht zoekt ze).
KORT = {
    "tt": [
        ("Tegenwoordige tijd: zo schrijf je het werkwoord", "accent"), ("", ""), *_STAM,
        ("WIE DOET HET?", "accent"),
        ("  ik: de stam", ""), ("  jij, hij, zij, het, 1 naam: de stam + t", ""),
        ("  jij achter het werkwoord: de stam", ""), ("  meer dan één: het hele werkwoord", ""), ("", ""),
        ("VERHUIST OF VERHUISD?", "accent"),
        ("  Na het onderwerp: de stam + t. Na heeft of is: het voltooid deelwoord.", ""),
    ],
    "vt": [("Verleden tijd van zwakke werkwoorden: 't kofschip", "accent"), ("", ""), *_STAM, *_KOFSCHIP, *_TE_DE, *_GETAL],
    "vd": [
        ("Voltooid deelwoord", "accent"), ("", ""), *_STAM, *_KOFSCHIP, ("  Ja: ge + de stam + t. Nee: ge + de stam + d.", ""), ("", ""),
        ("ZONDER GE-", "accent"), ("  Na be-, ver-, ont-, her- of ge- komt er geen ge- bij.", ""), ("", ""),
        ("ZO LEER JE ZE", "accent"), ("  Een sterk werkwoord volgt de regel niet: zeg het rijtje hardop.", ""),
    ],
    "naar_vt": [
        ("Van de tegenwoordige naar de verleden tijd", "accent"), ("", ""),
        ("ZOEK DE PERSOONSVORM", "accent"), ("  Dat is het werkwoord dat verandert als je de tijd verandert.", ""), ("", ""),
        ("ZWAK OF STERK?", "accent"), ("  Zwak: de klank blijft. Sterk: de klank verandert.", ""), ("", ""), *_KOFSCHIP, *_TE_DE, *_GETAL,
    ],
}


def uit_stap(st, vol, letter=""):
    """Eén stap van het denkschema als regel van een voorbeeld. vol = de zin met de juiste vorm erin."""
    hint = st.sub or st.vraag
    if st.naam == "vorm":
        return woord("", st.juist[0], vol, "Schrijf nu de juiste vorm.", st.juist[1:])
    if st.soort == "typ":
        return woord(f"{st.voor} ".lstrip(), st.juist[0], st.uitleg, hint, st.juist[1:])
    return keuze(f"de {letter} in 't kofschip? " if st.naam == "kofschip" else VOOR[st.naam], st.opties, st.juist, st.uitleg, hint)


def keuze(voor, opties, juist, uitleg, hint):
    tekst = voor + opties[juist]
    return Keuzeregel(tekst, uitleg, (len(voor), len(tekst)), hint, tuple(opties))


def woord(voor, juist, uitleg, hint, ook=()):
    return Woordregel(voor + juist, uitleg, (len(voor), len(voor) + len(juist)), hint, tuple(ook))


def regels(zin, stappen, kofschip, letter, let_op):
    """De regels van het voorbeeld. kofschip = die stap bij een zwak werkwoord dat naar de verleden tijd gaat: die vraagt het
    denkschema daar niet, maar het kind heeft ze nodig. Bij een zwak voltooid deelwoord komt ook de vraag naar ge- erbij.
    let_op = [een zin] over een stam op t of d."""
    uit, slot = [Regel(zin.tekst)], " ".join([*let_op, zin.vol()])
    for st in stappen:
        if st.naam == "vorm" and kofschip:
            uit.append(uit_stap(kofschip, zin.vol(), letter))
        if st.naam == "vorm" and zin.vorm == "vd":
            nr = 0 if zin.ww["ge"] else 1
            uit.append(keuze("", GE, nr, WAAROM_GE[nr], KOMT_ER_GE))
        if st.naam == "pv":
            uit.append(woord(VOOR["pv"], zin.bron_vorm.lower(), st.uitleg, st.vraag))
        else:
            uit.append(uit_stap(st, slot, letter))
    return uit
