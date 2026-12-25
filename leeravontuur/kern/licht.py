"""Welk stuk van de Leerstof licht op naast een vraag? (werk/leerstof.md, fase 5a)

- Het kopje kiest het stuk (`Onderwerp.kop_op_spiekbrief`); binnen dat stuk kan een vraag haar eigen regels kiezen (`Onderwerp.regels_bij`).
- Verklapt zo'n regel iets, dan licht hij pas later op (`Onderwerp.regels_vanaf`). Tot dan staat het hele stuk in het licht."""

from .bladeren import is_leeg, stuk_van

ALTIJD, NA_HULP, NAGEKEKEN = 0, 1, 2   # vanaf wanneer: meteen, na een tip of een eerste fout, na het nakijken


def nummers(o, v, brief, stand):
    """(kopje, {nummers van de regels in het licht}, zijn het eigen regels van deze vraag?) voor de vraag v. brief = [(tekst, rol)]; kopje = het nummer, of None (dan alles).
    stand = hoe ver het kind met deze vraag is (NA_HULP: het kreeg een tip of was al eens fout)."""
    kop = o.kop_op_spiekbrief(v)
    i_kop = next((i for i, (tekst, _) in enumerate(brief) if tekst == kop), None)
    if i_kop is None:
        return None, set(range(len(brief))), False
    begin, einde = stuk_van(brief, i_kop)
    eigen = _met_voorbeeld(brief, begin + 1, einde, o.regels_bij(v)) if stand >= o.regels_vanaf(v) else set()
    return i_kop, {i_kop} | eigen if eigen else set(range(begin, einde)), bool(eigen)


def _met_voorbeeld(brief, begin, einde, starten):
    """De regels die zo beginnen, elk met zijn voorbeelden eronder (de gedimde regels)."""
    uit, bezig = set(), False
    for i in range(begin, einde):
        tekst, rol = brief[i]
        if rol != "dim" or is_leeg(brief[i]):
            bezig = bool(starten) and tekst.strip().startswith(tuple(starten))
        if bezig:
            uit.add(i)
    return uit
