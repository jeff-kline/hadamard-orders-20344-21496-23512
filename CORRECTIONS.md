# Corrections and versions

## Version 0.2.0 (December 10, 2026 UTC)

Zenodo published version 0.2.0 on December 10, 2026 (UTC); the deposited archive matched the verified GitHub tag. [Version DOI](https://doi.org/10.5281/zenodo.25030329) · [Admission record](ADMISSION.md)

**Correcting the record.** Version 0.1.0 stated that the designs give "337 further orders between 26168 and 799768 that none of the published tables we checked covers and no classical construction we tested reaches". It marked each of them "new design, no other route found". It also stated that "the candidates were all orders 8m below 800000 with m prime and above 2999 that these designs give". Earlier work reaches 19 of the 337 orders, and the enumeration was incomplete. We found both during our own review on 9 December 2026; neither was reported to us. We are correcting the record.

- **Kolpakov.** Kolpakov posted a pairing of the length-5 Cooper–Wallis design with two equal members, which is our Golay-tiled design with h = 1. He applied it with Theorem 1 of the order-4792 paper. His paper "Butson towers and high-rank Hadamard matrices" (Hexagon 2611.01070, version 3, dated 28 November 2026; section "The paired-design construction") lists 12 of our orders as new:
  - 26168, 26968, 42808, 44728, 55288, 66328, 75128, 80728, 82168, 86168, 91288 and 91768.
  
  The h = 1 case of the Golay-tiled pairing and these 12 orders are credited to him. Our general pairing for every binary Golay number h, and the built orders 20344 (h = 10) and 21496 (h = 4), do not depend on this case.
- **Kumar's Theorem 3 with Miyamoto's Theorem 7.** Kumar's Theorem 3 (vatskishan03/Hadamard, `complex-hadamard/CONFERENCE.md`, first committed 22 October 2026) turns a skew Hadamard matrix of order (q+3)/2, for a prime q ≡ 5 (mod 8), into a quaternary Hadamard matrix of order 2(q+2). With Paley's conference matrix of order m+1 and q = (m−5)/2, Miyamoto's Theorem 7 then gives H(8m). This reaches six orders:
  - 102392, 193784, 234488, 303608, 320504 and 591608.
  
  The skew inputs are of orders 3200, 6056, 7328, 9488, 10016 and 18488, from Paley's construction or the 2025 Đoković–Seberry census, by doubling. Our screen used Miyamoto's theorem with other quaternary inputs but not this one.
- **Pender.** Pender's thesis (Balanced Group Matrices: Theory and Applications, University of Lethbridge, 2020, p. 79) lists 5171(3), a Hadamard matrix of order 8 · 5171 = 41368, among its new orders. Order 41368 is credited to Pender.
- **Incomplete enumeration.** The candidate enumeration did not produce every order that these designs give with the stated widths:
  - The length-13 design was never combined with Turyn's widths.
  - The length-7 design was never combined with the Miyamoto or Seberry–Yamada widths.
  - The order-12 pairing with Turyn's widths stopped at m < 10000.
  - One Golay-tiled order was missed: h = 2080, width 3.
  
  Version 0.2.0 adds 104 orders. 27 come from the paper's designs and are counted: 60824, 85496, 109432, 122872, 141656, 144376, 239576, 292216, 297592, 308344, 324472, 364792, 398744, 399416, 423704, 485752, 552952, 593272, 604024, 609656, 642104, 678296, 683288, 710744, 712664, 729464 and 784376. 77 follow from the released order-12 pairing and are listed but not counted, as before.

Affected:
- The 19 rows above remain in `audit/orders.tsv` with their v0.1.0 status replaced by the earlier work.
- Each counted row now reads "no earlier construction found", with the searched sources in `audit/COVERAGE.md`, instead of "new design, no other route found".
- The counted list changes from 337 to 345 orders: 337 − 19 + 27.

Unchanged: the three built matrices and their certificates, the pairing theorems, the transfer construction and the tag and archive of version 0.1.0.

Six further orders given by the designs are not listed, because their Williamson-type inputs rest on statements we could not confirm:
- 83192 uses Seberry–Yamada Corollary 8.8(i), which fails as printed.
- 278456, 344504, 420536, 508856 and 664376 use a symmetric BH((q−1)/2, 4) form of Miyamoto's construction. That form is attributed in Egan et al. 2026, and we did not find it in Miyamoto's paper.

## Version 0.1.0

Version 0.1.0 is the first edition. Zenodo published it on December 1, 2026 (UTC). The deposited archive matched the verified GitHub tag. [Version DOI](https://doi.org/10.5281/zenodo.24704891) · [Admission record](ADMISSION.md)

Please report corrections through the repository's issue tracker. Identify the version, the affected claim and a source or reproducible calculation. An earlier construction at any of the three built orders, or of the Golay-tiled pairing, warrants a dated priority correction. An earlier construction at a listed order warrants removing it from the list. An error in a construction or certificate warrants a correction or withdrawal that names the affected orders. A later edition will identify the version it supersedes. Archived editions retain their original contents. [Issue tracker](https://github.com/jeff-kline/hadamard-orders-20344-21496-23512/issues)
