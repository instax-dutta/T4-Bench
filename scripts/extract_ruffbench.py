#!/usr/bin/env python3
"""Extract measured T4 benchmark tables from the copied research reports."""
import csv, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "benchmarks/llm-and-training/sources"
OUT = ROOT / "benchmarks/llm-and-training/extracted.json"


def cells(line):
    if not line.strip().startswith("|"):
        return None
    parts = [p.strip() for p in line.strip().strip("|").split("|")]
    if all(re.fullmatch(r":?-{2,}:?", p) for p in parts):
        return "sep"
    return parts


def tables(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    out, cur = [], []
    for line in lines:
        c = cells(line)
        if c is None:
            if len(cur) >= 2:
                out.append(cur)
            cur = []
            continue
        if c == "sep":
            continue
        cur.append(c)
    if len(cur) >= 2:
        out.append(cur)
    return out


def by_header(tabs, *needles):
    for t in tabs:
        h = " ".join(t[0]).lower()
        if all(n.lower() in h for n in needles):
            return t
    raise KeyError(needles)


def rows(t):
    return [dict(zip(t[0], r)) for r in t[1:]]


def num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", str(s).replace(",", ""))
    return float(m.group()) if m else None


def load(name):
    return tables(SRC / name)


llm = load("2x Tesla T4 Kaggle Benchmarks.md")
soup = load("Soup vs Unsloth Fine-Tuning Benchmark Tesla T4 2026.md")
spark = load("Spark X2.5 Agentic Benchmark Report.md")
bonsai = load("Ternary Bonsai 2 27B Benchmark Report.md")

scoreboard = []
for r in rows(by_header(llm, "model", "decode warm", "prefill warm")):
    scoreboard.append({
        "model": r["Model"],
        "sizeGB": num(r.get("File", "")),
        "vramGB": num(r.get("VRAM", "")),
        "decodeTokS": num(r.get("Decode warm", "")),
        "prefillTokS": num(r.get("Prefill warm", "")),
        "gpus": r.get("GPUs used", ""),
    })

concurrency = []
for r in rows(by_header(llm, "agents", "aggregate wall")):
    concurrency.append({"agents": num(r["Agents"]), "perAgent": r["Per-agent"],
                        "aggregate": r["Aggregate wall"]})

tool_eval = [{"metric": r["Metric"], "score": r["Score"]}
             for r in rows(by_header(llm, "metric", "score"))]

soup_results = []
for r in rows(by_header(soup, "arm", "peak vram", "final loss")):
    soup_results.append({"arm": r["Arm"], "result": r["Result"],
                         "peakMiB": num(r["Peak VRAM"]), "loss": num(r["Final loss"])})
soup_quality = [{"adapter": r["Adapter"], "loss": num(r["Held-out loss"])}
                for r in rows(by_header(soup, "adapter", "held-out loss"))]
soup_steps = [{"arm": r["Arm"], "step": r["Median step"], "note": r["Note"]}
              for r in rows(by_header(soup, "arm", "median step"))]

spark_infer = []
for t in tables(SRC / "Spark X2.5 Agentic Benchmark Report.md"):
    if t[0][:2] == ["Metric", "1.7B"]:
        for r in rows(t):
            spark_infer.append({"metric": r["Metric"], "small": r["1.7B"], "large": r["4B"]})
        break
spark_tasks = [{"task": r["Task"], "small": r["1.7B"], "large": r["4B"]}
               for r in rows(by_header(spark, "task", "1.7b", "4b"))]

bonsai_single = []
bonsai_dual = []
for t in tables(SRC / "Ternary Bonsai 2 27B Benchmark Report.md"):
    h = " ".join(t[0])
    if "pp512" in h and "tg128" in h:
        target = bonsai_dual if "vs single" in h else bonsai_single
        for r in rows(t):
            target.append({"packing": r.get("Packing", r.get("packing")),
                           "pp512": num(list(r.values())[1]),
                           "tg128": num(list(r.values())[2])})
bonsai_ctx = []
for t in tables(SRC / "Ternary Bonsai 2 27B Benchmark Report.md"):
    if t[0][:2] == ["Context", "VRAM total"]:
        for r in rows(t):
            bonsai_ctx.append({"context": r["Context"], "vram": r["VRAM total"], "notes": r["Notes"]})
        break

# Bonsai 2.5 and the Spark 1.7B prompt row are captured as raw CSV rows.
BONSAI25_CSV = ROOT / "benchmarks/llm-and-training/results/bonsai25_results.csv"
bonsai25 = None
if BONSAI25_CSV.exists():
    raw = list(csv.DictReader(open(BONSAI25_CSV, encoding="utf-8")))
    def nrow(r, key):
        return num(r.get(key, ""))
    def file_obj(prefix, name, runtime):
        single = {}
        peak = 0
        for r in raw:
            if r["engine"] == "llama.cpp" and r["quant"] == prefix and r["gpus"] == "1":
                single[int(nrow(r, "pp"))] = (nrow(r, "prompt_tok_s"), nrow(r, "decode_tok_s"))
                peak = max(peak, int(nrow(r, "peak_gpu0_mib") or 0))
        dual = next((r for r in raw if r["engine"] == "llama.cpp" and r["quant"] == prefix
                     and r["gpus"] == "2" and r["pp"] == "512"), None)
        passed = sum(1 for r in raw if r["engine"] == "llama.cpp-agent"
                     and f"model={prefix}" in r["note"] and "pass=yes" in r["note"])
        return {
            "id": prefix.split("-")[-1], "name": name, "sizeGiB": 7.15 if prefix.endswith("q2") else 5.58,
            "runtime": runtime,
            "prefill512": single.get(512, (None, None))[0], "decode512": single.get(512, (None, None))[1],
            "prefill4k": single.get(4096, (None, None))[0], "decode4k": single.get(4096, (None, None))[1],
            "prefill16k": single.get(16384, (None, None))[0], "decode16k": single.get(16384, (None, None))[1],
            "prefill32k": single.get(32768, (None, None))[0], "decode32k": single.get(32768, (None, None))[1],
            "prefill64k": single.get(65536, (None, None))[0], "decode64k": single.get(65536, (None, None))[1],
            "peak1gpuMiB": peak, "agent": f"{passed}/2",
            "dual": None if dual is None else {"prefill512": nrow(dual, "prompt_tok_s"), "decode512": nrow(dual, "decode_tok_s")}
        }
    q2 = file_obj("bonsai25-q2", "Bonsai 2.5 Q2_0", "stock llama.cpp b12858")
    ptq = file_obj("bonsai25-ptq", "Bonsai 2.5 PTQ1_0", "PrismML llama.cpp b12232")
    ctx = []
    for r in raw:
        if r["engine"] == "llama.cpp-context":
            ctx.append({
                "model": "Bonsai 2.5 Q2_0" if r["quant"] == "bonsai25-q2" else "Bonsai 2.5 PTQ1_0",
                "cards": "1 T4" if r["gpus"] == "1" else "2 T4s",
                "context": f"{int(nrow(r, 'ctx')):,}",
                "vram": f"{int(nrow(r, 'peak_gpu0_mib'))/1024 + (int(nrow(r, 'peak_gpu1_mib'))/1024 if r['gpus'] == '2' else 0):.1f} GB total",
                "result": r["note"]
            })
    mtp = []
    vision = []
    swe = []
    for r in raw:
        note = r.get("note", "")
        if r["engine"] == "llama.cpp-mtp":
            mtp.append({
                "model": "Q2_0" if "q2" in r["quant"] else "PTQ1_0",
                "mode": "on" if r["quant"].endswith("mtp") else "off",
                "prefill": nrow(r, "prompt_tok_s"), "decode": nrow(r, "decode_tok_s"),
                "wall": nrow(r, "wall_s"),
                "draft": int(re.search(r"draft=(\d+)", note).group(1)) if re.search(r"draft=(\d+)", note) else None,
                "accepted": int(re.search(r"accepted=(\d+)", note).group(1)) if re.search(r"accepted=(\d+)", note) else None,
                "note": note
            })
        elif r["engine"] == "llama.cpp-vision":
            vision.append({"model": "Q2_0" if "q2" in r["quant"] else "PTQ1_0",
                           "wall": nrow(r, "wall_s"), "decode": nrow(r, "decode_tok_s"),
                           "prompt": nrow(r, "prompt_tok_s")})
        elif r["engine"] == "llama.cpp-agent" and r["quant"] in ("textstats_multifile", "lru_cache"):
            swe.append({"task": r["quant"], "model": "Q2_0" if "q2" in note else "PTQ1_0",
                        "pass": "pass=yes" in note, "turns": int(num(note.split("turns=")[1])) if "turns=" in note else None,
                        "wall": nrow(r, "wall_s"), "tools": nrow(r, "tool_calls")})
    bonsai25 = {
        "files": [q2, ptq],
        "dual": [{"id": "q2", "name": q2["name"], "prefill512": q2["dual"]["prefill512"], "decode512": q2["dual"]["decode512"]},
                 {"id": "ptq", "name": ptq["name"], "prefill512": ptq["dual"]["prefill512"], "decode512": ptq["dual"]["decode512"]}],
        "context": ctx,
        "agent": [{"model": q2["name"], "pass": q2["agent"]}, {"model": ptq["name"], "pass": ptq["agent"]}],
        "mtp": mtp, "vision": vision, "swe": swe
    }
    spark_row = next((r for r in raw if r["engine"] == "llama.cpp" and r["quant"] == "spark-1.7b-q4" and r["pp"] == "512"), None)
    if spark_row:
        for m in scoreboard:
            if m["model"] == "XHToken Spark-X2.5-1.7B":
                m["prefillTokS"] = nrow(spark_row, "prompt_tok_s")
                m["prefill4kTokS"] = nrow(next((r for r in raw if r["engine"] == "llama.cpp" and r["quant"] == "spark-1.7b-q4" and r["pp"] == "4096"), spark_row), "prompt_tok_s")
                m["prefillNote"] = "llama.cpp b12858, Q4_K_M, pp512/pp4096, 3 reps"

data = {
    "sourceFiles": [p.name for p in sorted(SRC.glob("*.md"))],
    "hardware": "2x NVIDIA Tesla T4 15 GB, 31 GB RAM, 4 vCPU, Kaggle",
    "llmScoreboard": scoreboard,
    "agentConcurrency": concurrency,
    "toolEval": tool_eval,
    "fineTuning": {"results": soup_results, "quality": soup_quality, "steps": soup_steps},
    "spark": {"inference": spark_infer, "tasks": spark_tasks},
    "ternary": {"singleT4": bonsai_single, "dualT4": bonsai_dual, "context": bonsai_ctx},
}
if bonsai25:
    data["bonsai25"] = bonsai25
OUT.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")
print("scoreboard", len(scoreboard), "concurrency", len(concurrency), "toolEval", len(tool_eval))
print("soup", len(soup_results), len(soup_quality), len(soup_steps),
      "spark", len(spark_infer), len(spark_tasks), "bonsai", len(bonsai_single), len(bonsai_dual), len(bonsai_ctx))
