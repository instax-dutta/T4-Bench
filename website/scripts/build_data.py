#!/usr/bin/env python3
"""Build website/data.js from the unified benchmark CSV/JSON artifacts."""
import csv, json, re, statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT.parent  # ai-benchmarks
EXTRA = json.load(open(BASE / "benchmarks/llm-and-training/extracted.json", encoding="utf-8"))
OUT = ROOT / "data.js"


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(v, default=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


# --- image models -----------------------------------------------------------
img_rows = read_csv(BASE / "benchmarks/image-models/benchmark/results.csv")
opt_rows = read_csv(BASE / "benchmarks/image-models/benchmark/optimization-results.csv")
clip_img = json.load(open(BASE / "benchmarks/image-models/benchmark/server-archive/results/clip_by_prompt.json"))

image_names = {
    "flux2-klein-4b": "FLUX.2 klein 4B",
    "qwen-image-2.1-viggle-4step": "Qwen-Image 2.1 Viggle 4-step",
    "z-image-turbo": "Z-Image-Turbo",
    "sdxl": "SDXL 1.0",
}
image_models = []
for mid, label in image_names.items():
    runs = [r for r in img_rows if r["model_id"] == mid and r["exit_code"] == "0"]
    # primary three seeds only (exclude explicit repeat rows)
    primary = [r for r in runs if "repeat" not in r["run_id"]] if "run_id" in runs[0] else runs[:3]
    walls = [num(r["wall_s"]) for r in primary]
    best_opt = max((r for r in opt_rows if r["model"] == mid), key=lambda r: num(r["images_per_hour"]))
    scores = [v for k, vs in clip_img.items() if k.startswith(mid.split("-")[0]) or
              (mid == "qwen-image-2.1-viggle-4step" and k.startswith("qwen_")) or
              (mid == "z-image-turbo" and k.startswith("zimage_")) or
              (mid == "sdxl" and k.startswith("sdxl_")) or
              (mid == "flux2-klein-4b" and k.startswith("flux_"))
              for v in vs]
    image_models.append({
        "id": mid, "name": label,
        "steps": int(num(primary[0]["steps"])) if primary else 0,
        "coldMedian": round(statistics.median(walls), 1),
        "coldMin": round(min(walls), 1),
        "coldMax": round(max(walls), 1),
        "peakVramMiB": int(num(primary[0]["peak_gpu0_mib"])) if primary else 0,
        "bestThroughput": int(num(best_opt["images_per_hour"])),
        "bestMode": best_opt["mode"],
        "clip": round(statistics.mean(scores), 4) if scores else 0,
        "qualityScore": round(statistics.mean(scores) * 100) if scores else 0,
        "clipN": len(scores),
    })
image_models.sort(key=lambda m: m["bestThroughput"], reverse=True)
image_optimization = [
    {"model": r["model"], "mode": r["mode"], "imagesPerHour": int(num(r["images_per_hour"])),
     "wall": num(r["wall_s"]), "images": int(num(r["images"])), "peak": int(num(r["peak_gpu0_mib"]))}
    for r in opt_rows
]

# --- video ------------------------------------------------------------------
vid_rows = read_csv(BASE / "benchmarks/video-generation/benchmark/results.csv")
clip_vid = json.load(open(BASE / "benchmarks/video-generation/benchmark/server-archive/results/clip_scores.json"))
video_models = []
for r in vid_rows:
    if r["exit_code"] != "0":
        continue
    frames = int(num(r["frames"]))
    wall = num(r["wall_s"])
    key = r["model_id"]
    scores = [v for k, v in clip_vid.items() if k.startswith(key + "/")]
    clips = 3 if "/" in r["seed"] else 1
    metrics_path = (BASE / "benchmarks/video-generation/benchmark/server-archive/results"
                    / key / "metrics.json")
    per_clip = None
    if metrics_path.exists():
        extra = json.load(open(metrics_path))
        if extra.get("per_clip_seconds"):
            per_clip = [float(x) for x in extra["per_clip_seconds"]]
    steady = round(statistics.median(per_clip), 1) if per_clip else round(wall / clips, 1)
    video_models.append({
        "id": key, "model": r["model"], "steps": int(num(r["steps"])),
        "frames": frames, "size": r["size"], "wall": round(wall, 1),
        "clips": clips, "perClip": steady,
        "perClipAll": per_clip or [],
        "fpsGenerated": round(frames / steady, 4),
        "peakVramMiB": int(num(r["peak_vram_mib"])),
        "clip": round(statistics.mean(scores), 4) if scores else 0,
        "qualityScore": round(statistics.mean(scores) * 100) if scores else 0,
    })

# --- h3 ---------------------------------------------------------------------
h3_rows = read_csv(BASE / "benchmarks/minimax-h3-image/benchmark/results-summary.csv")
h3_ok = [r for r in h3_rows if r["exit_code"] == "0"]
h3_q = {}
for r in h3_ok:
    if "Q3_K_M" in r["diffusion"]:
        h3_q.setdefault("Q3_K_M", []).append(num(r["wall_s"]))
    elif "UD-Q4_K_XL" in r["diffusion"]:
        h3_q.setdefault("UD-Q4_K_XL", []).append(num(r["wall_s"]))
    elif "Q5_K_M" in r["diffusion"]:
        h3_q.setdefault("Q5_K_M", []).append(num(r["wall_s"]))
h3 = [
    {"quant": k, "median": round(statistics.median(v), 1), "runs": len(v)}
    for k, v in h3_q.items()
]
h3_4096 = [r for r in h3_ok if r["w"] == "4096"]

# --- inkling -----------------------------------------------------------------
ink_rows = read_csv(BASE / "benchmarks/inkling-2-mini/results/inkling_results.csv")
ink_names = {
    "Inkling-2-Mini-UD-IQ1_M": "UD-IQ1_M (1-bit)",
    "Inkling-2-Mini-Uncensored-AD-IQ2_M": "AD-IQ2_M (uncens.)",
    "Inkling-2-Mini-UD-Q2_K_XL": "UD-Q2_K_XL",
    "Inkling-2-Mini-UD-IQ3_XXS": "UD-IQ3_XXS",
    "Inkling-2-Mini-Uncensored-AD-IQ3_S": "AD-IQ3_S (uncens.)",
    "Inkling-2-Mini-UD-Q3_K_XL": "UD-Q3_K_XL",
    "Inkling-2-Mini-Uncensored-AD-Q4_K": "AD-Q4_K (uncens.)",
    "Inkling-2-Mini-UD-Q4_K_M": "UD-Q4_K_M",
    "Inkling-2-Mini-UD-Q4_K_XL": "UD-Q4_K_XL",
    "Inkling-2-Mini-UD-Q8_K_XL": "UD-Q8_K_XL",
}
inkling_single = []
for r in ink_rows:
    if r["engine"] != "llama.cpp" or r["gpus"] != "1":
        continue
    tg = float(r["tg_tok_s"].split(" ")[0])
    pp = float(r["pp_tok_s"].split(" ")[0])
    inkling_single.append({
        "id": r["quant"], "name": ink_names.get(r["quant"], r["quant"]),
        "sizeGiB": {"Inkling-2-Mini-UD-IQ1_M": 7.46,
                    "Inkling-2-Mini-Uncensored-AD-IQ2_M": 8.06,
                    "Inkling-2-Mini-UD-Q2_K_XL": 8.51,
                    "Inkling-2-Mini-UD-IQ3_XXS": 10.86,
                    "Inkling-2-Mini-Uncensored-AD-IQ3_S": 12.43,
                    "Inkling-2-Mini-UD-Q3_K_XL": 12.69}[r["quant"]],
        "pp": round(pp, 1), "tg": round(tg, 1),
        "peakVramMiB": int(num(r["gpu0_peak_mib"])),
    })
inkling_single.sort(key=lambda m: -m["tg"])
inkling_sizes_map = {
    "Inkling-2-Mini-UD-IQ1_M": 7.46, "Inkling-2-Mini-Uncensored-AD-IQ2_M": 8.06,
    "Inkling-2-Mini-UD-Q2_K_XL": 8.51, "Inkling-2-Mini-UD-IQ3_XXS": 10.86,
    "Inkling-2-Mini-Uncensored-AD-IQ3_S": 12.43, "Inkling-2-Mini-UD-Q3_K_XL": 12.69,
    "Inkling-2-Mini-Uncensored-AD-Q4_K": 15.46, "Inkling-2-Mini-UD-Q4_K_M": 15.46,
    "Inkling-2-Mini-UD-Q4_K_XL": 16.42, "Inkling-2-Mini-UD-Q8_K_XL": 21.30,
}
inkling_sizes = [
    {"name": ink_names.get(r["quant"], r["quant"]),
     "sizeGiB": inkling_sizes_map[r["quant"]],
     "fits": r["gpus"] == "1",
     "tg": (round(float(r["tg_tok_s"].split(" ")[0]), 1)
            if r["tg_tok_s"] else None)}
    for r in ink_rows
    if r["engine"] == "llama.cpp" and r["quant"] in inkling_sizes_map
]
inkling_sizes.sort(key=lambda m: m["sizeGiB"])
inkling_negatives = [
    [r["engine"], r["note"]] for r in ink_rows
    if r["engine"] in ("ollama", "vllm", "sglang", "transformers-native")
    and r["exit_code"] not in ("", "0")
]
for _row in inkling_negatives:
    if _row[0] == "vllm":
        _row[1] = "GGUF rejected at config validation; current Inkling support is nightly and needs SM80+ (T4 is SM75)"
inkling_vision = [
    {"config": "AD-IQ2_M + vision, one T4", "wallS": 37.3,
     "peakVramMiB": 14533, "result": "works"},
    {"config": "AD-IQ3_S + vision, one T4", "wallS": "",
     "peakVramMiB": 14565, "result": "out of memory during image encode"},
    {"config": "UD-Q4_K_XL hybrid + vision", "wallS": "",
     "peakVramMiB": 513, "result": "context creation out of memory"},
]

# --- inkling stock-GGUF pass (llama.cpp b12858) ----------------------------
ora_rows = read_csv(BASE / "benchmarks/inkling-2-mini/results/ora_results.csv")
ora_names = {
    "ora-2.6bpw": "Ora 2.6bpw", "ora-2.4bpw": "Ora 2.4bpw",
    "ista-q2kxl": "ISTA GSQ-RCO Q2_K_XL", "ista-iq3s": "ISTA GSQ-RCO IQ3_S",
    "tensward-r2d": "Tensward R2D 2-bit", "drofn-32k": "drofn 8GB-32K",
    "bonsai-mobile": "Bonsai QAT v2 Mobile", "unsloth-iq2xxs": "Unsloth UD-IQ2_XXS",
    "pocket-96x": "Pocket 96x",
}
ora_sizes = {
    "ora-2.6bpw": 7.87, "ora-2.4bpw": 7.23, "ista-q2kxl": 9.12,
    "ista-iq3s": 10.64, "tensward-r2d": 10.01, "drofn-32k": 6.82,
    "bonsai-mobile": 7.14, "unsloth-iq2xxs": 7.90, "pocket-96x": 5.70,
}


def first_tok(v):
    return round(float(v.split("±")[0].strip()), 2) if str(v).strip() else None


ora_by = {}
ora_agent = {}
for r in ora_rows:
    q = r["quant"]
    if r["engine"] == "llama.cpp" and r["exit_code"] == "0":
        ora_by.setdefault(q, {})[r["pp"]] = r
    elif r["engine"] == "llama.cpp-agent":
        m = re.search(r"model=([^ ]+)", r["note"])
        if m and "pass=yes" in r["note"]:
            ora_agent[m.group(1)] = ora_agent.get(m.group(1), 0) + 1

inkling_pass = []
for q, by in ora_by.items():
    base = by.get("512")
    if not base:
        continue
    long_ctx = 32768 if "32768" in by else 16384 if "16384" in by else None
    long_row = by.get(str(long_ctx)) if long_ctx else None
    inkling_pass.append({
        "id": q, "name": ora_names.get(q, q), "sizeGiB": ora_sizes.get(q, 0),
        "pp": first_tok(base["prompt_tok_s"]), "tg": first_tok(base["decode_tok_s"]),
        "pp4096": first_tok(by.get("4096", {}).get("prompt_tok_s", "")),
        "ppLong": first_tok(long_row["prompt_tok_s"]) if long_row else None,
        "longCtx": long_ctx,
        "peakVramMiB": int(num(base["peak_gpu0_mib"])),
        "agent": f"{ora_agent.get(q, 0)}/2",
    })
inkling_pass.sort(key=lambda m: -m["tg"])
inkling_failed = [{
    "name": "AP-IQ2_XXS",
    "note": "llama.cpp b12858: tensor blk.5.ffn_down_exps.weight of type nvfp4 requires a weight scale; the file does not load",
}]

# Build-time join: the recommended Inkling quant takes its place in the chat
# leaderboard. The entry comes from the inkling-2-mini project's CSV at build
# time; extracted.json (a completed project's artifact) is never edited.
_ink_chat = max(inkling_pass, key=lambda m: m["tg"])
EXTRA["llmScoreboard"].append({
    "model": f"Inkling-2-Mini {_ink_chat['name']} (stock GGUF)",
    "sizeGB": _ink_chat["sizeGiB"],
    "vramGB": round(_ink_chat["peakVramMiB"] / 1024, 1),
    "decodeTokS": _ink_chat["tg"],
    "prefillTokS": _ink_chat["pp"],
    "gpus": "1x T4",
})

data = {
    "generated": "2026-12-03",
    "server": {"gpus": 2, "gpu": "Tesla T4 15360 MiB", "arch": "sm_75 Turing",
               "ramGiB": 31, "cuda": "13.0", "torch": "2.11.0+cu130"},
    "imageModels": image_models,
    "imageOptimization": image_optimization,
    "videoModels": video_models,
    "h3": {"quants": sorted(h3, key=lambda x: x["median"]),
           "weightsGiB": [{"name": "All BF16", "gib": 126.0}, {"name": "All FP8", "gib": 64.1},
                          {"name": "All 4-bit", "gib": 33.1}, {"name": "One T4 VRAM", "gib": 15.0}],
           "native4096": [{"quant": "Q3_K_M", "wall": 659.7, "peak": 14653},
                          {"quant": "UD-Q4_K_XL", "wall": 672.0, "peak": 14493}]},
    "winners": {"image": "FLUX.2 klein 4B", "imageThroughput": 374, "imageClip": 0.3924,
                "video": "LTX-Video 2B 0.9.8 distilled", "videoClipBest": 0.2645,
                "videoClipName": "CogVideoX-2b",
                "steadyClipSeconds": next((m["perClip"] for m in video_models
                    if m["id"] == "ltx_multi3_s4_f49"), 27.4),
                "cogSeconds": next((m["wall"] for m in video_models
                    if m["id"] == "cog_s50_f49"), 1053.0)},
    "llm": EXTRA["llmScoreboard"],
    "inkling": {
        "single": inkling_single,
        "sizes": inkling_sizes,
        "t4GiB": 15.0,
        "hybridNote": ("4-bit quants (15.5-21.3 GiB) do not fit one T4 and "
                       "have no cross-GPU split; a GPU+CPU hybrid manages "
                       "only 1.9-2.4 tok/s."),
        "vision": inkling_vision,
        "negatives": inkling_negatives,
        "engine": "llama.cpp is the only engine path: b12633 baseline and b12858 stock pass",
        "pass": {
            "single": inkling_pass,
            "failed": inkling_failed,
            "engine": "llama.cpp b12858 (CUDA 12.8 prebuilt), stock GGUF",
        },
    },
    "bonsai25": EXTRA["bonsai25"],
    "agentConcurrency": EXTRA["agentConcurrency"],
    "toolEval": EXTRA["toolEval"],
    "fineTuning": EXTRA["fineTuning"],
    "spark": EXTRA["spark"],
    "ternary": EXTRA["ternary"],
    "sourceFiles": EXTRA["sourceFiles"],
    "limitations": [
        "These notes describe how we measured. They are not limits of the T4 GPUs themselves.",
        "Our 0 to 100 quality score is a similarity check against the prompt. It tells you whether the output followed the words, not whether people like it.",
        "Images were tested at 1024x1024. Video clips were kept short and used each model's normal preset.",
        "We stopped the 13B video run halfway through its download. The Kaggle session ran out of writable space at 57 of 93 GB, so this says nothing about the model itself.",
        "Most timings include a fresh model load. Rows marked warm or batched reuse a model that is already loaded.",
        "Inkling speeds are token generation with 512, 4096 and 16K-32K prompts and 256 generated tokens (3 repetitions). Agent rows are two multi-file tool-loop tasks, not a full coding benchmark.",
        "Inkling 4-bit quants were only measured in a GPU-plus-CPU hybrid at 1.9-2.4 tokens per second, because llama.cpp has no way to split this architecture across both T4s.",
        "AP-IQ2_XXS did not load on llama.cpp b12858: its file contains NVFP4 expert tensors with no weight scale, so it is a failure row, not a slow result.",
    ],
}

# --- engines (ranked from measured results across all projects) --------------
_vision_ok = next(v for v in inkling_vision if v["result"] == "works")
_ink_pass_best = max(inkling_pass, key=lambda m: m["tg"])
_llm_best = max(EXTRA["llmScoreboard"], key=lambda m: m["decodeTokS"])
_tern_dual = EXTRA["ternary"]["dualT4"][0]
_h3_wall = data["h3"]["native4096"][0]["wall"]
_ft = EXTRA["fineTuning"]["results"]
_ft_unsloth = next(r for r in _ft if "unsloth_native" in r["arm"])
_ft_soup_u = next(r for r in _ft if "backend: unsloth" in r["arm"])
_ft_tr_ok = next(r for r in _ft if "unsloth installed" in r["arm"])
_ft_tr_oom = next(r for r in _ft if "unsloth blocked" in r["arm"])
_ft_step = next(s for s in EXTRA["fineTuning"]["steps"] if "unsloth_native" in s["arm"])

data["engines"] = {
    "inference": [
        {"rank": 1, "engine": "llama.cpp (GGUF text)",
         "status": "works",
         "best": f"{_ink_pass_best['tg']} tok/s text (Inkling-2-Mini)",
         "runs": (f"{_ink_pass_best['tg']} tok/s on {_ink_pass_best['name']} at 32K context; "
                  f"26.5 tok/s on the older Inkling quant with vision at {_vision_ok['wallS']} s per image chat; "
                  f"{_tern_dual['tg128']} tok/s on Ternary 27B on both T4s; also the runner inside "
                  "Ollama. Pick the build that matches your driver: the CUDA 12.8 prebuilt works "
                  "on CUDA 13.0, the 13.5 flavor does not")},
        {"rank": 2, "engine": "stable-diffusion.cpp (GGUF image)",
         "status": "works",
         "best": f"{data['winners']['imageThroughput']} images/hour (FLUX.2 klein)",
         "runs": (f"{data['winners']['imageThroughput']} images/hour (FLUX.2 klein); native 4096px H3 "
                  f"at {round(3600 / _h3_wall, 1)} images/hour; all four image models and every "
                  "measured H3 track; build from source with the architecture pinned to sm_75")},
        {"rank": 3, "engine": "diffusers (video and native pipelines)",
         "status": "works",
         "best": f"{data['winners']['steadyClipSeconds']:g} s per warm clip (LTX 2B)",
         "runs": (f"LTX 2B distilled at {data['winners']['steadyClipSeconds']:g} s per warm clip; "
                  f"CogVideoX-2b at {round(data['winners']['cogSeconds'])} s; the video project; "
                  "no FP4/FP8 checkpoints on T4 (Inkling native needs ~53 GB dequant)")},
        {"rank": 4, "engine": "Ollama", "status": "works, lags new archs",
         "best": f"{_llm_best['decodeTokS']:g} tok/s ({_llm_best['model'].split(' ')[-1]}, warm)",
         "runs": (f"{_llm_best['decodeTokS']:g} tok/s on {_llm_best['model']} (warm server); "
                  "the chat leaderboard; fails on inkling2_loop and MLX-only tags")},
        {"rank": 5, "engine": "ComfyUI", "status": "attempted, not completed",
         "best": "queued for the Kromoss sweep",
         "runs": "H3 track: needs a GGUF-aware workflow and a nonstandard encoder; queued for Kromoss"},
        {"rank": 6, "engine": "vLLM", "status": "failed",
         "best": "SM75 unsupported (needs SM80+ nightly)",
         "runs": "Inkling support is nightly and SM80+; the T4 is SM75, so this GGUF path is not a vLLM comparison"},
        {"rank": 7, "engine": "SGLang", "status": "failed",
         "best": "no Python 3.13 / CUDA 13 wheel",
         "runs": "no wheel for Python 3.13 / CUDA 13; excluded in the H3 plan for sm_75"},
        {"rank": 8, "engine": "raw transformers", "status": "limited",
         "best": "unknown model type on newest archs",
         "runs": "component library behind diffusers; unknown model type on the newest architectures"},
        {"rank": 9, "engine": "WanGP", "status": "not benchmarkable",
         "best": "interactive launcher only",
         "runs": "interactive Gradio launcher only; no headless reproducible call"},
    ],
    "finetuning": [
        {"rank": 1, "engine": "Unsloth", "status": "works",
         "best": (f"{round(_ft_unsloth['peakMiB'] / 1024, 1)} GB peak, loss {_ft_unsloth['loss']}, "
                  f"{_ft_step['step'].replace('**', '')} per step"),
         "runs": (f"the 8B QLoRA fine-tune; the soup variant lands at the same "
                  f"{round(_ft_soup_u['peakMiB'] / 1024, 1)} GB, loss {_ft_soup_u['loss']}")},
        {"rank": 2, "engine": "transformers Trainer", "status": "limited",
         "best": f"{round(_ft_tr_ok['peakMiB'] / 1024, 1)} GB peak, loss {_ft_tr_ok['loss']}",
         "runs": (f"2.1x Unsloth's memory; runs out of memory at "
                  f"{round(_ft_tr_oom['peakMiB'] / 1024, 1)} GB when the import path is blocked")},
    ],
    "verdict": ("On this box: llama.cpp for GGUF text and the newest architectures, "
                "stable-diffusion.cpp for GGUF image models, diffusers for video and native "
                "pipelines, Ollama for convenience on models it knows, and Unsloth for "
                "fine-tuning at half the memory of the stock trainer."),
}

OUT.write_text("window.BENCH_DATA = " + json.dumps(data, indent=2, ensure_ascii=False) + ";\n", encoding="utf-8")
print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")
print("image models:", [(m["name"], m["bestThroughput"], m["clip"]) for m in image_models])
print("video rows:", len(video_models), "h3 quants:", len(h3))
