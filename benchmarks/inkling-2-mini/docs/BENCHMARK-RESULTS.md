# Inkling-2-Mini on Kaggle 2x T4

Date: 2026-11-22 baseline; 2026-12-03 stock-GGUF pass. Engine sweep and
full quant matrix for `thinkingmachines/Inkling-2-Mini` (26.4B MoE, 3.4B
active, looped transformer: the middle 12 of 24 layers run three times,
~5.4B effective active per token; multimodal with a ViT vision tower).
Raw data: `../results/inkling_results.csv` (b12633 baseline) and
`../results/ora_results.csv` (b12858 pass); logs in `../results/logs/`.
Session issue log with every failure and fix: `../tooling/ISSUES.md`.

## Server and method

Same machine as the other projects: 2x Tesla T4 (15360 MiB each, sm_75
Turing, no BF16/FP8/FP4 hardware), 31 GiB RAM, 4 vCPU, CUDA 13, driver
580.178.04.

Protocol: `llama-bench -p 512 -n 256 -r 3` (auto context, ~8K), engine
llama.cpp b12633 official nightly prebuilt, CUDA 12.8 flavor with the
bundled cudart (the CUDA 13.5 flavor hard-fails on this driver: its PTX
is too new and it lacks sm_75 SASS). Single-GPU runs use `-sm none`;
VRAM peaks sampled at 1 Hz via nvidia-smi. The 2026-11-22 baseline used
unsloth `Mainline_Support` GGUFs and AtomicChat baked-GGUF files. The
2026-12-03 pass used the repo-root unsloth UD-IQ2_XXS, which loads on
b12858; if an older checkout's root file fails, use `Mainline_Support`.
Licenses: base model Apache-2.0 (card-declared); unsloth, AtomicChat,
Ora, ISTA, Tensward, drofn, Bonsai and Pocket GGUF repos are Apache-2.0.

## 2026-12-03 stock-GGUF pass (llama.cpp b12858)

Second pass on the same 2x T4 notebook. This one uses stock llama.cpp
**b12858** (CUDA 12.8 prebuilt) and nine public GGUF files that fit one
card. The older b12633 baseline below is kept for comparison.

Protocol: `llama-bench -p 512/4096/16384-or-32768 -n 256 -r 3`, one GPU
(`-ngl 99 -sm none`), F16 KV cache. Agent rows are two multi-file bug
fixes driven through `read_file`, `write_file`, `list_dir` and
`run_tests`, up to eight turns, at 16K or 32K context. Raw data:
`../results/ora_results.csv`.

| Quant | File GiB | pp512 t/s | pp4096 t/s | Long prompt t/s | tg256 t/s | Peak VRAM | Agent |
|---|---:|---:|---:|---:|---:|---:|---|
| drofn 8GB-32K | 6.82 | 540.77 | 484.44 | 386.94 @ 32K | **38.39** | 7.7 GiB | 2/2 |
| Ora 2.4bpw | 7.23 | 565.62 | 498.19 | 396.74 @ 32K | 35.33 | 8.1 GiB | 2/2 |
| ISTA GSQ-RCO Q2_K_XL | 9.12 | 535.11 | 484.71 | 387.12 @ 32K | 35.12 | 9.4 GiB | 2/2 |
| Bonsai QAT v2 Mobile | 7.14 | 574.03 | 512.97 | 402.70 @ 32K | 34.00 | 7.8 GiB | 2/2 |
| Ora 2.6bpw | 7.87 | 532.14 | 471.76 | 385.30 @ 32K | 33.95 | 8.8 GiB | 2/2 |
| Pocket 96x | 5.70 | 576.14 | 513.79 | 405.82 @ 32K | 33.86 | 6.6 GiB | 2/2 |
| Unsloth UD-IQ2_XXS | 7.90 | 520.96 | 470.00 | 376.95 @ 32K | 33.65 | 8.8 GiB | 2/2 |
| ISTA GSQ-RCO IQ3_S | 10.64 | 537.44 | 485.75 | 435.90 @ 16K | 32.04 | 10.9 GiB | 2/2 |
| Tensward R2D 2-bit | 10.01 | 542.65 | 496.05 | 442.97 @ 16K | 31.90 | 10.3 GiB | 2/2 |

**AP-IQ2_XXS did not load** on b12858. The file contains an NVFP4 expert
tensor with no weight scale: `tensor 'blk.5.ffn_down_exps.weight' of type
nvfp4 requires a weight scale, but 'blk.5.ffn_down_exps.scale' is missing`.
It is recorded as a failure, not a slow result.

All nine working files passed both agent tasks. The range is 31.9-38.4
tok/s, above the old 22.3-26.5 baseline; part of that is b12858 and part
is the smaller 5.7-10.6 GiB files. 32K context fits on the 6.8-8.0 GiB
files; the 10.0-10.6 GiB files were tested at 16K. The 4-bit wall is
unchanged.

## Measured throughput (2026-11-22 baseline, llama.cpp b12633)

