"""Ed25519-handtekeningen (RFC 8032), in zuiver Python: alleen de standaardbibliotheek.

Het programma gebruikt alleen `controleer` (met de publieke sleutel van Solve It Now in kern/licentie.py). `onderteken`
en `publieke_sleutel` zijn er voor tools/licentie_maken.py, dat op de computer van de ontwikkelaar licenties maakt met de
geheime sleutel. Niet snel (een paar honderdsten van een seconde), maar een licentie wordt maar af en toe nagekeken.
De code volgt de referentie in RFC 8032, hoofdstuk 6.
"""

import hashlib

P = 2 ** 255 - 19
L = 2 ** 252 + 27742317777372353535851937790883648493  # de orde van het basispunt


def _sha512(*delen):
    return hashlib.sha512(b"".join(delen)).digest()


def _sha512_mod_l(*delen):
    return int.from_bytes(_sha512(*delen), "little") % L


def _inv(x):
    return pow(x, P - 2, P)


D = -121665 * _inv(121666) % P
_SQRT_M1 = pow(2, (P - 1) // 4, P)


# Punten in uitgebreide coördinaten (X, Y, Z, T) met x = X/Z, y = Y/Z, x*y = T/Z.
def _plus(a, b):
    A = (a[1] - a[0]) * (b[1] - b[0]) % P
    B = (a[1] + a[0]) * (b[1] + b[0]) % P
    C = 2 * a[3] * b[3] * D % P
    Dd = 2 * a[2] * b[2] % P
    E, F, G, H = B - A, Dd - C, Dd + C, B + A
    return (E * F % P, G * H % P, F * G % P, E * H % P)


def _maal(s, punt):
    uit = (0, 1, 1, 0)  # het neutrale element
    while s > 0:
        if s & 1:
            uit = _plus(uit, punt)
        punt = _plus(punt, punt)
        s >>= 1
    return uit


def _gelijk(a, b):
    return (a[0] * b[2] - b[0] * a[2]) % P == 0 and (a[1] * b[2] - b[1] * a[2]) % P == 0


def _x_bij(y, teken):
    if y >= P:
        return None
    x2 = (y * y - 1) * _inv(D * y * y + 1)
    if x2 == 0:
        return None if teken else 0
    x = pow(x2, (P + 3) // 8, P)
    if (x * x - x2) % P != 0:
        x = x * _SQRT_M1 % P
    if (x * x - x2) % P != 0:
        return None
    if (x & 1) != teken:
        x = P - x
    return x


_GY = 4 * _inv(5) % P
_GX = _x_bij(_GY, 0)
G = (_GX, _GY, 1, _GX * _GY % P)


def _comprimeer(punt):
    zinv = _inv(punt[2])
    x, y = punt[0] * zinv % P, punt[1] * zinv % P
    return int.to_bytes(y | ((x & 1) << 255), 32, "little")


def _decomprimeer(s):
    if len(s) != 32:
        return None
    y = int.from_bytes(s, "little")
    teken = y >> 255
    y &= (1 << 255) - 1
    x = _x_bij(y, teken)
    if x is None:
        return None
    return (x, y, 1, x * y % P)


def _geheim_uit(geheim):
    h = _sha512(geheim)
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= 1 << 254
    return a, h[32:]


def publieke_sleutel(geheim):
    """De publieke sleutel (32 bytes) bij een geheime sleutel (32 bytes)."""
    if len(geheim) != 32:
        raise ValueError("een geheime sleutel heeft 32 bytes")
    a, _ = _geheim_uit(geheim)
    return _comprimeer(_maal(a, G))


def onderteken(geheim, bericht):
    """De handtekening (64 bytes) van een bericht. Alleen voor tools/licentie_maken.py."""
    a, prefix = _geheim_uit(geheim)
    A = _comprimeer(_maal(a, G))
    r = _sha512_mod_l(prefix, bericht)
    R = _comprimeer(_maal(r, G))
    h = _sha512_mod_l(R, A, bericht)
    s = (r + h * a) % L
    return R + int.to_bytes(s, 32, "little")


def controleer(publiek, bericht, handtekening):
    """Is de handtekening van dit bericht gemaakt met de geheime sleutel bij deze publieke sleutel? Nooit een fout:
    alles wat niet klopt (ook rommel), geeft False."""
    try:
        if len(publiek) != 32 or len(handtekening) != 64:
            return False
        A = _decomprimeer(publiek)
        R = _decomprimeer(handtekening[:32])
        if A is None or R is None:
            return False
        s = int.from_bytes(handtekening[32:], "little")
        if s >= L:
            return False
        h = _sha512_mod_l(handtekening[:32], publiek, bericht)
        return _gelijk(_maal(s, G), _plus(R, _maal(h, A)))
    except (TypeError, ValueError):
        return False
