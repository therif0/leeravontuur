"""Het raster waarop een tekening staat, en wat elk recept moet kunnen. Zie __init__.py."""

from contextlib import contextmanager

B, H = 66, 14
KLEUREN = ("geel", "oranje", "wit", "grijs", "donker", "blauw", "groen", "melk", "puur", "zwart")
LEEG = ("░", "donker")


class Raster:
    """`vakjes[y][x]` = (teken, kleur, achtergrond). `waar[y][x]` = de delen waar dat vakje bij hoort ("b" = de basis): ze lichten op."""

    def __init__(self):
        self.vakjes = [[(" ", None, None)] * B for _ in range(H)]
        self.waar = [[()] * B for _ in range(H)]
        self._nu = ()

    @contextmanager
    def deel(self, namen):
        """Alles wat hierin getekend wordt, hoort bij deze delen (namen met een spatie ertussen)."""
        oud, self._nu = self._nu, (*self._nu, *namen.split())
        yield
        self._nu = oud

    def cellen(self, namen):
        """{(y, x)} van de vakjes die bij een van deze delen horen."""
        zoek = set(namen.split())
        return {(y, x) for y, rij in enumerate(self.waar) for x, delen in enumerate(rij)
                if self.vakjes[y][x][0] != " " and not zoek.isdisjoint(delen)}

    def zet(self, x, y, tekst, kleur="wit", achter=None):
        for i, teken in enumerate(str(tekst)):
            if 0 <= y < H and 0 <= x + i < B:
                self.vakjes[y][x + i] = teken, kleur, achter
                self.waar[y][x + i] = self._nu

    def midden(self, x, breed, y, tekst, kleur="wit"):
        self.zet(x + (breed - len(str(tekst))) // 2, y, tekst, kleur)

    def haak(self, x, breed, y, tekst, kleur="wit"):
        """├── 91 ──┤: hoe lang dat stuk is."""
        if breed < 2:
            self.zet(x, y, "│", "grijs")
            return
        self.zet(x, y, "├" + "─" * (breed - 2) + "┤", "grijs")
        self.midden(x, breed, y, f" {tekst} " if breed >= len(str(tekst)) + 4 else tekst, kleur)

    def vak(self, x, y, breed, hoog, teken, kleur):
        for j in range(hoog):
            self.zet(x, y + j, teken * breed, kleur)

    def doek(self, x, y, breed, hoog):
        """Hieronder zit wat het kind zoekt. Even groot bij elk antwoord: er valt niets af te lezen of te tellen."""
        self.vak(x, y, breed, hoog, *LEEG)
        self.zet(x + breed // 2 - 1, y + hoog // 2, " ? ")

    def pixels(self, px, stof, delen=None):
        """Een laag van 66 × 28 vierkante pixels ({(x, y): soort}): twee per vakje, met ▀ en ▄. delen = {soort: namen}."""
        for y in range(H):
            for x in range(B):
                boven, onder = px.get((x, 2 * y)), px.get((x, 2 * y + 1))
                if not (boven or onder):
                    continue
                with self.deel(" ".join((delen or {}).get(s, "") for s in (boven, onder))):
                    if boven and boven == onder:
                        self.zet(x, y, *stof[boven])
                    elif boven:
                        self.zet(x, y, "▀", stof[boven][1], stof[onder][1] if onder else None)
                    else:
                        self.zet(x, y, "▄", stof[onder][1])

    def tekst(self):
        return "\n".join("".join(v[0] for v in rij).rstrip() for rij in self.vakjes)


class Tekening:
    """`stap` = het nummer van de regel (0 = de vraag). Een regel kan uit meer beelden bestaan, die na elkaar komen."""
    film = {}             # stap: het aantal beelden, als het er meer dan 1 is
    gaten = {}            # stap: het hoeveelste getal van die regel de tekening verbergt (en het kind dus zoekt); anders het laatste
    speel = -1            # stap: de tekening die bij Speel meeverandert (-1 = de laatste)
    denkfouten = {}       # stap: het getal van de bekende denkfout in die regel

    def beelden(self, stap):
        return self.film.get(stap, 1)

    def raster(self, stap, beeld=None, zoek=False):
        """De tekening bij deze regel (beeld None = het laatste). zoek = het kind zoekt het getal nog: het is er niet uit af te lezen."""
        g, n = Raster(), self.beelden(stap)
        self.teken(g, stap, 9 if n == 1 else n - 1 if beeld is None else beeld, zoek)
        return g

    def fout_raster(self, stap):
        """De tekening bij de denkfout in deze regel."""
        g = Raster()
        self.teken_fout(g, stap)
        return g

    def uitleg(self, stap):
        raise NotImplementedError

    def hint(self, stap):
        """Wat er bij Probeer staat vóór het getal er is, of niets: dan de gewone uitleg van de regel."""
        return ""

    def delen(self, stap):
        """[(tekst in de regel, deel van de tekening)] in de volgorde van de regel: ze lichten samen op. None = het getal in het gat."""
        return []

    def is_denkfout(self, stap, waarde):
        return stap in self.denkfouten and self.denkfouten[stap] == waarde
