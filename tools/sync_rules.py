#!/usr/bin/env python3
"""Install or check the rules corpus against its upstream source.

Upstream: the open-license Markdown corpus at
https://github.com/OriginalMadman/Ars-Magica-Open-License
(the Definitive Edition core, split by chapter, and every reviewed
sourcebook; CC BY-SA 4.0, (c) Trident, Inc. d/b/a Atlas Games).

    python3 tools/sync_rules.py check
        Compare rules/SOURCES.md against upstream `main` through the
        GitHub tree API: lists files whose upstream blob changed, new
        upstream files, and files gone upstream. Reads only. Exits 0
        when up to date, 1 when anything differs or upstream cannot
        be read.

    python3 tools/sync_rules.py install --commit <sha> [--src DIR]
        Install every mapped file at that commit into rules/: the
        upstream text verbatim under a two-line attribution and
        provenance header, internal links rewritten to this
        directory's file names. Writes rules/SOURCES.md, and deletes
        any file the previous SOURCES.md listed that the new commit no
        longer maps (renamed or removed upstream). With --src,
        use an already-extracted tarball of that commit instead of
        downloading it. Never touches rules/ref/, INDEX.md, or
        README.md -- regenerate the cards with
        tools/build_ref_cards.py and review INDEX.md by hand.

The blob hash recorded per file is git's own content hash, the
same value the tree API reports, so `check` needs no download.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

REPO = "OriginalMadman/Ars-Magica-Open-License"
ROOT = Path(__file__).resolve().parent.parent
RULES = ROOT / "rules"
MANIFEST = RULES / "SOURCES.md"

DE = "reviewed/Ars Magica - Definitive Edition - Split Chapters/"
DE_SINGLE = "reviewed/Ars Magica - Definitive Edition (Core Rules).md"

# Upstream path -> path under rules/, in install order. Core chapters
# keep the kit's historical file names (AGENTS.md and the sagas cite
# them); appendices continue the numbering.
CORE = [
    ("00. Front Matter", "00-credits-legal.md"),
    ("01. Introduction", "01-introduction.md"),
    ("02. The Order of Hermes", "02-order-of-hermes.md"),
    ("03. Characters", "03-characters.md"),
    ("04. Virtues and Flaws", "04-virtues-and-flaws.md"),
    ("05. Abilities", "05-abilities.md"),
    ("06. Covenants", "06-covenants.md"),
    ("07. Hermetic Magic", "07-hermetic-magic.md"),
    ("08. Laboratory", "08-laboratory.md"),
    ("09. Spells", "09-spells.md"),
    ("10. Long-Term Events", "10-long-term-events.md"),
    ("11. Obstacles", "11-obstacles.md"),
    ("12. Realms", "12-realms.md"),
    ("13. Bestiary", "13-bestiary.md"),
    ("14. Mythic Europe", "14-mythic-europe.md"),
    ("15. Stories", "15-stories.md"),
    ("16. Sagas", "16-sagas.md"),
    ("Appendix A. Editor's Note", "17-editors-note.md"),
    ("Appendix B. Ars Magica Open License", "18-open-license.md"),
    ("Appendix C. Fourth Edition Conversion", "19-fourth-edition-conversion.md"),
    ("Appendix D. Reference Guide", "20-reference-guide.md"),
    ("Appendix E. Spells Index", "21-spells-index.md"),
    ("Appendix F. Bestiary Index", "22-bestiary-index.md"),
    ("Appendix G. Traditional Index", "23-traditional-index.md"),
]

# Sourcebooks installed before the switch keep their names.
KEPT_NAMES = {
    "Against the Dark - The Transylvanian Tribunal": "against-the-dark-the-transylvanian-tribunal",
    "Magic - Ancient Magic": "magic-ancient-magic",
    "Magic - Apprentices": "magic-apprentices",
    "Art & Academe": "art-and-academe",
    "City & Guild": "city-and-guild",
    "Covenants": "covenants",
    "Dies Irae - A Book of Wrathful Days": "dies-irae-a-book-of-wrathful-days",
    "Guardians of the Forests - The Rhine Tribunal": "guardians-of-the-forests-the-rhine-tribunal",
    "Social - Grogs": "grogs",
    "Magic - Hedge Magic (Revised)": "hedge-magic",
    "Hooks": "hooks",
    "Houses of Hermes - Mystery Cults": "houses-of-hermes-mystery-cults",
    "Houses of Hermes - Societates": "houses-of-hermes-societates",
    "Houses of Hermes - True Lineages": "houses-of-hermes-true-lineages",
    "Lands of the Nile - Egypt, Ethiopia & Nubia": "lands-of-the-nile-egypt-ethiopia-and-nubia",
    "Legends of Hermes": "legends-of-hermes",
    "Lords of Men": "lords-of-men",
    "Mythic Locations": "mythic-locations",
    "Realms of Power - Faerie": "realms-of-power-faerie",
    "Realms of Power - Magic": "realms-of-power-magic",
    "Realms of Power - The Divine (Revised)": "realms-of-power-the-divine",
    "Realms of Power - The Infernal": "realms-of-power-the-infernal",
    "The Church": "the-church",
    "The Contested Isle - The Hibernian Tribunal": "the-contested-isle-the-hibernian-tribunal",
    "The Lion and the Lily - The Normandy Tribunal": "the-lion-and-the-lily-the-normandy-tribunal",
    "The Mysteries (Revised)": "the-mysteries",
    "The Sundered Eagle - The Theban Tribunal": "the-sundered-eagle-the-theban-tribunal",
    "Transforming Mythic Europe": "transforming-mythic-europe",
    "Ultima Thule - Mythic Scandinavia": "ultima-thule-mythic-scandinavia",
    "The Dragon and the Bear - The Novgorod Tribunal": "the-dragon-and-the-bear-the-novgorod-tribunal",
    # Newly installed, named by hand where the slug rule reads badly.
    "Core Rules": "core-rules-5e-pre-definitive",
    "Adventure - Broken Covenant of Calebais": "the-broken-covenant-of-calebais",
    "Through the Aegis - Developed Covenants": "through-the-aegis-developed-covenants",
}

THIRD_PARTY = {
    "Ars Magica 5e - Forgotten Magic of Hermes.md": "forgotten-magic-of-hermes.md",
    "Ars Magica Chronology - by OriginalMadman.md": "ars-magica-chronology.md",
    "Ars Magica Solitaria - Solo Roleplaying Rules by OriginalMadman.md": "ars-magica-solitaria.md",
    "Finis Terrae - The Tribunal of Iberia (EN).md": "finis-terrae-the-tribunal-of-iberia.md",
    "Praecepta Hermetica - Ars Magica Primer v3.21 - English version.md": "praecepta-hermetica-primer.md",
}

# Deliberately not installed (recorded in SOURCES.md).
SKIPPED = {
    DE_SINGLE: "the same text as the split chapters; links to it are"
               " rewritten to the chapter holding the anchor",
    "3rd-party/Finis Terrae - El Tribunal de Iberia (ES).md":
        "the Spanish original of the English Finis Terrae installed",
}

BOOK_RE = re.compile(r"^reviewed/Ars Magica (3e|4e|5e) - (.+)\.md$")


def slug(text: str) -> str:
    text = text.lower().replace("&", "and")
    text = re.sub(r"\(revised\)", "", text)
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")


def dest_for(path: str) -> tuple[str, str] | None:
    """Upstream path -> (rules/-relative destination, kind)."""
    if path.startswith(DE):
        name = path[len(DE):-3].replace("Ars Magica DE - ", "", 1)
        for key, dest in CORE:
            if key == name:
                return dest, "core"
        return None
    if path.startswith("3rd-party/"):
        name = path[len("3rd-party/"):]
        if name in THIRD_PARTY:
            return "third-party/" + THIRD_PARTY[name], "third-party"
        return None
    m = BOOK_RE.match(path)
    if not m:
        return None
    edition, title = m.groups()
    base = KEPT_NAMES.get(title)
    if base is None:
        base = slug(re.sub(r"^(Magic|Social) - ", "", title))
    if edition != "5e":
        base += "-" + edition
    return "supplements/%s.md" % base, "edition-%s" % edition


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


# ---------------------------------------------------------------------------
# Anchors and links
# ---------------------------------------------------------------------------

HEADING_RE = re.compile(r"^(?:>\s*)*(#{1,6})\s+(.*?)\s*#*\s*$")
ATTR_ID_RE = re.compile(r"\s*\{#([^}\s]+)[^}]*\}\s*$")
ID_RE = re.compile(r'<a id="([^"]+)"')


def github_anchor(heading: str) -> str:
    """GitHub's heading slug: lowercase, punctuation dropped, spaces to -."""
    text = re.sub(r"<[^>]+>", "", heading)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)   # links -> text
    text = re.sub(r"[*_`]", "", text)
    text = text.strip().lower()
    text = re.sub(r"[^\w\- ]", "", text, flags=re.UNICODE)
    return text.replace(" ", "-")


