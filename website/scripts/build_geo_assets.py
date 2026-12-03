#!/usr/bin/env python3
"""Generate crawller-friendly assets from data.js: benchmarks.html and llms-full.txt."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
raw = (ROOT / "data.js").read_text(encoding="utf-8")
D = json.loads(raw.split("window.BENCH_DATA = ", 1)[1].rsplit(";", 1)[0])
BASE = "https://t4b.sdad.pro"

def clean(v):
    t = str(v).replace("**", "")
    t = t.replace(" — ", ", ").replace("–", "-")
    if t.strip() == "—" or t.strip() == "-":
        return "n/a"
    return t

def table(headers, rows):
    h = "".join(f"<th>{clean(x)}</th>" for x in headers)
    body = "".join("<tr>" + "".join(f"<td>{clean(v)}</td>" for v in r) + "</tr>" for r in rows)
    return f"<table><thead><tr>{h}</tr></thead><tbody>{body}</tbody></table>"

def plain(title, headers, rows):
    out = [f"\n## {title}", "| " + " | ".join(clean(x) for x in headers) + " |",
           "|" + "|".join(["---"] * len(headers)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(clean(x) for x in r) + " |")
    return "\n".join(out)

sections = []

sections.append(("Chat and coding models", ["Model", "Reply tok/s", "Prompt tok/s", "VRAM GB", "GPUs"],
    [[m["model"], m["decodeTokS"], (m.get("prefillTokS") if m.get("prefillTokS") is not None else "—"), m["vramGB"], m["gpus"]]
     for m in sorted(D["llm"], key=lambda x: -x["decodeTokS"])]))
sections.append(("Two-agent concurrency", ["Agents", "Per agent", "Aggregate"],
    [[a["agents"], a["perAgent"], a["aggregate"]] for a in D["agentConcurrency"]]))
sections.append(("Tool-use evaluation", ["Metric", "Score"], [[t["metric"], t["score"]] for t in D["toolEval"]]))
sections.append(("Spark agent tasks", ["Task", "1.7B", "4B"], [[t["task"], t["small"], t["large"]] for t in D["spark"]["tasks"]]))
sections.append(("Spark inference trade-off", ["Metric", "Spark 1.7B", "Spark 4B"],
    [[r["metric"], r["small"], r["large"]] for r in D["spark"]["inference"]]))
sections.append(("Bonsai 2 27B (old baseline) context memory", ["Context", "VRAM", "Notes"],
    [[r["context"], r["vram"], r["notes"]] for r in D["ternary"]["context"]]))
sections.append(("Bonsai 2 27B (old baseline), one T4", ["Packing", "Prompt tok/s", "Reply tok/s"],
    [[t["packing"], t["pp512"], t["tg128"]] for t in D["ternary"]["singleT4"]]))
sections.append(("Bonsai 2 27B (old baseline), two T4s", ["Packing", "Prompt tok/s", "Reply tok/s"],
    [[t["packing"], t["pp512"], t["tg128"]] for t in D["ternary"]["dualT4"]]))
sections.append(("Bonsai 2.5 27B throughput", ["Model", "Runtime", "512", "4K", "16K", "32K", "64K", "Peak VRAM", "Agent"],
    [[f["name"], f["runtime"], f["decode512"], f["decode4k"], f["decode16k"], f["decode32k"], f["decode64k"],
      round(f["peak1gpuMiB"]/1024, 1), "2/2"] for f in D["bonsai25"]["files"]]))
sections.append(("Bonsai 2.5 27B context", ["Model", "Cards", "Context", "VRAM", "Result"],
    [[r["model"], r["cards"], r["context"], r["vram"], r["result"]] for r in D["bonsai25"]["context"]]))
sections.append(("Bonsai 2.5 27B MTP", ["Model", "Mode", "Prompt tok/s", "Decode tok/s", "Wall s", "Drafts", "Accepted"],
    [[r["model"], r["mode"], r["prefill"], r["decode"], r["wall"], r["draft"] or "n/a", r["accepted"] or "n/a"]
     for r in D["bonsai25"]["mtp"]]))
sections.append(("Bonsai 2.5 27B vision", ["Model", "Seconds per image chat", "Decode tok/s"],
    [[r["model"], r["wall"], r["decode"]] for r in D["bonsai25"]["vision"]]))
sections.append(("Bonsai 2.5 27B long-horizon", ["Task", "Model", "Pass", "Turns", "Wall s"],
    [[r["task"], r["model"], "yes" if r["pass"] else "no", r["turns"], r["wall"]]
     for r in D["bonsai25"]["swe"]]))
sections.append(("Fine-tuning", ["Method", "Result", "Peak GB", "Loss"],
    [[r["arm"].replace("`", ""), r["result"], round(r["peakMiB"] / 1024, 1),
      r["loss"] if r["loss"] is not None else "—"] for r in D["fineTuning"]["results"]]))
sections.append(("Image generation", ["Model", "Seconds/image", "Images/hour", "VRAM GB", "Quality score"],
    [[m["name"], m["coldMedian"], m["bestThroughput"], round(m["peakVramMiB"] / 1024), m["qualityScore"]]
     for m in D["imageModels"]]))
sections.append(("Video generation", ["Configuration", "Frames", "Seconds/clip", "Total seconds", "VRAM GB", "Quality score"],
    [[m["model"], m["frames"], m["perClip"], m["wall"], round(m["peakVramMiB"] / 1024), m["qualityScore"]]
     for m in D["videoModels"]]))
sections.append(("MiniMax-H3 memory", ["Precision", "GB", "Fits one T4"],
    [[w["name"], w["gib"], "yes" if w["gib"] <= 15 else "no"] for w in D["h3"]["weightsGiB"]]))
sections.append(("Inkling-2-Mini b12633 baseline, single T4", ["Quant", "File GB", "Reply tok/s", "Prompt tok/s", "VRAM GB"],
    [[m["name"], m["sizeGiB"], m["tg"], m["pp"], round(m["peakVramMiB"] / 1024, 1)]
     for m in D["inkling"]["single"]]))
sections.append(("Inkling-2-Mini stock GGUF pass (llama.cpp b12858)",
    ["Quant", "File GB", "Reply tok/s", "Prompt 512", "Prompt 4K", "Prompt 16K/32K", "VRAM GB", "Agent"],
    [[m["name"], m["sizeGiB"], m["tg"], m["pp"], m["pp4096"],
      f"{m['ppLong']} @ {round(m['longCtx'] / 1024)}K", round(m["peakVramMiB"] / 1024, 1), m["agent"]]
     for m in D["inkling"]["pass"]["single"]]))
sections.append(("Inkling-2-Mini vision", ["Configuration", "Seconds per image chat", "VRAM GB", "Result"],
    [[v["config"], v["wallS"] if v["wallS"] != "" else "n/a",
      round(v["peakVramMiB"] / 1024, 1), v["result"]] for v in D["inkling"]["vision"]]))
sections.append(("Inkling-2-Mini engines that fail on T4", ["Engine", "Observed failure"],
    D["inkling"]["negatives"]))

# --- Inkling headline block (generated from data.js so it never drifts) ------
ink = D["inkling"]
pass_rows = ink.get("pass", {}).get("single", [])
failed = ink.get("pass", {}).get("failed", [])
fastest = max(pass_rows, key=lambda m: m["tg"]) if pass_rows else max(ink["single"], key=lambda m: m["tg"])
vision_ok = next(v for v in ink["vision"] if v["result"] == "works")
tgs = [m["tg"] for m in pass_rows] if pass_rows else [m["tg"] for m in ink["single"]]
agent_all = all(m.get("agent") == "2/2" for m in pass_rows)
ink_headline = [
    "Inkling-2-Mini (thinkingmachines, 26.4B mixture-of-experts, 3.4B active,",
    "looped transformer, multimodal) on ONE Tesla T4, stock llama.cpp b12858",
    "(CUDA 12.8 prebuilt), nine GGUFs that fit:",
    f"- Fastest: {fastest['name']} ({fastest['sizeGiB']} GB) at {fastest['tg']} tok/s",
    f"  generation, {fastest['pp']} tok/s prompt, {round(fastest['peakVramMiB']/1024, 1)} GB peak;",
    f"  {fastest.get('longCtx', 32768)//1024}K context.",
    f"- Reply speed across the nine working files: {min(tgs)}-{max(tgs)} tok/s.",
    "- Ora 2.6bpw and 2.4bpw: 34-36 tok/s; ISTA GSQ-RCO Q2_K_XL/IQ3_S: 33-36 tok/s;",
    "  Tensward R2D: 32.7 tok/s; Unsloth UD-IQ2_XXS: 34.1 tok/s; Bonsai QAT: 34.5 tok/s;",
    "  Pocket 96x: 34.2 tok/s at 7.7 GB peak.",
    f"- {fastest.get('longCtx', 32768)//1024}K context works on the 6.8-8.0 GB files; 16K on the 10.6 GB files.",
    f"- Agent smoke test: {'all nine' if agent_all else 'most'} working files passed both multi-file tool-loop tasks.",
    f"- Vision: {vision_ok['config']} still works at {vision_ok['wallS']} s per image chat.",
    "- AP-IQ2_XXS failed to load on b12858: NVFP4 expert tensors have no weight scale.",
    "- vLLM is not a T4 comparison: Inkling support is nightly and needs SM80+; T4 is SM75.",
    "- Ollama, SGLang and transformers still fail on this machine.",
    "Full report: https://github.com/instax-dutta/T4-Bench/blob/main/benchmarks/inkling-2-mini/docs/BENCHMARK-RESULTS.md",
]
ink_html = ("<h2>Inkling-2-Mini on Kaggle 2x T4</h2>"
            + "<p class='page-lede'>" + "<br>".join(ink_headline) + "</p>")
ink_plain = "\n".join(["## Headline: Inkling-2-Mini on Kaggle 2x T4", ""] + ink_headline)

def fmt(v, digits=1):
    if isinstance(v, (int, float)):
        text = f"{v:.{digits}f}"
        return text.rstrip("0").rstrip(".") if digits > 0 else text
    return str(v)

def md_table(headers, rows):
    out = ["| " + " | ".join(clean(x) for x in headers) + " |",
           "|" + "|".join(["---"] * len(headers)) + "|"]
    out += ["| " + " | ".join(clean(x) for x in r) + " |" for r in rows]
    return "\n".join(out)

top_chat = max(D["llm"], key=lambda m: m["decodeTokS"])
top_image = max(D["imageModels"], key=lambda m: m["bestThroughput"])
top_video = min(D["videoModels"], key=lambda m: m["perClip"])
video_names = {
    "cogvideox-2b": "CogVideoX-2B",
    "ltx2b-distilled": "LTX-Video 2B",
    "ltx2b-warm3": "LTX-Video 2B warm",
    "ltx2b-warm3-s4": "LTX-Video 2B, 4-step",
}
spark_score = next((r for r in D["spark"]["tasks"] if "Agentic score" in r["task"]), None)
ternary_single = D["ternary"]["singleT4"][0]
ternary_dual = D["ternary"]["dualT4"][0]
bq = D["bonsai25"]["files"][0]
bp = D["bonsai25"]["files"][1]
bdual_q2 = D["bonsai25"]["dual"][0]
bdual_ptq = D["bonsai25"]["dual"][1]
llms_text = f"""# T4-Bench

