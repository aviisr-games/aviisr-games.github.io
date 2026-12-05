/* PageTease (18+) age gate. Owner decision D-02, 2026-12-05.
 * Content pages under /pagetease/ load this file first. Readers who have not confirmed
 * their age are sent to the gate page (/pagetease/). The answer is kept only in this
 * browser (localStorage); nothing is sent anywhere and no cookie is set.
 */
(function () {
  var KEY = 'aviisr_pagetease_age_ok';
  var GATE = '/pagetease/';
  function confirmed() {
    try { return window.localStorage.getItem(KEY) === '1'; } catch (e) { return false; }
  }
  window.PageTeaseAgeGate = {
    key: KEY,
    confirm: function (next) {
      try { window.localStorage.setItem(KEY, '1'); } catch (e) { /* private mode: still continue */ }
      var safe = (typeof next === 'string' && next.indexOf('/pagetease/') === 0 && next.indexOf('//') === -1) ? next : GATE + 'about/';
      window.location.replace(safe);
    },
    decline: function () { window.location.replace('/'); }
  };
  var path = window.location.pathname;
  var isGate = path === GATE || path === GATE + 'index.html';
  if (!isGate && !confirmed()) {
    window.location.replace(GATE + '?next=' + encodeURIComponent(path));
  }
})();
