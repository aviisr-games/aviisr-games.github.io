/*
 * Aggregate, cookieless page and store-click counter for aviisrgames.com.
 *
 * Off by default: nothing is sent until ENDPOINT is set to a GoatCounter
 * count URL (https://<code>.goatcounter.com/count). GoatCounter stores no
 * cookies and no personal data; we send only the path, an event name and
 * the referrer's origin.
 *
 * Never loaded on /mila/** or /mispar/** (children's apps) or on privacy/support pages.
 * The /mila/ and /mispar/ check below is a second guard in case the include is copied
 * there by mistake. Visitors with Do Not Track or Global Privacy Control
 * are not counted.
 *
 * Incoming ?utm_source=&utm_medium=&utm_campaign= on a landing page are
 * forwarded onto the store links (badges and text links) and onto same-origin
 * page links, so the campaign survives moving between pages. Nothing is stored:
 * the tags only travel in the URL. Never forwarded to Mila, Mispar, PageTease, privacy
 * or support pages, anchors, mail links or files, and never from or to a page
 * that carries ads, so no tag reaches an ad page address.
 * Without a valid utm_campaign
 * every link is left unchanged. This is not counting and still runs when the
 * counter is off or the visitor has DNT/GPC set.
 */
(function () {
  'use strict';

  var ENDPOINT = 'https://aviisrgames.goatcounter.com/count';
  var APPLE_PT = '129578315';
  var UTM_RE = /^[A-Za-z0-9][A-Za-z0-9_.-]{0,79}$/;

  // Playables call this defensively: if (window.aviisrCount) window.aviisrCount('play_start/ninely');
  // It stays a no-op whenever the counter is disabled (see the guards below).
  window.aviisrCount = function () {};

  if (/^\/(mila|mispar)(\/|$)/.test(location.pathname)) return;

  // Product and destination exclusions (Mila and Mispar are COPPA-protected and never tracked from any surface).
  var EXCLUDED_PACKAGES = { 'com.aviisr.mila': true, 'com.aviisr.mispar': true };
  var EXCLUDED_APPLE_IDS = { '6827490842': true };
  function isExcludedLink(a) {
    if (!a) return false;
    if (a.closest && a.closest('[data-world="mila"], [data-world="mispar"], [data-no-count]')) return true;
    var href = a.getAttribute('href') || a.href || '';
    var pm = /[?&]id=([\w.]+)/.exec(href);
    if (pm && EXCLUDED_PACKAGES[pm[1]]) return true;
    var am = /apps\.apple\.com\/(?:[a-z]{2}\/)?app\/(?:[\w-]+\/)?id(\d+)/i.exec(href);
    if (am && EXCLUDED_APPLE_IDS[am[1]]) return true;
    try {
      var u = new URL(href, location.href);
      if (u.origin === location.origin && /^\/(mila|mispar)(\/|$)/.test(u.pathname)) return true;
    } catch (e) { /* ignore */ }
    return false;
  }

  function utmValue(name) {
    try {
      var v = new URLSearchParams(location.search).get(name);
      if (v && UTM_RE.test(v)) return v;
    } catch (e) { /* ignore */ }
    return '';
  }

  function campaign() {
    return utmValue('utm_campaign');
  }

  // Forward landing-page UTMs onto store badges. No-ops when utm_campaign is absent or unsafe.
  function applyIncomingUtm() {
    try {
      var source = utmValue('utm_source');
      var medium = utmValue('utm_medium');
      var camp = campaign();
      if (!camp) return;
      var playLinks = document.querySelectorAll('a.play-badge[href*="play.google.com/store/apps/details"], ' +
        'a.store-link[href*="play.google.com/store/apps/details"], .guide-store a[href*="play.google.com/store/apps/details"]');
      for (var i = 0; i < playLinks.length; i++) {
        if (isExcludedLink(playLinks[i])) continue;
        try {
          var u = new URL(playLinks[i].href, location.href);
          if (source) u.searchParams.set('utm_source', source);
          if (medium) u.searchParams.set('utm_medium', medium);
          u.searchParams.set('utm_campaign', camp);
          var refParts = [];
          if (source) refParts.push('utm_source=' + source);
          if (medium) refParts.push('utm_medium=' + medium);
          refParts.push('utm_campaign=' + camp);
          u.searchParams.set('referrer', refParts.join('&'));
          playLinks[i].setAttribute('href', u.toString());
        } catch (err) { /* ignore one link */ }
      }
      var appleLinks = document.querySelectorAll('a.appstore-badge[href*="apps.apple.com/"], a.store-link[href*="apps.apple.com/"], .guide-store a[href*="apps.apple.com/"]');
      for (var j = 0; j < appleLinks.length; j++) {
        if (isExcludedLink(appleLinks[j])) continue;
        try {
          var a = new URL(appleLinks[j].href, location.href);
          a.searchParams.set('pt', APPLE_PT);
          a.searchParams.set('ct', camp);
          a.searchParams.set('mt', '8');
          appleLinks[j].setAttribute('href', a.toString());
        } catch (err) { /* ignore one link */ }
      }
    } catch (e) { /* never throw into the page */ }
  }
  applyIncomingUtm();

  // Carry the campaign to the next page of this site, in the URL only.
  var NO_FORWARD_RE = /(^|\/)(mila|mispar|pagetease|privacy|support)(\.html|\/|$)/i;
  // The pages that carry ads (tools/test_phase2_play.py keeps this list exact).
  var AD_PAGE_RE = /^\/(ninely\/strategy\/[a-z0-9-]+|middle-east-2030\/guide)(\/(index\.html)?)?$/;
  function forwardToPage(a) {
    try {
      var camp = campaign();
      if (!camp || !a || a.getAttribute('download') !== null) return;
      var raw = a.getAttribute('href');
      if (!raw || raw.charAt(0) === '#' || isExcludedLink(a)) return;
      var u = new URL(raw, location.href);
      if ((u.protocol !== 'https:' && u.protocol !== 'http:') || u.origin !== location.origin) return;
      if (NO_FORWARD_RE.test(u.pathname) || AD_PAGE_RE.test(u.pathname)) return;
      var file = /\.([A-Za-z0-9]+)$/.exec(u.pathname);
      if (file && file[1].toLowerCase() !== 'html') return;
      if (/[?&]utm_[a-z]+=/i.test(u.search)) return;
      var source = utmValue('utm_source');
      var medium = utmValue('utm_medium');
      if (source) u.searchParams.set('utm_source', source);
      if (medium) u.searchParams.set('utm_medium', medium);
      u.searchParams.set('utm_campaign', camp);
      a.setAttribute('href', u.pathname + u.search + u.hash);
    } catch (e) { /* never throw into the page */ }
  }
  if (campaign() && !AD_PAGE_RE.test(location.pathname)) {
    var pageLinks = document.querySelectorAll('a[href]');
    for (var n = 0; n < pageLinks.length; n++) forwardToPage(pageLinks[n]);
    // Links that a page script adds or changes later are handled when they are used.
    var forwardOnUse = function (e) {
      forwardToPage(e.target && e.target.closest ? e.target.closest('a[href]') : null);
    };
    document.addEventListener('click', forwardOnUse, true);
    document.addEventListener('auxclick', forwardOnUse, true);
  }

  if (!ENDPOINT) return;
  if (navigator.doNotTrack === '1' || window.doNotTrack === '1' || navigator.globalPrivacyControl === true) return;

  function send(path, isEvent) {
    var q = 'p=' + encodeURIComponent(path) + (isEvent ? '&e=true' : '');
    if (!isEvent && document.referrer) {
      try { q += '&r=' + encodeURIComponent(new URL(document.referrer).origin); } catch (e) { /* ignore */ }
    }
    q += '&rnd=' + Math.random().toString(36).slice(2);
    var img = new Image();
    img.referrerPolicy = 'no-referrer';
    img.src = ENDPOINT + '?' + q;
  }

  // Named events: path-like names only (no ids, no free text), each sent at most once per page view.
  var NAME_RE = /^[a-z_]+(\/[A-Za-z0-9_-][A-Za-z0-9_.-]*){1,3}$/;
  var seen = {};
  function count(name) {
    try {
      if (typeof name !== 'string' || name.length > 80 || !NAME_RE.test(name)) return;
      if (/mila|mispar|6827490842/i.test(name)) return;
      if (seen[name]) return;
      seen[name] = true;
      send(name, true);
    } catch (e) { /* never throw into the page */ }
  }
  window.aviisrCount = count;

  send(location.pathname, false);

  // qr_land/<page>: a phone opened this page from the desktop QR code (?src=qr).
  if (/[?&]src=qr(&|$)/.test(location.search)) send('qr_land' + location.pathname, true);
  // yt_land/<page>: the visitor came from a link on the aviisr games YouTube channel (?src=yt).
  if (/[?&]src=yt(&|$)/.test(location.search)) send('yt_land' + location.pathname, true);

  // store_click/<package-or-id>/<page>[/<campaign>]: once per link per page view (excluding Mila).
  // Play ids stay as the Android package; App Store ids are prefixed with "id".
  // A valid incoming utm_campaign is appended so clicks can be split in GoatCounter.
  // Without a campaign, the Play event path is unchanged from before this change.
  var clicked = {};
  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[href*="play.google.com/store/apps/details"], a[href*="apps.apple.com/"]') : null;
    if (!a || isExcludedLink(a)) return;
    var href = a.href || a.getAttribute('href') || '';
    var isPlay = href.indexOf('play.google.com/store/apps/details') !== -1;
    var apple = /apps\.apple\.com\/(?:[a-z]{2}\/)?app\/(?:[\w-]+\/)?id(\d+)/i.exec(href);
    if (!isPlay && !apple) return;
    var id;
    if (isPlay) {
      var m = /[?&]id=([\w.]+)/.exec(href);
      id = m ? m[1] : 'unknown';
      if (EXCLUDED_PACKAGES[id]) return;
    } else {
      id = 'id' + apple[1];
      if (EXCLUDED_APPLE_IDS[apple[1]]) return;
    }
    var key = id + location.pathname;
    if (clicked[key]) return;
    clicked[key] = true;
    var path = 'store_click/' + id + location.pathname;
    var camp = campaign();
    if (camp) {
      if (path.charAt(path.length - 1) !== '/') path += '/';
      path += camp;
    }
    send(path, true);
  }, true);

  // store_pos/<app>/<page>/<slot>: which Google Play badge position was clicked, once per slot per page view.
  // Separate from store_click so that event stays comparable. Google Play only: the privacy page names
  // "Google Play outbound clicks", so App Store clicks get no new event.
  // The slot comes from data-slot, else from the surrounding block; order matters (a win card also has a store class).
  var APPS = {
    'com.aviisrgames.ninely': 'ninely', 'com.aviisrgames.middleeast2030': 'me2030',
    'com.aviisrgames.baylight': 'baylight', 'com.aviisr.paperroute': 'paper-route',
    'com.aviisrgames.beamwise': 'rayvane'
  };
  var SLOTS = [
    ['#end-card, #win-box', 'playable-win'],
    ['.mast', 'hero'],
    ['.practice-cta, .store-cta, .store-banner, .store-links', 'end']
  ];
  function slotOf(a) {
    var marked = a.closest('[data-slot]');
    if (marked) {
      var v = marked.getAttribute('data-slot');
      return /^(hero|mid|end|card|playable-win)$/.test(v) ? v : 'other';
    }
    for (var i = 0; i < SLOTS.length; i++) {
      if (a.closest(SLOTS[i][0])) return SLOTS[i][1];
    }
    return 'other';
  }
  document.addEventListener('click', function (e) {
    try {
      var a = e.target && e.target.closest ? e.target.closest('a[href*="play.google.com/store/apps/details"]') : null;
      if (!a || isExcludedLink(a)) return;
      var m = /[?&]id=([\w.]+)/.exec(a.href || a.getAttribute('href') || '');
      if (!m || !APPS.hasOwnProperty(m[1])) return;
      var page = location.pathname.replace(/index\.html$/, '').replace(/^\/+|\/+$/g, '').replace(/[^A-Za-z0-9_-]+/g, '-');
      count('store_pos/' + APPS[m[1]] + '/' + (page || 'home') + '/' + slotOf(a));
    } catch (err) { /* ignore */ }
  }, true);

  // card_click/<game>/<play|hub>[/<lang>]: home page cards, derived from the link target (never /mila/).
  var CARDS = {
    '/ninely/play/': ['ninely', 'play'], '/ninely/': ['ninely', 'hub'],
    '/middle-east-2030/briefing/': ['me2030', 'play'], '/middle-east-2030/': ['me2030', 'hub'],
    '/baylight/dock/': ['baylight', 'play'], '/baylight/': ['baylight', 'hub'],
    '/paper-route/': ['paper-route', 'hub'],
    '/rayvane/': ['rayvane', 'hub'],
    '/teahouse/': ['teahouse', 'hub']
  };
  // Home pages: "/" (English, names unchanged) and one folder per language, whose code is appended to the event.
  var HOME_LANGS = '(ar|da|de|es|fi|fr|he|it|ja|ko|nb|nl|pt-br|ru|sv|tr|zh-cn|zh-tw)';
  var home = new RegExp('^/(?:' + HOME_LANGS + '/)?(?:index\\.html)?$').exec(location.pathname);
  var onHome = !!home;
  var homeLang = home && home[1] ? home[1] : '';
  // /he/ninely/ and /middle-east-2030/he/ are the same cards as /ninely/ and /middle-east-2030/.
  var LANG_PREFIX = new RegExp('^/' + HOME_LANGS + '(?=/)');
  var ME2030_LANG = new RegExp('^/middle-east-2030/' + HOME_LANGS + '/$');

  // contact_click/<page>: a mailto: link was clicked (page = path without slashes, "home" for /).
  document.addEventListener('click', function (e) {
    try {
      var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
      if (!a || isExcludedLink(a)) return;
      var href = a.getAttribute('href') || '';
      if (/^mailto:/i.test(href)) {
        var page = location.pathname.replace(/index\.html$/, '').replace(/^\/+|\/+$/g, '').replace(/[^A-Za-z0-9_.\/-]/g, '_');
        count('contact_click/' + (page || 'home'));
        return;
      }
      if (!onHome) return;
      var u = new URL(href, location.href);
      if (u.origin !== location.origin) return;
      var path = u.pathname.replace(/index\.html$/, '');
      if (/^\/(mila|mispar)(\/|$)/.test(path)) return;
      if (homeLang) path = path.replace(LANG_PREFIX, '').replace(ME2030_LANG, '/middle-east-2030/');
      var hit = CARDS.hasOwnProperty(path) ? CARDS[path] : null;
      if (hit) count('card_click/' + hit[0] + '/' + hit[1] + (homeLang ? '/' + homeLang : ''));
    } catch (err) { /* ignore */ }
  }, true);
})();
