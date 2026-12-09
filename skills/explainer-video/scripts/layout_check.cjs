#!/usr/bin/env node
/** Deterministic layout lint for an SVG stage exposing window.renderAt/window.duration. */
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');

const help = `Usage: layout_check.cjs FILE.html [options]
Samples window.renderAt(seconds) and reports, for visible SVG content in #stage:
  text-overlap   two text labels whose boxes intersect
  text-on-route  a stroked path/line crossing a text label
  route-in-card  a route passing through a card it neither starts nor ends in
  text-overflow  a label that starts inside a card but spills past its edge
  bounds         non-caption content outside 40px margins or into the caption band (y>915)
  sparse         (warning) content using under 55% of the safe area's width or height
Options:
  --step SECONDS       sampling interval, default 0.5
  --caption SELECTOR   caption group excluded from checks, default #caption; content starting at y>=900 is
                       always treated as the caption band
  --out FILE           write the JSON report here as well as a summary on stdout
  --shots DIR          also save a 1920x1080 PNG of the stage at every sampled time
  --playwright MODULE  package or module path (also PLAYWRIGHT_MODULE)
  --browser-bin PATH   Chromium executable (also BROWSER_EXECUTABLE)
Exits 1 when any error-level problem is found. Passing does not replace firsthand review.`;

