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
def page(title, body, prefix, home=False, draft=False):
    robots = '<meta name="robots" content="noindex,nofollow">' if draft else ""
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{robots}<title>{html.escape(title)} | Engineering Notes</title><script src="{prefix}assets/theme.js"></script><link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/daisyui@5.8.3/daisyui.css"><link rel="stylesheet" href="{prefix}assets/style.css"></head><body class="{'home-page' if home else 'article-page'}"><header><a class="brand" href="{prefix}"><svg viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="7" fill="#2563eb"/><path d="M8 9h16M8 16h11M8 23h16" stroke="white" stroke-width="2.5"/><circle cx="24" cy="16" r="2" fill="white"/></svg>engineering.notes</a><nav><a href="https://github.com/dev-ansung/blog">GitHub</a><button type="button" id="theme-toggle" class="btn btn-ghost btn-circle" aria-label="Toggle color theme">☾</button></nav></header><main>{body}</main><footer>Engineering Notes · Technical articles and interactive illustrations</footer></body></html>'''
cards = []
entries = []
for source in sorted((ROOT / "posts").glob("*/README.md"), key=lambda p:p.parent.name):
    slug = source.parent.name
    meta, raw = split_article(source.read_text(encoding="utf-8"))
    draft = meta.get("status", "published") == "draft"
    title = meta["title"]
    desc = meta["description"]
    dest = OUT / "posts" / slug
    shutil.copytree(source.parent, dest)
    md = markdown.Markdown(extensions=["extra","toc","sane_lists"])
    body = md.convert(raw)
    toc = "".join('<a href="#'+html.escape(t["id"], quote=True)+'">'+html.escape(t["name"])+'</a>' for t in md.toc_tokens for t in ([t] if t["level"] == 2 else t.get("children", [])) if t["level"] == 2)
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
    notice = '<aside class="draft-notice"><strong>Draft preview</strong> · Work in progress. Experiments may be incomplete.</aside>' if draft else ""
    body = notice + heading + body
    (dest / "index.html").write_text(page(title, '<div class="progress" aria-hidden="true"></div><div class="article-layout"><aside class="toc"><details open><summary>On this page</summary>'+toc+'</details></aside><article>'+body+'</article></div><script src="../../assets/article.js" defer></script>', "../../", draft=draft), encoding="utf-8")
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
    status = meta.get("status", "published")
    hidden = " hidden" if status == "draft" else ""
    badge = '<span class="draft-label">Draft · Preview</span>' if hidden else ""
    return f'<section class="{cls}" data-status="{status}"{hidden} data-tags="{tags}" data-search="{search}"><a class="cover-link" href="{href}"><img src="{href}cover.svg" alt="" loading="lazy"></a><div class="card-copy">{badge}<p class="eyebrow">{esc(meta["tags"][0])} · {esc(meta["type"].replace("-", " "))}</p><h2><a href="{href}">{esc(meta["title"])}</a></h2><p>{esc(meta["description"])}</p><p class="article-meta">{published} · {reading} min read</p></div></section>'
featured = next((e for e in entries if e[0].get("featured") and e[0].get("status","published")=="published"), None)
options = "".join(f'<option value="{html.escape(t)}">{html.escape(t)}</option>' for t in topics)
home = '<section class="home-intro"><p class="eyebrow">An independent engineering journal</p><h1>Complex systems.<br><span>Clearly explained.</span></h1><p class="intro">Exploring software infrastructure, browser engineering and artificial intelligence through visual explanations and interactive experiments.</p></section>'
home += '<div class="discovery"><label>Search articles<input id="article-search" type="search" placeholder="Search by title or topic"></label><label>Topic<select id="topic-filter"><option value="">All topics</option>'+options+'</select></label><label>Status<select id="status-filter"><option value="published">Published</option><option value="draft">Drafts</option><option value="all">All articles</option></select></label></div>'
if featured: home = home.replace('<div class="discovery">', card(featured, True)+'<div class="discovery">', 1)
home += '<div class="index-heading"><h2 id="index-title">Latest articles</h2><span id="result-count" role="status">'+str(sum(e[0].get("status","published")=="published" for e in entries))+' articles</span></div><div class="article-grid">'+''.join(card(e) for e in entries)+'</div><p id="empty-results" hidden>No matching articles.</p><script src="assets/index.js" defer></script>'
(OUT / "index.html").write_text(page("Home", home, "./", home=True), encoding="utf-8")
cards = entries
(OUT / ".nojekyll").touch()
print(f"Built {len(cards)} articles")
