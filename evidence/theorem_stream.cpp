// Stage 2: Theorem 1 of the order-4792 paper (C(m+1) and SH(m-1, SP2) give H(8m)), streamed.
// Generalises step 4 of build.cpp in the order-4792 release (doi:10.5281/zenodo.24597897) to any N = m - 1, without
// materialising U and V (memory O(N^2) bytes instead of O(N^2) ints x 3).
//
//   theorem_stream shN.sp2 m H.packed [part parts]
//
// With the optional arguments the work is split into `parts` pieces so that each process stays
// within a CPU budget: piece `part` (0-based) checks and writes the rows that come from strand rows
// x in [part*L/parts, (part+1)*L/parts), L = 4N, and piece 0 also writes the 8 border rows.  The
// pieces, concatenated in order, are byte for byte the single-run output, and together they check
// every requirement that the single run checks.  (The original computation used a single run;
// without the optional arguments the behaviour and output are unchanged.)
//
// Input: N lines of N digits 0..7 (encoding of verify.cpp). The paired-block matrix F of order 2N
// has 2x2 tile (P H2) for digit-matrix P. m = N + 1 must be a prime = 3 mod 4 (skew Paley core).
// Output: 8m rows of ceil(8m/8) = m bytes, bits most to least significant, 1 = -1.
// Every structural requirement of build.cpp is re-checked here (complementary supports, sign
// matrix, constant strand sums, border sign matrices, H a sign matrix).
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <iterator>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
[[noreturn]] void fail(const std::string& what) { throw std::runtime_error(what); }
void require(bool ok, const std::string& what) { if (!ok) fail(what); }
constexpr int H2[2][2] = {{1, 1}, {1, -1}};
}  // namespace

