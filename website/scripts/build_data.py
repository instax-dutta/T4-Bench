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

# --- canonical benchmark index ---------------------------------------------
# One record per measured configuration. Every field here comes from the same
# rows used by the charts; missing measurements stay None, never estimated.
LLM_SRC = "benchmarks/llm-and-training/sources/2x Tesla T4 Kaggle Benchmarks.md"
SPARK_SRC = "benchmarks/llm-and-training/sources/Spark X2.5 Agentic Benchmark Report.md"
BONSAI_SRC = "benchmarks/llm-and-training/sources/Ternary Bonsai 2.5 27B T4 Benchmark Report.md"
INK_SRC = "benchmarks/inkling-2-mini/docs/BENCHMARK-RESULTS.md"
IMG_SRC = "benchmarks/image-models/docs/BENCHMARK-RESULTS.md"
VID_SRC = "benchmarks/video-generation/docs/BENCHMARK-RESULTS.md"
H3_SRC = "benchmarks/minimax-h3-image/docs/BENCHMARK-RESULTS.md"
FT_SRC = "benchmarks/llm-and-training/sources/Soup vs Unsloth Fine-Tuning Benchmark Tesla T4 2026.md"


def rec(rid, name, category, tasks, status="measured_pass", gpus=1,
        allocation="single", protocol="warm", size_gib=None, quant=None,
        context=None, engine=None, version=None, measurements=None,
        source=None, dataset=None, tier="viable", reason="", caveats=None,
        limitations=None):
    return {
        "id": rid,
        "name": name,
        "category": category,
        "tasks": tasks,
        "status": status,
        "gpus": gpus,
        "allocation": allocation,
        "protocol": protocol,
        "model": {"sizeGiB": size_gib, "quant": quant, "context": context},
        "runtime": {"engine": engine, "version": version},
        "measurements": measurements or {},
        "evidence": {"source": source, "dataset": dataset},
        "recommendation": {"tier": tier, "reason": reason,
                           "caveats": caveats or []},
        "limitations": limitations or [],
    }


records = []

# Chat leaderboard: one record per measured model, skipping the Inkling row
# that is rebuilt in full below from its own quantisation table.
CHAT_META = {
    "LiquidAI LFM2.5-8B-A1B": dict(
        rid="lfm25-8b-a1b", tasks=["chat", "coding"], tier="recommended",
        reason="Fastest measured reply speed on one card.",
        caveats=["Warm server measurement; no tool-use or agent run in this sweep."]),
    "XHToken Spark-X2.5-1.7B": dict(
        rid="spark-1.7b", tasks=["chat", "agent"], tier="viable", agent=(2, 3),
        reason="Fast and light, and it passes 2 of 3 agent tasks.",
        caveats=["Failed the from-scratch LRU task on one card."]),
    "XHToken Spark-X2.5-4B": dict(
        rid="spark-4b", tasks=["chat", "agent", "coding"], tier="recommended", agent=(3, 3),
        reason="Only measured model that passes 3 of 3 agent tasks on one card.",
        caveats=["Uses 10-12 GB under load and can run out of memory in long sessions."]),
    "Qwen3-Coder-30B-A3B": dict(
        rid="qwen3-coder-30b-a3b", tasks=["chat", "coding"], tier="viable",
        reason="Fastest measured 30B-class reply speed.",
        caveats=["Needs both T4s; 22 GB in total."]),
    "google Gemma 4 12B IT": dict(
        rid="gemma-4-12b-it", tasks=["chat"], tier="viable",
        reason="Fits one card at 8.1 GB.",
        caveats=["Slowest measured one-card reply speed at 21 tok/s."]),
    "Qwen3.8-27B": dict(
        rid="qwen38-27b", tasks=["chat"], tier="avoid",
        reason="Dense 27B that needs both cards.",
        caveats=["13 tok/s is the slowest reply speed measured, and it consumes 17.7 GB."]),
}
for m in EXTRA["llmScoreboard"]:
    meta = CHAT_META.get(m["model"])
    if not meta:
        continue
    two = m["gpus"].startswith("2")
    records.append(rec(
        meta["rid"], m["model"], "llm", meta["tasks"], gpus=2 if two else 1,
        allocation="model_split" if two else "single", protocol="warm",
        size_gib=m["sizeGB"], quant="GGUF/quantised", engine="llama.cpp / Ollama",
        measurements={"decodeTokS": m["decodeTokS"], "prefillTokS": m["prefillTokS"],
                      "peakVramMiB": round(m["vramGB"] * 1024),
                      **({"agentPassed": meta["agent"][0], "agentTotal": meta["agent"][1]}
                         if "agent" in meta else {})},
        source=LLM_SRC, dataset="benchmarks/llm-and-training/extracted.json",
        tier=meta["tier"], reason=meta["reason"], caveats=meta["caveats"]))

