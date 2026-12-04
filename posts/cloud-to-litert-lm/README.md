---
title: "From Cloud LLMs to LiteRT-LM: A Shift in Engineering Mindset"
description: "A shift in engineering mindset from cloud inference to on-device AI."
date: "2026-12-04"
tags: ["On-device AI","System design"]
cover: cover.svg
type: explainer
featured: true
---

# From Cloud LLMs to LiteRT-LM: A Shift in Engineering Mindset

Moving inference onto a device is not just replacing an API. It changes the engineering constraints of the application.

## 1. From API consumer to inference operator

![Cloud and edge architecture](architecture.svg)

Cloud providers manage model serving, scheduling and accelerator resources. LiteRT-LM is Google's orchestration layer on top of LiteRT, managing conversational inference, generation and KV state. Your application must select and distribute a compatible model, initialize the engine and manage its lifecycle. CPU, GPU and NPU availability depends on the platform and model.

## 2. Memory is a budget

![Memory budget](memory.svg)

For a hypothetical dense 2B-parameter model, theoretical weight storage is 8 GB at FP32, 4 GB at FP16, 2 GB at INT8 and 1 GB at INT4. Actual model files and runtime allocations include additional overhead. Model weights, KV cache, activations and runtime buffers compete with the operating system and other applications.

Choose the smallest model that reliably solves the task, not the largest model that barely fits.

<iframe src="./quantization-lab.html" title="Model weight budget" sandbox="allow-scripts" loading="lazy" height="360"></iframe>

## 3. Prefill and decode are different workloads

![Inference phases](inference.svg)

Prefill processes the prompt with substantial parallelism. Standard autoregressive decode generates tokens sequentially and is often bandwidth-bound at batch size one.

Google's published Gemma 4 E2B benchmark on Galaxy S26 Ultra illustrates the distinction:

| Backend | Prefill tok/s | Decode tok/s | TTFT |
| --- | ---: | ---: | ---: |
| CPU | 557 | 47 | 1.8 s |
| GPU | 3808 | 52 | 0.3 s |

These are vendor measurements, not independent tests. The GPU improves prefill much more than decode in this configuration.

![Published prefill and decode throughput on CPU and GPU.](prefill-benchmark.svg)

## 4. Bandwidth matters

For a simplified dense model reading its weights once per generated token, idealized decode throughput is effective memory bandwidth divided by weight bytes accessed per token. At 40 GB/s and 1.5 GB per token, this gives 26.7 tokens/s before computation, KV traffic and other overhead. Quantization and memory locality can improve performance; accelerator TOPS alone cannot predict it.

<iframe src="./bandwidth.html" title="Decode bandwidth estimator" sandbox="allow-scripts" loading="lazy" height="310"></iframe>

[Open bandwidth calculator](bandwidth.html)

## 5. Context is not cheap

For a conventional transformer, batch-one KV cache bytes are approximately 2 × layers × KV heads × head dimension × cached tokens × bytes per element. A hypothetical 24-layer model with eight KV heads, dimension 128 and FP16 cache uses 96 KiB per token, or 768 MiB at 8192 tokens. Actual architectures may use sliding windows or cache compression.

Retrieve selectively, summarize old history, and expose only relevant tools. Optimize useful information per token.

![Linear KV-cache growth for the hypothetical model.](kv-growth.svg)

<iframe src="./kv-cache.html" title="KV cache calculator" sandbox="allow-scripts" loading="lazy" height="310"></iframe>

[Open KV cache calculator](kv-cache.html)

## 6. The model should not do everything

An offline hiking assistant should use GPS for location, offline map data for trails, and a routing algorithm for navigation. A small model can interpret intent and explain verified results. The offline path needs downloaded maps and routing data. Compatible LiteRT-LM models support tool calling and constrained generation.

![Local inference delegates deterministic work to offline tools.](offline-tools.svg)

## 7. Manage the inference lifecycle

Download and verify the model, initialize the engine, reuse it when appropriate, cancel generation when needed and release resources under memory pressure. Keeping a model warm trades memory for responsiveness. Plan model updates and rollback.

![Inference engine initialization, reuse and resource release.](engine-lifecycle.svg)

## 8. Choose hardware empirically

CPU is a useful compatibility baseline. GPU can excel at parallel workloads. NPU can offer efficient execution for supported models and operators. Transfers, synchronization and unsupported operations can erase theoretical advantages. Benchmark the actual device and model.

## 9. Optimize sustained performance

Phones share limited power and cooling with other applications. A fast initial burst does not guarantee sustained throughput. Measure cold and warm startup, time to first token, prefill and decode TPS, P95/P99 inter-token latency, peak memory, energy per task, temperature and task success.

## 10. Route capabilities, not just models

![Capability routing](routing.svg)

Use deterministic code for deterministic tasks, local inference for suitable private or offline tasks, and optional cloud inference for complex requests when permitted. Never silently upload private context. An offline application must have a functional offline path.

## 11. Start with LiteRT-LM

Install the Python package with `pip install litert-lm`, download a compatible model and use the documented engine API:

```python
import litert_lm

with litert_lm.Engine("model.litertlm", backend=litert_lm.Backend.GPU()) as engine:
    with engine.create_conversation() as conversation:
        print(conversation.send_message("Explain on-device AI."))
```

This example follows the official API documentation; it has not been executed here.

## Conclusion

The cloud era encouraged model-centric design. On-device AI encourages system-centric design: efficient context, specialized tools, hardware-aware execution, resource management and graceful degradation.

The transition from cloud LLMs to LiteRT-LM is not just a change in inference location. It is a return to systems engineering.

## References

- [LiteRT-LM repository](https://github.com/google-ai-edge/LiteRT-LM)
- [Official overview and benchmarks](https://developers.google.com/edge/litert-lm/overview)
- [API overview](https://developers.google.com/edge/litert-lm/api_overview)
- [Google engineering blog](https://developers.googleblog.com/blazing-fast-on-device-genai-with-litert-lm/)
- [Build and benchmark guide](https://github.com/google-ai-edge/LiteRT-LM/blob/main/docs/getting-started/build-and-run.md)
