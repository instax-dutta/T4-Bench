# Inkling-2-Mini quant inventory for one Tesla T4

As of 2026-12-03 there are 390 Hugging Face repos tagged `gguf` for
Inkling-2-Mini. Most are derivatives: uncensored/abliterated merges, LoRA
bakes, prunes, re-quants of a re-quant, or files for a non-llama.cpp runtime.
About two dozen are distinct, documented, stock-GGUF families. This page
reduces that set to what is worth spending T4 time on.

Sizes are GiB (HF bytes / 1024^3), matching `BENCHMARK-RESULTS.md`.

## The T4 ceiling

- One T4 is 15 GiB. The largest file measured on one card was UD-Q3_K_XL at
  12.69 GiB, peaking at 13.59 GiB with a default context.
- `inkling2_loop` has no practical cross-GPU split: `-sm tensor` is not
  implemented, `-sm row` is unsupported, and a GPU+CPU hybrid collapses to
  1.9-2.4 tok/s. A model must fit on one card.
- Practical weight ceiling is therefore about 12.7 GiB with a short context,
  and about 10.5 GiB for a comfortable 16K-32K agent context.
- T4 is sm_75: no BF16, FP8 or FP4 tensor hardware. NVFP4/MXFP8 files, EXL3,
  loom, llamAmpere presets, SOLOS tiles and kaiLLM/chimachima are not
  stock-llama.cpp T4 paths.
- vLLM is not a T4 comparison for this model. Inkling needs vLLM nightly and
  SM80+ (main is SM90+); T4 is SM75 and is rejected before load.

## Stock-GGUF families that matter

| Family | T4-safe representative sizes | Fit | What is documented | Runtime note |
|---|---|---:|---|---|
| Unsloth UD | IQ1_S 7.23, IQ1_M 7.47, IQ2_XXS 7.90, Q2_K_XL 8.51, IQ3_XXS 10.86 | yes | prior measured 22.97-26.47 tok/s; broad baseline | mainline, b12633+ |
| ISTA GSQ-RCO | IQ2_S 8.36, Q2_K_XL 9.12, IQ3_XXS 9.88, IQ3_S 10.64 | yes | 94.3-99.2% task recovery; LCB v6 73.9-79.1 | b12611+ |
| Ora | 2.4bpw 7.23, 2.6bpw 7.87 | yes | 96.3/97.9% retention; BFCL single 75.1/75.4 | b12858; DSpark |
| Agention AP | IQ2_XXS 7.90, Q3_K_XL 12.70 | IQ2 yes, Q3 tight | 42/44 agent tasks, 76/76 well-formed tool calls | b12600-44+ |
| Tensward 2-bit | R2D 10.01, R2C 11.26 | yes | 58/90 hard Python, 60-62/72 tool calls (Q8: 60/90, 62/72) | b12849+ |
| drofn 8GB | 32K 6.82, 48K 6.48, 64K 6.17 | yes | KLD 0.0859/0.1035/0.1303; top-1 90.6/89.8/88.6% | b12622+ |
| Bonsai QAT | v1 6.19, v2 Mobile 7.14, v2 Desktop 7.54 | yes | 53/60 (88.3%), code 11/15 | QAT, mainline |
| EryriLabs Pocket | 96x 5.70 | yes | 151/164 HumanEval vs Unsloth 156/164 | 96/128 experts |
| Kaitchup dondon | Q2_K_XXS 6.04, Q2_K_S 7.44, Q2_K_XS 7.45, Q3_K_S 9.31, Q3_K_M 10.86 | yes | KL 0.0686 at 7.99; GPQA 83.8-85.9 | stock; chimachima is kaiLLM-only |
| AtomicChat AD | IQ1_S 6.41, IQ1_M 6.76, IQ2_XXS-Q2 7.36, IQ2_M 8.07, IQ2_XXS 9.71, IQ2_S 10.76, IQ3_XXS 11.71, IQ3_S 12.42 | yes up to 12.42 | prior 26.1 tok/s (IQ2_M) and 22.3 tok/s (IQ3_S); vision works on IQ2_M | mainline; uncensored |
| bartowski | IQ2_XXS 9.61, IQ2_S 10.31, IQ2_M 11.12, Q2_K 11.06 | yes | generic imatrix quants, no agent-specific claim | mainline |
| Hermes Agent | IQ2_M 8.47, IQ3_S 12.82 | IQ2 yes | SWE-agent LoRA bake; vendor eval only | mainline |
| Unbound / abliterated | IQ2_M 10.09-10.39; GSQ-RCO IQ2_S 8.64-10.84 | yes | derivative quality; no independent T4 run | mainline, but below the base families on evidence |
| MAPLE | 64exp 4.51, 56exp 4.09 | yes | 78.0% HumanEval vs base 89-92 | 56/64 experts pruned; quality loss is real |
| ggml-org reference | IQ4_NL 16.42, Q8_0 25.91, BF16 48.64 | no | reference only | exceeds one T4 |
| Vultr | IQ3_S 12.90, IQ3_M 13.19 | borderline/no | no agent evidence | too close to the ceiling |

