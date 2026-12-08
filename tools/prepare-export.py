#!/usr/bin/env python3
"""
Turn a Claude Design Canvas export into the files this site actually ships.

    python3 tools/prepare-export.py <export-dir>

<export-dir> is the folder holding the exported docs/ tree — the six pages as
Design Canvas writes them. Everything below is applied on top, because the
export cannot produce any of it on its own:

  1. Numeric claims that conflict with the trade licence are corrected.
  2. SEO metadata (title, description, canonical, Open Graph, favicon) is
     injected, sourced from content/i18n/en.json.
  3. <html lang/dir> is set, and a listener keeps both in step with the
     in-page language switcher.
  4. Fonts and images move out of the inline manifest into content-addressed
     files under assets/, so the six pages share them and woff2 unicode-range
     subsetting starts working again.
  5. The 336 @font-face rules — identical on every page — become one shared
     stylesheet instead of 331 KB repeated six times.
  6. Loops the export left unwired are connected to their copy, and the empty
     partner logo slots are filled.
  7. Sections the company asked to drop are removed, copy included.
  8. The header logo trades its opacity fade for the nav wavy underline.
  9. sitemap.xml is regenerated.

This script is step one. Run the whole chain in order:

    python3 tools/prepare-export.py <export-dir>   # this file
    python3 tools/localise.py                      # publish /zh/ and /ar/
    python3 tools/build-home.py                    # the home, static since 2026-12 (replaces what the export wrote)
    python3 tools/link-faq.py                      # footer link to /faq/
    python3 tools/drop-flying.py                   # withdrawn product the export restores
    python3 tools/add-invobay.py                   # product no export has heard of
    python3 tools/pair-invobay.py                  # links to invobay.com in each language
    python3 tools/drop-carsaas.py                  # withdrawn product the export restores
    python3 tools/drop-positioning.py              # line 02's positioning, removed
    python3 tools/drop-corpos.py                   # line 01 is Lark now, not CorpOS
    python3 tools/prerender.py                     # static copy for crawlers
    python3 tools/build-faq.py                     # /faq/, from the rendered shell
    python3 tools/build-lark.py                    # /lark/, the same way
    python3 tools/lang-centre.py                   # language pills centred, all three shapes
    python3 tools/seo-inject.py                    # structured data, cards, llms.txt
    python3 tools/privacy-cookies.py               # cookies paragraph the export restores
    python3 tools/credential-language.py           # language credential the export restores
    python3 tools/analytics.py <token>             # beacon, last: build-faq drops it

    tools/compare-viewports.sh HEAD                # verify before pushing

prerender.py inserts its block into <body> and leaves the bundle in place, so
the two steps do not fight; seo-inject.py only writes <head>. Skip prerender.py
and the site ships six pages carrying fifteen characters of text apiece, which
is what the export produces on its own.

localise.py and link-faq.py both edit the template, so they run before
prerender.py — prerender has to render each locale in its own language, and
whatever it renders is what crawlers read. build-faq.py runs after prerender
because it lifts its header and footer out of the rendered privacy page.
lang-centre.py runs after build-faq.py and build-lark.py so one pass fixes
the switcher in the template, the prerendered copy and the static links alike.

Two things are deliberately NOT automated: image cropping/compression (a
judgement call about composition — see README) and anything inside content/.

Two traps worth knowing before editing this file:

  * A <script> injected into __bundler/template never runs — the runtime
    rebuilds the DOM via innerHTML — and its closing tag silently truncates
    the template. Scripts belong in the outer <head>.
  * When writing JSON back into a <script> block, escape </ as <\\/ or the
    payload closes its own tag.
"""

import base64
import hashlib
import html as H
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PAGES = [
    ("index.html", "home", "/"),
    ("solutions/index.html", "solutions", "/solutions/"),
    ("about/index.html", "about", "/about/"),
    ("contact/index.html", "contact", "/contact/"),
    ("privacy/index.html", "privacy", "/privacy/"),
    ("terms/index.html", "terms", "/terms/"),
]

