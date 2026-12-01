# Release record

Current verdict: ADMITTED

Version 0.1.0 of *Hadamard matrices of orders 20344, 21496 and 23512 from paired Cooper–Wallis designs* was archived and admitted on December 1, 2026 (UTC). Admission records the project's release decision. Independent expert peer review and external correctness certification remain outstanding. [Research standard](https://jeff-kline.github.io/posts/research-program/index.html) · [Version DOI](https://doi.org/10.5281/zenodo.24704891) · [All versions](https://doi.org/10.5281/zenodo.24704890)

| Gate | Result | Evidence |
|---|---|---|
| P1 · Attribution and priority | PASS | Searches on November 27 and 30 and a rescan on December 1 (UTC) found no earlier construction of the three built orders or of the Golay-tiled pairing; the length-7 pairing was not searched separately. A rescreen against the classical routes in Kumar's table removed 173 of 603 candidate orders and set aside 90 more. Kumar's observation of the equal members is credited. [Prior art](audit/PRIOR-ART.md) |
| A1 · Claims and verification | PASS | Process-separated reviews checked the proofs, the claims on every surface (two rounds), the citations and the packaging; their findings were applied. `make verify` rebuilt all three matrices from the source, matched 17 pinned SHA-256 digests and checked every row pair. [Paper](paper/main.pdf) · [Verification](VERIFICATION.md) · [Review ledger](audit/LEDGER.md) |
| R1 · Reproduction and archive | PASS | The annotated tag `v0.1.0` (object `774a669e512fc3104a9470de641afe8ad8323b93`) fixes commit `6c6396ea707a822595367ee772e16858727e6364`. Zenodo's public archive matches both pre-release GitHub downloads byte for byte, with all 28 manifest entries verified. [GitHub Release](https://github.com/jeff-kline/hadamard-orders-20344-21496-23512/releases/tag/v0.1.0) · [Archive verification](VERIFICATION.md#archive-verification) |

The permanent archive preserves the manuscript and release-candidate wording as tagged. The repository's reading copy adds the version DOI to the title page. The 337 further orders rest on the theorem and on comparisons with the published tables and classical routes; only some were searched individually. An earlier construction in an unexamined source could change the priority assessment. [Correction policy](CORRECTIONS.md)
