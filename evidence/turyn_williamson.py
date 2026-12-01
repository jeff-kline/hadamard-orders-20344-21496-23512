"""Turyn's Williamson matrices of order w = (q+1)/2 for a prime power q = 1 (mod 4), with two equal members.

Recipe (Spence 1977, section 1, quoting Goethals-Seidel 1967 and Turyn 1972): a symmetric conference matrix
of order q+1 in the cyclic form [[R, S], [S, -R]] (R, S symmetric circulants of order w, R zero diagonal)
gives the Williamson matrices S, S, I + R, -I + R.

The finite-field arithmetic, the choice of modulus and primitive element, and the cyclic form are those of
the original computation without change, so that the matrices, and hence every certificate built from
them, are bit for bit those of the original computation.  Pure Python and numpy.
"""
import numpy as np


# ---------------------------------------------------------------- number theory

def factorint(n):
    f, d = {}, 2
    while d * d <= n:
        while n % d == 0:
            f[d] = f.get(d, 0) + 1
            n //= d
        d += 1
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f


def prime_power(q):
    """Return (p, k) if q = p^k with k >= 1, else None."""
    if q < 2:
        return None
    f = factorint(q)
    if len(f) != 1:
        return None
    (p, k), = f.items()
    return p, k


# ---------------------------------------------------------------- matrices

def circulant(row):
    """Circulant with given first row: C[i, j] = row[(j - i) mod n]."""
    row = np.asarray(row)
    n = len(row)
    idx = (np.arange(n)[None, :] - np.arange(n)[:, None]) % n
    return row[idx]


def is_symmetric(M):
    M = np.asarray(M)
    return bool(np.array_equal(M, M.T))


def is_conference(C):
    """Conference matrix: zero diagonal, +-1 off diagonal, C C^T = (n-1) I."""
    C = np.asarray(C).astype(np.int64)
    n = C.shape[0]
    off = ~np.eye(n, dtype=bool)
    return (np.all(np.diag(C) == 0) and np.all(np.abs(C[off]) == 1)
            and np.array_equal(C @ C.T, (n - 1) * np.eye(n, dtype=np.int64)))


# ---------------------------------------------------------------- finite fields

