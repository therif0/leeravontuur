"""De laars van Zevenmijl: hier staat de tekening, en nergens anders. Het titelscherm, het papier, het klokvenster en de iconen
(tools/icoon.py) worden eruit gemaakt. Een andere tekening = alleen hier, en dan tools/icoon.py opnieuw."""

import re

GEEL, BRUIN, ACHTER = "#ffd700", "#d78700", "#1e1e1e"
KLEUR = {"#": GEEL, "+": BRUIN}

LAARS = """
++++++++.......
++++++++.......
.######........
.######........
.######........
.######........
.######........
.######........
.#######.......
.#########.....
.############..
.##############
.##############
.##############
.++++++++++++++
.++++...+++++++""".split()
# In één kleur een eigen tekening: 2 lege rijen scheiden de boord en de zool. Van elke + een # maken kan niet, dan vallen ze samen.
LAARS_EEN = """
########.......
########.......
...............
.######........
.######........
.######........
.######........
.######........
.#######.......
.#########.....
.############..
.##############
.##############
...............
.##############
.####...#######""".split()
BREED, HOOG = len(LAARS[0]), len(LAARS)


def pad(rijen, teken):
    """De vakjes met dit teken als één svg-pad."""
    return "".join(f"M{m.start()} {y}h{len(m[0])}v1h-{len(m[0])}z" for y, rij in enumerate(rijen) for m in re.finditer(re.escape(teken) + "+", rij))


def svg():
    """De laars in één kleur, voor in een lopende tekst: zo hoog als de letters, in de kleur van de tekst."""
    return (f'<svg class="laars" viewBox="0 0 {BREED} {HOOG}" shape-rendering="crispEdges" aria-hidden="true">'
            f'<path d="{pad(LAARS_EEN, "#")}"/></svg>')


def icoon(maat):
    """De laars als icoon van maat × maat: rijen van kleuren, None = doorzichtig. Elk vakje is een heel aantal pixels, anders wordt ze wazig.
    Klein is het de laars alleen; vanaf 48 staat ze op een donker vlak met ronde hoeken."""
    vlak = maat >= 48
    k = maat * 3 // 4 // HOOG if vlak else maat // HOOG
    links, boven, rond = (maat - k * BREED) // 2, (maat - k * HOOG) // 2, maat * 3 // 20

    def kleur(x, y):
        c, r = (x - links) // k, (y - boven) // k
        if 0 <= c < BREED and 0 <= r < HOOG and LAARS[r][c] in KLEUR:
            return KLEUR[LAARS[r][c]]
        dx, dy = max(rond - x - 1, x - maat + rond, 0), max(rond - y - 1, y - maat + rond, 0)
        return ACHTER if vlak and dx * dx + dy * dy < rond * rond else None
    return [[kleur(x, y) for x in range(maat)] for y in range(maat)]
