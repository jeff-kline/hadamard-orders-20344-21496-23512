// Stage 3: verification by a separately written checker, generalising verify.cpp of the order-4792 release (doi:10.5281/zenodo.24597897).
//
//   verify_big sp2 shN.sp2                      -- M M^T = N I and (P H2) expansion Hadamard of order 2N
//   verify_big packed H.packed ORDER r0 r1      -- rows r in [r0, r1) against all rows s < r:
//                                                  distance exactly ORDER/2 (H H^T = ORDER I on that slice)
// Splitting [0, ORDER) into slices keeps each run under the CPU budget; together the slices cover
// every unordered pair exactly once.
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <iterator>
#include <stdexcept>
#include <string>
#include <vector>
namespace {
void require(bool ok, const std::string& what) { if (!ok) throw std::runtime_error(what); }
std::vector<unsigned char> slurp(const char* path) {
    std::ifstream in(path, std::ios::binary);
    require(bool(in), "cannot open " + std::string(path));
    return {std::istreambuf_iterator<char>(in), std::istreambuf_iterator<char>()};
}
struct Rows {
    int words;
    std::vector<std::uint64_t> support, negative;
    Rows(int rows, int cols) : words((cols + 63) / 64), support(size_t(rows) * words), negative(size_t(rows) * words) {}
    void set(int r, int c, int v) {
        if (v == 0) return;
        std::uint64_t bit = std::uint64_t(1) << (c % 64);
        support[size_t(r) * words + c / 64] |= bit;
        if (v < 0) negative[size_t(r) * words + c / 64] |= bit;
    }
    long dot(int r, int s) const {
        long d = 0;
        for (int k = 0; k < words; ++k) {
            std::uint64_t both = support[size_t(r) * words + k] & support[size_t(s) * words + k];
            std::uint64_t diff = (negative[size_t(r) * words + k] ^ negative[size_t(s) * words + k]) & both;
            d += __builtin_popcountll(both) - 2 * __builtin_popcountll(diff);
        }
        return d;
    }
};
long check_gram(const Rows& rows, int n, long diagonal, const std::string& name) {
    long pairs = 0;
    for (int r = 0; r < n; ++r)
        for (int s = 0; s <= r; ++s, ++pairs)
            require(rows.dot(r, s) == (r == s ? diagonal : 0), name + ": Gram fails at rows " + std::to_string(r) + ", " + std::to_string(s));
    return pairs;
}
void verify_sp2(const char* path) {
    auto bytes = slurp(path);
    int N = 0;
    while (N < int(bytes.size()) && bytes[N] != '\n') ++N;
    require(bytes.size() == size_t(N) * (N + 1), "sp2 must be N lines of N digits");
    int sp[8][2][2];
    for (int d = 0; d < 8; ++d) {
        int P[2][2] = {{1, 0}, {0, 1}};
        if (d & 4) { P[0][0] = 0; P[0][1] = 1; P[1][0] = 1; P[1][1] = 0; }
        for (int j = 0; j < 2; ++j) { if (d & 1) P[0][j] = -P[0][j]; if (d & 2) P[1][j] = -P[1][j]; }
        for (int i = 0; i < 2; ++i) for (int j = 0; j < 2; ++j) sp[d][i][j] = P[i][j];
    }
    Rows M(2 * N, 2 * N), F(2 * N, 2 * N);
    long blocks = 0;
    for (int r = 0; r < N; ++r) {
        require(bytes[size_t(r) * (N + 1) + N] == '\n', "each line must end with a line feed");
        for (int c = 0; c < N; ++c) {
            unsigned char ch = bytes[size_t(r) * (N + 1) + c];
            require(ch >= '0' && ch <= '7', "digits must be 0..7");
            const auto& P = sp[ch - '0'];
            int prod = 1;
            for (int i = 0; i < 2; ++i)
                for (int j = 0; j < 2; ++j) {
                    M.set(2 * r + i, 2 * c + j, P[i][j]);
                    int T = P[i][0] + (j == 0 ? P[i][1] : -P[i][1]);
                    prod *= T;
                    F.set(2 * r + i, 2 * c + j, T);
                }
            require(prod == -1, "a 2x2 block of the expansion has product other than -1");
            ++blocks;
        }
    }
    long p1 = check_gram(M, 2 * N, N, "SH(N, SP2)");
    long p2 = check_gram(F, 2 * N, 2 * N, "order-2N expansion");
    std::cout << path << ": SH(" << N << ", SP2) verified, M M^T = " << N << " I (" << p1 << " row pairs incl. diagonal); "
              << "expansion Hadamard of order " << 2 * N << " (" << p2 << " row pairs); " << blocks << " blocks with product -1\n";
}
void verify_packed(const char* path, int n, int r0, int r1) {
    const int bytes_per_row = (n + 7) / 8, words = (bytes_per_row + 7) / 8;
    auto bytes = slurp(path);
    require(bytes.size() == size_t(n) * bytes_per_row, "packed size mismatch");
    std::vector<std::uint64_t> rows(size_t(n) * words, 0);
    for (int r = 0; r < n; ++r)
        for (int b = 0; b < bytes_per_row; ++b)
            rows[size_t(r) * words + b / 8] |= std::uint64_t(bytes[size_t(r) * bytes_per_row + b]) << (8 * (b % 8));
    long pairs = 0;
    for (int r = r0; r < r1 && r < n; ++r)
        for (int s = 0; s < r; ++s, ++pairs) {
            int distance = 0;
            const std::uint64_t* a = &rows[size_t(r) * words];
            const std::uint64_t* b = &rows[size_t(s) * words];
            for (int k = 0; k < words; ++k) distance += __builtin_popcountll(a[k] ^ b[k]);
            require(distance == n / 2, "rows " + std::to_string(r) + " and " + std::to_string(s) + " differ in " + std::to_string(distance));
        }
    std::cout << path << ": rows [" << r0 << ", " << r1 << ") x earlier rows: " << pairs << " pairs, each at distance " << n / 2 << "\n";
}
}  // namespace
int main(int argc, char** argv) {
    try {
        require(argc >= 3, "usage: verify_big sp2 F | verify_big packed F ORDER r0 r1");
        std::string mode = argv[1];
        if (mode == "sp2") verify_sp2(argv[2]);
        else { require(argc == 6, "packed needs ORDER r0 r1"); verify_packed(argv[2], std::atoi(argv[3]), std::atoi(argv[4]), std::atoi(argv[5])); }
    } catch (const std::exception& e) {
        std::cerr << "verify_big: " << e.what() << "\n";
        return 1;
    }
    return 0;
}
