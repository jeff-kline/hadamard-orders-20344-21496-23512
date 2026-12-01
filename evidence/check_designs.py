"""Exact formal checks of the paired Cooper-Wallis designs (no Williamson matrices substituted).

usage: check_designs.py golay H [H ...]   Golay-tiled design of length t = 4H + 1, identification x2 = x3,
                                          pairing (0,x) <-> (3,x), (1,x) <-> (2,x+1) on rows and columns
       check_designs.py t7                the length-7 design T = (++-00+0, 000+000, 0000+00, 000000+),
                                          identification x1 = x2, the explicit pairing below
       check_designs.py controls          negative controls (each must be rejected)

For each design: the T-matrix identities, every OD identity of OD(4t; t, t, t, t), and every one of the
(2t)^2 two-by-two cells of the paired design: each identified class of variables occurs an even number of
times and the four signs multiply to -1.  Every line of output that reports success starts with PASS.
"""
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cw_design import (PATTERNS, check_tiling, cw_design, golay, golay_tiled_T,  # noqa: E402
                       golay_tiled_pairing, is_T, w2seq)

T7 = ['++-00+0', '000+000', '0000+00', '000000+']
T7_ROWS = [(0, 10), (1, 9), (2, 8), (3, 7), (4, 13), (5, 12), (6, 11), (14, 22), (15, 21), (16, 27),
           (17, 26), (18, 25), (24, 19), (20, 23)]
T7_COLS = [(0, 11), (1, 10), (2, 9), (3, 8), (4, 7), (5, 13), (6, 12), (14, 23), (15, 22), (16, 21),
           (17, 27), (18, 26), (19, 25), (20, 24)]


def rejects(F, classes, rows, cols):
    try:
        check_tiling(F, classes, rows, cols)
    except AssertionError:
        return True
    return False


def golay_case(h):
    t, T, a, b = golay_tiled_T(h)
    g = 2 * h
    # the interleaved pair alternates: a_j b_{g-1-j} = -a_{j+1} b_{g-2-j}
    assert all(a[j] * b[g - 1 - j] == -a[j + 1] * b[g - 2 - j] for j in range(g - 1)), "alternation"
    E, F = cw_design(T)
    p = golay_tiled_pairing(t, 1)
    cells = check_tiling(F, PATTERNS["23"], p, p)
    print("PASS golay h=%d t=%d order 4t=%d: OD(4t;t,t,t,t) identities; %d cells with x2=x3 have even "
          "classes and sign product -1" % (h, t, 4 * t, cells), flush=True)


def t7_case():
    T = w2seq(T7)
    assert is_T(T), "not T-matrices"
    E, F = cw_design(T)
    cells = check_tiling(F, PATTERNS["12"], T7_ROWS, T7_COLS)
    print("PASS t7 T=%s: OD(28;7,7,7,7) identities; %d cells with x1=x2 have even classes and sign "
          "product -1" % (",".join(T7), cells), flush=True)


def controls():
    # 1. The Golay-tiled pairing needs the identification: with four independent variables it fails.
    for h in (1, 10):
        t, T, _, _ = golay_tiled_T(h)
        F = cw_design(T)[1]
        p = golay_tiled_pairing(t, 1)
        assert rejects(F, PATTERNS["none"], p, p), "control 1"
        print("PASS control: golay h=%d pairing rejected without x2=x3" % h, flush=True)
    # 2. The plain length-10 Golay pair (no interleaving, so no alternation) is not tiled by any shift.
    a, b = golay(10)
    t = 21
    T = [[1] + [0] * 20, [0] + a + [0] * 10, [0] * 11 + b, [0] * t]
    assert is_T(T)
    F = cw_design(T)[1]
    for sr in (1, -1):
        for sc in (1, -1):
            assert rejects(F, PATTERNS["23"], golay_tiled_pairing(t, sr), golay_tiled_pairing(t, sc)), "control 2"
    print("PASS control: plain Golay(10) design, t=21, rejected for all four shifts", flush=True)
    # 3. The length-7 pairing needs x1 = x2; and swapping two column partners breaks it.
    F = cw_design(w2seq(T7))[1]
    assert rejects(F, PATTERNS["none"], T7_ROWS, T7_COLS), "control 3a"
    bad = [(0, 10), (1, 11)] + T7_COLS[2:]
    assert rejects(F, PATTERNS["12"], T7_ROWS, bad), "control 3b"
    print("PASS control: t7 pairing rejected without x1=x2 and with two column partners swapped", flush=True)


def main():
    t0 = time.process_time()
    if len(sys.argv) >= 3 and sys.argv[1] == "golay":
        for h in sys.argv[2:]:
            golay_case(int(h))
    elif sys.argv[1:] == ["t7"]:
        t7_case()
    elif sys.argv[1:] == ["controls"]:
        controls()
    else:
        sys.exit(__doc__)
    print("cpu %.1fs" % (time.process_time() - t0))


main()
