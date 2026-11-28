#!/usr/bin/env node
// Minimal DOM harness for assets/count.js. Driven by STORE_UTM_CASE / STORE_UTM_COUNT_JS.
import fs from 'node:fs';

const cfg = JSON.parse(process.env.STORE_UTM_CASE || '{}');
const src = fs.readFileSync(process.env.STORE_UTM_COUNT_JS, 'utf8');
const pixels = [];

function attrObj() {
  const attrs = Object.create(null);
  return {
    getAttribute(name) { return Object.prototype.hasOwnProperty.call(attrs, name) ? attrs[name] : null; },
    setAttribute(name, value) { attrs[name] = String(value); if (name === 'href') this.href = String(value); },
    attrs,
  };
}

function link(href, className) {
  const n = attrObj();
  n.href = href;
  n.setAttribute('href', href);
  n.className = className;
  n.closest = (sel) => {
    if (sel.includes('data-world="mila"') || sel.includes('data-no-count')) return null;
    if (sel.includes('a[href')) return n;
    return null;
  };
  return n;
}

const play = link(cfg.playHref, 'play-badge');
const apple = link(cfg.appleHref, 'appstore-badge');
const clickHandlers = [];

const origin = 'https://aviisrgames.com';
const pathname = cfg.pathname || '/baylight/';
const search = cfg.search || '';
const href = origin + pathname + search;

const documentRef = {
  referrer: '',
  documentElement: { lang: 'en' },
  querySelectorAll(sel) {
    const out = [];
    if (sel.includes('play-badge') && sel.includes('play.google.com')) out.push(play);
    if (sel.includes('appstore-badge') && sel.includes('apps.apple.com')) out.push(apple);
    out.item = (i) => out[i];
    return out;
  },
  addEventListener(type, fn, capture) {
    if (type === 'click') clickHandlers.push({ fn, capture });
  },
};

const locationRef = { href, origin, pathname, search, host: 'aviisrgames.com', protocol: 'https:' };

function ImageMock() {
  this.referrerPolicy = '';
  Object.defineProperty(this, 'src', {
    set(v) { pixels.push(String(v)); this._src = String(v); },
    get() { return this._src || ''; },
  });
}

const sandbox = {
  window: {},
  document: documentRef,
  location: locationRef,
  navigator: {
    doNotTrack: cfg.dnt || '0',
    globalPrivacyControl: !!cfg.gpc,
  },
  Image: ImageMock,
  URL,
  URLSearchParams,
  Math,
  encodeURIComponent,
  console,
};
sandbox.window = sandbox;
sandbox.window.doNotTrack = cfg.dnt || '0';
sandbox.window.document = documentRef;
sandbox.window.location = locationRef;
sandbox.window.navigator = sandbox.navigator;
sandbox.window.Image = ImageMock;
sandbox.window.URL = URL;
sandbox.window.URLSearchParams = URLSearchParams;

const fn = new Function(
  'window', 'document', 'location', 'navigator', 'Image', 'URL', 'URLSearchParams',
  src + '\n//# sourceURL=count.js',
);
fn(
  sandbox.window, documentRef, locationRef, sandbox.navigator,
  ImageMock, URL, URLSearchParams,
);

function eventPath(pixelUrl) {
  try {
    const u = new URL(pixelUrl);
    if (u.searchParams.get('e') !== 'true') return null;
    const p = u.searchParams.get('p') || '';
    return p.startsWith('store_click/') ? p : null;
  } catch (e) {
    return null;
  }
}

function click(node) {
  const ev = { target: node, type: 'click' };
  for (const h of clickHandlers) h.fn(ev);
}

const beforePixels = pixels.length;
click(play);
const playEvent = pixels.slice(beforePixels).map(eventPath).find(Boolean) || null;
const afterPlay = pixels.length;
click(apple);
const appleEvent = pixels.slice(afterPlay).map(eventPath).find(Boolean) || null;

process.stdout.write(JSON.stringify({
  playHref: play.getAttribute('href'),
  appleHref: apple.getAttribute('href'),
  playEvent,
  appleEvent,
  pixelCount: pixels.length,
}) + '\n');
