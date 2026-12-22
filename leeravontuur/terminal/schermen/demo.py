"""Demogegevens laden of weghalen (kern/demo.py): alleen bij het starten met `--demo`."""

from ...kern import demo as DM
from .. import curriculum as CU
from ..scherm import ENTER, ESC

KR = ["Leeravontuur", "Demo"]


def vraag(app):
    """Start met --demo: demogegevens laden (een demokind of een democlas), weghalen, of overslaan."""
    er = DM.geladen(app.opslag)
    keuzes = [("Een demokind", "Mila, 5de leerjaar, ± 3 weken geoefend (voor een ouder)"),
              ("Een democlas", "5 kinderen, ± 3 weken geoefend (voor een school)")]
    if er:
        keuzes.append(("Demo weghalen", f"de {len(er)} demokinderen en al hun antwoorden"))
    keuzes.append(("Overslaan", "gewoon starten"))
    k = app.s.menu(KR, "Demogegevens laden?", keuzes,
                   info=["De demokinderen heten \"(demo)\" en zijn met één keuze weer weg."])
    if k is None or k == len(keuzes) - 1:
        return
    if er and k == 2:
        n = DM.weg(app.opslag)
        melding = [(f"✔ {n} demokind" + ("eren" if n != 1 else "") + " weggehaald.", "goed")]
    else:
        themas = [(d.id, d.label, list(ids)) for _, d, ids in CU.gemengd_themas()]
        app.s.nieuw(KR, [])  # een democlas duurt even: zeg het, zodat niemand het venster sluit
        app.s.put(3, 4, "De demogegevens worden gemaakt. Even geduld …", "info")
        app.s.win.refresh()
        nieuw = DM.laad(app.opslag, themas, klas=(k == 1))
        melding = [(f"✔ Geladen: {', '.join(x.naam for x in nieuw)}." if nieuw else "De demokinderen zijn er al.",
                    "goed"),
                   ("Kies een demokind bij Wie ben jij?, of bekijk de rapporten bij Ouder/leraar.", "")]
    app.s.lezer(KR, melding, [("Enter", "verder", ("ok",))], {x: None for x in (*ENTER, ESC, ("ok",))},
                scroll_uitleg="")
