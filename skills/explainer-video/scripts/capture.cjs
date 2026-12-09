#!/usr/bin/env node
/** Deterministic HTML stage capture. Node 18+, Playwright/Chromium, ffmpeg. */
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {spawnSync} = require('node:child_process');

const help = `Usage: capture.cjs FILE.html --out DIR [options]
Captures only #stage after calling window.renderAt(seconds).
Requires window.duration (seconds). Output: frames/, silent.mp4, review.json.
  --playwright MODULE  Package name or installed module path (also PLAYWRIGHT_MODULE)
  --browser-bin PATH  Existing compatible Chromium executable (also BROWSER_EXECUTABLE)
  --ffmpeg BINARY      ffmpeg path (also FFMPEG); otherwise PATH/imageio_ffmpeg
  --python BINARY      Python interpreter for imageio_ffmpeg discovery
  --fps NUMBER         default 30
  --seconds NUMBER     default window.duration; bounded to its duration
  --width NUMBER       default 1920; height derived as 16:9
  --help               Show help; no dependencies loaded
Install dependencies in a task environment, not the application:
  npm install playwright && npx playwright install chromium
Optional ffmpeg fallback: python -m pip install imageio-ffmpeg
Generated media belongs outside the skill payload. Review motion firsthand.`;

async function main() {
  const args = process.argv.slice(2);
  if (!args.length || args.includes('--help')) { console.log(help); return; }
  const file = path.resolve(args.shift());
  const opt = {};
  const allowed = new Set(['out','playwright','browser-bin','ffmpeg','python','fps','seconds','width']);
  while (args.length) {
    const key = args.shift().replace(/^--/, '');
    if (!allowed.has(key) || !args.length) throw Error('Unknown/missing option. Use --help.');
    opt[key] = args.shift();
  }
  if (!opt.out) throw Error('--out required');
  const out = path.resolve(opt.out);
  if (fs.existsSync(out) && fs.readdirSync(out).length) throw Error('Use an empty output directory; existing artifacts are preserved.');
  const fps = Number(opt.fps || 30), width = Number(opt.width || 1920), height = width * 9/16;
  if (!Number.isInteger(width) || width < 640 || width % 32 || !Number.isFinite(fps) || fps < 1 || fps > 60) throw Error('Width must be a multiple of 32 >=640; fps 1..60.');
  const {chromium} = require(opt.playwright || process.env.PLAYWRIGHT_MODULE || 'playwright');
  let ffmpeg = opt.ffmpeg || process.env.FFMPEG || 'ffmpeg';
  if (spawnSync(ffmpeg, ['-version'], {stdio: 'ignore'}).status !== 0) {
    const result = spawnSync(opt.python || 'python3', ['-c', 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())'], {encoding:'utf8'});
    if (result.status !== 0) throw Error('ffmpeg unavailable; use --ffmpeg or --python with imageio-ffmpeg.');
    ffmpeg = result.stdout.trim();
  }
  const browser = await chromium.launch({headless:true, executablePath:opt['browser-bin'] || process.env.BROWSER_EXECUTABLE});
  const errors = [];
  try {
    const page = await browser.newPage({viewport:{width,height}, deviceScaleFactor:1, reducedMotion:'reduce'});
    page.on('pageerror', e => errors.push(e.message));
    await page.goto(pathToFileURL(file).href);
    await page.evaluate(async () => {
      await document.fonts.ready;
      if (typeof window.pause === 'function') window.pause();
      if (typeof window.renderAt !== 'function') throw Error('Missing renderAt');
      window.renderAt(0);
    });
    const duration = Number(await page.evaluate(() => window.duration));
    const seconds = opt.seconds === undefined ? duration : Number(opt.seconds);
    if (!Number.isFinite(seconds) || seconds <= 0 || seconds > duration || seconds > 1800) throw Error('Invalid duration (maximum 1800 seconds per capture).');
    const stage = page.locator('#stage');
    const box = await stage.boundingBox();
    if (!box || Math.abs(box.width-width)>1 || Math.abs(box.height-height)>1) throw Error('Stage must fill requested 16:9 viewport; use export HTML without surrounding UI.');
    fs.mkdirSync(path.join(out,'frames'), {recursive:true});
    const count = Math.ceil(seconds*fps);
    for (let i=0; i<count; i++) {
      await page.evaluate(t => window.renderAt(t), i/fps);
      await stage.screenshot({path:path.join(out,'frames',`${String(i).padStart(6,'0')}.png`), animations:'allow'});
    }
    if (errors.length) throw Error(`Browser errors: ${errors.join('; ')}`);
    const result = spawnSync(ffmpeg, ['-v','error','-framerate',String(fps),'-i',path.join(out,'frames','%06d.png'),
      '-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',path.join(out,'silent.mp4')], {encoding:'utf8'});
    if (result.status !== 0) throw Error(`Encoding failed: ${result.stderr.slice(0,500)}`);
    fs.writeFileSync(path.join(out,'review.json'), JSON.stringify({width,height,fps,frames:count,duration:count/fps,
      sampled_review_times:[0,seconds*.25,seconds*.5,seconds*.75,(count-1)/fps],
      browser_errors:errors, firsthand_review:'pending; inspect temporal frames/playback and final MP4'},null,2));
    console.log(`Saved ${count} frames and silent.mp4. Firsthand motion review is still required.`);
  } finally { await browser.close(); }
}
main().catch(error => {console.error(error.message); process.exitCode=1;});