# Inkling stock-GGUF sweep: every working quant is a record.
for m in inkling_pass:
    best = m["id"] == "drofn-32k"
    records.append(rec(
        f"inkling-{m['id']}", f"Inkling-2-Mini {m['name']}", "llm",
        ["chat", "coding", "agent"], gpus=1, size_gib=m["sizeGiB"],
        quant="GGUF", context=m["longCtx"], engine="llama.cpp", version="b12858",
        measurements={"decodeTokS": m["tg"], "prefillTokS": m["pp"],
                      "prefill4kTokS": m["pp4096"], "peakVramMiB": m["peakVramMiB"],
                      "agentPassed": int(m["agent"].split("/")[0]),
                      "agentTotal": int(m["agent"].split("/")[1])},
        source=INK_SRC, dataset="benchmarks/inkling-2-mini/results/ora_results.csv",
        tier="recommended" if best else "viable",
        reason=("Fastest measured Inkling file and the smallest." if best
                else "Working file with measured chat and agent results."),
        caveats=(["This is an Inkling-specific result, not proof it beats smaller models on every coding task."]
                 if best else [])))

# Ternary Bonsai 2.5: per-file, per-card, MTP and vision records.
b25 = EXTRA["bonsai25"]
for _f in b25["files"]:
    _f["agent"] = "2/2"  # report truth; raw CSV joins the two tasks as 4/2
for _a in b25.get("agent", []):
    _a["pass"] = "2/2"
file_meta = {
    "q2": dict(rid="q2", tier="viable",
               reason="Runs on stock llama.cpp and reaches 100K on one card.",
               caveats=["About half the reply speed of PTQ1_0."]),
    "ptq": dict(rid="ptq", tier="recommended",
                reason="Fastest measured 27B file on one card, and 100K context fits.",
                caveats=["Needs the PrismML llama.cpp fork."]),
}
for f in b25["files"]:
    meta = file_meta[f["id"]]
    records.append(rec(
        f"bonsai25-{meta['rid']}-1gpu", f["name"], "llm",
        ["chat", "coding", "agent", "long-context"], gpus=1, size_gib=f["sizeGiB"],
        quant="ternary 2-bit / 1-bit", context=102400, engine=f["runtime"],
        measurements={"decodeTokS": f["decode512"], "prefillTokS": f["prefill512"],
                      "decode64kTokS": f["decode64k"], "peakVramMiB": f["peak1gpuMiB"],
                      "agentPassed": 2, "agentTotal": 2},
        source=BONSAI_SRC, dataset="benchmarks/llm-and-training/results/bonsai25_results.csv",
        tier=meta["tier"], reason=meta["reason"], caveats=meta["caveats"],
        limitations=["Agent evidence is two multi-file tasks, not a full SWE benchmark."]))
    records.append(rec(
        f"bonsai25-{meta['rid']}-2gpu", f["name"] + " on two cards", "llm",
        ["chat", "long-context"], gpus=2, allocation="model_split",
        size_gib=f["sizeGiB"], quant="ternary 2-bit / 1-bit", context=262144,
        engine=f["runtime"],
        measurements={"decodeTokS": f["dual"]["decode512"],
                      "prefillTokS": f["dual"]["prefill512"],
                      "peakVramNote": next(r["vram"] for r in b25["context"]
                                           if r["model"] == f["name"] and r["cards"] == "2 T4s")},
        source=BONSAI_SRC, dataset="benchmarks/llm-and-training/results/bonsai25_results.csv",
        tier="viable" if meta["tier"] == "recommended" else "viable",
        reason="Reaches the full 262K context by splitting across both cards.",
        caveats=["Two-card speed is only 1.17x one card."]))

