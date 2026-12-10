// Card 02's Early Bird Offer on the home page: a red coupon drawn as an SVG from Invobay's live campaign.
// tools/build-home.py puts this file in /, /zh/ and /ar/ as it is, one inline <script>.
//
// The words for each language are content/home.json's work.offer. The facts come from Invobay's public campaign read,
// GET https://saas.invobay.com/api/portal/v1/campaign (no cookie, no referrer, 5 s at most), so an offer period that
// starts, changes or ends shows without publishing this site. Each period is its own offer: the coupon shows the open
// period's gift months, the last day to subscribe in it, and "limited time, X days", X counting Dubai days to that
// period's last day, the day itself included (1 on the last day). Anything else leaves the card as it was: a failed or
// slow read, an answer without an open period.
//
// Run the tests with: node --test tools/offer.test.mjs
(function () {
  'use strict';

  var DAY = 86400000;
  var DUBAI = 4 * 3600000;
  var MON = {
    en: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
    ar: ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'],
  };

  /** The Dubai day holding instant `t`, as a day number. */
  function dubaiDay(t) {
    return Math.floor((t + DUBAI) / DAY);
  }

  /** A day number written as invobay.com writes dates: 31 Jan 2027 · 2027年1月31日 · 31 يناير 2027. */
  function fmtDate(day, lang) {
    var d = new Date(day * DAY);
    var y = d.getUTCFullYear(), m = d.getUTCMonth(), n = d.getUTCDate();
    if (lang === 'zh') return y + '年' + (m + 1) + '月' + n + '日';
    return n + ' ' + (MON[lang] || MON.en)[m] + ' ' + y;
  }

  /** `n` in the form its language's plural rules pick (CLDR, through Intl.PluralRules); `#` stands for the number. */
  function plural(lang, n, forms) {
    var kind = new Intl.PluralRules(lang).select(n);
    return (forms[kind] || forms.other).replace('#', String(n));
  }

  /**
   * The coupon's pieces for the campaign read `body` at instant `now`, or null when no period is open: label, days
   * (the pill), hero (the gift), sentence. A period's `ends_at` is not part of it: 2027-02-01T00:00+04:00 ends on
   * 31 January.
   */
  function offerPieces(body, now, lang, words) {
    var w = body && typeof body === 'object' ? body.window : null;
    if (!w || typeof w !== 'object') return null;
    var start = Date.parse(w.starts_at);
    var end = Date.parse(w.ends_at);
    var months = w.gift_months;
    if (typeof months !== 'number' || !Number.isInteger(months) || months < 1) return null;
    if (!Number.isFinite(end) || end <= now || (Number.isFinite(start) && start > now)) return null;
    var last = dubaiDay(end - 1);
    var days = last - dubaiDay(now) + 1;
    return {
      lang: lang,
      label: words.label,
      days: words.pill.replace('{days}', plural(lang, days, words.days)),
      hero: plural(lang, months, words.hero),
      sentence: words.sentence.replace('{date}', fmtDate(last, lang)),
    };
  }

  // The drawing. Tokens a line may end after: words for Latin and Arabic, single characters for Han, with closing
  // punctuation kept on the character before it.
  var NS = 'http://www.w3.org/2000/svg';
  var HAN = /[㐀-鿿]/;

  function el(name, attrs, parent) {
    var node = document.createElementNS(NS, name);
    for (var k in attrs) node.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(node);
    return node;
  }

  function tokens(s) {
    return s.match(/[㐀-鿿豈-﫿][，。；：、！？）」』》]*|[^\s㐀-鿿]+[，。；：、！？]*|\s+/gu) || [];
  }

  function width(meas, s) {
    meas.textContent = s;
    return meas.getComputedTextLength();
  }

  /** Lines of `s` no wider than `max`. Chinese breaks at its full-width comma when both halves fit; Latin and Arabic
   * never end on a single word. */
  function wrap(meas, s, max) {
    if (HAN.test(s) && width(meas, s) > max) {
      var parts = s.replace(/，/g, '，\n').split('\n');
      if (parts.length > 1 && parts.every(function (x) { return width(meas, x) <= max; })) {
        var out = [], cur = '';
        parts.forEach(function (x) {
          if (cur && width(meas, cur + x) > max) { out.push(cur); cur = x; } else cur += x;
        });
        if (cur) out.push(cur);
        return out;
      }
    }
    var lines = [], line = '';
    tokens(s).forEach(function (t) {
      var next = line + t;
      if (line && /\S/.test(t) && width(meas, next.trim()) > max) { lines.push(line.trim()); line = t.replace(/^\s+/, ''); }
      else line = next;
    });
    if (line.trim()) lines.push(line.trim());
    var n = lines.length;
    if (n > 1 && !/\s/.test(lines[n - 1]) && !HAN.test(lines[n - 1])) {
      var i = lines[n - 2].lastIndexOf(' ');
      if (i > 0) {
        var moved = lines[n - 2].slice(i + 1) + ' ' + lines[n - 1];
        if (width(meas, moved) <= max) { lines[n - 2] = lines[n - 2].slice(0, i); lines[n - 1] = moved; }
      }
    }
    return lines;
  }

  // Vermilion, white text 4.64:1 at its lightest; the pill's text on white 6.46:1.
  var C = { g1: '#D9380E', g2: '#B32A0C', line: '#FFFFFF', text: '#FFFFFF', pill: '#FFFFFF', pillText: '#B32A0C' };

  /** Draws the coupon for pieces `o` across `host`'s width, replacing what was there. */
  function draw(host, o) {
    var rtl = o.lang === 'ar';
    var W = Math.round(host.clientWidth);
    var P = 18;
    var svg = el('svg', { width: W, viewBox: '0 0 ' + W + ' 100', role: 'img', 'aria-labelledby': 'offer-title' });
    svg.style.display = 'block';
    svg.style.fontFamily = getComputedStyle(host).fontFamily;
    svg.style.overflow = 'visible';
    var stop = o.lang === 'zh' ? '。' : '. ';
    el('title', { id: 'offer-title' }, svg).textContent =
      o.label + ' · ' + o.days + stop + o.hero + stop + o.sentence;
    host.replaceChildren(svg);

    var meas = el('text', { x: 0, y: -100, visibility: 'hidden' }, svg);
    var X = rtl ? W - P : P;
    var dir = rtl ? 'rtl' : 'ltr';
    function text(s, y, size, weight, fill, anchor, x) {
      var t = el('text', { x: x == null ? X : x, y: y, 'font-size': size, 'font-weight': weight, fill: fill,
        'text-anchor': anchor || 'start', direction: dir }, svg);
      t.textContent = s;
      return t;
    }
    function font(size, weight) { meas.setAttribute('font-size', size); meas.setAttribute('font-weight', weight); }

    font(11, 600);
    var pillW = Math.ceil(width(meas, o.days)) + 18;
    font(12.5, 600);
    // The pill sits at the end of the label's line when both fit, otherwise on its own line under the label
    var beside = width(meas, o.label) <= W - 2 * P - pillW - 10;
    var labelLines = wrap(meas, o.label, beside ? W - 2 * P - pillW - 10 : W - 2 * P);
    font(26, 700);
    var heroLines = wrap(meas, o.hero, W - 2 * P);
    font(12, 400);
    var bodyLines = wrap(meas, o.sentence, W - 2 * P);
    meas.remove();

    var y = P + 13;
    var labelY = y;
    y += (labelLines.length - 1) * 17;
    var pillLineY = beside ? labelY : y + 26;
    if (!beside) y += 26;
    y += 18;
    var heroY = y + 22;
    y = heroY + (heroLines.length - 1) * 30 + 14;
    var cutY = y + 2;
    var bodyY = cutY + 14 + 11;
    var H = Math.ceil(bodyY + (bodyLines.length - 1) * 18 + P - 2);
    svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H);
    svg.setAttribute('height', H);

    // A rounded coupon with a notch on each side at the perforation; the gradient mirrors in Arabic
    var defs = el('defs', {}, svg);
    var g = el('linearGradient', { id: 'offer-fill', x1: rtl ? 1 : 0, y1: 0, x2: rtl ? 0 : 1, y2: 1 }, defs);
    el('stop', { offset: '0', 'stop-color': C.g1 }, g);
    el('stop', { offset: '1', 'stop-color': C.g2 }, g);
    var r = 14, n = 8;
    var d = 'M' + r + ',0 H' + (W - r) + ' A' + r + ',' + r + ' 0 0 1 ' + W + ',' + r + ' V' + (cutY - n)
      + ' A' + n + ',' + n + ' 0 0 0 ' + W + ',' + (cutY + n) + ' V' + (H - r) + ' A' + r + ',' + r + ' 0 0 1 '
      + (W - r) + ',' + H + ' H' + r + ' A' + r + ',' + r + ' 0 0 1 0,' + (H - r) + ' V' + (cutY + n)
      + ' A' + n + ',' + n + ' 0 0 0 0,' + (cutY - n) + ' V' + r + ' A' + r + ',' + r + ' 0 0 1 ' + r + ',0 Z';
    el('path', { d: d, fill: 'url(#offer-fill)' }, svg);
    el('path', { d: d, fill: 'none', stroke: C.line, 'stroke-opacity': 0.18 }, svg);
    el('line', { x1: n + 6, y1: cutY, x2: W - n - 6, y2: cutY, stroke: C.line, 'stroke-opacity': 0.45,
      'stroke-dasharray': '4 4' }, svg);

    labelLines.forEach(function (l, i) { text(l, labelY + i * 17, 12.5, 600, C.text); });
    var pillY = pillLineY - 14;
    var pillX = beside ? (rtl ? P : W - P - pillW) : (rtl ? W - P - pillW : P);
    el('rect', { x: pillX, y: pillY, width: pillW, height: 20, rx: 10, fill: C.pill }, svg);
    text(o.days, pillY + 14, 11, 600, C.pillText, 'middle', pillX + pillW / 2);
    heroLines.forEach(function (l, i) { text(l, heroY + i * 30, 26, 700, C.text); });
    bodyLines.forEach(function (l, i) { text(l, bodyY + i * 18, 12, 400, C.text); });
    return svg;
  }

  /** Draws `o` in `host` now and again whenever the host's width changes. */
  function offerSvg(host, o) {
    var w = Math.round(host.clientWidth);
    draw(host, o);
    if ('ResizeObserver' in window) {
      new ResizeObserver(function () {
        var now = Math.round(host.clientWidth);
        if (now !== w) { w = now; draw(host, o); }
      }).observe(host);
    }
  }

  /** Reads the campaign and shows the coupon; on any failure the card stays as it was. */
  function boot() {
    var host = document.querySelector('[data-offer]');
    var box = host && host.closest('[data-offer-box]');
    if (!host || !box) return;
    var lang = document.documentElement.lang.split('-')[0] || 'en';
    var words = JSON.parse(host.dataset.offer);
    fetch(host.dataset.src, {
      credentials: 'omit',
      referrerPolicy: 'no-referrer',
      headers: { Accept: 'application/json' },
      signal: AbortSignal.timeout(5000),
    })
      .then(function (res) { return res.ok ? res.json() : null; })
      .then(function (body) {
        var o = offerPieces(body, Date.now(), lang, words);
        if (!o) return;
        box.hidden = false;
        return document.fonts.ready.then(function () { offerSvg(host, o); });
      })
      .catch(function () {
        box.hidden = true;
      });
  }

  if (typeof module === 'object' && module.exports) {
    module.exports = { offerPieces: offerPieces, fmtDate: fmtDate, dubaiDay: dubaiDay };
  } else {
    boot();
  }
})();
