# Verifying orders 20344, 21496 and 23512

**Draft.** Run `make verify PY=/path/to/python3` in the root of an extracted copy. You need:

- GNU Make;
- a C++17 compiler (GCC or Clang);
- Python 3 with numpy;
- shasum or sha256sum, and standard shell tools.

Everything compiles and runs offline. `make verify-quick` runs every step except the full row Gram of the three large matrices. Run `make paper` separately to rebuild the paper with pdfLaTeX. The default `CXXFLAGS` is `-O3 -march=native`. If a compiler rejects `-march=native`, pass `CXXFLAGS=-O3`. The outputs do not depend on this flag, only the run time does.

The repository ships no certificate files, only text sources. `verify.sh` rebuilds every certificate into `build/verify/` and compares its SHA-256 with the value pinned in the script. It prints a `MATCH` line for each comparison. These digests identify the bytes of the original computation. The separately written checker then verifies the rebuilt paired matrices and, in `make verify`, every pair of rows of the three rebuilt Hadamard matrices.

Every process runs on one thread under a 60-second CPU limit (`ulimit -t 60` in `verify.sh`). The two longest steps are split to fit. Theorem 1 runs in three or four pieces, whose outputs are joined in order before hashing. The Gram check runs in six or seven row slices, which together cover every unordered pair exactly once. A run leaves about 190 MB in `build/verify/`.

## Pinned SHA-256 of the rebuilt files

All files are uncompressed.

| File | Bytes | SHA-256 |
|---|---:|---|
| `H20344.packed` | 51734792 | `961a4d6444cfd3ac44809cf4deb4c7164cb3fe8896a8ea1780fbdcc51db3f4d8` |
| `H21496.packed` | 57759752 | `73f7edabdb079c87c805309b3e6540ab888341cf9943d0e475d24112d406cb94` |
| `H23512.packed` | 69101768 | `1413ba37919ce1855b313b62701c4a655279abd5439d4216845131982c0ef50c` |
| `sh2542.sp2` | 6464306 | `271348cbf82c66ac27b74eeac8da0300ea6cc73412886d8d6aab722a065ee650` |
| `sh2686.sp2` | 7217282 | `e6566b63775813896e5e62781906e327ce7f2181a9e11bda57a5f25c2b23938c` |
| `sh2938.sp2` | 8634782 | `2fb1ea4aa8bac9cb478435615f66997a55e75ac88c8ca151325ec5a9dc194e98` |
| `wt113.txt` | 51725 | `6d1856c4ac2e257483933833b563aad667e9cc97b969300850c31a60047fb0f8` |
| `sh598.sp2` (order-4792 release, from `evidence/wt23.txt`) | 358202 | `a7e2e4ce8b817cb281c8cd95268939d64242177e78923714134c66ac508ce217` |
| control `sh10.sp2` / `H88.packed` | | `347961d05cd90c3efd3b0cbbafdab6b1143e38e0735052fc0fcc741e1b2dff31` / `fc2394c89d33aff851d93f133886f7f028cddd873ef06cee7245a71b4419a3cb` |
| control `sh18.sp2` / `H152.packed` | | `185d03968a4ed3a12a248d081100fe048774638cedcfe847220ff20bc5ad344d` / `2aa4d1004020e9db84e069a056ae7b517622ee34a68abf6129e8ad899b40c414` |
| control `sh66.sp2` / `H536.packed` | | `65fce8518160c55a0a31d9b3f4617129829006b55ad548a144478a86d2f33180` / `5c0fc0d5be85f1ff0b2765f6b2aa52953795d7c0d293535306473b5e9e8fd4dc` |
| control `sh70.sp2` / `H568.packed` | | `b77381db45e1e797527a9309d664126f7f15d836bd147329d9d3cc520112dedb` / `de465204bfd71fb3e3fea86da31dc50a4fa33d423c47c405da679ec1337c9e6e` |

The input `evidence/wt23.txt` is pinned too (`cb189495d3b4feb7a491ba6c4cad6ed84ed0f7544b7ff7484d101ee4268f6a2e`).

A matrix of order $8m$ is stored as $8m$ rows of $m$ bytes, so the rows have 2543, 2687 and 2939 bytes. Read each byte from its most significant bit to its least significant bit, taking 0 as +1 and 1 as −1. A file `shN.sp2` holds $N$ lines of $N$ digits 0–7. Each digit is a signed $2\times2$ permutation matrix $P$, and the paired Hadamard matrix of order $2N$ has the tile $PH_2$ there. This is the encoding of the order-4792 release.

## Construction

