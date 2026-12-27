#!/usr/bin/env node
// DOM harness for campaign forwarding in assets/count.js: runs the script on a landing URL with the
// given links, then clicks any late-added link. Prints every resulting href and counted event.
// Driven by FORWARD_CASE / COUNT_JS.
import fs from 'node:fs';

const cfg = JSON.parse(process.env.FORWARD_CASE);
const src = fs.readFileSync(process.env.COUNT_JS, 'utf8');
const origin = 'https://aviisrgames.com';
const location = { origin, pathname: cfg.pathname, search: cfg.search, href: origin + cfg.pathname + cfg.search };
const events = [];
const handlers = [];

function link(spec) {
  const attrs = { href: spec.href, ...(spec.attrs || {}) };
  const classes = (attrs.class || '').split(' ');
  const a = {
    attrs,
    classes,
    guide: !!spec.guide,
    get href() { return new URL(attrs.href, location.href).href; },
    getAttribute(n) { return n in attrs ? attrs[n] : null; },
    setAttribute(n, v) { attrs[n] = String(v); },
    closest(sel) {
      if (sel.includes('[data-no-count]')) return 'data-no-count' in attrs ? a : null;
      if (sel.startsWith('[data-slot]')) return attrs['data-slot'] ? a : null;
      return sel.startsWith('a[href') ? a : null;
    },
  };
  return a;
}

// Understands only the selector shapes count.js uses: "a[href]" and ".cls a[href*=x]" / "a.cls[href*=x]".
function selects(a, part) {
  const m = /^\s*(?:\.([\w-]+)\s+)?a(?:\.([\w-]+))?(?:\[href(?:\*="([^"]*)")?\])?\s*$/.exec(part);
  if (!m) throw new Error('unsupported selector ' + part);
  if (m[1] && !(m[1] === 'guide-store' && a.guide)) return false;
  if (m[2] && !a.classes.includes(m[2])) return false;
  return !m[3] || a.attrs.href.includes(m[3]);
}

const links = cfg.links.map(link);
const document = {
  referrer: '',
  querySelectorAll: (sel) => links.filter((a) => sel.split(',').some((p) => selects(a, p))),
  addEventListener: (type, fn) => handlers.push({ type, fn }),
};
function Image() {
  Object.defineProperty(this, 'src', {
    set(v) { const u = new URL(v); if (u.searchParams.get('e') === 'true') events.push(u.searchParams.get('p')); },
  });
}
const navigator = { doNotTrack: cfg.dnt || '0' };
new Function('window', 'document', 'location', 'navigator', 'Image', src)({}, document, location, navigator, Image);

const late = (cfg.lateLinks || []).map(link);
for (const a of late) {
  for (const h of handlers) if (h.type === 'click') h.fn({ target: a });
}
for (const i of cfg.click || []) {
  for (const h of handlers) if (h.type === 'click') h.fn({ target: links[i] });
}
process.stdout.write(JSON.stringify({
  hrefs: links.map((a) => a.attrs.href),
  late: late.map((a) => a.attrs.href),
  events,
}) + '\n');
