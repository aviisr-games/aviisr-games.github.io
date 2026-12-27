/* The visible "Language" label names the select (the engine adds an English aria-label).
 * Store button order per platform lives in assets/play-badge.js. Fails silently. */
(function () {
  'use strict';
  try {
    var sel = document.getElementById('lang-switcher');
    if (sel) sel.removeAttribute('aria-label');
  } catch (e) {}
})();
