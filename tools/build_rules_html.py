#!/usr/bin/env python3
"""Build a static, navigable HTML site from the rules/ markdown corpus.

Usage:  python3 tools/build_rules_html.py
Output: rules/html/  (index.html is the landing page from
        tools/site-index.html; the corpus pages live under
        rules/html/rules/; open rules/html/index.html in a browser,
        no server needed)

Requires markdown-it-py (`pip install markdown-it-py`); no pandoc.

Heading ids follow GitHub's rule (the corpus's links are written for
it): lowercase, punctuation dropped, spaces to hyphens, repeats
suffixed -1, -2; a pandoc-style {#id} on a heading wins. Links between
.md files become links between .html pages; a fragment that names no
id exactly is matched loosely (punctuation ignored) before it is
reported. Search loads its index on first use of the search box.
"""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

try:
    from markdown_it import MarkdownIt
except ImportError:  # pragma: no cover
    sys.exit("build_rules_html: needs markdown-it-py (pip install markdown-it-py)")

ROOT = Path(__file__).resolve().parent.parent
RULES = ROOT / "rules"
OUT = RULES / "html"

ALERT_RE = re.compile(r"^(>\s*)\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*(.*)$", re.I)
ATTR_ID_RE = re.compile(r"\s*\{#([^}\s]+)[^}]*\}\s*$")
LINK_RE = re.compile(r'href="([^"#:]*\.md)?(#[^"]*)?"')
ID_RE = re.compile(r'\bid="([^"]+)"')
HEADING_HTML_RE = re.compile(r'<h([1-6]) id="([^"]*)">(.*?)</h\1>', re.S)


def collect_pages() -> list[tuple[str, str]]:
    """(md path relative to rules/, nav group), in nav order."""
    pages = [("INDEX.md", "Start Here"), ("README.md", "Start Here"),
             ("SOURCES.md", "Start Here")]
    pages += [(p.name, "Core Rules (Definitive Edition)")
              for p in sorted(RULES.glob("[0-9][0-9]-*.md"))]
    pages += [("ref/" + p.name, "Quick Reference")
              for p in sorted((RULES / "ref").glob("*.md"))]
    supps = sorted((RULES / "supplements").glob("*.md"))
    older = lambda name: bool(re.search(r"-(3e|4e)\.md$", name)) \
        or "pre-definitive" in name
    pages += [("supplements/" + p.name, "Supplements") for p in supps
              if not older(p.name)]
    pages += [("supplements/" + p.name, "Earlier Editions") for p in supps
              if older(p.name)]
    pages += [("third-party/" + p.name, "Third Party")
              for p in sorted((RULES / "third-party").glob("*.md"))]
    return [(md, g) for md, g in pages if (RULES / md).exists()]


SUB = "rules/"  # corpus pages live under this subfolder

LANDING_TITLE = "Arsaga — a solo Ars Magica saga kit"
# LANDING_BODY is loaded from site-index.html next to this script;
# it is raw HTML for the site root, with final hrefs (no fix_links pass).


def out_path(md_rel: str) -> str:
    if md_rel == "INDEX.md":
        return SUB + "index.html"
    return SUB + md_rel[:-3] + ".html"


# ---------------------------------------------------------------------------
# Markdown
# ---------------------------------------------------------------------------

