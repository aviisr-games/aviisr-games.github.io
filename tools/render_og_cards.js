// Re-renders the four game share images (1200x630 JPEG, under 120 KB) on each game's palette.
// Run from anywhere: node tools/render_og_cards.js  (needs Playwright and Google Chrome; paths below)
const PW = process.env.PLAYWRIGHT_PATH || '/Volumes/DevSSD/work/website-excellence-audit-2026-12-05/evidence/ux/node_modules/playwright';
const { chromium } = require(PW);
const fs = require('fs');
const path = require('path');
const ROOT = path.resolve(__dirname, '..');
const AUDIT = '/Volumes/DevSSD/work/website-excellence-audit-2026-12-05';
const SRC = AUDIT + '/evidence/artifacts/repo-src';
const M = AUDIT + '/tmp/a3-masters';
const b64 = (p) => fs.readFileSync(p).toString('base64');
const png = (p) => `data:image/png;base64,${b64(p)}`;

const cards = [
  { out: 'middle-east-2030.jpg', icon: png(SRC + '/me2030-AppIcon.png'),
    bg: 'radial-gradient(circle at 20% 20%,#FBF6EA 0%,#E4D7BD 100%)', title: '#1B1A17', sub: '#3B3629', foot: '#8F1D17', shadow: 'rgba(27,26,23,0.35)',
    t: 'Middle East 2030:<br>Politics Sim', s: "Govern one month at a time. Read tomorrow's front page.", f: 'On Google Play &amp; App Store · aviisrgames.com' },
  { out: 'ninely.jpg', icon: png(M + '/ninely_repo_1024.png'),
    bg: 'radial-gradient(circle at 20% 20%,#232A52 0%,#101426 100%)', title: '#FFFFFF', sub: '#E2E8F0', foot: '#F2C94C', shadow: 'rgba(0,0,0,0.45)',
    t: 'Ninely: Sudoku &amp;<br>Logic Puzzle', s: 'Sudoku that explains every move.', f: 'On Google Play · aviisrgames.com' },
  { out: 'paper-route.jpg', icon: png(M + '/mpr_repo_appicon.png'),
    bg: 'radial-gradient(circle at 20% 20%,#FFC77D 0%,#F7894A 100%)', title: '#231712', sub: '#3A2014', foot: '#6E0B09', shadow: 'rgba(60,20,5,0.35)',
    t: 'Morning Paper Route:<br>Bike Game', s: 'Ride, throw, deliver before sunrise.', f: 'On Google Play &amp; App Store · aviisrgames.com' },
  { out: 'baylight.jpg', icon: png(SRC + '/baylight-icon_512.png'),
    bg: 'radial-gradient(circle at 20% 20%,#1E2F52 0%,#0A1222 100%)', title: '#EAF0FF', sub: '#C9D5F0', foot: '#FFD23F', shadow: 'rgba(0,0,0,0.5)',
    t: 'Baylight: Parcel Sort<br>Puzzle', s: 'Tap a bay, match the colors, ship the truck.', f: 'On Google Play &amp; App Store · aviisrgames.com' },
];


