"""Seberry-Yamada symmetric Williamson-type families of order q+2 (survey Cor. 8.7 = JCMCC 7 Cor. 27) and
order 2q+1 (survey Cor. 8.9 = JCMCC 7 Cor. 31), rebuilt from Lemma 8.6 (= JCMCC Lemma 26), and a check of
whether two members are equal up to sign.

usage: wt_seberry_yamada.py MODE ARG [corrupt]
  MODE 87   ARG = q   (q = 1 mod 4 prime power, n = (q+1)/2; w = q + 2)
            branch (i)  n = 3 mod 4 prime power: U = (I, 0, BR, BR), V = (M, N, R, R)
                        B = Paley skew core over GF(n) relabelled on Z_n so that negation is i -> -i,
                        R = reversal i -> -i (mod n)
            branch (ii) n = 1 mod 4 prime power (Paley symmetric core Q of order n):
                        U = (I, 0, Q, Q), V = (M, N, I, I)
            M, N = Yamada's symmetric circulants of order n from GF(q^2): M^2 + N^2 = q I, M zero diagonal.
  MODE 87c  ARG = q:FILE  branch (ii) with the core of a symmetric conference matrix of order (q+3)/2 read from
            FILE (rows of 0,+,-; normalised, first row/column + off the corner)
  MODE 89   ARG = q   (q = 1 mod 4 prime power, p = 2q - 1 a prime power; w = 2q + 1)
            U = (I, 0, Q, Q), V = (M, N, I, I), Q Paley's symmetric core of order q,
            M, N Yamada's circulants of order (p+1)/2 = q from GF(p^2): M^2 + N^2 = p I.
  corrupt   'flipQ'  flip one symmetric pair of entries of U3 only (U4 untouched)  -> must fail
            'flipN'  flip one symmetric pair of N                                   -> must fail
            'V4'     (branch (i)) replace V4 = R by I                               -> must fail
            'border' border sign of X1 set to + (as for X2..X4)                     -> must fail
            'X3'     flip one symmetric pair of X3 after assembly                    -> must fail
            'negU4'  VARIANT: U4 = -U3 (still satisfies Lemma 8.6); reports the equal pairs
Assembly (Lemma 8.6): S_k = U_k (x) J2 + V_k (x) Pi, X1 = [[1, -e^T], [-e, S1]], X_k = [[1, e^T], [e, S_k]].
All checks exact: integer Lemma 8.6 hypotheses; Williamson-type checks in float64 BLAS (single thread), every
entry of every product is an integer of absolute value <= 4w < 2^53, so float64 is exact; results are compared
after rounding with an assertion that the rounding error is 0.
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
import sys
import time
import numpy as np

t0 = time.process_time()


def fail(msg):
    print("FAIL:", msg)
    sys.exit(1)


def require(ok, msg):
    if not ok:
        fail(msg)


def factor(x):
    f, d = {}, 2
    while d * d <= x:
        while x % d == 0:
            f[d] = f.get(d, 0) + 1
            x //= d
        d += 1
    if x > 1:
        f[x] = f.get(x, 0) + 1
    return f


def prime_power(x):
    f = factor(x) if x > 1 else {}
    return (list(f.items())[0]) if len(f) == 1 else None


class GF:
    """GF(p^m), elements coded as integers sum d_i p^i (polynomial basis), with exp/log tables."""

    def __init__(self, p, m):
        self.p, self.m, self.Q = p, m, p ** m
        Q1 = self.Q - 1
        primes = list(factor(Q1).keys())
        if m == 1:
            g = next(x for x in range(1, p) if all(pow(x, Q1 // r, p) != 1 for r in primes)) if p > 2 else 1
            exp = np.empty(Q1, np.int64)
            y = 1
            for k in range(Q1):
                exp[k] = y
                y = y * g % p
            self.f = None
        else:
            # monic f = x^m + c_{m-1} x^{m-1} + ... + c_0, search for one with x primitive
            import itertools
            for cs in itertools.product(range(p), repeat=m):
                if cs[0] == 0 or not self._x_primitive(cs, Q1, primes):
                    continue
                exp = self._exp_table(cs, Q1)
                if exp is not None:
                    self.f = cs
                    break
            else:
                fail("no primitive polynomial")
        self.exp = exp
        self.log = -np.ones(self.Q, np.int64)
        self.log[exp] = np.arange(Q1)
        require((self.log[1:] >= 0).all() and self.log[0] == -1, "exp table is a bijection onto GF*")
        self.pw = p ** np.arange(m, dtype=np.int64)

    def _x_primitive(self, cs, Q1, primes):
        """fast pre-test: x^(Q-1) = 1 and x^((Q-1)/r) != 1 mod f (the exp table re-checks)."""
        p, m = self.p, self.m

        def mul(a, b):
            r = [0] * (2 * m - 1)
            for i, ai in enumerate(a):
                if ai:
                    for j, bj in enumerate(b):
                        r[i + j] += ai * bj
            for k in range(2 * m - 2, m - 1, -1):
                t = r[k] % p
                r[k] = 0
                if t:
                    for i in range(m):
                        r[k - m + i] -= t * cs[i]
            return [x % p for x in r[:m]]

        def pw(e):
            y, x = [1] + [0] * (m - 1), [0, 1] + [0] * (m - 2)
            while e:
                if e & 1:
                    y = mul(y, x)
                x, e = mul(x, x), e >> 1
            return y

        one = [1] + [0] * (m - 1)
        return pw(Q1) == one and all(pw(Q1 // r) != one for r in primes)

    def _exp_table(self, cs, Q1):
        p, m = self.p, self.m
        exp = np.empty(Q1, np.int64)
        d = [1] + [0] * (m - 1)
        pw = [p ** i for i in range(m)]
        for k in range(Q1):
            code = sum(a * b for a, b in zip(d, pw))
            if k > 0 and code == 1:
                return None  # order of x < Q - 1
            exp[k] = code
            top = d[-1]
            d = [0] + d[:-1]
            if top:
                d = [(d[i] - top * cs[i]) % p for i in range(m)]
        if sum(a * b for a, b in zip(d, pw)) != 1:
            return None
        return exp

    def digits(self, c):
        c = np.asarray(c, np.int64)
        return (c[..., None] // self.pw) % self.p

    def add(self, a, b, sign=1):
        return (((self.digits(a) + sign * self.digits(b)) % self.p) * self.pw).sum(axis=-1)

    def neg(self, a):
        return ((-self.digits(a)) % self.p * self.pw).sum(axis=-1)


def paley_core(n):
    """Paley core of order n (prime power), entries chi(y - x) indexed by GF(n) codes; returns (F, C)."""
    p, m = prime_power(n)
    F = GF(p, m)
    els = np.arange(n)
    D = F.add(els[None, :], els[:, None], sign=-1)  # D[x, y] = y - x
    L = F.log[D]
    C = np.where(D == 0, 0, np.where(L % 2 == 0, 1, -1)).astype(np.int64)
    return F, C


def yamada_pair(q):
    """Yamada's symmetric circulants of order n = (q+1)/2 (q = 1 mod 4 prime power):
    alpha_m = psi(Tr xi^(4m)), beta_m = psi(Tr xi^(4m+n)), xi primitive in GF(q^2), Tr(x) = x + x^q, psi the
    quadratic character of GF(q) (t in GF(q)^* has log = (q+1) k, a square iff k is even). Returns M = circ(beta),
    N = circ(alpha)."""
    p, k = prime_power(q)
    F = GF(p, 2 * k)
    Q1 = q * q - 1
    n = (q + 1) // 2

    def psi_tr(e):
        e = np.asarray(e, np.int64) % Q1
        t = F.add(F.exp[e], F.exp[(e * q) % Q1])
        L = F.log[t]
        require(((t == 0) | (L % (q + 1) == 0)).all(), "trace lies in GF(q)")
        return np.where(t == 0, 0, np.where((L // (q + 1)) % 2 == 0, 1, -1)).astype(np.int64)

    ms = np.arange(n)
    al, be = psi_tr(4 * ms), psi_tr(4 * ms + n)
    M = np.array([np.roll(be, i) for i in range(n)])
    N = np.array([np.roll(al, i) for i in range(n)])
    I = np.eye(n, dtype=np.int64)
    require((M == M.T).all() and (N == N.T).all(), "M, N symmetric")
    require((np.diag(M) == 0).all() and (np.abs(M + I) == 1).all() and (np.abs(N) == 1).all(), "M, N entries")
    require((M @ N == N @ M).all() and (M @ M + N @ N == q * I).all(), "M^2 + N^2 = qI")
    return M, N


def lemma86(U, V, w, border_bug=False):
    n = U[0].shape[0]
    require(2 * n + 1 == w, "order")
    I, J = np.eye(n, dtype=np.int64), np.ones((n, n), dtype=np.int64)
    for k in range(4):
        for s in (1, -1):
            require((np.abs(U[k] + s * V[k]) == 1).all(), "U_%d +- V_%d sign matrix" % (k + 1, k + 1))
        for l in range(k + 1, 4):
            require((U[k] @ U[l].T == U[l] @ U[k].T).all(), "U_%d, U_%d amicable" % (k + 1, l + 1))
            require((V[k] @ V[l].T == V[l] @ V[k].T).all(), "V_%d, V_%d amicable" % (k + 1, l + 1))
    rs = [sorted(set(U[k].sum(axis=1).tolist())) for k in range(4)]
    require(rs == [[1], [0], [0], [0]], "row sums of U = 1,0,0,0 (got %s)" % rs)
    require((sum(u @ u.T for u in U) == w * I - 2 * J).all(), "sum U U^T = (2n+1)I - 2J")
    require((sum(v @ v.T for v in V) == w * I).all(), "sum V V^T = (2n+1)I")
    sym_in = all((x == x.T).all() for x in U + V)
    print("  Lemma 8.6 hypotheses 1-5 hold exactly (n = %d); all U_k, V_k symmetric: %s" % (n, sym_in))
    J2 = np.ones((2, 2), np.int64)
    Pi = np.array([[1, -1], [-1, 1]], np.int64)
    e = np.ones((2 * n, 1), np.int64)
    X = []
    for k in range(4):
        S = np.kron(U[k], J2) + np.kron(V[k], Pi)
        sg = -1 if (k == 0 and not border_bug) else 1
        X.append(np.block([[np.ones((1, 1), np.int64), sg * e.T], [sg * e, S]]))
    return X


def check_wt(X, w):
    for k in range(4):
        require(X[k].shape == (w, w) and (np.abs(X[k]) == 1).all(), "X_%d is a +-1 matrix of order w" % (k + 1))
    Xf = [x.astype(np.float64) for x in X]

    def prod(a, b):
        P = Xf[a] @ Xf[b].T
        R = np.rint(P)
        require(np.array_equal(P, R), "float product exact")
        return R

    for k in range(4):
        for l in range(k + 1, 4):
            require(np.array_equal(prod(k, l), prod(l, k)), "X_%d X_%d^T = X_%d X_%d^T" % (k + 1, l + 1, l + 1, k + 1))
    G = sum(prod(k, k) for k in range(4))
    require(np.array_equal(G, 4 * w * np.eye(w)), "sum X_k X_k^T = 4wI")
    sym = [bool((x == x.T).all()) for x in X]
    eq = [(k + 1, l + 1, "+" if (X[k] == X[l]).all() else "-") for k in range(4) for l in range(k + 1, 4)
          if (X[k] == X[l]).all() or (X[k] == -X[l]).all()]
    print("  Williamson-type: four +-1 matrices of order %d; X_k X_l^T = X_l X_k^T for all pairs; "
          "sum X_k X_k^T = %d I; symmetric: %s" % (w, 4 * w, sym))
    print("  pairs equal (+) or negatives (-): %s" % eq)
    return eq


def relabel_neg(F, n):
    """bijection phi: Z_n -> GF(n) codes with phi(-i) = -phi(i)."""
    phi = np.zeros(n, np.int64)
    seen = {0}
    i = 1
    for x in range(1, n):
        if x in seen:
            continue
        nx = int(F.neg(np.array(x)))
        require(nx != x, "odd characteristic")
        seen |= {x, nx}
        phi[i], phi[n - i] = x, nx
        i += 1
    require(i == (n + 1) // 2 and len(set(phi.tolist())) == n, "relabelling")
    return phi


def main():
    if len(sys.argv) not in (3, 4):
        fail(__doc__)
    mode, arg = sys.argv[1], sys.argv[2]
    corrupt = sys.argv[3] if len(sys.argv) == 4 else ""
    if mode in ("87", "87c"):
        q = int(arg.split(":")[0])
        require(prime_power(q) is not None and q % 4 == 1, "q = 1 mod 4 prime power")
        n = (q + 1) // 2
        w = q + 2
        M, N = yamada_pair(q)
        I, Z = np.eye(n, dtype=np.int64), np.zeros((n, n), np.int64)
        if mode == "87c":
            rows = open(arg.split(":", 1)[1]).read().split()
            C = np.array([[{"0": 0, "+": 1, "-": -1}[c] for c in r] for r in rows], np.int64)
            require(C.shape == (n + 1, n + 1), "conference order (q+3)/2")
            require((C == C.T).all() and (np.diag(C) == 0).all() and (np.abs(C + np.eye(n + 1, dtype=np.int64)) == 1).all(),
                    "C symmetric, zero diagonal, +-1 elsewhere")
            require((C @ C == n * np.eye(n + 1, dtype=np.int64)).all(), "C^2 = (n)I")
            require((C[0, 1:] == 1).all() and (C[1:, 0] == 1).all(), "normalised")
            Q = C[1:, 1:]
            branch = "(ii) conference core from file %s" % os.path.basename(arg.split(":", 1)[1])
            U, V = [I, Z, Q, Q], [M, N, I, I]
        else:
            pp = prime_power(n)
            require(pp is not None, "(q+1)/2 must be a prime power for MODE 87 (use 87c for a conference file)")
            F, C = paley_core(n)
            if n % 4 == 3:
                phi = relabel_neg(F, n)
                B = C[np.ix_(phi, phi)]
                require((B == -B.T).all() and (B @ B.T == n * I - 1).all() and (B.sum(axis=1) == 0).all(), "skew core")
                R = np.zeros((n, n), np.int64)
                R[np.arange(n), (-np.arange(n)) % n] = 1
                BR = B @ R
                require((BR == BR.T).all(), "BR symmetric")
                branch = "(i) skew Paley core of order %d" % n
                U, V = [I, Z, BR, BR.copy()], [M, N, R, R.copy()]
                if corrupt == "V4":
                    V[3] = I
                    print("CORRUPTED: V4 = I instead of R")
            else:
                Q = C
                require((Q == Q.T).all() and (Q @ Q == n * I - 1).all(), "symmetric core")
                branch = "(ii) symmetric Paley core of order %d" % n
                U, V = [I, Z, Q, Q.copy()], [M, N, I, I.copy()]
        label = "Cor 8.7 (JCMCC Cor 27), q = %d, w = q + 2 = %d, branch %s" % (q, w, branch)
    elif mode == "89":
        q = int(arg)
        require(prime_power(q) is not None and q % 4 == 1, "q = 1 mod 4 prime power")
        p = 2 * q - 1
        require(prime_power(p) is not None, "2q - 1 prime power")
        w = 2 * q + 1
        F, Q = paley_core(q)
        M, N = yamada_pair(p)
        require(M.shape == (q, q), "Yamada pair of order (p+1)/2 = q")
        I, Z = np.eye(q, dtype=np.int64), np.zeros((q, q), np.int64)
        U, V = [I, Z, Q, Q.copy()], [M, N, I, I.copy()]
        label = "Cor 8.9 (JCMCC Cor 31), q = %d, p = 2q - 1 = %d, w = 2q + 1 = %d" % (q, p, w)
    else:
        fail("mode")
    print(label)
    if corrupt == "flipQ":
        U[2] = U[2].copy()
        U[2][1, 2] *= -1
        U[2][2, 1] *= -1
        print("CORRUPTED: flipped U3[1,2], U3[2,1] (U4 untouched)")
    if corrupt == "negU4":
        U[3] = -U[2]
        print("VARIANT (not a corruption): U4 = -U3; Lemma 8.6 still applies")
    if corrupt == "flipN":
        V[1] = V[1].copy()
        V[1][0, 1] *= -1
        V[1][1, 0] *= -1
        print("CORRUPTED: flipped N[0,1], N[1,0]")
    X = lemma86(U, V, w, border_bug=(corrupt == "border"))
    if corrupt == "X3":
        X[2] = X[2].copy()
        X[2][1, 2] *= -1
        X[2][2, 1] *= -1
        print("CORRUPTED: flipped X3[1,2], X3[2,1] after assembly (Lemma checks bypassed)")
    if corrupt == "border":
        print("CORRUPTED: X1 border sign +")
    eq = check_wt(X, w)
    if corrupt == "negU4":
        print("RESULT variant: WT holds, pairs equal up to sign: %s" % eq)
        return
    require(any(a == 3 and b == 4 and s == "+" for a, b, s in eq), "X3 = X4 expected")
    print("RESULT ok: w = %d, X3 = X4 exactly; CPU %.2f s" % (w, time.process_time() - t0))


main()
