---
title: "From MEMORY.md to Muse.ai: How AI Agent Memory Evolves"
description: "Building persistent agent memory from Markdown to intelligent retrieval."
date: "2026-12-04"
tags: ["AI agents","Memory"]
cover: cover.svg
type: deep-dive
---

# From MEMORY.md to Muse.ai: How AI Agent Memory Evolves

Building a persistent memory system, from a simple Markdown file to intelligent context retrieval.

Most personal agents can start with a Markdown file. It is portable, editable and requires no infrastructure. But months of conversations, changing preferences and project decisions expose the limits of indiscriminate prompt injection.

![Memory evolution](evolution.svg)

## Level 0 — A single Markdown file

Read MEMORY.md into the prompt at the beginning of each session. Store durable preferences and decisions, not every conversation. This is cheap and transparent, but the file grows, irrelevant tokens accumulate, and old decisions conflict with new ones.

## Level 1 — Indexed Markdown

![Lazy loading](lazy-loading.svg)

Turn MEMORY.md into a compact index of topic files. Load only the relevant topic on demand. Meta's [Muse Code documentation](https://dev.meta.ai/docs/muse-code/configuration) describes this approach, including a background observer that can surface relevant notes. Muse Code is distinct from the consumer Muse product.

## Level 2 — Separate events from knowledge

On Monday the user chooses PostgreSQL; on Wednesday they reconsider; on Friday they choose SQLite. Preserve the historical events while materializing the current decision. This resembles event sourcing and materialized views. Store the entity, key, value, source, timestamp and superseded record. Explicit corrections should take precedence over inferred preferences.

![Immutable decision history and a materialized current value.](event-history.svg)

<iframe src="./consolidation-lab.html" title="Memory consolidation lab" sandbox="allow-scripts" loading="lazy" height="360"></iframe>

## Level 3 — Hybrid retrieval

![Retrieval pipeline](retrieval.svg)

Keyword search handles exact identifiers; semantic search handles paraphrases; structured filters handle entities, dates and project boundaries. Merge candidates, rank for relevance and freshness, resolve conflicts and fit the evidence into a token budget. A vector index is not a source of truth.

## Level 4 — Background consolidation

![Consolidation pipeline](consolidation.svg)

Separate the latency-sensitive conversation path from memory maintenance. A background worker extracts durable facts, deduplicates, resolves conflicts and updates summaries. This introduces eventual consistency: combine recent events with consolidated knowledge and persist explicit corrections immediately.

## Level 5 — Persistent agents

![Simplified Muse runtime](muse-runtime.svg)

Meta's consumer Muse gives users a dedicated Linux VM with a persistent workspace, an agent harness called Hatch, tools and background jobs. Its published security architecture places durable application state in PostgreSQL outside the isolated runtime and uses a separate Sentinel authority for external actions. The Verge reported Markdown memory and nightly conversation review after inspecting the filesystem.

The diagram is a conceptual overview, not a network or permission-flow specification. Meta has not fully disclosed the consumer product's retrieval algorithms, memory schemas or consolidation prompts. The preceding levels are proposed implementation patterns, not a reverse-engineered description of Muse.

## Build your own

Start with SQLite, FTS5, Markdown and an event log. Add a scheduled consolidation worker, then embeddings if measured retrieval failures justify them. Treat indexes and summaries as rebuildable derivatives of authoritative records. Respect retention and deletion requirements across both records and derivatives.

Measure retrieval recall, context precision, stale-memory usage, update latency, token overhead, task success and deletion correctness. Replay representative conversations and corrections against each implementation before adding complexity.

![A reproducible memory evaluation loop.](memory-evaluation.svg)

## Conclusion

The journey from MEMORY.md to a Muse-like agent is not necessarily a migration from files to databases. It is a progression from passive storage to active knowledge management. The breakthrough is not more memory, but a system that manages memory intelligently over time.

## References

- [Meta: Introducing Muse](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/)
- [Meta: How We Built Safety Into Muse](https://muse.ai/blog/security-and-safety-for-ai-agents-our-approach-with-muse)
- [Meta: Muse Code configuration and context](https://dev.meta.ai/docs/muse-code/configuration)
- [The Verge: Muse filesystem investigation](https://www.theverge.com/ai-artificial-intelligence/1000222/meta-muse-ai-filesystem)
