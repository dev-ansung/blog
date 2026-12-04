from pathlib import Path
import json, re, sys
from urllib.parse import urlsplit, unquote
from html.parser import HTMLParser
import xml.etree.ElementTree as ET
import markdown, yaml
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent
def split_article(raw):
    parts = raw.split("---", 2)
    if len(parts) != 3 or parts[0].strip():
        raise ValueError("Missing YAML front matter")
    return yaml.safe_load(parts[1]), parts[2].lstrip()

class Elements(HTMLParser):
    def __init__(self, body):
        super().__init__()
        self.tags = []
        self.feed(body)
    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs), self.getpos()[0]))

def validate(root=ROOT):
    errors = []
    def error(code, path, message):
        errors.append(f"{path.relative_to(root)}: {code}: {message}")
    config = yaml.safe_load((root/"blog.config.yml").read_text())
    schema = Draft202012Validator(json.loads((root/"blog.schema.json").read_text()), format_checker=FormatChecker())
    featured = []
    warnings = []
    for folder in sorted((root/"posts").iterdir()):
        if not folder.is_dir(): continue
        path = folder/"README.md"
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", folder.name): error("DIR001",folder,"Invalid slug")
        if not path.is_file():
            error("DIR002",folder,"Missing README.md"); continue
        try: meta, raw = split_article(path.read_text())
        except (ValueError,yaml.YAMLError) as e:
            error("META001",path,str(e)); continue
        for e in schema.iter_errors(meta): error("META002",path,e.message)
        if not isinstance(meta,dict): continue
        draft = meta.get("status","published") == "draft"
        if meta.get("featured") is True:
            if draft: error("INDEX002",path,"Draft cannot be featured")
            else: featured.append(path)
        def editorial(code, path, message):
            if draft: warnings.append(f"{path.relative_to(root)}: WARNING {code}: {message}")
            else: error(code,path,message)
        def asset(value, local=False):
            if not value: return False
            u=urlsplit(value)
            if u.scheme or u.netloc:
                return not local and u.scheme in ("https","http","mailto")
            if not u.path: return not local
            target=(folder/unquote(u.path)).resolve()
            return target.is_relative_to(folder.resolve()) and target.is_file()
        if not asset(meta.get("cover"),True): editorial("META003",path,"Cover missing or outside article")
        rendered=markdown.markdown(raw,extensions=["extra","toc","sane_lists"])
        tags=Elements(rendered).tags
        heads=[int(t[1]) for t,a,l in tags if re.fullmatch("h[1-6]",t)]
        if heads.count(1)!=1 or not heads or heads[0]!=1: error("MD001",path,"Expected one initial H1")
        if any(b>a+1 for a,b in zip(heads,heads[1:])): error("MD002",path,"Skipped heading level")
        if config["require_references"] and not re.search(r"^## References\s*$",raw,re.M): editorial("REF001",path,"Missing References section")
        diagram_sources=set()
        widgets=0
        for t,a,l in tags:
            if t in ("script","object","embed","base") or any(k.startswith("on") for k in a): error("SEC001",path,f"Disallowed article HTML: {t}")
            if t in ("img","a","iframe"):
                value=a.get("href" if t=="a" else "src")
                if not asset(value,t!="a"): editorial("LINK001",path,f"Invalid reference: {value}")
            if t=="img":
                if not a.get("alt"): error("SVG001",path,"Image missing alt text")
                if (a.get("src") or "").endswith(".svg") and asset(a.get("src"),True):
                    target=(folder/unquote(urlsplit(a["src"]).path)).resolve()
                    if target != (folder/"cover.svg").resolve(): diagram_sources.add(target)
            if t=="iframe":
                widgets+=1
                if a.get("sandbox")!="allow-scripts" or not a.get("title") or a.get("loading")!="lazy" or not (a.get("height") or "").isdigit() or not (a.get("src") or "").endswith(".html") or "srcdoc" in a: error("WGT001",path,"Invalid widget iframe attributes")
        if len(diagram_sources)<config["min_diagrams"]: editorial("SVG002",path,"Not enough diagrams")
        if widgets<config["min_widgets"]: editorial("WGT002",path,"Not enough widgets")
        for svg in folder.glob("*.svg"):
            try:
                node=ET.parse(svg).getroot()
                if not node.tag.endswith("}svg") or not node.get("viewBox"): error("SVG003",svg,"Expected SVG root with viewBox")
                if svg.name == "cover.svg" and node.get("viewBox") != "0 0 800 450": error("SVG006",svg,"Cover must use viewBox 0 0 800 450")
                for el in node.iter():
                    if el.tag.split("}")[-1] in ("script","foreignObject") or any(k.startswith("on") for k in el.attrib): error("SVG004",svg,"Active SVG content")
            except ET.ParseError as e: error("SVG005",svg,str(e))
        for widget in folder.glob("*.html"):
            body=widget.read_text()
            if not re.search(r"<meta\s+name=[\"']viewport",body,re.I): error("WGT003",widget,"Missing viewport")
            if re.search(r"\b(?:fetch|XMLHttpRequest|WebSocket|EventSource)\s*\(",body): error("WGT004",widget,"Network API detected")
            for t,a,l in Elements(body).tags:
                if t in ("script","link","img","iframe") and re.match(r"(?i)(?:https?:)?//",a.get("src") or a.get("href") or ""): error("WGT005",widget,"External resource")
    if len(featured)>1: error("INDEX001",featured[1],"At most one featured article is allowed")
    for warning in warnings: print(warning)
    return errors

if __name__=="__main__":
    errors=validate()
    print("\n".join(errors) if errors else "PASS: article contract")
    sys.exit(bool(errors))
