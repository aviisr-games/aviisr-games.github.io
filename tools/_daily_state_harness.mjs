// Runs ninely/play/daily-state.js scenarios in the current TZ and prints the results as JSON.
import {createRequire} from 'node:module';
const D = createRequire(import.meta.url)(process.env.STATE_JS);
const puzzle = '0'.repeat(80) + '5';
const solution = '1'.repeat(80) + '5';
const day = (date, extra = {}) => ({date, puzzle, cells: solution, secs: 90, hints: 1, solved: true, hinted: [], ...extra});

function memory(initial) {
  const data = new Map(initial === undefined ? [] : [[D.KEY, initial]]);
  return {data, getItem: k => data.has(k) ? data.get(k) : null, setItem: (k, v) => data.set(k, v), removeItem: k => data.delete(k)};
}
// Streak (current, best) after solving each date in turn, through real storage.
function solve(dates) {
  const mem = memory(), store = D.createStore(() => mem);
  return dates.map(d => { const s = store.save(day(d)).streak; return [s.current, s.best]; });
}
const out = {
  consecutive: solve(['2026-12-30', '2026-12-31', '2027-01-01']),
  leap: solve(['2028-02-28', '2028-02-29', '2028-03-01']),
  dst: solve(['2027-03-25', '2027-03-26', '2027-03-27', '2027-03-28', '2027-10-30', '2027-10-31', '2027-11-01']),
  skipped: solve(['2026-12-01', '2026-12-02', '2026-12-04', '2026-12-05']),
  repeated: solve(['2026-12-01', '2026-12-01', '2026-12-02', '2026-12-02']),
  back: solve(['2026-12-10', '2026-12-07', '2026-12-08', '2026-12-09', '2026-12-10', '2026-12-11']),
  shown: ['2026-12-10', '2026-12-11', '2026-12-12', '2026-12-08'].map(t =>
    D.shownStreak({current: 4, best: 6, last: '2026-12-10', seen: '2026-12-10'}, t)),
  countdown: [
    D.clock(D.msUntilNext('2026-12-23', new Date(2026, 11, 23, 23, 59, 0))),
    D.msUntilNext('2026-12-23', new Date(2026, 11, 24, 0, 0, 1)),
    D.msUntilNext('2027-03-26', new Date(2027, 2, 26, 0, 0, 0)) / 3600000,
    D.msUntilNext('2027-03-14', new Date(2027, 2, 14, 0, 0, 0)) / 3600000,
  ],
  badDates: ['2026-02-30', '2026-1-1', '', null].map(D.dayNumber),
  corrupted: ['', 'x{', 'null', '[]', '{"v":2,"streak":{"current":9,"best":9,"last":null}}',
    '{"v":1,"day":{"date":"2026-12-01","cells":"12"},"streak":{"current":-1,"best":"9","last":"soon"}}']
    .map(raw => JSON.stringify(D.parse(raw)) === JSON.stringify(D.emptyState())),
};
// Blocked storage: every access throws, and nothing breaks.
const blocked = D.createStore(() => { throw new Error('SecurityError'); });
out.blocked = [blocked.load().day, blocked.save(day('2026-12-01')).streak.current, blocked.clear() === undefined];
const full = D.createStore(() => ({getItem: () => null, setItem: () => { throw new Error('quota'); }, removeItem: () => {}}));
out.quota = full.save(day('2026-12-01')).streak.current;
// Resume, old days dropped, a solved result is never overwritten, clear removes everything.
const mem = memory(), store = D.createStore(() => mem);
const unsolved = day('2026-12-01', {solved: false, cells: '2' + '0'.repeat(79) + '5', secs: 42, hinted: [0]});
store.save(unsolved);
const resume = (d, p = puzzle) => D.resumable(store.load(), d, p, solution);
out.resume = [resume('2026-12-01'), resume('2026-12-02'), resume('2026-12-01', '1' + '0'.repeat(79) + '5')];
out.givensChanged = D.resumable({day: {...unsolved, cells: '0'.repeat(81)}}, '2026-12-01', puzzle, solution);
out.falseSolved = D.resumable({day: day('2026-12-01', {cells: puzzle})}, '2026-12-01', puzzle, solution).solved;
store.save(day('2026-12-02', {secs: 100}));
store.save(day('2026-12-02', {solved: false, secs: 5}));
store.save(day('2026-12-01', {secs: 7}));
out.kept = [store.load().day.date, store.load().day.secs, store.load().day.solved];
out.keys = [...mem.data.keys()];
store.clear();
out.cleared = [...mem.data.keys()];
// An old day is dropped on the next visit, today's is left alone, and an idle first visit stores nothing.
const aged = memory(), agedStore = D.createStore(() => aged);
agedStore.prune('2026-12-05');
const untouched = [...aged.data.keys()];
agedStore.save(day('2026-12-04'));
agedStore.prune('2026-12-04');
const today = agedStore.load().day.date;
agedStore.prune('2026-12-05');
out.pruned = [untouched, today, agedStore.load().day, agedStore.load().streak.current, agedStore.load().streak.last];
console.log(JSON.stringify(out));