def headings_of(text: str) -> list[tuple[str, str]]:
    """(anchor, heading text) in document order, GitHub's dedupe rule
    (-1, -2 for repeats); a pandoc-style {#id} wins where present.
    Headings inside blockquotes count, as on GitHub."""
    seen: dict[str, int] = {}
    out = []
    in_fence = False
    for line in text.split("\n"):
        if line.lstrip("> ").startswith("```"):
            in_fence = not in_fence
            continue
        m = None if in_fence else HEADING_RE.match(line)
        if not m:
            continue
        title = m.group(2)
        attr = ATTR_ID_RE.search(title)
        if attr:
            out.append((attr.group(1), title[:attr.start()]))
            continue
        base = github_anchor(title)
        n = seen.get(base, 0)
        seen[base] = n + 1
        out.append((base if n == 0 else "%s-%d" % (base, n), title))
    return out


def anchors_of(text: str) -> set[str]:
    return set(ID_RE.findall(text)) | {a for a, _ in headings_of(text)}


def single_to_split(single: str, chapters: list[tuple[str, str]]) -> dict:
    """Map the single-file core's anchors to (chapter, local anchor).

    The single file and the split chapters carry the same headings in
    the same order, so the two heading sequences are aligned by text;
    page anchors are unique and map by search."""
    out = {}
    split = []
    for dest, text in chapters:
        split.extend((dest, a, t.strip()) for a, t in headings_of(text))
        for a in ID_RE.findall(text):
            out.setdefault(a, (dest, a))
    j = 0
    for a, t in headings_of(single):
        k = j
        while k < len(split) and split[k][2] != t.strip():
            k += 1
        if k < len(split):
            out.setdefault(a, (split[k][0], split[k][1]))
            j = k + 1
    return out