## Files that are not a T4 pass

- **4-bit and larger:** every 15-26 GiB file. They do not fit one T4 and
  cannot be split. The 1.9-2.4 tok/s hybrid is a failure row, not a result.
- **NVFP4 / MXFP8 / EXL3 / trellis:** no T4 hardware or no stock llama.cpp
  loader. This includes most `NVFP4` repos, `loom`, `SOLOS`, and
  `chimachima`.
- **Fork-only small-card files:** `jakeatx` ATX needs llamAmpere, `Makdok`
  needs the AMD ROCm branch, `Sula9000` SOLOS needs the SOLOS fork. They are
  valid projects, but they cannot be compared on the same stock llama.cpp
  binary as the rest.
- **Pruned 4-5 GiB files:** MAPLE drops 56-64 of 128 experts per layer.
  Useful as a speed ceiling, not as the agentic-coding recommendation.
- **Fine-tunes without a T4-size, independently measured code/tool result:**
  the long tail of 390 repos. A name and a download count are not evidence.

## Pass 1: ten files worth the first VM hours

This is the staged list in `tooling/sweep_quant_pass.sh`. One file on disk at
a time, rows appended immediately, file deleted after its rows.

| Label | File | GiB | Why it is in pass 1 |
|---|---|---:|---|
| `ora-2.6bpw` | Ora 2.6bpw | 7.87 | best documented tool-calling retention at a T4-safe size |
| `ora-2.4bpw` | Ora 2.4bpw | 7.23 | smallest Ora; tests whether 2.4 bits is enough for code |
| `ista-q2kxl` | GSQ-RCO Q2_K_XL | 9.12 | 98.0% recovery, stronger than its size suggests |
| `ista-iq3s` | GSQ-RCO IQ3_S | 10.64 | 99.2% recovery; quality ceiling that still fits |
| `ap-iq2xxs` | AP-IQ2_XXS | 7.90 | explicitly agent-tuned; 42/44 agent tasks |
| `tensward-r2d` | R2D Q2K/Q20W | 10.01 | 2-bit file with measured code/tool parity near Q8 |
| `drofn-32k` | 8GB-32K | 6.82 | long-context fit on a small card; KLD 0.0859 |
| `bonsai-mobile` | Bonsai QAT v2 Mobile | 7.14 | QAT at 7.1 GiB; 53/60 vendor bench |
| `unsloth-iq2xxs` | UD-IQ2_XXS | 7.90 | control for the prior Unsloth/AtomicChat rows |
| `pocket-96x` | Pocket 96x | 5.70 | speed ceiling; 96 experts, 151/164 HumanEval |

Protocol per file:

1. `llama-bench -p 512 -n 256 -r 3` at 512, 4096 and the target context
   (16K or 32K).
2. `bench_agent.py` at the same context: two multi-file bug fixes with
   `read_file`, `write_file`, `list_dir` and `run_tests`, up to 8 turns.
