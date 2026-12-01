// Generalisation of build.cpp, steps 1-3, of the order-4792 release (doi:10.5281/zenodo.24597897), to a
// Williamson-type quadruple of any order w (Corollary 5 of that release):
//
//   build_sp2_general wt.txt out.sp2
//
// Input formats (lines starting with '#' are comments; w is the length of the first data row):
//   2w data rows: S then R (the release's wt23.txt format); quadruple S, S, I+R, R-I,
//                 with S symmetric +-1 and R symmetric, zero diagonal, +-1 off it (as in build.cpp).
//   4w data rows: W1, W2, W3, W4 (symbols + and -); W1 = W2 is required.
// Step 1. Check: sign matrices, W_a W_b^T = W_b W_a^T for all a, b, sum W_a W_a^T = 4w I, W1 = W2.
// Step 2. Order-52 Baumert-Hall array (SageMath, T-sequences of length 13), formal Gram check.
// Step 3. Pairing (0,x)<->(2,6-x), (1,x)<->(3,1-x) on rows, (0,y)<->(2,10-y), (1,y)<->(3,5-y) on
//         columns; the 676 symbolic blocks; substitute the quadruple; every 2x2 block must have
//         entry product -1; write SH(26w, SP2) as digits 0..7 (encoding of build.cpp/verify.cpp).
// Steps 2 and 3 are copied from build.cpp unchanged except that w is a run-time value and the
// paired-block matrix F is not materialised (only its digit array is written).
#include <array>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

