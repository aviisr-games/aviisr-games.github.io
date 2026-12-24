/*
 * Store buttons (shared component).
 * Official pair, once per page, Apple first:
 *   <div class="stores" data-slot="hero">
 *     <a class="appstore-badge" href="APPLE" target="_blank" rel="noopener noreferrer" aria-label="Download NAME on the App Store"><img data-appstore-badge src="/assets/badges/app-store-en.svg" alt="" width="132" height="44"></a>
 *     <a class="play-badge" href="PLAY"><img data-play-badge data-app="NAME" src="/assets/badges/google-play-en.png" alt="Get it on Google Play: NAME" width="170" height="66"></a>
 *   </div>
 * Every further spot: <p class="store-text" data-slot="mid|end|card"> with two <a class="store-link">.
 * Both badge images are the official, unaltered artwork in the page language. The alt text and the aria-label
 * name the app, so screen-reader link lists can tell the buttons apart.
 * Android: the App Store badge in .stores is hidden and Google Play comes first in .store-text.
 * iPhone, iPad, desktop and no-JS: the HTML order. window.aviisrStores() re-applies after markup is added.
 */
(function () {
  'use strict';
  var FILE = { en: 'en', he: 'iw', ar: 'ar' };
  var ALT = { en: 'Get it on Google Play', he: 'השיגו ב-Google Play', ar: 'احصل عليه من Google Play' };
  // Apple's artwork: the rendered width at 44px high differs per language. Apple has no Arabic badge.
  var APPLE_WIDTH = {
    en: 132, he: 127, de: 132, fr: 139, es: 132, it: 132, nl: 132, 'pt-br': 132, tr: 166, ru: 132,
    ja: 120, ko: 143, 'zh-tw': 120, 'zh-cn': 120, sv: 132, da: 132, nb: 132, fi: 157
  };
  var APPLE_ARIA = { en: 'Download {name} on the App Store', he: 'הורדת {name} מ-App Store', ar: 'نزّل {name} من App Store' };
  var ARIA_NAME = /^(?:Download (.+) on the App Store|הורדת (.+) מ-App Store|نزّل (.+) من App Store)$/;
  var android = /Android/.test(navigator.userAgent || '');
  function set(el, name, value) {
    if (el.getAttribute(name) !== value) el.setAttribute(name, value);
  }
  function syncApple(full) {
    var key = APPLE_WIDTH[full] ? full : full.split('-')[0];
    if (!APPLE_WIDTH[key]) key = 'en';
    var imgs = document.querySelectorAll('img[data-appstore-badge]');
    for (var i = 0; i < imgs.length; i++) {
      set(imgs[i], 'src', '/assets/badges/app-store-' + key + '.svg');
      set(imgs[i], 'width', String(APPLE_WIDTH[key]));
      var link = imgs[i].parentNode;
      var found = ARIA_NAME.exec(link.getAttribute('aria-label') || '');
      var aria = APPLE_ARIA[full.split('-')[0]];
      if (found && aria) set(link, 'aria-label', aria.replace('{name}', found[1] || found[2] || found[3]));
    }
  }
  function platform() {
    if (!android) return;
    var apple = document.querySelectorAll('.stores .appstore-badge');
    for (var i = 0; i < apple.length; i++) {
      if (apple[i].parentNode.querySelector('.play-badge')) apple[i].hidden = true;
    }
    var rows = document.querySelectorAll('.store-text');
    for (var j = 0; j < rows.length; j++) {
      var play = rows[j].querySelector('a[href*="play.google.com"]');
      if (play && rows[j].firstElementChild !== play) rows[j].insertBefore(play, rows[j].firstElementChild);
    }
  }
  function sync() {
    var full = (document.documentElement.lang || 'en').toLowerCase();
    var lang = full.split('-')[0];
    if (!FILE[lang]) lang = 'en';
    var imgs = document.querySelectorAll('img[data-play-badge]');
    for (var i = 0; i < imgs.length; i++) {
      set(imgs[i], 'src', '/assets/badges/google-play-' + FILE[lang] + '.png');
      var app = imgs[i].getAttribute('data-app');
      imgs[i].alt = ALT[lang] + (app ? ': ' + app : '');
    }
    syncApple(full);
  }
  function run() {
    sync();
    platform();
  }
  window.aviisrStores = run;
  run();
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run);
  new MutationObserver(sync).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
})();
