#!/usr/bin/env python3
"""Build a static, navigable HTML site from the rules/ markdown corpus.

Usage:  python3 tools/build_rules_html.py
Output: rules/html/  (index.html + one page per markdown file)

Requires pandoc on PATH.
"""

import html
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES = ROOT / "rules"
OUT = RULES / "html"

# (md path relative to rules/, output path relative to OUT/, group)
PAGES = []


def collect_pages():
    core = sorted(p for p in RULES.glob("[01][0-9]-*.md"))
    qrds = sorted(p for p in RULES.glob("qrd-*.md"))
    refs = sorted(p for p in (RULES / "ref").glob("*.md"))
    supps = sorted(p for p in (RULES / "supplements").glob("*.md"))
    PAGES.append(("INDEX.md", "index.html", "Start Here"))
    for p in core:
        PAGES.append((p.name, p.name.replace(".md", ".html"), "Core Rules"))
    for p in supps:
        PAGES.append(
            (f"supplements/{p.name}", f"supplements/{p.stem}.html", "Supplements")
        )
    for p in refs:
        PAGES.append((f"ref/{p.name}", f"ref/{p.stem}.html", "Quick Reference"))
    for p in qrds:
        PAGES.append((p.name, p.name.replace(".md", ".html"), "Quick Reference"))


ALERT_RE = re.compile(r"^>\s*\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*(.*)", re.I)


def convert_alerts(md: str) -> str:
    """GitHub-style blockquote alerts -> pandoc fenced divs."""
    lines = md.split("\n")
    out, i = [], 0
    while i < len(lines):
        m = ALERT_RE.match(lines[i])
        if not m:
            out.append(lines[i])
            i += 1
            continue
        kind = m.group(1).lower()
        out += ["", f"::: {{.callout .callout-{kind}}}", ""]
        if m.group(2).strip():
            out.append(f"**{m.group(2).strip()}**")
        i += 1
        while i < len(lines) and lines[i].startswith(">"):
            out.append(re.sub(r"^>\s?", "", lines[i]))
            i += 1
        out += [":::", ""]
    return "\n".join(out)


