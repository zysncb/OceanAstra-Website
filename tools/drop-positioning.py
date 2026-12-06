#!/usr/bin/env python3
"""
Remove line 02's positioning sentences: the company's decision of 2026-12-06,
that the sentences written for CarSaas in the industry management line go,
with no replacement wording.

    python3 tools/drop-positioning.py [--check]

Run AFTER drop-carsaas.py and BEFORE prerender.py: this edits the Design
Canvas DICT, and prerender.py is what turns the edited DICT into the static
copy a crawler reads. Re-run after a re-export, which brings them back.

What goes, in the three languages:

  * the home page card's summary ("AI teammates who hold defined roles ...");
  * the solutions section's lede, and its paragraph "There are two ways in";
  * the solutions section's delivery group ("How the industry systems are
    delivered", or "In every case" as an export titles it), all four items.

The card and the section keep their title, their points and paragraphs, the
Invobay groups and the note, so neither is empty. An empty summary or lede is
not drawn at all: the two paragraphs that show them are wrapped in an sc-if,
as the line's link already is.

content/i18n has the summary and lede empty and the paragraph and group gone,
so seo-inject.py writes no description for line 02, and add-invobay.py writes
the empty summary and lede over an export's. The FAQ's two answers built on
the same positioning (an AI-native system; deployment on your own
infrastructure) are gone from content/faq.json, which build-faq.py reads.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PAGES = ["", "solutions"]
LOCALES = [""] + [c for c in ("zh", "ar") if (ROOT / c / "index.html").exists()]

TEMPLATE = re.compile(r'(<script type="__bundler/template">)(.*?)(</script>)', re.S)

# The line's title in each language, which anchors its summary and lede.
TITLES = ["Industry Management Solutions", "行业管理方案", "حلول الإدارة القطاعية"]
TITLE = "(?:" + "|".join(re.escape(t) for t in TITLES) + ")"

# The home card: title, tag, then its summary.
SUMMARY = re.compile(r'(\n *title: "' + TITLE + r'",\n *tag: "[^"]*",\n *summary: )"[^"]+"')
# The solutions section: title and tag on one line, then its lede.
LEDE = re.compile(r'(\n *title: "' + TITLE + r'", tag: "[^"]*",\n *lede: )"[^"]+"')

# The paragraph that offered two ways in, by how it starts in each language.
PARA = re.compile(r'\n *"(?:There are two ways in:|引入方式有两种：|وللدخول طريقان:)[^"]*",?(?=\n)')

# The delivery group, last in the section: its title as add-invobay.py used to
# name it, or as an export does.
DELIVERY = ["How the industry systems are delivered", "行业系统的交付方式", "طريقة تسليم الأنظمة القطاعية",
            "In every case", "无论哪种方式", "في جميع الأحوال"]
# The group before it keeps its trailing comma, which the DICT (JavaScript)
# allows, so add-invobay.py still finds its two groups written as it writes them.
GROUP = re.compile(r'\n *\{ title: "(?:' + "|".join(re.escape(t) for t in DELIVERY)
                   + r')", items: \[\n.*?\n *\] ?\},?(?=\n)', re.S)

# The paragraphs that show a card's summary and a section's lede, drawn only
# when there is one.
KEYS = ["summary", "lede"]
SHOWN = {k: re.compile(r'(?m)^( *)(<p [^>]*>\{\{ ln\.' + k + r' \}\}</p>)') for k in KEYS}

# Anything still saying these outside the head is a sentence this tool
# doesn't know; the head is seo-inject.py's until it reruns.
LEFT = re.compile(r"AI teammates|AI 职员|زملاء رقميون|own infrastructure|自有基础设施|贵司基础设施|AI-native|AI 原生")


def wrap(m, key):
    indent, p = m.group(1), m.group(2)
    return f'{indent}<sc-if value="{{{{ ln.{key} }}}}">\n{indent}  {p}\n{indent}</sc-if>'


def edit_template(html):
    """Empty the summary and lede, drop the paragraph and the group, wrap the two paragraphs."""
    match = TEMPLATE.search(html)
    if not match:
        return html, {}
    template = json.loads(match.group(2))
    counts = {}
    template, counts["summary"] = SUMMARY.subn(r'\1""', template)
    template, counts["lede"] = LEDE.subn(r'\1""', template)
    template, counts["para"] = PARA.subn("", template)
    template, counts["group"] = GROUP.subn("", template)
    wrapped = 0
    for key, rx in SHOWN.items():
        if f'<sc-if value="{{{{ ln.{key} }}}}">' in template:
            continue
        template, n = rx.subn(lambda m, k=key: wrap(m, k), template, count=1)
        wrapped += n
    counts["wrap"] = wrapped
    if not any(counts.values()):
        return html, counts
    encoded = json.dumps(template, ensure_ascii=False).replace("</", "<\\/")
    return html[:match.start(2)] + encoded + html[match.end(2):], counts


def main():
    checking = "--check" in sys.argv
    print(f"\n  {'page':<20} {'summary':>7} {'lede':>5} {'para':>5} {'group':>6} {'wrap':>5}")
    print("  " + "-" * 54)

    touched, stale = 0, []
    for locale in LOCALES:
        for page in PAGES:
            path = ROOT / locale / page / "index.html"
            if not path.exists():
                continue
            label = "/" + "/".join(p for p in (locale, page) if p)
            original = path.read_text(encoding="utf-8")
            html, c = edit_template(original)
            if html == original:
                print(f"  {label:<20} {'—':>7} {'—':>5} {'—':>5} {'—':>6} {'—':>5}   already done")
                continue
            if checking:
                stale.append(label)
            else:
                path.write_text(html, encoding="utf-8")
            print(f"  {label:<20} {c['summary']:>7} {c['lede']:>5} {c['para']:>5} {c['group']:>6} {c['wrap']:>5}"
                  + ("   would change" if checking else "   rewritten"))
            touched += 1

    left = []
    for p in sorted(ROOT.rglob("index.html")):
        rel = p.relative_to(ROOT)
        if ".git" in rel.parts or ".claude" in rel.parts:
            continue
        text = p.read_text(encoding="utf-8")
        if LEFT.search(text[text.find("</head>"):]):
            left.append(str(rel))
    if left and not checking:
        print(f"\n  Still saying it below the head (run the chain, then look):\n    {', '.join(left)}")

    if checking and stale:
        sys.exit(f"\n  Out of date: {', '.join(stale)}\n")
    print(f"\n  {touched} page(s) {'would be ' if checking else ''}rewritten. Run prerender.py next.\n")


if __name__ == "__main__":
    main()