> Measured throughput, memory and tool-use results for open models on a Kaggle 2x Tesla T4 notebook. Every figure comes from a saved run on the same machine. Canonical index: https://t4b.sdad.pro/benchmark-index.json.

## Hardware

2x NVIDIA Tesla T4 15 GB, 31 GB RAM, 4 vCPU, CUDA 13, sm_75 Turing. No BF16, FP8 or FP4 hardware.

## Key facts

- Fastest chat model: {top_chat['model']} at {fmt(top_chat['decodeTokS'])} tok/s decode and {fmt(top_chat['prefillTokS'])} tok/s prompt, {top_chat['vramGB']} GB VRAM, {top_chat['gpus']}.
- Fastest one-card 26B: {fastest['name']} at {fmt(fastest['tg'], 2)} tok/s, {round(fastest.get('longCtx', 32768)/1024)}K context, {fmt(fastest['peakVramMiB']/1024, 1)} GiB VRAM.
- Fastest 27B: Bonsai 2.5 PTQ1_0 at 29.46 tok/s, 5.58 GiB, 100K context on one T4; Q2_0 on stock llama.cpp is 15.76 tok/s. Both hold 262K across two cards.
- Fastest image model: {top_image['name']} at {top_image['bestThroughput']} images/hour, {round(top_image['peakVramMiB']/1024,1)} GB VRAM.
- Fastest warm video clip: {video_names.get(top_video['model'], top_video['model'])} at {fmt(top_video['perClip'])} s per {top_video['frames']}-frame clip, {round(top_video['peakVramMiB']/1024,1)} GB VRAM.
- Best small agent: Spark 4B, 3/3 tasks; Spark 1.7B, 2/3. The 4B uses about 10-12 GB under load; the 1.7B about 4.8 GB.
- Leanest fine-tuning result: Unsloth NF4 at 6.9 GiB peak versus 14.5 GiB for stock transformers; the blocked-import variant runs out of memory at 14.5 GiB.
- Workload finder: https://t4b.sdad.pro/#find ranks only measured configurations by task, card count, context and priority. It returns "no measured match" rather than an estimate.
- Workbench: https://t4b.sdad.pro/#tools has a configuration explorer, three-way comparison, GPU scaling lab and session planner over the same index.
- Canonical index: https://t4b.sdad.pro/benchmark-index.json holds one record per configuration with its status, protocol, memory, evidence source and recommendation tier.
- Every record is either measured_pass, measured_failure, abandoned, not_measured or planned. Unrun work is never presented as a result.
- Warm means the model was already loaded; cold includes the load. Peak memory is device memory sampled during the run.
- Quality scores below are CLIP-style proxies for one prompt set, not human preference, and are only comparable within the same table.
- Measured failures on this box: vLLM Inkling needs SM80+, Ollama cannot load inkling2_loop, Inkling 4-bit files have no cross-GPU split, MiniMax-H3 with the 32B text encoder runs out of host RAM, LTX-13B hit the storage quota, and two LTX processes exhausted host RAM.