| Quant | Size GiB | Card use | pp512 t/s | tg256 t/s | Peak VRAM |
|---|---|---|---|---|---|
| UD-IQ1_M (1.75 bpw) | 7.46 | 1 GPU | 312.50 | **26.47** | 8635 MiB |
| AD-IQ2_M, uncensored (2.06 bpw) | 8.06 | 1 GPU | 341.83 | **26.11** | 9233 MiB |
| UD-Q2_K_XL | 8.51 | 1 GPU | 314.62 | 25.10 | 9699 MiB |
| UD-IQ3_XXS | 10.86 | 1 GPU | 310.32 | 22.97 | 12091 MiB |
| AD-IQ3_S, uncensored | 12.43 | 1 GPU | 319.94 | 22.28 | 13471 MiB |
| UD-Q3_K_XL | 12.69 | 1 GPU | 312.34 | **24.30** | 13913 MiB |
| AD-Q4_K, uncensored | 15.46 | GPU0 + CPU | 131.41 | 2.38 | hybrid |
| UD-Q4_K_M | 15.46 | GPU0 + CPU | 120.31 | 2.12 | hybrid |
| UD-Q4_K_XL | 16.42 | GPU0 + CPU | 116.37 | 2.12 | hybrid |
| UD-Q8_K_XL | 21.30 | GPU0 + CPU | 90.90 | 1.87 | hybrid |

Every 4-bit-or-larger file exceeds one card and has no cross-card split:
`-sm tensor` is not implemented for `inkling2_loop` (measured error),
`-sm row` is unsupported for this MoE, `-ts` does not split in v1.0.0,
and full offload piles the model onto device 0 and OOMs. The `-ngl 12`
fallback puts half the layers on CPU and generation drops to 1.9-2.4 t/s
- recorded for completeness, not recommended.

## Vision (image + text to text)

| Config | Result |
|---|---|
| AD-IQ2_M + mmproj-F16, one T4 | works: **37.3 s** per image chat, GPU peak 14533 MiB, correct image description, loop reasoning visible in the output |
| AD-IQ3_S + mmproj, one T4 | OOM during the image-encode pass (13.9 GiB of weights leave no encode headroom) |
| UD-Q4_K_XL hybrid + mmproj | context creation OOM, server exits |

## Engines that do not run it on this box

- **Ollama**: the official `inkling-2-mini` tag is MLX-only (Apple
  Silicon); importing any GGUF fails with `unknown model architecture:
  'inkling2_loop'` in Ollama's bundled runner.
- **vLLM**: the GGUF path is rejected at config validation; current
  Inkling support is vLLM nightly and SM80+, while T4 is SM75.
- **SGLang**: does not install on this VM (Python 3.13 / CUDA 13).
- **transformers-native**: fails in 11 s with unknown model type
  (`inkling2_loop` postdates this transformers build); the arithmetic
  memory wall (dequant ~53 GB bf16) never even gets reached.
- **NVFP4/MXFP8 native checkpoint**: arithmetic-infeasible on T4 - no
  FP4/FP8 units, dequantized bf16 exceeds the box's combined VRAM and
  RAM. The model card itself recommends 32 GB+ VRAM.

## Verdict

llama.cpp is the only engine that runs Inkling-2-Mini on T4s. The
2026-12-03 stock-GGUF pass changes the recommendation: drofn 8GB-32K is
fastest at **38.4 t/s** and holds 32K context in 7.7 GiB; Ora 2.4/2.6
are the best documented tool-calling pair at 35.7/34.5 t/s; ISTA
GSQ-RCO IQ3_S is the quality ceiling at 10.9 GiB and 32.0 t/s; Unsloth
UD-IQ2_XXS is the clean control at 33.7 t/s. All nine working files
passed both multi-file agent tasks. AP-IQ2_XXS is not usable on this
build because its NVFP4 tensors have no weight scale.

The old b12633 baseline still stands at 22-26 t/s for its 7.5-12.7 GiB
files, with Q3_K_XL at 24.3 t/s and AD-IQ2_M at 26.1 t/s plus working
vision at 37.3 s per image chat. There is no way to reach the 4-bit
quality tiers on this machine. Compared with the repository's chat
winner LFM2.5-8B-A1B (119 t/s), the looped 26B pays its 48-layer-per-token
compute: roughly a third of the speed, bought back with larger-model
coding and agentic scores (see the model card).

## Sources

- https://huggingface.co/thinkingmachines/Inkling-2-Mini
- https://huggingface.co/unsloth/Inkling-2-Mini-GGUF
- https://huggingface.co/AtomicChat/Inkling-2-Mini-Uncensored-GGUF
- https://huggingface.co/oracomputing/Inkling-2-Mini-Ora-GGUF
- https://huggingface.co/ISTA-DASLab/Inkling-2-Mini-GSQ-RCO-GGUF
- https://huggingface.co/Tensward/Inkling-2-Mini-2bit-GGUF
- https://huggingface.co/drofn/Inkling-2-Mini-8GB-GGUF
- https://huggingface.co/Tsunderee/Inkling-2-Mini-Bonsai-QAT-GGUF
- https://huggingface.co/EryriLabs/Inkling-2-Mini-Pocket-8GB-GGUF
- https://github.com/ggml-org/llama.cpp/releases/tag/b12633
- https://github.com/ggml-org/llama.cpp/releases/tag/b12858
- https://vllm.ai/blog/2026-11-20-inkling2-mini