3. Record prompt/decode throughput, end-to-end wall time, turns, tool calls,
   pass/fail and peak VRAM. A failed server or a failed task is a row, not a
   missing file.

Pass 2 only after pass 1: best two or three models get vision (BF16 mmproj,
then F16 if sm_75 misbehaves), DSpark on a code prompt, q8_0 KV at 32K, and
two processes on two cards (one model per card, never a split).

## How to read the result

- Decode speed will cluster around 22-27 tok/s; file size changes it less
  than the looped 26B compute does. A 5.7 GiB file is not 4x faster than a
  12.7 GiB file.
- The agent bottleneck is prefill. At about 310 tok/s, 8K tokens cost about
  26 s, 16K about 52 s, 32K about 105 s per turn. That is the number that
  decides whether a free T4 can power an agent, not the 26 tok/s decode.
- Tool-call reliability is the second gate. A model that answers in prose
  instead of calling `write_file` fails the task even at high tok/s.
- Vendor quality numbers are not our numbers. Only measured throughput,
  VRAM, turn counts and pass/fail go into `BENCHMARK-RESULTS.md` and the
  website.

## Measured outcome (2026-12-03)

The pass completed on one T4 with llama.cpp b12858. All nine working
files passed both multi-file agent tasks.

| Model | GiB | tg256 t/s | Long prompt | Peak | Agent |
|---|---:|---:|---:|---:|---|
| drofn 8GB-32K | 6.82 | 38.39 | 386.94 @ 32K | 7.7 GiB | 2/2 |
| Ora 2.4bpw | 7.23 | 35.33 | 396.74 @ 32K | 8.1 GiB | 2/2 |
| ISTA Q2_K_XL | 9.12 | 35.12 | 387.12 @ 32K | 9.4 GiB | 2/2 |
| Bonsai QAT v2 Mobile | 7.14 | 34.00 | 402.70 @ 32K | 7.8 GiB | 2/2 |
| Ora 2.6bpw | 7.87 | 33.95 | 385.30 @ 32K | 8.8 GiB | 2/2 |
| Pocket 96x | 5.70 | 33.86 | 405.82 @ 32K | 6.6 GiB | 2/2 |
| Unsloth UD-IQ2_XXS | 7.90 | 33.65 | 376.95 @ 32K | 8.8 GiB | 2/2 |
| ISTA IQ3_S | 10.64 | 32.04 | 435.90 @ 16K | 10.9 GiB | 2/2 |
| Tensward R2D | 10.01 | 31.90 | 442.97 @ 16K | 10.3 GiB | 2/2 |

AP-IQ2_XXS failed to load on b12858: `blk.5.ffn_down_exps.weight` is
NVFP4 and has no weight scale in the file. It is a failure row, not a
slow result. Full table and method: `docs/BENCHMARK-RESULTS.md`.

## Sources

- https://huggingface.co/models?search=Inkling-2-Mini&filter=gguf
- https://huggingface.co/unsloth/Inkling-2-Mini-GGUF
- https://huggingface.co/ISTA-DASLab/Inkling-2-Mini-GSQ-RCO-GGUF
- https://huggingface.co/oracomputing/Inkling-2-Mini-Ora-GGUF
- https://huggingface.co/agentionai/Inkling-2-Mini-AP-GGUF
- https://huggingface.co/Tensward/Inkling-2-Mini-2bit-GGUF
- https://huggingface.co/drofn/Inkling-2-Mini-8GB-GGUF
- https://huggingface.co/Tsunderee/Inkling-2-Mini-Bonsai-QAT-GGUF
- https://huggingface.co/EryriLabs/Inkling-2-Mini-Pocket-8GB-GGUF
- https://huggingface.co/kaitchup/Inkling-2-Mini-dondon-GGUF
- https://huggingface.co/AtomicChat/Inkling-2-Mini-Uncensored-GGUF
- https://vllm.ai/blog/2026-11-20-inkling2-mini