LINK_RE = re.compile(r"\]\(<([^>]+?\.md)(#[^>]*)?>\)")


def rewrite_links(text: str, here: str, names: dict[str, str],
                  core_anchor: dict[str, str]) -> tuple[str, list[str]]:
    """Rewrite `](<Upstream Name.md#a>)` to this tree's relative paths."""
    here_dir = Path(here).parent
    missing = []

    def rel(dest: str) -> str:
        return Path(_relpath(dest, here_dir)).as_posix()

    def repl(m):
        target, frag = m.group(1), m.group(2) or ""
        name = Path(target).name
        if name == Path(DE_SINGLE).name:
            dest, local = core_anchor.get(frag[1:], ("00-credits-legal.md",
                                                     frag[1:]))
            frag = "#" + local if frag else ""
        else:
            dest = names.get(name)
        if dest is None:
            missing.append(target)
            return m.group(0)
        if dest == here and frag:
            return "](%s)" % frag
        return "](%s%s)" % (rel(dest), frag)

    return LINK_RE.sub(repl, text), missing


def _relpath(dest: str, here_dir: Path) -> str:
    import os
    return os.path.relpath(dest, here_dir.as_posix() or ".")


# ---------------------------------------------------------------------------
# Headers
# ---------------------------------------------------------------------------

