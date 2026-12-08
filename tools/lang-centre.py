#!/usr/bin/env python3
"""
Give every page's language switcher (EN, 中文, عربي) the home page's rounded
pill, and centre each label in it.

    python3 tools/lang-centre.py [--check]

Run AFTER build-faq.py and build-lark.py and BEFORE seo-inject.py (order in
tools/prepare-export.py). Re-run after a re-export: the switcher's style lives
in the Canvas source, so an export brings the old one back. Running it twice
gives the same result as running it once; --check only reports what is still
to change.

The home page (build-home.py) draws its own switcher: a group with a 1px
#262D42 border, radius 999 and 3px padding, holding three 24px pills, each
radius 999, 10px from its sides, 10.5px type, flex-centred with line-height 1,
the Arabic one raised by padding-bottom 5.5px. Every other page now draws the
same pill, so the header looks the same across the site; before, they had a
square group with a #1A1F2E border and 22px pills of 10px tracked type.

Hover, as on the home page (2026-12-08): a pill that is not the current
language turns #161C2E with #F2F2F0 type, over 200ms; the current one keeps its
colours. The runtime turns `style-hover` into one static class for all three
buttons, so each button carries its own hover colours in two custom
properties, --hover-bg and --hover-fg, which that class reads. /faq/ and
/lark/ have no runtime: a rule in their own <style> does the same for the
links that are not aria-current.

Centring, measured on the rendered ink. In the old 22px pills with flex
centring and no padding, عربي sat 2.75px below the centre (Noto Kufi Arabic
draws well below its line box), EN up to 0.4px above and 中文 on it. In the
24px pill the Arabic label takes padding-bottom 5.5px, as on the home page,
which moves it 2.75px up; EN and 中文 take no vertical padding, as on the home
page, and stay within 0.5px of the centre.

The switcher appears in three shapes, all edited here:

  * the Design Canvas template, which renders the live page: the group's and
    the button's style strings, plus `font` and `pad` in its `langs` map;
  * the prerendered copy of the same buttons (prerender.py), which crawlers
    and the first paint see;
  * the links that build-faq.py and build-lark.py make from those buttons on
    /faq/ and /lark/, which append `text-decoration: none` to the style, and
    the hover rule in those pages' <style>.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Each label's padding (top, sides, bottom) in the 24px pill.
PAD = {"en": "0px 10px 0px", "zh": "0px 10px 0px", "ar": "0px 10px 5.5px"}
LABEL = {"EN": "en", "中文": "zh", "عربي": "ar"}
LATIN_FONT = "'JetBrains Mono','Noto Sans SC',monospace"

TEMPLATE = re.compile(r'(<script type="__bundler/template">)(.*?)(</script>)', re.S)

# The template, decoded. The group: the export's square one, or already done.
GROUP_OLD = "gap:2px; border:1px solid #1A1F2E; padding:3px;"
GROUP_NEW = "gap:2px; border:1px solid #262D42; border-radius:999px; padding:3px;"
# The button: from its font size to its line height, in any earlier shape (the
# export's `padding:6px 9px`, the 22px centred box) or already done.
BUTTON = re.compile(
    r"font-size:10(?:\.5)?px; (?:letter-spacing:\{\{ l\.track \}\}; )?"
    r"(?:box-sizing:border-box; display:inline-flex; align-items:center; justify-content:center; height:2[24]px; )?"
    r"padding:(?:6px 9px|\{\{ l\.pad \}\}); line-height:1;(?: border-radius:999px;)?"
    r"(?: transition:[^;\"]*; --hover-bg:\{\{ l\.hoverBg \}\}; --hover-fg:\{\{ l\.hoverFg \}\};\" style-hover=\"[^\"]*)?")
BUTTON_NEW = ("font-size:10.5px; box-sizing:border-box; display:inline-flex; align-items:center; "
              "justify-content:center; height:24px; padding:{{ l.pad }}; line-height:1; border-radius:999px; "
              "transition:background 200ms ease, color 200ms ease; "
              "--hover-bg:{{ l.hoverBg }}; --hover-fg:{{ l.hoverFg }};\" "
              "style-hover=\"background:var(--hover-bg); color:var(--hover-fg);")
FONT_AT = re.compile(r'font: l\.code === "ar" \? "\'Noto Kufi Arabic\',sans-serif" : "[^"]*",')
FONT_NEW = f'font: l.code === "ar" ? "\'Noto Kufi Arabic\',sans-serif" : "{LATIN_FONT}",'
MAP_AT = 'track: l.code === "ar" ? "0" : "0.1em",'
PAD_LINE = re.compile(r'\n\s*pad: l\.code === "ar" \? "[^"]*" : l\.code === "zh" \? "[^"]*" : "[^"]*",')
PAD_NEW = (f'\n        pad: l.code === "ar" ? "{PAD["ar"]}" : l.code === "zh" ? "{PAD["zh"]}"'
           f' : "{PAD["en"]}",')
# Each button's hover colours: the home page's for the other languages, its own for the current one.
FG_AT = 'fg: l.code === lang ? "#07090F" : "#8A93A8",'
HOVER_LINES = re.compile(r'\n\s*hoverBg: [^\n]*,\n\s*hoverFg: [^\n]*,')
HOVER_NEW = ('\n        hoverBg: l.code === lang ? "#F2F2F0" : "#161C2E",'
             '\n        hoverFg: l.code === lang ? "#07090F" : "#F2F2F0",')
# /faq/ and /lark/: the same hover for the links, in the page's own <style>.
STATIC_HOVER = ("a[data-lang]{transition:background 200ms ease,color 200ms ease}"
                "a[data-lang]:not([aria-current]):hover{background:#161C2E !important;color:#F2F2F0 !important}")

# The prerendered group, and the prerendered buttons and /faq/ and /lark/ links:
# the style from the font to the line height, what build-faq.py and
# build-lark.py append, then the label.
GROUP_RENDERED = re.compile(
    r"gap: 2px; border: 1px solid rgb\((?:26, 31, 46|38, 45, 66)\);(?: border-radius: 999px;)? padding: 3px;")
GROUP_RENDERED_NEW = "gap: 2px; border: 1px solid rgb(38, 45, 66); border-radius: 999px; padding: 3px;"
RENDERED = re.compile(
    r"font-family: (?P<font>(?:[^;&]|&quot;)*); font-size: 10(?:\.5)?px;(?: letter-spacing: [^;]*;)?"
    r"(?: box-sizing: border-box; display: inline-flex; align-items: center; justify-content: center; height: 2[24]px;)?"
    r" padding: [0-9.]+px(?: [0-9.]+px){0,2}; line-height: 1;(?: border-radius: 999px;)?"
    # a copy prerendered after the hover came in also carries the transition and the hover colours; kept as rendered
    r"(?P<extra>(?: transition: [^;\"]*;)?(?: --hover-bg: [^;\"]*; --hover-fg: [^;\"]*;)?)"
    r"(?P<tail>(?:; text-decoration: none;(?: display: inline-(?:block|flex);)?)?)"
    r'(?P<rest>">(?:<span class="sc-interp">)?(?P<label>EN|中文|عربي)<)')
RENDERED_FONT = {
    "ar": "&quot;Noto Kufi Arabic&quot;, sans-serif",
    "latin": "&quot;JetBrains Mono&quot;, &quot;Noto Sans SC&quot;, monospace",
}


def edit_template(html):
    match = TEMPLATE.search(html)
    if not match:
        return html, 0
    template = json.loads(match.group(2))
    edited = template.replace(GROUP_OLD, GROUP_NEW)
    if GROUP_NEW not in edited:
        sys.exit("the switcher's group has changed; update GROUP_OLD")
    edited, buttons = BUTTON.subn(BUTTON_NEW, edited)
    if buttons != 1:
        sys.exit(f"found {buttons} switcher buttons in the template; update BUTTON")
    edited, fonts = FONT_AT.subn(FONT_NEW, edited)
    if fonts != 1:
        sys.exit("the langs map's font has changed; update FONT_AT")
    edited, pads = PAD_LINE.subn(PAD_NEW, edited)
    if not pads:
        if MAP_AT not in edited:
            sys.exit("the langs map has changed; update MAP_AT")
        edited = edited.replace(MAP_AT, MAP_AT + PAD_NEW)
    edited, hovers = HOVER_LINES.subn(HOVER_NEW, edited)
    if not hovers:
        if FG_AT not in edited:
            sys.exit("the langs map's fg has changed; update FG_AT")
        edited = edited.replace(FG_AT, FG_AT + HOVER_NEW)
    if edited == template:
        return html, 0
    encoded = json.dumps(edited, ensure_ascii=False).replace("</", "<\\/")
    return html[:match.start(2)] + encoded + html[match.end(2):], 1


def edit_rendered(html):
    count = 0

    def pill(m):
        nonlocal count
        count += 1
        code = LABEL[m.group("label")]
        font = RENDERED_FONT["ar" if code == "ar" else "latin"]
        tail = "; text-decoration: none;" if m.group("tail") else ""
        return (f"font-family: {font}; font-size: 10.5px; box-sizing: border-box; display: inline-flex; "
                f"align-items: center; justify-content: center; height: 24px; padding: {PAD[code]}; "
                f"line-height: 1; border-radius: 999px;{m.group('extra')}{tail}{m.group('rest')}")

    html = RENDERED.sub(pill, html)
    html = GROUP_RENDERED.sub(GROUP_RENDERED_NEW, html)
    if count and 'data-lang="' in html and "__bundler/template" not in html and STATIC_HOVER not in html:
        if "</style>" not in html:
            sys.exit("a page with switcher links has no <style> for their hover")
        html = html.replace("</style>", "  " + STATIC_HOVER + "\n  </style>", 1)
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