# The licence was issued in 2026, so the export's "10+" claims contradict the
# registration. Re-check these after every export — the Canvas source still has
# them. The third credential is a claim about the software, not about delivery
# or support, and reads the same in all three languages; an earlier pass fixed
# the three one at a time and left them saying different things.
# tools/credential-language.py holds that card's full wording history.
CLAIMS = [
    (r'[\"出海中东\", \"10+ 年中东本地经验\"]', r'[\"界面语言\", \"英文 · 阿拉伯文 · 中文\"]'),
    (r'[\"Delivery languages\", \"10+ languages\"]',
     r'[\"Interface languages\", \"English · Arabic · Chinese\"]'),
    (r'[\"لغات التنفيذ\", \"أكثر من 10 لغات\"]',
     r'[\"لغات الواجهة\", \"العربية · الإنجليزية · الصينية\"]'),
]

EXT = {"font/woff2": ".woff2", "font/woff": ".woff", "image/jpeg": ".jpg",
       "image/png": ".png", "image/webp": ".webp", "image/gif": ".gif"}

FONT_CSS = "assets/fonts/fonts.css"

LANG_SYNC = (
    '<script>(function(){var m={"EN":["en","ltr"],"中文":["zh-Hans","ltr"],'
    '"عربي":["ar","rtl"]};document.addEventListener("click",function(e){'
    'var b=e.target&&e.target.closest?e.target.closest("button"):null;if(!b)return;'
    'var v=m[(b.textContent||"").trim()];if(!v)return;'
    'document.documentElement.lang=v[0];document.documentElement.dir=v[1];},true);})();</script>'
)


def seo_block(title, desc, url):
    e = lambda s: H.escape(s, quote=True)
    return (
        f'<title>{H.escape(title)}</title>\n'
        f'<meta name="description" content="{e(desc)}">\n'
        f'<link rel="canonical" href="{url}">\n'
        f'<meta property="og:type" content="website">\n'
        f'<meta property="og:site_name" content="OceanAstra">\n'
        f'<meta property="og:title" content="{e(title)}">\n'
        f'<meta property="og:description" content="{e(desc)}">\n'
        f'<meta property="og:url" content="{url}">\n'
        f'<meta name="theme-color" content="#07090f">\n'
        f'<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">'
    )



# Loops the export left unwired -----------------------------------------------
#
# Design Canvas ships copy as positional arrays (["title", "body"]) and the page
# builds display objects from them — nav, langs and cards all get a .map(). Some
# sections never got one: their loop binds straight to the raw array while the
# markup reads r.title / r.body, so every row renders blank. The copy is present
# and correct; only the wiring is missing. Seen on About ("我们坚持的") and
# Contact ("How to reach us", "What to expect").
#
# Rather than name the known cases, find any loop that binds to a raw t.X.items
# whose body reads properties off the alias, and give it a mapped list.

FIELDS = ["title", "body"]   # the positional order Design Canvas writes


def wire_up_loops(template, page):
    fixed = []
    for section, alias in re.findall(
            r'<sc-for list="\{\{\s*t\.(\w+)\.items\s*\}\}" as="(\w+)"', template):
        props = set(re.findall(r'\{\{\s*' + alias + r'\.(\w+)', template))
        if not props:
            continue                      # binds to the array and uses it as one
        unknown = props - set(FIELDS)
        if unknown:
            sys.exit(f"{page}: t.{section}.items is read for {sorted(unknown)}, "
                     f"which this mapping does not cover — extend FIELDS deliberately, "
                     f"since the fix depends on positional order.")
        var = section + "Items"
        template = template.replace(f'list="{{{{ t.{section}.items }}}}"',
                                    f'list="{{{{ {var} }}}}"')
        mapping = ", ".join(f"{f}: o[{i}]" for i, f in enumerate(FIELDS))
        template = template.replace(
            "      nav: t.nav.map(",
            f"      {var}: (t.{section} && t.{section}.items || []).map(o => ({{ {mapping} }})),\n"
            f"      nav: t.nav.map(", 1)
        fixed.append(f"t.{section}.items")
    return template, fixed



