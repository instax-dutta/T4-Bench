#!/usr/bin/env python3
"""Benchmark Ora Inkling-2-Mini GGUFs on Tesla T4.

Modes:
  bench <gguf> <quant> <pp> <tg> [gpus] [ctx]
  chat <gguf> <quant> [draft] [mmproj]
  vision <gguf> <quant> <mmproj>
  vllm-preflight

Rows append to /workspace/weights/ora_results.csv and mirror to
/kaggle/working/ora_results.csv after every write.
"""
import base64
import csv
import json
import os
import re
import subprocess
import sys
import threading
import time
import urllib.request

W = "/workspace/weights"
ORA = f"{W}/ora"
CSV = f"{W}/ora_results.csv"
LOGS = f"{W}/logs"
BIN = os.environ.get("LLAMA_BIN", "/workspace/llama_b12858/llama-b12858/llama-bench")
SERVER = BIN.replace("llama-bench", "llama-server")
CUDART = os.environ.get("CUDART_PATH", "")
HEADER = ["engine", "quant", "pp", "tg", "gpus", "ctx", "wall_s",
          "prompt_tok_s", "decode_tok_s", "peak_gpu0_mib", "peak_gpu1_mib",
          "tool_calls", "exit_code", "note"]
ENV = dict(os.environ)
ENV["LD_LIBRARY_PATH"] = ":".join(x for x in [
    "/usr/local/nvidia/lib64", CUDART, os.path.dirname(BIN)] if x)


def sh(cmd, timeout=1800, log=None):
    out = open(log, "w") if log else subprocess.DEVNULL
    try:
        p = subprocess.run(cmd, env=ENV, stdout=out, stderr=subprocess.STDOUT,
                           timeout=timeout)
        return p.returncode
    finally:
        if log:
            out.close()


def sampler():
    stop = threading.Event()
    peaks = {}

    def run():
        while not stop.is_set():
            try:
                out = subprocess.run(
                    ["nvidia-smi", "--query-gpu=index,memory.used",
                     "--format=csv,noheader,nounits"],
                    capture_output=True, text=True, env=ENV, timeout=5)
                for line in out.stdout.strip().splitlines():
                    i, used = [x.strip() for x in line.split(",")]
                    peaks[int(i)] = max(peaks.get(int(i), 0), int(used))
            except Exception:
                pass
            stop.wait(1.0)

    t = threading.Thread(target=run, daemon=True)
    t.start()
    return stop, peaks


def row(**kw):
    new = not os.path.exists(CSV) or os.path.getsize(CSV) == 0
    with open(CSV, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(HEADER)
        w.writerow([kw.get(k, "") for k in HEADER])
    try:
        subprocess.run(["cp", CSV, "/kaggle/working/ora_results.csv"], timeout=30)
    except Exception:
        pass
    print("[row]", kw, flush=True)


def bench(gguf, quant, pp, tg, gpus, ctx=None):
    # llama-bench has no -c; it sizes the context from -p and -n.
    cmd = [BIN, "-m", gguf, "-p", str(pp), "-n", str(tg), "-r", os.environ.get("BENCH_REPS", "3")]
    if os.environ.get("BENCH_FA"):
        cmd += ["-fa", os.environ["BENCH_FA"]]
    if gpus == "1":
        cmd += ["-ngl", "99", "-sm", "none"]
    else:
        cmd += ["-ngl", "99"]
    stop, peaks = sampler()
    t0 = time.time()
    code = sh(cmd, log=f"{LOGS}/ora_bench_{quant}_{pp}.log")
    wall = time.time() - t0
    stop.set()
    time.sleep(2)
    text = open(f"{LOGS}/ora_bench_{quant}_{pp}.log").read()
    pt = dt = ""
    for line in text.splitlines():
        if line.startswith("|") and (f"pp{pp}" in line or f"pp {pp}" in line):
            pt = line.rsplit("|", 2)[-2].strip()
        if line.startswith("|") and (f"tg{tg}" in line or f"tg {tg}" in line):
            dt = line.rsplit("|", 2)[-2].strip()
    row(engine="llama.cpp", quant=quant, pp=pp, tg=tg, gpus=gpus,
        ctx="auto", wall_s=f"{wall:.1f}", prompt_tok_s=pt,
        decode_tok_s=dt, peak_gpu0_mib=peaks.get(0, 0),
        peak_gpu1_mib=peaks.get(1, 0), exit_code=code,
        note=f"target_ctx={ctx or 'default'}")


def wait_server(log, port, timeout=300):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            if "listening" in open(log, errors="replace").read():
                return True
        except Exception:
            pass
        time.sleep(2)
    return False


def post(url, body, timeout=900):
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def chat(gguf, quant, draft=None, mmproj=None, ctx=4096):
    port = 8099 if not draft else 8098
    log = f"{LOGS}/ora_chat_{quant}_{'draft' if draft else 'plain'}.log"
    cmd = [SERVER, "-m", gguf, "--jinja", "--ctx-size", str(ctx),
           "-b", "1024", "-ub", "512", "-np", "1", "-ngl", "99", "-sm", "none",
           "--host", "127.0.0.1", "--port", str(port),
           "--chat-template-kwargs", json.dumps({"reasoning_effort": os.environ.get("BENCH_REASONING", "none")}),
           "--no-warmup", "--metrics"]
    if os.environ.get("BENCH_FA"):
        cmd += ["-fa", os.environ["BENCH_FA"]]
    if mmproj:
        cmd += ["--mmproj", mmproj]
    if draft:
        cmd += ["-md", draft, "--spec-type", "draft-dspark",
                "--spec-draft-n-max", "2", "-ngld", "99"]
    stop, peaks = sampler()
    proc = subprocess.Popen(cmd, env=ENV, stdout=open(log, "w"),
                            stderr=subprocess.STDOUT)
    try:
        if not wait_server(log, port):
            row(engine="llama.cpp", quant=quant, gpus=1, ctx=ctx,
                exit_code=1, note="server failed to start")
            return
        body = {
            "model": "inkling-2-mini",
            "messages": [{"role": "user", "content":
                          "Read the failing Python file and fix the off-by-one bug in parse_range. Reply with one sentence."}],
            "temperature": 0,
            "max_tokens": 256,
            "tools": [{"type": "function", "function": {
                "name": "read_file",
                "description": "Read a file from the workspace",
                "parameters": {"type": "object",
                               "properties": {"path": {"type": "string"}},
                               "required": ["path"]}}}],
        }
        t0 = time.time()
        resp = post(f"http://127.0.0.1:{port}/v1/chat/completions", body)
        wall = time.time() - t0
        timings = resp.get("timings", {})
        msg = resp.get("choices", [{}])[0].get("message", {})
        tool_calls = len(msg.get("tool_calls") or [])
        row(engine="llama.cpp", quant=quant, gpus=1, ctx=ctx,
            wall_s=f"{wall:.1f}",
            prompt_tok_s=timings.get("prompt_per_second", ""),
            decode_tok_s=timings.get("predicted_per_second", ""),
            tool_calls=tool_calls, exit_code=0,
            note=f"draft={'yes' if draft else 'no'} mmproj={'yes' if mmproj else 'no'}")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=15)
        except Exception:
            proc.kill()
        stop.set()
        time.sleep(2)


