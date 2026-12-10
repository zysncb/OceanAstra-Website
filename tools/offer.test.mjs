// The coupon's words for each campaign answer (tools/offer.js), in the three languages, as content/home.json has them.
// Run: node --test tools/offer.test.mjs
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

const require = createRequire(import.meta.url);
const { offerPieces, tokens } = require('./offer.js');
const HOME = JSON.parse(readFileSync(new URL('../content/home.json', import.meta.url), 'utf8'));
const words = (lang) => HOME[lang].work.offer;

// The first period: 15 Dec 2026 to 31 Jan 2027 (ends 1 Feb 00:00 Dubai), 12 gift months; then February's and March's
const FIRST = { window: { starts_at: '2026-12-15T00:00:00+04:00', ends_at: '2027-02-01T00:00:00+04:00', gift_months: 12, ai_gift_packs: 0 }, ends_at: '2027-04-01T00:00:00+04:00' };
const FEB = { window: { starts_at: '2027-02-01T00:00:00+04:00', ends_at: '2027-03-01T00:00:00+04:00', gift_months: 10, ai_gift_packs: 0 }, ends_at: '2027-04-01T00:00:00+04:00' };
const MAR = { window: { starts_at: '2027-03-01T00:00:00+04:00', ends_at: '2027-04-01T00:00:00+04:00', gift_months: 8, ai_gift_packs: 0 }, ends_at: '2027-04-01T00:00:00+04:00' };
const at = (iso) => Date.parse(iso);
const pieces = (body, iso, lang) => offerPieces(body, at(iso), lang, words(lang));

// Most often: a visit while a period is open

test('the first period on its first day, in the three languages', () => {
  assert.deepEqual(pieces(FIRST, '2026-12-15T00:00:00+04:00', 'en'), {
    lang: 'en', label: 'Early Bird Offer', days: 'Limited time · 48 days', hero: '12 gift months',
    sentence: 'Subscribe now and get 12 months free.',
  });
  assert.deepEqual(pieces(FIRST, '2026-12-15T00:00:00+04:00', 'zh'), {
    lang: 'zh', label: '电子发票早鸟优惠', days: '限时 48 天', hero: '再送 12 个月',
    sentence: '现在订阅，立即赠送 12 个月。',
  });
  assert.deepEqual(pieces(FIRST, '2026-12-15T00:00:00+04:00', 'ar'), {
    lang: 'ar', label: 'عرض الاشتراك المبكر', days: 'لفترة محدودة · 48 يومًا', hero: '12 شهرًا مجانًا',
    sentence: 'اشترك الآن واحصل على 12 شهرًا مجانًا.',
  });
});

test('the days count Dubai days to the period’s last day, not to the campaign’s end', () => {
  assert.equal(pieces(FIRST, '2026-12-20T09:00:00+04:00', 'en').days, 'Limited time · 43 days');
  // 23:30 Dubai on 20 Dec is still 20 Dec there, though it is 19:30 UTC
  assert.equal(pieces(FIRST, '2026-12-20T23:30:00+04:00', 'en').days, 'Limited time · 43 days');
  // 00:30 Dubai on 21 Dec is 20:30 UTC on the 20th
  assert.equal(pieces(FIRST, '2026-12-20T20:30:00Z', 'en').days, 'Limited time · 42 days');
});

// Often: each period in turn, and the period's last day

test('February and March show their own gift and last day', () => {
  assert.deepEqual(pieces(FEB, '2027-02-01T00:00:00+04:00', 'zh'), {
    lang: 'zh', label: '电子发票早鸟优惠', days: '限时 28 天', hero: '再送 10 个月',
    sentence: '现在订阅，立即赠送 10 个月。',
  });
  assert.equal(pieces(FEB, '2027-02-01T00:00:00+04:00', 'ar').hero, '10 أشهر مجانًا');
  assert.equal(pieces(MAR, '2027-03-10T12:00:00+04:00', 'en').hero, '8 gift months');
  assert.equal(pieces(MAR, '2027-03-10T12:00:00+04:00', 'en').sentence,
    'Subscribe now and get 8 months free.');
  assert.equal(pieces(MAR, '2027-03-10T12:00:00+04:00', 'ar').hero, '8 أشهر مجانًا');
});

test('the last day reads 1, in each language’s singular', () => {
  assert.equal(pieces(FIRST, '2027-01-31T23:59:00+04:00', 'en').days, 'Limited time · 1 day');
  assert.equal(pieces(FIRST, '2027-01-31T08:00:00+04:00', 'zh').days, '限时 1 天');
  assert.equal(pieces(FIRST, '2027-01-31T08:00:00+04:00', 'ar').days, 'لفترة محدودة · يوم واحد');
});