# Partner logos ----------------------------------------------------------------
#
# The export leaves the partner logo slots empty — <image-slot> with a
# placeholder and no src. Both marks are black wordmarks on transparent or
# white ground, so dropping them straight onto the #0D111C card would make one
# a white block and the other near-invisible; they sit on a light plate
# instead, which also avoids recolouring anyone's trademark.
#
# The page already derives a logoId per partner (lowercased, non-alphanumerics
# stripped), and that lands on the same value in all three languages —
# "لارك (Lark)" reduces to "lark" — so it is a safe lookup key.

# Pre-composed at the slot's own 3:1 by tools/make-partner-logo.sh — the source
# files carry heavy canvas padding (Lark's artwork fills only 643x184 of a
# 766x400 canvas), so scaling them by canvas height rendered the artwork at
# less than half the intended size.
PARTNER_LOGOS = {
    "oa-logo-lark": "/assets/img/partners/lark.png",
    "oa-logo-amap": "/assets/img/partners/amap.png",
}

OLD_PARTNER_MAP = ('partnerItems: t.partners.items.map(i => ({ title: i[0], body: i[1], '
                   'logoId: "oa-logo-" + i[0].toLowerCase().replace(/[^a-z0-9]/g, "") })),')
NEW_PARTNER_MAP = ('partnerItems: t.partners.items.map(i => { '
                   'var logoId = "oa-logo-" + i[0].toLowerCase().replace(/[^a-z0-9]/g, ""); '
                   'return { title: i[0], body: i[1], logoId: logoId, '
                   'logo: PARTNER_LOGOS[logoId] || "" }; }),')

LOGO_MARKUP = ('<div style="height:40px; display:flex; align-items:center;">'
               '<sc-if value="{{ p.logo }}">'
               '<img src="{{ p.logo }}" alt="{{ p.title }}" loading="lazy" '
               'width="120" height="40" '
               'style="height:40px; width:auto; border-radius:5px; display:block;">'
               '</sc-if></div>')


def fill_partner_logos(template):
    if OLD_PARTNER_MAP not in template:
        return template, False
    decl = "const PARTNER_LOGOS = " + json.dumps(PARTNER_LOGOS) + ";\n"
    at = template.find("class ")
    if at < 0:
        at = template.find("function ")
    template = template[:at] + decl + template[at:]
    template = template.replace(OLD_PARTNER_MAP, NEW_PARTNER_MAP, 1)
    slot = re.search(r'<div style="width:120px; height:40px;">\s*<image-slot[^>]*>\s*</image-slot>\s*</div>',
                     template)
    if not slot:
        sys.exit("partner logo slot markup changed — re-check the export before shipping")
    return template[:slot.start()] + LOGO_MARKUP + template[slot.end():], True



# Sections the company does not want shipped ----------------------------------
#
# Contact's "How to reach us" duplicated the three contact cards above it and
# offered a telephone support line, which OceanAstra does not run. Dropped at
# the company's instruction, along with its copy, so the claim is not sitting
# in the page source either. The office note lost its "or call ahead" for the
# same reason.

DROP_SECTIONS = {
    "contact/index.html": ["reach"],
}

