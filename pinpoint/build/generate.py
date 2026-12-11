#!/usr/bin/env python3
"""Build the Pinpoint Cafe operations documents.

Each document is one JSON file in pinpoint/data/. This script renders it to a
self-contained A4 HTML file (fonts, logo and photos embedded) and prints that
to PDF with headless Chromium.

Usage:
    python3 pinpoint/build/generate.py                 # every document
    python3 pinpoint/build/generate.py coffee-bar      # one document
    python3 pinpoint/build/generate.py --html          # HTML only
"""

import base64
import json
import mimetypes
import subprocess
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DIST = ROOT / "dist"
FONTS = ROOT / "assets" / "fonts"
BRAND = ROOT / "assets" / "brand"
PHOTOS = ROOT / "assets" / "photos"


# ---------------------------------------------------------------- helpers

def data_uri(path: Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    if path.suffix == ".woff2":
        mime = "font/woff2"
    elif path.suffix == ".ttf":
        mime = "font/ttf"
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def e(text) -> str:
    """Escape text, then allow **bold** inline."""
    out = escape(str(text))
    parts = out.split("**")
    return "".join(f"<b>{p}</b>" if i % 2 else p for i, p in enumerate(parts))


def pin(colour: str, cls: str = "pin") -> str:
    return f'<img class="{cls}" src="{data_uri(BRAND / f"pin-{colour}.png")}" alt="">'


def wordmark(cls: str = "wordmark") -> str:
    return f'<span class="{cls}">PINPOINT <b>CAFE</b></span>'


def photo(name: str | None) -> str | None:
    if not name:
        return None
    path = PHOTOS / name
    return data_uri(path) if path.exists() else None


# ---------------------------------------------------------------- stylesheet

def stylesheet() -> str:
    raleway = data_uri(FONTS / "Raleway-Variable.woff2")
    jost = data_uri(FONTS / "Jost-Variable.ttf")
    return f"""
@font-face {{ font-family: "Raleway"; src: url({raleway}) format("woff2");
  font-weight: 100 900; font-style: normal; }}
@font-face {{ font-family: "Jost"; src: url({jost}) format("truetype");
  font-weight: 100 900; font-style: normal; }}

:root {{
  --ink: #1a1a1a;
  --paper: #ffffff;
  --mist: #f1f1f1;
  --line: #d6d6d6;
  --slate: #607980;
  --slate-deep: #405155;
  --slate-soft: #e1eff2;
  --alert: #b3261e;
}}

* {{ box-sizing: border-box; }}
html, body {{ margin: 0; padding: 0; background: var(--paper); color: var(--ink);
  font-family: "Jost", "Avenir", sans-serif; font-weight: 400;
  font-size: 10.2px; line-height: 1.5;
  -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
b {{ font-weight: 600; }}

@page {{ size: A4; margin: 16mm 15mm 17mm 15mm; }}
@page :first {{ margin: 0; }}

.display, h1, h2, h3, h4, .wordmark, .eyebrow, th, .tag, .stat .v {{
  font-family: "Raleway", sans-serif; font-variant-numeric: lining-nums; }}

/* ---------- cover ---------- */
.cover {{ position: relative; z-index: 2; width: 210mm; height: 297mm; overflow: hidden;
  background: var(--paper); page-break-after: always; break-after: page;
  display: flex; flex-direction: column; }}
.cover .hero {{ height: 148mm; background: #222 center/cover no-repeat; position: relative; }}
.cover .hero::after {{ content: ""; position: absolute; inset: 0;
  background: linear-gradient(180deg, rgba(0,0,0,.05) 40%, rgba(0,0,0,.45)); }}
.cover .hero .brand {{ position: absolute; left: 16mm; top: 14mm; z-index: 1;
  display: flex; align-items: center; gap: 9px; }}
.cover .hero .brand .pin {{ height: 30px; }}
.cover .hero .brand .wordmark {{ color: #fff; font-size: 13px; letter-spacing: .24em; }}
.cover .hero .title {{ position: absolute; left: 16mm; right: 16mm; bottom: 13mm; z-index: 1;
  color: #fff; }}
.cover .eyebrow {{ font-size: 8.5px; letter-spacing: .32em; text-transform: uppercase;
  font-weight: 600; }}
.cover h1 {{ font-size: 40px; font-weight: 300; letter-spacing: .16em; text-transform: uppercase;
  line-height: 1.12; margin: 5px 0 0; }}
.cover .body {{ flex: 1; padding: 12mm 16mm 14mm; display: flex; flex-direction: column; }}
.cover .intro {{ font-size: 11.5px; line-height: 1.6; max-width: 150mm; margin: 0 0 9mm;
  color: #333; }}
.cover .index-label {{ font-family: Raleway; font-size: 8px; font-weight: 700;
  letter-spacing: .3em; text-transform: uppercase; color: var(--slate);
  border-bottom: 1px solid var(--ink); padding-bottom: 2.5mm; }}
.cover ol.index {{ list-style: none; margin: 0; padding: 0; }}
.cover ol.index li {{ display: flex; align-items: baseline; gap: 5mm; padding: 2.6mm 0;
  border-bottom: 0.6px solid var(--line); }}
.cover ol.index .n {{ font-family: Raleway; font-weight: 300; font-size: 16px; width: 10mm;
  color: var(--slate); font-variant-numeric: lining-nums; }}
.cover ol.index .t {{ font-family: Raleway; font-weight: 600; font-size: 10.5px;
  letter-spacing: .14em; text-transform: uppercase; }}
.cover ol.index .s {{ margin-left: auto; color: #777; font-size: 9px; }}
.cover .meta {{ margin-top: auto; display: flex; justify-content: space-between;
  align-items: flex-end; font-size: 7.5px; letter-spacing: .2em; text-transform: uppercase;
  color: #888; }}
.cover .meta .tagline {{ font-family: Raleway; font-weight: 300; font-size: 13px;
  letter-spacing: .28em; color: var(--ink); }}

/* ---------- chapter head ---------- */
.chapter {{ break-before: page; page-break-before: always; }}
.chapter-head {{ position: relative; z-index: 1; margin: 0 0 7mm; background: var(--ink);
  color: #fff; display: flex; align-items: stretch; min-height: 34mm; }}
.chapter-head .img {{ width: 62mm; background: #333 center/cover no-repeat; flex: none; }}
.chapter-head .txt {{ flex: 1; padding: 6mm 7mm; display: flex; flex-direction: column;
  justify-content: center; }}
.chapter-head .num {{ display: flex; align-items: center; gap: 7px; font-family: Raleway;
  font-size: 8px; letter-spacing: .32em; font-weight: 600; text-transform: uppercase;
  color: #b9c9cd; }}
.chapter-head .num .pin {{ height: 13px; }}
.chapter-head h2 {{ font-size: 24px; font-weight: 300; letter-spacing: .16em;
  text-transform: uppercase; margin: 2.5mm 0 1.5mm; line-height: 1.15; }}
.chapter-head .sub {{ font-size: 10px; color: #cfcfcf; max-width: 120mm; }}

/* ---------- blocks ---------- */
.block {{ margin: 0 0 6mm; break-inside: avoid; page-break-inside: avoid; }}
.block.flow {{ break-inside: auto; page-break-inside: auto; }}
h3 {{ font-size: 9px; font-weight: 700; letter-spacing: .22em; text-transform: uppercase;
  margin: 0 0 2.8mm; padding-bottom: 1.6mm; border-bottom: 1px solid var(--ink);
  display: flex; align-items: baseline; gap: 6px; }}
h3 .hint {{ margin-left: auto; font-family: Jost; font-weight: 400; letter-spacing: 0;
  text-transform: none; font-size: 8.5px; color: #777; }}
.prose p {{ margin: 0 0 2.2mm; }}
.prose p:last-child {{ margin: 0; }}

.cols {{ display: grid; grid-template-columns: 1fr 1fr; gap: 7mm; }}
.cols > div > .block:last-child {{ margin-bottom: 0; }}
.cols.wrapper {{ margin-bottom: 6mm; break-inside: avoid; page-break-inside: avoid; }}

table {{ width: 100%; border-collapse: collapse; }}
th {{ text-align: left; font-size: 7.3px; font-weight: 700; letter-spacing: .16em;
  text-transform: uppercase; color: var(--slate-deep); background: var(--mist);
  padding: 1.6mm 2.2mm; }}
td {{ padding: 1.6mm 2.2mm; border-bottom: 0.6px solid var(--line); vertical-align: top; }}
tr {{ break-inside: avoid; }}
td:empty {{ height: 7mm; }}
td:first-child {{ font-weight: 500; }}
table.kv td:first-child {{ width: 38%; color: var(--slate-deep); font-weight: 600; }}

ol.steps {{ list-style: none; margin: 0; padding: 0; counter-reset: s; }}
ol.steps li {{ counter-increment: s; position: relative; padding: 0 0 1.7mm 7.5mm;
  break-inside: avoid; }}
ol.steps li::before {{ content: counter(s); position: absolute; left: 0; top: .5px;
  width: 4.6mm; height: 4.6mm; border-radius: 50%; background: var(--ink); color: #fff;
  font-family: Raleway; font-weight: 700; font-size: 7px; display: flex;
  align-items: center; justify-content: center; font-variant-numeric: lining-nums; }}
ul.dots {{ margin: 0; padding: 0 0 0 4mm; }}
ul.dots li {{ padding-bottom: 1mm; }}
ul.dots li::marker {{ color: var(--slate); }}

.checklist {{ display: grid; gap: 6mm; }}
.checklist .group h4 {{ font-size: 8px; font-weight: 700; letter-spacing: .2em;
  text-transform: uppercase; margin: 0 0 2mm; color: #fff; background: var(--slate-deep);
  padding: 1.5mm 2.2mm; }}
.checklist ul {{ list-style: none; margin: 0; padding: 0; }}
.checklist li {{ display: flex; gap: 2.4mm; padding: 1.3mm 0; border-bottom: 0.6px dotted #bbb;
  break-inside: avoid; }}
.checklist li::before {{ content: ""; flex: none; width: 3.2mm; height: 3.2mm;
  border: 1px solid var(--ink); margin-top: .6mm; }}

.callout {{ border-left: 3px solid var(--slate); background: var(--slate-soft);
  padding: 3mm 4mm; }}
.callout .label {{ font-family: Raleway; font-weight: 700; font-size: 7.5px;
  letter-spacing: .24em; text-transform: uppercase; color: var(--slate-deep);
  margin-bottom: 1mm; }}
.callout.warning {{ border-left-color: var(--alert); background: #fbeeed; }}
.callout.warning .label {{ color: var(--alert); }}
.callout ul {{ margin: 0; padding-left: 4mm; }}

.stats {{ display: grid; gap: 0; border: 1px solid var(--ink); }}
.stat {{ padding: 3mm 3.5mm; border-right: 1px solid var(--line); }}
.stat:last-child {{ border-right: 0; }}
.stat .v {{ font-size: 19px; font-weight: 300; letter-spacing: .02em; line-height: 1.1; }}
.stat .l {{ font-size: 7.3px; letter-spacing: .18em; text-transform: uppercase; color: #666;
  margin-top: 1mm; }}

/* ---------- recipe card ---------- */
.card {{ border: 1px solid var(--ink); margin: 0 0 5mm; break-inside: avoid;
  page-break-inside: avoid; }}
.card-head {{ display: flex; align-items: center; gap: 3mm; padding: 2.4mm 3.5mm;
  border-bottom: 1px solid var(--ink); }}
.card-head .no {{ font-family: Raleway; font-weight: 300; font-size: 15px; color: var(--slate);
  font-variant-numeric: lining-nums; }}
.card-head h4 {{ font-size: 12.5px; font-weight: 700; letter-spacing: .14em;
  text-transform: uppercase; margin: 0; }}
.card-head .tag {{ margin-left: auto; font-size: 7.3px; font-weight: 700; letter-spacing: .16em;
  text-transform: uppercase; background: var(--mist); padding: 1mm 2mm; white-space: nowrap; }}
.card-desc {{ padding: 2mm 3.5mm 0; color: #555; font-style: normal; }}
.card-body {{ display: grid; grid-template-columns: 0.95fr 1.05fr; gap: 5mm;
  padding: 2.6mm 3.5mm 3mm; }}
.card-body .lab {{ font-family: Raleway; font-size: 7.3px; font-weight: 700;
  letter-spacing: .2em; text-transform: uppercase; color: var(--slate-deep); margin: 0 0 1.6mm; }}
.card-body table td {{ padding: 1.1mm 1.6mm; }}
.card-body table th {{ padding: 1.1mm 1.6mm; }}
.card-body td.q {{ white-space: nowrap; font-weight: 600; text-align: right; width: 1%; }}
.card-body th.q {{ text-align: right; white-space: nowrap; }}
.card-foot {{ display: flex; gap: 4mm; border-top: 0.6px solid var(--line);
  padding: 1.8mm 3.5mm; font-size: 9px; background: #fafafa; }}
.card-foot .k {{ font-family: Raleway; font-weight: 700; font-size: 7px; letter-spacing: .18em;
  text-transform: uppercase; color: var(--slate-deep); margin-right: 1.5mm; }}
.card-foot .allergens {{ margin-left: auto; color: var(--alert); white-space: nowrap; }}
.card-foot .allergens .k {{ color: var(--alert); }}

@media screen {{
  body {{ background: #e9e9e9; }}
  .doc {{ width: 210mm; margin: 0 auto; background: #fff; padding: 0 0 15mm; }}
  .chapter {{ padding: 16mm 15mm 0; }}
}}
"""


# ---------------------------------------------------------------- blocks

def heading(block) -> str:
    if not block.get("heading"):
        return ""
    hint = f'<span class="hint">{e(block["hint"])}</span>' if block.get("hint") else ""
    return f"<h3>{e(block['heading'])}{hint}</h3>"


def b_prose(block):
    paras = "".join(f"<p>{e(p)}</p>" for p in block["paragraphs"])
    return f'<div class="block prose">{heading(block)}{paras}</div>'


def b_table(block):
    headers = block.get("headers")
    rows = block["rows"]
    cls = "" if headers else ' class="kv"'
    thead = ""
    if headers:
        thead = "<tr>" + "".join(f"<th>{e(h)}</th>" for h in headers) + "</tr>"
    body = "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in rows)
    flow = " flow" if len(rows) > 14 else ""
    return f'<div class="block{flow}">{heading(block)}<table{cls}>{thead}{body}</table></div>'


def b_steps(block):
    items = "".join(f"<li>{e(i)}</li>" for i in block["items"])
    return f'<div class="block">{heading(block)}<ol class="steps">{items}</ol></div>'


def b_list(block):
    items = "".join(f"<li>{e(i)}</li>" for i in block["items"])
    return f'<div class="block">{heading(block)}<ul class="dots">{items}</ul></div>'


def b_checklist(block):
    groups = block["groups"]
    cols = block.get("columns", len(groups))
    html = ""
    for g in groups:
        items = "".join(f"<li><span>{e(i)}</span></li>" for i in g["items"])
        html += f'<div class="group"><h4>{e(g["label"])}</h4><ul>{items}</ul></div>'
    return (f'<div class="block flow">{heading(block)}<div class="checklist" '
            f'style="grid-template-columns: repeat({cols}, 1fr)">{html}</div></div>')


def b_callout(block):
    kind = block.get("kind", "tip")
    label = block.get("label", "Remember" if kind == "tip" else "Never")
    if "items" in block:
        inner = "<ul>" + "".join(f"<li>{e(i)}</li>" for i in block["items"]) + "</ul>"
    else:
        inner = f"<div>{e(block['text'])}</div>"
    return (f'<div class="block callout {kind}"><div class="label">{e(label)}</div>'
            f"{inner}</div>")


def b_stats(block):
    items = block["items"]
    cells = "".join(f'<div class="stat"><div class="v">{e(s["value"])}</div>'
                    f'<div class="l">{e(s["label"])}</div></div>' for s in items)
    return (f'<div class="block">{heading(block)}<div class="stats" '
            f'style="grid-template-columns: repeat({len(items)}, 1fr)">{cells}</div></div>')


def b_recipes(block, counter):
    sizes = block.get("sizes")
    out = heading(block) and f'<div class="block" style="margin-bottom:3mm">{heading(block)}</div>'
    for r in block["items"]:
        counter[0] += 1
        r_sizes = r.get("sizes", sizes)
        tag = r.get("tag") or (" · ".join(r_sizes) if r_sizes else "")
        tag_html = f'<span class="tag">{e(tag)}</span>' if tag else ""
        desc = f'<div class="card-desc">{e(r["description"])}</div>' if r.get("description") else ""

        comp = r.get("build", [])
        if r_sizes and any(isinstance(c[1], list) for c in comp):
            th = "<tr><th>Component</th>" + "".join(f'<th class="q">{e(s)}</th>' for s in r_sizes) + "</tr>"
            rows = ""
            for name, qty in comp:
                qs = qty if isinstance(qty, list) else [qty] * len(r_sizes)
                rows += f"<tr><td>{e(name)}</td>" + "".join(f'<td class="q">{e(q)}</td>' for q in qs) + "</tr>"
        else:
            th = '<tr><th>Component</th><th class="q">Amount</th></tr>'
            rows = "".join(f'<tr><td>{e(n)}</td><td class="q">{e(q)}</td></tr>' for n, q in comp)
        steps = "".join(f"<li>{e(s)}</li>" for s in r["steps"])

        foot = ""
        bits = []
        if r.get("finish"):
            bits.append(f'<div><span class="k">Finish</span>{e(r["finish"])}</div>')
        if r.get("allergens"):
            bits.append(f'<div class="allergens"><span class="k">Allergens</span>{e(r["allergens"])}</div>')
        if bits:
            foot = f'<div class="card-foot">{"".join(bits)}</div>'

        out += f"""
<div class="card">
  <div class="card-head"><span class="no">{counter[0]:02d}</span><h4>{e(r['name'])}</h4>{tag_html}</div>
  {desc}
  <div class="card-body">
    <div><div class="lab">Build</div><table>{th}{rows}</table></div>
    <div><div class="lab">Steps</div><ol class="steps">{steps}</ol></div>
  </div>
  {foot}
</div>"""
    return out


def render_block(block, counter) -> str:
    t = block["type"]
    if t == "cols":
        inner = "".join(f"<div>{''.join(render_block(b, counter) for b in col)}</div>"
                        for col in block["columns"])
        return f'<div class="cols wrapper">{inner}</div>'
    if t == "recipes":
        return b_recipes(block, counter)
    return {
        "prose": b_prose, "table": b_table, "steps": b_steps, "list": b_list,
        "checklist": b_checklist, "callout": b_callout, "stats": b_stats,
    }[t](block)


# ---------------------------------------------------------------- document

def build_cover(doc) -> str:
    hero = photo(doc.get("coverPhoto"))
    hero_style = f' style="background-image:url({hero})"' if hero else ""
    index = "".join(
        f'<li><span class="n">{i:02d}</span><span class="t">{e(c["title"])}</span>'
        f'<span class="s">{e(c.get("subtitle", ""))}</span></li>'
        for i, c in enumerate(doc["chapters"], 1))
    return f"""
<section class="cover">
  <div class="hero"{hero_style}>
    <div class="brand">{pin("white")}{wordmark()}</div>
    <div class="title"><div class="eyebrow">{e(doc["eyebrow"])}</div><h1>{e(doc["title"])}</h1></div>
  </div>
  <div class="body">
    <p class="intro">{e(doc["intro"])}</p>
    <div class="index-label">Inside</div>
    <ol class="index">{index}</ol>
    <div class="meta"><span>{e(doc.get("edition", ""))}</span>
      <span class="tagline">Meet us at Pinpoint.</span></div>
  </div>
</section>"""


def build_chapter(ch, i, counter) -> str:
    img = photo(ch.get("photo"))
    img_html = f'<div class="img" style="background-image:url({img})"></div>' if img else ""
    sub = f'<div class="sub">{e(ch["subtitle"])}</div>' if ch.get("subtitle") else ""
    blocks = "".join(render_block(b, counter) for b in ch["blocks"])
    return f"""
<section class="chapter">
  <div class="chapter-head">{img_html}<div class="txt">
    <div class="num">{pin("white")}Chapter {i:02d}</div><h2>{e(ch["title"])}</h2>{sub}</div></div>
  {blocks}
</section>"""


def build_document(doc) -> str:
    counter = [0]
    chapters = "".join(build_chapter(c, i, counter) for i, c in enumerate(doc["chapters"], 1))
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Pinpoint Cafe — {escape(doc["title"])}</title>
<style>{stylesheet()}</style></head>
<body><div class="doc">{build_cover(doc)}{chapters}</div></body></html>"""


# ---------------------------------------------------------------- render

def render_pdf(html_path: Path, pdf_path: Path, label: str) -> None:
    """Print with Playwright (Node) so every page gets the branded footer + page number."""
    subprocess.run(["node", str(ROOT / "build" / "render.js"), str(html_path), str(pdf_path),
                    label, str(BRAND / "pin-black.png")], check=True)


def main(argv):
    html_only = "--html" in argv
    names = [a for a in argv if not a.startswith("--")]
    files = [DATA / f"{n}.json" for n in names] or sorted(DATA.glob("*.json"))
    DIST.mkdir(exist_ok=True)
    for f in files:
        doc = json.loads(f.read_text())
        html_out = DIST / f"{f.stem}.html"
        html_out.write_text(build_document(doc))
        msg = f"wrote {html_out.relative_to(ROOT.parent)}"
        if not html_only:
            pdf_out = DIST / doc["pdfName"]
            render_pdf(html_out, pdf_out, escape(doc["footer"]))
            msg += f" + {pdf_out.relative_to(ROOT.parent)}"
        print(msg)


if __name__ == "__main__":
    main(sys.argv[1:])
