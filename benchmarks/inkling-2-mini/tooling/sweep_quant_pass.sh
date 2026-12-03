#!/bin/bash
# Inkling-2-Mini quant pass 1 on one Tesla T4.
# Run on a fresh VM:
#   nohup bash /workspace/sweep_quant_pass.sh > /workspace/weights/logs/sweep_quant.log 2>&1 &
#
# One model on disk at a time. Each row is appended immediately and mirrored
# to /kaggle/working by bench_ora.py. Files are deleted after their rows.
set -u
W=/workspace/weights
Q=$W/quants
B=/workspace/bench_ora.py
A=/workspace/bench_agent.py
CSV=$W/ora_results.csv
LOG=$W/logs/sweep_quant.log
mkdir -p "$Q" "$W/logs"
touch "$CSV"
export LLAMA_ROOT=/workspace/llama_b12858
export HF_XET_HIGH_PERFORMANCE=1
ulimit -s unlimited 2>/dev/null || true

disk_guard() {
  avail=$(df --output=avail -B1G / | tail -1)
  if [ "$avail" -lt 25 ]; then
    rm -rf "$HOME/.cache/huggingface" /root/.cache/pip 2>/dev/null
    sync
    avail=$(df --output=avail -B1G / | tail -1)
  fi
  if [ "$avail" -lt 25 ]; then
    echo "ABORT: only ${avail}G free" | tee -a "$W/logs/quant_abort.log"
    exit 1
  fi
}

done_row() { grep -q "^$1," "$CSV" 2>/dev/null; }

# --- prebuilt llama.cpp b12858, CUDA 12.8 ---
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

# repo|revision|file|label|max_context
# All are stock-GGUF / stock-llama.cpp files. Forks and >12.7 GiB files are
# intentionally absent: inkling2_loop has no practical cross-GPU split.
CANDIDATES=(
  "oracomputing/Inkling-2-Mini-Ora-GGUF|bb3f8842fbaa865e000796de404d737b604b2728|Inkling-2-Mini-Ora-2.6bpw.gguf|ora-2.6bpw|32768"
  "oracomputing/Inkling-2-Mini-Ora-GGUF|bb3f8842fbaa865e000796de404d737b604b2728|Inkling-2-Mini-Ora-2.4bpw.gguf|ora-2.4bpw|32768"
  "ISTA-DASLab/Inkling-2-Mini-GSQ-RCO-GGUF|f0da1097633dd7c2f5733e4077cff861be122245|Inkling-2-Mini-GSQ-RCO-Q2_K_XL.gguf|ista-q2kxl|32768"
  "ISTA-DASLab/Inkling-2-Mini-GSQ-RCO-GGUF|f0da1097633dd7c2f5733e4077cff861be122245|Inkling-2-Mini-GSQ-RCO-IQ3_S.gguf|ista-iq3s|16384"
  "agentionai/Inkling-2-Mini-AP-GGUF|94a178b6dad70c9ecee7784cd4a9b9ebfa383f6c|Inkling-2-Mini-AP-IQ2_XXS.gguf|ap-iq2xxs|32768"
  "Tensward/Inkling-2-Mini-2bit-GGUF|2932a481b375d58440251821dbf7324fccb919f3|Inkling-2-Mini-R2D-Q2K-Q20W-UnImat.gguf|tensward-r2d|16384"
  "drofn/Inkling-2-Mini-8GB-GGUF|1101a9e52698296910262e191abde703e4f9e2ea|Inkling-2-Mini-8GB-32K.gguf|drofn-32k|32768"
  "Tsunderee/Inkling-2-Mini-Bonsai-QAT-GGUF|7cb925b664fdcc04d2c209bb076c8da7bbb48b81|Inkling-2-Mini-Bonsai-QAT-v2-Mobile-IQ2_XXS.gguf|bonsai-mobile|32768"
  "unsloth/Inkling-2-Mini-GGUF|8078d149286eec7193795413b9e0643da6d11fa1|Inkling-2-Mini-UD-IQ2_XXS.gguf|unsloth-iq2xxs|32768"
  "EryriLabs/Inkling-2-Mini-Pocket-8GB-GGUF|1f390dfcb6040837830e292ad141c24ddc768c5b|Inkling-2-Mini-Pocket-96x.gguf|pocket-96x|32768"
)

for entry in "${CANDIDATES[@]}"; do
  IFS='|' read -r repo rev file label ctx <<< "$entry"
  f="$Q/$file"
  if done_row "llama.cpp,$label,512" && grep -q "model=$label " "$CSV"; then
    echo "SKIP $label (rows present)"
    continue
  fi
  disk_guard
  if [ ! -f "$f" ]; then
    echo "DOWNLOAD $label"
    hf download "$repo" "$file" --revision "$rev" --local-dir "$Q" \
      >> "$W/logs/quant_download.log" 2>&1 || { echo "download failed: $label"; continue; }
  fi

  # Short, agentic-prefill, and target-context prompt processing.
  done_row "llama.cpp,$label,512" || python3 "$B" bench "$f" "$label" 512 256 1 "$ctx"
  done_row "llama.cpp,$label,4096" || python3 "$B" bench "$f" "$label" 4096 256 1 "$ctx"
  done_row "llama.cpp,$label,$ctx" || python3 "$B" bench "$f" "$label" "$ctx" 256 1 "$ctx"

  # Two multi-file coding tasks with a real tool loop, 16K or 32K context.
  grep -q "model=$label " "$CSV" || python3 "$A" "$f" "$label" "$ctx" -

  rm -f "$f"
  rm -rf "$HOME/.cache/huggingface"
  sync
done
cp "$CSV" /kaggle/working/ora_results.csv 2>/dev/null || true
echo "QUANT PASS COMPLETE"
