"""Williamson-type matrices of prime order q = 1 mod 4 with two equal members, by Miyamoto's
lemma as reformulated by Seberry-Yamada (1992 survey, Lemma 8.6, Corollary 8.8(ii)), with a
symmetric Hadamard matrix H of order n = (q-1)/2 and M3 = M4 = H.

usage: wt_miyamoto.py q p out.txt [corrupt]
  q      prime = 1 mod 4 (the Williamson-type order)
  p      selects the symmetric Hadamard matrix H of order n (see symmetric_hadamard()):
         p prime = 1 mod 4 with 4(p+1) = n gives H2 (x) PaleyII(p); 2(p+1) = n gives PaleyII(p);
         p = 0 gives Sylvester's matrix (n a power of 2).  q=113: p=13; q=73: p=17; q=17: p=0.
  out    output file: comment lines, then 4q rows of W1, W2, W3, W4 (+ is 1, - is -1)
         in the order (W1, W2, W3, W4) = (X3, X4, X1, X2), so that W1 = W2.
  corrupt  optional: 'H' flips one entry of H, 'corner' flips the corner of X1, 'chi' uses
         g^(2j) in place of g^(1-2j) in U2.  A corrupted run must fail a check.

Construction (all arithmetic in GF(q), chi the quadratic character, g the least primitive root):
  n = (q-1)/2, indices i, j in 0..n-1
  U1[i][j] = -chi(g^(2i) - g^(2j))          (symmetric circulant in the exponent, zero diagonal)
  U2[i][j] =  chi(g^(2i) - g^(1-2j))        (back-circulant in the exponent, no zeros)
  U3 = U4 = 0;  V1 = I, V2 = 0, V3 = V4 = H (symmetric Hadamard of order n)
  S_k = U_k (x) J2 + V_k (x) Pi,  J2 = [[1,1],[1,1]], Pi = [[1,-1],[-1,1]]
  X1 = [[1, -e^T], [-e, S1]],  X_k = [[1, e^T], [e, S_k]] (k = 2, 3, 4), e = all-one of length 2n.
Every hypothesis of Lemma 8.6 and every Williamson-type condition is checked exactly (int64).
"""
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


def is_prime(x):
    return x > 1 and all(x % d for d in range(2, int(x ** 0.5) + 1))


def paley2(p):
    """Symmetric Hadamard matrix of order 2(p+1) from the symmetric Paley conference matrix (p = 1 mod 4)."""
    require(is_prime(p) and p % 4 == 1, "Paley II needs a prime p = 1 mod 4")
    sq = {(x * x) % p for x in range(1, p)}
    chi = lambda a: 0 if a % p == 0 else (1 if a % p in sq else -1)
    C = np.zeros((p + 1, p + 1), dtype=np.int64)
    C[0, 1:] = 1
    C[1:, 0] = 1
    for x in range(p):
        for y in range(p):
            C[1 + x, 1 + y] = chi(y - x)
    require((C == C.T).all(), "conference matrix symmetric")
    require((C @ C.T == p * np.eye(p + 1, dtype=np.int64)).all(), "C C^T = p I")
    H = np.kron(C, np.array([[1, 1], [1, -1]])) + np.kron(np.eye(p + 1, dtype=np.int64), np.array([[1, -1], [-1, -1]]))
    return H


def symmetric_hadamard(n, p):
    """H2 (x) PaleyII(p) if 4(p+1) = n, PaleyII(p) if 2(p+1) = n; Sylvester if p = 0 (n a power of 2)."""
    H2 = np.array([[1, 1], [1, -1]], dtype=np.int64)
    if p == 0:
        H = np.array([[1]], dtype=np.int64)
        while H.shape[0] < n:
            H = np.kron(H2, H)
    elif 4 * (p + 1) == n:
        H = np.kron(H2, paley2(p))
    elif 2 * (p + 1) == n:
        H = paley2(p)
    else:
        fail("no symmetric Hadamard recipe for n = %d with p = %d" % (n, p))
    require(H.shape == (n, n), "H order")
    require((np.abs(H) == 1).all(), "H is a sign matrix")
    require((H == H.T).all(), "H symmetric")
    require((H @ H.T == n * np.eye(n, dtype=np.int64)).all(), "H H^T = n I")
    print("symmetric Hadamard matrix of order %d: entries +-1, H = H^T, H H^T = %d I" % (n, n))
    return H


