#!/usr/bin/env python3
"""
Remove CarSaas from the pages: the product was withdrawn from the site on
2026-12-06.

    python3 tools/drop-carsaas.py [--check]

Run AFTER add-invobay.py and pair-invobay.py, and BEFORE prerender.py, like
drop-flying.py: this edits the Design Canvas DICT, and prerender.py is what
turns the edited DICT into the static copy a crawler reads.

Re-run after a re-export. The Design Canvas source still has CarSaas, and
drop-flying.py and add-invobay.py both match wording that names it (the
sentences an export brings back), so the product's name stays in those two
tools and in this one: it is what they find and replace.

The same three shapes as drop-flying.py:

  * a bullet in the home page's second pillar, one line of the DICT;
  * a whole group on the solutions page, title plus five items;
  * clauses inside sentences: the solutions section's footnote and the about
    page's story paragraph each named CarSaas and Invobay, and now name
    Invobay alone.

The removals are made in the decoded template; the sentence edits are plain
text, since none of those strings carries a quote or a newline, so one
replacement reaches both the DICT and the prerendered copy.

The <head> is not touched: titles, descriptions, the JSON-LD and llms.txt are
written by seo-inject.py out of content/i18n, and /faq/ by build-faq.py out of
content/faq.json, which no longer name CarSaas.

Line 02's sentences written for CarSaas without naming it (AI teammates, how
the industry systems are delivered) went too, on the same day, with no
replacement: drop-positioning.py, which runs after this one.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PAGES = ["", "solutions", "about"]
LOCALES = [""] + [c for c in ("zh", "ar") if (ROOT / c / "index.html").exists()]

TEMPLATE = re.compile(r'(<script type="__bundler/template">)(.*?)(</script>)', re.S)

# The home pillar bullet, in the three languages.
BULLETS = [
    "CarSaas — an ERP for automotive trading in the Middle East, currently in development and launching soon",
    "CarSaas —— 面向中东本地市场的汽车贸易 ERP，目前处于研发阶段，即将上线",
    "كار ساس — نظام تخطيط موارد لتجارة السيارات في الشرق الأوسط، قيد التطوير حاليًا وسيُطلق قريبًا",
]

# The solutions group: title plus its items, in any of the three languages.
GROUP = re.compile(r'\n *\{ title: "(?:CarSaas|كار ساس)[^"]*", items: \[\n.*?\n *\] ?\},', re.S)

# Sentences that named CarSaas and Invobay, and now name Invobay alone.
TEXT = [
    ("CarSaas and Invobay are both in development and expected to launch shortly — tell us about "
     "your operation and we will say what would carry over.",
     "Invobay is in development and expected to launch shortly — tell us about your operation "
     "and we will say what would carry over."),
    ("CarSaas 与 Invobay 目前均处于研发阶段，预计近期上线——欢迎与我们沟通具体场景。",
     "Invobay 目前处于研发阶段，预计近期上线——欢迎与我们沟通具体场景。"),
    ("كار ساس وإنفوباي كلاهما قيد التطوير ويُتوقّع إطلاقهما قريبًا — حدّثنا عن عملياتكم وسنوضّح ما الذي ينطبق منها.",
     "إنفوباي قيد التطوير ويُتوقّع إطلاقه قريبًا — حدّثنا عن عملياتكم وسنوضّح ما الذي ينطبق منها."),

    ("including CarSaas for automotive trading and Invobay for UAE e-invoicing;",
     "including Invobay for UAE e-invoicing;"),
    ("行业管理方案（面向汽贸的 CarSaas 与面向阿联酋电子发票的 Invobay）",
     "行业管理方案（面向阿联酋电子发票的 Invobay）"),
    ("ومنها كار ساس لتجارة السيارات وإنفوباي (Invobay) للفوترة الإلكترونية في الإمارات؛",
     "ومنها إنفوباي (Invobay) للفوترة الإلكترونية في الإمارات؛"),
]

for _, new in TEXT:
    if any(c in new for c in '"\\<>&'):
        sys.exit(f"replacement contains a character that needs escaping: {new[:40]!r}")

NAME = re.compile(r"CarSaas|كار ساس")


def edit_template(html):
    """Remove the bullet and the group from the DICT, inside the encoded template."""
    match = TEMPLATE.search(html)
    if not match:
        return html, 0, 0
    template = json.loads(match.group(2))

    bullets = 0
    for bullet in BULLETS:
        template, n = re.subn(r'\n *"' + re.escape(bullet) + r'",?(?=\n)', "", template)
        bullets += n

    template, groups = GROUP.subn("", template)
    if not bullets and not groups:
        return html, 0, 0

    encoded = json.dumps(template, ensure_ascii=False).replace("</", "<\\/")
    return html[:match.start(2)] + encoded + html[match.end(2):], bullets, groups


def main():
    checking = "--check" in sys.argv
    print(f"\n  {'page':<22} {'bullet':>6} {'group':>6} {'text':>6}")
    print("  " + "-" * 44)

    touched, stale = 0, []
    for locale in LOCALES:
        for page in PAGES:
            path = ROOT / locale / page / "index.html"
            if not path.exists():
                continue
            label = "/" + "/".join(p for p in (locale, page) if p)
            html = original = path.read_text(encoding="utf-8")

            html, bullets, groups = edit_template(html)
            text = 0
            for old, new in TEXT:
                html, n = html.replace(old, new), html.count(old)
                text += n

            if html == original:
                print(f"  {label:<22} {'—':>6} {'—':>6} {'—':>6}   already done")
                continue
            if checking:
                stale.append(label)
            else:
                path.write_text(html, encoding="utf-8")
            print(f"  {label:<22} {bullets:>6} {groups:>6} {text:>6}"
                  + ("   would change" if checking else "   rewritten"))
            touched += 1

    # Anything still naming the product outside the head is a sentence this
    # tool doesn't know; the head is seo-inject.py's until it reruns.
    left = []
    for p in sorted(ROOT.rglob("index.html")):
        rel = p.relative_to(ROOT)
        if ".git" in rel.parts or ".claude" in rel.parts:
            continue
        html = p.read_text(encoding="utf-8")
        body = html[html.find("</head>"):]
        if NAME.search(body):
            left.append(str(rel))
    if left and not checking:
        print(f"\n  Still naming CarSaas below the head (run the chain, then look):"
              f"\n    {', '.join(left)}")

    if checking and stale:
        sys.exit(f"\n  Out of date: {', '.join(stale)}\n")
    print(f"\n  {touched} page(s) {'would be ' if checking else ''}rewritten."
          f" Run prerender.py next.\n")


if __name__ == "__main__":
    main()
