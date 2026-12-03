#!/usr/bin/env python3
"""Tool-using coding smoke test for Inkling-2-Mini GGUFs on a T4.

Starts llama-server, exposes read_file / write_file / list_dir / run_tests,
and runs two small multi-file bug fixes. The point is to measure the full
agent loop (prefill + decode + tool calls), not just a single completion.

Usage:
  python3 bench_agent.py <gguf> <label> [ctx] [kv]

kv is "", q8_0 or q4_0. Empty means llama.cpp's default F16 cache.
Rows append to the same CSV as bench_ora.py.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bench_ora as bo

TASKS = [
    {
        "name": "range_inclusive",
        "files": {
            "src/ranges.py": (
                "def parse_range(text):\n"
                "    start, end = text.split('-')\n"
                "    return list(range(int(start), int(end)))\n"
            ),
            "test_task.py": (
                "from src.ranges import parse_range\n"
                "assert parse_range('2-5') == [2, 3, 4, 5]\n"
                "assert parse_range('0-0') == [0]\n"
                "print('PASS')\n"
            ),
        },
        "prompt": (
            "The test in test_task.py fails. Inspect the source, fix the bug, "
            "and run the test. Do not edit test_task.py. Reply DONE when it passes."
        ),
    },
    {
        "name": "missing_import",
        "files": {
            "src/mathutils.py": (
                "def average(values):\n"
                "    return sum(values) / len(values)\n"
            ),
            "src/stats.py": (
                "from src.mathutils import mean\n"
                "\n"
                "def center(values):\n"
                "    return [v - mean(values) for v in values]\n"
            ),
            "test_task.py": (
                "from src.stats import center\n"
                "assert center([1, 2, 3]) == [-1, 0, 1]\n"
                "assert center([2, 2]) == [0, 0]\n"
                "print('PASS')\n"
            ),
        },
        "prompt": (
            "The test in test_task.py fails with an ImportError. Read both "
            "source files, fix the code, and run the test. Do not edit "
            "test_task.py. Reply DONE when it passes."
        ),
    },
]

HARD_TASKS = [
    {
        "name": "textstats_multifile",
        "max_turns": 12,
        "files": {
            "src/textstats.py": (
                "def word_count(text):\n"
                "    return len(text.split())\n"
                "\n"
                "def top_words(text, n=3):\n"
                "    counts = {}\n"
                "    for word in text.lower().split():\n"
                "        counts[word] = counts.get(word, 0) + 1\n"
                "    return sorted(counts.items(), key=lambda item: item[1])[:n]\n"
            ),
            "src/report.py": (
                "from src.textstats import word_count, top_words\n"
                "\n"
                "def summarize(text):\n"
                "    return {\n"
                "        'words': word_count(text),\n"
                "        'top': top_words(text, 5)[:2],\n"
                "    }\n"
            ),
            "test_task.py": (
                "from src.textstats import word_count, top_words\n"
                "from src.report import summarize\n"
                "assert word_count('') == 0\n"
                "assert word_count('one two  three') == 3\n"
                "assert top_words('a b b c c c') == [('c', 3), ('b', 2), ('a', 1)]\n"
                "assert top_words('Hello, hello! world') == [('hello', 2), ('world', 1)]\n"
                "assert summarize('a b b') == {'words': 3, 'top': [('b', 2), ('a', 1)]}\n"
                "assert summarize('') == {'words': 0, 'top': []}\n"
                "print('PASS')\n"
            ),
        },
        "prompt": (
            "This small text-report package has multiple failing tests. Read both "
            "source files and the test, fix the word counting, punctuation handling, "
            "ordering, and the report summary. Do not edit test_task.py. "
            "Run the test and reply DONE when it passes."
        ),
    },
    {
        "name": "lru_cache",
        "max_turns": 12,
        "files": {
            "src/cache.py": (
                "class LRUCache:\n"
                "    def __init__(self, capacity):\n"
                "        self.capacity = capacity\n"
                "\n"
                "    def get(self, key):\n"
                "        raise NotImplementedError\n"
                "\n"
                "    def put(self, key, value):\n"
                "        raise NotImplementedError\n"
            ),
            "test_task.py": (
                "from src.cache import LRUCache\n"
                "cache = LRUCache(2)\n"
                "cache.put(1, 1)\n"
                "cache.put(2, 2)\n"
                "assert cache.get(1) == 1\n"
                "cache.put(3, 3)\n"
                "assert cache.get(2) is None\n"
                "cache.put(4, 4)\n"
                "assert cache.get(1) is None\n"
                "assert cache.get(3) == 3\n"
                "assert cache.get(4) == 4\n"
                "print('PASS')\n"
            ),
        },
        "prompt": (
            "Implement an LRU cache in src/cache.py. It needs a capacity, get(key) "
            "returning None when missing, and put(key, value) that evicts the least "
            "recently used entry. Do not edit test_task.py. Run the test and reply DONE."
        ),
    },
]

TOOLS = [
    {"type": "function", "function": {
        "name": "list_dir",
        "description": "List files in a directory under the repository root.",
        "parameters": {"type": "object", "properties": {
            "path": {"type": "string", "description": "Relative path, default ."}},
            "required": []}}},
    {"type": "function", "function": {
        "name": "read_file",
        "description": "Read a UTF-8 text file under the repository root.",
        "parameters": {"type": "object", "properties": {
            "path": {"type": "string"}}, "required": ["path"]}}},
    {"type": "function", "function": {
        "name": "write_file",
        "description": "Overwrite a UTF-8 text file. Test files are read-only.",
        "parameters": {"type": "object", "properties": {
            "path": {"type": "string"},
            "content": {"type": "string"}}, "required": ["path", "content"]}}},
    {"type": "function", "function": {
        "name": "run_tests",
        "description": "Run test_task.py in the repository root.",
        "parameters": {"type": "object", "properties": {}, "required": []}}},
]


def safe_path(root, path):
    root = os.path.realpath(root)
    p = os.path.realpath(os.path.join(root, path))
    if os.path.commonpath([root, p]) != root:
        raise ValueError("path escapes the repository")
    return p


def exec_tool(root, name, args):
    if name == "list_dir":
        p = safe_path(root, args.get("path") or ".")
        return "\n".join(sorted(os.listdir(p))) or "(empty)"
    if name == "read_file":
        p = safe_path(root, args["path"])
        with open(p, "r", errors="replace") as f:
            return f.read()[:6000]
    if name == "write_file":
        if os.path.basename(args["path"]).startswith("test"):
            return "error: test files are read-only"
        p = safe_path(root, args["path"])
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            f.write(args["content"])
        return "ok"
    if name == "run_tests":
        p = subprocess.run([sys.executable, "test_task.py"], cwd=root,
                           capture_output=True, text=True, timeout=120)
        out = (p.stdout + p.stderr)[-3000:]
        return f"exit={p.returncode}\n{out}"
    return f"error: unknown tool {name}"


def run_task(root, task, port, ctx, kv):
    for rel, content in task["files"].items():
        p = safe_path(root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            f.write(content)
    test_text = task["files"]["test_task.py"]

    messages = [
        {"role": "system", "content":
         "You are a coding agent. Use the tools. Do not edit test files."},
        {"role": "user", "content": task["prompt"]},
    ]
    calls = 0
    turns = 0
    prompt_tokens = 0
    output_tokens = 0
    prompt_ms = 0
    output_ms = 0
    t0 = time.time()
    for turn in range(task.get("max_turns", 8)):
        turns = turn + 1
        body = {"model": "inkling-2-mini", "messages": messages,
                "tools": TOOLS, "tool_choice": "auto",
                "temperature": 0, "max_tokens": 512, "stream": False}
        resp = bo.post(f"http://127.0.0.1:{port}/v1/chat/completions", body)
        timings = resp.get("timings") or {}
        prompt_tokens += int(timings.get("prompt_n") or 0)
        output_tokens += int(timings.get("predicted_n") or 0)
        prompt_ms += float(timings.get("prompt_ms") or 0)
        output_ms += float(timings.get("predicted_ms") or 0)
        msg = resp.get("choices", [{}])[0].get("message") or {}
        tcs = msg.get("tool_calls") or []
        assistant = {"role": "assistant", "content": msg.get("content") or ""}
        if tcs:
            assistant["tool_calls"] = tcs
        messages.append(assistant)
        if not tcs:
            if turn == 0:
                messages.append({"role": "user", "content":
                                 "Use the tools to edit the source file, then run the tests."})
                continue
            break
        for tc in tcs:
            calls += 1
            fn = tc.get("function") or {}
            try:
                args = fn.get("arguments") or {}
                if isinstance(args, str):
                    args = json.loads(args)
                result = exec_tool(root, fn.get("name"), args)
            except Exception as e:
                result = f"error: {e}"
            messages.append({"role": "tool",
                             "tool_call_id": tc.get("id", ""),
                             "content": result})
    # Restore the test even if the model ignored the read-only rule.
    with open(os.path.join(root, "test_task.py"), "w") as f:
        f.write(test_text)
    p = subprocess.run([sys.executable, "test_task.py"], cwd=root,
                       capture_output=True, text=True, timeout=120)
    passed = p.returncode == 0
    wall = time.time() - t0
    bo.row(engine="llama.cpp-agent", quant=task["name"], gpus=1, ctx=ctx,
           wall_s=f"{wall:.1f}",
           prompt_tok_s=f"{prompt_tokens / (prompt_ms / 1000):.1f}" if prompt_ms else "",
           decode_tok_s=f"{output_tokens / (output_ms / 1000):.1f}" if output_ms else "",
           tool_calls=calls, exit_code=0 if passed else 2,
           note=f"model={task.get('label', '')} turns={turns} pass={'yes' if passed else 'no'} kv={kv or 'f16'}")


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    gguf, label = sys.argv[1], sys.argv[2]
    ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 16384
    kv = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] != "-" else ""
    os.makedirs(bo.LOGS, exist_ok=True)
    if not os.path.exists(bo.CSV):
        import csv
        with open(bo.CSV, "w", newline="") as f:
            csv.writer(f).writerow(bo.HEADER)

    port = 8096
    log = f"{bo.LOGS}/agent_{label.replace('/', '_')}.log"
    cmd = [bo.SERVER, "-m", gguf, "--jinja", "--ctx-size", str(ctx),
           "-b", "1024", "-ub", "512", "-np", "1", "-ngl", "99", "-sm", "none",
           "--host", "127.0.0.1", "--port", str(port),
           "--chat-template-kwargs", json.dumps({"reasoning_effort": os.environ.get("BENCH_REASONING", "none")}),
           "--no-warmup", "--metrics"]
    if os.environ.get("BENCH_FA"):
        cmd += ["-fa", os.environ["BENCH_FA"]]
    if kv:
        cmd += ["-ctk", kv, "-ctv", kv]
    stop, _ = bo.sampler()
    proc = subprocess.Popen(cmd, env=bo.ENV, stdout=open(log, "w"),
                            stderr=subprocess.STDOUT)
    try:
        if not bo.wait_server(log, port):
            bo.row(engine="llama.cpp-agent", quant="server", gpus=1, ctx=ctx,
                   exit_code=1, note=f"model={label} server failed to start")
            return
        tasks = HARD_TASKS if os.environ.get("BENCH_TASK_SET") == "hard" else TASKS
        for task in tasks:
            task["label"] = label
            root = tempfile.mkdtemp(prefix="inkling-agent-")
            try:
                run_task(root, task, port, ctx, kv)
            except Exception as e:
                bo.row(engine="llama.cpp-agent", quant=task["name"], gpus=1,
                       ctx=ctx, exit_code=1,
                       note=f"model={label} failed: {e}")
            finally:
                shutil.rmtree(root, ignore_errors=True)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=15)
        except Exception:
            proc.kill()
        stop.set()
        time.sleep(2)


if __name__ == "__main__":
    main()