int main(int argc, char** argv) {
    try {
        require(argc == 4 || argc == 6, "usage: theorem_stream shN.sp2 m H.packed [part parts]");
        const int part = argc == 6 ? std::atoi(argv[4]) : 0, parts = argc == 6 ? std::atoi(argv[5]) : 1;
        require(parts >= 1 && part >= 0 && part < parts, "need 0 <= part < parts");
        const int m = std::atoi(argv[2]);
        std::ifstream in(argv[1], std::ios::binary);
        require(bool(in), "cannot open sp2");
        std::vector<unsigned char> bytes{std::istreambuf_iterator<char>(in), std::istreambuf_iterator<char>()};
        const int N = m - 1;
        require(bytes.size() == size_t(N) * (N + 1), "sp2 must have N = m-1 lines of N digits");
        for (int d = 2; d * d <= m; ++d) require(m % d != 0, "m must be prime");
        require(m % 4 == 3, "skew Paley construction needs m = 3 mod 4");
        const int n = (m - 1) / 2, F_order = 2 * N, L = 2 * F_order, order = 8 * m;
        require(L == 8 * n, "L = 8n");
        // F as int8, row-major F_order x F_order
        int sp[8][2][2];
        for (int d = 0; d < 8; ++d) {
            int P[2][2] = {{1, 0}, {0, 1}};
            if (d & 4) { P[0][0] = 0; P[0][1] = 1; P[1][0] = 1; P[1][1] = 0; }
            for (int j = 0; j < 2; ++j) { if (d & 1) P[0][j] = -P[0][j]; if (d & 2) P[1][j] = -P[1][j]; }
            for (int i = 0; i < 2; ++i) for (int j = 0; j < 2; ++j) sp[d][i][j] = P[i][j];
        }
        std::vector<signed char> F(size_t(F_order) * F_order);
        auto Fat = [&](int x, int y) -> int { return F[size_t(x) * F_order + y]; };
        for (int r = 0; r < N; ++r) {
            require(bytes[size_t(r) * (N + 1) + N] == '\n', "line feed");
            for (int c = 0; c < N; ++c) {
                int ch = bytes[size_t(r) * (N + 1) + c] - '0';
                require(ch >= 0 && ch < 8, "digit");
                for (int i = 0; i < 2; ++i)
                    for (int j = 0; j < 2; ++j)
                        F[size_t(2 * r + i) * F_order + 2 * c + j] = (signed char)(sp[ch][i][0] + (j == 0 ? sp[ch][i][1] : -sp[ch][i][1]));
            }
        }
        std::vector<int> chi(m, 0);
        {
            std::vector<char> sq(m, 0);
            for (long x = 1; x < m; ++x) sq[(x * x) % m] = 1;
            for (int a = 1; a < m; ++a) chi[a] = sq[a] ? 1 : -1;
        }
        auto Q = [&](int x, int y) { return chi[((y - x) % m + m) % m]; };
        std::vector<int> ord;
        for (int sgn : {1, -1})
            for (int y = 0; y < m; ++y)
                if (y != 0 && Q(0, y) == sgn) ord.push_back(y);
        require(int(ord.size()) == 2 * n, "halves");
        auto Ufun = [&](int i, int j) -> int {
            if (i / F_order != j / F_order) return 0;
            int a = (i % F_order) / 2, h = i % 2, b = (j % F_order) / 2, g = j % 2;
            return a == b ? 0 : Q(ord[a], ord[b]) * H2[h][g];
        };
        // DFD/2 as int8
        std::vector<signed char> DFDh(size_t(F_order) * F_order);
        for (int I = 0; I < N; ++I)
            for (int J = 0; J < N; ++J)
                for (int a = 0; a < 2; ++a)
                    for (int b = 0; b < 2; ++b) {
                        int s = 0;
                        for (int k = 0; k < 2; ++k)
                            for (int l = 0; l < 2; ++l) s += H2[a][k] * Fat(2 * I + k, 2 * J + l) * H2[l][b];
                        require(s % 2 == 0, "D F D must be even");
                        DFDh[size_t(2 * I + a) * F_order + 2 * J + b] = (signed char)(s / 2);
                    }
        auto Vfun = [&](int i, int j) -> int {
            int bi = i / F_order, bj = j / F_order, x = i % F_order, y = j % F_order;
            if (bi == bj) return x / 2 == y / 2 ? H2[x % 2][y % 2] : 0;
            if (bi == 0) return Fat(x, y);
            return -DFDh[size_t(y) * F_order + x];
        };
        std::vector<int> old_of(L);
        for (int c = 0; c < 2; ++c)
            for (int s = 0; s < 2; ++s)
                for (int tt = 0; tt < n; ++tt)
                    for (int h = 0; h < 2; ++h)
                        old_of[((s * 2 + h) * 2 + c) * n + tt] = ((c * 2 + s) * n + tt) * 2 + h;
        // Strand sums of U constant on strand blocks; supports complementary; U+V sign matrix.
        // Ssum[a][b] is taken from the first row of strand block a; every row r in this piece's range
        // [x0, x1) is then checked against it.
        const int x0 = int(long(part) * L / parts), x1 = int(long(part + 1) * L / parts);
        int Ssum[8][8];
        for (int a = 0; a < 8; ++a)
            for (int b = 0; b < 8; ++b) {
                int sum = 0;
                for (int c = b * n; c < (b + 1) * n; ++c) sum += Ufun(old_of[a * n], old_of[c]);
                Ssum[a][b] = sum;
            }
        for (int r = x0; r < x1; ++r)
            for (int b = 0; b < 8; ++b) {
                int sum = 0;
                for (int c = b * n; c < (b + 1) * n; ++c) {
                    int u = Ufun(old_of[r], old_of[c]), v = Vfun(old_of[r], old_of[c]);
                    require((u == 0) != (v == 0), "U and V must have complementary supports");
                    require(u + v == 1 || u + v == -1, "U + V must be a sign matrix");
                    sum += u;
                }
                require(sum == Ssum[r / n][b], "strand sums of U must be constant");
            }
        int Rb[8][8], K[8][8], B[8][8], Rp[8][8];
        for (int u = 0; u < 2; ++u)
            for (int a = 0; a < 4; ++a)
                for (int s = 0; s < 2; ++s)
                    for (int h = 0; h < 2; ++h)
                        for (int c = 0; c < 2; ++c)
                            Rb[4 * u + a][4 * s + 2 * h + c] = H2[u][h] * (a == 2 * s + c ? -1 : 1);
        for (int i = 0; i < 8; ++i)
            for (int j = 0; j < 8; ++j)
                K[i][j] = H2[i >> 2][j >> 2] * ((i >> 1 & 1) == (j >> 1 & 1)) * H2[i & 1][j & 1];
        for (int i = 0; i < 8; ++i)
            for (int j = 0; j < 8; ++j) {
                int rk = 0, sk = 0;
                for (int k = 0; k < 8; ++k) { rk += Rb[i][k] * K[k][j]; sk += Ssum[i][k] * K[k][j]; }
                require(rk == 2 || rk == -2, "B = R K / 2 must be a sign matrix");
                require(sk == 1 || sk == -1, "R' = -S K must be a sign matrix");
                B[i][j] = rk / 2;
                Rp[i][j] = -sk;
            }
        std::ofstream out(argv[3], std::ios::binary);
        require(bool(out), "cannot write output");
        const int rowbytes = (order + 7) / 8;
        std::vector<unsigned char> row(rowbytes);
        std::vector<signed char> Hrow(order);
        const int strand = 2 * n;
        auto emit = [&]() {
            std::fill(row.begin(), row.end(), 0);
            for (int j = 0; j < order; ++j) {
                require(Hrow[j] == 1 || Hrow[j] == -1, "H must be a sign matrix");
                if (Hrow[j] < 0) row[j / 8] |= (unsigned char)(0x80 >> (j % 8));
            }
            out.write(reinterpret_cast<const char*>(row.data()), std::streamsize(rowbytes));
        };
        for (int i = 0; i < (part == 0 ? 8 : 0); ++i) {
            for (int j = 0; j < 8; ++j) Hrow[j] = (signed char)B[i][j];
            for (int j = 0; j < 8 * strand; ++j) Hrow[8 + j] = (signed char)Rb[i][j / strand];
            emit();
        }
        std::vector<signed char> Ur(L), Vr(L);
        for (int x = x0; x < x1; ++x) {
            for (int y = 0; y < L; ++y) { Ur[y] = (signed char)Ufun(old_of[x], old_of[y]); Vr[y] = (signed char)Vfun(old_of[x], old_of[y]); }
            for (int sigma = 0; sigma < 2; ++sigma) {
                for (int j = 0; j < 8; ++j) Hrow[j] = (signed char)Rp[x / n][j];
                for (int y = 0; y < L; ++y)
                    for (int tau = 0; tau < 2; ++tau)
                        Hrow[8 + 2 * y + tau] = (signed char)(Ur[y] + Vr[y] * (sigma == tau ? 1 : -1));
                emit();
            }
        }
        require(bool(out), "write failed");
        std::cout << "H(" << order << ") assembled from SH(" << N << ", SP2) and the Paley conference matrix of order "
                  << m + 1 << "; wrote " << argv[3];
        if (parts > 1) std::cout << " (piece " << part << " of " << parts << ", strand rows " << x0 << ".." << x1 - 1 << ")";
        std::cout << "\n";
    } catch (const std::exception& e) {
        std::cerr << "theorem_stream: " << e.what() << "\n";
        return 1;
    }
    return 0;
}
