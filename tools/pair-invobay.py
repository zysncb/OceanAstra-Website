#!/usr/bin/env python3
"""
Send visitors from oceanastra.net to invobay.com, in their own language.

    python3 tools/pair-invobay.py [--check]

Run AFTER add-invobay.py and BEFORE prerender.py, like the other tools that
edit the template: prerender.py is what turns the edited DICT into the static
copy a crawler reads.

oceanastra.net is the company's site and invobay.com the product's, and each
sends visitors to the other (the words settled on 2026-12-06). This tool
does four things, all inside each page's template:

  - Every link to invobay.com points at the visitor's language
    (invobay.com/zh/ from /zh/, invobay.com/ar/ from /ar/) and carries
    ?ref=oceanastra, so invobay.com can count the visits even when a browser
    drops the referrer. The home page's line-02 card and the solutions page's
    Invobay group get their links from add-invobay.py; this only repoints the
    ones an earlier run wrote.
  - The about page gets an "Our products" line under "Why we exist", which
    already names Invobay among the three lines of business.
  - The contact page gets one line under the three mailboxes: Invobay has its
    own support address, and the three cards are OceanAstra's.
  - The home page's footer lists Invobay under Solutions. Only the home page's
    footer has link columns (link-faq.py says the same), so that is the one
    footer this reaches.

The copy is read from content/i18n/{en,zh,ar}.json (about.products,
contact.invobay, footer.invobay and footer.invobayHref, and the link in
home.pillars.items[1]); this tool only decides where it goes. Links to
invobay.com open in a new tab, as add-invobay.py's do.

A re-export drops all of it, like everything else prepare-export.py lists;
running this again puts it back, and running it twice changes nothing.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCALES = ["", "zh", "ar"]
LANGS = ("en", "zh", "ar")

TEMPLATE = re.compile(r'(<script type="__bundler/template">)(.*?)(</script>)', re.S)

# DICT entries open as `zh: {` followed by `dir:` (link-faq.py explains why the
# language a piece of DICT belongs to is found this way and not by its text).
LANG_BLOCK = re.compile(r'\n  (zh|en|ar): \{\n    dir: "(?:ltr|rtl)",\n')

I18N = {L: json.loads((ROOT / f"content/i18n/{L}.json").read_text(encoding="utf-8"))
        for L in LANGS}

INVOBAY_LINK = re.compile(r'link: "https://invobay\.com[^"]*"')

# "Why we exist" ends with this loop; "Our products" follows it.
WHY_END = ('        <sc-for list="{{ t.why.paras }}" as="p" hint-placeholder-count="3">\n'
           '          <p style="margin:0; font-size:16px; line-height:1.82; color:#C3C9D6; '
           'text-wrap:pretty;" data-reveal="">{{ p }}</p>\n'
           '        </sc-for>\n'
           '      </div>\n')
PRODUCTS = ('      <div style="display:flex; flex-direction:column; gap:12px; max-width:56em; '
            'margin-top:clamp(36px,4vw,48px);" data-reveal="" data-oa-products="">\n'
            '        <span style="font-family:{{ labelFont }}; font-size:11px; '
            'letter-spacing:{{ labelTrack }}; color:#5A6478;">{{ t.products.heading }}</span>\n'
            '        <p style="margin:0; font-size:16px; line-height:1.82; color:#C3C9D6; '
            'text-wrap:pretty;">{{ t.products.text }}<a href="{{ t.products.link }}" '
            'target="_blank" rel="noopener" dir="ltr" style="color:#5B6CFF;" '
            'style-hover="color:#8B98FF;">{{ t.products.linkLabel }}</a></p>\n'
            '      </div>\n')

# The contact page's three mailbox cards; the Invobay line goes under them.
CARDS_END = re.compile(r'(<sc-for list="\{\{ cards \}\}".*?\n        </sc-for>\n      </div>\n)', re.S)
HELP = ('      <p style="margin:22px 0 0; font-size:14.5px; line-height:1.72; color:#8A93A8; '
        'text-wrap:pretty;" data-reveal="" data-oa-invobay="">{{ t.invobay.before }}'
        '<a href="{{ t.invobay.mailto }}" dir="ltr" style="font-family:\'JetBrains Mono\',monospace; '
        'font-size:13.5px; color:#F2F2F0;" style-hover="color:#5B6CFF;">{{ t.invobay.email }}</a>'
        '{{ t.invobay.after }}</p>\n')

# The home page's footer: Solutions lists the three lines, each to /solutions/.
FOOTER_ANCHOR = ('<sc-for list="{{ footerSolutions }}" as="f" hint-placeholder-count="3">\n'
                 '          <a href="{{ f.href }}" style=')
FOOTER_ANCHOR_NEW = ('<sc-for list="{{ footerSolutions }}" as="f" hint-placeholder-count="3">\n'
                     '          <a href="{{ f.href }}" target="{{ f.target }}" rel="{{ f.rel }}" style=')
FOOTER_MAP = 'footerSolutions: t.footer.solutions.map((label, i) => ({ label, href: FOOTER_SOL_HREFS[i] })),'
FOOTER_MAP_NEW = ('footerSolutions: t.footer.solutions.map((label, i) => ({ label, href: FOOTER_SOL_HREFS[i], '
                  'target: "_self", rel: "" })).concat(t.footer.invobayHref ? [{ label: t.footer.invobay, '
                  'href: t.footer.invobayHref, target: "_blank", rel: "noopener" }] : []),')


def js(text):
    """How the DICT writes a string. Refuses anything needing an escape."""
    if any(c in text for c in '"\\\n'):
        sys.exit(f"copy needs escaping, which this tool does not do: {text[:48]!r}")
    return f'"{text}"'


def link_for(lang):
    return I18N[lang]["home"]["pillars"]["items"][1]["link"]


def blocks(template):
    """(start, end, lang) for each language's DICT entry."""
    found = [(m.start(), m.end(), m.group(1)) for m in LANG_BLOCK.finditer(template)]
    out = []
    for i, (start, head_end, lang) in enumerate(found):
        end = found[i + 1][0] if i + 1 < len(found) else len(template)
        out.append((start, head_end, end, lang))
    return out


