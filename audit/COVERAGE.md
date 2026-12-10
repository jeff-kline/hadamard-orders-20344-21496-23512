# What we searched, what we claim, and why (version 0.2.0, 9 December 2026)

## What we claim

- **Built and verified.** Hadamard matrices of orders 20344, 21496 and 23512. Each is rebuilt from the release code and checked on every pair of rows. This is unchanged since version 0.1.0.
- **Theorems.**
  - The Golay-tiled pairing, for every binary Golay number h.
  - The length-7 pairing.
  - Two-equal-member forms of the Miyamoto and Seberry–Yamada families.
  
  The h = 1 case (length 5) was constructed earlier by Kolpakov; see below.
- **Listed orders.** 345 orders 8m, each given by these designs with a Paley conference matrix of order m+1, together with the Williamson-type inputs stated in the table.
  - For these 345 we found no earlier construction in the sources below.
  - That is the whole claim. We do not claim they are new.
- **Listed but not counted.**
  - 104 orders that follow from the released order-12 pairing alone.
  - Orders also reachable by an earlier route, with the route named.
  - One conditional order.

## Why the claim is no stronger

Published tables of least known orders do not reach these sizes:
- Cati and Pasechnik cover odd parts up to 2999.
- The 2026 census covers orders up to 10000.
- No list covers odd parts from 3000 to 99999 completely.

The constructive families and lifting methods are not tabulated at these sizes either. These include Paley's constructions, doubling and other recursions, products, and the Miyamoto, Seberry–Yamada and Yamada–Kiyasu families. We checked each listed order against the routes below, which are the ones we could encode. The literature has many more families and recursive constructions, and nobody has run them all to these sizes.

So priority at these orders is early-stage. It rests on the routes we tested and the places we looked, and both are incomplete.

The record since version 0.1.0 shows this. The first search missed four things:
- a 2026 route through Kumar's quaternary theorem;
- a construction posted by Kolpakov three days before our release;
- a 2020 thesis table that we found only because Kolpakov cites it;
- our own incomplete enumeration.

We expect more of the same and ask readers to report it (see CORRECTIONS.md).

## Constructions tested as earlier routes (every listed order, 9 December 2026)

A listed order is removed from the count if any route below reaches it.
- **Paley and doubling.**
  - Paley's two constructions.
  - Doubling a known matrix of half the order: from the tables below 10^4, from Paley's constructions, from Cooper–Wallis designs with known T-matrix lengths, and from Williamson-type orders.
- **Products.** The Agaian product H(4a), H(4b) → H(8ab).
- **Complex Golay and related rules.**
  - The complex Golay rule of Craigen, Holzmann and Kharaghani.
  - Du and Jiang's complex Golay sums.
  - Craigen's Theorem 6, whose outputs have exponent at least 4, so it cannot reach 8m.
- **Miyamoto's Theorem 7,** C(m+1) and a quaternary Hadamard matrix of order m−1. The quaternary matrix may come from any of:
  - Paley-type conference matrices;
  - Williamson-type quadruples;
  - Zaitsev's online table;
  - Kumar's 2026 Theorem 3, fed by real skew and symmetric conference matrices as well as by Kumar's own quaternary cores.
- **Miyamoto and Seberry–Yamada families.**
  - Miyamoto's Theorem 8.
  - Seberry–Yamada Corollaries 8.13, 8.14 and 8.15 (1992 survey).
  - Corollaries 29(ii) and 40 (1990), with doubling.
- **Yamada–Kiyasu.** The Yamada–Kiyasu constructions.
- **Further conference matrices.**
  - Turyn powers of conference matrices.
  - The conference matrices of orders 46 and 442 (Mathon), 66, 86 (Verma, unchecked), 118 and 226.
- **2026 inputs.**
  - Kolpakov's T-matrices of lengths 127 and 631 with the Cooper–Wallis rule.
  - Kolpakov's negacyclic Paley construction.

**Calibration.** The screen re-finds all 173 orders that version 0.1.0 marked "earlier route".

Several of these rules are applied as stated in secondary sources, not re-derived from the primary paper:
- Seberry–Yamada Corollaries 8.14 and 8.15;
- Miyamoto's Theorem 8;
- the any-quaternary-input form of Miyamoto's Theorem 7.

A misstatement in one of them could hide an earlier route. The code and per-order results are in the sweep workspace, `reviews/ingredient-sweep-2026-12-09`.

## Tables and records compared (9 December 2026)

- Kumar's frontier table and repository, vatskishan03/Hadamard at d885022, all branches and history.
- Kolpakov's repository sashakolpakov/butson_towers at 6e57f67 with its tags, including the ledger `completed-order-inventory-v3.json`, and Hexagon 2611.01070 (v3 read in full, v2 in part, v1 not read).
- Russo and Vincent's repository vxvware/goethals-seidel-challenge at ce16c7f, and hadamards.com.
- The census arXiv:2612.12658 (orders up to 10000), Cati–Pasechnik arXiv:2411.18897 (odd parts up to 2999), Egan et al. 2026, and the Math74 list version 64.
- Pender's thesis, University of Lethbridge 2020, p. 79: 93 orders n(3) with n up to 9989.
- arXiv, Zenodo and Hexagon, titles and abstracts from 20 November to 9 December 2026. Zenodo was also queried for each of the 104 orders added in version 0.2.0 and their odd parts. Kumar's and Russo and Vincent's repositories were searched for every counted order and odd part (working tree; all branches for the added orders); the only hits were incidental numbers in search logs and a Paley prime used for another order.
- GitHub repositories created or pushed since 15 November 2026 that match Hadamard, Williamson, Goethals–Seidel or conference matrix, judged by name and description.

Each repository search was controlled with a known order: 14384 in Kumar's repository and 1416 in Russo and Vincent's. Both were found.

## What we did not search

- aiXiv: its site could not be queried.
- GitHub code search: it failed on the controls, so it counts as not searched.
- The full text of new preprints: only titles and abstracts were read.
- Theses, dissertations and conference proceedings. They were not searched systematically; Pender's thesis was found through a citation.
- The Handbook's Table 1.53, whose full text was not accessible.
- A general web search.

Query log of the 9 December searches: [audit/queries-2026-12-09.tsv](queries-2026-12-09.tsv).