// Now and then: the Arabic forms a period's last weeks pass through

test('Arabic days take CLDR’s plural forms', () => {
  const ar = (iso) => pieces(FIRST, iso, 'ar').days;
  assert.equal(ar('2027-01-30T08:00:00+04:00'), 'لفترة محدودة · يومان');
  assert.equal(ar('2027-01-29T08:00:00+04:00'), 'لفترة محدودة · 3 أيام');
  assert.equal(ar('2027-01-22T08:00:00+04:00'), 'لفترة محدودة · 10 أيام');
  assert.equal(ar('2027-01-21T08:00:00+04:00'), 'لفترة محدودة · 11 يومًا');
  assert.equal(pieces(FIRST, '2027-01-30T08:00:00+04:00', 'en').days, 'Limited time · 2 days');
});

test('the sentence names the period’s gift months as invobay.com’s banner does, in each language’s plural', () => {
  const gift = (n) => ({ window: { ...FIRST.window, gift_months: n }, ends_at: FIRST.ends_at });
  const sentence = (n, lang) => pieces(gift(n), '2026-12-20T09:00:00+04:00', lang).sentence;
  assert.equal(sentence(1, 'en'), 'Subscribe now and get 1 month free.');
  assert.equal(sentence(2, 'en'), 'Subscribe now and get 2 months free.');
  assert.equal(sentence(1, 'zh'), '现在订阅，立即赠送 1 个月。');
  assert.equal(sentence(1, 'ar'), 'اشترك الآن واحصل على شهر واحد مجانًا.');
  assert.equal(sentence(2, 'ar'), 'اشترك الآن واحصل على شهرين مجانًا.');
  assert.equal(sentence(3, 'ar'), 'اشترك الآن واحصل على 3 أشهر مجانًا.');
  assert.equal(sentence(10, 'ar'), 'اشترك الآن واحصل على 10 أشهر مجانًا.');
  assert.equal(sentence(11, 'ar'), 'اشترك الآن واحصل على 11 شهرًا مجانًا.');
  assert.equal(sentence(100, 'ar'), 'اشترك الآن واحصل على 100 شهر مجانًا.');
});

test('a line of the sentence never ends on the number: the number and its word break as one', () => {
  const words = (s) => tokens(s).filter((t) => t.trim());
  assert.deepEqual(words('Subscribe now and get 12 months free.'), ['Subscribe', 'now', 'and', 'get', '12 months', 'free.']);
  assert.deepEqual(words('اشترك الآن واحصل على 12 شهرًا مجانًا.'), ['اشترك', 'الآن', 'واحصل', 'على', '12 شهرًا', 'مجانًا.']);
  assert.deepEqual(words('اشترك الآن واحصل على شهرين مجانًا.'), ['اشترك', 'الآن', 'واحصل', 'على', 'شهرين', 'مجانًا.']);
});

// Rarely: between periods, after the campaign, or an answer that can't be used

test('nothing shows once the period has ended, before it starts, or between periods', () => {
  assert.equal(pieces(FIRST, '2027-02-01T00:00:00+04:00', 'en'), null, 'the period’s end is not part of it');
  assert.equal(pieces(FIRST, '2027-01-31T20:00:00Z', 'en'), null, '1 Feb 00:00 Dubai');
  assert.equal(pieces(FIRST, '2026-12-14T23:59:00+04:00', 'en'), null, 'not started');
  assert.equal(pieces({ ends_at: '2027-04-01T00:00:00+04:00' }, '2027-02-01T08:00:00+04:00', 'en'), null, 'between');
  assert.equal(pieces({}, '2027-05-01T08:00:00+04:00', 'en'), null, 'no campaign');
});

test('an answer it can’t read shows nothing', () => {
  const now = '2026-12-20T09:00:00+04:00';
  for (const body of [null, 'x', 42, [], { window: null }, { window: 'x' }]) {
    assert.equal(pieces(body, now, 'en'), null, JSON.stringify(body));
  }
  for (const gift_months of [0, -1, 1.5, '12', undefined, null]) {
    assert.equal(pieces({ window: { ...FIRST.window, gift_months } }, now, 'en'), null, String(gift_months));
  }
  assert.equal(pieces({ window: { ...FIRST.window, ends_at: 'soon' } }, now, 'en'), null, 'no end');
});

test('one gift month reads in the singular', () => {
  const one = { window: { ...FIRST.window, gift_months: 1 } };
  assert.equal(pieces(one, '2026-12-20T09:00:00+04:00', 'en').hero, '1 gift month');
  assert.equal(pieces(one, '2026-12-20T09:00:00+04:00', 'ar').hero, 'شهر واحد مجانًا');
});

