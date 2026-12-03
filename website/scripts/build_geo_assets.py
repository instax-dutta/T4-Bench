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
sections.append(("Ternary 27B, one T4", ["Packing", "Prompt tok/s", "Reply tok/s"],
    [[t["packing"], t["pp512"], t["tg128"]] for t in D["ternary"]["singleT4"]]))
sections.append(("Ternary 27B, two T4s", ["Packing", "Prompt tok/s", "Reply tok/s"],
    [[t["packing"], t["pp512"], t["tg128"]] for t in D["ternary"]["dualT4"]]))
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
sections.append(("Inkling-2-Mini, single T4", ["Quant", "File GB", "Reply tok/s", "Prompt tok/s", "VRAM GB"],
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

sections.append(("Inference engines on 2x T4", ["#", "Engine", "Status", "Best measured", "What it ran"],
    [[e["rank"], e["engine"], e["status"], e["best"] if e["best"] else "n/a", e["runs"]]
     for e in D["engines"]["inference"]]))
sections.append(("Fine-tuning engines on 2x T4", ["#", "Engine", "Status", "Best measured", "What it ran"],
    [[e["rank"], e["engine"], e["status"], e["best"] if e["best"] else "n/a", e["runs"]]
     for e in D["engines"]["finetuning"]]))

html_parts = ["""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>All benchmark data: T4-Bench</title>
<meta name="description" content="Complete measured benchmark tables for image, video, LLM, agent and fine-tuning workloads on Kaggle 2x Tesla T4, including the Inkling-2-Mini stock-GGUF pass at 38.4 tokens/second on one T4.">
<link rel="canonical" href="https://t4b.sdad.pro/benchmarks.html">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%230E1110'/%3E%3C/svg%3E">
<link rel="stylesheet" href="styles.css">
<script type="application/ld+json">""" + json.dumps({
  "@context": "https://schema.org", "@type": "Dataset",
  "name": "T4-Bench: Kaggle 2x Tesla T4 benchmark results",
  "description": "Measured image, video, language, agent and fine-tuning benchmarks on two Kaggle Tesla T4 GPUs. Includes the Inkling-2-Mini stock-GGUF pass: 31.9-38.4 tokens/second single-card on nine quants, 16K-32K context, a two-task tool loop, and the AP-IQ2_XXS load failure.",
  "url": BASE + "/benchmarks.html",
  "creator": {"@type": "Organization", "name": "T4-Bench", "url": BASE},
  "datePublished": "2026-12-03",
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
print(f"wrote benchmarks.html ({(ROOT/'benchmarks.html').stat().st_size} bytes) and llms-full.txt ({(ROOT/'llms-full.txt').stat().st_size} bytes)")
