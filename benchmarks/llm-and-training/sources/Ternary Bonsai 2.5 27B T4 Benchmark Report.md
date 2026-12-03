---
title: "Ternary Bonsai 2.5 27B T4 Benchmark Report"
aliases:
  - "PrismML Ternary Bonsai 2.5 T4 Benchmarks"
  - "Bonsai 2.5 Q2_0 vs PTQ1_0 on 2x T4"
date: 2026-12-03
tags:
  - ai/benchmark
  - ai/models
  - ai/quantization
  - hardware/accelerator
  - hardware/vram
status: verified
---

# Ternary Bonsai 2.5 27B on 2x Tesla T4

> **Model:** `prism-ml/Ternary-Bonsai-2.5-27B-GGUF`
> **Date:** 2026-12-03 | **VM:** Kaggle, 2x Tesla T4, 15 GB each
> **Files tested:** `Q2_0` 7.15 GiB (stock llama.cpp b12858) and `PTQ1_0` 5.58 GiB (PrismML llama.cpp b12232)
> **Raw rows:** `../results/bonsai25_results.csv` | **Logs:** `../results/logs/`

## Result

Bonsai 2.5 is a real T4 improvement over the old Bonsai 2 baseline, but the file choice matters more than the model name.

| File | Runtime | One T4 tg128 | Two T4s tg128 | One-card 512 peak |
| :--- | :--- | ---: | ---: | ---: |
| Bonsai 2.5 Q2_0 | stock llama.cpp b12858 | **15.76 tok/s** | 22.37 tok/s | 7943 MiB |
| Bonsai 2.5 PTQ1_0 | PrismML llama.cpp b12232 | **29.46 tok/s** | 34.46 tok/s | 6413 MiB |
| Bonsai 2 (old baseline) | PrismML fork | 15.1 tok/s | 22.9 tok/s | 7.21 GB file |

`PTQ1_0` is roughly **1.9x faster than Q2_0** and **1.5x faster than the old Bonsai 2** on one T4. It is also 1.57 GiB smaller. The catch: it needs the PrismML fork. `Q2_0` runs on stock llama.cpp b11556 or newer.

## Throughput

Single T4, `llama-bench -fa on -ngl 99 -sm none`, 128 generated tokens. Q2_0 used 3 repetitions except 64K. PTQ1_0 used 3 repetitions except 64K.

| File | Prompt | pp tok/s | tg tok/s | GPU peak |
| :--- | ---: | ---: | ---: | ---: |
| Q2_0 | 512 | 343.75 | 15.76 | 7943 MiB |
| Q2_0 | 4K | 311.92 | 15.23 | 8151 MiB |
| Q2_0 | 16K | 291.48 | 14.81 | 8931 MiB |
| Q2_0 | 32K | 260.52 | 14.78 | 9971 MiB |
| Q2_0 | 64K | 217.01 | 14.84 | 12051 MiB |
| PTQ1_0 | 512 | 304.38 | 29.46 | 6413 MiB |
| PTQ1_0 | 4K | 280.27 | 29.24 | 6625 MiB |
| PTQ1_0 | 16K | 271.04 | 28.27 | 7405 MiB |
| PTQ1_0 | 32K | 250.27 | 28.18 | 8445 MiB |
| PTQ1_0 | 64K | 219.36 | 28.16 | 10525 MiB |

Two T4s, 512-token prompt: Q2_0 **351.48 pp / 22.37 tg**, PTQ1_0 **305.07 pp / 34.46 tg**. The second card helps decode but barely helps prefill.

## Context

The new files move the single-card context ceiling from the old 4K point to 100K. Full 262K still needs both cards.

| Model | Cards | Context | VRAM | Result |
| :--- | :--- | ---: | ---: | :--- |
| Bonsai 2.5 Q2_0 | 1 T4 | 102,400 | 13.7 GB | loads and answers |
| Bonsai 2.5 PTQ1_0 | 1 T4 | 102,400 | 12.2 GB | loads and answers |
| Bonsai 2.5 Q2_0 | 2 T4s | 262,144 | 25.8 GB total (12.8 + 13.0) | loads and answers |
| Bonsai 2.5 PTQ1_0 | 2 T4s | 262,144 | 24.3 GB total (12.1 + 12.2) | loads and answers |

The old Bonsai 2 needed a split already at 64K (12.4 GB) and 26.2 GB at 262K. Bonsai 2.5 Q2_0 holds 100K on one card; PTQ1_0 does the same with 1.8 GB less.