COMPLETION_RE = re.compile(r"\[Completion [Ss]tate:\s*(.+?)\]")


def header(kind: str, upstream: str, commit: str) -> str:
    src = "Source: %s @ %s, `%s`; internal links rewritten to this" \
          " directory's file names (rules/SOURCES.md)." % (
              REPO, commit[:10], upstream)
    if kind == "third-party":
        lic = ("Third-party fan work based on Ars Magica material,"
               " (c) Trident, Inc. d/b/a Atlas Games, used under CC BY-SA"
               " 4.0; authors as credited below. Not official text and"
               " never a rules authority.")
    else:
        lic = ("Ars Magica text, (c) Trident, Inc. d/b/a Atlas Games,"
               " used under CC BY-SA 4.0"
               " (https://atlas-games.com/arsmagica/openars).")
    return lic + "\n" + src + "\n\n"


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

def fetch_tarball(commit: str, into: Path) -> Path:
    url = "https://codeload.github.com/%s/tar.gz/%s" % (REPO, commit)
    with urllib.request.urlopen(url) as resp:
        data = resp.read()
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        members = [m for m in tar.getmembers()
                   if m.isfile() and m.name.endswith(".md")]
        for m in members:
            parts = m.name.split("/", 1)
            if len(parts) < 2 or ".." in parts[1]:
                continue
            target = into / parts[1]
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(tar.extractfile(m).read())
    return into


def cmd_install(args) -> int:
    commit = args.commit
    if args.src:
        src = Path(args.src)
    else:
        src = fetch_tarball(commit, Path(tempfile.mkdtemp()))
    files = sorted(p.relative_to(src).as_posix() for p in src.rglob("*.md"))
    plan = []
    for path in files:
        d = dest_for(path)
        if d:
            plan.append((path, d[0], d[1]))
    names = {Path(up).name: dest for up, dest, _ in plan}
    core_anchor = single_to_split(
        (src / DE_SINGLE).read_text(encoding="utf-8"),
        [(dest, (src / up).read_text(encoding="utf-8"))
         for up, dest, kind in plan if kind == "core"])

    out_root = Path(args.out) if args.out else RULES
    previous = set(recorded_files(out_root / "SOURCES.md"))
    rows, missing_all = [], {}
    for up, dest, kind in plan:
        raw = (src / up).read_bytes()
        text = raw.decode("utf-8")
        body, missing = rewrite_links(text, dest, names, core_anchor)
        if missing:
            missing_all[dest] = sorted(set(missing))
        target = out_root / dest
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(header(kind, up, commit) + body, encoding="utf-8")
        state = COMPLETION_RE.search(text[:6000])
        rows.append((dest, up, git_blob_sha(raw), kind,
                     state.group(1).strip() if state else ""))
        print("installed %s" % dest)
    write_manifest(out_root / "SOURCES.md", commit, rows)
    for dest in sorted(previous - {r[0] for r in rows}):
        stale = out_root / dest
        if stale.is_file():
            stale.unlink()
            print("removed %s (no longer upstream at this commit)" % dest)
    unmapped = [f for f in files if dest_for(f) is None
                and (f.startswith("reviewed/") or f.startswith("3rd-party/"))
                and f not in SKIPPED]
    for f in unmapped:
        print("warning: upstream file not mapped: %s" % f, file=sys.stderr)
    for dest, targets in missing_all.items():
        print("warning: %s links to uninstalled %s" % (dest, targets),
              file=sys.stderr)
    return 1 if unmapped else 0