def _poly_irreducible(coeffs, p):
    """coeffs low->high, monic, degree k. Irreducible iff no monic factor of degree 1..k//2 divides it."""
    k = len(coeffs) - 1
    from itertools import product
    for d in range(1, k // 2 + 1):
        for tail in product(range(p), repeat=d):
            g = list(tail) + [1]
            r = list(coeffs)
            for i in range(len(r) - 1, d - 1, -1):
                c = r[i] % p
                if c:
                    for j in range(d + 1):
                        r[i - d + j] = (r[i - d + j] - c * g[j]) % p
            if all(x % p == 0 for x in r[:d]):
                return False
    return True


class GF:
    """GF(q), q = p^k, elements encoded as ints 0..q-1 (base-p digits = polynomial coefficients, low degree
    first).  The modulus is the first irreducible monic polynomial in lexicographic order of its low
    coefficients; the primitive element is the least integer code whose powers exhaust GF(q)*."""

    def __init__(self, q):
        pk = prime_power(q)
        if pk is None:
            raise ValueError("%d is not a prime power" % q)
        self.q, (self.p, self.k) = q, pk
        p, k = self.p, self.k
        digits = np.array([[(x // p ** i) % p for i in range(k)] for x in range(q)], dtype=np.int64)
        self._digits = digits
        self._pw = p ** np.arange(k, dtype=np.int64)
        if k == 1:
            self.modulus = None
        else:
            from itertools import product
            for tail in product(range(p), repeat=k):
                if tail[0] == 0:
                    continue
                if _poly_irreducible(list(tail) + [1], p):
                    self.modulus = list(tail) + [1]
                    break
        for g in range(2 if q > 2 else 1, q):
            exp = [1]
            x = 1
            for _ in range(q - 2):
                x = self._mul_slow(x, g)
                exp.append(x)
            if len(set(exp)) == q - 1:
                break
        self.gen = g
        self.exp = np.array(exp + exp, dtype=np.int64)  # doubled to avoid mod
        self.log = np.full(q, -1, dtype=np.int64)
        for i, v in enumerate(exp):
            self.log[v] = i

    def _mul_slow(self, a, b):
        p, k = self.p, self.k
        if k == 1:
            return (a * b) % p
        A = self._digits[a]
        B = self._digits[b]
        prod = [0] * (2 * k - 1)
        for i in range(k):
            for j in range(k):
                prod[i + j] = (prod[i + j] + A[i] * B[j]) % p
        m = self.modulus
        for i in range(2 * k - 2, k - 1, -1):
            c = prod[i]
            if c:
                for j in range(k + 1):
                    prod[i - k + j] = (prod[i - k + j] - c * m[j]) % p
        return int(sum(prod[i] * p ** i for i in range(k)))

    def add(self, a, b):
        a, b = np.asarray(a), np.asarray(b)
        s = (self._digits[a] + self._digits[b]) % self.p
        return s @ self._pw

    def neg(self, a):
        a = np.asarray(a)
        return ((-self._digits[a]) % self.p) @ self._pw

    def sub(self, a, b):
        return self.add(a, self.neg(b))

    def mul(self, a, b):
        a, b = np.asarray(a), np.asarray(b)
        out = self.exp[(self.log[a] + self.log[b]) % (self.q - 1)]
        return np.where((a == 0) | (b == 0), 0, out)


# ---------------------------------------------------------------- cyclic symmetric conference matrix

def _phi_table(q):
    """Phi(i,j) = chi_q((w^i (w^j)^q - (w^i)^q w^j)/delta) for w primitive in GF(q^2),
    delta = w^((q+1)/2) (delta^q = -delta). Returns f(i, j) as an int function."""
    F = GF(q * q)
    N = q * q - 1
    delta = int(F.exp[(q + 1) // 2])

    def pw(e):
        return int(F.exp[e % N])

    def phi(i, j):
        a = F.mul(pw(i), pw(q * j))
        b = F.mul(pw(q * i), pw(j))
        d = int(F.sub(a, b))
        if d == 0:
            return 0
        l = (int(F.log[d]) - (q + 1) // 2) % N
        assert l % (q + 1) == 0, "Phi not in GF(q)"
        return 1 if (l // (q + 1)) % 2 == 0 else -1
    return phi


def cyclic_conference(q):
    """For q = 1 mod 4 a prime power, first rows of symmetric circulants (R, S) of order m = (q+1)/2 with
    R zero-diagonal, S +-1, R R^T + S S^T = q I: the Goethals-Seidel cyclic form C = [[R, S], [S, -R]] of a
    symmetric conference matrix of order q+1.  Points w^i of the projective line GF(q^2)*/GF(q)*; shifting
    i by 2 is a cyclic automorphism of order m; the sign cocycle is removed by (-1)^k since m is odd.  The
    odd class is re-centred so that the off-diagonal block is symmetric.  The caller verifies every
    identity exactly."""
    assert q % 4 == 1 and prime_power(q)
    m = (q + 1) // 2
    phi = _phi_table(q)

    def block(a, b):
        return np.array([(-1) ** k * phi(a, 2 * k + b) for k in range(m)])
    g00 = block(0, 0)
    g01 = block(0, 1)
    g11 = block(1, 1)
    assert np.array_equal(g11, -g00)
    for c in range(m):
        g = np.roll(g01, -c)
        if all(g[k] == g[(-k) % m] for k in range(m)):
            return g00, g
    raise AssertionError("no symmetric centring found")


def williamson_matrices(q):
    """Return (D, E, F, G) = (S, S, I + R, -I + R), symmetric circulants of order (q+1)/2 with
    D^2 + E^2 + F^2 + G^2 = 2(q+1) I, after checking that [[R, S], [S, -R]] is a symmetric conference
    matrix of order q + 1."""
    g00, g01 = cyclic_conference(q)
    R, S = circulant(g00), circulant(g01)
    m = R.shape[0]
    I = np.eye(m, dtype=np.int64)
    C = np.block([[R, S], [S, -R]])
    assert is_conference(C) and is_symmetric(C)
    D, E, F, G = S, S, I + R, -I + R
    assert np.array_equal(D @ D + E @ E + F @ F + G @ G, 2 * (q + 1) * I)
    return D, E, F, G
