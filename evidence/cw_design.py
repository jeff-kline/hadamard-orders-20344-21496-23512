"""Cooper-Wallis orthogonal designs from circulant T-matrices, binary Golay pairs, and the exact check that
a row and column pairing tiles a design by Hadamard two-by-two cells.  Pure Python and numpy (int64).

A design here is the formal matrix F = 1 E_1 + 2 E_2 + 3 E_3 + 4 E_4 of order 4t: entry +-v stands for
+-x_v.  cw_design() asserts that the supports of E_1..E_4 partition the matrix, E_i E_i^T = t I and
E_i E_j^T + E_j E_i^T = 0 (i != j), i.e. that F is an OD(4t; t, t, t, t).
"""
import numpy as np


def npaf(x, s):
    """Aperiodic autocorrelation of the sequence x at shift s."""
    return sum(x[i] * x[i + s] for i in range(len(x) - s))


def is_golay_number(n):
    """n = 2^a 10^b 26^c, i.e. n = 2^e2 5^e5 13^e13 with e2 >= e5 + e13."""
    e = {}
    for p in (2, 5, 13):
        e[p] = 0
        while n % p == 0:
            n //= p
            e[p] += 1
    return n == 1 and e[2] >= e[5] + e[13]


def golay(g):
    """A binary Golay pair of length g.  Base pairs of lengths 1, 10, 26; doubling (a, b) -> (ab, a(-b))
    whenever g/2 is a Golay number; otherwise Turyn's product of pairs of lengths g/n and n (n = 10 or 26).
    Doubling runs first, so every length reachable by doubling gets the same pair as before the product
    fallback was added."""
    base = {1: ([1], [1]),
            10: ([1, 1, -1, 1, -1, 1, -1, -1, 1, 1], [1, 1, -1, 1, 1, 1, 1, 1, -1, -1]),
            26: ([1, 1, 1, 1, -1, 1, 1, -1, -1, 1, -1, 1, -1, 1, -1, -1, 1, -1, 1, 1, 1, -1, -1, 1, 1, 1],
                 [1, 1, 1, 1, -1, 1, 1, -1, -1, 1, -1, 1, 1, 1, 1, 1, -1, 1, -1, -1, -1, 1, 1, -1, -1, -1])}
    if g in base:
        a, b = base[g]
    elif g % 2 == 0 and is_golay_number(g // 2):
        a0, b0 = golay(g // 2)
        a, b = a0 + b0, a0 + [-x for x in b0]
    else:  # Turyn product: (a0, b0) of length M, (c0, d0) of length n
        n = next(p for p in (10, 26) if g % p == 0 and is_golay_number(g // p))
        a0, b0 = golay(g // n)
        c0, d0 = golay(n)
        M = g // n
        P = [(x + y) // 2 for x, y in zip(c0, d0)]
        Q = [(x - y) // 2 for x, y in zip(c0, d0)]
        a = [a0[i] * P[j] + b0[i] * Q[j] for i in range(M) for j in range(n)]
        b = [b0[M - 1 - i] * P[j] - a0[M - 1 - i] * Q[j] for i in range(M) for j in range(n)]
    assert all(npaf(a, s) + npaf(b, s) == 0 for s in range(1, g)), "not a Golay pair"
    return list(a), list(b)


def golay_tiled_T(h):
    """T-matrices of length t = 4h + 1 from a Golay pair (c, d) of length h:
    a = interleave(c, d), b = reverse(interleave(c, -d)) (a Golay pair of length g = 2h),
    T = (1, 0, ..., 0), (0, a, 0...0), (0...0, b), 0.  Returns (t, T, a, b)."""
    c, d = golay(h)
    a = [v for p in zip(c, d) for v in p]
    b = [v for p in zip(c, [-x for x in d]) for v in p][::-1]
    g = 2 * h
    t = 2 * g + 1
    assert all(npaf(a, s) + npaf(b, s) == 0 for s in range(1, g)), "interleaved pair is not Golay"
    T = [[1] + [0] * (2 * g), [0] + a + [0] * g, [0] * (g + 1) + b, [0] * t]
    assert is_T(T), "not T-matrices"
    return t, T, a, b


def golay_tiled_pairing(t, shift=1):
    """Pairing of the 4t rows (or columns): (0, x) <-> (3, x) and (1, x) <-> (2, x + shift), indices mod t."""
    return [(x, 3 * t + x) for x in range(t)] + [(t + x, 2 * t + (x + shift) % t) for x in range(t)]


def circ(a):
    t = len(a)
    return np.array([[a[(j - i) % t] for j in range(t)] for i in range(t)], dtype=np.int64)


def gs(A, B, C, D):
    """Goethals-Seidel array with R the back-diagonal identity."""
    t = A.shape[0]
    R = np.fliplr(np.eye(t, dtype=np.int64))
    return np.block([[A, B @ R, C @ R, D @ R],
                     [-B @ R, A, -D.T @ R, C.T @ R],
                     [-C @ R, D.T @ R, A, -B.T @ R],
                     [-D @ R, -C.T @ R, B.T @ R, A]])


def cw_design(T):
    """T: four 0/+-1 sequences of length t (circulant T-matrices).  Returns (E_1..E_4, formal F) where F has
    entries +-(1..4) = sign * variable index, after checking every OD identity exactly."""
    t = len(T[0])
    A, B, C, D = [circ(x) for x in T]
    E = [gs(A, B, C, D), gs(B, -A, D, -C), gs(C, -D, -A, B), gs(D, C, -B, -A)]
    n = 4 * t
    supp = sum(abs(e) for e in E)
    assert (supp == 1).all(), "supports are not a partition"
    I = np.eye(n, dtype=np.int64)
    for i in range(4):
        assert (E[i] @ E[i].T == t * I).all(), "E_i E_i^T != tI"
        for j in range(i):
            assert not (E[i] @ E[j].T + E[j] @ E[i].T).any(), "cross term"
    F = sum((i + 1) * E[i] for i in range(4))
    return E, F


def is_T(T):
    """Four 0/+-1 sequences with disjoint supports covering every position, and summed periodic
    autocorrelation zero at every non-zero shift."""
    t = len(T[0])
    a = np.array(T)
    if not (abs(a).sum(axis=0) == 1).all():
        return False
    for s in range(1, t):
        if sum(int(np.dot(x, np.roll(x, s))) for x in a) != 0:
            return False
    return True


def check_tiling(F, classes, rows, cols):
    """classes: variable v (1..4) -> class label; equal labels are identified.  rows, cols: perfect matchings
    of 0..n-1.  Every two-by-two cell must contain each class an even number of times and have sign product
    -1.  Then any substitution of amicable sign matrices that respects the identification makes every cell
    a Hadamard matrix of order 2 entrywise (entry product -1).  Raises AssertionError otherwise; returns the
    number of cells checked."""
    n = F.shape[0]
    assert sorted(x for p in rows for x in p) == list(range(n)), "rows are not a perfect matching"
    assert sorted(x for p in cols for x in p) == list(range(n)), "columns are not a perfect matching"
    cells = 0
    for r, s in rows:
        for c, d in cols:
            cell = [int(F[r, c]), int(F[r, d]), int(F[s, c]), int(F[s, d])]
            m = 0
            p = 1
            for e in cell:
                m ^= 1 << classes[abs(e) - 1]
                p *= (1 if e > 0 else -1)
            assert m == 0 and p == -1, (r, s, c, d, cell)
            cells += 1
    return cells


PATTERNS = {"none": (0, 1, 2, 3), "12": (0, 0, 2, 3), "13": (0, 1, 0, 3), "14": (0, 1, 2, 0),
            "23": (0, 1, 1, 3), "24": (0, 1, 2, 1), "34": (0, 1, 2, 2)}


def w2seq(words):
    return [[{'+': 1, '-': -1, '0': 0}[ch] for ch in w] for w in words]