def github_anchor(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[*_`]", "", text).strip().lower()
    text = re.sub(r"[^\w\- ]", "", text, flags=re.UNICODE)
    return text.replace(" ", "-")


def heading_ids(md: MarkdownIt) -> None:
    def rule(state):
        seen: dict[str, int] = {}
        tokens = state.tokens
        for i, tok in enumerate(tokens):
            if tok.type != "heading_open":
                continue
            inline = tokens[i + 1]
            content = inline.content
            m = ATTR_ID_RE.search(content)
            if m:
                hid = m.group(1)
                if inline.children:
                    last = inline.children[-1]
                    if last.type == "text":
                        last.content = ATTR_ID_RE.sub("", last.content)
            else:
                base = github_anchor(content) or "section"
                n = seen.get(base, 0)
                seen[base] = n + 1
                hid = base if n == 0 else "%s-%d" % (base, n)
            tok.attrSet("id", hid)
    md.core.ruler.push("heading_ids", rule)


def make_md() -> MarkdownIt:
    md = MarkdownIt("commonmark", {"html": True, "typographer": False})
    md.enable(["table", "strikethrough"])
    heading_ids(md)
    return md


def convert_alerts(text: str) -> str:
    """GitHub alerts (> [!NOTE]) -> a labeled blockquote line."""
    out = []
    for line in text.split("\n"):
        m = ALERT_RE.match(line)
        if m:
            kind = m.group(2).lower()
            label = m.group(3).strip() or kind.capitalize()
            line = '%s<strong class="callout-label callout-%s">%s</strong>' % (
                m.group(1), kind, html.escape(label))
        out.append(line)
    return "\n".join(out)


def strip_tags(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def loose(s: str) -> str:
    return re.sub(r"[^\w]", "", s.lower(), flags=re.UNICODE)


def rel_href(from_md: str, to_html: str) -> str:
    return "../" * out_path(from_md).count("/") + to_html


def linkify_index(body: str, known: set[str], prefix: str) -> str:
    """Turn bare file references in INDEX.md into links."""
    def repl(m):
        ref = m.group(0)
        if ref in known:
            return '<a href="%s%s">%s</a>' % (prefix, out_path(ref), ref)
        return ref
    parts = re.split(r"(<a [^>]*>.*?</a>|<[^>]+>)", body)
    for i, part in enumerate(parts):
        if not part.startswith("<"):
            parts[i] = re.sub(
                r"(?:ref/|supplements/|third-party/)?[A-Za-z0-9][A-Za-z0-9_-]*\.md",
                repl, part)
    return "".join(parts)


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------

def main() -> int:
    pages = collect_pages()
    md = make_md()
    rendered = {}
    for md_rel, _ in pages:
        text = convert_alerts((RULES / md_rel).read_text(encoding="utf-8"))
        rendered[md_rel] = md.render(text)
    ids = {m: set(ID_RE.findall(b)) for m, b in rendered.items()}
    loose_ids = {m: {loose(i): i for i in s} for m, s in ids.items()}
    known = {m for m, _ in pages}
    unresolved: dict[str, list[str]] = {}

    def fix_links(md_rel: str, body: str) -> str:
        here = Path(md_rel).parent

        def repl(m):
            target, frag = m.group(1), m.group(2) or ""
            if target:
                parts = []
                for piece in (here / target).as_posix().split("/"):
                    if piece == "..":
                        if parts:
                            parts.pop()
                    elif piece not in ("", "."):
                        parts.append(piece)
                tgt = "/".join(parts)
                if tgt not in known:
                    unresolved.setdefault(md_rel, []).append(target + frag)
                    return m.group(0)
            else:
                tgt = md_rel
            if frag:
                frag = "#" + unquote(frag[1:])
            if frag and frag[1:] not in ids[tgt]:
                hit = loose_ids[tgt].get(loose(frag[1:]))
                if hit:
                    frag = "#" + hit
                else:
                    unresolved.setdefault(md_rel, []).append(
                        (target or "") + frag)
            href = rel_href(md_rel, out_path(tgt)) if target else ""
            return 'href="%s%s"' % (href, html.escape(frag, quote=True))

        return LINK_RE.sub(repl, body)

    groups: dict[str, list] = {}
    titles = {}
    for md_rel, group in pages:
        heads = HEADING_HTML_RE.findall(rendered[md_rel])
        named = [h for h in heads if strip_tags(h[2]) != "Appendices"]
        titles[md_rel] = strip_tags(named[0][2]) if named else md_rel
        groups.setdefault(group, []).append(md_rel)
    flat = [m for g in groups.values() for m in g]

    search = []
    OUT.mkdir(parents=True, exist_ok=True)

    def emit(md_rel, group, title, body, pager, out=None, new_tab=False):
        out = out or out_path(md_rel)
        newtab = ' target="_blank" rel="noopener"' if new_tab else ""
        heads = HEADING_HTML_RE.findall(body)
        first = HEADING_HTML_RE.search(body)
        if first and strip_tags(first.group(3)) == title:
            # the title shows as the page header; keep its anchor
            body = body[:first.start()] + '<a id="%s"></a>' % first.group(2) \
                + body[first.end():]
        first_h = body.find("<h")
        if first_h > 0 and group != "Start Here":
            body = '<div class="attribution">%s</div>%s' % (
                body[:first_h], body[first_h:])
        prefix = "../" * out.count("/")

        toc = ['<nav class="toc"><h2>On this page</h2><ul>']
        n_toc = 0
        for level, hid, text in heads[1:]:
            if int(level) <= 3:
                toc.append('<li class="lvl%s"><a href="#%s">%s</a></li>'
                           % (level, hid, html.escape(strip_tags(text))))
                n_toc += 1
        toc.append("</ul></nav>")

        sections = []
        pieces = re.split(r'(<h[1-6] id="[^"]*">.*?</h[1-6]>)', body, flags=re.S)
        cur = {"h": title, "i": "", "x": ""}
        for piece in pieces:
            m = HEADING_HTML_RE.match(piece)
            if m:
                if cur["x"].strip() or cur["i"]:
                    sections.append(cur)
                cur = {"h": strip_tags(m.group(3)), "i": m.group(2), "x": ""}
            elif len(cur["x"]) < 400:
                cur["x"] += " " + re.sub(r"\s+", " ", strip_tags(piece))
        sections.append(cur)
        for s in sections:
            s["x"] = s["x"].strip()[:240]
        if md_rel is not None:  # the landing page stays out of the index:
            search.append({"u": out, "t": title, "s": sections})
            # rules pages must never link back to the site root

        sidebar = []
        if md_rel is None:
            pass  # the site root: no rules sidebar, no search box
        else:
            sidebar += ['<div class="sidebar-inner"><h1 class="brand">Ars'
                        ' Magica<br><span>Rules &amp; Supplements</span>'
                        '</h1>',
                        '<input id="search" type="search" placeholder='
                        '"Search headings…" autocomplete="off">',
                        '<div id="search-results"></div>'
                        '<nav class="site-nav">']
            for g, entries in groups.items():
                sidebar.append(
                    '<details class="nav-block"%s><summary class="nav-group">'
                    '%s</summary><ul>' % (
                        " open" if g in (group, "Start Here") else "",
                        html.escape(g)))
                for e in entries:
                    cls = ' class="current"' if e == md_rel else ""
                    label = re.sub(r"^Chapter \d+[:.]?\s*", "", titles[e])
                    sidebar.append('<li><a href="%s%s"%s%s>%s</a></li>' % (
                        prefix, out_path(e), cls, newtab, html.escape(label)))
                sidebar.append("</ul></details>")
            sidebar.append("</nav></div>")

        page = TEMPLATE.format(
            title=html.escape(title), prefix=prefix,
            newtab=' data-newtab="1"' if new_tab else "",
            bodyclass=' class="landing"' if md_rel is None else "",
            sidebar="".join(sidebar),
            toc="".join(toc) if n_toc > 1 else "",
            license="" if md_rel is None else LICENSE_HTML,
            body=body, pager=pager, css=CSS, js=JS)
        target = OUT / out
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page, encoding="utf-8")

    for md_rel, group in pages:
        body = fix_links(md_rel, rendered[md_rel])
        if md_rel == "INDEX.md":
            body = linkify_index(body, known,
                                 "../" * out_path(md_rel).count("/"))
        idx = flat.index(md_rel)
        pager = ['<nav class="pager">']
        if idx > 0:
            p = flat[idx - 1]
            pager.append('<a class="prev" href="%s%s">&larr; %s</a>' % (
                "../" * out_path(md_rel).count("/"), out_path(p),
                html.escape(titles[p])))
        else:
            pager.append("<span></span>")
        if idx + 1 < len(flat):
            p = flat[idx + 1]
            pager.append('<a class="next" href="%s%s">%s &rarr;</a>' % (
                "../" * out_path(md_rel).count("/"), out_path(p),
                html.escape(titles[p])))
        pager.append("</nav>")
        emit(md_rel, group, titles[md_rel], body, "".join(pager))

    # Landing page: the pack's front page at the site root. Its links into
    # the rules open in a new tab; the rules site never links back.
    pager = ('<nav class="pager"><span></span><a class="next" href="%s"'
             ' target="_blank" rel="noopener">Browse the rules &rarr;</a>'
             '</nav>' % out_path("INDEX.md"))
    emit(None, "Start Here", LANDING_TITLE, LANDING_BODY, pager,
         out="index.html", new_tab=True)

    (OUT / "search-index.js").write_text(
        "window.SEARCH_INDEX = " + json.dumps(
            {"pages": search}, ensure_ascii=False) + ";\n", encoding="utf-8")
    print("wrote %d pages to %s (search index %d KiB)" % (
        len(pages) + 1, OUT, (OUT / "search-index.js").stat().st_size // 1024))
    total = sum(len(v) for v in unresolved.values())
    print("unresolved links: %d" % total)
    for md_rel, items in sorted(unresolved.items(), key=lambda kv: -len(kv[1])):
        print("  %4d %s  e.g. %s" % (len(items), md_rel, ", ".join(items[:3])))
    return 0


CSS = (Path(__file__).parent / "rules-html.css").read_text(encoding="utf-8")
JS = (Path(__file__).parent / "rules-html.js").read_text(encoding="utf-8")
LANDING_BODY = (Path(__file__).parent / "site-index.html").read_text(
    encoding="utf-8")

LICENSE_HTML = (
    '<p class="license">Ars Magica text, (c) Trident, Inc. d/b/a Atlas'
    ' Games,\nused under <a href="https://atlas-games.com/arsmagica/'
    'openars">CC BY-SA 4.0</a>;\nMarkdown by the contributors credited'
    ' in each file. Static rendering of\nthe sources in <code>rules/'
    '</code>.</p>')

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — Ars Magica Rules</title>
<style>
{css}
</style>
</head>
<body{bodyclass} data-prefix="{prefix}"{newtab}>
<aside class="sidebar">
{sidebar}
</aside>
<main>
<article class="page">
<h1 class="page-title">{title}</h1>
{toc}
<div class="content">
{body}
</div>
{pager}
{license}
</article>
</main>
<script>
{js}
</script>
</body>
</html>
"""


if __name__ == "__main__":
    sys.exit(main())