namespace {

[[noreturn]] void fail(const std::string& what) { throw std::runtime_error(what); }
void require(bool ok, const std::string& what) { if (!ok) fail(what); }

int w = 0;                        // Williamson-type order (read from the input)
constexpr int t = 13;             // T-sequence length
constexpr int outer = 4 * t;      // Baumert-Hall order 52
constexpr int half = outer / 2;   // 26 row (column) pairs of the outer array

using Mat = std::vector<std::vector<int>>;
Mat zeros(int r, int c) { return Mat(r, std::vector<int>(c, 0)); }

// ---------------------------------------------------------------- step 1
std::array<Mat, 4> read_quadruple(const char* path) {
    std::ifstream in(path);
    require(bool(in), "cannot open " + std::string(path));
    std::vector<std::string> rows;
    for (std::string line; std::getline(in, line);)
        if (!line.empty() && line[0] != '#') rows.push_back(line);
    require(!rows.empty(), "no data rows");
    w = int(rows[0].size());
    require(w > 0, "empty row");
    std::array<Mat, 4> W;
    auto parse = [&](const std::string& s) {
        require(int(s.size()) == w, "row length");
        std::vector<int> r(w);
        for (int j = 0; j < w; ++j) {
            char ch = s[j];
            int v = ch == '+' ? 1 : ch == '-' ? -1 : ch == '0' ? 0 : 2;
            require(v != 2, "symbol");
            r[j] = v;
        }
        return r;
    };
    if (int(rows.size()) == 2 * w) {
        Mat S = zeros(w, w), R = zeros(w, w);
        for (int i = 0; i < 2 * w; ++i) (i < w ? S[i] : R[i - w]) = parse(rows[i]);
        for (int i = 0; i < w; ++i)
            for (int j = 0; j < w; ++j) {
                require(S[i][j] == S[j][i] && R[i][j] == R[j][i], "S and R must be symmetric");
                require(std::abs(S[i][j]) == 1, "S must be a sign matrix");
                require((i == j) == (R[i][j] == 0), "R must have zero diagonal and signs elsewhere");
            }
        W = {S, S, R, R};
        for (int i = 0; i < w; ++i) { W[2][i][i] = 1; W[3][i][i] = -1; }
        std::cout << "input: S, R format (quadruple S, S, I+R, R-I)\n";
    } else if (int(rows.size()) == 4 * w) {
        for (int a = 0; a < 4; ++a) {
            W[a] = zeros(w, w);
            for (int i = 0; i < w; ++i) W[a][i] = parse(rows[a * w + i]);
        }
        std::cout << "input: W1..W4 format\n";
    } else {
        fail("expected 2w or 4w data rows");
    }
    for (int a = 0; a < 4; ++a)
        for (int i = 0; i < w; ++i)
            for (int j = 0; j < w; ++j) require(std::abs(W[a][i][j]) == 1, "quadruple members must be sign matrices");
    require(W[0] == W[1], "W1 = W2 is required by the corollary");
    // amicable (W_a W_b^T = W_b W_a^T) for all pairs, summed Gram 4w I
    for (int i = 0; i < w; ++i)
        for (int j = 0; j < w; ++j) {
            int gram = 0;
            for (int a = 0; a < 4; ++a)
                for (int k = 0; k < w; ++k) gram += W[a][i][k] * W[a][j][k];
            require(gram == (i == j ? 4 * w : 0), "summed Gram of the quadruple");
            for (int a = 0; a < 4; ++a)
                for (int b = a + 1; b < 4; ++b) {
                    int ab = 0, ba = 0;
                    for (int k = 0; k < w; ++k) { ab += W[a][i][k] * W[b][j][k]; ba += W[b][i][k] * W[a][j][k]; }
                    require(ab == ba, "quadruple members must be pairwise amicable");
                }
        }
    std::cout << "quadruple of order " << w << ": sign matrices, W1 = W2, pairwise amicable, summed Gram "
              << 4 * w << " I\n";
    return W;
}

// ---------------------------------------------------------------- step 2 (as build.cpp)
int modt(int x) { return ((x % t) + t) % t; }

int array_entry(int r, int c) {
    static int L[outer][outer];
    static bool ready = false;
    if (!ready) {
        const int T[4][t] = {{1, 1, 0, -1, 0, 1, 0, 0, 0, 0, 0, 0, 0},
                             {0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0},
                             {0, 0, 0, 0, 0, 0, 0, 1, 1, -1, 1, -1, -1},
                             {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0}};
        auto X = [&](int k, int i, int j, bool transpose, bool times_R) {
            if (times_R) j = t - 1 - j;
            if (transpose) std::swap(i, j);
            return T[k][modt(j - i)];
        };
        struct Slot { int input; bool tr, R; int sign; };
        const Slot gs[4][4] = {
            {{0, false, false, 1}, {1, false, true, 1}, {2, false, true, 1}, {3, false, true, 1}},
            {{1, false, true, -1}, {0, false, false, 1}, {3, true, true, -1}, {2, true, true, 1}},
            {{2, false, true, -1}, {3, true, true, 1}, {0, false, false, 1}, {1, true, true, -1}},
            {{3, false, true, -1}, {2, true, true, -1}, {1, true, true, 1}, {0, false, false, 1}}};
        const int in_idx[4][4] = {{0, 1, 2, 3}, {1, 0, 3, 2}, {2, 3, 0, 1}, {3, 2, 1, 0}};
        const int in_sgn[4][4] = {{1, 1, 1, 1}, {1, -1, 1, -1}, {1, -1, -1, 1}, {1, 1, -1, -1}};
        for (int r0 = 0; r0 < outer; ++r0)
            for (int c0 = 0; c0 < outer; ++c0) {
                int bi = r0 / t, i = r0 % t, bj = c0 / t, j = c0 % t, entry = 0;
                const Slot& sl = gs[bi][bj];
                for (int v = 0; v < 4; ++v) {
                    int k = in_idx[v][sl.input];
                    int val = sl.sign * in_sgn[v][sl.input] * X(k, i, j, sl.tr, sl.R);
                    if (val == 0) continue;
                    require(entry == 0, "T-sequence supports overlap");
                    entry = (v + 1) * val;
                }
                require(entry != 0, "T-sequence supports do not cover");
                L[r0][c0] = entry;
            }
        ready = true;
    }
    return L[r][c];
}

void check_array_gram() {
    for (int r = 0; r < outer; ++r)
        for (int s = 0; s <= r; ++s) {
            int coef[4][4] = {};
            for (int c = 0; c < outer; ++c) {
                int e = array_entry(r, c), f = array_entry(s, c);
                int a = std::abs(e) - 1, b = std::abs(f) - 1, sign = (e > 0) == (f > 0) ? 1 : -1;
                if (a > b) std::swap(a, b);
                coef[a][b] += sign;
            }
            for (int a = 0; a < 4; ++a)
                for (int b = a; b < 4; ++b)
                    require(coef[a][b] == ((r == s && a == b) ? t : 0), "formal Gram of the order-52 array");
        }
    std::cout << "order-52 array: formal Gram 13 (x1^2 + x2^2 + x3^2 + x4^2) I\n";
}

// ---------------------------------------------------------------- step 3 (as build.cpp)
std::array<std::array<int, 2>, half> pairing(int even_shift, int odd_shift) {
    std::array<std::array<int, 2>, half> p{};
    std::vector<int> seen(outer, 0);
    for (int x = 0; x < t; ++x) {
        p[x] = {x, 2 * t + modt(even_shift - x)};
        p[t + x] = {t + x, 3 * t + modt(odd_shift - x)};
    }
    for (auto& pr : p) { ++seen[pr[0]]; ++seen[pr[1]]; }
    for (int s : seen) require(s == 1, "pairing is not a partition");
    return p;
}

void check_symbolic_blocks() {
    auto rows = pairing(6, 1), cols = pairing(10, 5);
    int even = 0, odd12 = 0;
    for (auto& rp : rows)
        for (auto& cp : cols) {
            int sign = 1, mask = 0;
            for (int i = 0; i < 2; ++i)
                for (int j = 0; j < 2; ++j) {
                    int e = array_entry(rp[i], cp[j]);
                    sign *= e < 0 ? -1 : 1;
                    mask ^= 1 << (std::abs(e) - 1);
                }
            require(sign == -1, "symbolic block with sign product +1");
            require(mask == 0 || mask == 3, "symbolic block with another odd variable set");
            (mask == 0 ? even : odd12)++;
        }
    require(even == 572 && odd12 == 104, "unexpected block counts");
    std::cout << "paired order-52 array: 676 blocks with sign product -1; " << even
              << " with every variable even, " << odd12 << " with x1 and x2 odd\n";
}

void build_paired(const std::array<Mat, 4>& W, const char* sp2_path) {
    const int N = half * w;
    auto rows = pairing(6, 1), cols = pairing(10, 5);
    std::vector<std::string> digits(N, std::string(N, '?'));
    long reflections = 0;
    for (int p = 0; p < half; ++p)
        for (int q = 0; q < half; ++q) {
            int coef[2][2];
            for (int i = 0; i < 2; ++i)
                for (int j = 0; j < 2; ++j) coef[i][j] = array_entry(rows[p][i], cols[q][j]);
            for (int a = 0; a < w; ++a)
                for (int b = 0; b < w; ++b) {
                    int R0 = p * w + a, C0 = q * w + b;
                    int T[2][2], prod = 1;
                    for (int i = 0; i < 2; ++i)
                        for (int j = 0; j < 2; ++j) {
                            int e = coef[i][j];
                            T[i][j] = (e < 0 ? -1 : 1) * W[std::abs(e) - 1][a][b];
                            prod *= T[i][j];
                        }
                    require(prod == -1, "a 2x2 block is not a Hadamard matrix");
                    int P[2][2];
                    for (int i = 0; i < 2; ++i) {
                        P[i][0] = (T[i][0] + T[i][1]) / 2;
                        P[i][1] = (T[i][0] - T[i][1]) / 2;
                    }
                    int swap = P[0][0] == 0 ? 1 : 0;
                    int top = P[0][swap], bottom = P[1][1 - swap];
                    require(std::abs(top) == 1 && std::abs(bottom) == 1 && P[0][1 - swap] == 0 && P[1][swap] == 0,
                            "block is not a signed permutation");
                    if (P[0][0] * P[1][1] - P[0][1] * P[1][0] < 0) ++reflections;
                    digits[R0][C0] = char('0' + 4 * swap + (top < 0 ? 1 : 0) + (bottom < 0 ? 2 : 0));
                }
        }
    std::ofstream out(sp2_path, std::ios::binary);
    require(bool(out), "cannot write " + std::string(sp2_path));
    for (auto& line : digits) out << line << '\n';
    require(bool(out), "write failed");
    std::cout << "paired-block matrix of order " << 2 * N << " (SH(" << N << ", SP2)): all " << long(N) * N
              << " blocks have product -1; " << reflections << " blocks are reflections\n";
}

}  // namespace

int main(int argc, char** argv) {
    try {
        require(argc == 3, "usage: build_sp2_general wt.txt out.sp2");
        auto W = read_quadruple(argv[1]);
        check_array_gram();
        check_symbolic_blocks();
        build_paired(W, argv[2]);
        std::cout << "wrote " << argv[2] << "\n";
    } catch (const std::exception& e) {
        std::cerr << "build_sp2_general: " << e.what() << "\n";
        return 1;
    }
    return 0;
}