def vision(gguf, quant, mmproj, ctx=4096):
    port = 8097
    log = f"{LOGS}/ora_vision_{quant}.log"
    cmd = [SERVER, "-m", gguf, "--mmproj", mmproj, "--jinja",
           "-fa", os.environ.get("BENCH_FA", "on"),
           "--ctx-size", str(ctx), "-b", "1024", "-ub", "512", "-np", "1",
           "-ngl", "99", "-sm", "none", "--host", "127.0.0.1",
           "--port", str(port), "--chat-template-kwargs",
           json.dumps({"reasoning_effort": os.environ.get("BENCH_REASONING", "none")}),
           "--no-warmup", "--metrics"]
    stop, peaks = sampler()
    proc = subprocess.Popen(cmd, env=ENV, stdout=open(log, "w"),
                            stderr=subprocess.STDOUT)
    try:
        if not wait_server(log, port):
            row(engine="llama.cpp-vision", quant=quant, gpus=1, ctx=ctx,
                exit_code=1, note="server failed to start")
            return
        image = base64.b64encode(open(f"{W}/ora_bench_image.jpg", "rb").read()).decode()
        body = {"model": "inkling-2-mini", "max_tokens": 128,
                "temperature": 0,
                "messages": [{"role": "user", "content": [
                    {"type": "image_url", "image_url": {"url":
                     "data:image/jpeg;base64," + image}},
                    {"type": "text", "text": "Describe this image in one sentence."}]}]}
        t0 = time.time()
        resp = post(f"http://127.0.0.1:{port}/v1/chat/completions", body)
        wall = time.time() - t0
        timings = resp.get("timings", {})
        row(engine="llama.cpp-vision", quant=quant, gpus=1, ctx=ctx,
            wall_s=f"{wall:.1f}",
            prompt_tok_s=timings.get("prompt_per_second", ""),
            decode_tok_s=timings.get("predicted_per_second", ""),
            exit_code=0, note="image chat")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=15)
        except Exception:
            proc.kill()
        stop.set()
        time.sleep(2)


def vllm_preflight():
    try:
        import torch
        cap = torch.cuda.get_device_capability(0)
        note = f"SM{cap[0]}{cap[1]} is below vLLM Inkling minimum SM80"
    except Exception as e:
        note = f"preflight failed: {e}"
    row(engine="vllm", quant="preflight", gpus=1, exit_code=1, note=note)


def main():
    os.makedirs(LOGS, exist_ok=True)
    if not os.path.exists(CSV):
        with open(CSV, "w", newline="") as f:
            csv.writer(f).writerow(HEADER)
    mode = sys.argv[1]
    if mode == "bench":
        bench(sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]),
              sys.argv[6] if len(sys.argv) > 6 else "1",
              sys.argv[7] if len(sys.argv) > 7 else None)
    elif mode == "chat":
        chat(sys.argv[2], sys.argv[3],
             sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] != "-" else None,
             sys.argv[5] if len(sys.argv) > 5 and sys.argv[5] != "-" else None)
    elif mode == "vision":
        vision(sys.argv[2], sys.argv[3], sys.argv[4])
    elif mode == "vllm-preflight":
        vllm_preflight()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
