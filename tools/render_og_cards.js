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

(async () => {
  const br = await chromium.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true });
  for (const c of cards) {
    const ctx = await br.newContext({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
    const pg = await ctx.newPage();
    await pg.setContent(`<!doctype html><html><body style="margin:0;width:1200px;height:630px;background:${c.bg};display:flex;align-items:center;padding:0 90px;box-sizing:border-box;font-family:-apple-system,BlinkMacSystemFont,'Helvetica Neue',Arial,sans-serif;color:${c.title};gap:70px;">
      <img src="${c.icon}" style="width:260px;height:260px;border-radius:54px;box-shadow:0 18px 40px ${c.shadow};flex:none;">
      <div>
        <div style="font-size:64px;font-weight:800;line-height:1.12;letter-spacing:-0.02em;">${c.t}</div>
        <div style="font-size:32px;font-weight:400;color:${c.sub};margin-top:20px;line-height:1.3;">${c.s}</div>
        <div style="font-size:27px;font-weight:600;color:${c.foot};margin-top:24px;">${c.f}</div>
      </div>
    </body></html>`);
    const out = path.join(ROOT, 'assets/og', c.out);
    let q = 88;
    for (; q >= 60; q -= 4) {
      await pg.screenshot({ path: out, type: 'jpeg', quality: q });
      if (fs.statSync(out).size < 120 * 1024) break;
    }
    console.log(c.out, 'quality', q, fs.statSync(out).size, 'bytes');
    await ctx.close();
  }
  await br.close();
})();
