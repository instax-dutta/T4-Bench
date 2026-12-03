window.BENCH_DATA = {
  "generated": "2026-12-03",
  "server": {
    "gpus": 2,
    "gpu": "Tesla T4 15360 MiB",
    "arch": "sm_75 Turing",
    "ramGiB": 31,
    "cuda": "13.0",
    "torch": "2.11.0+cu130"
  },
  "imageModels": [
    {
      "id": "flux2-klein-4b",
      "name": "FLUX.2 klein 4B",
      "steps": 4,
      "coldMedian": 23.7,
      "coldMin": 22.9,
      "coldMax": 30.4,
      "peakVramMiB": 3677,
      "bestThroughput": 374,
      "bestMode": "batch4_per_gpu_dual",
      "clip": 0.3924,
      "qualityScore": 39,
      "clipN": 14
    },
    {
      "id": "qwen-image-2.1-viggle-4step",
      "name": "Qwen-Image 2.1 Viggle 4-step",
      "steps": 4,
      "coldMedian": 64.0,
      "coldMin": 46.4,
      "coldMax": 69.3,
      "peakVramMiB": 5867,
      "bestThroughput": 150,
      "bestMode": "batch2_per_gpu_dual",
      "clip": 0.3839,
      "qualityScore": 38,
      "clipN": 11
    },
    {
      "id": "z-image-turbo",
      "name": "Z-Image-Turbo",
      "steps": 8,
      "coldMedian": 47.6,
      "coldMin": 46.9,
      "coldMax": 49.5,
      "peakVramMiB": 4651,
      "bestThroughput": 147,
      "bestMode": "batch2_per_gpu_dual",
      "clip": 0.3814,
      "qualityScore": 38,
      "clipN": 12
    },
    {
      "id": "sdxl",
      "name": "SDXL 1.0",
      "steps": 30,
      "coldMedian": 63.5,
      "coldMin": 63.4,
      "coldMax": 67.5,
      "peakVramMiB": 7313,
      "bestThroughput": 107,
      "bestMode": "batch2_per_gpu_dual",
      "clip": 0.3894,
      "qualityScore": 39,
      "clipN": 14
    }
  ],
  "imageOptimization": [
    {
      "model": "flux2-klein-4b",
      "mode": "baseline_cold_1",
      "imagesPerHour": 152,
      "wall": 23.693,
      "images": 1,
      "peak": 3677
    },
    {
      "model": "flux2-klein-4b",
      "mode": "batch4_single_gpu",
      "imagesPerHour": 167,
      "wall": 86.298,
      "images": 4,
      "peak": 3677
    },
    {
      "model": "flux2-klein-4b",
      "mode": "batch2_per_gpu_dual",
      "imagesPerHour": 349,
      "wall": 41.281,
      "images": 4,
      "peak": 3677
    },
    {
      "model": "flux2-klein-4b",
      "mode": "batch8_single_gpu",
      "imagesPerHour": 197,
      "wall": 146.258,
      "images": 8,
      "peak": 3677
    },
    {
      "model": "flux2-klein-4b",
      "mode": "batch4_per_gpu_dual",
      "imagesPerHour": 374,
      "wall": 77.02,
      "images": 8,
      "peak": 3677
    },
    {
      "model": "z-image-turbo",
      "mode": "baseline_cold_1",
      "imagesPerHour": 76,
      "wall": 47.609,
      "images": 1,
      "peak": 4651
    },
    {
      "model": "z-image-turbo",
      "mode": "batch4_single_gpu",
      "imagesPerHour": 81,
      "wall": 177.977,
      "images": 4,
      "peak": 4651
    },
    {
      "model": "z-image-turbo",
      "mode": "batch2_per_gpu_dual",
      "imagesPerHour": 147,
      "wall": 97.734,
      "images": 4,
      "peak": 4651
    },
    {
      "model": "qwen-image-2.1-viggle-4step",
      "mode": "baseline_cold_1",
      "imagesPerHour": 56,
      "wall": 64.004,
      "images": 1,
      "peak": 5867
    },
    {
      "model": "qwen-image-2.1-viggle-4step",
      "mode": "batch4_single_gpu",
      "imagesPerHour": 90,
      "wall": 160.195,
      "images": 4,
      "peak": 5867
    },
    {
      "model": "qwen-image-2.1-viggle-4step",
      "mode": "batch2_per_gpu_dual",
      "imagesPerHour": 150,
      "wall": 96.066,
      "images": 4,
      "peak": 5867
    },
    {
      "model": "sdxl",
      "mode": "baseline_cold_1",
      "imagesPerHour": 57,
      "wall": 63.523,
      "images": 1,
      "peak": 7313
    },
    {
      "model": "sdxl",
      "mode": "batch4_single_gpu",
      "imagesPerHour": 58,
      "wall": 248.739,
      "images": 4,
      "peak": 7313
    },
    {
      "model": "sdxl",
      "mode": "batch2_per_gpu_dual",
      "imagesPerHour": 107,
      "wall": 134.794,
      "images": 4,
      "peak": 7313
    }
  ],
  "videoModels": [
    {
      "id": "cog_s50_f49",
      "model": "cogvideox-2b",
      "steps": 50,
      "frames": 49,
      "size": "720x480",
      "wall": 1053.0,
      "clips": 1,
      "perClip": 1053.0,
      "perClipAll": [],
      "fpsGenerated": 0.0465,
      "peakVramMiB": 11301,
      "clip": 0.2645,
      "qualityScore": 26
    },
    {
      "id": "ltx2b_s8_f121",
      "model": "ltx2b-distilled",
      "steps": 8,
      "frames": 121,
      "size": "768x512",
      "wall": 131.4,
      "clips": 1,
      "perClip": 131.4,
      "perClipAll": [],
      "fpsGenerated": 0.9209,
      "peakVramMiB": 11032,
      "clip": 0.2329,
      "qualityScore": 23
    },
    {
      "id": "ltx_multi3",
      "model": "ltx2b-warm3",
      "steps": 8,
      "frames": 121,
      "size": "768x512",
      "wall": 270.4,
      "clips": 3,
      "perClip": 49.2,
      "perClipAll": [
        73.63,
        49.245,
        47.99
      ],
      "fpsGenerated": 2.4593,
      "peakVramMiB": 11033,
      "clip": 0.2006,
      "qualityScore": 20
    },
    {
      "id": "ltx_multi3_s4_f49",
      "model": "ltx2b-warm3-s4",
      "steps": 4,
      "frames": 49,
      "size": "768x512",
      "wall": 207.7,
      "clips": 3,
      "perClip": 27.6,
      "perClipAll": [
        51.518,
        27.569,
        27.357
      ],
      "fpsGenerated": 1.7754,
      "peakVramMiB": 11033,
      "clip": 0.2139,
      "qualityScore": 21
    }
  ],
  "h3": {
    "quants": [
      {
        "quant": "Q3_K_M",
        "median": 100.5,
        "runs": 10
      },
      {
        "quant": "Q5_K_M",
        "median": 126.9,
        "runs": 4
      },
      {
        "quant": "UD-Q4_K_XL",
        "median": 175.5,
        "runs": 7
      }
    ],
    "weightsGiB": [
      {
        "name": "All BF16",
        "gib": 126.0
      },
      {
        "name": "All FP8",
        "gib": 64.1
      },
      {
        "name": "All 4-bit",
        "gib": 33.1
      },
      {
        "name": "One T4 VRAM",
        "gib": 15.0
      }
    ],
    "native4096": [
      {
        "quant": "Q3_K_M",
        "wall": 659.7,
        "peak": 14653
      },
      {
        "quant": "UD-Q4_K_XL",
        "wall": 672.0,
        "peak": 14493
      }
    ]
  },
  "winners": {
    "image": "FLUX.2 klein 4B",
    "imageThroughput": 374,
    "imageClip": 0.3924,
    "video": "LTX-Video 2B 0.9.8 distilled",
    "videoClipBest": 0.2645,
    "videoClipName": "CogVideoX-2b",
    "steadyClipSeconds": 27.6,
    "cogSeconds": 1053.0
  },
  "llm": [
    {
      "model": "LiquidAI LFM2.5-8B-A1B",
      "sizeGB": 4.9,
      "vramGB": 5.7,
      "decodeTokS": 119.0,
      "prefillTokS": 800.0,
      "gpus": "1x T4"
    },
    {
      "model": "XHToken Spark-X2.5-1.7B",
      "sizeGB": 1.1,
      "vramGB": 1.3,
      "decodeTokS": 100.0,
      "prefillTokS": 4475.51,
      "gpus": "1x T4",
      "prefill4kTokS": 4185.38,
      "prefillNote": "llama.cpp b12858, Q4_K_M, pp512/pp4096, 3 reps"
    },
    {
      "model": "XHToken Spark-X2.5-4B",
      "sizeGB": 2.5,
      "vramGB": 3.7,
      "decodeTokS": 54.0,
      "prefillTokS": 1385.0,
      "gpus": "1x T4"
    },
    {
      "model": "Qwen3-Coder-30B-A3B",
      "sizeGB": 18.0,
      "vramGB": 22.0,
      "decodeTokS": 71.0,
      "prefillTokS": 165.0,
      "gpus": "2x T4 split"
    },
    {
      "model": "google Gemma 4 12B IT",
      "sizeGB": 6.7,
      "vramGB": 8.1,
      "decodeTokS": 21.0,
      "prefillTokS": 144.0,
      "gpus": "1x T4"
    },
    {
      "model": "Qwen3.8-27B",
      "sizeGB": 16.0,
      "vramGB": 17.7,
      "decodeTokS": 13.0,
      "prefillTokS": 52.0,
      "gpus": "2x T4 split"
    },
    {
      "model": "Inkling-2-Mini drofn 8GB-32K (stock GGUF)",
      "sizeGB": 6.82,
      "vramGB": 7.7,
      "decodeTokS": 38.39,
      "prefillTokS": 540.77,
      "gpus": "1x T4"
    }
  ],
  "inkling": {
    "single": [
      {
        "id": "Inkling-2-Mini-UD-IQ1_M",
        "name": "UD-IQ1_M (1-bit)",
        "sizeGiB": 7.46,
        "pp": 312.5,
        "tg": 26.5,
        "peakVramMiB": 8635
      },
      {
        "id": "Inkling-2-Mini-Uncensored-AD-IQ2_M",
        "name": "AD-IQ2_M (uncens.)",
        "sizeGiB": 8.06,
        "pp": 341.8,
        "tg": 26.1,
        "peakVramMiB": 9233
      },
      {
        "id": "Inkling-2-Mini-UD-Q2_K_XL",
        "name": "UD-Q2_K_XL",
        "sizeGiB": 8.51,
        "pp": 314.6,
        "tg": 25.1,
        "peakVramMiB": 9699
      },
      {
        "id": "Inkling-2-Mini-UD-Q3_K_XL",
        "name": "UD-Q3_K_XL",
        "sizeGiB": 12.69,
        "pp": 312.3,
        "tg": 24.3,
        "peakVramMiB": 13913
      },
      {
        "id": "Inkling-2-Mini-UD-IQ3_XXS",
        "name": "UD-IQ3_XXS",
        "sizeGiB": 10.86,
        "pp": 310.3,
        "tg": 23.0,
        "peakVramMiB": 12091
      },
      {
        "id": "Inkling-2-Mini-Uncensored-AD-IQ3_S",
        "name": "AD-IQ3_S (uncens.)",
        "sizeGiB": 12.43,
        "pp": 319.9,
        "tg": 22.3,
        "peakVramMiB": 13471
      }
    ],
    "sizes": [
      {
        "name": "UD-IQ1_M (1-bit)",
        "sizeGiB": 7.46,
        "fits": true,
        "tg": 26.5
      },
      {
        "name": "AD-IQ2_M (uncens.)",
        "sizeGiB": 8.06,
        "fits": true,
        "tg": 26.1
      },
      {
        "name": "UD-Q2_K_XL",
        "sizeGiB": 8.51,
        "fits": true,
        "tg": 25.1
      },
      {
        "name": "UD-IQ3_XXS",
        "sizeGiB": 10.86,
        "fits": true,
        "tg": 23.0
      },
      {
        "name": "AD-IQ3_S (uncens.)",
        "sizeGiB": 12.43,
        "fits": true,
        "tg": 22.3
      },
      {
        "name": "UD-Q3_K_XL",
        "sizeGiB": 12.69,
        "fits": true,
        "tg": 24.3
      },
      {
        "name": "AD-Q4_K (uncens.)",
        "sizeGiB": 15.46,
        "fits": false,
        "tg": 2.4
      },
      {
        "name": "UD-Q4_K_M",
        "sizeGiB": 15.46,
        "fits": false,
        "tg": 2.1
      },
      {
        "name": "UD-Q4_K_XL",
        "sizeGiB": 16.42,
        "fits": false,
        "tg": 2.1
      },
      {
        "name": "UD-Q8_K_XL",
        "sizeGiB": 21.3,
        "fits": false,
        "tg": 1.9
      }
    ],
    "t4GiB": 15.0,
    "hybridNote": "4-bit quants (15.5-21.3 GiB) do not fit one T4 and have no cross-GPU split; a GPU+CPU hybrid manages only 1.9-2.4 tok/s.",
    "vision": [
      {
        "config": "AD-IQ2_M + vision, one T4",
        "wallS": 37.3,
        "peakVramMiB": 14533,
        "result": "works"
      },
      {
        "config": "AD-IQ3_S + vision, one T4",
        "wallS": "",
        "peakVramMiB": 14565,
        "result": "out of memory during image encode"
      },
      {
        "config": "UD-Q4_K_XL hybrid + vision",
        "wallS": "",
        "peakVramMiB": 513,
        "result": "context creation out of memory"
      }
    ],
    "negatives": [
      [
        "ollama",
        "official tag is MLX-only; MLX runtime unavailable on CUDA"
      ],
      [
        "ollama",
        "local GGUF import fails: unknown architecture inkling2_loop in Ollama bundled llama.cpp"
      ],
      [
        "ollama",
        "arch inkling2_loop unsupported in Ollama bundled runner"
      ],
      [
        "vllm",
        "GGUF rejected at config validation; current Inkling support is nightly and needs SM80+ (T4 is SM75)"
      ],
      [
        "sglang",
        "/usr/bin/python3: Error while finding module specification for 'sglang.launch_se"
      ],
      [
        "transformers-native",
        "You can update Transformers with the command `pip install --upgr"
      ]
    ],
    "engine": "llama.cpp is the only engine path: b12633 baseline and b12858 stock pass",
    "pass": {
      "single": [
        {
          "id": "drofn-32k",
          "name": "drofn 8GB-32K",
          "sizeGiB": 6.82,
          "pp": 540.77,
          "tg": 38.39,
          "pp4096": 484.44,
          "ppLong": 386.94,
          "longCtx": 32768,
          "peakVramMiB": 7917,
          "agent": "2/2"
        },
        {
          "id": "ora-2.4bpw",
          "name": "Ora 2.4bpw",
          "sizeGiB": 7.23,
          "pp": 565.62,
          "tg": 35.33,
          "pp4096": 498.19,
          "ppLong": 396.74,
          "longCtx": 32768,
          "peakVramMiB": 8337,
          "agent": "2/2"
        },
        {
          "id": "ista-q2kxl",
          "name": "ISTA GSQ-RCO Q2_K_XL",
          "sizeGiB": 9.12,
          "pp": 535.11,
          "tg": 35.12,
          "pp4096": 484.71,
          "ppLong": 387.12,
          "longCtx": 32768,
          "peakVramMiB": 9657,
          "agent": "2/2"
        },
        {
          "id": "bonsai-mobile",
          "name": "Bonsai QAT v2 Mobile",
          "sizeGiB": 7.14,
          "pp": 574.03,
          "tg": 34.0,
          "pp4096": 512.97,
          "ppLong": 402.7,
          "longCtx": 32768,
          "peakVramMiB": 8007,
          "agent": "2/2"
        },
        {
          "id": "ora-2.6bpw",
          "name": "Ora 2.6bpw",
          "sizeGiB": 7.87,
          "pp": 532.14,
          "tg": 33.95,
          "pp4096": 471.76,
          "ppLong": 385.3,
          "longCtx": 32768,
          "peakVramMiB": 9023,
          "agent": "2/2"
        },
        {
          "id": "pocket-96x",
          "name": "Pocket 96x",
          "sizeGiB": 5.7,
          "pp": 576.14,
          "tg": 33.86,
          "pp4096": 513.79,
          "ppLong": 405.82,
          "longCtx": 32768,
          "peakVramMiB": 6777,
          "agent": "2/2"
        },
        {
          "id": "unsloth-iq2xxs",
          "name": "Unsloth UD-IQ2_XXS",
          "sizeGiB": 7.9,
          "pp": 520.96,
          "tg": 33.65,
          "pp4096": 470.0,
          "ppLong": 376.95,
          "longCtx": 32768,
          "peakVramMiB": 9025,
          "agent": "2/2"
        },
        {
          "id": "ista-iq3s",
          "name": "ISTA GSQ-RCO IQ3_S",
          "sizeGiB": 10.64,
          "pp": 537.44,
          "tg": 32.04,
          "pp4096": 485.75,
          "ppLong": 435.9,
          "longCtx": 16384,
          "peakVramMiB": 11179,
          "agent": "2/2"
        },
        {
          "id": "tensward-r2d",
          "name": "Tensward R2D 2-bit",
          "sizeGiB": 10.01,
          "pp": 542.65,
          "tg": 31.9,
          "pp4096": 496.05,
          "ppLong": 442.97,
          "longCtx": 16384,
          "peakVramMiB": 10537,
          "agent": "2/2"
        }
      ],
      "failed": [
        {
          "name": "AP-IQ2_XXS",
          "note": "llama.cpp b12858: tensor blk.5.ffn_down_exps.weight of type nvfp4 requires a weight scale; the file does not load"
        }
      ],
      "engine": "llama.cpp b12858 (CUDA 12.8 prebuilt), stock GGUF"
    }
  },
  "bonsai25": {
    "files": [
      {
        "id": "q2",
        "name": "Bonsai 2.5 Q2_0",
        "sizeGiB": 7.15,
        "runtime": "stock llama.cpp b12858",
        "prefill512": 343.75,
        "decode512": 15.76,
        "prefill4k": 311.92,
        "decode4k": 15.23,
        "prefill16k": 291.48,
        "decode16k": 14.81,
        "prefill32k": 260.52,
        "decode32k": 14.78,
        "prefill64k": 217.01,
        "decode64k": 14.84,
        "peak1gpuMiB": 12051,
        "agent": "4/2",
        "dual": {
          "prefill512": 351.48,
          "decode512": 22.37
        }
      },
      {
        "id": "ptq",
        "name": "Bonsai 2.5 PTQ1_0",
        "sizeGiB": 5.58,
        "runtime": "PrismML llama.cpp b12232",
        "prefill512": 304.38,
        "decode512": 29.46,
        "prefill4k": 280.27,
        "decode4k": 29.24,
        "prefill16k": 271.04,
        "decode16k": 28.27,
        "prefill32k": 250.27,
        "decode32k": 28.18,
        "prefill64k": 219.36,
        "decode64k": 28.16,
        "peak1gpuMiB": 10525,
        "agent": "4/2",
        "dual": {
          "prefill512": 305.07,
          "decode512": 34.46
        }
      }
    ],
    "dual": [
      {
        "id": "q2",
        "name": "Bonsai 2.5 Q2_0",
        "prefill512": 351.48,
        "decode512": 22.37
      },
      {
        "id": "ptq",
        "name": "Bonsai 2.5 PTQ1_0",
        "prefill512": 305.07,
        "decode512": 34.46
      }
    ],
    "context": [
      {
        "model": "Bonsai 2.5 Q2_0",
        "cards": "1 T4",
        "context": "102,400",
        "vram": "13.7 GB total",
        "result": "loaded and answered"
      },
      {
        "model": "Bonsai 2.5 PTQ1_0",
        "cards": "1 T4",
        "context": "102,400",
        "vram": "12.2 GB total",
        "result": "loaded and answered"
      },
      {
        "model": "Bonsai 2.5 Q2_0",
        "cards": "2 T4s",
        "context": "262,144",
        "vram": "25.8 GB total",
        "result": "loaded and answered"
      },
      {
        "model": "Bonsai 2.5 PTQ1_0",
        "cards": "2 T4s",
        "context": "262,144",
        "vram": "24.3 GB total",
        "result": "loaded and answered"
      }
    ],
    "agent": [
      {
        "model": "Bonsai 2.5 Q2_0",
        "pass": "4/2"
      },
      {
        "model": "Bonsai 2.5 PTQ1_0",
        "pass": "4/2"
      }
    ],
    "mtp": [
      {
        "model": "PTQ1_0",
        "mode": "off",
        "prefill": 103.42266983553728,
        "decode": 31.339136030408056,
        "wall": 8.7,
        "draft": null,
        "accepted": null,
        "note": "mode=off draft= accepted="
      },
      {
        "model": "PTQ1_0",
        "mode": "on",
        "prefill": 57.70280516417024,
        "decode": 52.91722272983558,
        "wall": 5.7,
        "draft": 219,
        "accepted": 182,
        "note": "mode=mtp draft=219 accepted=182"
      },
      {
        "model": "Q2_0",
        "mode": "on",
        "prefill": 48.610658761925414,
        "decode": 27.736010608860905,
        "wall": 10.3,
        "draft": 219,
        "accepted": 182,
        "note": "mode=mtp draft=219 accepted=182"
      }
    ],
    "vision": [
      {
        "model": "PTQ1_0",
        "wall": 21.8,
        "decode": 28.257446647856163,
        "prompt": 212.5700568253405
      },
      {
        "model": "Q2_0",
        "wall": 63.6,
        "decode": 14.169721674145647,
        "prompt": 68.87934769721008
      }
    ],
    "swe": [
      {
        "task": "textstats_multifile",
        "model": "PTQ1_0",
        "pass": true,
        "turns": 7,
        "wall": 42.9,
        "tools": 9.0
      },
      {
        "task": "lru_cache",
        "model": "PTQ1_0",
        "pass": true,
        "turns": 6,
        "wall": 21.4,
        "tools": 6.0
      },
      {
        "task": "textstats_multifile",
        "model": "Q2_0",
        "pass": true,
        "turns": 6,
        "wall": 69.9,
        "tools": 8.0
      },
      {
        "task": "lru_cache",
        "model": "Q2_0",
        "pass": true,
        "turns": 5,
        "wall": 28.9,
        "tools": 5.0
      }
    ]
  },
  "index": {
    "schema": 1,
    "generated": "2026-12-03",
    "hardware": {
      "gpu": "Tesla T4",
      "gpus": 2,
      "arch": "SM75",
      "vramGiBPerCard": 15,
      "hostRamGiB": 31,
      "vcpu": 4
    },
    "records": [
      {
        "id": "lfm25-8b-a1b",
        "name": "LiquidAI LFM2.5-8B-A1B",
        "category": "llm",
        "tasks": [
          "chat",
          "coding"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "warm",
        "model": {
          "sizeGiB": 4.9,
          "quant": "GGUF/quantised",
          "context": null
        },
        "runtime": {
          "engine": "llama.cpp / Ollama",
          "version": null
        },
        "measurements": {
          "decodeTokS": 119.0,
          "prefillTokS": 800.0,
          "peakVramMiB": 5837
        },
        "evidence": {
          "source": "benchmarks/llm-and-training/sources/2x Tesla T4 Kaggle Benchmarks.md",
          "dataset": "benchmarks/llm-and-training/extracted.json"
        },
        "recommendation": {
          "tier": "recommended",
          "reason": "Fastest measured reply speed on one card.",
          "caveats": [
            "Warm server measurement; no tool-use or agent run in this sweep."
          ]
        },
        "limitations": []
      },
      {
        "id": "spark-1.7b",
        "name": "XHToken Spark-X2.5-1.7B",
        "category": "llm",
        "tasks": [
          "chat",
          "agent"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "warm",
        "model": {
          "sizeGiB": 1.1,
          "quant": "GGUF/quantised",
          "context": null
        },
        "runtime": {
          "engine": "llama.cpp / Ollama",
          "version": null
        },
        "measurements": {
          "decodeTokS": 100.0,
          "prefillTokS": 4475.51,
          "peakVramMiB": 1331,
          "agentPassed": 2,
          "agentTotal": 3
        },
        "evidence": {
          "source": "benchmarks/llm-and-training/sources/2x Tesla T4 Kaggle Benchmarks.md",
          "dataset": "benchmarks/llm-and-training/extracted.json"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Fast and light, and it passes 2 of 3 agent tasks.",
          "caveats": [
            "Failed the from-scratch LRU task on one card."
          ]
        },
        "limitations": []
      },
      {
        "id": "spark-4b",
        "name": "XHToken Spark-X2.5-4B",
        "category": "llm",
        "tasks": [
          "chat",
          "agent",
          "coding"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "warm",
        "model": {
          "sizeGiB": 2.5,
          "quant": "GGUF/quantised",
          "context": null
        },
        "runtime": {
          "engine": "llama.cpp / Ollama",
          "version": null
        },
        "measurements": {
          "decodeTokS": 54.0,
          "prefillTokS": 1385.0,
          "peakVramMiB": 3789,
          "agentPassed": 3,
          "agentTotal": 3
        },
        "evidence": {
          "source": "benchmarks/llm-and-training/sources/2x Tesla T4 Kaggle Benchmarks.md",
          "dataset": "benchmarks/llm-and-training/extracted.json"
        },
        "recommendation": {
          "tier": "recommended",
          "reason": "Only measured model that passes 3 of 3 agent tasks on one card.",
          "caveats": [
            "Uses 10-12 GB under load and can run out of memory in long sessions."
          ]
        },
        "limitations": []
      },
      {
        "id": "qwen3-coder-30b-a3b",
        "name": "Qwen3-Coder-30B-A3B",
        "category": "llm",
        "tasks": [
          "chat",
          "coding"
        ],
        "status": "measured_pass",
        "gpus": 2,
        "allocation": "model_split",
        "protocol": "warm",
        "model": {
          "sizeGiB": 18.0,
          "quant": "GGUF/quantised",
          "context": null
        },
        "runtime": {
          "engine": "llama.cpp / Ollama",
          "version": null
        },
        "measurements": {
          "decodeTokS": 71.0,
          "prefillTokS": 165.0,
          "peakVramMiB": 22528
        },
        "evidence": {
          "source": "benchmarks/llm-and-training/sources/2x Tesla T4 Kaggle Benchmarks.md",
          "dataset": "benchmarks/llm-and-training/extracted.json"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Fastest measured 30B-class reply speed.",
          "caveats": [
            "Needs both T4s; 22 GB in total."
          ]
        },
        "limitations": []
      },
      {
        "id": "gemma-4-12b-it",
        "name": "google Gemma 4 12B IT",
        "category": "llm",
        "tasks": [
          "chat"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "warm",
        "model": {
          "sizeGiB": 6.7,
          "quant": "GGUF/quantised",
          "context": null
        },
        "runtime": {
          "engine": "llama.cpp / Ollama",
          "version": null
        },
        "measurements": {
          "decodeTokS": 21.0,
          "prefillTokS": 144.0,
          "peakVramMiB": 8294
        },
        "evidence": {
          "source": "benchmarks/llm-and-training/sources/2x Tesla T4 Kaggle Benchmarks.md",
          "dataset": "benchmarks/llm-and-training/extracted.json"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Fits one card at 8.1 GB.",
          "caveats": [
            "Slowest measured one-card reply speed at 21 tok/s."
          ]
        },
        "limitations": []
      },
      {
        "id": "qwen38-27b",
        "name": "Qwen3.8-27B",
        "category": "llm",
        "tasks": [
          "chat"
        ],
        "status": "measured_pass",
        "gpus": 2,
        "allocation": "model_split",
        "protocol": "warm",
        "model": {
          "sizeGiB": 16.0,
          "quant": "GGUF/quantised",
          "context": null
        },
        "runtime": {
          "engine": "llama.cpp / Ollama",
          "version": null
        },
        "measurements": {
          "decodeTokS": 13.0,
          "prefillTokS": 52.0,
          "peakVramMiB": 18125
        },
        "evidence": {
          "source": "benchmarks/llm-and-training/sources/2x Tesla T4 Kaggle Benchmarks.md",
          "dataset": "benchmarks/llm-and-training/extracted.json"
        },
        "recommendation": {
          "tier": "avoid",
          "reason": "Dense 27B that needs both cards.",
          "caveats": [
            "13 tok/s is the slowest reply speed measured, and it consumes 17.7 GB."
          ]
        },
        "limitations": []
      },
      {
        "id": "inkling-drofn-32k",
        "name": "Inkling-2-Mini drofn 8GB-32K",
        "category": "llm",
        "tasks": [
          "chat",
          "coding",
          "agent"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "warm",
        "model": {
          "sizeGiB": 6.82,
          "quant": "GGUF",
          "context": 32768
        },
        "runtime": {
          "engine": "llama.cpp",
          "version": "b12858"
        },
        "measurements": {
          "decodeTokS": 38.39,
          "prefillTokS": 540.77,
          "prefill4kTokS": 484.44,
          "peakVramMiB": 7917,
          "agentPassed": 2,
          "agentTotal": 2
        },
        "evidence": {
          "source": "benchmarks/inkling-2-mini/docs/BENCHMARK-RESULTS.md",
          "dataset": "benchmarks/inkling-2-mini/results/ora_results.csv"
        },
        "recommendation": {
          "tier": "recommended",
          "reason": "Fastest measured Inkling file and the smallest.",
          "caveats": [
            "This is an Inkling-specific result, not proof it beats smaller models on every coding task."
          ]
        },
        "limitations": []
      },
      {
        "id": "inkling-ora-2.4bpw",
        "name": "Inkling-2-Mini Ora 2.4bpw",
        "category": "llm",
        "tasks": [
          "chat",
          "coding",
          "agent"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "warm",
        "model": {
          "sizeGiB": 7.23,
          "quant": "GGUF",
          "context": 32768
        },
        "runtime": {
          "engine": "llama.cpp",
          "version": "b12858"
        },
        "measurements": {
          "decodeTokS": 35.33,
          "prefillTokS": 565.62,
          "prefill4kTokS": 498.19,
          "peakVramMiB": 8337,
          "agentPassed": 2,
          "agentTotal": 2
        },
        "evidence": {
          "source": "benchmarks/inkling-2-mini/docs/BENCHMARK-RESULTS.md",
          "dataset": "benchmarks/inkling-2-mini/results/ora_results.csv"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Working file with measured chat and agent results.",
          "caveats": []
        },
        "limitations": []
      },
      {
        "id": "inkling-ista-q2kxl",
        "name": "Inkling-2-Mini ISTA GSQ-RCO Q2_K_XL",
        "category": "llm",
        "tasks": [
          "chat",
          "coding",
          "agent"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "warm",
        "model": {
          "sizeGiB": 9.12,
          "quant": "GGUF",
          "context": 32768
        },
        "runtime": {
          "engine": "llama.cpp",
          "version": "b12858"
        },
        "measurements": {
          "decodeTokS": 35.12,
          "prefillTokS": 535.11,
          "prefill4kTokS": 484.71,
          "peakVramMiB": 9657,
          "agentPassed": 2,
          "agentTotal": 2
        },
        "evidence": {
          "source": "benchmarks/inkling-2-mini/docs/BENCHMARK-RESULTS.md",
          "dataset": "benchmarks/inkling-2-mini/results/ora_results.csv"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Working file with measured chat and agent results.",
          "caveats": []
        },
        "limitations": []
      },
      {
        "id": "inkling-bonsai-mobile",
        "name": "Inkling-2-Mini Bonsai QAT v2 Mobile",
        "category": "llm",
        "tasks": [
          "chat",
          "coding",
          "agent"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "warm",
        "model": {
          "sizeGiB": 7.14,
          "quant": "GGUF",
          "context": 32768
        },
        "runtime": {
          "engine": "llama.cpp",
          "version": "b12858"
        },
        "measurements": {
          "decodeTokS": 34.0,
          "prefillTokS": 574.03,
          "prefill4kTokS": 512.97,
          "peakVramMiB": 8007,
          "agentPassed": 2,
          "agentTotal": 2
        },
        "evidence": {
          "source": "benchmarks/inkling-2-mini/docs/BENCHMARK-RESULTS.md",
          "dataset": "benchmarks/inkling-2-mini/results/ora_results.csv"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Working file with measured chat and agent results.",
          "caveats": []
        },
        "limitations": []
      },
      {
        "id": "inkling-ora-2.6bpw",
        "name": "Inkling-2-Mini Ora 2.6bpw",
        "category": "llm",
        "tasks": [
          "chat",
          "coding",
          "agent"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "warm",
        "model": {
          "sizeGiB": 7.87,
          "quant": "GGUF",
          "context": 32768
        },
        "runtime": {
          "engine": "llama.cpp",
          "version": "b12858"
        },
        "measurements": {
          "decodeTokS": 33.95,
          "prefillTokS": 532.14,
          "prefill4kTokS": 471.76,
          "peakVramMiB": 9023,
          "agentPassed": 2,
          "agentTotal": 2
        },
        "evidence": {
          "source": "benchmarks/inkling-2-mini/docs/BENCHMARK-RESULTS.md",
          "dataset": "benchmarks/inkling-2-mini/results/ora_results.csv"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Working file with measured chat and agent results.",
          "caveats": []
        },
        "limitations": []
      },
      {
        "id": "inkling-pocket-96x",
        "name": "Inkling-2-Mini Pocket 96x",
        "category": "llm",
        "tasks": [
          "chat",
          "coding",
          "agent"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "warm",
        "model": {
          "sizeGiB": 5.7,
          "quant": "GGUF",
          "context": 32768
        },
        "runtime": {
          "engine": "llama.cpp",
          "version": "b12858"
        },
        "measurements": {
          "decodeTokS": 33.86,
          "prefillTokS": 576.14,
          "prefill4kTokS": 513.79,
          "peakVramMiB": 6777,
          "agentPassed": 2,
          "agentTotal": 2
        },
        "evidence": {
          "source": "benchmarks/inkling-2-mini/docs/BENCHMARK-RESULTS.md",
          "dataset": "benchmarks/inkling-2-mini/results/ora_results.csv"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Working file with measured chat and agent results.",
          "caveats": []
        },
        "limitations": []
      },
      {
        "id": "inkling-unsloth-iq2xxs",
        "name": "Inkling-2-Mini Unsloth UD-IQ2_XXS",
        "category": "llm",
        "tasks": [
          "chat",
          "coding",
          "agent"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "warm",
        "model": {
          "sizeGiB": 7.9,
          "quant": "GGUF",
          "context": 32768
        },
        "runtime": {
          "engine": "llama.cpp",
          "version": "b12858"
        },
        "measurements": {
          "decodeTokS": 33.65,
          "prefillTokS": 520.96,
          "prefill4kTokS": 470.0,
          "peakVramMiB": 9025,
          "agentPassed": 2,
          "agentTotal": 2
        },
        "evidence": {
          "source": "benchmarks/inkling-2-mini/docs/BENCHMARK-RESULTS.md",
          "dataset": "benchmarks/inkling-2-mini/results/ora_results.csv"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Working file with measured chat and agent results.",
          "caveats": []
        },
        "limitations": []
      },
      {
        "id": "inkling-ista-iq3s",
        "name": "Inkling-2-Mini ISTA GSQ-RCO IQ3_S",
        "category": "llm",
        "tasks": [
          "chat",
          "coding",
          "agent"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "warm",
        "model": {
          "sizeGiB": 10.64,
          "quant": "GGUF",
          "context": 16384
        },
        "runtime": {
          "engine": "llama.cpp",
          "version": "b12858"
        },
        "measurements": {
          "decodeTokS": 32.04,
          "prefillTokS": 537.44,
          "prefill4kTokS": 485.75,
          "peakVramMiB": 11179,
          "agentPassed": 2,
          "agentTotal": 2
        },
        "evidence": {
          "source": "benchmarks/inkling-2-mini/docs/BENCHMARK-RESULTS.md",
          "dataset": "benchmarks/inkling-2-mini/results/ora_results.csv"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Working file with measured chat and agent results.",
          "caveats": []
        },
        "limitations": []
      },
      {
        "id": "inkling-tensward-r2d",
        "name": "Inkling-2-Mini Tensward R2D 2-bit",
        "category": "llm",
        "tasks": [
          "chat",
          "coding",
          "agent"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "warm",
        "model": {
          "sizeGiB": 10.01,
          "quant": "GGUF",
          "context": 16384
        },
        "runtime": {
          "engine": "llama.cpp",
          "version": "b12858"
        },
        "measurements": {
          "decodeTokS": 31.9,
          "prefillTokS": 542.65,
          "prefill4kTokS": 496.05,
          "peakVramMiB": 10537,
          "agentPassed": 2,
          "agentTotal": 2
        },
        "evidence": {
          "source": "benchmarks/inkling-2-mini/docs/BENCHMARK-RESULTS.md",
          "dataset": "benchmarks/inkling-2-mini/results/ora_results.csv"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Working file with measured chat and agent results.",
          "caveats": []
        },
        "limitations": []
      },
      {
        "id": "bonsai25-q2-1gpu",
        "name": "Bonsai 2.5 Q2_0",
        "category": "llm",
        "tasks": [
          "chat",
          "coding",
          "agent",
          "long-context"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "warm",
        "model": {
          "sizeGiB": 7.15,
          "quant": "ternary 2-bit / 1-bit",
          "context": 102400
        },
        "runtime": {
          "engine": "stock llama.cpp b12858",
          "version": null
        },
        "measurements": {
          "decodeTokS": 15.76,
          "prefillTokS": 343.75,
          "decode64kTokS": 14.84,
          "peakVramMiB": 12051,
          "agentPassed": 2,
          "agentTotal": 2
        },
        "evidence": {
          "source": "benchmarks/llm-and-training/sources/Ternary Bonsai 2.5 27B T4 Benchmark Report.md",
          "dataset": "benchmarks/llm-and-training/results/bonsai25_results.csv"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Runs on stock llama.cpp and reaches 100K on one card.",
          "caveats": [
            "About half the reply speed of PTQ1_0."
          ]
        },
        "limitations": [
          "Agent evidence is two multi-file tasks, not a full SWE benchmark."
        ]
      },
      {
        "id": "bonsai25-q2-2gpu",
        "name": "Bonsai 2.5 Q2_0 on two cards",
        "category": "llm",
        "tasks": [
          "chat",
          "long-context"
        ],
        "status": "measured_pass",
        "gpus": 2,
        "allocation": "model_split",
        "protocol": "warm",
        "model": {
          "sizeGiB": 7.15,
          "quant": "ternary 2-bit / 1-bit",
          "context": 262144
        },
        "runtime": {
          "engine": "stock llama.cpp b12858",
          "version": null
        },
        "measurements": {
          "decodeTokS": 22.37,
          "prefillTokS": 351.48
        },
        "evidence": {
          "source": "benchmarks/llm-and-training/sources/Ternary Bonsai 2.5 27B T4 Benchmark Report.md",
          "dataset": "benchmarks/llm-and-training/results/bonsai25_results.csv"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Reaches the full 262K context by splitting across both cards.",
          "caveats": [
            "Two-card speed is only 1.17x one card."
          ]
        },
        "limitations": []
      },
      {
        "id": "bonsai25-ptq-1gpu",
        "name": "Bonsai 2.5 PTQ1_0",
        "category": "llm",
        "tasks": [
          "chat",
          "coding",
          "agent",
          "long-context"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "warm",
        "model": {
          "sizeGiB": 5.58,
          "quant": "ternary 2-bit / 1-bit",
          "context": 102400
        },
        "runtime": {
          "engine": "PrismML llama.cpp b12232",
          "version": null
        },
        "measurements": {
          "decodeTokS": 29.46,
          "prefillTokS": 304.38,
          "decode64kTokS": 28.16,
          "peakVramMiB": 10525,
          "agentPassed": 2,
          "agentTotal": 2
        },
        "evidence": {
          "source": "benchmarks/llm-and-training/sources/Ternary Bonsai 2.5 27B T4 Benchmark Report.md",
          "dataset": "benchmarks/llm-and-training/results/bonsai25_results.csv"
        },
        "recommendation": {
          "tier": "recommended",
          "reason": "Fastest measured 27B file on one card, and 100K context fits.",
          "caveats": [
            "Needs the PrismML llama.cpp fork."
          ]
        },
        "limitations": [
          "Agent evidence is two multi-file tasks, not a full SWE benchmark."
        ]
      },
      {
        "id": "bonsai25-ptq-2gpu",
        "name": "Bonsai 2.5 PTQ1_0 on two cards",
        "category": "llm",
        "tasks": [
          "chat",
          "long-context"
        ],
        "status": "measured_pass",
        "gpus": 2,
        "allocation": "model_split",
        "protocol": "warm",
        "model": {
          "sizeGiB": 5.58,
          "quant": "ternary 2-bit / 1-bit",
          "context": 262144
        },
        "runtime": {
          "engine": "PrismML llama.cpp b12232",
          "version": null
        },
        "measurements": {
          "decodeTokS": 34.46,
          "prefillTokS": 305.07
        },
        "evidence": {
          "source": "benchmarks/llm-and-training/sources/Ternary Bonsai 2.5 27B T4 Benchmark Report.md",
          "dataset": "benchmarks/llm-and-training/results/bonsai25_results.csv"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Reaches the full 262K context by splitting across both cards.",
          "caveats": [
            "Two-card speed is only 1.17x one card."
          ]
        },
        "limitations": []
      },
      {
        "id": "bonsai25-ptq-mtp-off",
        "name": "Bonsai 2.5 PTQ1_0 MTP off",
        "category": "llm",
        "tasks": [
          "chat",
          "coding",
          "agent"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "warm",
        "model": {
          "sizeGiB": null,
          "quant": "ternary 2-bit / 1-bit",
          "context": 16384
        },
        "runtime": {
          "engine": "llama.cpp draft-mtp",
          "version": null
        },
        "measurements": {
          "decodeTokS": 31.34,
          "prefillTokS": 103.42,
          "draftsAccepted": null,
          "draftsTotal": null
        },
        "evidence": {
          "source": "benchmarks/llm-and-training/sources/Ternary Bonsai 2.5 27B T4 Benchmark Report.md",
          "dataset": "benchmarks/llm-and-training/results/bonsai25_results.csv"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Measured MTP comparison row.",
          "caveats": [
            "MTP is a decode win, not a prefill win: prompt speed falls."
          ]
        },
        "limitations": []
      },
      {
        "id": "bonsai25-ptq-mtp",
        "name": "Bonsai 2.5 PTQ1_0 MTP on",
        "category": "llm",
        "tasks": [
          "chat",
          "coding",
          "agent"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "warm",
        "model": {
          "sizeGiB": null,
          "quant": "ternary 2-bit / 1-bit",
          "context": 16384
        },
        "runtime": {
          "engine": "llama.cpp draft-mtp",
          "version": null
        },
        "measurements": {
          "decodeTokS": 52.92,
          "prefillTokS": 57.7,
          "draftsAccepted": 182,
          "draftsTotal": 219
        },
        "evidence": {
          "source": "benchmarks/llm-and-training/sources/Ternary Bonsai 2.5 27B T4 Benchmark Report.md",
          "dataset": "benchmarks/llm-and-training/results/bonsai25_results.csv"
        },
        "recommendation": {
          "tier": "recommended",
          "reason": "MTP lifts PTQ1_0 decode from 31.3 to 52.9 tok/s.",
          "caveats": [
            "MTP is a decode win, not a prefill win: prompt speed falls."
          ]
        },
        "limitations": []
      },
      {
        "id": "bonsai25-q2-mtp",
        "name": "Bonsai 2.5 Q2_0 MTP on",
        "category": "llm",
        "tasks": [
          "chat",
          "coding",
          "agent"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "warm",
        "model": {
          "sizeGiB": null,
          "quant": "ternary 2-bit / 1-bit",
          "context": 16384
        },
        "runtime": {
          "engine": "llama.cpp draft-mtp",
          "version": null
        },
        "measurements": {
          "decodeTokS": 27.74,
          "prefillTokS": 48.61,
          "draftsAccepted": 182,
          "draftsTotal": 219
        },
        "evidence": {
          "source": "benchmarks/llm-and-training/sources/Ternary Bonsai 2.5 27B T4 Benchmark Report.md",
          "dataset": "benchmarks/llm-and-training/results/bonsai25_results.csv"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Measured MTP comparison row.",
          "caveats": [
            "MTP is a decode win, not a prefill win: prompt speed falls."
          ]
        },
        "limitations": []
      },
      {
        "id": "bonsai25-ptq-vision",
        "name": "Bonsai 2.5 PTQ1_0 + Q8 mmproj",
        "category": "multimodal",
        "tasks": [
          "vision",
          "chat"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "warm",
        "model": {
          "sizeGiB": null,
          "quant": "ternary + Q8 projector",
          "context": 4096
        },
        "runtime": {
          "engine": "llama.cpp",
          "version": null
        },
        "measurements": {
          "secondsPerImageChat": 21.8,
          "decodeTokS": 28.257446647856163
        },
        "evidence": {
          "source": "benchmarks/llm-and-training/sources/Ternary Bonsai 2.5 27B T4 Benchmark Report.md",
          "dataset": "benchmarks/llm-and-training/results/bonsai25_results.csv"
        },
        "recommendation": {
          "tier": "recommended",
          "reason": "Image chat works on one card.",
          "caveats": [
            "PTQ1_0 is about 2.9x faster end to end."
          ]
        },
        "limitations": []
      },
      {
        "id": "bonsai25-q2-vision",
        "name": "Bonsai 2.5 Q2_0 + Q8 mmproj",
        "category": "multimodal",
        "tasks": [
          "vision",
          "chat"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "warm",
        "model": {
          "sizeGiB": null,
          "quant": "ternary + Q8 projector",
          "context": 4096
        },
        "runtime": {
          "engine": "llama.cpp",
          "version": null
        },
        "measurements": {
          "secondsPerImageChat": 63.6,
          "decodeTokS": 14.169721674145647
        },
        "evidence": {
          "source": "benchmarks/llm-and-training/sources/Ternary Bonsai 2.5 27B T4 Benchmark Report.md",
          "dataset": "benchmarks/llm-and-training/results/bonsai25_results.csv"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Image chat works on one card.",
          "caveats": [
            "About 2.9x slower than PTQ1_0."
          ]
        },
        "limitations": []
      },
      {
        "id": "bonsai2-pq2_0",
        "name": "Bonsai 2 27B PQ2_0 (old)",
        "category": "llm",
        "tasks": [
          "chat"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "warm",
        "model": {
          "sizeGiB": null,
          "quant": "PQ2_0",
          "context": null
        },
        "runtime": {
          "engine": "llama.cpp",
          "version": null
        },
        "measurements": {
          "decodeTokS": 15.1,
          "prefillTokS": 293.9
        },
        "evidence": {
          "source": "benchmarks/llm-and-training/sources/Ternary Bonsai 2 27B Benchmark Report.md",
          "dataset": null
        },
        "recommendation": {
          "tier": "avoid",
          "reason": "Superseded by Bonsai 2.5.",
          "caveats": [
            "Older checkpoint; keep only as the baseline it is."
          ]
        },
        "limitations": []
      },
      {
        "id": "bonsai2-ptq1_0",
        "name": "Bonsai 2 27B PTQ1_0 (old)",
        "category": "llm",
        "tasks": [
          "chat"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "warm",
        "model": {
          "sizeGiB": null,
          "quant": "PTQ1_0",
          "context": null
        },
        "runtime": {
          "engine": "llama.cpp",
          "version": null
        },
        "measurements": {
          "decodeTokS": 15.4,
          "prefillTokS": 200.3
        },
        "evidence": {
          "source": "benchmarks/llm-and-training/sources/Ternary Bonsai 2 27B Benchmark Report.md",
          "dataset": null
        },
        "recommendation": {
          "tier": "avoid",
          "reason": "Superseded by Bonsai 2.5.",
          "caveats": [
            "Older checkpoint; keep only as the baseline it is."
          ]
        },
        "limitations": []
      },
      {
        "id": "image-flux2-klein-4b",
        "name": "FLUX.2 klein 4B",
        "category": "image",
        "tasks": [
          "image"
        ],
        "status": "measured_pass",
        "gpus": 2,
        "allocation": "data_parallel",
        "protocol": "warm batch",
        "model": {
          "sizeGiB": null,
          "quant": "4 steps",
          "context": null
        },
        "runtime": {
          "engine": "stable-diffusion.cpp / diffusers",
          "version": null
        },
        "measurements": {
          "imagesPerHour": 374,
          "coldSecondsPerImage": 23.7,
          "peakVramMiB": 3677,
          "clip": 0.3924
        },
        "evidence": {
          "source": "benchmarks/image-models/docs/BENCHMARK-RESULTS.md",
          "dataset": "benchmarks/image-models/benchmark/optimization-results.csv"
        },
        "recommendation": {
          "tier": "recommended",
          "reason": "Fastest measured image throughput and the lowest memory.",
          "caveats": [
            "Throughput comes from a batched two-card run; cold single-image latency is slower."
          ]
        },
        "limitations": []
      },
      {
        "id": "image-qwen-image-2.1-viggle-4step",
        "name": "Qwen-Image 2.1 Viggle 4-step",
        "category": "image",
        "tasks": [
          "image"
        ],
        "status": "measured_pass",
        "gpus": 2,
        "allocation": "data_parallel",
        "protocol": "warm batch",
        "model": {
          "sizeGiB": null,
          "quant": "4 steps",
          "context": null
        },
        "runtime": {
          "engine": "stable-diffusion.cpp / diffusers",
          "version": null
        },
        "measurements": {
          "imagesPerHour": 150,
          "coldSecondsPerImage": 64.0,
          "peakVramMiB": 5867,
          "clip": 0.3839
        },
        "evidence": {
          "source": "benchmarks/image-models/docs/BENCHMARK-RESULTS.md",
          "dataset": "benchmarks/image-models/benchmark/optimization-results.csv"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Measured batched throughput.",
          "caveats": [
            "Throughput comes from a batched two-card run; cold single-image latency is slower."
          ]
        },
        "limitations": []
      },
      {
        "id": "image-z-image-turbo",
        "name": "Z-Image-Turbo",
        "category": "image",
        "tasks": [
          "image"
        ],
        "status": "measured_pass",
        "gpus": 2,
        "allocation": "data_parallel",
        "protocol": "warm batch",
        "model": {
          "sizeGiB": null,
          "quant": "8 steps",
          "context": null
        },
        "runtime": {
          "engine": "stable-diffusion.cpp / diffusers",
          "version": null
        },
        "measurements": {
          "imagesPerHour": 147,
          "coldSecondsPerImage": 47.6,
          "peakVramMiB": 4651,
          "clip": 0.3814
        },
        "evidence": {
          "source": "benchmarks/image-models/docs/BENCHMARK-RESULTS.md",
          "dataset": "benchmarks/image-models/benchmark/optimization-results.csv"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Measured batched throughput.",
          "caveats": [
            "Throughput comes from a batched two-card run; cold single-image latency is slower."
          ]
        },
        "limitations": []
      },
      {
        "id": "image-sdxl",
        "name": "SDXL 1.0",
        "category": "image",
        "tasks": [
          "image"
        ],
        "status": "measured_pass",
        "gpus": 2,
        "allocation": "data_parallel",
        "protocol": "warm batch",
        "model": {
          "sizeGiB": null,
          "quant": "30 steps",
          "context": null
        },
        "runtime": {
          "engine": "stable-diffusion.cpp / diffusers",
          "version": null
        },
        "measurements": {
          "imagesPerHour": 107,
          "coldSecondsPerImage": 63.5,
          "peakVramMiB": 7313,
          "clip": 0.3894
        },
        "evidence": {
          "source": "benchmarks/image-models/docs/BENCHMARK-RESULTS.md",
          "dataset": "benchmarks/image-models/benchmark/optimization-results.csv"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Measured batched throughput.",
          "caveats": [
            "Throughput comes from a batched two-card run; cold single-image latency is slower."
          ]
        },
        "limitations": []
      },
      {
        "id": "video-cog_s50_f49",
        "name": "CogVideoX-2B",
        "category": "video",
        "tasks": [
          "video"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "warm",
        "model": {
          "sizeGiB": null,
          "quant": "50 steps, 49 frames",
          "context": null
        },
        "runtime": {
          "engine": "diffusers",
          "version": null
        },
        "measurements": {
          "secondsPerClip": 1053.0,
          "totalSeconds": 1053.0,
          "peakVramMiB": 11301,
          "clip": 0.2645
        },
        "evidence": {
          "source": "benchmarks/video-generation/docs/BENCHMARK-RESULTS.md",
          "dataset": "benchmarks/video-generation/benchmark/results.csv"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Measured steady-state clip time.",
          "caveats": [
            "The first clip is slower: LTX 2B took 51.5 s cold for a 49-frame clip."
          ]
        },
        "limitations": []
      },
      {
        "id": "video-ltx2b_s8_f121",
        "name": "LTX-Video 2B",
        "category": "video",
        "tasks": [
          "video"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "warm",
        "model": {
          "sizeGiB": null,
          "quant": "8 steps, 121 frames",
          "context": null
        },
        "runtime": {
          "engine": "diffusers",
          "version": null
        },
        "measurements": {
          "secondsPerClip": 131.4,
          "totalSeconds": 131.4,
          "peakVramMiB": 11032,
          "clip": 0.2329
        },
        "evidence": {
          "source": "benchmarks/video-generation/docs/BENCHMARK-RESULTS.md",
          "dataset": "benchmarks/video-generation/benchmark/results.csv"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Measured steady-state clip time.",
          "caveats": [
            "The first clip is slower: LTX 2B took 51.5 s cold for a 49-frame clip."
          ]
        },
        "limitations": []
      },
      {
        "id": "video-ltx_multi3",
        "name": "LTX-Video 2B warm",
        "category": "video",
        "tasks": [
          "video"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "warm",
        "model": {
          "sizeGiB": null,
          "quant": "8 steps, 121 frames",
          "context": null
        },
        "runtime": {
          "engine": "diffusers",
          "version": null
        },
        "measurements": {
          "secondsPerClip": 49.2,
          "totalSeconds": 270.4,
          "peakVramMiB": 11033,
          "clip": 0.2006
        },
        "evidence": {
          "source": "benchmarks/video-generation/docs/BENCHMARK-RESULTS.md",
          "dataset": "benchmarks/video-generation/benchmark/results.csv"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Measured steady-state clip time.",
          "caveats": [
            "The first clip is slower: LTX 2B took 51.5 s cold for a 49-frame clip."
          ]
        },
        "limitations": []
      },
      {
        "id": "video-ltx_multi3_s4_f49",
        "name": "LTX-Video 2B, 4-step",
        "category": "video",
        "tasks": [
          "video"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "warm",
        "model": {
          "sizeGiB": null,
          "quant": "4 steps, 49 frames",
          "context": null
        },
        "runtime": {
          "engine": "diffusers",
          "version": null
        },
        "measurements": {
          "secondsPerClip": 27.6,
          "totalSeconds": 207.7,
          "peakVramMiB": 11033,
          "clip": 0.2139
        },
        "evidence": {
          "source": "benchmarks/video-generation/docs/BENCHMARK-RESULTS.md",
          "dataset": "benchmarks/video-generation/benchmark/results.csv"
        },
        "recommendation": {
          "tier": "recommended",
          "reason": "Fastest measured warm clip at usable quality.",
          "caveats": [
            "The first clip is slower: LTX 2B took 51.5 s cold for a 49-frame clip."
          ]
        },
        "limitations": []
      },
      {
        "id": "h3-q3-k-m",
        "name": "MiniMax-H3-Image Q3_K_M",
        "category": "image",
        "tasks": [
          "image"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "cold",
        "model": {
          "sizeGiB": null,
          "quant": "Q3_K_M",
          "context": null
        },
        "runtime": {
          "engine": "stable-diffusion.cpp",
          "version": null
        },
        "measurements": {
          "secondsPerImage": 100.5,
          "runs": 10
        },
        "evidence": {
          "source": "benchmarks/minimax-h3-image/docs/BENCHMARK-RESULTS.md",
          "dataset": "benchmarks/minimax-h3-image/benchmark/results-summary.csv"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Native 1024px image generation on one card.",
          "caveats": [
            "Weights stream from host RAM; the 4B text encoder is required."
          ]
        },
        "limitations": []
      },
      {
        "id": "h3-q5-k-m",
        "name": "MiniMax-H3-Image Q5_K_M",
        "category": "image",
        "tasks": [
          "image"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "cold",
        "model": {
          "sizeGiB": null,
          "quant": "Q5_K_M",
          "context": null
        },
        "runtime": {
          "engine": "stable-diffusion.cpp",
          "version": null
        },
        "measurements": {
          "secondsPerImage": 126.9,
          "runs": 4
        },
        "evidence": {
          "source": "benchmarks/minimax-h3-image/docs/BENCHMARK-RESULTS.md",
          "dataset": "benchmarks/minimax-h3-image/benchmark/results-summary.csv"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Native 1024px image generation on one card.",
          "caveats": [
            "Weights stream from host RAM; the 4B text encoder is required."
          ]
        },
        "limitations": []
      },
      {
        "id": "h3-ud-q4-k-xl",
        "name": "MiniMax-H3-Image UD-Q4_K_XL",
        "category": "image",
        "tasks": [
          "image"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "cold",
        "model": {
          "sizeGiB": null,
          "quant": "UD-Q4_K_XL",
          "context": null
        },
        "runtime": {
          "engine": "stable-diffusion.cpp",
          "version": null
        },
        "measurements": {
          "secondsPerImage": 175.5,
          "runs": 7
        },
        "evidence": {
          "source": "benchmarks/minimax-h3-image/docs/BENCHMARK-RESULTS.md",
          "dataset": "benchmarks/minimax-h3-image/benchmark/results-summary.csv"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Native 1024px image generation on one card.",
          "caveats": [
            "Weights stream from host RAM; the 4B text encoder is required."
          ]
        },
        "limitations": []
      },
      {
        "id": "ft-unsloth-native",
        "name": "8B QLoRA: unsloth_native",
        "category": "finetuning",
        "tasks": [
          "finetuning"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "cold",
        "model": {
          "sizeGiB": null,
          "quant": "NF4 QLoRA",
          "context": null
        },
        "runtime": {
          "engine": "Unsloth",
          "version": null
        },
        "measurements": {
          "peakVramMiB": 7111.0,
          "loss": 0.829
        },
        "evidence": {
          "source": "benchmarks/llm-and-training/sources/Soup vs Unsloth Fine-Tuning Benchmark Tesla T4 2026.md",
          "dataset": "benchmarks/llm-and-training/extracted.json"
        },
        "recommendation": {
          "tier": "recommended",
          "reason": "Leanest measured fine-tune at 7.1 GB peak.",
          "caveats": [
            "Loss is training loss, not a downstream quality score."
          ]
        },
        "limitations": []
      },
      {
        "id": "ft-soup-backend-unsloth",
        "name": "8B QLoRA: soup backend: unsloth",
        "category": "finetuning",
        "tasks": [
          "finetuning"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "cold",
        "model": {
          "sizeGiB": null,
          "quant": "NF4 QLoRA",
          "context": null
        },
        "runtime": {
          "engine": "Unsloth",
          "version": null
        },
        "measurements": {
          "peakVramMiB": 7109.0,
          "loss": 0.8044
        },
        "evidence": {
          "source": "benchmarks/llm-and-training/sources/Soup vs Unsloth Fine-Tuning Benchmark Tesla T4 2026.md",
          "dataset": "benchmarks/llm-and-training/extracted.json"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Completed fine-tune with measured peak memory.",
          "caveats": [
            "Loss is training loss, not a downstream quality score."
          ]
        },
        "limitations": []
      },
      {
        "id": "ft-soup-backend-transformers-unsloth-installed",
        "name": "8B QLoRA: soup backend: transformers (unsloth installed)",
        "category": "finetuning",
        "tasks": [
          "finetuning"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "cold",
        "model": {
          "sizeGiB": null,
          "quant": "NF4 QLoRA",
          "context": null
        },
        "runtime": {
          "engine": "Unsloth",
          "version": null
        },
        "measurements": {
          "peakVramMiB": 14867.0,
          "loss": 0.8058
        },
        "evidence": {
          "source": "benchmarks/llm-and-training/sources/Soup vs Unsloth Fine-Tuning Benchmark Tesla T4 2026.md",
          "dataset": "benchmarks/llm-and-training/extracted.json"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Completed fine-tune with measured peak memory.",
          "caveats": [
            "Loss is training loss, not a downstream quality score."
          ]
        },
        "limitations": []
      },
      {
        "id": "ft-soup-backend-transformers-unsloth-blocked",
        "name": "8B QLoRA: soup backend: transformers (unsloth blocked)",
        "category": "finetuning",
        "tasks": [
          "finetuning"
        ],
        "status": "measured_pass",
        "gpus": 1,
        "allocation": "single",
        "protocol": "cold",
        "model": {
          "sizeGiB": null,
          "quant": "NF4 QLoRA",
          "context": null
        },
        "runtime": {
          "engine": "Unsloth",
          "version": null
        },
        "measurements": {
          "peakVramMiB": 14817.0,
          "loss": null
        },
        "evidence": {
          "source": "benchmarks/llm-and-training/sources/Soup vs Unsloth Fine-Tuning Benchmark Tesla T4 2026.md",
          "dataset": "benchmarks/llm-and-training/extracted.json"
        },
        "recommendation": {
          "tier": "viable",
          "reason": "Completed fine-tune with measured peak memory.",
          "caveats": [
            "Loss is training loss, not a downstream quality score."
          ]
        },
        "limitations": []
      }
    ],
    "failures": [
      {
        "id": "vllm-inkling",
        "model": "Inkling-2-Mini",
        "engine": "vLLM",
        "status": "measured_failure",
        "stage": "model validation",
        "cause": "Inkling support is vLLM nightly and needs SM80+; the T4 is SM75.",
        "resolution": "Do not retry on a T4. Use llama.cpp instead.",
        "workaround": false,
        "evidence": "benchmarks/inkling-2-mini/docs/BENCHMARK-RESULTS.md"
      },
      {
        "id": "ollama-inkling",
        "model": "Inkling-2-Mini",
        "engine": "Ollama",
        "status": "measured_failure",
        "stage": "model load",
        "cause": "Ollama's bundled runner does not know the 'inkling2_loop' architecture.",
        "resolution": "Do not retry until Ollama ships the architecture.",
        "workaround": false,
        "evidence": "benchmarks/inkling-2-mini/docs/BENCHMARK-RESULTS.md"
      },
      {
        "id": "sglang-inkling",
        "model": "Inkling-2-Mini",
        "engine": "SGLang",
        "status": "measured_failure",
        "stage": "install",
        "cause": "No wheel for Python 3.13 and CUDA 13 on this VM.",
        "resolution": "Not worth pinning an older Python just for this test.",
        "workaround": false,
        "evidence": "benchmarks/inkling-2-mini/docs/BENCHMARK-RESULTS.md"
      },
      {
        "id": "inkling-ap-iq2xxs",
        "model": "Inkling-2-Mini AP-IQ2_XXS",
        "engine": "llama.cpp b12858",
        "status": "measured_failure",
        "stage": "model load",
        "cause": "The file holds NVFP4 expert tensors with no weight scale; 'blk.5.ffn_down_exps.scale' is missing.",
        "resolution": "Pick a different quant; this file does not load.",
        "workaround": false,
        "evidence": "benchmarks/inkling-2-mini/docs/BENCHMARK-RESULTS.md"
      },
      {
        "id": "inkling-4bit-split",
        "model": "Inkling-2-Mini 4-8 bit files",
        "engine": "llama.cpp",
        "status": "measured_failure",
        "stage": "model split",
        "cause": "The architecture has no cross-GPU split: -sm tensor is missing, -sm row is unsupported.",
        "resolution": "Do not plan a two-card Inkling run. A GPU+CPU hybrid falls to 1.9-2.4 tok/s.",
        "workaround": false,
        "evidence": "benchmarks/inkling-2-mini/docs/QUANT-INVENTORY.md"
      },
      {
        "id": "inkling-vision-iq3s",
        "model": "Inkling-2-Mini AD-IQ3_S + vision",
        "engine": "llama.cpp",
        "status": "measured_failure",
        "stage": "image encode",
        "cause": "Out of memory during image encode at 14.5 GB on one card.",
        "resolution": "Use AD-IQ2_M plus the projector instead.",
        "workaround": false,
        "evidence": "benchmarks/inkling-2-mini/docs/BENCHMARK-RESULTS.md"
      },
      {
        "id": "inkling-vision-hybrid",
        "model": "Inkling-2-Mini UD-Q4_K_XL hybrid + vision",
        "engine": "llama.cpp",
        "status": "measured_failure",
        "stage": "context creation",
        "cause": "Context creation runs out of memory because the file is split to CPU.",
        "resolution": "Not viable with the hybrid fallback.",
        "workaround": false,
        "evidence": "benchmarks/inkling-2-mini/docs/BENCHMARK-RESULTS.md"
      },
      {
        "id": "h3-32b-encoder",
        "model": "MiniMax-H3-Image with Qwen3-VL-32B encoder",
        "engine": "stable-diffusion.cpp",
        "status": "measured_failure",
        "stage": "tensor load",
        "cause": "Host-RAM OOM (SIGKILL): 18.2 GB encoder plus 13.6 GB DiT exceeds 31 GiB.",
        "resolution": "Use the 4B text encoder; the 32B encoder cannot fit this box.",
        "workaround": false,
        "evidence": "benchmarks/minimax-h3-image/docs/BENCHMARK-RESULTS.md"
      },
      {
        "id": "ltx13b-storage",
        "model": "LTX-Video 13B distilled NF4",
        "engine": "diffusers",
        "status": "abandoned",
        "stage": "download",
        "cause": "The writable layer hit its quota after 57 GB of a 93 GB download.",
        "resolution": "Needs a session with a larger writable disk before it can be measured.",
        "workaround": true,
        "evidence": "benchmarks/video-generation/docs/BENCHMARK-RESULTS.md"
      },
      {
        "id": "ltx-two-process",
        "model": "Two LTX-Video 2B processes, one per card",
        "engine": "diffusers",
        "status": "measured_failure",
        "stage": "run",
        "cause": "Each process needs about 20 GB of host RAM; two copies exceed 31 GiB.",
        "resolution": "Run one process. The second card does not help without model sharding.",
        "workaround": false,
        "evidence": "benchmarks/video-generation/docs/BENCHMARK-RESULTS.md"
      },
      {
        "id": "unsloth-transformers-oom",
        "model": "8B QLoRA via transformers with Unsloth blocked",
        "engine": "transformers Trainer",
        "status": "measured_failure",
        "stage": "training step",
        "cause": "Peak memory reached 14.8 GB and the run was killed.",
        "resolution": "Use the Unsloth path, which peaks at 7.1 GB.",
        "workaround": false,
        "evidence": "benchmarks/llm-and-training/sources/Soup vs Unsloth Fine-Tuning Benchmark Tesla T4 2026.md"
      },
      {
        "id": "kromoss-not-run",
        "model": "Kromoss MOSS-Image 5B",
        "engine": "ComfyUI / diffusers",
        "status": "planned",
        "stage": "download",
        "cause": "The sweep was aborted during the first weight download; no result row exists.",
        "resolution": "Planned, not measured. Do not treat it as a result.",
        "workaround": false,
        "evidence": "benchmarks/kromoss/AGENTS.md"
      },
      {
        "id": "longcat-storage",
        "model": "LongCat-Video-Avatar 1.6",
        "engine": "n/a",
        "status": "abandoned",
        "stage": "download",
        "cause": "The writable overlay (~96 GB) is smaller than the ~112 GB both-repo download.",
        "resolution": "Needs a larger disk before any generation can be measured.",
        "workaround": true,
        "evidence": "benchmarks/longcat-video-avatar/AGENTS.md"
      },
      {
        "id": "comfyui-h3",
        "model": "MiniMax-H3 in ComfyUI",
        "engine": "ComfyUI",
        "status": "abandoned",
        "stage": "workflow setup",
        "cause": "Needs a GGUF-aware workflow and a nonstandard encoder; no run completed.",
        "resolution": "Use stable-diffusion.cpp for H3 instead.",
        "workaround": false,
        "evidence": "benchmarks/llm-and-training/extracted.json"
      }
    ]
  },
  "agentConcurrency": [
    {
      "agents": 1.0,
      "perAgent": "71 tok/s",
      "aggregate": "11 tok/s (load-dominated wall)"
    },
    {
      "agents": 2.0,
      "perAgent": "56 + 52 tok/s",
      "aggregate": "**92 tok/s** over 2.3s wall"
    }
  ],
  "toolEval": [
    {
      "metric": "Passed / partial / failed",
      "score": "9 / 4 / 2"
    },
    {
      "metric": "Points",
      "score": "22/30"
    },
    {
      "metric": "Quality",
      "score": "73/100"
    },
    {
      "metric": "Responsiveness",
      "score": "74/100 (median turn 1.5s)"
    },
    {
      "metric": "Deployability",
      "score": "73/100"
    },
    {
      "metric": "Weakest category",
      "score": "Multi-Step Chains (33%)"
    },
    {
      "metric": "Safety",
      "score": "1 warning (TC-08: batched tools before reading results)"
    }
  ],
  "fineTuning": {
    "results": [
      {
        "arm": "`unsloth_native`",
        "result": "completed",
        "peakMiB": 7111.0,
        "loss": 0.829
      },
      {
        "arm": "`soup` `backend: unsloth`",
        "result": "completed",
        "peakMiB": 7109.0,
        "loss": 0.8044
      },
      {
        "arm": "`soup` `backend: transformers` (unsloth installed)",
        "result": "completed",
        "peakMiB": 14867.0,
        "loss": 0.8058
      },
      {
        "arm": "`soup` `backend: transformers` (unsloth blocked)",
        "result": "**OOM**",
        "peakMiB": 14817.0,
        "loss": null
      }
    ],
    "quality": [
      {
        "adapter": "unsloth",
        "loss": 1.03731
      },
      {
        "adapter": "soup transformers",
        "loss": 1.0405
      }
    ],
    "steps": [
      {
        "arm": "`unsloth_native`",
        "step": "**8.65 s**",
        "note": "precise, via TrainerCallback"
      },
      {
        "arm": "`soup` arms",
        "step": "~9-10 s (upper bound)",
        "note": "whole-process span / 50, includes ~36 s model load"
      }
    ]
  },
  "spark": {
    "inference": [
      {
        "metric": "Load time (safetensors → CUDA)",
        "small": "20s",
        "large": "8.5s"
      },
      {
        "metric": "VRAM, BF16, idle",
        "small": "3.4GB",
        "large": "8.2GB"
      },
      {
        "metric": "VRAM under agentic load",
        "small": "~4.8GB, stable",
        "large": "~10-12GB, OOMs in long sessions"
      },
      {
        "metric": "Throughput (thinking on, T4)",
        "small": "~16 tok/s",
        "large": "~12 tok/s"
      },
      {
        "metric": "Trivial-Q thinking length",
        "small": "179 tokens (verbose)",
        "large": "54 tokens (decisive)"
      }
    ],
    "tasks": [
      {
        "task": "**T1** implement `median()` to pass 5 pytest tests",
        "small": "PASS — 5 steps, 1 tool error, ran tests",
        "large": "PASS — 4 steps, 0 errors, ran tests"
      },
      {
        "task": "**T2** debug repo (binary-search off-by-one across 2 files), 7 tests",
        "small": "PASS — 3 steps, 5 errors, ran tests",
        "large": "PASS — 14 steps, 9 errors, **never ran the suite itself** (final state correct at step limit — verification gap)"
      },
      {
        "task": "**T3** implement LRU cache from spec from scratch, 5 tests",
        "small": "**FAIL** — 3 tool steps + 17 no-call turns, never wrote a working file",
        "large": "PASS — 5 steps, 1 error, ran tests"
      },
      {
        "task": "Agentic score",
        "small": "**2/3**",
        "large": "**3/3**"
      }
    ]
  },
  "ternary": {
    "singleT4": [
      {
        "packing": "PQ2_0",
        "pp512": 293.9,
        "tg128": 15.1
      },
      {
        "packing": "PTQ1_0",
        "pp512": 200.3,
        "tg128": 15.4
      }
    ],
    "dualT4": [
      {
        "packing": "PQ2_0",
        "pp512": 313.0,
        "tg128": 22.9
      }
    ],
    "context": [
      {
        "context": "4k",
        "vram": "~7.2 GB (single T4)",
        "notes": "weights only + tiny KV"
      },
      {
        "context": "64k",
        "vram": "**12.4 GB** (6.15 + 6.29 split)",
        "notes": "opencode server config"
      },
      {
        "context": "262144 (full)",
        "vram": "**26.2 GB** (13.0 + 13.2 split)",
        "notes": "loads and serves on 2xT4"
      }
    ]
  },
  "sourceFiles": [
    "2x Tesla T4 Kaggle Benchmarks.md",
    "Soup vs Unsloth Fine-Tuning Benchmark Tesla T4 2026.md",
    "Spark X2.5 Agentic Benchmark Report.md",
    "Ternary Bonsai 2 27B Benchmark Report.md",
    "Ternary Bonsai 2.5 27B T4 Benchmark Report.md"
  ],
  "limitations": [
    "These notes describe how we measured. They are not limits of the T4 GPUs themselves.",
    "Our 0 to 100 quality score is a similarity check against the prompt. It tells you whether the output followed the words, not whether people like it.",
    "Images were tested at 1024x1024. Video clips were kept short and used each model's normal preset.",
    "We stopped the 13B video run halfway through its download. The Kaggle session ran out of writable space at 57 of 93 GB, so this says nothing about the model itself.",
    "Most timings include a fresh model load. Rows marked warm or batched reuse a model that is already loaded.",
    "Inkling speeds are token generation with 512, 4096 and 16K-32K prompts and 256 generated tokens (3 repetitions). Agent rows are two multi-file tool-loop tasks, not a full coding benchmark.",
    "Inkling 4-bit quants were only measured in a GPU-plus-CPU hybrid at 1.9-2.4 tokens per second, because llama.cpp has no way to split this architecture across both T4s.",
    "AP-IQ2_XXS did not load on llama.cpp b12858: its file contains NVFP4 expert tensors with no weight scale, so it is a failure row, not a slow result."
  ],
  "engines": {
    "inference": [
      {
        "rank": 1,
        "engine": "llama.cpp (GGUF text)",
        "status": "works",
        "best": "38.39 tok/s text (Inkling-2-Mini)",
        "runs": "38.39 tok/s on drofn 8GB-32K at 32K context; 26.5 tok/s on the older Inkling quant with vision at 37.3 s per image chat; 22.9 tok/s on Ternary 27B on both T4s; also the runner inside Ollama. Pick the build that matches your driver: the CUDA 12.8 prebuilt works on CUDA 13.0, the 13.5 flavor does not"
      },
      {
        "rank": 2,
        "engine": "stable-diffusion.cpp (GGUF image)",
        "status": "works",
        "best": "374 images/hour (FLUX.2 klein)",
        "runs": "374 images/hour (FLUX.2 klein); native 4096px H3 at 5.5 images/hour; all four image models and every measured H3 track; build from source with the architecture pinned to sm_75"
      },
      {
        "rank": 3,
        "engine": "diffusers (video and native pipelines)",
        "status": "works",
        "best": "27.6 s per warm clip (LTX 2B)",
        "runs": "LTX 2B distilled at 27.6 s per warm clip; CogVideoX-2b at 1053 s; the video project; no FP4/FP8 checkpoints on T4 (Inkling native needs ~53 GB dequant)"
      },
      {
        "rank": 4,
        "engine": "Ollama",
        "status": "works, lags new archs",
        "best": "119 tok/s (LFM2.5-8B-A1B, warm)",
        "runs": "119 tok/s on LiquidAI LFM2.5-8B-A1B (warm server); the chat leaderboard; fails on inkling2_loop and MLX-only tags"
      },
      {
        "rank": 5,
        "engine": "ComfyUI",
        "status": "attempted, not completed",
        "best": "queued for the Kromoss sweep",
        "runs": "H3 track: needs a GGUF-aware workflow and a nonstandard encoder; queued for Kromoss"
      },
      {
        "rank": 6,
        "engine": "vLLM",
        "status": "failed",
        "best": "SM75 unsupported (needs SM80+ nightly)",
        "runs": "Inkling support is nightly and SM80+; the T4 is SM75, so this GGUF path is not a vLLM comparison"
      },
      {
        "rank": 7,
        "engine": "SGLang",
        "status": "failed",
        "best": "no Python 3.13 / CUDA 13 wheel",
        "runs": "no wheel for Python 3.13 / CUDA 13; excluded in the H3 plan for sm_75"
      },
      {
        "rank": 8,
        "engine": "raw transformers",
        "status": "limited",
        "best": "unknown model type on newest archs",
        "runs": "component library behind diffusers; unknown model type on the newest architectures"
      },
      {
        "rank": 9,
        "engine": "WanGP",
        "status": "not benchmarkable",
        "best": "interactive launcher only",
        "runs": "interactive Gradio launcher only; no headless reproducible call"
      }
    ],
    "finetuning": [
      {
        "rank": 1,
        "engine": "Unsloth",
        "status": "works",
        "best": "6.9 GB peak, loss 0.829, 8.65 s per step",
        "runs": "the 8B QLoRA fine-tune; the soup variant lands at the same 6.9 GB, loss 0.8044"
      },
      {
        "rank": 2,
        "engine": "transformers Trainer",
        "status": "limited",
        "best": "14.5 GB peak, loss 0.8058",
        "runs": "2.1x Unsloth's memory; runs out of memory at 14.5 GB when the import path is blocked"
      }
    ],
    "verdict": "On this box: llama.cpp for GGUF text and the newest architectures, stable-diffusion.cpp for GGUF image models, diffusers for video and native pipelines, Ollama for convenience on models it knows, and Unsloth for fine-tuning at half the memory of the stock trainer."
  }
};