# Copy the company corrected after the export was made. Each edit is applied to
# all three languages together — fixing one language alone leaves the versions
# saying different things.
COPY_EDITS = [
    # No telephone channel is offered, so the office note cannot invite a call.
    ('note: "到访请提前预约。烦请先来信或来电，以便我们安排相关同事在场。"',
     'note: "到访请提前预约。烦请先来信，以便我们安排相关同事在场。"'),
    ('note: "Visits are by appointment. Please write or call ahead so we can make sure the right people are available."',
     'note: "Visits are by appointment. Please email ahead so we can make sure the right people are available."'),
    ('note: "الزيارات بموعد مسبق. يُرجى المراسلة أو الاتصال قبل الحضور حتى نضمن وجود الأشخاص المعنيين."',
     'note: "الزيارات بموعد مسبق. يُرجى المراسلة قبل الحضور حتى نضمن وجود الأشخاص المعنيين."'),

    # Lark partner card: three-language support dropped from the offer.
    ("我们提供其在中东地区的落地、集成与三语支持。",
     "我们提供其在中东地区的落地、集成支持。"),
    ("We deliver its deployment, integration and three-language support across the region.",
     "We deliver its deployment and integration across the region."),
    ("ونتولّى نشرها وتكاملها ودعمها بثلاث لغات في المنطقة.",
     "ونتولّى نشرها وتكاملها في المنطقة."),

    # The same withdrawal, everywhere else the export promised it as a service.
    # Product capability is a separate claim and stays: Solutions still says the
    # systems ship Arabic/English/Chinese interfaces, which is about the software,
    # not about staffing a three-language support desk.
    ("从需求评估到租户搭建、数据迁移、培训与三语支持",
     "从需求评估到租户搭建、数据迁移、培训与支持"),
    ("From requirement assessment through tenant setup, migration, training and support in three languages",
     "From requirement assessment through tenant setup, migration, training and support"),
    ("من تقييم المتطلبات إلى تهيئة المستأجر وترحيل البيانات والتدريب والدعم بثلاث لغات",
     "من تقييم المتطلبات إلى تهيئة المستأجر وترحيل البيانات والتدريب والدعم"),

    ("我们为阿联酋与海湾地区的企业客户提供 AI 组织方案、行业管理方案与集成合作方案，并以英文、阿拉伯文、中文三种语言交付与支持。",
     "我们为阿联酋与海湾地区的企业客户提供 AI 组织方案、行业管理方案与集成合作方案。"),
    ("integration partnerships to enterprise clients across the UAE and the wider GCC, delivered and supported in English, Arabic and Chinese.",
     "integration partnerships to enterprise clients across the UAE and the wider GCC."),
    ("لعملائنا من المؤسسات في الإمارات ودول الخليج، وننفّذ وندعم بالعربية والإنجليزية والصينية.",
     "لعملائنا من المؤسسات في الإمارات ودول الخليج."),

    # The same sentence as content/i18n carries it, which names Greater China as
    # well. Whichever of the two the next export ships, the delivery-language
    # promise comes off.
    ("我们为阿联酋、海湾地区与大中华区的企业客户提供 AI 组织方案、行业管理方案与集成合作方案，并以英文、阿拉伯文、中文三种语言交付与支持。",
     "我们为阿联酋、海湾地区与大中华区的企业客户提供 AI 组织方案、行业管理方案与集成合作方案。"),
    ("across the UAE, the wider GCC and Greater China, delivered and supported in English, Arabic and Chinese.",
     "across the UAE, the wider GCC and Greater China."),
    ("ومنطقة الصين الكبرى، وننفّذ وندعم بالعربية والإنجليزية والصينية.",
     "ومنطقة الصين الكبرى."),

    ("指定的支持对接人、约定的响应时限和书面的升级路径——用英文、阿拉伯文还是中文，取决于您的团队在用哪种。",
     "指定的支持对接人、约定的响应时限和书面的升级路径。"),
    ("Named support contacts, agreed response targets and a documented escalation path — in English, Arabic or Chinese, whichever your team works in.",
     "Named support contacts, agreed response targets and a documented escalation path."),
    ("جهات اتصال معيّنة بالاسم، وأزمنة استجابة متفق عليها، ومسار تصعيد موثّق — بالعربية أو الإنجليزية أو الصينية، أيًّا كانت لغة عمل فريقكم.",
     "جهات اتصال معيّنة بالاسم، وأزمنة استجابة متفق عليها، ومسار تصعيد موثّق."),

    ("英文、阿拉伯文、中文一线技术支持", "一线技术支持"),
    ("First-line support in English, Arabic and Chinese", "First-line support"),
    ("الدعم من المستوى الأول بالعربية والإنجليزية والصينية", "الدعم من المستوى الأول"),

    # These two are entirely about language, so they are reworded rather than
    # deleted — dropping them would leave a hole in a four-up grid. The About
    # principle also loses "on the support line", which no longer exists.
    ("英文、阿拉伯文、中文——界面里、文档里、培训中和支持电话上都是。不是最后才翻译一遍，而是从一开始就这样构建。",
     "界面、文档与培训材料按您团队实际使用的语言来构建，不是最后才翻译一遍。"),
    ("English, Arabic and Chinese — in the interface, in the documentation, in training and on the support line. Not translated at the end, but built in from the start.",
     "The interface, the documentation and the training are built in the language your team actually works in, not translated at the end."),
    ("العربية والإنجليزية والصينية — في الواجهة، وفي التوثيق، وفي التدريب، وعلى خط الدعم. لا كترجمة تُضاف في النهاية، بل كأساس منذ البداية.",
     "الواجهة والتوثيق والتدريب مبنية باللغة التي يعمل بها فريقكم فعلًا، لا كترجمة تُضاف في النهاية."),

    ("英文、阿拉伯文、中文。我们不会要求您用第二语言去解释一个技术问题。",
     "我们会用您团队日常沟通的语言对接，不会要求您用第二语言去解释一个技术问题。"),
    ("English, Arabic and Chinese. You will not be asked to explain a technical problem in a second language.",
     "We work in the language your team uses day to day. You will not be asked to explain a technical problem in a second language."),
    ("العربية والإنجليزية والصينية. ولن يُطلب منك شرح مشكلة تقنية بلغة ثانية.",
     "نعمل باللغة التي يستخدمها فريقكم يوميًا. ولن يُطلب منك شرح مشكلة تقنية بلغة ثانية."),
]


