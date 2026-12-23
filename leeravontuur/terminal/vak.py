"""Een vak met een rand en een titel in de rand, zoals btop: de bouwsteen van de schermen 1.0 (werk/afgewerkt/schermen.md).

Alleen weergave: wat er in het vak staat, tekent het scherm zelf binnen de rand (`indeling.Rechthoek.binnen`).
- `teken`: de rand, de titel (links boven), een tekst rechts boven, een toets in de onderrand (klikbaar, dezelfde actie
  als de toets). Het vak waar het kind typt (`focus`), krijgt de rand in de rol `rand_focus`.
- `lijst`: regels met rollen in een vak, afgeknipt op de breedte.
- `blad_rand`, `blad_teken`, `blad_stap`: bladeren (kern/bladeren.py). Past niet alles, dan staat in de onderrand
  "◀ PgUp  pagina 2 van 3  PgDn ▶", met klikbare pijlen; overal dezelfde aanduiding en dezelfde toetsen.
In ASCII-modus worden de randtekens + - | (`terminal/tekens.py`).
"""

import curses


def label(s, y, x, tekst, rol="bold", rand="rand"):
    """┤ tekst ├ in een rand; geeft de breedte."""
    s.put(y, x, "┤ ", rand)
    s.put(y, x + 2, tekst, rol)
    s.put(y, x + 2 + len(tekst), " ├", rand)
    return len(tekst) + 4


def teken(s, y, x, h, w, titel="", rechts="", onder="", actie=None, focus=False, rand=None):
    """De rand van (y, x) tot (y + h - 1, x + w - 1). titel = links in de bovenrand, rechts = rechts in de bovenrand
    (valt weg als het niet past), onder = een toets rechts in de onderrand, klikbaar met actie (dezelfde als de toets)."""
    if h < 2 or w < 4:
        return
    rand = rand or ("rand_focus" if focus else "rand")
    s.put(y, x, "╭" + "─" * (w - 2) + "╮", rand)
    for r in range(y + 1, y + h - 1):
        s.put(r, x, "│", rand)
        s.put(r, x + w - 1, "│", rand)
    s.put(y + h - 1, x, "╰" + "─" * (w - 2) + "╯", rand)
    bezet = x + 2 + (label(s, y, x + 2, titel[:w - 8], rand=rand) if titel else 0)
    if rechts and bezet + len(rechts) + 6 <= x + w - 2:
        label(s, y, x + w - 6 - len(rechts), rechts, "dim", rand)
    if onder:
        ox = x + w - 6 - len(onder)
        label(s, y + h - 1, ox, onder, "knop", rand)
        if actie is not None:
            s.zones.voeg(y + h - 1, ox, 1, len(onder) + 4, actie)


def lijst(s, y, x, h, w, regels):
    """Regels (tekst, rol) in een vlak van h rijen en w kolommen."""
    for i, (tekst, rol) in enumerate(regels[:h]):
        s.put(y + i, x, tekst[:w], rol)


def melding_hint(s, y, x, mel, rol, hint, tussen=None):
    """De melding (in haar rol: fout, goed, accent) en daaronder de hint (dim), voor elk scherm hetzelfde.
    tussen = de rijen die de melding krijgt (standaard minstens één, ook zonder melding: de hint springt niet op en
    neer). Geeft de rij onder de hint."""
    tussen = max(1, len(mel)) if tussen is None else tussen
    for i, stuk in enumerate(mel):
        s.put(y + i, x, stuk, rol)
    for i, stuk in enumerate(hint):
        s.put(y + tussen + i, x, stuk, "dim")
    return y + tussen + len(hint)


def blad_tekst(nr, aantal, toetsen=True):
    """(links, midden, rechts) van de aanduiding "◀ PgUp  pagina 2 van 3  PgDn ▶"; op de eerste pagina geen ◀, op de
    laatste geen ▶ (de plaats blijft vrij, zodat er niets verspringt). toetsen = False: alleen de pijlen, voor een
    tweede vak op hetzelfde scherm (PgUp en PgDn bladeren maar in één vak)."""
    links, rechts = ("◀ PgUp", "PgDn ▶") if toetsen else ("◀", "▶")
    return (links if nr else " " * len(links), f"pagina {nr + 1} van {aantal}",
            rechts if nr < aantal - 1 else " " * len(rechts))


def blad_teken(s, y, x, naam, nr, aantal, toetsen=True):
    """De aanduiding vanaf (y, x), overal dezelfde: ◀ en ▶ zijn klikbaar (("blad", naam, -1 of 1))."""
    links, midden, rechts = blad_tekst(nr, aantal, toetsen)
    s.put(y, x + len(links) + 1, midden, "bold")
    rx = x + len(links) + len(midden) + 2
    if nr:
        s.put(y, x, links, "knop")
        s.zones.voeg(y, x, 1, len(links), ("blad", naam, -1))
    if nr < aantal - 1:
        s.put(y, rx, rechts, "knop")
        s.zones.voeg(y, rx, 1, len(rechts), ("blad", naam, 1))


def blad_rand(s, r, naam, nr, aantal, toetsen=True):
    """De aanduiding rechts in de onderrand van het vak r."""
    links, midden, rechts = blad_tekst(nr, aantal, toetsen)
    x = r.x + r.w - 6 - len(links + midden + rechts)   # hier begint ◀, ook als hij er niet staat
    van = 0 if nr else len(links) + 1                  # zonder pijl loopt de rand gewoon door
    tot = len(links + midden) + (len(rechts) + 2 if nr < aantal - 1 else 1)
    label(s, r.onder - 1, x + van - 2, " " * (tot - van), "")
    blad_teken(s, r.onder - 1, x, naam, nr, aantal, toetsen)


def blad_stap(k):
    """Hoeveel pagina's verder: PgDn of het wieltje omlaag = 1, PgUp of omhoog = -1; een andere toets: None."""
    if k in (curses.KEY_NPAGE, ("scroll", 1)):
        return 1
    if k in (curses.KEY_PPAGE, ("scroll", -1)):
        return -1
    return None
