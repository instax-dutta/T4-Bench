#!/bin/bash
# Ora Inkling-2-Mini GGUF benchmark on 2x Tesla T4.
# Run on a fresh VM:
#   nohup bash /workspace/sweep_ora.sh > /workspace/weights/logs/sweep_ora.log 2>&1 &
#
# The Ora GGUFs are llama.cpp b12858 compatible and fit one T4.
# vLLM is recorded as a preflight failure: Inkling requires SM80+ and
# vLLM nightly; T4 is SM75.
set -u
W=/workspace/weights
ORA=$W/ora
B=/workspace/bench_ora.py
CSV=$W/ora_results.csv
LOG=$W/logs/sweep_ora.log
mkdir -p "$ORA" "$W/logs"
touch "$CSV"
export LLAMA_ROOT=/workspace/llama_b12858

disk_guard() {
  avail=$(df --output=avail -B1G / | tail -1)
  if [ "$avail" -lt 25 ]; then
    rm -rf "$HOME/.cache/huggingface" /root/.cache/pip 2>/dev/null
    sync
    avail=$(df --output=avail -B1G / | tail -1)
  fi
  if [ "$avail" -lt 25 ]; then
    echo "ABORT: only ${avail}G free" | tee -a "$W/logs/ora_abort.log"
    exit 1
  fi
}

done_row() { grep -q "^$1," "$CSV" 2>/dev/null; }

# --- prebuilt llama.cpp b12858, CUDA 12.8 (proved on this driver) ---
disk_guard
if [ ! -d "$LLAMA_ROOT" ]; then
  mkdir -p "$LLAMA_ROOT"
  cd "$LLAMA_ROOT"
  curl -sL -o prebuilt.tar.gz \
    https://github.com/ggml-org/llama.cpp/releases/download/b12858/llama-b12858-bin-ubuntu-cuda-12.8-x64.tar.gz
  curl -sL -o cudart.tar.gz \
    https://github.com/ggml-org/llama.cpp/releases/download/b12858/cudart-llama-b12858-bin-ubuntu-cuda-12.8-x64.tar.gz
  tar xzf prebuilt.tar.gz
  tar xzf cudart.tar.gz
fi
BIN_DIR=$(find "$LLAMA_ROOT" -maxdepth 2 -type f -name llama-bench -printf '%h\n' | head -1)
CUDART_DIR=$(find "$LLAMA_ROOT" -maxdepth 1 -type d -name 'cudart-*' | head -1)
export LLAMA_BIN="$BIN_DIR/llama-bench"
export CUDART_PATH="$CUDART_DIR"
export PATH="$BIN_DIR:/usr/local/cuda-13.0/bin:$PATH"
export LD_LIBRARY_PATH="/usr/local/nvidia/lib64:$CUDART_DIR:$BIN_DIR"

# --- model files ---
REV=bb3f8842fbaa865e000796de404d737b604b2728
for f in Inkling-2-Mini-Ora-2.4bpw.gguf Inkling-2-Mini-Ora-2.6bpw.gguf \
         mmproj-Inkling-2-Mini-BF16.gguf dspark-Inkling-2-Mini-Q8_0.gguf; do
  [ -f "$ORA/$f" ] || hf download oracomputing/Inkling-2-Mini-Ora-GGUF "$f" \
    --revision "$REV" --local-dir "$ORA" >> "$W/logs/ora_download.log" 2>&1
done
[ -f "$W/ora_bench_image.jpg" ] || curl -sL \
  https://huggingface.co/datasets/huggingface/documentation-images/resolve/main/p-blog/candy.JPG \
  -o "$W/ora_bench_image.jpg"

# --- throughput: 2.4 and 2.6 at short and agentic-prefill lengths ---
for q in 2.4bpw 2.6bpw; do
  f="$ORA/Inkling-2-Mini-Ora-$q.gguf"
  done_row "llama.cpp,$q,512" || python3 "$B" bench "$f" "$q" 512 256 1
  done_row "llama.cpp,$q,4096" || python3 "$B" bench "$f" "$q" 4096 256 1
done

# --- agentic coding prompt, plain and with DSpark on the 2.6bpw ---
done_row "llama.cpp,2.4bpw,chat" || python3 "$B" chat \
  "$ORA/Inkling-2-Mini-Ora-2.4bpw.gguf" "2.4bpw" - -
done_row "llama.cpp,2.6bpw,chat" || python3 "$B" chat \
  "$ORA/Inkling-2-Mini-Ora-2.6bpw.gguf" "2.6bpw" - -
done_row "llama.cpp,2.6bpw,draft" || python3 "$B" chat \
  "$ORA/Inkling-2-Mini-Ora-2.6bpw.gguf" "2.6bpw-draft" \
  "$ORA/dspark-Inkling-2-Mini-Q8_0.gguf" -

# --- vision on the 2.6bpw ---
done_row "llama.cpp-vision,2.6bpw" || python3 "$B" vision \
  "$ORA/Inkling-2-Mini-Ora-2.6bpw.gguf" "2.6bpw" \
  "$ORA/mmproj-Inkling-2-Mini-BF16.gguf"

# --- vLLM preflight: expected SM75 failure, no install ---
done_row "vllm,preflight" || python3 "$B" vllm-preflight
cp "$CSV" /kaggle/working/ora_results.csv 2>/dev/null || true

echo "ORA SWEEP COMPLETE"
