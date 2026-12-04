# Publishing conventions
Each article lives in posts/<slug>/README.md with its own SVG and HTML assets. Use relative links. Start with a single H1 and introductory paragraph. Include sources and distinguish measured from illustrative results. Interactive widgets must be self-contained HTML with vanilla JS, accessible labels, no network requests, and responsive styling. Embed using an iframe with sandbox="allow-scripts", title, loading="lazy" and explicit height. Only trusted authors may commit HTML. Run python build.py after installing requirements.txt. GitHub Pages deploys _site via Actions. No manual article registry is needed.

## Required contract
Read blog.config.yml and blog.schema.json before authoring. Every README.md starts with YAML front matter (title, description, quoted ISO date, tags, cover), followed by one H1. Include at least one SVG, one sandboxed widget and a References section. Run python validate.py and python build.py before publishing. Prefer article branches and pull requests; inspect CI failures and fix them before merge. Do not weaken validation to pass a malformed article. Static checks do not prove technical accuracy, accessibility or browser behavior.

## Editorial design
No personal name, author byline, biography or author metadata. Use type: explainer, deep-dive or tutorial. Each post has a dedicated cover.svg with 800 × 450 viewBox. The generator owns article headers, reading time, tags and figure numbering; use descriptive image alt text for captions. Prefer descriptive unnumbered headings and semantic diagram colors (blue application, purple AI, amber storage, green execution, red failure, slate infrastructure). Keep content and widgets within the article directory.

## Homepage
The index is generated from article metadata, sorted by descending date with slug as tie-breaker. Tags populate topic filters; search covers title, description, tags and article type. Optional featured: true selects one article; at most one is allowed. Do not manually register articles. No personal bylines. Homepage is wide and responsive; article pages retain reading width.

## Publication lifecycle
New articles must explicitly use status: draft until approved for publication. Existing articles without status are treated as published for backward compatibility. Set status: published to publish. Drafts are publicly accessible previews, excluded from the default index and featured selection, and marked noindex. Draft editorial completeness checks warn; metadata and security checks still fail. The experimental HDR bundling step may fail without blocking deployment only while HDR is a draft. Never treat draft previews as private.