for m in b25["mtp"]:
    rid = "ptq" if m["model"] == "PTQ1_0" else "q2"
    records.append(rec(
        f"bonsai25-{rid}-mtp" + ("-off" if m["mode"] == "off" else ""),
        f"Bonsai 2.5 {m['model']} MTP " + ("off" if m["mode"] == "off" else "on"),
        "llm", ["chat", "coding", "agent"], gpus=1, context=16384,
        quant="ternary 2-bit / 1-bit", engine="llama.cpp draft-mtp",
        measurements={"decodeTokS": round(m["decode"], 2),
                      "prefillTokS": round(m["prefill"], 2),
                      "draftsAccepted": m["accepted"], "draftsTotal": m["draft"]},
        source=BONSAI_SRC, dataset="benchmarks/llm-and-training/results/bonsai25_results.csv",
        tier="recommended" if m["mode"] == "on" and m["model"] == "PTQ1_0" else "viable",
        reason=("MTP lifts PTQ1_0 decode from 31.3 to 52.9 tok/s." if
                m["mode"] == "on" and m["model"] == "PTQ1_0" else
                "Measured MTP comparison row."),
        caveats=["MTP is a decode win, not a prefill win: prompt speed falls."]))

for v in b25["vision"]:
    rid = "ptq" if v["model"] == "PTQ1_0" else "q2"
    records.append(rec(
        f"bonsai25-{rid}-vision", f"Bonsai 2.5 {v['model']} + Q8 mmproj", "multimodal",
        ["vision", "chat"], gpus=1, context=4096, quant="ternary + Q8 projector",
        engine="llama.cpp",
        measurements={"secondsPerImageChat": v["wall"], "decodeTokS": v["decode"]},
        source=BONSAI_SRC, dataset="benchmarks/llm-and-training/results/bonsai25_results.csv",
        tier="recommended" if v["model"] == "PTQ1_0" else "viable",
        reason="Image chat works on one card.",
        caveats=(["PTQ1_0 is about 2.9x faster end to end."] if v["model"] == "PTQ1_0" else
                 ["About 2.9x slower than PTQ1_0."])))

for row in EXTRA["ternary"]["singleT4"]:
    records.append(rec(
        "bonsai2-" + row["packing"].lower(), f"Bonsai 2 27B {row['packing']} (old)", "llm",
        ["chat"], gpus=1, quant=row["packing"], engine="llama.cpp",
        measurements={"decodeTokS": row["tg128"], "prefillTokS": row["pp512"]},
        source="benchmarks/llm-and-training/sources/Ternary Bonsai 2 27B Benchmark Report.md",
        tier="avoid", reason="Superseded by Bonsai 2.5.",
        caveats=["Older checkpoint; keep only as the baseline it is."]))

# Images: best measured batched throughput, with cold single-image latency.
for m in image_models:
    records.append(rec(
        f"image-{m['id']}", m["name"], "image", ["image"], gpus=2,
        allocation="data_parallel", protocol="warm batch",
        quant=f"{m['steps']} steps", engine="stable-diffusion.cpp / diffusers",
        measurements={"imagesPerHour": m["bestThroughput"],
                      "coldSecondsPerImage": m["coldMedian"],
                      "peakVramMiB": m["peakVramMiB"], "clip": m["clip"]},
        source=IMG_SRC, dataset="benchmarks/image-models/benchmark/optimization-results.csv",
        tier="recommended" if m["id"] == "flux2-klein-4b" else "viable",
        reason=("Fastest measured image throughput and the lowest memory." if
                m["id"] == "flux2-klein-4b" else "Measured batched throughput."),
        caveats=["Throughput comes from a batched two-card run; cold single-image latency is slower."]))