// Share images of the six studio notes (assets/og/note-<slug>.jpg, under 150 KB), from the game art in assets/.
// Run: node tools/render_og_cards.js notes
const webp = (p) => `data:image/webp;base64,${b64(path.join(ROOT, p))}`;
const dark = { bg: '#101426', title: '#FFFFFF', sub: '#C9D1EA' };
const notes = [
  { slug: 'ninely-technique-ladder', game: 'ninely', shot: 2, accent: '#F2C94C', ...dark, t: 'The Ninely technique ladder: how difficulty is graded' },
  { slug: 'rayvane-light-puzzles', game: 'rayvane', shot: 1, accent: '#3DD6A3', ...dark, t: 'How RayVane\u2019s light puzzles are designed and checked' },
  { slug: 'morning-paper-route-design', game: 'paper-route', shot: 1, accent: '#FF8A5C', ...dark, t: 'Designing Morning Paper Route: one thumb to steer, one to throw' },
  { slug: 'ninely-daily-puzzle', game: 'ninely', shot: 1, accent: '#F2C94C', ...dark, t: 'How the Ninely daily puzzle is made' },
  { slug: 'baylight-dock-solver', game: 'baylight', shot: 1, accent: '#FFD23F', ...dark, t: 'Building a solver\u2011checked puzzle for the browser' },
  { slug: 'middle-east-2030-design', game: 'middle-east-2030', shot: 1, accent: '#D9B86C', ...dark, t: 'Designing Middle East 2030: one decision a month and a morning paper' },
];
const noteCard = (n) => `<!doctype html><html><body style="margin:0;width:1200px;height:630px;overflow:hidden;background:${n.bg};position:relative;font-family:-apple-system,BlinkMacSystemFont,'Helvetica Neue',Arial,sans-serif;color:${n.title};">
  <div style="position:absolute;left:0;top:0;width:18px;height:630px;background:${n.accent}"></div>
  <div style="position:absolute;left:80px;top:60px;width:720px;height:510px;display:flex;flex-direction:column;justify-content:space-between;">
    <div style="display:flex;align-items:center;gap:22px;font-size:32px;font-weight:700;color:${n.accent}"><img src="${webp(`assets/icons/${n.game}.webp`)}" style="width:96px;height:96px;border-radius:22px">Studio notes</div>
    <div style="font-size:64px;font-weight:800;line-height:1.14;letter-spacing:-0.02em;">${n.t}</div>
    <div style="font-size:30px;font-weight:600;color:${n.sub}">aviisr games · aviisrgames.com/notes</div>
  </div>
  <img src="${webp(`assets/screens/${n.game}-${n.shot}.webp`)}" style="position:absolute;right:56px;top:45px;width:300px;height:auto;border-radius:34px;box-shadow:0 0 0 8px #2A314F,0 24px 60px rgba(0,0,0,.55);">
</body></html>`;

const notesRun = process.argv[2] === 'notes';

// Large transparent PNGs of the studio logo for the press kit (site/press-src/studio).
// Run: node tools/render_og_cards.js logos
const logos = [['wordmark-dark', 2400], ['wordmark-light', 2400], ['mark', 1024], ['mark-light', 1024]];
async function renderLogos(br) {
  for (const [name, width] of logos) {
    const svg = fs.readFileSync(path.join(ROOT, 'assets/logo', `${name}.svg`), 'utf8');
    const [, , w, h] = svg.match(/viewBox="([^"]+)"/)[1].split(/[ ,]+/).map(Number);
    const height = Math.round(width * h / w);
    const pg = await br.newPage({ viewport: { width, height } });
    await pg.setContent(`<body style="margin:0"><img style="display:block;width:${width}px;height:${height}px" src="data:image/svg+xml;base64,${Buffer.from(svg).toString('base64')}"></body>`);
    const out = path.join(ROOT, 'site/press-src/studio', `${name}.png`);
    await pg.screenshot({ path: out, omitBackground: true });
    console.log(path.basename(out), width, height, fs.statSync(out).size, 'bytes');
    await pg.close();
  }
}

(async () => {
  const br = await chromium.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true });
  if (process.argv[2] === 'logos') { await renderLogos(br); await br.close(); return; }
  for (const c of notesRun ? notes : cards) {
    const ctx = await br.newContext({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
    const pg = await ctx.newPage();
    await pg.setContent(notesRun ? noteCard(c) : `<!doctype html><html><body style="margin:0;width:1200px;height:630px;background:${c.bg};display:flex;align-items:center;padding:0 90px;box-sizing:border-box;font-family:-apple-system,BlinkMacSystemFont,'Helvetica Neue',Arial,sans-serif;color:${c.title};gap:70px;">
      <img src="${c.icon}" style="width:260px;height:260px;border-radius:54px;box-shadow:0 18px 40px ${c.shadow};flex:none;">
      <div>
        <div style="font-size:64px;font-weight:800;line-height:1.12;letter-spacing:-0.02em;">${c.t}</div>
        <div style="font-size:32px;font-weight:400;color:${c.sub};margin-top:20px;line-height:1.3;">${c.s}</div>
        <div style="font-size:27px;font-weight:600;color:${c.foot};margin-top:24px;">${c.f}</div>
      </div>
    </body></html>`);
    const out = path.join(ROOT, 'assets/og', notesRun ? `note-${c.slug}.jpg` : c.out);
    let q = 88;
    for (; q >= 60; q -= 4) {
      await pg.screenshot({ path: out, type: 'jpeg', quality: q });
      if (fs.statSync(out).size < (notesRun ? 150 : 120) * 1024) break;
    }
    console.log(path.basename(out), 'quality', q, fs.statSync(out).size, 'bytes');
    await ctx.close();
  }
  await br.close();
})();
