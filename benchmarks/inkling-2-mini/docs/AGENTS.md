## Purpose
Inkling-2-Mini results report: engine matrix, single-card throughput, the two-GPU split finding and vision.

## Ownership
- `docs/BENCHMARK-RESULTS.md` - measured throughput, VRAM, vision, engine verdicts and the no-split ceiling
- `docs/QUANT-INVENTORY.md` - stock-GGUF candidate families, T4 exclusions and the pass-1 shortlist

## Local Contracts
- Every figure in `BENCHMARK-RESULTS.md` must match a row in `../results/inkling_results.csv` (b12633 baseline) or `../results/ora_results.csv` (b12858 pass).
- `QUANT-INVENTORY.md` is a candidate ledger, not measured output; vendor claims must stay labelled as vendor claims.
- The `-ngl 12` hybrid rows must never be presented as a two-GPU split; the report states the difference.
- Mark non-working engines as measured failures with the observed error, never as untested.

## Work Guidance
- Keep the verdict paragraph separate from the raw tables.

## Verification
- `node ../../../scripts/verify-doc.mjs docs/BENCHMARK-RESULTS.md 3000 5 llama.cpp t/s vision`
- `node ../../../scripts/verify-doc.mjs docs/QUANT-INVENTORY.md 3000 5 T4 quant`

## Child DOX Index
No child AGENTS.md. This folder is a leaf.