def pandoc(md: str) -> str:
    proc = subprocess.run(
        ["pandoc", "--from", "markdown", "--to", "html5", "--wrap=none"],
        input=md,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        sys.exit(f"pandoc failed: {proc.stderr}")
    return proc.stdout


HEADING_RE = re.compile(r'<h([1-6]) id="([^"]*)"(?: class="unnumbered")?>(.*?)</h\1>', re.S)


def strip_tags(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def slugify(s: str) -> str:
    s = re.sub(r"[^\w\s-]", "", strip_tags(s).lower())
    return re.sub(r"[\s_]+", "-", s).strip("-") or "section"


def linkify_index(body: str, url_for) -> str:
    """Turn file references in the index into links to generated pages."""

    def repl(m):
        target = url_for(m.group(0))
        if target:
            return f'<a href="{target}">{m.group(0)}</a>'
        return m.group(0)

    return re.sub(r"(?:ref/|supplements/)?[A-Za-z0-9][A-Za-z0-9_-]*\.md", repl, body)


def build_toc(headings, skip_first_h1=True):
    items = []
    first_h1_seen = not skip_first_h1
    for level, hid, text in headings:
        if level == 1:
            if not first_h1_seen:
                first_h1_seen = True
                continue
            if level > 3:
                continue
        if level > 3:
            continue
        items.append((level, hid, strip_tags(text)))
    return items


def loose_slug(s: str) -> str:
    return re.sub(r"[^\w]", "", strip_tags(s).lower(), flags=re.UNICODE)


def fix_internal_anchors(body: str, title: str) -> tuple[str, int]:
    """Rewrite in-page anchor links authored with a different slug style
    (e.g. GitHub-style) to pandoc's generated heading ids."""
    ids = re.findall(r'id="([^"]+)"', body)
    lmap = {}
    for i in ids:
        lmap.setdefault(loose_slug(i), i)
    title_loose = loose_slug(title)
    unresolved = []

    def repl(m):
        href = m.group(1)
        if href in ids:
            return m.group(0)
        if title_loose and loose_slug(href) == title_loose:
            return 'href="#"'
        target = lmap.get(loose_slug(href))
        if target:
            return f'href="#{target}"'
        unresolved.append(href)
        return m.group(0)

    body = re.sub(r'href="#([^"]+)"', repl, body)
    return body, len(unresolved)


def main():
    collect_pages()
    url_for = {md: out for md, out, _ in PAGES}
    rendered = {}  # md -> (title, toc, body)
    for md_rel, out_rel, _ in PAGES:
        md = convert_alerts((RULES / md_rel).read_text())
        body = pandoc(md)
        headings = [(int(l), hid, text) for l, hid, text in HEADING_RE.findall(body)]
        title = strip_tags(headings[0][2]) if headings else md_rel
        if md_rel == "INDEX.md":
            body = linkify_index(body, lambda ref: url_for.get(ref))
        rendered[md_rel] = (title, headings, body)
        print(f"rendered {md_rel}")

    # search index: url, title, sections (heading, id, plain text)
    search_pages = []
    for md_rel, out_rel, _ in PAGES:
        title, headings, body = rendered[md_rel]
        sections = []
        pieces = re.split(r'(<h[1-6] id="[^"]*"(?: class="unnumbered")?>.*?</h[1-6]>)', body, flags=re.S)
        cur = {"h": title, "i": "", "x": ""}
        for piece in pieces:
            m = HEADING_RE.match(piece)
            if m and piece.startswith("<h"):
                if cur["x"].strip() or cur["i"]:
                    sections.append(cur)
                cur = {"h": strip_tags(m.group(3)), "i": m.group(2), "x": ""}
            else:
                cur["x"] += strip_tags(piece) + "\n"
        sections.append(cur)
        search_pages.append({"u": out_rel, "t": title, "s": sections})

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "search-index.js").write_text(
        "window.SEARCH_INDEX = " + json.dumps({"pages": search_pages}, ensure_ascii=False) + ";\n"
    )
    print(f"search index: {(OUT / 'search-index.js').stat().st_size // 1024} KiB")

    groups = {}
    for md_rel, out_rel, group in PAGES:
        title, _, _ = rendered[md_rel]
        label = re.sub(r"^Chapter \d+[:-]?\s*", "", title)
        groups.setdefault(group, []).append((md_rel, out_rel, title, label))

    flat = [p for entries in groups.values() for p in entries]

    for md_rel, out_rel, _ in PAGES:
        title, headings, body = rendered[md_rel]
        depth = out_rel.count("/")
        prefix = "../" * depth
        # wrap the pre-heading attribution block
        first_h = body.find("<h1")
        if first_h > 0:
            body = f'<div class="attribution">{body[:first_h]}</div>{body[first_h:]}'
        # remove leading h1 title (shown as page header)
        if first_h >= 0:
            m = HEADING_RE.search(body[first_h:])
            if m:
                end = first_h + m.end()
                body = body[:first_h] + body[end:]

        body, n_unresolved = fix_internal_anchors(body, title)
        if n_unresolved:
            print(f"  note: {n_unresolved} unresolved anchors in {md_rel}: {n_unresolved}")

        toc = build_toc(headings)

        nav_html = ['<nav class="toc"><h2>On this page</h2><ul>']
        for level, hid, text in toc:
            nav_html.append(
                f'<li class="lvl{level}"><a href="#{hid}">{html.escape(text)}</a></li>'
            )
        nav_html.append("</ul></nav>")

        sidebar = ['<div class="sidebar-inner"><h1 class="brand">Ars Magica 5e<br><span>Rules &amp; Supplements</span></h1>',
                   '<input id="search" type="search" placeholder="Search rules..." autocomplete="off">',
                   '<div id="search-results"></div>', '<nav class="site-nav">']
        for group, entries in groups.items():
            sidebar.append(f'<h2 class="nav-group">{group}</h2><ul>')
            for e_md, e_out, e_title, e_label in entries:
                cls = ' class="current"' if e_md == md_rel else ""
                sidebar.append(f'<li><a href="{prefix}{e_out}"{cls}>{html.escape(e_label)}</a></li>')
            sidebar.append("</ul>")
        sidebar.append("</nav></div>")

        idx = next(i for i, p in enumerate(flat) if p[0] == md_rel)
        prev_p = flat[idx - 1] if idx > 0 else None
        next_p = flat[idx + 1] if idx + 1 < len(flat) else None
        pager = ['<nav class="pager">']
        if prev_p:
            pager.append(f'<a class="prev" href="{prefix}{prev_p[1]}">&larr; {html.escape(prev_p[3])}</a>')
        else:
            pager.append("<span></span>")
        if next_p:
            pager.append(f'<a class="next" href="{prefix}{next_p[1]}">{html.escape(next_p[3])} &rarr;</a>')
        pager.append("</nav>")

        page = TEMPLATE.substitute(
            title=html.escape(title),
            prefix=prefix,
            sidebar="".join(sidebar),
            toc="".join(nav_html) if toc else "",
            body=body,
            pager="".join(pager),
        )
        (OUT / out_rel).parent.mkdir(parents=True, exist_ok=True)
        (OUT / out_rel).write_text(page)

    print(f"wrote {len(PAGES)} pages to {OUT}")


TEMPLATE = None  # filled below


def _init_template():
    global TEMPLATE
    css = (Path(__file__).parent / "rules-html.css").read_text()
    js = (Path(__file__).parent / "rules-html.js").read_text()
    TEMPLATE = TemplateWrap(css, js)


class TemplateWrap:
    def __init__(self, css, js):
        self.css = css
        self.js = js

    def substitute(self, **kw):
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{kw['title']} — Ars Magica 5e Rules</title>
<style>
{self.css}
</style>
</head>
<body data-prefix="{kw['prefix']}">
<aside class="sidebar">
{kw['sidebar']}
</aside>
<main>
<article class="page">
<h1 class="page-title">{kw['title']}</h1>
{kw['toc']}
<div class="content">
{kw['body']}
</div>
{kw['pager']}
<p class="license">Ars Magica 5th Edition text, (c) Atlas Games, used under
<a href="https://atlas-games.com/arsmagica/openars">CC BY-SA 4.0</a>.
Static rendering generated from the markdown sources in <code>rules/</code>.</p>
</article>
</main>
<script src="{kw['prefix']}search-index.js"></script>
<script>
{self.js}
</script>
</body>
</html>
"""


if __name__ == "__main__":
    _init_template()
    main()
