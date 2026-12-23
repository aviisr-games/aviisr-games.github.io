#!/usr/bin/env node
// Minimal DOM harness for assets/count.js events: clicks links that sit inside given ancestors and
// prints every counted name. Driven by COUNT_CASE / COUNT_JS.
import fs from 'node:fs';

const cfg = JSON.parse(process.env.COUNT_CASE);
const src = fs.readFileSync(process.env.COUNT_JS, 'utf8');
const events = [];
const handlers = [];

function matches(node, selector) {
  return selector.split(',').some((part) => {
    const m = /^\s*([a-z]*)((?:[.#][\w-]+|\[[^\]]*\])*)\s*$/.exec(part);
    if (!m) throw new Error('unsupported selector ' + part);
    if (m[1] && node.tag !== m[1]) return false;
    return (m[2].match(/[.#][\w-]+|\[[^\]]*\]/g) || []).every((t) => {
      if (t[0] === '#') return node.attrs.id === t.slice(1);
      if (t[0] === '.') return (node.attrs.class || '').split(' ').includes(t.slice(1));
      const a = /^\[([\w-]+)(?:(\*?=)"([^"]*)")?\]$/.exec(t);
      const v = node.attrs[a[1]];
      if (v === undefined) return false;
      if (!a[2]) return true;
      return a[2] === '=' ? v === a[3] : v.includes(a[3]);
    });
  });
}

function element(tag, attrs, parent) {
  return {
    tag, attrs, parent,
    get href() { return new URL(this.attrs.href, location.href).href; },
    getAttribute(n) { return n in this.attrs ? this.attrs[n] : null; },
    setAttribute(n, v) { this.attrs[n] = String(v); },
    closest(sel) {
      for (let n = this; n; n = n.parent) if (matches(n, sel)) return n;
      return null;
    },
  };
}

const origin = 'https://aviisrgames.com';
const location = { origin, pathname: cfg.pathname, search: '', href: origin + cfg.pathname };
const document = {
  referrer: '',
  querySelectorAll: () => [],
  addEventListener: (type, fn) => { if (type === 'click') handlers.push(fn); },
};
function Image() {
  Object.defineProperty(this, 'src', {
    set(v) { const u = new URL(v); if (u.searchParams.get('e') === 'true') events.push(u.searchParams.get('p')); },
  });
}
const window = {};
const navigator = { doNotTrack: cfg.dnt || '0', globalPrivacyControl: !!cfg.gpc };
new Function('window', 'document', 'location', 'navigator', 'Image', src)(window, document, location, navigator, Image);

for (const c of cfg.clicks) {
  let parent = null;
  for (const attrs of c.ancestors || []) parent = element('div', attrs, parent);
  const a = element('a', { href: c.href, ...(c.attrs || {}) }, parent);
  for (const h of handlers) h({ target: a });
}
process.stdout.write(JSON.stringify(events) + '\n');
