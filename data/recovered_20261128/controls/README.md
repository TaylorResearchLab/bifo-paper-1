# Recovered C4 pathway controls

These aggregate tables come from the C4 Notch and MAPK controls at analysis commit `0d18047c67d764cde82f47e738f63838eb014f68`. The manifest preserves exact original Git blob identifiers and SHA-256 hashes. The distributed tables retain pathway identifiers, scores, member counts and reference flags. Contributing seed identifiers are omitted.

Run `python3 scripts/verify_recovered_controls.py` from the manuscript root. It verifies the aggregate hashes and recomputes pathway counts, precision, enrichment, mean reference ranks, average precision and source pathway rank. Each control has 550 scored pathways. Notch has 11 references and MAPK has ten. Both source pathways rank first. The audit is recorded in `reviews/20261128/controls_audit.json`.

The archived rank difference compares raw direct-PPR ranks with conditioned degree-normalized ranks. It combines conditioning and normalization. Figure 5 reports conditioned P@10 and average precision directly. The figure generator is `scripts/generate_recovered_benchmark_figures.py`.