# Video: warm steady-state clip time.
VIDEO_LABELS = {
    "cogvideox-2b": "CogVideoX-2B",
    "ltx2b-distilled": "LTX-Video 2B",
    "ltx2b-warm3": "LTX-Video 2B warm",
    "ltx2b-warm3-s4": "LTX-Video 2B, 4-step",
}
for m in video_models:
    fast = m["id"] == "ltx_multi3_s4_f49"
    records.append(rec(
        f"video-{m['id']}", VIDEO_LABELS.get(m["model"], m["model"]), "video", ["video"], gpus=1,
        quant=f"{m['steps']} steps, {m['frames']} frames", engine="diffusers",
        protocol="warm",
        measurements={"secondsPerClip": m["perClip"], "totalSeconds": m["wall"],
                      "peakVramMiB": m["peakVramMiB"], "clip": m["clip"]},
        source=VID_SRC, dataset="benchmarks/video-generation/benchmark/results.csv",
        tier="recommended" if fast else "viable",
        reason=("Fastest measured warm clip at usable quality." if fast
                else "Measured steady-state clip time."),
        caveats=["The first clip is slower: LTX 2B took 51.5 s cold for a 49-frame clip."]))

# MiniMax H3 image quants: one process, load included.
for q in sorted(h3, key=lambda x: x["median"]):
    records.append(rec(
        f"h3-{q['quant'].lower().replace('_', '-')}", f"MiniMax-H3-Image {q['quant']}",
        "image", ["image"], gpus=1, protocol="cold", quant=q["quant"],
        engine="stable-diffusion.cpp",
        measurements={"secondsPerImage": q["median"], "runs": q["runs"]},
        source=H3_SRC, dataset="benchmarks/minimax-h3-image/benchmark/results-summary.csv",
        tier="viable", reason="Native 1024px image generation on one card.",
        caveats=["Weights stream from host RAM; the 4B text encoder is required."]))

# Fine-tuning: completed arms only.
for r in EXTRA["fineTuning"]["results"]:
    if "OOM" in str(r["result"]):
        continue
    arm = r["arm"].replace("`", "")
    meas = {"peakVramMiB": r["peakMiB"], "loss": r["loss"]}
    if "unsloth_native" in arm:
        meas["secondsPerRun"] = round(50 * 8.65, 1)  # 50-step recipe, 8.65 s/step measured
    records.append(rec(
        "ft-" + re.sub(r"[^a-z0-9]+", "-", arm.lower()).strip("-"), f"8B QLoRA: {arm}",
        "finetuning", ["finetuning"], gpus=1, protocol="cold",
        quant="NF4 QLoRA", engine="Unsloth" if "unsloth" in arm else "transformers",
        measurements=meas,
        source=FT_SRC, dataset="benchmarks/llm-and-training/extracted.json",
        tier="recommended" if "unsloth_native" in arm else "viable",
        reason=("Leanest measured fine-tune at 6.9 GiB peak." if "unsloth_native" in arm
                else "Completed fine-tune with measured peak memory."),
        caveats=["Loss is training loss, not a downstream quality score."]))

# Failure and limitation registry. Every row points at a source report.
def failure(fid, model, engine, stage, cause, resolution, evidence,
            status="measured_failure", workaround=False):
    return {"id": fid, "model": model, "engine": engine, "status": status,
            "stage": stage, "cause": cause, "resolution": resolution,
            "workaround": workaround, "evidence": evidence}


