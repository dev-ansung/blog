---
title: "From LLVM Coverage to AI-Generated Web Platform Tests"
description: "Revisiting WPT-Gen through native Chromium coverage, specification audits and the challenge of turning missing behavior into meaningful tests."
date: "2026-12-04"
tags: ["Browser engineering", "Testing", "AI agents"]
cover: cover.svg
type: deep-dive
---

# From LLVM Coverage to AI-Generated Web Platform Tests

While working on Chrome, I worked on enabling LLVM-based native C++ coverage collection for the entire Web Platform Test suite. I also proposed using large language models to audit existing tests and draft new ones to address missing coverage. I left Google before seeing how that idea developed.

Revisiting the public WPT-Gen project today, I find the distinction between measuring execution and understanding behavior particularly interesting. This is a retrospective on my original motivation and an examination of the public project's documented design, not a claim of authorship of its subsequent implementation.

## Measuring a browser from the outside

Web Platform Tests (WPT) verify observable web behavior across browser engines. A JavaScript test can exercise native Blink code through WebIDL bindings, rendering, scheduling and other subsystems.

LLVM source-based coverage instruments compiled code with execution counters. A typical suite-level workflow collects raw profiles from instrumented processes, merges them across test workers, and maps counters back to source regions. ![LLVM instrumentation and suite-wide aggregation](llvm-pipeline.svg)

For example:

```bash
llvm-profdata merge -sparse *.profraw -o suite.profdata
llvm-cov export ./instrumented_binary \
  -instr-profile=suite.profdata > coverage.json
```

This is a generic LLVM example, not the exact historical Chromium command. Real browser builds may require additional instrumented objects and matching build artifacts. Process lifetime, sandboxing, profile collisions and distributed aggregation all complicate collection.

My work was at suite granularity, not individual-test attribution. Aggregated counters tell us whether a region ran, but do not identify which test reached it.

## Execution is not verification

A covered region may have executed as a side effect without any assertion checking its behavior. An uncovered region might be a browser-specific optimization rather than a missing web-standard test.

Consider a hypothetical API accepting integers between zero and one hundred. Two tests can exercise both decision outcomes while leaving boundary conditions and invalid types untested.

![Execution versus semantic verification](coverage-matrix.svg)

<iframe src="coverage-lab.html" title="Execution versus scenario coverage laboratory" sandbox="allow-scripts" loading="lazy" height="560"></iframe>

The experiment executes a small JavaScript function and checks expected results. Its metrics count decision outcomes and a fixed list of scenarios; neither is a measured Chromium coverage statistic or a complete specification-coverage metric.

The important distinction is the test oracle: the expected result must come from the specification, not merely from what one browser currently does.

## What WPT-Gen became

The public [WPT-Gen repository](https://github.com/GoogleChromeLabs/wpt-gen) describes a Python CLI organized around four phases: collecting feature context, deriving requirements, auditing existing tests, and generating test files from approved suggestions. Feature metadata helps locate relevant tests and documentation. The generator uses Google ADK, and model configuration supports different providers and reasoning versus generation categories.

The key architectural decision is to make the missing behavior explicit before generating code. This gives a reviewer something more useful than a pile of plausible-looking tests.

![Native LLVM coverage and semantic WPT auditing as complementary signals; the dashed path is a proposed integration](pipeline.svg)

The documented audit does not take LLVM profiles as an input. Combining the two approaches is my proposed direction, not a feature I have verified in WPT-Gen.

## Trying the public tool

With Python 3.11 or newer, a local WPT checkout and credentials for a supported model provider, the documented setup is:

```bash
pip install wpt-gen
wpt-gen init --wpt-path /path/to/wpt
wpt-gen generate popover
```

The audit command can be used to investigate gaps without generating files. Check the installed version's help for options. These commands are documented examples; I have not executed a generation run for this article.

There is also evidence of evolution toward reusable infrastructure: [ChromeStatus issue 6345](https://github.com/GoogleChrome/chromium-dashboard/issues/6345) describes switching coverage report generation to the lightweight library, and its [dependency list](https://github.com/GoogleChrome/chromium-dashboard/blob/main/requirements.txt) includes wpt-gen-lib. This establishes an integration effort, not measured production adoption.

## The context window becomes a systems problem

A semantic audit must inspect requirements and potentially many existing tests. [WPT-Gen issue 514](https://github.com/GoogleChromeLabs/wpt-gen/issues/514) describes a historical 50-file safety limit and explores batching, relevance filtering and code summarization to manage context size and cost. The issue is evidence of a documented engineering challenge, not proof that the limit still applies.

![Context management strategies](context-strategies.svg)

Each strategy introduces a different failure mode. Batching needs a reliable merge step; retrieval can omit the one relevant assertion; summarization can erase setup conditions that determine whether a test actually verifies a requirement. An audit should retain source references and uncertainty rather than reduce every requirement to a confident yes or no.

## Combining the two signals

A future system could use uncovered native regions to prioritize investigation, then use specification-grounded reasoning to decide whether a portable test is appropriate. The reverse signal is also valuable: an apparently covered region with no explicit assertion may reveal a semantic gap.

The mapping between native regions and normative requirements is many-to-many and incomplete. Internal implementation details should not become cross-browser test expectations. A useful candidate must link a requirement, observable behavior, existing test evidence and a proposed assertion.

After generation, run lint and tests, review the specification, compare behavior across engines and collect coverage again. A failure may reveal a browser bug rather than a bad test; a passing test may still be redundant or incorrect.

![Proposed test validation loop](review-loop.svg)

## How I would evaluate it

A reproducible experiment would compare naive generation, specification-grounded prompting and WPT-Gen on the same feature and pinned test revision. Hold model and budget constant where practical. Measure reviewed requirement gaps closed, duplicate rate, valid assertions, cross-browser results, incremental native region coverage, token cost and review effort.

Do not optimize for raw test count. The useful unit is a new, correct assertion that verifies behavior previously left unchecked. Mutation testing could provide an additional signal by checking whether new assertions detect deliberately introduced defects.

No independent benchmark or historical commit attribution has been completed for this retrospective. The public documentation supports the architectural analysis, but not a numerical claim about effectiveness.

## References

- [LLVM source-based code coverage](https://clang.llvm.org/docs/SourceBasedCodeCoverage.html)
- [Chromium WPT execution documentation](https://chromium.googlesource.com/chromium/src/+/HEAD/docs/testing/run_web_platform_tests.md)
- [Web Platform Tests documentation](https://web-platform-tests.org/)
- [WPT-Gen public repository and workflow](https://github.com/GoogleChromeLabs/wpt-gen)
- [Large-suite audit design discussion](https://github.com/GoogleChromeLabs/wpt-gen/issues/514)
- [ChromeStatus library integration issue](https://github.com/GoogleChrome/chromium-dashboard/issues/6345)
