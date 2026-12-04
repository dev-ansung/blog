from pathlib import Path
import html, re, shutil
import markdown

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "_site"
if OUT.exists(): shutil.rmtree(OUT)
OUT.mkdir()
shutil.copytree(ROOT / "site", OUT / "assets")
def page(title, body, prefix):
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)} | Engineering Notes</title><script src="{prefix}assets/theme.js"></script><link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/daisyui@5.8.3/daisyui.css"><link rel="stylesheet" href="{prefix}assets/style.css"></head><body><header><a href="{prefix}">Engineering Notes.</a><nav><a href="https://github.com/dev-ansung/blog">GitHub</a><button type="button" id="theme-toggle" class="btn btn-ghost btn-circle" aria-label="Toggle color theme">☾</button></nav></header><main>{body}</main><footer>Engineering Notes · Technical articles and interactive illustrations</footer></body></html>'''
cards = []
for source in sorted((ROOT / "posts").glob("*/README.md"), key=lambda p:p.parent.name):
    slug = source.parent.name
    raw = source.read_text(encoding="utf-8")
    title = next((line[2:].strip() for line in raw.splitlines() if line.startswith("# ")), slug)
    desc = next((line.strip() for line in raw.splitlines() if line.strip() and not line.startswith(("#","!","<"))), "")
    dest = OUT / "posts" / slug
    shutil.copytree(source.parent, dest)
    body = markdown.markdown(raw, extensions=["extra","toc","sane_lists"])
    (dest / "index.html").write_text(page(title, '<article>'+body+'</article>', "../../"), encoding="utf-8")
    thumb = next(iter(sorted(source.parent.glob("*.svg"))), None)
    img = f'<img alt="" src="posts/{html.escape(slug)}/{html.escape(thumb.name)}">' if thumb else ""
    cards.append(f'<section class="post">{img}<div><h2><a href="posts/{html.escape(slug)}/">{html.escape(title)}</a></h2><p>{html.escape(desc[:220])}</p></div></section>')
(OUT / "index.html").write_text(page("Home", '<h1>Understanding systems, visually.</h1><p class="intro">AI infrastructure, distributed systems and on-device intelligence.</p>'+''.join(cards), "./"), encoding="utf-8")
(OUT / ".nojekyll").touch()
print(f"Built {len(cards)} articles")
