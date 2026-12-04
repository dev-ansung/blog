---
status: draft
title: "Beyond #FFFFFF: Exploring HDR on the Web"
description: "Why white is not the brightest color on your screen, and how to create synthetic HDR highlights using WebAssembly."
date: "2026-12-04"
tags: ["Web", "Browser engineering", "HDR"]
cover: cover.svg
type: deep-dive
---

# Beyond #FFFFFF: Exploring HDR on the Web

A white pixel on a webpage is not necessarily the brightest pixel your display can produce. HDR images can request luminance above ordinary SDR reference white. Try the experiment on an HDR-capable display with HDR enabled.

[Open the interactive HDR image lab](playground.html)

The lab is experimental: it generates a synthetic gain map from an SDR image and uses a WASM-backed JPEG packaging library. It is not a calibrated luminance measurement or a way to recover clipped scene detail. Start at low gain.

## White is a reference, not a ceiling

Suppose SDR white is displayed at 200 nits and the display can produce a 1000-nit highlight. The theoretical headroom is five times reference white. Actual output depends on display settings, tone mapping, ambient conditions and power limits.

![Theoretical luminance headroom](headroom-scale.svg)

<iframe src="headroom.html" title="Illustrative HDR headroom calculator" sandbox="allow-scripts" loading="lazy" height="280"></iframe>

## One JPEG, two interpretations

![An SDR base image, a gain map and reconstruction metadata](gain-map.svg)

Ultra HDR stores an ordinary JPEG alongside a gain map and metadata. A legacy decoder displays the base image. A compatible decoder reconstructs brighter highlights according to available display headroom.

## Build a synthetic gain map

The lab decodes an uploaded image using Canvas, limits its dimensions, and assigns a normalized gain-map value based on the brightest RGB channel. This is a deliberately simple selection heuristic, not a perceptual luminance calculation.

For a normalized gain-map value g and maximum exposure boost E in stops, the intended full-headroom multiplier is approximately 2^(g × E). The map is compressed as a second JPEG. The WASM codec packages the base JPEG, map and metadata. The resulting Blob is displayed using a native image element rather than a conventional SDR canvas.

![Gain map to exposure multiplier](gain-curve.svg)

[Try encoding and downloading an image](playground.html)

## Where the browser matters

Image decoding, color management, compositing and the operating system display pipeline all influence the final result. The dynamic-range media query is a capability hint, not proof that a particular image will be rendered in HDR. Screenshots may tone-map or otherwise change the original appearance.

![Browser HDR rendering pipeline](browser-pipeline.svg)

## Why WebAssembly?

The browser can produce ordinary JPEGs with Canvas, but portable gain-map packaging requires additional encoding logic. A precompiled libultrahdr binding avoids reimplementing JPEG container metadata. The lab runs as a separate static page so it can load local modules without changing the sandbox policy for embedded calculators.

![Experimental local encoding pipeline](wasm-pipeline.svg)

## Limitations

The prototype uses synthetic highlights, a maximum image dimension of 1024 pixels, and main-thread encoding. Browser compatibility, actual HDR output and the generated file's gain-map metadata require independent testing. No uploaded image is sent to a server. Avoid excessive brightness in marketing or other content.

## References

- [Inspiration: (Ab)use HDR images for marketing](https://tn1ck.com/blog/abuse-hdr-images-for-marketing)
- [Ultra HDR image format](https://developer.android.com/guide/topics/media/platform/hdr-image-format)
- [libultrahdr](https://github.com/google/libultrahdr)
- [WASM bindings](https://github.com/MONOGRID/libultrahdr-wasm)
- [gainmap-js](https://github.com/MONOGRID/gainmap-js)
