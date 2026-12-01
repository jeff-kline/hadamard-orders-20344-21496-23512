# Hadamard matrices of orders 20344, 21496 and 23512 from paired Cooper–Wallis designs

Jeffery Kline

**Status: version 0.1.0 admitted December 1, 2026 (UTC).** [Tag v0.1.0](https://github.com/jeff-kline/hadamard-orders-20344-21496-23512/tree/v0.1.0) · [Version DOI](https://doi.org/10.5281/zenodo.24704891) · [All versions](https://doi.org/10.5281/zenodo.24704890) · [Release record](ADMISSION.md)

Admission records the checks completed under Kline's research standard. Independent expert peer review remains outstanding. [Paper](paper/main.pdf) · [TeX source](paper/main.tex)

A Hadamard matrix of order $8m$ can be built from a conference matrix of order $m+1$ and a Hadamard matrix of order $2(m-1)$ whose rows and columns pair into two-by-two Hadamard blocks. We supply such paired matrices from Cooper–Wallis designs. For every binary Golay number $h$, the design of length $t=4h+1$ built from an interleaved Golay pair (we call these designs Golay-tiled) has one pairing of rows and columns that makes every two-by-two cell Hadamard once two of its four variables are set equal. Substituting a Williamson-type quadruple of odd order $w$ with two equal members gives a paired Hadamard matrix of order $4tw$. The quadruples of Turyn, Miyamoto and Seberry–Yamada can be taken with two equal members. We construct Hadamard matrices of orders $20344=8\cdot2543$ and $21496=8\cdot2687$ from the Golay-tiled designs, and of order $23512=8\cdot2939$ from Miyamoto's quadruple of order 113 in the length-13 design of the order-4792 paper, and we verify every pair of rows. Kumar's 2026 frontier table lists all three among the 28 odd parts below 3000 for which no Hadamard matrix of order $8n$ was known. The same designs give 337 further orders between 26168 and 799768 that none of the published tables we checked covers and no classical construction we tested reaches. Below 10000 they give 174 orders, all previously known.

## What is new

The order-4792 paper turned a conference matrix and a paired Hadamard matrix into a larger Hadamard matrix, and gave a pairing of the length-13 Cooper–Wallis design. The order-15896 paper gave a pairing of the length-3 design that works for every Williamson-type quadruple. [Order-4792 paper](https://doi.org/10.5281/zenodo.24597897) · [Order-15896 paper](https://doi.org/10.5281/zenodo.24615122)

- **Principal result.** Hadamard matrices of orders 20344, 21496 and 23512, each rebuilt from the release code, pinned by its SHA-256 hash, and checked on every pair of rows. Kumar's pinned frontier table lists the odd parts 2543, 2687 and 2939 among those $n$ for which no Hadamard matrix of order $8n$ was known (least known exponent 4 in orders $2^k n$); these matrices lower the exponent to 3. These are three of the 28 odd parts $n\le2999$ that Kumar's table leaves open at order $8n$; Kolpakov's repository lists all three orders as open targets.
- **Golay-tiled designs.** For every binary Golay number $h$, one fixed pairing tiles the Cooper–Wallis design of length $4h+1$ after the identification $x_2=x_3$. With a Williamson-type quadruple of odd order $w$ having two equal members, it gives a paired Hadamard matrix of order $4(4h+1)w$; with a conference matrix of order $2(4h+1)w+2$, a Hadamard matrix of order $8(2(4h+1)w+1)$.
- **New inputs for the paired designs.** Miyamoto's Williamson-type matrices of prime-power order $q\equiv1\pmod4$, when $(q-1)/2$ is the order of a symmetric Hadamard matrix, and Seberry and Yamada's of orders $q+2$ and $2q+1$ can be taken with two equal members, so the Golay-tiled and length-13 designs accept them. Kumar had already observed the equal members in all three families; using them in paired designs is new here.
- **337 further orders** from these designs, with the Williamson-type quadruple taken from Turyn's, Miyamoto's or Seberry and Yamada's family. None of the published tables we checked covers them, and no classical construction we tested reaches them, including Craigen–Holzmann–Kharaghani's complex Golay rule and Miyamoto's quaternary theorem. They are listed with their inputs; we did not search for each one individually. A further 27 orders follow from the released order-12 pairing of the order-15896 paper and are listed separately. 62 more are also reachable through Miyamoto's theorem, 61 with Zaitsev's quaternary matrices of order $18k$ and one with Kumar's conference matrix of order 118.

Not new: Cooper and Wallis's designs and the length-1 (Williamson) case, the Williamson-type families of Turyn, Miyamoto and Seberry–Yamada and Kumar's observation that the latter two have two equal members, Golay pairs, Paley's conference matrices, and the transfer theorem and the length-3 and length-13 pairings of our earlier papers. The paper also gives a pairing of a length-7 design; we did not search separately for earlier statements of it. Priority is bounded to the dated search. [Prior-art record](audit/PRIOR-ART.md)

## Earlier work

- Cooper and Wallis built orthogonal designs of order $4t$ from T-matrices of length $t$; Turyn showed that Golay pairs of length $h$ give T-matrices of length $4h+1$. [Cooper and Wallis](https://doi.org/10.1017/S0004972700045019)
- Turyn gave Williamson-type quadruples of order $(q+1)/2$ for every prime power $q\equiv1\pmod4$, with two equal members. Miyamoto gave Williamson-type matrices of order $q$ from a symmetric Hadamard matrix of order $(q-1)/2$, and Seberry and Yamada stated families of orders $q+2$ and $2q+1$.
- Kumar's 2026 frontier table lists the odd $n\le2999$ for which no Hadamard matrix of order $4n$ is known. For 28 of them the least known order $2^m n$ has $m\ge4$, so order $8n$ is open as well; 2543, 2687 and 2939 are among the 28. [Kumar's pinned frontier](https://github.com/vatskishan03/Hadamard/blob/d885022144ba6bf4efa8315e14871a3736947527/FRONTIER.md#L58-L62)

## Three orders

Each order is $8m$ with $m$ a prime congruent to 3 modulo 4, so Paley's construction supplies a skew-symmetric conference matrix of order $m+1$, and Theorem 1 of the order-4792 paper applies to the paired input. [Paper, Section 4](paper/main.pdf)

| Hadamard order | $m$ | Design | Williamson-type quadruple | Row pairs checked |
|---:|---:|---|---|---:|
| 20344 | 2543 | Golay-tiled, $h=10$, $t=41$ | Turyn, $q=61$, order 31 | 206,928,996 |
| 21496 | 2687 | Golay-tiled, $h=4$, $t=17$ | Turyn, $q=157$, order 79 | 231,028,260 |
| 23512 | 2939 | length 13 | Miyamoto, $q=113$ | 276,395,316 |

## Further orders

The Golay-tiled, length-7 and length-13 designs, with a Paley conference matrix, give 337 further orders between 26168 and 799768. The candidates were all orders $8m$ below 800000 with $m$ prime and above 2999 that these designs give, together with the outputs of the released order-12 pairing. We removed every candidate reached by a classical route: Paley's constructions, doubling of a known Hadamard matrix of half the order (including Cooper and Wallis's construction with known T-matrix lengths), the Agaian product, Craigen, Holzmann and Kharaghani's complex Golay rule, and Miyamoto's Theorem 7 with a classical quaternary input. Together these routes reach none of the 28 odd parts that Kumar's table leaves open at order $8n$. All 337 orders have odd part above 2999, beyond the published tables of least known powers of two. [All candidates with inputs and status](audit/orders.tsv)

| Width source | Orders from $10^4$ to $10^5$ | Orders from $10^5$ to 800000 |
|---|---:|---:|
| Turyn | 33 | 245 |
| Miyamoto | 3 | 47 |
| Seberry–Yamada | 0 | 9 |

The smallest are 26168, 26392, 26968, 28568, 29048, 32152, 34616, 39992, 41368 and 42808. Three groups are listed but not counted:
- 27 orders that follow from the released order-12 pairing alone, among them 57080, whose skew conference matrix of order 7136 comes from Wallis's products rather than Paley's.
- 62 orders also reachable through Miyamoto's theorem: 61 with Zaitsev's quaternary matrices of order $18k$, one with Kumar's conference matrix of order 118.
- 571832, which needs Verma's conference matrix of order 86 ([arXiv:2610.08893](https://arxiv.org/abs/2610.08893)), which we did not check.

Each counted order needs $2tw+1$ to be prime. Whether infinitely many such orders arise depends on primes in these sequences and is open.

## Orders below 10000

The paired designs reach 174 orders below 10000, all previously known. [The 174 orders](audit/orders-below-10000.tsv)

They give only orders 8·odd, and the only open order of that form below 10000 on the Math74 list (version 64), 5752, would need $tw=359$. Since 359 is prime, that needs either the design length 359, which is not available, or length 1 with a Williamson-type quadruple of order 359, which none of our width sources supplies.

## Search for earlier constructions

On November 27 and 30, 2026 we compared the orders with the published tables of known orders (Egan et al., Math74, Cati and Pasechnik, Kumar, and Djoković's supplements to Handbook Table 1.53); none of them records a construction of the three built orders or of the 337 counted orders. The full text of the Handbook table was not openly accessible. We also searched arXiv, Zenodo and GitHub, and read Kumar's and Kolpakov's repositories and Zaitsev's online table, for the three built orders and 15 candidates from Miyamoto widths (47896, 58456, 72344, 82648, 89912, 94616, 99928, 101912, 105464, 109528, 111256, 117784, 119128, 126872 and 127256; 47896 was later removed by the classical screen). Nothing indexed at the time of writing constructs any of them. Kolpakov's repository lists 20344, 21496 and 23512 as targets, without witnesses. The other orders were compared with the tables and the classical routes only. This field changes daily and search indices are incomplete, so these statements describe what we found, not a certainty. [Prior-art record](audit/PRIOR-ART.md)

## Rebuild and verify

The release ships no matrix files; every matrix is rebuilt from the source. Run `make verify PY=/path/to/python3` with a C++17 compiler, GNU Make, a POSIX shell with `cmp` and `dd`, `shasum` or `sha256sum`, and Python 3 with NumPy; `PY` is required. Each step runs on one core under a 60-second CPU limit (`ulimit -t 60`), and the full run takes about ten minutes of CPU time. It rebuilds the three paired inputs and the three packed matrices from the source, compares each with the SHA-256 hash pinned in `verify.sh` and `VERIFICATION.md`, checks the designs formally, and passes the rebuilt matrices to the separately written row-pair verifier in slices. Use `CXXFLAGS=-O3` if your compiler rejects `-march=native`. `make verify-quick` skips the full row-pair check. Run `make paper` with pdfLaTeX to typeset the paper. Appendix B of the paper gives the packed format. [Verification record](VERIFICATION.md) · [Evidence](evidence/)

## Role of AI

AI assisted the derivations, the computer verification, the literature search and the exposition under the author's direction. Process-separated AI reviews checked the proofs and certificates; they are not independent expert peer review, and no independent human expert has examined the proofs. The release repository records the sources, the reviews and their dispositions. [Attribution and review ledger](audit/LEDGER.md)

[Citation](CITATION.cff) · [Corrections](CORRECTIONS.md) · [License](LICENSE)