| Order | Paired matrix | Builder | Theorem 1 |
|---|---|---|---|
| 20344 | $SH(2542,SP_2)$: Golay-tiled design with $h=10$, $t=41$; Turyn's quadruple with $q=61$, $w=31$ | `evidence/build_sp2_golay.py 10 61` | skew Paley core, $m=2543$ |
| 21496 | $SH(2686,SP_2)$: Golay-tiled design with $h=4$, $t=17$; Turyn's quadruple with $q=157$, $w=79$ | `evidence/build_sp2_golay.py 4 157` | skew Paley core, $m=2687$ |
| 23512 | $SH(2938,SP_2)$: length-13 design of the order-4792 release; Miyamoto's quadruple of order 113 with $X_3=X_4$ | `evidence/wt_miyamoto.py 113 13`, then `evidence/build_sp2_general.cpp` | skew Paley core, $m=2939$ |

Each builder checks its own inputs and output.

- **`build_sp2_golay.py`** checks:
  - the T-matrix identities and every identity of $OD(4t;t,t,t,t)$;
  - the Williamson relations: sign matrices, pairwise amicable, summed Gram $4wI$, two equal members;
  - that every one of the $N^2$ two-by-two cells has entry product −1.
- **`wt_miyamoto.py`** checks every hypothesis of Seberry and Yamada's Lemma 8.6 and every Williamson-type condition exactly.
- **`build_sp2_general.cpp`** checks the quadruple, the formal Gram of the order-52 array, the 676 symbolic blocks, and then every cell.
- **`theorem_stream.cpp`** re-checks every structural requirement of Theorem 1:
  - complementary supports;
  - constant strand sums;
  - the border sign matrices;
  - that the result is a sign matrix.

Sources in `evidence/`:

| File | Role |
|---|---|
| `build_sp2_golay.py` | builds $SH(2tw,SP_2)$ from the Golay-tiled design; $q=1$ selects width 1 |
| `cw_design.py` | Cooper–Wallis designs, Golay pairs (Turyn's product is the fallback after doubling), the cell check |
| `turyn_williamson.py` | arithmetic in $GF(q^2)$ and Turyn's quadruple |
| `check_designs.py` | formal design checks and negative controls |
| `wt_miyamoto.py` | Miyamoto's quadruple of order 113 |
| `wt_seberry_yamada.py` | Seberry–Yamada Cor. 8.7 and 8.9 with two equal members |
| `build_sp2_general.cpp` | substitution into the length-13 design |
| `theorem_stream.cpp` | Theorem 1 of the order-4792 release, streamed; optional `part parts` arguments split the run |
| `verify_big.cpp` | the separately written checker |
| `wt23.txt` | the order-23 input of the order-4792 release |

## Agreement with the original computation

The pinned digests are those of the files from the original computation. The builders in `evidence/` reproduced each of them byte for byte:

- the six certificate files;
- `wt113.txt`;
- `sh598.sp2` of the order-4792 release;
- the control files `sh70.sp2` and `H568.packed`;
- the width-1 controls.

Before it was adopted, the split Theorem 1 run reproduced `H568.packed` and `H20344.packed` from three pieces.

## Direct certificate check

The checker `verify_big packed` reads a rebuilt matrix after its SHA-256 has matched. It compares every unordered pair of rows using XOR and population count, and it requires the distance to be exactly half the order. It takes no design parameters or mathematical tables. `verify_big sp2` checks three things for each rebuilt paired matrix: $MM^{\mathsf T}=NI$; its expansion is Hadamard of order $2N$; and every block has product −1.

```text
PASS order=20344 pairs=206928996 distance=10172
PASS order=21496 pairs=231028260 distance=10748
PASS order=23512 pairs=276395316 distance=11756
```

## Design checks and controls

- **Golay-tiled design**, checked formally. Identify $x_2=x_3$ and pair $(0,x)\leftrightarrow(3,x)$ and $(1,x)\leftrightarrow(2,x+1)$ on rows and columns. Then every cell has each class of variables an even number of times, and its signs multiply to −1. This was checked for $h=1,2,4,8,10,16,20,26,32,40$, designs of order 20 to 644. The check also covers every OD identity and the alternation of the interleaved pair.
- **Length-7 design.** Take $T=(\texttt{++-00+0},\texttt{000+000},\texttt{0000+00},\texttt{000000+})$, identify $x_1=x_2$, and use the explicit row and column pairing in `check_designs.py`. All 196 cells pass.
- **Negative controls.** All were rejected:
  - the Golay-tiled pairing without $x_2=x_3$, at $h=1$ and $h=10$;
  - the plain length-10 Golay pair, which is not interleaved, under all four shifts;
  - the length-7 pairing without $x_1=x_2$;
  - the length-7 pairing with two column partners swapped.
- **Two equal members.** Seberry–Yamada Cor. 8.7 at widths 7, 11, 15, 19 and 39, and Cor. 8.9 at width 11, give $X_3=X_4$ exactly.
- **End to end at small orders.** Width 1 ($W_i=[1]$) gives $H(88)$, $H(152)$ and $H(536)$ at $h=1$, 2 and 8. Turyn's $q=13$ at $h=1$ gives $H(568)$. Each was built, its hash matched, and every pair of rows checked.
- **Corruptions.** All were rejected:
  - one pair of $U_3$ flipped (Seberry–Yamada, $q=13$);
  - the $X_1$ border sign changed (Seberry–Yamada, $q=13$);
  - $H$ corrupted (Miyamoto, $q=113$);
  - the $X_1$ corner corrupted (Miyamoto, $q=113$);
  - one byte of $H(152)$ overwritten: rows 52 and 0 then differed in 77 places;
  - one digit of $SH(18,SP_2)$ changed: the check failed at rows 6 and 1.

## Run record

The full `make verify` passed on November 30, 2026, from the text sources alone, on one core of an Intel Core i9-9880H (x86-64, macOS). The toolchain was Apple clang 21.0.0 with `-O3 -march=native`, and Python 3.9.6 with numpy 2.0.2.

- It rebuilt every file in the table above, and all 17 digests matched.
- The row Gram passed for all three matrices: 206,928,996, 231,028,260 and 276,395,316 row pairs, each at distance half the order.
- All six corruptions were rejected, and the run ended with `ALL CHECKS PASSED (full)`.
- The 62 timed processes used 478.0 CPU seconds in total; the largest took 20.8 s (the build of $SH(2686,SP_2)$).

`make verify-quick` also passed (235.4 CPU seconds over 43 processes).

## Version 0.2.0

Version 0.2.0 corrects the list of further orders and completes it; no matrix, certificate, design or proof changed. On 2026-12-09 `make verify` (full) rebuilt the three matrices, matched every pinned SHA-256 digest, checked every row pair and printed "ALL CHECKS PASSED (full)" (456.7 CPU seconds over 62 timed processes). `make paper` builds the eight-page reading copy deterministically. The tagged candidate had SHA-256 `40e433bc38b21c0943b3a86695c34b9720d17f71a924dc02ce8315a6c4ac5eda`; the living reading copy, which adds the version DOI to the title page, has SHA-256 `485891033231e8ae7722064d65ae19d2444a0b6071dfb180c4294f7a52053564`; all fonts are Type 1. The order table and the search record are `audit/orders.tsv`, `audit/COVERAGE.md` and `audit/queries-2026-12-09.tsv`. The sections below record version 0.1.0.

## Reading copy

`make paper` with pdfTeX 3.141592653-2.6-1.40.22 (TeX Live 2021) builds `paper/main.pdf` twice with identical bytes: 7 pages, all fonts Type 1, text layer checked, pages inspected. SHA-256 of `paper/main.pdf`: `708ba3cd7102e7a6ce91dfbc43494654e94fc7ee9bcc48be674d294d88616f19`. The Makefile sets `SOURCE_DATE_EPOCH` to 2026-11-30 00:00 UTC.

## Archive verification

Version 0.2.0: the annotated tag `v0.2.0` (object `910dbdface1a3502e593ad890cbbdbad2cf515fe`) points to commit `5a504a64611da561f8e459a2260f8f66646d6edc`. Two downloads of the GitHub API tag zipball taken before the release were identical (403274 bytes, SHA-256 `d146e001f1310e12e58b7ec753626c25e2e0f9e287194aa8f00203c18ea068ad`). Zenodo record 25030329 (DOI 10.5281/zenodo.25030329, published December 10, 2026 UTC) holds `jeff-kline/hadamard-orders-20344-21496-23512-v0.2.0.zip`, MD5 `c7607f0f8c1e7f459c2a585800a52468`, whose download has the same SHA-256; all 30 manifest entries verify inside it. Two `git archive` builds of the tag were identical (SHA-256 `86c9f6aba6a10024cb14d160ab7faf946c84cfc34dbd1a8d1865b0c23db64b47`), a secondary check only.

Version 0.1.0: the annotated tag `v0.1.0` (object `774a669e512fc3104a9470de641afe8ad8323b93`) points to commit `6c6396ea707a822595367ee772e16858727e6364`. Two downloads of the GitHub API tag zipball taken before the release matched the public Zenodo file `jeff-kline/hadamard-orders-20344-21496-23512-v0.1.0.zip` (record 24704891, version DOI 10.5281/zenodo.24704891, concept DOI 10.5281/zenodo.24704890) byte for byte. Each contains 379,409 bytes with SHA-256 `fb6a3a1f6a3af882dd95567ba508012245c3ecec8d9fa588a0b22093a7fa4d29`. The downloaded file matched Zenodo's MD5 `b0fa58f8d5ea89070638b33b31b7b609` and passed all 28 internal manifest entries. A local Git archive of the same tag reproduced SHA-256 `7a715577f1a25929a1b8eb714d3247ca74dfa37fdf9ed7072f6e89ef2a2cf6e2` on two builds.
