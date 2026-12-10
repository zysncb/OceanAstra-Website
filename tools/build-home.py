#!/usr/bin/env python3
"""
Build the home page, /, /zh/ and /ar/, as plain static pages (the December 2026 redesign).

    python3 tools/build-home.py

Run it after a change to content/home.json, then seo-inject.py and analytics.py, in that order (README).

Why the home is no longer a Design Canvas bundle. The redesign approved on 2026-12-07 was drawn outside Design
Canvas, so an export can no longer produce this page. It is generated here instead, the way
/faq/ and /lark/ already are: one real URL per language, every word in the response, no React from a CDN. The
other five pages (solutions, about, contact, privacy, terms) stay bundles.

Where everything comes from:
  - the copy: content/home.json, the bundle's DICT as it stood at 3f29531 (PR 3's approved copy), word for word;
  - the title and description: content/i18n/<lang>.json `home`, which seo-inject.py also reads;
  - the address, the map link and the e-mail addresses: content/home.json and content/company.json;
  - the layout: the approved design's build notes and its reference pages, matched box for box at 1440px and 390px
    in all three languages;
  - the hero's starfield and meteor: the bundle's own code at 3f29531, unchanged (STARS, METEOR_JS below);
  - what the boards don't draw is kept as the bundle had it: the links and where they open, the header's progress
    line, the phone menu below 900px, the scroll reveals, the section anchors and the hover states.

Manrope 700 (the Invobay wordmark in card 02, as invobay.com draws it) is self-hosted from @fontsource/manrope 5.3.0
(OFL-1.1), the Latin subset, declared in this page's own <style> rather than assets/fonts/fonts.css, which
prepare-export.py rebuilds from an export; no request goes to Google Fonts.
"""

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOME = json.loads((ROOT / "content/home.json").read_text(encoding="utf-8"))
I18N = {c: json.loads((ROOT / f"content/i18n/{c}.json").read_text(encoding="utf-8")) for c in ("en", "zh", "ar")}
CO = json.loads((ROOT / "content/company.json").read_text(encoding="utf-8"))
LANGS = ("en", "zh", "ar")
LABEL = {"en": "EN", "zh": "中文", "ar": "عربي"}
HTML_LANG = {"en": "en", "zh": "zh-Hans", "ar": "ar"}

IMG_BAND = ("/assets/img/734d2017ee925be1.jpg", 2000, 1083)
IMG_ABOUT = ("/assets/img/7db606033f1ada0d.jpg", 1400, 933)
CREDIT_BAND = ("Photo by Rostyslav Savchyn on Unsplash", "https://unsplash.com/@sorm")
CREDIT_ABOUT = ("Photo by Ijaz Rafi on Unsplash", "https://unsplash.com/@ijazrafi")
LARK = ("/assets/img/partners/lark-rev.png", 643, 184)
MANROPE = "/assets/fonts/d2a12c85a831e4b5.woff2"  # @fontsource/manrope 5.3.0, manrope-latin-700-normal.woff2
MANROPE_RANGE = ("U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,"
                 "U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD")
AMAP = ("/assets/img/partners/amap-rev.png", 754, 252)

# The hrefs the bundle gave these links (relative, so /zh/ and /ar/ stay in their language).
NAV_HREFS = ["#top", "solutions/", "about/", "contact/"]
FOOTER_SOL_HREFS = ["solutions/", "solutions/", "solutions/"]
FOOTER_CO_HREFS = ["about/", "#partners", "contact/"]

e = lambda s: html.escape(s, quote=False)
a = lambda s: html.escape(s, quote=True)


def oa_mark(size, clip):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 120 120" fill="none" aria-hidden="true">'
            f'<defs><clipPath id="{clip}"><circle cx="60" cy="60" r="42"/></clipPath></defs><g clip-path="url(#{clip})">'
            '<path d="M 8 70.4 Q 28 56.4 48 70.4 T 88 70.4 T 128 70.4" stroke="#5B6CFF" stroke-width="9" fill="none"/>'
            '<circle cx="70.4" cy="46" r="6" fill="#F2F2F0"/></g>'
            '<circle cx="60" cy="60" r="46" stroke="#F2F2F0" stroke-width="8" fill="none"/></svg>')


def invobay_mark(size):
    # Invobay's mark reversed for dark grounds, as invobay.com's header draws it: white, the fold #8FB0FF
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 48 48" aria-hidden="true"><path d="M9 10h4l3 3v25H9z" fill="#FFFFFF"/>'
            '<path d="M13 10l3 3h-3z" fill="#8FB0FF"/><path d="M22 38V10l14 28V10" fill="none" stroke="#FFFFFF" '
            'stroke-width="6" stroke-linecap="square"/></svg>')


# The three line marks, as the approved design draws them: one construction, no words, no third-party logo.
MARK_01 = ('<svg class="lm" viewBox="0 0 120 120" aria-hidden="true">'
           '<rect x="14" y="22" width="40" height="34" rx="9" fill="none" stroke="#F2F2F0" stroke-width="5"/>'
           '<rect x="62" y="22" width="40" height="34" rx="9" fill="#5B6CFF"/>'
           '<rect x="14" y="64" width="40" height="34" rx="9" fill="none" stroke="#F2F2F0" stroke-width="5"/>'
           '<rect x="62" y="64" width="40" height="34" rx="9" fill="none" stroke="#F2F2F0" stroke-width="5"/>'
           '<path d="M104 2l3.6 8.4L116 14l-8.4 3.6L104 26l-3.6-8.4L92 14l8.4-3.6z" fill="#C3C9FF"/></svg>')