def _cut_data_block(text, key):
    """Delete `key: { ... },` by matching braces so nested objects survive."""
    out, cut = text, 0
    while True:
        i = out.find(key + ": {")
        if i < 0:
            return out, cut
        depth, j = 0, out.find("{", i)
        for k in range(j, len(out)):
            if out[k] == "{":
                depth += 1
            elif out[k] == "}":
                depth -= 1
                if depth == 0:
                    end = k + 1
                    if out[end:end + 1] == ",":
                        end += 1
                    while out[end:end + 1] in (" ", "\n"):
                        end += 1
                    out, cut = out[:i] + out[end:], cut + 1
                    break
        else:
            return out, cut


def drop_sections(template, page):
    """Remove unwanted sections: the markup, then the copy behind it."""
    dropped = []
    for key in DROP_SECTIONS.get(page, []):
        anchor = template.find("{{ t.%s.heading }}" % key)
        if anchor < 0:
            continue
        start = template.rfind('<div style="border-top:1px solid #1A1F2E;', 0, anchor)
        nxt = template.find('<div style="border-top:1px solid #1A1F2E;', anchor)
        if start < 0 or nxt < 0:
            sys.exit(f"{page}: could not bound the '{key}' section — check the export markup")
        template = template[:start] + template[nxt:]
        template, _ = _cut_data_block(template, key)
        dropped.append(key)

    for old, new in COPY_EDITS:
        template = template.replace(old, new)
    return template, dropped



# Header logo hover ------------------------------------------------------------
#
# The export fades the whole lockup to opacity 0.62 on the homepage and gives
# the inner pages no hover at all. Fading reads as "disabled" on a dark ground,
# and it is the only hover in the design that weakens rather than brightens —
# everything else lifts to #F2F2F0 or picks up the brand violet.
#
# The nav links already own a good idiom: a wavy underline in #5B6CFF, which is
# the same wave that sits inside the mark. The logo now borrows it. Drawn on a
# pseudo-element so it cannot disturb the flex row, and keyed off the <a> so
# hovering the mark reveals it too.