// The page's side of it: what the read sends and what happens when it fails. offer.js runs as the page runs it (no
// `module`, so it boots at once) with the page and the read stubbed.

const OFFER_JS = readFileSync(new URL('./offer.js', import.meta.url), 'utf8');
const SRC = 'https://saas.invobay.com/api/portal/v1/campaign';
const DAY = 86400000;

/** Loads offer.js against a stubbed page whose campaign read answers with `answer()`; resolves once that is handled. */
async function visit(answer, lang = 'en') {
  const box = { hidden: true };
  const host = { dataset: { offer: JSON.stringify(words(lang)), src: SRC }, closest: (s) => (s === '[data-offer-box]' ? box : null) };
  const calls = [];
  const timeouts = [];
  const signal = { name: 'the 5 s signal' };
  let drawn = false;
  vm.runInNewContext(OFFER_JS, {
    document: {
      querySelector: (s) => (s === '[data-offer]' ? host : null),
      documentElement: { lang },
      // Drawing needs a real page (the browser check covers it); here it only notes that the coupon would be drawn
      fonts: { ready: { then: () => { drawn = true; } } },
    },
    AbortSignal: { timeout: (ms) => { timeouts.push(ms); return signal; } },
    fetch: (url, options) => { calls.push({ url, options }); return answer(); },
  });
  const hiddenOnReturn = box.hidden;
  for (let i = 0; i < 5; i++) await new Promise((resolve) => setImmediate(resolve));
  return { box, calls, timeouts, signal, hiddenOnReturn, drawn };
}

const ok = (body) => () => Promise.resolve({ ok: true, json: () => Promise.resolve(body) });
const openNow = () => {
  const now = Date.now();
  const iso = (t) => new Date(t).toISOString();
  return { window: { starts_at: iso(now - DAY), ends_at: iso(now + 10 * DAY), gift_months: 12, ai_gift_packs: 0 }, ends_at: iso(now + 60 * DAY) };
};

// Each visit

test('the read sends no cookie and no referrer, asks only the campaign address, gives up after 5 s and holds nothing up', async () => {
  const v = await visit(ok(openNow()));
  assert.equal(v.calls.length, 1, 'one read');
  assert.equal(v.calls[0].url, SRC, 'nothing from the page in the address');
  assert.equal(v.calls[0].options.credentials, 'omit', 'no cookie');
  assert.equal(v.calls[0].options.referrerPolicy, 'no-referrer', 'no referrer');
  assert.deepEqual(v.timeouts, [5000], '5 s at most');
  assert.equal(v.calls[0].options.signal, v.signal);
  assert.equal(v.hiddenOnReturn, true, 'the script returns before the answer, so the page goes on');
  assert.equal(v.box.hidden, false, 'an open period shows the coupon');
  assert.equal(v.drawn, true);
});

test('each home page carries this file as it is, its coupon hidden until the read answers', () => {
  for (const page of ['index.html', 'zh/index.html', 'ar/index.html']) {
    const html = readFileSync(new URL(`../${page}`, import.meta.url), 'utf8');
    assert.ok(html.includes(`<script>${OFFER_JS}</script>`), `${page}: tools/offer.js inlined as it is`);
    assert.equal(html.match(/<div class="offer" data-offer-box="" hidden>/g)?.length, 1, `${page}: one coupon, hidden`);
    assert.ok(html.includes(`data-src="${SRC}"`), `${page}: the campaign address, nothing added`);
  }
});

// Rarely

test('a slow, failed, refused, unreadable or empty read leaves the card as it is', async () => {
  for (const [name, answer] of [
    ['slower than 5 s', () => Promise.reject(new DOMException('signal timed out', 'TimeoutError'))],
    ['network failure', () => Promise.reject(new TypeError('Failed to fetch'))],
    ['server error', () => Promise.resolve({ ok: false, status: 500, json: () => Promise.reject(new Error('no body')) })],
    ['too many reads', () => Promise.resolve({ ok: false, status: 429, json: () => Promise.reject(new Error('no body')) })],
    ['not JSON', () => Promise.resolve({ ok: true, json: () => Promise.reject(new SyntaxError('Unexpected token <')) })],
    ['no campaign', ok({})],
    ['between two periods', ok({ ends_at: new Date(Date.now() + 30 * DAY).toISOString() })],
  ]) {
    const v = await visit(answer);
    assert.equal(v.box.hidden, true, `${name}: hidden`);
    assert.equal(v.drawn, false, `${name}: nothing drawn`);
  }
});