def write_manifest(path: Path, commit: str, rows) -> None:
    lines = [
        "# Rules sources",
        "",
        "Provenance of every file under `rules/` taken from upstream,",
        "written by `tools/sync_rules.py install`; `python3",
        "tools/sync_rules.py check` compares the blob hashes below against",
        "upstream `main` without downloading anything.",
        "",
        "- Upstream: https://github.com/%s" % REPO,
        "- Commit: `%s`" % commit,
        "- License: CC BY-SA 4.0 (Ars Magica, (c) Trident, Inc. d/b/a",
        "  Atlas Games); third-party files carry their own credits.",
        "- Local changes: a two-line attribution and provenance header on",
        "  each file, and internal links rewritten to this directory's",
        "  file names. The text is otherwise verbatim.",
        "",
        "Not installed:",
        "",
    ]
    for up, why in SKIPPED.items():
        lines.append("- `%s` — %s." % (up, why))
    lines += [
        "",
        "Not from upstream (kept by hand): `INDEX.md`, `README.md`,",
        "and `ref/` (cards excerpted from the chapters by",
        "`tools/build_ref_cards.py`).",
        "",
        "| File | Upstream path | Blob | Kind | Upstream completion state |",
        "| --- | --- | --- | --- | --- |",
    ]
    for dest, up, blob, kind, state in rows:
        lines.append("| `%s` | `%s` | `%s` | %s | %s |" % (
            dest, up, blob[:12], kind, state.replace("|", "/")))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


ROW_RE = re.compile(r"^\| `([^`]+)` \| `([^`]+)` \| `([0-9a-f]+)` \|")


def recorded_files(manifest: Path) -> list[str]:
    """The rules/-relative files a SOURCES.md lists (none if absent)."""
    if not manifest.exists():
        return []
    return [m.group(1) for m in map(ROW_RE.match,
                                     manifest.read_text(encoding="utf-8")
                                     .split("\n")) if m]


def cmd_check(args) -> int:
    text = MANIFEST.read_text(encoding="utf-8")
    pinned = re.search(r"- Commit: `([0-9a-f]+)`", text).group(1)
    recorded = {}
    for line in text.split("\n"):
        m = ROW_RE.match(line)
        if m:
            recorded[m.group(2)] = (m.group(1), m.group(3))
    api = "https://api.github.com/repos/%s" % REPO
    try:
        with urllib.request.urlopen(api + "/commits/main") as resp:
            head = json.load(resp)["sha"]
        with urllib.request.urlopen(
                api + "/git/trees/%s?recursive=1" % head) as resp:
            tree = json.load(resp)
    except (OSError, ValueError, KeyError) as exc:
        print("check failed: could not read upstream (%s)" % exc,
              file=sys.stderr)
        return 1
    if tree.get("truncated"):
        print("check failed: upstream tree listing truncated by the API",
              file=sys.stderr)
        return 1
    upstream = {e["path"]: e["sha"] for e in tree["tree"]
                if e["type"] == "blob" and e["path"].endswith(".md")}
    print("installed at %s; upstream main is %s" % (pinned[:10], head[:10]))
    changed = [(p, recorded[p][0]) for p in recorded
               if p in upstream and not upstream[p].startswith(recorded[p][1])]
    gone = [(p, recorded[p][0]) for p in recorded if p not in upstream]
    new = [p for p in upstream if p not in recorded and dest_for(p)]
    unmapped = [p for p in upstream if p not in recorded and not dest_for(p)
                and (p.startswith("reviewed/") or p.startswith("3rd-party/"))
                and p not in SKIPPED]
    for label, items in (("changed upstream", changed),
                         ("gone upstream", gone)):
        for p, dest in items:
            print("%s: %s (%s)" % (label, dest, p))
    for p in new:
        print("new upstream: %s -> %s" % (p, dest_for(p)[0]))
    for p in unmapped:
        print("new upstream, needs a mapping: %s" % p)
    if not (changed or gone or new or unmapped):
        print("up to date")
        return 0
    return 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check")
    p.set_defaults(func=cmd_check)
    p = sub.add_parser("install")
    p.add_argument("--commit", required=True)
    p.add_argument("--src", help="an extracted tarball of that commit")
    p.add_argument("--out", help="install here instead of rules/")
    p.set_defaults(func=cmd_install)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