BRAND_WAVE = (
    "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='18' height='7' "
    "viewBox='0 0 18 7'%3E%3Cpath d='M0 5.2 Q4.5 1.2 9 5.2 T18 5.2' fill='none' "
    "stroke='%235B6CFF' stroke-width='1.5'/%3E%3C/svg%3E\")"
)

BRAND_CSS = (
    "<style>"
    "[data-oa-brand] span{position:relative}"
    "[data-oa-brand] span::after{content:'';position:absolute;left:0;right:0;bottom:-7px;height:7px;"
    f"background-image:{BRAND_WAVE};background-repeat:repeat-x;background-position:left bottom;"
    "background-size:18px 7px;opacity:0;transition:opacity 200ms ease;pointer-events:none}"
    "[data-oa-brand]:hover span::after,[data-oa-brand]:focus-visible span::after{opacity:1}"
    "@media (prefers-reduced-motion:reduce){[data-oa-brand] span::after{transition:none}}"
    "</style>"
)


def brand_hover(template):
    """Swap the logo's fade for the nav's wavy underline, on every page."""
    template = template.replace(' style-hover="opacity:0.62;"', '')

    # the header lockup is the <a> wrapping the nav-scoped mark (clipPath w-nav)
    at = template.find("w-nav")
    if at < 0:
        return template, False
    start = template.rfind("<a ", 0, at)
    tag_end = template.find(">", start)
    if start < 0 or tag_end < 0:
        sys.exit("header logo markup changed — re-check the export before shipping")
    if "data-oa-brand" not in template[start:tag_end]:
        template = template[:tag_end] + ' data-oa-brand=""' + template[tag_end:]
    if "[data-oa-brand]" not in template:
        template = template.replace("</head>", BRAND_CSS + "</head>", 1)
    return template, True


def block(doc, kind):
    """Locate a <script type="__bundler/KIND"> payload."""
    return re.search(rf'(<script type="__bundler/{kind}">)(.*?)(</script>)', doc, re.S)


def put(doc, match, value):
    """Replace a payload, escaping </ so it cannot close its own script tag."""
    return doc[:match.start(2)] + json.dumps(value).replace("</", r"<\/") + doc[match.end(2):]