def per_language(template, edit):
    """Apply edit(text, lang) to each language's DICT entry, last first."""
    count = 0
    for start, head_end, end, lang in reversed(blocks(template)):
        text, n = edit(template[start:end], head_end - start, lang)
        template = template[:start] + text + template[end:]
        count += n
    return template, count


def set_entry(key, value):
    """A one-line `key: value,` right after the entry's `dir:` line."""
    def edit(text, head, lang):
        line = f"    {key}: {value(lang)},\n"
        existing = re.search(rf'\n    {key}: [^\n]*,\n', text)
        if existing:
            if text[existing.start() + 1:existing.end()] == line:
                return text, 0
            return text[:existing.start() + 1] + line + text[existing.end():], 1
        return text[:head] + line + text[head:], 1
    return edit


def repoint(text, head, lang):
    """Line 02's links (the home card and the solutions group) to line 02's address.

    The about page's `products:` entry is left alone: its link is
    about.products.link, which set_entry writes. Repointing it too would make
    the two writers undo each other whenever the addresses differ.
    """
    new = f'link: {js(link_for(lang))}'
    count = 0

    def swap(m):
        nonlocal count
        line_start = text.rfind("\n", 0, m.start()) + 1
        if text.startswith("    products:", line_start) or m.group(0) == new:
            return m.group(0)
        count += 1
        return new

    return INVOBAY_LINK.sub(swap, text), count


def footer_entry(text, head, lang):
    f = I18N[lang]["footer"]
    entry = f' invobay: {js(f["invobay"])}, invobayHref: {js(f["invobayHref"])},'
    m = re.search(r'footer: \{', text)
    if not m:
        return text, 0
    rest = text[m.end():]
    old = re.match(r' invobay: "[^"]*", invobayHref: "[^"]*",', rest)
    if old:
        if old.group(0) == entry:
            return text, 0
        return text[:m.end()] + entry + rest[old.end():], 1
    return text[:m.end()] + entry + rest, 1


def products(lang):
    p = I18N[lang]["about"]["products"]
    return (f'{{ heading: {js(p["heading"])}, text: {js(p["text"])}, '
            f'linkLabel: {js(p["linkLabel"])}, link: {js(p["link"])} }}')


def help_line(lang):
    h = I18N[lang]["contact"]["invobay"]
    return (f'{{ before: {js(h["before"])}, email: {js(h["email"])}, '
            f'mailto: {js(h["mailto"])}, after: {js(h["after"])} }}')


def edit_template(template, page):
    changes = 0
    template, n = per_language(template, repoint)
    changes += n

    if page == "about" and WHY_END in template:
        if "data-oa-products" not in template:
            template = template.replace(WHY_END, WHY_END + PRODUCTS, 1)
            changes += 1
        template, n = per_language(template, set_entry("products", products))
        changes += n

    if page == "contact" and CARDS_END.search(template):
        if "data-oa-invobay" not in template:
            template = CARDS_END.sub(lambda m: m.group(1) + HELP, template, count=1)
            changes += 1
        template, n = per_language(template, set_entry("invobay", help_line))
        changes += n

    if page == "" and (FOOTER_MAP in template or FOOTER_MAP_NEW in template):
        if FOOTER_MAP in template:
            template = template.replace(FOOTER_MAP, FOOTER_MAP_NEW, 1)
            changes += 1
        if FOOTER_ANCHOR in template:
            template = template.replace(FOOTER_ANCHOR, FOOTER_ANCHOR_NEW, 1)
            changes += 1
        template, n = per_language(template, footer_entry)
        changes += n

    return template, changes


def main():
    checking = "--check" in sys.argv
    print(f"\n  {'page':<22} {'changes':>7}")
    print("  " + "-" * 30)
    stale, missing = [], []
    for locale in LOCALES:
        for page in ("", "solutions", "about", "contact"):
            rel = f"{page}/index.html" if page else "index.html"
            path = ROOT / (f"{locale}/{rel}" if locale else rel)
            label = "/" + "/".join(p for p in (locale, page) if p)
            html = path.read_text(encoding="utf-8")
            m = TEMPLATE.search(html)
            if not m and page == "" and "invobay.com" in html:
                # The home is a static page since the December 2026 redesign: build-home.py writes its invobay.com links from
                # content/home.json, which holds each language's own address
                print(f"  {label:<22} {'—':>7}   static (build-home)")
                continue
            if not m:
                missing.append(label)
                continue
            template, changes = edit_template(json.loads(m.group(2)), page)
            if not changes:
                print(f"  {label:<22} {'—':>7}   already done")
                continue
            if checking:
                stale.append(label)
                print(f"  {label:<22} {changes:>7}   would change")
                continue
            # Re-encoding must escape "</": the template holds a nested
            # </script>, and leaving it literal truncates the page.
            encoded = json.dumps(template, ensure_ascii=False).replace("</", "<\\/")
            path.write_text(html[:m.start(2)] + encoded + html[m.end(2):], encoding="utf-8")
            print(f"  {label:<22} {changes:>7}   rewritten")
    if missing:
        sys.exit(f"\n  No template in: {', '.join(missing)}\n")
    if checking and stale:
        sys.exit(f"\n  Out of date: {', '.join(stale)}\n")
    print("\n  Run prerender.py next.\n")


if __name__ == "__main__":
    main()