def main():
    if len(sys.argv) not in (4, 5):
        fail("usage: wt_miyamoto.py q p out.txt [H|corner|chi]")
    q, p, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    corrupt = sys.argv[4] if len(sys.argv) == 5 else ""
    require(is_prime(q) and q % 4 == 1, "q must be a prime = 1 mod 4")
    n = (q - 1) // 2
    H = symmetric_hadamard(n, p)
    if corrupt == "H":
        H = H.copy()
        H[0, 1] = -H[0, 1]
        H[1, 0] = -H[1, 0]  # keep it symmetric, break orthogonality
        print("CORRUPTED: flipped H[0,1] and H[1,0]")
    # GF(q) data
    sq = {(x * x) % q for x in range(1, q)}
    chi = lambda a: 0 if a % q == 0 else (1 if a % q in sq else -1)
    g = next(x for x in range(2, q) if all(pow(x, (q - 1) // r, q) != 1 for r in range(2, q) if (q - 1) % r == 0 and is_prime(r)))
    print("q = %d, n = %d, primitive root g = %d" % (q, n, g))
    U1 = np.zeros((n, n), dtype=np.int64)
    U2 = np.zeros((n, n), dtype=np.int64)
    for i in range(n):
        for j in range(n):
            U1[i, j] = -chi(pow(g, 2 * i, q) - pow(g, 2 * j, q))
            e2 = (2 * j) if corrupt == "chi" else (1 - 2 * j)
            U2[i, j] = chi(pow(g, 2 * i, q) - pow(g, e2 % (q - 1), q))
    if corrupt == "chi":
        print("CORRUPTED: U2 uses g^(2j) in place of g^(1-2j)")
    Z = np.zeros((n, n), dtype=np.int64)
    I = np.eye(n, dtype=np.int64)
    U = [U1, U2, Z, Z]
    V = [I, Z, H, H]
    # Lemma 8.6 hypotheses
    for k in range(4):
        require((U[k] == U[k].T).all() and (V[k] == V[k].T).all(), "U_k, V_k symmetric")
        for s in (1, -1):
            require((np.abs(U[k] + s * V[k]) == 1).all(), "U_%d +- V_%d is a sign matrix" % (k + 1, k + 1))
        for l in range(k + 1, 4):
            require((U[k] @ U[l].T == U[l] @ U[k].T).all(), "U_%d, U_%d amicable" % (k + 1, l + 1))
            require((V[k] @ V[l].T == V[l] @ V[k].T).all(), "V_%d, V_%d amicable" % (k + 1, l + 1))
    rs = [set(U[k].sum(axis=1).tolist()) for k in range(4)]
    require(rs == [{1}, {0}, {0}, {0}], "row sums of U1..U4 must be 1, 0, 0, 0 (got %s)" % rs)
    J = np.ones((n, n), dtype=np.int64)
    require((sum(u @ u.T for u in U) == q * I - 2 * J).all(), "sum U U^T = (2n+1) I - 2J")
    require((sum(v @ v.T for v in V) == q * I).all(), "sum V V^T = (2n+1) I")
    print("Lemma 8.6 hypotheses 1-5 hold exactly; U_k, V_k symmetric")
    # Assemble
    J2 = np.ones((2, 2), dtype=np.int64)
    Pi = np.array([[1, -1], [-1, 1]], dtype=np.int64)
    S = [np.kron(U[k], J2) + np.kron(V[k], Pi) for k in range(4)]
    e = np.ones((2 * n, 1), dtype=np.int64)
    X = []
    for k in range(4):
        sgn = -1 if k == 0 else 1
        top = np.hstack([np.array([[1]], dtype=np.int64), sgn * e.T])
        if k == 0 and corrupt == "corner":
            top[0, 0] = -1
        X.append(np.vstack([top, np.hstack([sgn * e, S[k]])]))
    if corrupt == "corner":
        print("CORRUPTED: corner of X1 set to -1")
    # Williamson-type checks
    for k in range(4):
        require(X[k].shape == (q, q), "order")
        require((np.abs(X[k]) == 1).all(), "X_%d is a sign matrix" % (k + 1))
    sym = all((x == x.T).all() for x in X)
    for k in range(4):
        for l in range(4):
            require((X[k] @ X[l].T == X[l] @ X[k].T).all(), "X_%d X_%d^T = X_%d X_%d^T" % (k + 1, l + 1, l + 1, k + 1))
    G = sum(x @ x.T for x in X)
    require((G == 4 * q * np.eye(q, dtype=np.int64)).all(), "sum X X^T = 4q I")
    eq = [(k, l) for k in range(4) for l in range(k + 1, 4) if (X[k] == X[l]).all() or (X[k] == -X[l]).all()]
    require((2, 3) in eq, "X3 = X4 expected")
    require((X[2] == X[3]).all(), "X3 = X4 exactly")
    print("Williamson-type: 4 sign matrices of order %d, X_k X_l^T = X_l X_k^T for all 16 (k,l), "
          "sum X_k X_k^T = %d I; all symmetric: %s; pairs equal up to sign: %s (1-based)"
          % (q, 4 * q, sym, [(k + 1, l + 1) for k, l in eq]))
    W = [X[2], X[3], X[0], X[1]]
    with open(out, "w") as f:
        f.write("# Williamson-type matrices of order %d (Miyamoto / Seberry-Yamada Cor. 8.8(ii), M3 = M4 = H, "
                "H symmetric of order %d), g = %d.\n" % (q, n, g))
        f.write("# Rows of W1, W2, W3, W4 = X3, X4, X1, X2 (W1 = W2); + is 1, - is -1.\n")
        for w in W:
            for row in w:
                f.write("".join("+" if v > 0 else "-" for v in row) + "\n")
    print("wrote %s; CPU %.2f s" % (out, time.process_time() - t0))


main()