def main(export_dir):
    en = json.load(open(os.path.join(ROOT, "content/i18n/en.json"), encoding="utf8"))
    company = json.load(open(os.path.join(ROOT, "content/company.json"), encoding="utf8"))
    site = company["siteUrl"]

    os.chdir(ROOT)
    global OVERRIDES, overridden
    ov_path = "tools/image-overrides.json"
    OVERRIDES = {k: v for k, v in json.load(open(ov_path, encoding="utf8")).items()
                 if not k.startswith("_")} if os.path.exists(ov_path) else {}
    overridden = set()

    store, faces_written, total = {}, False, 0

    for page, key, route in PAGES:
        src = os.path.join(export_dir, "index.html" if page == "index.html" else page)
        if not os.path.exists(src):
            sys.exit(f"missing page in export: {src}")
        doc = open(src, encoding="utf8").read()

        for old, new in CLAIMS:
            doc = doc.replace(old, new)

        meta = seo_block(en[key]["title"], en[key]["description"], site + route)
        doc = doc.replace("<title>Bundled Page</title>", meta, 1)
        doc = doc.replace("<html>", '<html lang="en" dir="ltr">', 1)
        doc = doc.replace("</head>", LANG_SYNC + "\n</head>", 1)
        doc = doc.replace(
            '<meta name="theme-color"',
            f'<link rel="preload" as="style" href="/{FONT_CSS}">\n'
            f'<link rel="stylesheet" href="/{FONT_CSS}">\n<meta name="theme-color"', 1)

        man_m, tpl_m = block(doc, "manifest"), block(doc, "template")
        manifest = json.loads(man_m.group(2))
        template = json.loads(tpl_m.group(2))
        template = template.replace("<html><head>", '<html lang="en" dir="ltr"><head>\n' + meta, 1)
        template, dropped = drop_sections(template, page)
        template, wired = wire_up_loops(template, page)
        template, logos_in = fill_partner_logos(template)
        template, brand_fx = brand_hover(template)

        # --- move fonts and images out of the manifest -----------------------
        moved = {}
        for uuid, entry in list(manifest.items()):
            if entry.get("compressed"):      # the runtime's own JS stays inline
                continue
            ext = EXT.get(entry.get("mime", ""))
            if not ext:
                continue
            raw = base64.b64decode(entry["data"])
            digest = hashlib.sha256(raw).hexdigest()[:16]
            sub = "assets/fonts" if entry["mime"].startswith("font/") else "assets/img"

            # A hand-optimised replacement wins over the exported original, so
            # re-exporting cannot quietly reinstate a multi-megabyte image.
            override = OVERRIDES.get(digest)
            if override:
                rel = f"assets/img/{override['use']}"
                if not os.path.exists(rel):
                    sys.exit(f"override for {digest} names a missing file: {rel}")
                overridden.add(digest)
            else:
                rel = f"{sub}/{digest}{ext}"
                if rel not in store:
                    os.makedirs(sub, exist_ok=True)
                    open(rel, "wb").write(raw)
                    store[rel] = len(raw)

            moved[uuid] = "/" + rel
            del manifest[uuid]
        for uuid, url in moved.items():
            template = template.replace(uuid, url)

        # --- lift the shared @font-face rules out of every page ---------------
        faces = re.findall(r"@font-face\s*\{[^}]*\}\s*", template)
        if faces and not faces_written:
            open(FONT_CSS, "w", encoding="utf8").write(
                "".join(f.strip() + "\n" for f in faces))
            faces_written = True
        template = re.sub(r"@font-face\s*\{[^}]*\}\s*", "", template)
        template = template.replace(
            "</head>", f'<link rel="stylesheet" href="/{FONT_CSS}">\n</head>', 1)

        doc = put(doc, tpl_m, template)
        doc = put(doc, block(doc, "manifest"), manifest)

        os.makedirs(os.path.dirname(page) or ".", exist_ok=True)
        open(page, "w", encoding="utf8").write(doc)
        total += len(doc)
        note = f"   接回空循环 {len(wired)}" if wired else ""
        if logos_in: note += "   合作伙伴 logo 已填入"
        if dropped: note += f"   移除板块 {','.join(dropped)}"
        if brand_fx: note += "   logo hover 已换"
        print(f"  {page:<22} {len(doc)/1024:>6.0f} KB   资源外置 {len(moved):>3}{note}")

    urls = "".join(
        f"  <url>\n    <loc>{site}{r}</loc>\n    <changefreq>monthly</changefreq>\n"
        f'    <priority>{"1.0" if r == "/" else "0.7"}</priority>\n  </url>\n'
        for _, _, r in PAGES)
    open("sitemap.xml", "w", encoding="utf8").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")

    fonts = sum(v for k, v in store.items() if "fonts" in k)
    imgs = sum(v for k, v in store.items() if "img" in k)
    print(f"\n  HTML 合计 {total/1048576:.2f} MB")
    print(f"  字体 {len([k for k in store if 'fonts' in k])} 个 / {fonts/1048576:.2f} MB")
    print(f"  图片 {len([k for k in store if 'img' in k])} 个新增 / {imgs/1024:.0f} KB"
          f"，套用既有优化 {len(overridden)} 张")

    unused = [k for k in OVERRIDES if k not in overridden]
    if unused:
        print(f"\n  注意：{len(unused)} 条 override 未被用到，可能这张图已从设计中移除：")
        for k in unused:
            print(f"    {k} -> {OVERRIDES[k]['use']}")

    fresh = [k for k in store if "img" in k and store[k] > 400_000]
    if fresh:
        print("\n  以下新配图超过 400 KB，按 README 手工压缩后登记进 image-overrides.json：")
        for k in fresh:
            print(f"    {k}  {store[k]/1024:.0f} KB")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(os.path.abspath(sys.argv[1]))