## Chat and coding models

{md_table(["Model", "Reply tok/s", "Prompt tok/s", "VRAM GB", "GPUs"],
    [[m["model"], fmt(m["decodeTokS"], 1), "n/a" if m.get("prefillTokS") is None else fmt(m["prefillTokS"], 0), m["vramGB"], m["gpus"]] for m in sorted(D["llm"], key=lambda x: -x["decodeTokS"])])}

## Spark 1.7B vs 4B

This is one of the few models with enough data for its own section: three agent tasks, five inference metrics, and a direct memory/speed trade-off.

- Agent score: Spark 1.7B {spark_score['small'] if spark_score else '2/3'}; Spark 4B {spark_score['large'] if spark_score else '3/3'}.
- Prompt speed, Spark 1.7B Q4_K_M on llama.cpp b12858: 4475.51 tok/s at 512 tokens and 4185.38 at 4K, 3 reps. Decode is 125.83 tok/s at 512.
- The 4B passes the from-scratch LRU task; the 1.7B fails it and never writes a working file.
- Spark 4B is more reliable but uses about 10-12 GB under agentic load and can OOM in long sessions. Spark 1.7B is stable around 4.8 GB.
- Spark 4B is slower: about 12 tok/s thinking-on versus about 16 tok/s for the 1.7B.