MARK_02 = ('<svg class="lm" viewBox="0 0 120 120" aria-hidden="true">'
           '<rect x="14" y="70" width="88" height="22" rx="8" fill="none" stroke="#F2F2F0" stroke-width="5"/>'
           '<rect x="14" y="42" width="88" height="22" rx="8" fill="none" stroke="#F2F2F0" stroke-width="5"/>'
           '<rect x="14" y="14" width="64" height="22" rx="8" fill="#5B6CFF"/>'
           '<path d="M98 6l3.6 8.4L110 18l-8.4 3.6L98 30l-3.6-8.4L86 18l8.4-3.6z" fill="#C3C9FF"/></svg>')
MARK_03 = ('<svg class="lm" viewBox="0 0 120 120" aria-hidden="true">'
           '<circle cx="46" cy="60" r="28" fill="none" stroke="#F2F2F0" stroke-width="5"/>'
           '<circle cx="74" cy="60" r="28" fill="none" stroke="#5B6CFF" stroke-width="5"/>'
           '<circle cx="18" cy="60" r="6" fill="#F2F2F0"/><circle cx="102" cy="60" r="6" fill="#8B98FF"/>'
           '<circle cx="60" cy="36" r="5" fill="#F2F2F0"/><circle cx="60" cy="84" r="5" fill="#F2F2F0"/></svg>')

# The bundle's starfield at 3f29531, the same in all three languages (physical top/left, never mirrored), and its
# one meteor slot, which METEOR_JS fills.
STARS = '''<span data-twinkle="" style="position:absolute; top:18%; left:41%; width:3px; height:3px; border-radius:50%; background:#F2F2F0; animation-delay:0s;"></span>
<span data-twinkle="" style="position:absolute; top:47%; left:76%; width:2px; height:2px; border-radius:50%; background:#F2F2F0; animation-delay:1.4s; animation-duration:7s;"></span>
<span data-twinkle="" style="position:absolute; top:66%; left:9%; width:2px; height:2px; border-radius:50%; background:#F2F2F0; animation-delay:2.9s; animation-duration:6.2s;"></span>
<span data-twinkle="" style="position:absolute; top:30%; left:60%; width:3px; height:3px; border-radius:50%; background:#5B6CFF; animation-delay:3.8s; animation-duration:8s;"></span>
<span data-twinkle="" style="position:absolute; top:79%; left:58%; width:2px; height:2px; border-radius:50%; background:#F2F2F0; animation-delay:5.1s; animation-duration:5.2s;"></span>
<span data-twinkle="" style="position:absolute; top:13%; left:88%; width:3px; height:3px; border-radius:50%; background:#F2F2F0; animation-delay:0.7s; animation-duration:4.6s;"></span>
<span data-twinkle="" style="position:absolute; top:55%; left:34%; width:2px; height:2px; border-radius:50%; background:#F2F2F0; animation-delay:2.2s; animation-duration:3.6s;"></span>
<span data-twinkle="" style="position:absolute; top:36%; left:16%; width:2px; height:2px; border-radius:50%; background:#F2F2F0; animation-delay:3.3s; animation-duration:5.8s;"></span>
<span data-twinkle="" style="position:absolute; top:88%; left:26%; width:2px; height:2px; border-radius:50%; background:#5B6CFF; animation-delay:4.4s; animation-duration:6.4s;"></span>
<span data-twinkle="" style="position:absolute; top:24%; left:53%; width:2px; height:2px; border-radius:50%; background:#F2F2F0; animation-delay:1.9s; animation-duration:4.2s;"></span>'''
METEOR_SLOT = ('<span data-meteor="" style="position:absolute; top:0; left:0; width:0; height:1px; opacity:0; '
               'transform-origin:left center; pointer-events:none;"></span>')

# The bundle's startMeteors / spawnMeteor at 3f29531, unchanged in timing, ranges and the reduced-motion guard: the
# first meteor 2–6 s after load, 9.2 s of travel, then 5–30 s apart; none under prefers-reduced-motion: reduce.
METEOR_JS = r'''(function () {
  var el = document.querySelector("[data-meteor]");
  if (!el) return;
  if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  var anim = null;
  function spawnMeteor() {
    var travelMs = 9200;
    var rnd = function (a, b) { return a + Math.random() * (b - a); };
    var ang = rnd(12, 40);
    var len = Math.round(rnd(90, 180));
    var cool = Math.random() < 0.3;
    var head = cool ? "rgba(155,167,255," : "rgba(242,242,240,";
    el.style.top = rnd(4, 74).toFixed(1) + "%";
    el.style.left = rnd(2, 70).toFixed(1) + "%";
    el.style.width = len + "px";
    el.style.background =
      "linear-gradient(to right, rgba(242,242,240,0) 0%, " + head + rnd(0.34, 0.55).toFixed(2) + ") 60%, " +
      head + rnd(0.78, 0.98).toFixed(2) + ") 100%)";
    var tf = function (d) { return "rotate(" + ang.toFixed(1) + "deg) translate3d(" + d + "px,0,0)"; };
    if (anim) anim.cancel();
    if (el.animate) {
      anim = el.animate(
        [
          { opacity: 0, transform: tf(-180), offset: 0 },
          { opacity: 0.85, transform: tf(-92), offset: 0.125 },
          { opacity: 0.85, transform: tf(258), offset: 0.625 },
          { opacity: 0, transform: tf(520), offset: 1 }
        ],
        { duration: travelMs, easing: "linear", fill: "forwards" }
      );
      anim.onfinish = function () { el.style.opacity = "0"; };
    }
    setTimeout(spawnMeteor, travelMs + 5000 + Math.random() * 25000);
  }
  setTimeout(spawnMeteor, 2000 + Math.random() * 4000);
})();'''

