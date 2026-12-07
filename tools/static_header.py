"""
The phone header for the static pages (/faq/ and /lark/), shared by
build-faq.py and build-lark.py.

Those pages lift their header out of the privacy page's prerendered block, and
prerender.py renders at a desktop width, so the lifted header is the desktop
one: four nav links in a row, no menu button. The bundle pages choose their
header in JavaScript from the window width (isMobile, below 900px); the static
pages carry no bundle, so on a phone the nav was cut off and the language links
sat off screen.

This adds what the bundle shows below 900px, the way build-home.py does for the
home: the menu button after the language links, the menu panel under the bar
with the same links, and the bar's background while the menu is open or the
page is scrolled. The desktop markup is left as it is; CSS picks one or the
other at 900px.
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MENU = {L: json.loads((ROOT / f"content/i18n/{L}.json").read_text(encoding="utf-8"))["nav"]["menu"]
        for L in ("en", "zh", "ar")}

# The bundle's own values: its burger, its menu panel and its links in the panel, and navBg / navBlur / navBorder.
BURGER = ("display: none; flex-direction: column; gap: 5px; background: none; border: 0px; "
          "padding: 8px 2px; cursor: pointer;")
BAR_LINE = "display: block; width: 22px; height: 1.5px; background: rgb(242, 242, 240);"
PANEL = ("border-top: 1px solid rgb(26, 31, 46); padding: 12px clamp(20px, 4vw, 48px) 26px; "
         "display: flex; flex-direction: column; background: rgb(7, 9, 15);")
PANEL_LINK = "font-size: 19px; color: rgb(242, 242, 240); padding: 15px 0px; border-bottom: 1px solid rgb(18, 23, 46);"

STYLE = """  <style>
    /* static_header.py: the bundle's header below 900px (its isMobile) */
    #menu[hidden] { display: none !important; }
    @media (max-width: 899px) {
      [data-nav] { display: none !important; }
      [data-menu] { display: flex !important; }
    }
    @media (min-width: 900px) {
      #menu { display: none !important; }
    }
  </style>
"""

# The bundle's navBg: dark and blurred once the page is scrolled past 40px or while the menu is open; its border
# only when scrolled. Escape closes the menu and gives the focus back to its button.
SCRIPT = r"""<script>
(function () {
  var bar = document.querySelector("[data-bar]");
  var btn = document.querySelector("[data-menu]");
  var panel = document.getElementById("menu");
  if (!bar || !btn || !panel) return;
  function paint() {
    var scrolled = (window.scrollY || 0) > 40;
    var dark = scrolled || !panel.hidden;
    bar.style.background = dark ? "rgba(7, 9, 15, 0.9)" : "transparent";
    bar.style.backdropFilter = bar.style.webkitBackdropFilter = dark ? "blur(16px)" : "blur(0px)";
    bar.style.borderBottomColor = scrolled ? "rgb(26, 31, 46)" : "transparent";
  }
  function set(open) {
    panel.hidden = !open;
    btn.setAttribute("aria-expanded", open ? "true" : "false");
    paint();
  }
  btn.addEventListener("click", function () { set(panel.hidden); });
  panel.addEventListener("click", function (ev) { if (ev.target.closest("a")) set(false); });
  document.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape" && !panel.hidden) { set(false); btn.focus(); }
  });
  window.matchMedia("(min-width: 900px)").addEventListener("change", function (m) { if (m.matches) set(false); });
  window.addEventListener("scroll", paint, { passive: true });
  paint();
})();
</script>
"""


def _end_of_div(html, start):
    """Index just past the </div> that closes the <div at `start`."""
    depth, i = 0, start
    while i < len(html):
        if html.startswith("<div", i):
            depth += 1
        elif html.startswith("</div>", i):
            depth -= 1
            if depth == 0:
                return i + len("</div>")
        i += 1
    raise SystemExit("static_header: unbalanced <div> in the lifted header")


def _tpl(html, n):
    """Start of the one <div data-dc-tpl="n" in the lifted header."""
    tag = f'<div data-dc-tpl="{n}" '
    if html.count(tag) != 1:
        raise SystemExit(f'static_header: expected one {tag!r}; the export\'s template ids changed')
    return html.index(tag)


def phone_header(header, locale):
    """The lifted desktop header with the bundle's phone header added beside it."""
    # Template ids, as in the privacy page's export: 5 the fixed bar, 6 its row, 18 the desktop nav, 22 the
    # language links.
    nav_at = _tpl(header, 18)
    nav = header[nav_at:_end_of_div(header, nav_at)]
    links = re.findall(r'<a data-dc-tpl="20" href="([^"]*)"[^>]*>(.*?)</a>', nav, re.S)
    if len(links) < 2:
        raise SystemExit("static_header: the desktop nav has no links")

    langs_at = _tpl(header, 22)
    langs_end = _end_of_div(header, langs_at)
    burger = (f'\n        <button type="button" data-menu="" aria-label="{MENU[locale]}" aria-expanded="false" '
              f'aria-controls="menu" style="{BURGER}"><span style="{BAR_LINE}"></span>'
              f'<span style="{BAR_LINE}"></span></button>')
    header = header[:langs_end] + burger + header[langs_end:]

    row_at = _tpl(header, 6)
    row_end = _end_of_div(header, row_at)
    panel = (f'\n    <div id="menu" hidden style="{PANEL}">'
             + "".join(f'\n      <a href="{href}" style="{PANEL_LINK}">{label}</a>' for href, label in links)
             + "\n    </div>")
    header = header[:row_end] + panel + header[row_end:]

    header = header.replace('<div data-dc-tpl="18" ', '<div data-dc-tpl="18" data-nav="" ', 1)
    return header.replace('<div data-dc-tpl="5" ', '<div data-dc-tpl="5" data-bar="" ', 1)


def page(doc):
    """The style into the head and the script before </body>."""
    if doc.count("</head>") != 1 or doc.count("</body>") != 1:
        raise SystemExit("static_header: expected one </head> and one </body>")
    return doc.replace("</head>", STYLE + "</head>", 1).replace("</body>", SCRIPT + "</body>", 1)