async function main() {
  const args = process.argv.slice(2);
  if (!args.length || args.includes('--help')) { console.log(help); return; }
  const file = path.resolve(args.shift());
  const opt = {};
  const allowed = new Set(['step', 'caption', 'out', 'shots', 'playwright', 'browser-bin']);
  while (args.length) {
    const key = args.shift().replace(/^--/, '');
    if (!allowed.has(key) || !args.length) throw Error('Unknown/missing option. Use --help.');
    opt[key] = args.shift();
  }
  const step = Number(opt.step || 0.5);
  if (!(step > 0)) throw Error('--step must be positive');
  const {chromium} = require(opt.playwright || process.env.PLAYWRIGHT_MODULE || 'playwright');
  const browser = await chromium.launch({headless: true, executablePath: opt['browser-bin'] || process.env.BROWSER_EXECUTABLE});
  const pageErrors = [];
  const problems = new Map();
  let sparseFrames = 0, frames = 0;
  try {
    const page = await browser.newPage({viewport: {width: 1920, height: 1080}, deviceScaleFactor: 1});
    page.on('pageerror', e => pageErrors.push(e.message));
    await page.goto(pathToFileURL(file).href);
    await page.evaluate(async () => { await document.fonts.ready; if (typeof window.pause === 'function') window.pause(); });
    const duration = Number(await page.evaluate(() => window.duration));
    if (!(duration > 0)) throw Error('window.duration must be a positive number');
    for (let t = 0; t <= duration + 1e-6; t += step) {
      const time = Math.min(t, Math.max(0, duration - 0.001));
      const found = await page.evaluate(([time, captionSelector]) => {
        window.renderAt(time);
        const stage = document.querySelector('#stage') || document.querySelector('svg');
        const sb = stage.getBoundingClientRect();
        const sx = 1920 / sb.width, sy = 1080 / sb.height;
        const toStage = (x, y) => [(x - sb.left) * sx, (y - sb.top) * sy];
        const caption = document.querySelector(captionSelector);
        const visible = el => {
          let alpha = 1;
          for (let n = el; n && n !== document.documentElement; n = n.parentElement) {
            const cs = getComputedStyle(n);
            if (cs.display === 'none' || cs.visibility === 'hidden') return false;
            alpha *= Number(cs.opacity);
          }
          return alpha > 0.15;
        };
        const box = el => {
          const b = el.getBoundingClientRect();
          const [x0, y0] = toStage(b.left, b.top), [x1, y1] = toStage(b.right, b.bottom);
          return {x0, y0, x1, y1};
        };
        const inCaption = el => (caption && caption.contains(el)) || box(el).y0 >= 900;
        const texts = [...stage.querySelectorAll('text')].filter(el => visible(el) && el.textContent.trim() && !inCaption(el))
          .map(el => ({label: el.textContent.trim().slice(0, 48), b: box(el)})).filter(t => t.b.x1 - t.b.x0 > 1);
        const cards = [...stage.querySelectorAll('rect')].filter(el => visible(el) && !inCaption(el)).map(el => ({el, b: box(el)}))
          .filter(c => c.b.x1 - c.b.x0 >= 80 && c.b.y1 - c.b.y0 >= 40 && c.b.x1 - c.b.x0 < 1800);
        const routes = [];
        for (const el of stage.querySelectorAll('path, line, polyline')) {
          if (!visible(el) || inCaption(el) || el.closest('marker, defs')) continue;
          const cs = getComputedStyle(el);
          if (cs.stroke === 'none' || Number(cs.strokeWidth) <= 0 || Number(cs.strokeOpacity) <= 0.15) continue;
          if (typeof el.getTotalLength !== 'function') continue;
          const total = el.getTotalLength();
          if (!(total > 4)) continue;
          let drawn = total;
          const dash = cs.strokeDasharray.split(/[ ,]+/).map(parseFloat).filter(Number.isFinite);
          if (dash.length && dash[0] >= total * 0.98) drawn = Math.max(0, total - (parseFloat(cs.strokeDashoffset) || 0));
          if (drawn <= 4) continue;
          const m = el.getScreenCTM();
          const pts = [];
          for (let s = 0; s <= drawn; s += 4) {
            const p = el.getPointAtLength(s);
            pts.push(toStage(m.a * p.x + m.c * p.y + m.e, m.b * p.x + m.d * p.y + m.f));
          }
          routes.push({id: el.id || el.getAttribute('class') || el.tagName, pts});
        }
        const inside = ([x, y], b, pad) => x > b.x0 + pad && x < b.x1 - pad && y > b.y0 + pad && y < b.y1 - pad;
        const hit = (a, b) => a.x0 < b.x1 - 1 && b.x0 < a.x1 - 1 && a.y0 < b.y1 - 1 && b.y0 < a.y1 - 1;
        const out = [];
        for (let i = 0; i < texts.length; i++) for (let j = i + 1; j < texts.length; j++)
          if (hit(texts[i].b, texts[j].b)) out.push({kind: 'text-overlap', what: `"${texts[i].label}" × "${texts[j].label}"`});
        for (const t of texts) for (const c of cards) {
          const startsIn = t.b.x0 >= c.b.x0 && t.b.x0 < c.b.x1 && t.b.y0 >= c.b.y0 && t.b.y0 < c.b.y1;
          if (startsIn && (t.b.x1 > c.b.x1 - 4 || t.b.y1 > c.b.y1 + 1)) out.push({kind: 'text-overflow', what: `"${t.label}" past card at ${Math.round(c.b.x0)},${Math.round(c.b.y0)}`});
        }
        for (const r of routes) {
          for (const t of texts) if (r.pts.some(p => inside(p, t.b, 1))) out.push({kind: 'text-on-route', what: `${r.id} × "${t.label}"`});
          const first = r.pts[0], last = r.pts[r.pts.length - 1];
          for (const c of cards) {
            if (inside(first, c.b, -2) || inside(last, c.b, -2)) continue;
            if (r.pts.some(p => inside(p, c.b, 6))) out.push({kind: 'route-in-card', what: `${r.id} through card at ${Math.round(c.b.x0)},${Math.round(c.b.y0)}`});
          }
        }
        const all = [...texts.map(t => t.b), ...cards.map(c => c.b)];
        for (const b of all) if (b.x0 < 40 || b.x1 > 1880 || b.y0 < 30 || b.y1 > 915)
          out.push({kind: 'bounds', what: `content at ${Math.round(b.x0)},${Math.round(b.y0)}–${Math.round(b.x1)},${Math.round(b.y1)}`});
        let sparse = false;
        if (all.length) {
          const ux0 = Math.min(...all.map(b => b.x0)), ux1 = Math.max(...all.map(b => b.x1));
          const uy0 = Math.min(...all.map(b => Math.max(b.y0, 180))), uy1 = Math.max(...all.map(b => b.y1));
          sparse = (ux1 - ux0) < 0.55 * 1760 || (uy1 - uy0) < 0.55 * 700;
        }
        return {out, sparse};
      }, [time, opt.caption || '#caption']);
      if (opt.shots) {
        fs.mkdirSync(path.resolve(opt.shots), {recursive: true});
        const stage = (await page.$('#stage')) || page;
        await stage.screenshot({path: path.join(path.resolve(opt.shots), `t${time.toFixed(2).padStart(7, '0')}.png`)});
      }
      frames++;
      if (found.sparse) sparseFrames++;
      for (const p of found.out) {
        const key = `${p.kind}|${p.what}`;
        const entry = problems.get(key) || {kind: p.kind, what: p.what, times: []};
        entry.times.push(Number(time.toFixed(2)));
        problems.set(key, entry);
      }
    }
  } finally { await browser.close(); }
  const list = [...problems.values()].map(p => ({...p, first: p.times[0], last: p.times[p.times.length - 1], count: p.times.length, times: undefined}));
  const report = {file, frames, pageErrors, problems: list, sparseFraction: Number((sparseFrames / Math.max(frames, 1)).toFixed(2))};
  if (opt.out) fs.writeFileSync(path.resolve(opt.out), JSON.stringify(report, null, 2));
  for (const p of list) console.log(`${p.kind}\t${p.first}s–${p.last}s\t${p.what}`);
  if (report.sparseFraction > 0.5) console.log(`warning\tsparse composition in ${Math.round(report.sparseFraction * 100)}% of sampled frames; use the safe area`);
  for (const e of pageErrors) console.log(`page-error\t${e}`);
  console.log(`${list.length ? 'FAIL' : 'PASS'}: ${frames} frames, ${list.length} problems`);
  if (list.length || pageErrors.length) process.exitCode = 1;
}
main().catch(e => { console.error(e.message || e); process.exit(2); });