# The header: the phone menu below 900px (the bundle's isMobile), and the language links keep the query and the
# fragment, as the bundle's localeHref did.
HEADER_JS = r'''(function () {
  var btn = document.querySelector("[data-menu]");
  var panel = document.getElementById("menu");
  function close() { panel.hidden = true; btn.setAttribute("aria-expanded", "false"); }
  btn.addEventListener("click", function () {
    var open = panel.hidden;
    panel.hidden = !open;
    btn.setAttribute("aria-expanded", open ? "true" : "false");
  });
  panel.addEventListener("click", function (ev) { if (ev.target.closest("a")) close(); });
  window.matchMedia("(min-width: 900px)").addEventListener("change", function (m) { if (m.matches) close(); });
  document.querySelectorAll("[data-lang]").forEach(function (link) {
    link.addEventListener("click", function () {
      link.href = link.getAttribute("data-lang") + location.search + location.hash;
    });
  });
})();'''

# Per-script type (build notes): Latin keeps the board's sizes; Han and Arabic step down and open the leading.
SZ = {
    "en": dict(h1=84, h1lh=1.02, h1ls="-.035em", h2=52, h2lh=1.08, end=64, h3=26, hls="-.02em", lab="mono"),
    "zh": dict(h1=72, h1lh=1.2, h1ls="0", h2=46, h2lh=1.25, end=56, h3=26, hls="0", lab="plain"),
    "ar": dict(h1=64, h1lh=1.45, h1ls="0", h2=44, h2lh=1.45, end=52, h3=24, hls="0", lab="plain"),
}
FONT = {"en": "Archivo,'Noto Sans SC',sans-serif", "zh": "Archivo,'Noto Sans SC',sans-serif",
        "ar": "'Noto Kufi Arabic',Archivo,sans-serif"}
WAVE = ("url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='18' height='7' viewBox='0 0 18 7'%3E"
        "%3Cpath d='M0 5.2 Q4.5 1.2 9 5.2 T18 5.2' fill='none' stroke='%235B6CFF' stroke-width='1.5'/%3E%3C/svg%3E\")")


def fluid(phone, desk):
    # The board's desktop size from 1280px up and its phone size at 390px, scaled in between.
    return f"clamp({phone}px,{desk / 12.8:.3f}vw,{desk}px)"


