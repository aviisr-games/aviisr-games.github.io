/* Daily puzzle progress and streak, kept only in this browser under one versioned localStorage key.
 * Only the daily puzzle is stored (practice boards never are). Nothing here sends anything anywhere.
 * The date is always passed in as 'YYYY-MM-DD' (the visitor's local calendar day). */
(function (root) {
  'use strict';
  var KEY = 'ninely_daily';
  var VERSION = 1;

  // Calendar day index of 'YYYY-MM-DD', or null. UTC arithmetic, so DST never changes a day difference.
  function dayNumber(key) {
    var m = typeof key === 'string' && /^(\d{4})-(\d{2})-(\d{2})$/.exec(key);
    if (!m) return null;
    var t = Date.UTC(+m[1], +m[2] - 1, +m[3]);
    return new Date(t).toISOString().slice(0, 10) === key ? t / 86400000 : null;
  }

  function count(n) { return typeof n === 'number' && n >= 0 && n <= 1e7 && Math.floor(n) === n; }

  function emptyState() {
    return { v: VERSION, day: null, streak: { current: 0, best: 0, last: null, seen: null } };
  }

  // Anything unreadable, of another version or out of shape is dropped.
  function parse(raw) {
    var state = emptyState(), data;
    try { data = JSON.parse(raw); } catch (e) { return state; }
    if (!data || data.v !== VERSION) return state;
    var s = data.streak, d = data.day;
    if (s && count(s.current) && count(s.best) && (s.last === null || dayNumber(s.last) !== null)) {
      state.streak = { current: s.current, best: Math.max(s.best, s.current), last: s.last,
                       seen: dayNumber(s.seen) !== null ? s.seen : s.last };
    }
    if (d && dayNumber(d.date) !== null && typeof d.puzzle === 'string' && /^\d{81}$/.test(d.puzzle) &&
        typeof d.cells === 'string' && /^\d{81}$/.test(d.cells) && count(d.secs) && count(d.hints) && Array.isArray(d.hinted)) {
      state.day = { date: d.date, puzzle: d.puzzle, cells: d.cells, secs: d.secs, hints: d.hints, solved: d.solved === true,
                    hinted: d.hinted.filter(function (i) { return count(i) && i < 81; }) };
    }
    return state;
  }

  // The saved progress for exactly this day and puzzle, or null.
  function resumable(state, date, puzzle, solution) {
    var d = state.day;
    if (!d || d.date !== date || d.puzzle !== puzzle) return null;
    for (var i = 0; i < 81; i++) {
      if (puzzle.charAt(i) !== '0' && d.cells.charAt(i) !== puzzle.charAt(i)) return null;
    }
    if (d.solved && d.cells !== solution) d.solved = false;
    return d;
  }

  // Credit a solved daily to its own date. A day on or before the last solved day, or before a day already
  // played on this device (clock moved back), changes nothing.
  function recordSolve(streak, date) {
    var day = dayNumber(date);
    if (day === null) return streak;
    if (streak.seen !== null && day < dayNumber(streak.seen)) return streak;
    if (streak.last !== null && day <= dayNumber(streak.last)) return streak;
    var current = streak.last !== null && day - dayNumber(streak.last) === 1 ? streak.current + 1 : 1;
    return { current: current, best: Math.max(streak.best, current), last: date, seen: date };
  }

  // The streak as of today: it is over once a whole day has passed without a solve.
  function shownStreak(streak, today) {
    if (streak.last === null) return 0;
    return dayNumber(today) - dayNumber(streak.last) > 1 ? 0 : streak.current;
  }

  // Milliseconds from `now` to the local midnight that ends the puzzle's day (0 once it has passed).
  function msUntilNext(date, now) {
    var p = date.split('-');
    return Math.max(0, new Date(+p[0], +p[1] - 1, +p[2] + 1).getTime() - now.getTime());
  }

  function clock(ms) {
    var s = Math.ceil(ms / 1000);
    return [Math.floor(s / 3600), Math.floor(s / 60) % 60, s % 60].map(function (n) { return n < 10 ? '0' + n : '' + n; }).join(':');
  }

  // Every call reads the key again, so two open tabs never overwrite each other with stale data.
  // `getStorage` may throw (blocked storage); the game then simply remembers nothing after a reload.
  function createStore(getStorage) {
    function load() {
      try { return parse(getStorage().getItem(KEY)); } catch (e) { return emptyState(); }
    }
    function write(state) {
      try { getStorage().setItem(KEY, JSON.stringify(state)); } catch (e) { /* blocked or full */ }
    }
    return {
      load: load,
      // Drops a saved day from before today; the streak stays. Writes only if there was something to drop.
      prune: function (today) {
        var state = load();
        if (!state.day || dayNumber(state.day.date) >= dayNumber(today)) return;
        state.day = null;
        write(state);
      },
      // Saves the day's progress and, when solved, credits the streak. Returns the state as it now stands.
      save: function (day) {
        var state = load(), old = state.day;
        if (day.solved) state.streak = recordSolve(state.streak, day.date);
        if (state.streak.seen === null || dayNumber(day.date) > dayNumber(state.streak.seen)) state.streak.seen = day.date;
        // Never replace a later day, or a solved result, with older or unsolved progress.
        if (!old || dayNumber(day.date) > dayNumber(old.date) || (day.date === old.date && !old.solved)) state.day = day;
        write(state);
        return state;
      },
      clear: function () {
        try { getStorage().removeItem(KEY); } catch (e) { /* nothing was stored */ }
      }
    };
  }

  var api = { KEY: KEY, dayNumber: dayNumber, parse: parse, emptyState: emptyState, resumable: resumable,
              recordSolve: recordSolve, shownStreak: shownStreak, msUntilNext: msUntilNext, clock: clock, createStore: createStore };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.NinelyDaily = api;
})(this);
