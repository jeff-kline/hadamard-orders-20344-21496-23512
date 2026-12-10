# Release record

Current verdict: ADMITTED

## Version 0.2.0 (admitted December 10, 2026 UTC)

Version 0.2.0 was archived and admitted on December 10, 2026 (UTC). Admission records the project's release decision. Independent expert peer review and external correctness certification remain outstanding. [Version DOI](https://doi.org/10.5281/zenodo.25030329) · [All versions](https://doi.org/10.5281/zenodo.24704890)

Version 0.2.0 corrects the list of further orders and completes it. Earlier work reaches 19 of the 337 orders that version 0.1.0 counted:
- 12 from Kolpakov's paired length-5 design (Hexagon 2611.01070, version 3, 28 November 2026);
- six by Kumar's Theorem 3 with Miyamoto's Theorem 7;
- 41368 from Pender's 2020 thesis.

The enumeration also missed 27 counted orders and 77 orders that follow from the order-12 pairing. The counted list is now 345 orders. We found these problems in our own review; none was reported. The three built matrices, the pairing theorems, the transfer construction and their certificates are unchanged. The author chose to release the corrections and the completed list together as one version.

| Gate | Status | Evidence |
|---|---|---|
| P1 · Attribution and priority | PASS for the corrected statements, with the scope stated | On 9 December 2026 every listed order was rescreened against the routes in [audit/COVERAGE.md](audit/COVERAGE.md). The orders were compared with Kumar's, Kolpakov's and Russo and Vincent's repositories (controls found), Cati–Pasechnik and Pender's list, and arXiv, Zenodo and Hexagon were searched by title and abstract. NOT PERFORMED: aiXiv (site not queryable); GitHub code search (failed on its controls); full texts of new preprints; theses beyond Pender's; a general web search. The claim for the 345 orders is limited to "no earlier construction found" in those sources. |
| A1 · Claims and verification | PASS | The abstract, introduction, *Further orders*, the search section, the end-of-paper correction, the README, CORRECTIONS.md, CITATION.cff and audit/orders.tsv give the same counts (345 counted, 19 credited, 104 in the order-12 group) and the same credits. A process-separated claims audit recomputed every count from audit/orders.tsv and found no blocking discrepancy; its corrections were applied. The release audit passed in the candidate, archived and admitted states. |
| R1 · Reproduction and archive | PASS | `make verify` rebuilt the three matrices and checked every row pair. The annotated tag `v0.2.0` (object `910dbdface1a3502e593ad890cbbdbad2cf515fe`) fixes commit `5a504a64611da561f8e459a2260f8f66646d6edc`. Zenodo's archive (record 25030329, 403274 bytes, SHA-256 `d146e001f1310e12e58b7ec753626c25e2e0f9e287194aa8f00203c18ea068ad`) is byte-identical to both pre-release GitHub downloads of the tag, with all 30 manifest entries verified. [GitHub Release](https://github.com/jeff-kline/hadamard-orders-20344-21496-23512/releases/tag/v0.2.0) · [Archive verification](VERIFICATION.md#archive-verification) |

The permanent archive preserves the candidate wording as tagged; the repository's reading copy adds the version DOI to the title page. The 345 counted orders rest on the theorems and on the searches listed in audit/COVERAGE.md; aiXiv and GitHub code search were not performed, and an earlier construction in an unexamined source could change the priority assessment. The title page is dated December 9, 2026 (local time); Zenodo dates the record December 10, 2026 (UTC). Site entry update deferred by the author.

## Version 0.1.0

Version 0.1.0 of *Hadamard matrices of orders 20344, 21496 and 23512 from paired Cooper–Wallis designs* was archived and admitted on December 1, 2026 (UTC). Admission records the project's release decision. Independent expert peer review and external correctness certification remain outstanding. [Research standard](https://jeff-kline.github.io/posts/research-program/index.html) · [Version DOI](https://doi.org/10.5281/zenodo.24704891) · [All versions](https://doi.org/10.5281/zenodo.24704890)

| Gate | Result | Evidence |
|---|---|---|
| P1 · Attribution and priority | PASS | Searches on November 27 and 30 and a rescan on December 1 (UTC) found no earlier construction of the three built orders or of the Golay-tiled pairing; the length-7 pairing was not searched separately. A rescreen against the classical routes in Kumar's table removed 173 of 603 candidate orders and set aside 90 more. Kumar's observation of the equal members is credited. [Prior art](audit/PRIOR-ART.md) |
| A1 · Claims and verification | PASS | Process-separated reviews checked the proofs, the claims on every surface (two rounds), the citations and the packaging; their findings were applied. `make verify` rebuilt all three matrices from the source, matched 17 pinned SHA-256 digests and checked every row pair. [Paper](paper/main.pdf) · [Verification](VERIFICATION.md) · [Review ledger](audit/LEDGER.md) |
| R1 · Reproduction and archive | PASS | The annotated tag `v0.1.0` (object `774a669e512fc3104a9470de641afe8ad8323b93`) fixes commit `6c6396ea707a822595367ee772e16858727e6364`. Zenodo's public archive matches both pre-release GitHub downloads byte for byte, with all 28 manifest entries verified. [GitHub Release](https://github.com/jeff-kline/hadamard-orders-20344-21496-23512/releases/tag/v0.1.0) · [Archive verification](VERIFICATION.md#archive-verification) |

The permanent archive preserves the manuscript and release-candidate wording as tagged. The repository's reading copy adds the version DOI to the title page. The 337 further orders of version 0.1.0 rest on the theorem and on comparisons with the published tables and classical routes; only some were searched individually. An earlier construction in an unexamined source could change the priority assessment. [Correction policy](CORRECTIONS.md)
