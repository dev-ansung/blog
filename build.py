from pathlib import Path
import html, re, shutil, math, json
from datetime import date
import markdown
from validate import split_article

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "_site"
if OUT.exists(): shutil.rmtree(OUT)
OUT.mkdir()
shutil.copytree(ROOT / "site", OUT / "assets")
def page(title, body, prefix, home=False):
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)} | Engineering Notes</title><script src="{prefix}assets/theme.js"></script><link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/daisyui@5.8.3/daisyui.css"><link rel="stylesheet" href="{prefix}assets/style.css"></head><body class="{'home-page' if home else 'article-page'}"><header><a href="{prefix}">Engineering Notes.</a><nav><a href="https://github.com/dev-ansung/blog">GitHub</a><button type="button" id="theme-toggle" class="btn btn-ghost btn-circle" aria-label="Toggle color theme">☾</button></nav></header><main>{body}</main><footer>Engineering Notes · Technical articles and interactive illustrations</footer></body></html>'''
cards = []
entries = []
for source in sorted((ROOT / "posts").glob("*/README.md"), key=lambda p:p.parent.name):
    slug = source.parent.name
    meta, raw = split_article(source.read_text(encoding="utf-8"))
    title = meta["title"]
    desc = meta["description"]
    dest = OUT / "posts" / slug
    shutil.copytree(source.parent, dest)
    body = markdown.markdown(raw, extensions=["extra","toc","sane_lists"])
    body = re.sub(r"<h1\b[^>]*>.*?</h1>", "", body, count=1, flags=re.S)
    reading = max(1, math.ceil(len(raw.split()) / 220))
    published = date.fromisoformat(meta["date"]).strftime("%B %d, %Y")
    tags = "".join(f'<span class="badge badge-outline">{html.escape(t)}</span>' for t in meta["tags"])
    heading = f'<div class="article-heading"><a class="eyebrow" href="../../">Engineering Notes / {html.escape(meta["type"].replace("-", " "))}</a><h1>{html.escape(title)}</h1><p class="intro">{html.escape(desc)}</p><p class="article-meta">{published} · {reading} min read</p><div class="tags">{tags}</div><img class="cover" src="cover.svg" alt=""></div>'
    counter = [0]
    def figure(match):
        counter[0] += 1
        img = match.group(0)
        alt = re.search(r'alt="([^"]*)"', img)
        caption = alt.group(1) if alt else ""
        return f'<figure>{img}<figcaption>Figure {counter[0]}. {caption}</figcaption></figure>'
    body = re.sub(r'<img\b[^>]*>', figure, body)
    body = heading + body
    (dest / "index.html").write_text(page(title, '<article>'+body+'</article>', "../../"), encoding="utf-8")
    thumb = source.parent / meta["cover"]
    img = f'<img alt="" src="posts/{html.escape(slug)}/{html.escape(thumb.name)}">' if thumb else ""
    entries.append((meta, slug, published, reading))
entries.sort(key=lambda e: e[1])
entries.sort(key=lambda e: e[0]["date"], reverse=True)
topics = sorted({tag for meta, *_ in entries for tag in meta["tags"]}, key=str.casefold)
def card(entry, featured=False):
    meta, slug, published, reading = entry
    esc = html.escape
    href = f"posts/{esc(slug)}/"
    tags = esc(json.dumps(meta["tags"]), quote=True)
    search = esc(" ".join([meta["title"], meta["description"], *meta["tags"], meta["type"]]).lower(), quote=True)
    cls = "featured" if featured else "article-card"
    return f'<section class="{cls}" data-tags="{tags}" data-search="{search}"><a class="cover-link" href="{href}"><img src="{href}cover.svg" alt="" loading="lazy"></a><div class="card-copy"><p class="eyebrow">{esc(meta["tags"][0])} · {esc(meta["type"].replace("-", " "))}</p><h2><a href="{href}">{esc(meta["title"])}</a></h2><p>{esc(meta["description"])}</p><p class="article-meta">{published} · {reading} min read</p></div></section>'
featured = next((e for e in entries if e[0].get("featured")), None)
options = "".join(f'<option value="{html.escape(t)}">{html.escape(t)}</option>' for t in topics)
home = '<section class="home-intro"><h1>Understanding systems, visually.</h1><p class="intro">AI infrastructure, distributed systems and on-device intelligence.</p></section>'
home += '<div class="discovery"><label>Search articles<input id="article-search" type="search" placeholder="Search by title or topic"></label><label>Topic<select id="topic-filter"><option value="">All topics</option>'+options+'</select></label></div>'
if featured: home += card(featured, True)
home += '<div class="index-heading"><h2>Latest articles</h2><span id="result-count" role="status">'+str(len(entries))+' articles</span></div><div class="article-grid">'+''.join(card(e) for e in entries)+'</div><p id="empty-results" hidden>No matching articles.</p><script src="assets/index.js" defer></script>'
(OUT / "index.html").write_text(page("Home", home, "./", home=True), encoding="utf-8")
cards = entries
(OUT / ".nojekyll").touch()
print(f"Built {len(cards)} articles")
