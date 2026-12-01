"""Build SH(2tw, SP2) from the Golay-tiled Cooper-Wallis design of length t = 4h + 1.

usage: build_sp2_golay.py h q out.sp2

  h    a binary Golay number; (c, d) a Golay pair of length h, a = interleave(c, d),
       b = reverse(interleave(c, -d)), t = 4h + 1, T = (1, 0..), (0, a, 0..), (0.., b), 0.
  q    a prime power q = 1 (mod 4): Turyn's Williamson matrices S, S, I+R, -I+R of order w = (q+1)/2;
       or q = 1: the trivial quadruple W1 = W2 = W3 = W4 = [1] of order w = 1.
  out  output file: N = 2tw lines of N digits 0..7 (the SP2 encoding of the order-4792 release).

Substitution: x1 -> X = I+R, x2 = x3 -> S, x4 -> Z = -I+R.  Pairing, the same on rows and columns:
(0, x) <-> (3, x) and (1, x) <-> (2, x+1).  Every two-by-two cell T of the paired Hadamard matrix
F = sum_i E_i (x) W_i must have entry product -1; P = T H2 / 2 is then a signed permutation matrix, written
as the digit 4*swap + [top < 0] + 2*[bottom < 0].

Checks made here: T-matrix identities, every OD identity of the design, the Williamson relations
(sign matrices, pairwise amicable, summed Gram 4w I, two equal members), and the product of every cell.
The SH Gram itself is checked by the separate program verify_big.cpp.
"""
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cw_design import cw_design, golay_tiled_T, golay_tiled_pairing  # noqa: E402
from turyn_williamson import williamson_matrices  # noqa: E402

t0 = time.process_time()
if len(sys.argv) != 4:
    sys.exit(__doc__)
h, q, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]

t, T, a, b = golay_tiled_T(h)
E, F = cw_design(T)                       # asserts the OD identities
if q == 1:
    S = S2 = X = Z = np.ones((1, 1), dtype=np.int64)
else:
    S, S2, X, Z = williamson_matrices(q)
assert np.array_equal(S, S2)
W = [X, S, S2, Z]                          # x1, x2, x3, x4
w = S.shape[0]
assert all(set(np.unique(u)) <= {-1, 1} for u in W)
assert all(np.array_equal(u @ v.T, v @ u.T) for u in W for v in W)
assert np.array_equal(sum(u @ u.T for u in W), 4 * w * np.eye(w, dtype=int))
print(f"h={h} t={t} q={q} w={w}: design OD(4t) and Williamson-type quadruple checked", flush=True)

pairs = golay_tiled_pairing(t, 1)
half = 2 * t
N = half * w
Fi = np.array(F, dtype=np.int64)
Wst = np.stack([np.zeros((w, w), dtype=np.int8)] + [u.astype(np.int8) for u in W])  # index by |F|
rows = np.array(pairs)                     # (half, 2)
digits = np.empty((N, N), dtype=np.uint8)
reflections = 0
for p in range(half):
    # coefficients of row pair p against all column pairs: (2, half, 2)
    coef = Fi[np.ix_(rows[p], rows.reshape(-1))].reshape(2, half, 2)
    sg = np.sign(coef).astype(np.int8)
    vi = np.abs(coef)
    Tb = sg[:, :, :, None, None] * Wst[vi]                         # (2, half, 2, w, w)
    prod = Tb[0, :, 0] * Tb[0, :, 1] * Tb[1, :, 0] * Tb[1, :, 1]   # (half, w, w)
    assert (prod == -1).all(), f"cell with product +1 at row pair {p}"
    P00 = (Tb[0, :, 0] + Tb[0, :, 1]) // 2
    P01 = (Tb[0, :, 0] - Tb[0, :, 1]) // 2
    P10 = (Tb[1, :, 0] + Tb[1, :, 1]) // 2
    P11 = (Tb[1, :, 0] - Tb[1, :, 1]) // 2
    swap = (P00 == 0).astype(np.uint8)
    top = np.where(swap == 1, P01, P00)
    bottom = np.where(swap == 1, P10, P11)
    assert (np.abs(top) == 1).all() and (np.abs(bottom) == 1).all()
    assert (np.where(swap == 1, P00, P01) == 0).all() and (np.where(swap == 1, P11, P10) == 0).all()
    reflections += int(((P00 * P11 - P01 * P10) < 0).sum())
    dg = 4 * swap + (top < 0) + 2 * (bottom < 0)                   # (half, w, w) indexed [q, a, b]
    digits[p * w:(p + 1) * w, :] = dg.transpose(1, 0, 2).reshape(w, N)
with open(out, "wb") as f:
    for r in range(N):
        f.write((digits[r] + ord("0")).astype(np.uint8).tobytes() + b"\n")
print(f"SH({N}, SP2) written to {out}: all {N*N} cells have product -1; {reflections} reflection cells; "
      f"cpu {time.process_time()-t0:.1f}s", flush=True)