def css(lang):
    s = SZ[lang]
    rtl = lang == "ar"
    fwd = "←" if rtl else "→"
    lab = ("font-family:'JetBrains Mono',monospace;font-size:11.5px;letter-spacing:.12em;text-transform:uppercase"
           if s["lab"] == "mono" else "font-size:14px;letter-spacing:0;font-weight:500")
    return f'''
@font-face{{font-family:'Manrope';font-style:normal;font-weight:700;font-display:swap;src:url("{MANROPE}") format('woff2');unicode-range:{MANROPE_RANGE}}}
*{{box-sizing:border-box}}
html{{background:#07090F}}
body{{margin:0;background:#07090F;color:#F2F2F0;font-family:{FONT[lang]};-webkit-font-smoothing:antialiased;overflow-x:hidden}}
a{{color:inherit;text-decoration:none}}
::selection{{background:#5B6CFF;color:#07090F}}
img,svg{{display:block}}
.w{{max-width:1280px;margin:0 auto;padding:0 64px}}
.lab{{display:flex;align-items:center;gap:12px;color:#8B98FF;{lab}}}.lab:before{{content:"";width:24px;height:1px;background:#5B6CFF;flex:none}}
h1,h2,h3{{margin:0;font-family:{FONT[lang]};font-weight:700;letter-spacing:{s["hls"]}}}
p{{margin:0}}
header{{position:sticky;top:0;z-index:60;background:rgba(7,9,15,.82);-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);border-bottom:1px solid #141A28}}
header .w{{display:flex;align-items:center;justify-content:space-between;gap:28px;height:72px}}
.brand{{display:flex;align-items:center;gap:10px;font-family:'Space Grotesk','Noto Sans SC',sans-serif;font-weight:700;font-size:17px;letter-spacing:-.03em;flex:none}}
.brand span{{position:relative}}.brand span:after{{content:"";position:absolute;left:0;right:0;bottom:-7px;height:7px;background-image:{WAVE};background-repeat:repeat-x;background-size:18px 7px;opacity:0;transition:opacity 200ms ease;pointer-events:none}}
.brand:hover span:after,.brand:focus-visible span:after{{opacity:1}}
nav{{display:flex;gap:36px;font-size:14px;color:#9AA3B8}}
nav a{{display:inline-block;padding:9px 0;background-repeat:repeat-x;background-position:left bottom;background-size:18px 7px;transition:color 200ms ease}}
nav a[aria-current],nav a:hover{{color:#F2F2F0}}nav a:hover{{background-image:{WAVE}}}
.end-h{{display:flex;align-items:center;gap:16px;flex:none}}
.langs{{display:flex;gap:2px;border:1px solid #262D42;border-radius:999px;padding:3px}}
.lang{{box-sizing:border-box;display:inline-flex;align-items:center;justify-content:center;height:24px;padding:0 10px;line-height:1;font-family:'JetBrains Mono','Noto Sans SC',monospace;font-size:10.5px;border-radius:999px;color:#8A93A8;transition:background 200ms ease,color 200ms ease}}
.lang:hover{{background:#161C2E;color:#F2F2F0}}.lang[aria-current],.lang[aria-current]:hover{{background:#F2F2F0;color:#07090F}}
.lang.ar{{font-family:'Noto Kufi Arabic',sans-serif;padding-bottom:5.5px}}
.burger{{display:none;flex-direction:column;justify-content:space-between;width:26px;height:28px;padding:8px 2px;margin:-8px -2px;background:none;border:0;cursor:pointer;box-sizing:border-box}}.burger span{{display:block;width:22px;height:1.5px;background:#F2F2F0}}
#menu{{border-top:1px solid #1A1F2E;padding:12px 22px 26px;display:flex;flex-direction:column;background:#07090F}}#menu[hidden]{{display:none}}
#menu a{{font-size:19px;padding:15px 0;border-bottom:1px solid #12172E}}#menu a.c{{margin-top:18px;text-align:center;font-size:15px;color:#07090F;background:#F2F2F0;border:0;padding:17px;border-radius:999px}}
.prog{{position:absolute;inset-inline:0;bottom:-1px;height:2px;background:#5B6CFF;transform:scaleX(0);transform-origin:left center;pointer-events:none}}
@keyframes om-reveal{{from{{opacity:0;transform:translateY(30px)}}to{{opacity:1;transform:none}}}}
@keyframes om-reveal-soft{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes om-progress{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
@keyframes om-starfield{{from{{transform:translate3d(0,0,0)}}to{{transform:translate3d(-18px,10px,0)}}}}
@keyframes om-twinkle{{0%,100%{{opacity:0.06;transform:scale(0.55);box-shadow:0 0 0 rgba(242,242,240,0)}}50%{{opacity:1;transform:scale(1.7);box-shadow:0 0 10px rgba(242,242,240,0.75)}}}}
@media (prefers-reduced-motion:no-preference){{
 [data-starfield]{{animation:om-starfield 72s ease-in-out infinite alternate}}[data-twinkle]{{animation:om-twinkle 4s ease-in-out infinite}}
 [data-reveal]{{animation:om-reveal linear both;animation-timeline:view();animation-range:entry 4% cover 24%}}
 [data-reveal-soft]{{animation:om-reveal-soft linear both;animation-timeline:view();animation-range:entry 2% cover 20%}}
 [data-progress]{{animation:om-progress linear both;animation-timeline:scroll(root)}}
}}
@media (prefers-reduced-motion:reduce){{.brand span:after{{transition:none}}}}
.hero{{position:relative;overflow:hidden;padding:150px 0 0}}
[data-starfield]{{position:absolute;inset:0;pointer-events:none;will-change:transform;z-index:0}}
.hero:before{{content:"";position:absolute;z-index:1;inset-block-start:-20%;inset-inline-end:-10%;width:900px;height:900px;background:radial-gradient(closest-side,rgba(91,108,255,.28),rgba(91,108,255,0));pointer-events:none}}
.hero .w{{position:relative;z-index:2}}
.hero h1{{font-size:{fluid(round(s["h1"] * 0.52), s["h1"])};line-height:{s["h1lh"]};max-width:14em;margin-top:28px;letter-spacing:{s["h1ls"]}}}
.hero .lead{{font-size:20px;line-height:1.65;color:#9AA3B8;max-width:40em;margin-top:32px}}
.cta{{display:flex;flex-wrap:wrap;gap:14px;margin-top:44px}}
.btn{{display:inline-flex;align-items:center;justify-content:center;gap:10px;height:52px;padding:0 26px;border-radius:999px;font-size:15px;transition:background 200ms ease,border-color 200ms ease,color 200ms ease}}
.btn.pri{{background:#F2F2F0;color:#07090F}}.btn.pri:hover{{background:#FFFFFF}}.btn.pri:after{{content:"{fwd}"}}
.btn.sec{{border:1px solid #39415A;color:#F2F2F0}}.btn.sec:hover{{border-color:#8B98FF}}
.band{{margin-top:96px;border-radius:24px;overflow:hidden;position:relative;height:440px}}
.band img{{width:100%;height:100%;object-fit:cover}}
.band:after{{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(7,9,15,0) 40%,rgba(7,9,15,.85));pointer-events:none}}
.credit{{position:absolute;z-index:2;font-family:Archivo,sans-serif;font-size:11px;color:#C3C9D6;background:rgba(7,9,15,.55);padding:4px 8px;border-radius:6px}}.credit:hover{{color:#F2F2F0}}
.band .credit{{inset-inline-end:16px;top:16px}}
.facts{{position:absolute;z-index:2;inset-inline:0;bottom:0;display:grid;grid-template-columns:repeat(3,1fr);padding:0 40px 34px}}
.facts div{{display:flex;flex-direction:column;gap:10px;padding-inline-start:20px;border-inline-start:1px solid rgba(242,242,240,.25)}}
.facts .k{{font-size:12.5px;color:#AEB6C8}}.facts b{{font-weight:400;font-size:24px}}
.s{{padding:140px 0}}
.s.alt{{background:#0B0E17;border-top:1px solid #141A28;border-bottom:1px solid #141A28}}
.head{{display:flex;flex-direction:column;gap:20px;max-width:780px}}
.head h2{{font-size:{fluid(round(s["h2"] * 0.66), s["h2"])};line-height:{s["h2lh"]}}}
.head p{{font-size:17px;line-height:1.75;color:#9AA3B8}}
.beliefs{{display:grid;grid-template-columns:1fr 1fr;gap:72px;margin-top:72px}}
.belief{{display:flex;flex-direction:column;gap:18px;padding-top:28px;border-top:1px solid #262D42}}
.belief h3{{font-size:30px;line-height:1.3;font-weight:600}}.belief p{{font-size:16px;line-height:1.8;color:#8A93A8}}
.plates{{display:grid;grid-template-columns:1fr 1fr;gap:28px;margin-top:64px}}
.plate{{border:1px solid #1A1F2E;border-radius:20px;overflow:hidden;background:#0B0E17}}
.plate .logo{{height:200px;background:#0F1320;border-bottom:1px solid #1A1F2E;display:flex;align-items:center;justify-content:center}}
.plate .logo img{{height:56px;width:auto}}.plate .logo img.am{{height:72px}}
.plate p{{padding:28px 32px 32px;font-size:15.5px;line-height:1.75;color:#9AA3B8}}
.pfoot{{display:flex;justify-content:space-between;align-items:center;gap:40px;margin-top:36px}}
.pfoot p{{font-size:12.5px;line-height:1.75;color:#6B7489;max-width:46em}}.pfoot .btn{{flex:none}}
.about{{display:grid;grid-template-columns:1.1fr .9fr;gap:96px;align-items:center}}
.about .txt{{display:flex;flex-direction:column;gap:22px}}.about .txt p{{font-size:16.5px;line-height:1.8;color:#9AA3B8}}
.ul{{font-size:14px;color:#F2F2F0;border-bottom:1px solid #5B6CFF;padding-bottom:4px;align-self:flex-start}}.ul:hover{{color:#8B98FF}}
.photo{{position:relative;border-radius:24px;overflow:hidden;aspect-ratio:4/5}}
.photo img{{width:100%;height:100%;object-fit:cover}}.photo .credit{{inset-inline-start:14px;bottom:14px}}
.lines{{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;margin-top:72px;align-items:stretch}}
.line{{display:flex;flex-direction:column;border:1px solid #1A1F2E;border-radius:20px;overflow:hidden;background:#0B0E17}}
.line .vis{{min-height:236px;display:flex;flex-direction:column;justify-content:space-between;gap:20px;padding:26px 30px 28px;background:radial-gradient(120% 140% at {"100%" if rtl else "0%"} 0%,#252C6B 0%,#151A40 40%,#0D1028 100%);border-bottom:1px solid #1A1F2E}}
.vis-top{{display:flex;justify-content:space-between;align-items:flex-start}}
.lm{{width:64px;height:64px}}
.num{{font-family:'JetBrains Mono',monospace;font-size:12px;color:#C3C9FF}}
.line h3{{font-size:{s["h3"]}px;line-height:1.3}}
.line .body{{display:flex;flex-direction:column;gap:16px;padding:30px 30px 34px;flex:1}}
.tag{{align-self:flex-start;font-size:12px;color:#9AA3B8;border:1px solid #39415A;border-radius:999px;padding:3px 11px}}
.line .lede{{font-size:15.5px;line-height:1.7;color:#C3C9D6}}
.line ul{{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:12px}}
.line li{{position:relative;padding-inline-start:20px;font-size:14.5px;line-height:1.7;color:#8A93A8}}
.line li:before{{content:"";position:absolute;inset-inline-start:0;top:.85em;width:10px;height:1px;background:#5B6CFF}}
.more{{margin-top:auto;padding-top:8px;font-size:14px;color:#8B98FF}}.more:after{{content:" {fwd}"}}.more:hover{{color:#C3C9FF}}
.prod{{margin-top:8px;display:flex;flex-direction:column;gap:16px;padding:24px 24px 26px;border:1px solid rgba(47,102,242,.42);border-radius:16px;background:linear-gradient(180deg,rgba(31,79,216,.16),rgba(31,79,216,.05))}}
.ivw{{display:inline-flex;align-items:center;gap:9px;color:#FFFFFF}}.ivw span{{font-family:Manrope,Archivo,sans-serif;font-size:24px;font-weight:700;letter-spacing:-.03em;line-height:1}}
.prod p{{font-size:14.5px;line-height:1.7;color:#C3C9D6}}
.pbtn{{align-self:flex-start;display:inline-flex;align-items:center;gap:8px;height:44px;padding:0 20px;border-radius:999px;background:#1F4FD8;color:#FFFFFF;font-size:14px;font-weight:500;transition:background 200ms ease}}.pbtn:hover{{background:#2F66F2}}.pbtn:after{{content:"{fwd}"}}
.offer{{display:flex;flex-direction:column;align-items:flex-start;gap:10px}}.offer[hidden]{{display:none}}.ofr{{align-self:stretch}}
.oterms{{font-size:13px;color:#FF9A7A;border-bottom:1px solid rgba(255,154,122,.45);white-space:nowrap}}.oterms:after{{content:" {fwd}"}}.oterms:hover{{color:#FFC2AE}}
.steps{{display:grid;grid-template-columns:repeat(4,1fr);margin-top:72px;border-top:1px solid #262D42}}
.step{{display:flex;flex-direction:column;gap:14px;padding-block-start:36px;padding-inline-end:32px}}
.step .n{{font-family:'Space Grotesk',sans-serif;font-weight:700;font-size:56px;line-height:1;color:#1F2647;-webkit-text-stroke:1px #5B6CFF}}
.step h3{{font-size:21px}}.step p{{font-size:14.5px;line-height:1.75;color:#8A93A8}}
.end{{padding:150px 0 120px;background:radial-gradient(70% 90% at 50% 0%,rgba(91,108,255,.22),rgba(91,108,255,0)),#0B0E17;border-top:1px solid #141A28;text-align:center}}
.end h2{{font-size:{fluid(round(s["end"] * 0.6), s["end"])};line-height:{max(1.05, s["h2lh"])};letter-spacing:{"-.03em" if lang == "en" else "0"};max-width:14em;margin:0 auto}}
.end .lead{{font-size:18px;line-height:1.75;color:#9AA3B8;max-width:40em;margin:28px auto 0}}
.end .cta{{justify-content:center}}
.mails{{display:grid;grid-template-columns:repeat(3,1fr);gap:20px;margin-top:88px;text-align:start}}
.mail{{display:flex;flex-direction:column;gap:12px;padding:28px;border:1px solid #1A1F2E;border-radius:18px;background:rgba(7,9,15,.6)}}
.mail .k{{font-size:13px;color:#8B98FF;font-weight:500}}.mail p{{font-size:14px;line-height:1.7;color:#8A93A8;flex:1}}
code{{font-family:'JetBrains Mono',monospace;font-size:13px}}
.mail a,.fc a{{direction:ltr;unicode-bidi:isolate;align-self:flex-start;font-family:'JetBrains Mono',monospace;font-size:13px}}.mail a:hover code,.fc a:hover code{{color:#F2F2F0}}[dir=rtl] .mail a{{align-self:flex-end}}
footer{{border-top:1px solid #141A28;padding:80px 0 40px}}
.fg{{display:grid;grid-template-columns:1.4fr 1fr .8fr 1.2fr;gap:48px}}
.fg .col{{display:flex;flex-direction:column;gap:12px;font-size:13.5px;color:#8A93A8;align-items:flex-start}}
.fg .col a:hover{{color:#F2F2F0}}
.fg .col .h{{font-size:12px;color:#6B7489;margin-bottom:6px;letter-spacing:{".08em" if lang == "en" else "0"}}}
.fg .col a.ivf{{display:inline-flex;align-items:center;gap:8px;color:#F2F2F0;font-weight:600}}.fg .col a.ivf svg{{flex:none}}
.tagline{{color:#9AA3B8;font-size:14.5px;line-height:1.6;max-width:18em}}.reg{{font-size:12.5px;color:#6B7489}}.small{{font-size:12.5px;color:#6B7489;line-height:1.6}}
.fc{{display:flex;flex-direction:column;gap:3px}}.fc span{{font-size:11.5px;color:#6B7489}}.fc code{{color:#AEB6C8}}
.map{{font-size:12.5px;color:#8B98FF}}
.fb{{display:flex;justify-content:space-between;gap:24px;margin-top:64px;padding-top:24px;border-top:1px solid #141A28;font-size:12.5px;color:#6B7489}}
.fb .l,.fb .r{{display:flex;gap:24px}}.fb a:hover{{color:#F2F2F0}}
@media (max-width:1239px){{.steps{{grid-template-columns:repeat(2,1fr)}}.step{{padding-block-end:36px}}}}
@media (max-width:1100px){{.w{{padding:0 40px}}.fg{{grid-template-columns:1fr 1fr}}}}
@media (max-width:1039px){{.lines{{grid-template-columns:1fr}}.line .vis{{min-height:0;gap:28px}}.about{{gap:56px}}}}
@media (max-width:899px){{nav{{display:none}}.burger{{display:flex}}.mails{{grid-template-columns:1fr}}.pfoot{{flex-direction:column;align-items:flex-start}}}}
@media (max-width:700px){{
 .w{{padding:0 22px}} header .w{{height:60px;gap:0}} .end-h{{gap:0;margin-inline-start:auto}} .langs{{margin-inline-end:16px}}
 .hero{{padding:72px 0 0}}.hero .lead{{font-size:17px;margin-top:22px}}
 .cta{{flex-direction:column;align-items:stretch;margin-top:32px}}
 .band{{height:auto;margin-top:56px;border-radius:18px;display:flex;flex-direction:column}}.band img{{height:220px}}.band:after{{display:none}}
 .facts{{position:static;grid-template-columns:1fr;gap:18px;padding:24px 20px;background:#0B0E17}}.facts b{{font-size:20px}}
 .s{{padding:88px 0}}.head p{{font-size:16px}}
 .beliefs,.plates,.about,.lines,.mails,.fg{{grid-template-columns:1fr;gap:24px}}
 .beliefs{{margin-top:44px;gap:40px}}.belief h3{{font-size:24px}}
 .plate .logo{{height:140px}}.plate .logo img{{height:44px}}.plate .logo img.am{{height:56px}}
 .about{{gap:44px}}.lines{{margin-top:44px}}.lm{{width:56px;height:56px}}
 .steps{{grid-template-columns:1fr;margin-top:44px}}.step{{padding:28px 0;border-bottom:1px solid #1A1F2E}}.step .n{{font-size:44px}}
 .end{{padding:96px 0 80px}}.end .lead{{font-size:16px}}.mails{{margin-top:56px}}
 .fb{{flex-direction:column;gap:16px}}.fb .l{{flex-direction:column;gap:6px}}
}}
'''


