#!/usr/bin/env python3
"""Assert site headline figures agree with the underlying rows."""
import json, statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
raw = (ROOT / "data.js").read_text(encoding="utf-8")
data = json.loads(raw.split("window.BENCH_DATA = ", 1)[1].rsplit(";", 1)[0])

errs = []
w = data["winners"]
best_img = max(data["imageModels"], key=lambda m: m["bestThroughput"])
best_clip = max(data["imageModels"], key=lambda m: m["clip"])
steady = next(m for m in data["videoModels"] if m["id"] == "ltx_multi3_s4_f49")
cog = next(m for m in data["videoModels"] if m["id"] == "cog_s50_f49")
ratio = round(cog["wall"] / w["steadyClipSeconds"])

if w["imageThroughput"] != best_img["bestThroughput"]:
    errs.append("image winner throughput mismatch")
if abs(w["imageClip"] - best_clip["clip"]) > 0.0001:
    errs.append("image CLIP winner mismatch")
if abs(w["steadyClipSeconds"] - steady["perClip"]) > 0.15:
    errs.append("steady clip seconds mismatch")
if w["cogSeconds"] != cog["wall"]:
    errs.append("cog baseline mismatch")
if ratio != 38:
    errs.append(f"ratio should be 38x, computed {ratio}")
if not all(m["wall"] >= m["perClip"] * m["clips"] * 0.9 for m in data["videoModels"]):
    errs.append("per-clip time exceeds total wall time")

if len(data.get("llm", [])) < 6: errs.append("missing LLM rows")
if not data.get("fineTuning", {}).get("results"): errs.append("missing fine-tuning rows")
if len(data.get("spark", {}).get("tasks", [])) < 3: errs.append("missing agent tasks")
if not data.get("ternary", {}).get("singleT4"): errs.append("missing ternary rows")

# --- canonical index checks -------------------------------------------------
idx = data.get("index")
if not idx:
    errs.append("missing benchmark index")
else:
    ids = [r["id"] for r in idx["records"]] + [f["id"] for f in idx["failures"]]
    if len(ids) != len(set(ids)):
        errs.append("duplicate index ids")
    allowed_status = {"measured_pass", "measured_failure", "abandoned", "not_measured", "planned"}
    allowed_tier = {"recommended", "viable", "avoid", "failed"}
    allowed_protocol = {"warm", "warm batch", "cold", "cold included"}
    for r in idx["records"]:
        if r["status"] not in allowed_status:
            errs.append(f"{r['id']}: bad status {r['status']}")
        if r["recommendation"]["tier"] not in allowed_tier:
            errs.append(f"{r['id']}: bad tier")
        if r["protocol"] not in allowed_protocol:
            errs.append(f"{r['id']}: bad protocol {r['protocol']}")
        if r["status"] == "measured_pass":
            if not r["evidence"]["source"]:
                errs.append(f"{r['id']}: measured pass without source")
            elif not (ROOT.parent / r["evidence"]["source"]).exists():
                errs.append(f"{r['id']}: source file missing")
            if not any(v is not None for v in r["measurements"].values()):
                errs.append(f"{r['id']}: measured pass without a measurement")
        for task in r["tasks"]:
            if task not in {"chat", "coding", "agent", "long-context", "image", "video",
                            "vision", "finetuning"}:
                errs.append(f"{r['id']}: unknown task {task}")
    for f in idx["failures"]:
        if not f["cause"] or not f["evidence"]:
            errs.append(f"{f['id']}: failure without cause or evidence")
        if not (ROOT.parent / f["evidence"]).exists():
            errs.append(f"{f['id']}: failure evidence missing")
    covered = {t for r in idx["records"] if r["status"] == "measured_pass" for t in r["tasks"]}
    for needed in ["chat", "coding", "agent", "long-context", "image", "video", "vision", "finetuning"]:
        if needed not in covered:
            errs.append(f"no measured configuration covers {needed}")
    by_id = {r["id"]: r for r in idx["records"]}
    if by_id["inkling-drofn-32k"]["measurements"]["decodeTokS"] != data["inkling"]["pass"]["single"][0]["tg"]:
        errs.append("index Inkling number disagrees with chart")
    if by_id["bonsai25-ptq-1gpu"]["measurements"]["decodeTokS"] != data["bonsai25"]["files"][1]["decode512"]:
        errs.append("index Bonsai number disagrees with chart")
    if by_id["image-flux2-klein-4b"]["measurements"]["imagesPerHour"] != w["imageThroughput"]:
        errs.append("index image number disagrees with chart")
    ft_run = by_id["ft-unsloth-native"]["measurements"].get("secondsPerRun")
    if ft_run is None or abs(ft_run - 50 * 8.65) > 0.1:
        errs.append("planner fine-tune secondsPerRun is missing or wrong")

# --- GEO assets and FAQ agree with the generated data ----------------------
import re
faq_html = (ROOT / "index.html").read_text(encoding="utf-8")
m = re.search(r"<!-- faq:start -->(.*?)<!-- faq:end -->", faq_html, re.S)
if not m:
    errs.append("index.html has no FAQ markers")
else:
    faq = json.loads(re.search(r"<script type=\"application/ld\+json\">(.*?)</script>", m.group(1), re.S).group(1))
    if len(faq["mainEntity"]) < 8:
        errs.append("FAQ has fewer than 8 answers")
    long_answer = next((q["acceptedAnswer"]["text"] for q in faq["mainEntity"]
                        if "27B" in q["name"]), "")
    if "24.3 GB" not in long_answer or "29.46" not in long_answer:
        errs.append("FAQ long-context answer does not match Bonsai 2.5")
    if "26.2 GB total" in long_answer:
        errs.append("FAQ long-context answer still uses the old Bonsai 2 figure")
llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
for needle in ("benchmark-index.json", "24.3 GB total", "6.9 GiB"):
    if needle not in llms:
        errs.append(f"llms.txt missing {needle!r}")
if any(r["id"] == "ft-soup-backend-transformers-unsloth-blocked" for r in idx["records"]):
    errs.append("OOM fine-tune row is still listed as a measured pass")
for anchor in ("explore", "compare", "scale", "plan"):
    if f'id="{anchor}"' not in faq_html:
        errs.append(f"index.html is missing the {anchor} tool")

if errs:
    raise SystemExit("DATA FAIL: " + "; ".join(errs))
print(f"DATA OK: {best_img['name']} {best_img['bestThroughput']} img/h; "
      f"LTX {w['steadyClipSeconds']} s/clip; CogVideoX {cog['wall']} s; ratio {ratio}x")