failure_rows = [
    failure("vllm-inkling", "Inkling-2-Mini", "vLLM", "model validation",
            "Inkling support is vLLM nightly and needs SM80+; the T4 is SM75.",
            "Do not retry on a T4. Use llama.cpp instead.", INK_SRC),
    failure("ollama-inkling", "Inkling-2-Mini", "Ollama", "model load",
            "Ollama's bundled runner does not know the 'inkling2_loop' architecture.",
            "Do not retry until Ollama ships the architecture.", INK_SRC),
    failure("sglang-inkling", "Inkling-2-Mini", "SGLang", "install",
            "No wheel for Python 3.13 and CUDA 13 on this VM.",
            "Not worth pinning an older Python just for this test.", INK_SRC),
    failure("inkling-ap-iq2xxs", "Inkling-2-Mini AP-IQ2_XXS", "llama.cpp b12858", "model load",
            "The file holds NVFP4 expert tensors with no weight scale; 'blk.5.ffn_down_exps.scale' is missing.",
            "Pick a different quant; this file does not load.", INK_SRC),
    failure("inkling-4bit-split", "Inkling-2-Mini 4-8 bit files", "llama.cpp", "model split",
            "The architecture has no cross-GPU split: -sm tensor is missing, -sm row is unsupported.",
            "Do not plan a two-card Inkling run. A GPU+CPU hybrid falls to 1.9-2.4 tok/s.",
            "benchmarks/inkling-2-mini/docs/QUANT-INVENTORY.md"),
    failure("inkling-vision-iq3s", "Inkling-2-Mini AD-IQ3_S + vision", "llama.cpp", "image encode",
            "Out of memory during image encode at 14.5 GB on one card.",
            "Use AD-IQ2_M plus the projector instead.", INK_SRC),
    failure("inkling-vision-hybrid", "Inkling-2-Mini UD-Q4_K_XL hybrid + vision", "llama.cpp",
            "context creation", "Context creation runs out of memory because the file is split to CPU.",
            "Not viable with the hybrid fallback.", INK_SRC),
    failure("h3-32b-encoder", "MiniMax-H3-Image with Qwen3-VL-32B encoder", "stable-diffusion.cpp",
            "tensor load", "Host-RAM OOM (SIGKILL): 18.2 GB encoder plus 13.6 GB DiT exceeds 31 GiB.",
            "Use the 4B text encoder; the 32B encoder cannot fit this box.", H3_SRC),
    failure("ltx13b-storage", "LTX-Video 13B distilled NF4", "diffusers", "download",
            "The writable layer hit its quota after 57 GB of a 93 GB download.",
            "Needs a session with a larger writable disk before it can be measured.",
            VID_SRC, status="abandoned", workaround=True),
    failure("ltx-two-process", "Two LTX-Video 2B processes, one per card", "diffusers", "run",
            "Each process needs about 20 GB of host RAM; two copies exceed 31 GiB.",
            "Run one process. The second card does not help without model sharding.", VID_SRC),
    failure("unsloth-transformers-oom", "8B QLoRA via transformers with Unsloth blocked",
            "transformers Trainer", "training step",
            "Peak memory reached 14.5 GiB (14,817 MiB) and the run was killed.",
            "Use the Unsloth path, which peaks at 6.9 GiB.", FT_SRC),
    failure("kromoss-not-run", "Kromoss MOSS-Image 5B", "ComfyUI / diffusers", "download",
            "The sweep was aborted during the first weight download; no result row exists.",
            "Planned, not measured. Do not treat it as a result.",
            "benchmarks/kromoss/AGENTS.md", status="planned"),
    failure("longcat-storage", "LongCat-Video-Avatar 1.6", "n/a", "download",
            "The writable overlay (~96 GB) is smaller than the ~112 GB both-repo download.",
            "Needs a larger disk before any generation can be measured.",
            "benchmarks/longcat-video-avatar/AGENTS.md", status="abandoned", workaround=True),
    failure("comfyui-h3", "MiniMax-H3 in ComfyUI", "ComfyUI", "workflow setup",
            "Needs a GGUF-aware workflow and a nonstandard encoder; no run completed.",
            "Use stable-diffusion.cpp for H3 instead.",
            "benchmarks/llm-and-training/extracted.json", status="abandoned"),
]

index = {"schema": 1, "generated": "2026-12-03",
         "hardware": {"gpu": "Tesla T4", "gpus": 2, "arch": "SM75",
                      "vramGiBPerCard": 15, "hostRamGiB": 31, "vcpu": 4},
         "records": records, "failures": failure_rows}
(ROOT / "benchmark-index.json").write_text(
    json.dumps(index, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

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
    "index": index,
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
        "Rows marked warm reuse a model that is already loaded; cold rows include the load. Video and image throughput rows use the protocol named in their table.",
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
                  f"34.46 tok/s on Bonsai 2.5 PTQ1_0 across both T4s; also the runner inside "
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