{md_table(["Metric", "Spark 1.7B", "Spark 4B"], [[r["metric"], r["small"], r["large"]] for r in D["spark"]["inference"]])}

## Bonsai 2.5 27B: one or two cards

This is the other model with enough comparison data for its own section: two new 2-bit files, one-card and two-card throughput, and a three-step context ladder.

- Bonsai 2.5 Q2_0 (7.15 GiB, stock llama.cpp b12858): {fmt(bq['decode512'], 2)} tok/s at 512, {fmt(bq['decode4k'], 2)} at 4K, {fmt(bq['decode16k'], 2)} at 16K, {fmt(bq['decode32k'], 2)} at 32K, {fmt(bq['decode64k'], 2)} at 64K.
- Bonsai 2.5 PTQ1_0 (5.58 GiB, PrismML fork): {fmt(bp['decode512'], 2)} tok/s at 512, {fmt(bp['decode4k'], 2)} at 4K, {fmt(bp['decode16k'], 2)} at 16K, {fmt(bp['decode32k'], 2)} at 32K, {fmt(bp['decode64k'], 2)} at 64K.
- Two cards: Q2_0 {fmt(bdual_q2['decode512'], 2)} tok/s, PTQ1_0 {fmt(bdual_ptq['decode512'], 2)} tok/s.
- One-card context: Q2_0 102,400 tokens at 13.7 GB; PTQ1_0 102,400 at 12.2 GB.
- Two-card context: Q2_0 262,144 at 25.8 GB total; PTQ1_0 262,144 at 24.3 GB total.
- Agent smoke test: both files passed 2/2 tasks. The legacy Bonsai 2 baseline was 15.1 tok/s on one card and 22.9 on two; 2.5 is roughly twice as fast.
- MTP: PTQ1_0 rises from 31.34 to 52.92 tok/s decode (1.69x), with 182 of 219 drafts accepted. Q2_0 MTP is 27.74 tok/s. Prompt speed falls from 103.42 to 57.70 on the short prompt.
- Vision: PTQ1_0 + Q8 mmproj answers an image chat in 21.8 s; Q2_0 takes 63.6 s.
- Long-horizon: both files pass a multi-file text-stats repair and an LRU-cache implementation. PTQ1_0 takes 42.9 + 21.4 s; Q2_0 takes 69.9 + 28.9 s.