# Card 02's Early Bird Offer: hidden in the page, shown and drawn by tools/offer.js only while Invobay's campaign read
# gives an open offer period. The words are content/home.json's work.offer; "Offer terms" is a real link, outside the
# drawing, to the terms on invobay.com in the same language.
CAMPAIGN = "https://saas.invobay.com/api/portal/v1/campaign"
OFFER_JS = (ROOT / "tools/offer.js").read_text(encoding="utf-8")


def offer(w):
    words = {k: w[k] for k in ("label", "pill", "days", "hero", "sentence", "months")}
    return (f'<div class="offer" data-offer-box="" hidden><div class="ofr" data-offer="{a(json.dumps(words, ensure_ascii=False))}" '
            f'data-src="{a(CAMPAIGN)}"></div><a class="oterms" href="{a(w["termsHref"])}" target="_blank" rel="noopener">'
            f'{e(w["terms"])}</a></div>')


def build(lang):
    t = HOME[lang]
    rtl = lang == "ar"
    meta = I18N[lang]["home"]
    brand = "越海星辰" if lang == "zh" else "OceanAstra"
    ln = t["work"]["lines"]
    assert len(ln) == 3 and "Invobay" in ln[1]["points"][0], "line 02's first point is Invobay's"

    nav = "".join(f'<a href="{a(h)}"{" aria-current=\"page\"" if i == 0 else ""}>{e(lbl)}</a>'
                  for i, (lbl, h) in enumerate(zip(t["nav"], NAV_HREFS)))
    langs = "".join(
        f'<a class="lang {c}" href="{"/" if c == "en" else f"/{c}/"}" data-lang="{"/" if c == "en" else f"/{c}/"}" '
        f'hreflang="{HTML_LANG[c]}" lang="{HTML_LANG[c]}"{" aria-current=\"true\"" if c == lang else ""}>{LABEL[c]}</a>'
        for c in LANGS)
    menu = ("".join(f'<a href="{a(h)}">{e(lbl)}</a>' for lbl, h in zip(t["nav"], NAV_HREFS))
            + f'<a class="c" href="#contact">{e(t["common"]["contactUs"])}</a>')

    creds = "".join(f'<div><span class="k">{e(k)}</span><b>{e(v)}</b></div>' for k, v in t["hero"]["creds"])
    beliefs = "".join(f'<div class="belief"><h3>{e(h)}</h3><p>{e(p)}</p></div>' for h, p in t["believe"]["items"])
    (lark_name, lark_text), (amap_name, amap_text) = t["partners"]["items"]

    def card(i, mark, body):
        return (f'<article class="line"><div class="vis"><div class="vis-top"><span class="num">0{i}</span>{mark}</div>'
                f'<h3>{e(ln[i - 1]["title"])}</h3></div><div class="body">{body}</div></article>')

    def points(ps):
        return "<ul>" + "".join(f"<li>{e(p)}</li>" for p in ps) + "</ul>"

    l1 = ln[0]
    body1 = ((f'<span class="tag">{e(l1["tag"])}</span>' if l1["tag"] else "")
             + (f'<p class="lede">{e(l1["summary"])}</p>' if l1["summary"] else "") + points(l1["points"])
             + f'<a class="more" href="{a(l1["link"])}" target="_blank" rel="noopener">{e(l1["linkLabel"])}</a>')
    l2 = ln[1]
    body2 = (points(l2["points"][1:])
             + f'<div class="prod"><span class="ivw" dir="ltr">{invobay_mark(28)}<span>invobay</span></span>'
             f'<p>{e(l2["points"][0])}</p>' + offer(t["work"]["offer"]) +
             f'<a class="pbtn" href="{a(l2["link"])}" target="_blank" rel="noopener">{e(l2["linkLabel"])}</a></div>')
    l3 = ln[2]
    body3 = (f'<p class="lede">{e(l3["summary"])}</p>' if l3["summary"] else "") + points(l3["points"])
    lines = card(1, MARK_01, body1) + card(2, MARK_02, body2) + card(3, MARK_03, body3)

    steps = "".join(f'<div class="step"><span class="n">0{i}</span><h3>{e(h)}</h3><p>{e(p)}</p></div>'
                    for i, (h, p) in enumerate(t["how"]["steps"], 1))
    mails = "".join(f'<div class="mail"><span class="k">{e(k)}</span><p>{e(p)}</p>'
                    f'<a href="mailto:{a(m)}"><code>{e(m)}</code></a></div>' for k, p, m in t["contactCards"])

    f = t["footer"]
    sol = "".join(f'<a href="{a(h)}">{e(lbl)}</a>' for lbl, h in zip(f["solutions"], FOOTER_SOL_HREFS))
    if f.get("invobayHref"):
        sol += (f'<a class="ivf" href="{a(f["invobayHref"])}" target="_blank" rel="noopener">'
                f'{invobay_mark(16)}{e(f["invobay"])}</a>')
    com = "".join(f'<a href="{a(h)}">{e(lbl)}</a>' for lbl, h in zip(f["company"], FOOTER_CO_HREFS))
    con = "".join(f'<div class="fc"><span>{e(k)}</span><a href="mailto:{a(m)}"><code>{e(m)}</code></a></div>'
                  for k, _, m in t["contactCards"])
    hello = t["contactCards"][0][2]

    body = f'''<header>
<div class="w"><a class="brand" href="#top" dir="ltr">{oa_mark(26, "oa-h")}<span>{e(brand)}</span></a><nav>{nav}</nav><div class="end-h"><div class="langs">{langs}</div><button class="burger" type="button" data-menu="" aria-label="{a(t["common"]["menu"])}" aria-expanded="false" aria-controls="menu"><span></span><span></span></button></div></div>
<div id="menu" hidden>{menu}</div>
<div class="prog" data-progress=""></div>
</header>
<main>
<section class="hero" id="top"><div data-starfield="">{METEOR_SLOT}
{STARS}</div>
<div class="w">
<div data-reveal-soft=""><span class="lab">{e(t["hero"]["eyebrow"])}</span><h1>{e(t["hero"]["h1"])}</h1><p class="lead">{e(t["hero"]["lede"])}</p>
<div class="cta"><a class="btn pri" href="solutions/">{e(t["hero"]["cta1"])}</a><a class="btn sec" href="contact/">{e(t["hero"]["cta2"])}</a></div></div>
<div class="band" data-reveal-soft=""><img src="{IMG_BAND[0]}" alt="" width="{IMG_BAND[1]}" height="{IMG_BAND[2]}" fetchpriority="high"><a class="credit" href="{CREDIT_BAND[1]}" target="_blank" rel="noopener"><span dir="ltr">{e(CREDIT_BAND[0])}</span></a>
<div class="facts">{creds}</div></div>
</div></section>
<section class="s" id="believe"><div class="w">
<div class="head" data-reveal=""><span class="lab">{e(t["believe"]["eyebrow"])}</span><h2>{e(t["believe"]["title"])}</h2></div>
<div class="beliefs" data-reveal="">{beliefs}</div>
</div></section>
<section class="s alt" id="partners"><div class="w">
<div class="head" data-reveal=""><span class="lab">{e(t["partners"]["eyebrow"])}</span><h2>{e(t["partners"]["title"])}</h2><p>{e(t["partners"]["lede"])}</p></div>
<div class="plates" data-reveal=""><div class="plate"><div class="logo"><img src="{LARK[0]}" alt="{a(lark_name)}" width="{LARK[1]}" height="{LARK[2]}" loading="lazy"></div><p>{e(lark_text)}</p></div><div class="plate"><div class="logo"><img class="am" src="{AMAP[0]}" alt="{a(amap_name)}" width="{AMAP[1]}" height="{AMAP[2]}" loading="lazy"></div><p>{e(amap_text)}</p></div></div>
<div class="pfoot" data-reveal=""><p>{e(t["partners"]["note"])}</p><a class="btn sec" href="#contact">{e(t["partners"]["cta"])}</a></div>
</div></section>
<section class="s" id="about"><div class="w about">
<div class="txt" data-reveal=""><span class="lab">{e(t["about"]["eyebrow"])}</span><div class="head"><h2>{e(t["about"]["title"])}</h2></div>{"".join(f"<p>{e(p)}</p>" for p in t["about"]["paras"])}<a class="ul" href="about/">{e(t["about"]["cta"])}</a></div>
<div class="photo" data-reveal=""><img src="{IMG_ABOUT[0]}" alt="" width="{IMG_ABOUT[1]}" height="{IMG_ABOUT[2]}" loading="lazy"><a class="credit" href="{CREDIT_ABOUT[1]}" target="_blank" rel="noopener"><span dir="ltr">{e(CREDIT_ABOUT[0])}</span></a></div>
</div></section>
<section class="s alt" id="solutions"><div class="w">
<div class="head" data-reveal=""><span class="lab">{e(t["work"]["eyebrow"])}</span><h2>{e(t["work"]["title"])}</h2><p>{e(t["work"]["lede"])}</p></div>
<div class="lines" data-reveal="">{lines}</div>
</div></section>
<section class="s" id="how"><div class="w">
<div class="head" data-reveal=""><span class="lab">{e(t["how"]["eyebrow"])}</span><h2>{e(t["how"]["title"])}</h2></div>
<div class="steps" data-reveal="">{steps}</div>
</div></section>
<section class="end" id="contact"><div class="w" data-reveal="">
<h2>{e(t["cta"]["title"])}</h2><p class="lead">{e(t["cta"]["body"])}</p><div class="cta"><a class="btn pri" href="mailto:{a(hello)}">{e(t["cta"]["button"])}</a></div>
<div class="mails">{mails}</div>
</div></section>
</main>
<footer><div class="w">
<div class="fg"><div class="col"><a class="brand" href="#top" dir="ltr">{oa_mark(26, "oa-f")}<span>{e(brand)}</span></a><span class="tagline">{e(f["tagline"])}</span><span class="reg">{e(f["registered"])}</span></div>
<div class="col"><span class="h">{e(f["solutionsHeading"])}</span>{sol}</div><div class="col"><span class="h">{e(f["companyHeading"])}</span>{com}</div>
<div class="col"><span class="h">{e(f["contactHeading"])}</span>{con}<span class="small" dir="ltr">{e(f["address"])}</span><a class="map" href="{a(CO["mapUrl"])}" target="_blank" rel="noopener">{e(t["common"]["viewOnMap"])}</a></div></div>
<div class="fb"><span class="l"><span>{e(f["legalLine"])}</span><span>{e(f["licenceLine"])}</span></span><span class="r"><a href="faq/">{e(f["faq"])}</a><a href="privacy/">{e(f["privacy"])}</a><a href="terms/">{e(f["terms"])}</a></span></div>
</div></footer>
<script>{HEADER_JS}</script>
<script>{METEOR_JS}</script>
<script>{OFFER_JS}</script>'''

    title, desc = a(meta["title"]), a(meta["description"])
    return f'''<!DOCTYPE html>
<html lang="{HTML_LANG[lang]}" dir="{"rtl" if rtl else "ltr"}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="OceanAstra">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta name="theme-color" content="#07090f">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{IMG_BAND[0]}" as="image">
<link rel="stylesheet" href="/assets/fonts/fonts.css">
<style>{css(lang)}</style>
</head>
<body>
{body}
</body>
</html>
'''


def main():
    for lang in LANGS:
        path = ROOT / ("index.html" if lang == "en" else f"{lang}/index.html")
        path.write_text(build(lang), encoding="utf-8")
        print(f"  {path.relative_to(ROOT)}  {path.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
