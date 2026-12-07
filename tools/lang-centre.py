#!/usr/bin/env python3
"""
Centre the language switcher's labels (EN, 中文, عربي) vertically in their pills.

    python3 tools/lang-centre.py [--check]

Run AFTER build-faq.py and build-lark.py and BEFORE seo-inject.py (order in
tools/prepare-export.py). Re-run after a re-export: the switcher's style lives
in the Canvas source, so an export brings the old one back. Running it twice
gives the same result as running it once; --check only reports what is still
to change.

What was wrong. Each pill is a 22px box made of `padding:6px 9px` around a 10px
line box, so the line box is centred, not the glyphs. Measured on the rendered
ink, عربي sat 2.75px below the centre (Noto Kufi Arabic draws well below its
line box), EN 0.6-0.75px above and 中文 0.5px above.

The fix keeps every pill 22px high and its width unchanged: a fixed height
with flex centring, then a per-language padding that moves the label by half
its size (the box is border-box, so the padding comes out of the 22px):

    EN    padding-top 1.3px      moves the label 0.65px down
    中文  padding-top 1px        moves it 0.5px down
    عربي  padding-bottom 5.5px   moves it 2.75px up

The home page is built by build-home.py with its own switcher and is not
touched here.

The switcher appears in three shapes, all edited here:

  * the Design Canvas template, which renders the live page: the button's
    style string, plus a `pad` value in its `langs` map;
  * the prerendered copy of the same buttons (prerender.py), which crawlers
    and the first paint see;
  * the links that build-faq.py and build-lark.py make from those buttons on
    /faq/ and /lark/, which append `display: inline-block` to the style.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PAD = {"en": "1.3px 9px 0px", "zh": "1px 9px 0px", "ar": "0px 9px 5.5px"}
LABEL = {"EN": "en", "中文": "zh", "عربي": "ar"}
BOX = "box-sizing: border-box; display: inline-flex; align-items: center; justify-content: center; height: 22px;"

TEMPLATE = re.compile(r'(<script type="__bundler/template">)(.*?)(</script>)', re.S)

# The template, decoded: the button's style and the langs map.
TPL_OLD = "padding:6px 9px; line-height:1;"
TPL_NEW = ("box-sizing:border-box; display:inline-flex; align-items:center; "
           "justify-content:center; height:22px; padding:{{ l.pad }}; line-height:1;")
MAP_AT = 'track: l.code === "ar" ? "0" : "0.1em",'
MAP_ADD = (f'\n        pad: l.code === "ar" ? "{PAD["ar"]}" : l.code === "zh" ? "{PAD["zh"]}"'
           f' : "{PAD["en"]}",')

# The prerendered buttons and the /faq/ and /lark/ links: the pill's padding,
# then (links only) what build-faq.py and build-lark.py append, then the label.
RENDERED = re.compile(
    r'padding: (?:6px 9px|[0-9.]+px 9px [0-9.]+px); line-height: 1;'
    r'(?P<tail>(?:; text-decoration: none;(?: display: inline-(?:block|flex);)?)?)'
    r'(?P<rest>">(?:<span class="sc-interp">)?(?P<label>EN|中文|عربي)<)')
BOX_BEFORE = re.compile(re.escape(BOX) + r" ")


def edit_template(html):
    match = TEMPLATE.search(html)
    if not match:
        return html, 0
    template = json.loads(match.group(2))
    edited = template
    if TPL_OLD in edited:
        edited = edited.replace(TPL_OLD, TPL_NEW)
    if "pad: l.code" not in edited:
        if MAP_AT not in edited:
            sys.exit("the langs map has changed; update MAP_AT")
        edited = edited.replace(MAP_AT, MAP_AT + MAP_ADD)
    if edited == template:
        return html, 0
    encoded = json.dumps(edited, ensure_ascii=False).replace("</", "<\\/")
    return html[:match.start(2)] + encoded + html[match.end(2):], 1


def edit_rendered(html):
    count = 0

    def pill(m):
        nonlocal count
        count += 1
        pad = PAD[LABEL[m.group("label")]]
        tail = "; text-decoration: none;" if m.group("tail") else ""
        return f"padding: {pad}; line-height: 1;{tail}{m.group('rest')}"

    html = RENDERED.sub(pill, html)
    # The box goes in front of the padding once; drop any earlier copy first.
    html = BOX_BEFORE.sub("", html)
    html = re.sub(r"padding: ([0-9.]+px 9px [0-9.]+px); line-height: 1;",
                  lambda m: f"{BOX} padding: {m.group(1)}; line-height: 1;", html)
    return html, count


def main():
    checking = "--check" in sys.argv
    print(f"\n  {'page':<22} {'template':>8} {'pills':>6}")
    print("  " + "-" * 38)

    changed, stale = 0, []
    for path in sorted(ROOT.rglob("index.html")):
        rel = path.relative_to(ROOT)
        if rel.parts[0] in {".claude", "content", "tools", "assets"}:
            continue
        html = original = path.read_text(encoding="utf-8")
        html, tpl = edit_template(html)
        html, pills = edit_rendered(html)
        label = "/" + "/".join(rel.parts[:-1])
        if not pills and not tpl:
            continue
        if html == original:
            print(f"  {label:<22} {'—':>8} {pills:>6}   already done")
            continue
        if checking:
            stale.append(label)
        else:
            path.write_text(html, encoding="utf-8")
        print(f"  {label:<22} {tpl:>8} {pills:>6}"
              + ("   would change" if checking else "   rewritten"))
        changed += 1

    if checking and stale:
        sys.exit(f"\n  Out of date: {', '.join(stale)}\n")
    print(f"\n  {changed} page(s) {'would be ' if checking else ''}rewritten.\n")


if __name__ == "__main__":
    main()