{md_table(["Model", "Runtime", "512", "4K", "16K", "32K", "64K", "Peak VRAM", "Agent"],
    [[f["name"], f["runtime"], f["decode512"], f["decode4k"], f["decode16k"], f["decode32k"], f["decode64k"], round(f["peak1gpuMiB"]/1024, 1), "2/2"] for f in D["bonsai25"]["files"]])}

{md_table(["Model", "Cards", "Context", "VRAM", "Result"], [[r["model"], r["cards"], r["context"], r["vram"], r["result"]] for r in D["bonsai25"]["context"]])}

## Inkling-2-Mini on one T4

Stock llama.cpp b12858, nine working GGUFs from 5.70 to 10.64 GiB. All nine passed both multi-file coding-agent tasks.

{md_table(["Quant", "File GB", "Reply tok/s", "Prompt 512", "Long prompt", "VRAM GB", "Agent"],
    [[m["name"], fmt(m["sizeGiB"], 2), fmt(m["tg"], 2), fmt(m["pp"], 2),
      f"{fmt(m['ppLong'], 2)} @ {round(m['longCtx']/1024)}K", fmt(m["peakVramMiB"]/1024, 1), m["agent"]] for m in pass_rows])}

- Fastest: {fastest['name']} at {fmt(fastest['tg'], 2)} tok/s, 32K context, {fmt(fastest['peakVramMiB']/1024, 1)} GB peak.
- AP-IQ2_XXS fails to load on b12858: its NVFP4 expert tensors have no weight scale.
- Vision still works with the older AD-IQ2_M projector at 37.3 s per image chat, 14.2 GB peak.
- vLLM is not a T4 comparison: support is nightly and needs SM80+; T4 is SM75.

## Images and video

{md_table(["Model", "Seconds/image", "Images/hour", "VRAM GiB", "Quality"],
    [[m["name"], fmt(m["coldMedian"]), m["bestThroughput"], round(m["peakVramMiB"]/1024,1), m["qualityScore"]] for m in D["imageModels"]])}

{md_table(["Video configuration", "Frames", "Seconds/clip", "VRAM GiB", "Quality"],
    [[video_names.get(m["model"], m["model"]), m["frames"], fmt(m["perClip"]), round(m["peakVramMiB"]/1024,1), m["qualityScore"]] for m in D["videoModels"]])}

## Engines

- Works cleanly: {", ".join(e["engine"] for e in D["engines"]["inference"] if e["status"] == "works")}.
- Works with caveats: Ollama (new architecture gaps), ComfyUI (attempted, not completed), raw transformers (limited to older model types).
- Failed or not benchmarkable: vLLM (SM75 unsupported, needs SM80+ nightly), SGLang (no Python 3.13/CUDA 13 wheel), WanGP (interactive launcher only).
- For llama.cpp use the CUDA 12.8 prebuilt on a CUDA 13.0 driver. The 13.5 prebuilt lacks sm_75 SASS.

## Links