## Agent test

Same two multi-file tasks as the Inkling pass: a `parse_range` off-by-one and a missing import. Tools: `read_file`, `write_file`, `list_dir`, `run_tests`. Up to 8 turns at 64K context.

| File | Tasks | Turns | Wall time | Decode |
| :--- | :--- | :--- | :--- | ---: |
| Q2_0 | **2/2** | 6 | 32.6 + 44.8 s | 14.4-14.7 tok/s |
| PTQ1_0 | **2/2** | 6 | 18.6 + 27.6 s | 28.0-30.0 tok/s |

PTQ1_0 finishes the same tasks in about **57% of the wall time**.

## MTP speculative decoding

The MTP head is a decode win, not a prefill win. Fixed code prompt, 16K context, one T4.

| File | Mode | Prompt tok/s | Decode tok/s | Wall | Drafts accepted |
| :--- | :--- | ---: | ---: | ---: | ---: |
| PTQ1_0 | off | 103.42 | 31.34 | 8.7 s | n/a |
| PTQ1_0 | MTP | 57.70 | **52.92** | 5.7 s | 182 / 219 |
| Q2_0 | MTP | 48.61 | 27.74 | 10.3 s | 182 / 219 |

PTQ1_0 gains **1.69x decode** with MTP. The plain PTQ1_0 file is still the better choice when prompt reading dominates. Q2_0 MTP is slower than plain PTQ1_0, so it is not the pick on this card.

## Vision

`Ternary-Bonsai-2.5-27B-mmproj-Q8_0.gguf`, 4096 context, one T4, same image prompt.

| File | Seconds per image chat | Decode tok/s |
| :--- | ---: | ---: |
| PTQ1_0 + Q8 mmproj | **21.8 s** | 28.26 |
| Q2_0 + Q8 mmproj | 63.6 s | 14.17 |

The vision path works on the T4. PTQ1_0 is about 2.9x faster end to end.

## Long-horizon coding

Two multi-file tasks at 64K context, up to 12 turns, same tools as the Inkling agent test.

| Task | File | Pass | Turns | Wall |
| :--- | :--- | :--- | ---: | ---: |
| Text-stats repair (two source files, punctuation, ordering, summary) | Q2_0 | yes | 6 | 69.9 s |
| Text-stats repair | PTQ1_0 | yes | 7 | 42.9 s |
| LRU cache from scratch | Q2_0 | yes | 5 | 28.9 s |
| LRU cache from scratch | PTQ1_0 | yes | 6 | 21.4 s |

Both files complete both tasks. PTQ1_0 is 1.6x faster in wall time.

## Spark side measurement

The chat table previously had Spark-X2.5-1.7B prompt speed as `n/a`. Measured on the same VM with the official Q4_K_M GGUF and llama.cpp b12858:

| Prompt | pp tok/s | tg tok/s | GPU peak |
| :--- | ---: | ---: | ---: |
| 512 | **4475.51** | 125.83 | 1583 MiB |
| 4096 | **4185.38** | 126.69 | 1655 MiB |

That is a prompt-reading result, not a thinking-mode chat result. The existing Spark agent report's ~16 tok/s thinking-on figure remains the relevant number for agent loops.

## Verdict

- **Best T4 file:** `PTQ1_0`, 29.5 tok/s, 5.58 GiB, 100K context on one card. Use the PrismML fork.
- **Best stock file:** `Q2_0`, 15.8 tok/s, 7.15 GiB, 100K context on one card. Use llama.cpp b11556 or newer.
- **262K:** both files load on 2x T4; Q2_0 uses 25.8 GB total, PTQ1_0 24.3 GB.
- **Agent use:** both pass the same two tasks; PTQ1_0 is much faster.
- **MTP:** PTQ1_0 decode rises from 31.34 to 52.92 tok/s (1.69x), but prompt speed drops from 103.42 to 57.70 on the short code prompt.
- **Vision:** PTQ1_0 + Q8 mmproj answers an image chat in 21.8 s; Q2_0 takes 63.6 s.
- **Long-horizon:** both files pass a two-file text-stats repair and an LRU-cache task. PTQ1_0 is 1.6x faster in wall time.
- **Not tested:** full SWE-bench or Terminal-Bench suites, and long-running opencode sessions. The model card's benchmark claims remain vendor claims.