- Site: https://t4b.sdad.pro/
- Workload finder: https://t4b.sdad.pro/#find
- Configuration explorer: https://t4b.sdad.pro/#explore
- Three-way comparison: https://t4b.sdad.pro/#compare
- GPU scaling lab: https://t4b.sdad.pro/#scale
- Session planner: https://t4b.sdad.pro/#plan
- Failures and limits: https://t4b.sdad.pro/#failures
- Chat: https://t4b.sdad.pro/#chat
- Spark: https://t4b.sdad.pro/#agents
- Bonsai 2.5 27B: https://t4b.sdad.pro/#ternary
- Inkling: https://t4b.sdad.pro/#inkling
- All tables: https://t4b.sdad.pro/benchmarks.html
- Full text: https://t4b.sdad.pro/llms-full.txt
- Repository: https://github.com/instax-dutta/T4-Bench
- Bonsai 2.5 report: https://github.com/instax-dutta/T4-Bench/blob/main/benchmarks/llm-and-training/sources/Ternary%20Bonsai%202.5%2027B%20T4%20Benchmark%20Report.md
"""

sections.append(("Inference engines on 2x T4", ["#", "Engine", "Status", "Best measured", "What it ran"],
    [[e["rank"], e["engine"], e["status"], e["best"] if e["best"] else "n/a", e["runs"]]
     for e in D["engines"]["inference"]]))
sections.append(("Fine-tuning engines on 2x T4", ["#", "Engine", "Status", "Best measured", "What it ran"],
    [[e["rank"], e["engine"], e["status"], e["best"] if e["best"] else "n/a", e["runs"]]
     for e in D["engines"]["finetuning"]]))

IDX = D.get("index") or {}
_KEYS = ["secondsPerImageChat", "imagesPerHour", "secondsPerClip", "secondsPerImage",
         "decodeTokS", "peakVramMiB", "loss", "agentPassed"]
_UNITS = {"decodeTokS": " tok/s", "imagesPerHour": " img/h", "secondsPerClip": " s/clip",
          "secondsPerImageChat": " s/image chat", "secondsPerImage": " s/image",
          "peakVramMiB": " MiB peak", "loss": " loss", "agentPassed": " agent tasks"}


def index_metric(r):
    m = r["measurements"]
    for k in _KEYS:
        if m.get(k) is not None:
            if k == "agentPassed":
                return f"{m[k]}/{m.get('agentTotal', '?')} agent tasks"
            return f"{m[k]}{_UNITS[k]}"
    return "n/a"


if IDX:
    sections.append(("Measured configurations (canonical index)",
        ["ID", "Name", "Tasks", "Cards", "Status", "Protocol", "Key result"],
        [[r["id"], r["name"], ", ".join(r["tasks"]), r["gpus"], r["status"],
          r["protocol"], index_metric(r)] for r in IDX["records"]]))
    sections.append(("Failures and abandoned runs",
        ["Model", "Engine", "Stage", "Status", "Cause", "Retry?"],
        [[f["model"], f["engine"], f["stage"], f["status"], f["cause"], f["resolution"]]
         for f in IDX["failures"]]))

html_parts = ["""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>All benchmark data: T4-Bench</title>
<meta name="description" content="Complete measured benchmark tables for image, video, LLM, agent and fine-tuning workloads on Kaggle 2x Tesla T4, including Spark 1.7B vs 4B agent results, Bonsai 2.5 27B at 29.5 tokens/second with 262K context on two T4s, and Inkling-2-Mini at 38.4 tokens/second on one T4.">
<link rel="canonical" href="https://t4b.sdad.pro/benchmarks.html">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%230E1110'/%3E%3C/svg%3E">
<link rel="stylesheet" href="styles.css">
<script type="application/ld+json">""" + json.dumps({
  "@context": "https://schema.org", "@type": "Dataset",
  "name": "T4-Bench: Kaggle 2x Tesla T4 benchmark results",
  "description": "Measured image, video, language, agent and fine-tuning benchmarks on two Kaggle Tesla T4 GPUs. Includes Spark 1.7B vs 4B agent tasks, Bonsai 2.5 one-card and two-card context results, and the Inkling-2-Mini stock-GGUF pass: 31.9-38.4 tokens/second single-card on nine quants, 16K-32K context, and a two-task tool loop.",
  "url": BASE + "/benchmarks.html",
  "creator": {"@type": "Organization", "name": "T4-Bench", "url": BASE},
  "datePublished": "2026-12-03",
  "isAccessibleForFree": True,
  "distribution": [{"@type": "DataDownload", "name": "Canonical measured index",
                    "encodingFormat": "application/json",
                    "contentUrl": BASE + "/benchmark-index.json"}],
  "variableMeasured": ["images per hour", "seconds per clip", "tokens per second", "seconds per image chat", "peak graphics memory", "quality score"]
}, indent=2) + """</script></head><body>
<header class="site-header"><div class="wrap header-inner"><a class="brand" href="/">T4<span>/</span>BENCH</a><nav class="site-nav"><a href="/">Home</a><a href="llms.txt">llms.txt</a><a href="llms-full.txt">Full text</a></nav><details class="mobile-nav"><summary>Sections</summary><div class="mobile-menu"><a href="/">Home</a><a href="llms.txt">llms.txt</a><a href="llms-full.txt">Full text</a></div></details></div></header>
<main class="wrap data-page">
<h1 class="page-title">All benchmark data</h1>
<p class="page-lede">Every number below is measured on the same Kaggle notebook: 2x Tesla T4 15 GB, 31 GB RAM, 4 vCPU, CUDA 13. Source notes: <a href="https://blog.sdad.pro/">blog.sdad.pro</a>.</p>
"""]
for title, headers, rows in sections:
    html_parts.append(f"<h2>{title}</h2><div class=\"table-wrap\">{table(headers, rows)}</div>")
html_parts.append("</main></body></html>")
html_parts.insert(1, ink_html)
(ROOT / "benchmarks.html").write_text("\n".join(html_parts), encoding="utf-8")

plain_parts = [f"# T4-Bench: full benchmark data\n", f"Source: {BASE}/benchmarks.html",
               "Hardware: Kaggle 2x Tesla T4 15 GB, 31 GB RAM, 4 vCPU, CUDA 13.",
               "Source notes: https://blog.sdad.pro/",
               "The figures come from saved runs on the same machine.",
               ink_plain]
for title, headers, rows in sections:
    plain_parts.append(plain(title, headers, rows))
(ROOT / "llms-full.txt").write_text("\n".join(plain_parts) + "\n", encoding="utf-8")

# --- FAQ JSON-LD, generated from the same rows the page renders -------------
bq = D["bonsai25"]["files"][0]
bp = D["bonsai25"]["files"][1]
bdual_q2 = D["bonsai25"]["dual"][0]
bdual_ptq = D["bonsai25"]["dual"][1]
ft = {r["arm"].replace("`", ""): r for r in D["fineTuning"]["results"]}
lo = min(r["peakMiB"] for r in D["fineTuning"]["results"] if r["result"] != "**OOM**")
hi = max(r["peakMiB"] for r in D["fineTuning"]["results"] if r["result"] != "**OOM**")
oom = next((r["peakMiB"] for r in D["fineTuning"]["results"] if r["result"] == "**OOM**"), None)
gib = lambda mib: f"{mib/1024:.1f}"
video_warm = next(m for m in D["videoModels"] if m["id"] == "ltx_multi3_s4_f49")

faq = [
    ("What is T4-Bench?",
     "T4-Bench is a measured record of what runs on a free Kaggle notebook with two Tesla T4 GPUs: "
     "15 GB of graphics memory per card, 31 GB of RAM and no BF16 hardware. Every figure comes from a saved run "
     "on that machine, and each record names its protocol, memory use and source report."),
    ("What should I run on Kaggle's two T4 GPUs?",
     f"Start with the workload finder at https://t4b.sdad.pro/#find. For chat, {top_chat['model']} reached "
     f"{fmt(top_chat['decodeTokS'])} tok/s on one card. For agent work, Spark 4B passed 3 of 3 tasks. "
     f"For long context, Bonsai 2.5 PTQ1_0 holds 102,400 tokens on one card and 262,144 on two. "
     f"For images, {top_image['name']} reached {top_image['bestThroughput']} images per hour. "
     f"For video, LTX-Video 2B produced a warm 49-frame clip in {fmt(video_warm['perClip'])} seconds."),
    ("Which model is fastest for chat on one T4?",
     f"{top_chat['model']} at {fmt(top_chat['decodeTokS'])} tok/s reply speed and {fmt(top_chat['prefillTokS'])} tok/s "
     f"prompt speed, using {top_chat['vramGB']} GB of graphics memory on {top_chat['gpus']}."),
    ("Which small model is best for agent tasks on a T4?",
     "Spark 4B passes 3 of 3 agent tasks and uses about 10-12 GB under load, so it can run out of memory in long "
     "sessions. Spark 1.7B passes 2 of 3, is stable around 4.8 GB, and is faster: about 16 tok/s versus about 12 "
     "tok/s for the 4B. The 1.7B fails the from-scratch LRU task."),
    ("Can Inkling-2-Mini run on one Kaggle T4?",
     f"Yes. With stock llama.cpp b12858, nine Inkling-2-Mini GGUFs from 5.70 to 10.64 GiB run at "
     f"{min(tgs):.1f} to {max(tgs):.1f} tok/s. The fastest is {fastest['name']} at {fmt(fastest['tg'], 2)} tok/s. "
     f"The 6.8-8.0 GiB files hold 32K context, and all nine passed both multi-file coding-agent tasks. "
     "vLLM needs SM80+ nightly, so a T4 cannot use it; 4-bit quants have no cross-GPU split."),
    ("Can a 27B model reach long context on two T4s?",
     f"Yes. Bonsai 2.5 PTQ1_0 runs at {fmt(bp['decode512'], 2)} tok/s on one card and {fmt(bdual_ptq['decode512'], 2)} "
     f"on two, holding 102,400 tokens at 12.2 GB total on one card and the full 262,144 at 24.3 GB across two. "
     f"The stock-llama.cpp Q2_0 file runs at {fmt(bq['decode512'], 2)} tok/s on one card and "
     f"{fmt(bdual_q2['decode512'], 2)} on two, using 13.7 GB for 100K and 25.8 GB for 262K. "
     "Both pass 2 of 2 coding tasks."),
    ("Which image and video models are fastest on two T4s?",
     f"{top_image['name']} at {top_image['bestThroughput']} images per hour at 1024x1024 with batch 4 on each GPU. "
     f"LTX-Video 2B at {fmt(video_warm['perClip'])} seconds per warm 49-frame clip with 4 inference steps. "
     "Image throughput is batched across both cards; a single cold image takes longer."),
    ("How much memory does fine-tuning an 8B model need on a T4?",
     f"Unsloth NF4 peaks at {gib(lo)} GiB, and Soup with the Unsloth backend matches it within measurement noise. "
     f"The stock transformers path peaks at {gib(hi)} GiB" +
     (f", and the variant with the Unsloth import blocked runs out of memory at {gib(oom)} GiB." if oom else ".") +
     " Every completed run fits one 15 GiB card; two-card fine-tuning was not measured."),
    ("Which inference engines work on Kaggle T4s?",
     "llama.cpp for GGUF text models, stable-diffusion.cpp for GGUF image models, diffusers for video pipelines, "
     "and Ollama for models it knows. vLLM, SGLang and raw transformers were measured failures on this box. "
     "Use the llama.cpp CUDA 12.8 prebuilt on a CUDA 13 driver; the 13.5 build has no sm_75 code."),
    ("Where can I see all the measurements?",
     "The canonical index is https://t4b.sdad.pro/benchmark-index.json. The full tables are at "
     "https://t4b.sdad.pro/benchmarks.html and https://t4b.sdad.pro/llms-full.txt, and the source reports are at "
     "https://github.com/instax-dutta/T4-Bench."),
]
faq_json = {"@context": "https://schema.org", "@type": "FAQPage",
    "mainEntity": [{"@type": "Question", "name": q,
                    "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
faq_markup = ('<!-- faq:start -->\n<script type="application/ld+json">'
              + json.dumps(faq_json, indent=2) + "</script>\n<!-- faq:end -->")
idx_path = ROOT / "index.html"
idx = idx_path.read_text(encoding="utf-8")
start, end = idx.index("<!-- faq:start -->"), idx.index("<!-- faq:end -->") + len("<!-- faq:end -->")
idx_path.write_text(idx[:start] + faq_markup + idx[end:], encoding="utf-8")

import re as _re
def linkify(text):
    def repl(m):
        url, trail = m.group(0), ""
        while url and url[-1] in ".,;:)":
            trail, url = url[-1] + trail, url[:-1]
        return f'<a href="{url}">{url}</a>{trail}'
    return _re.sub(r"https?://\S+", repl, text)

visible = "\n".join(
    f'<div class="faq-item"><h3>{q}</h3><p>{linkify(a)}</p></div>' for q, a in faq)
visible = '<div class="faq-list">' + visible + "</div>"
idx = idx_path.read_text(encoding="utf-8")
vstart = idx.index("<!-- faq-visible:start -->")
vend = idx.index("<!-- faq-visible:end -->") + len("<!-- faq-visible:end -->")
idx_path.write_text(
    idx[:vstart] + "<!-- faq-visible:start -->" + visible + "<!-- faq-visible:end -->" + idx[vend:],
    encoding="utf-8")

(ROOT / "llms.txt").write_text(llms_text, encoding="utf-8")
print(f"wrote FAQ ({len(faq)} answers), benchmarks.html ({(ROOT/'benchmarks.html').stat().st_size} bytes) and llms-full.txt ({(ROOT/'llms-full.txt').stat().st_size} bytes)")
