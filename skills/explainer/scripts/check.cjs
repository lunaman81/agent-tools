#!/usr/bin/env node
/* Self-checks for one built explainer folder. Every check prints PASS or FAIL with its evidence;
   the exit code is 1 when any check fails. Screenshots and a JSON report go to DIR/checks/.

   Usage: node check.cjs DIR [--min SECONDS] [--max SECONDS] [--allow-say] [--no-asr] [--rate 4]

   Needs: ffmpeg, a headless Chromium through Playwright (installed by setup.sh into
   ~/.local/share/explainer-tools), and for the transcript check uvx + mlx-whisper (downloaded
   on first use, free, runs on this Mac). Nothing is shown on screen: the browser is headless. */
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const {execFileSync, spawnSync} = require('node:child_process');
const {createRequire} = require('node:module');

const argv = process.argv.slice(2);
const VALUED = new Set(['--min', '--max', '--rate']);
const opt = k => { const i = argv.indexOf('--' + k); return i < 0 ? null : (VALUED.has('--' + k) ? argv[i + 1] : true); };
const dir = path.resolve(argv.find((a, i) => !a.startsWith('--') && !VALUED.has(argv[i - 1])) || '');
if (!fs.existsSync(path.join(dir, 'explainer.json'))) { console.log('Usage: node check.cjs DIR [--min S] [--max S] [--allow-say] [--no-asr]'); process.exit(2); }
const OUT = path.join(dir, 'checks');
fs.mkdirSync(OUT, {recursive: true});
const TOOLS = process.env.EXPLAINER_TOOLS || path.join(os.homedir(), '.local/share/explainer-tools');
const results = [];
const check = (id, ok, evidence) => { results.push({id, ok: !!ok, evidence}); console.log(`${ok ? 'PASS' : 'FAIL'}  ${id.padEnd(22)} ${evidence}`); };

const JARGON = ['API', 'APIs', 'CLI', 'OAuth', 'webhook', 'webhooks', 'endpoint', 'endpoints', 'repo', 'repository', 'branch',
  'pull request', 'PR', 'middleware', 'JSON', 'YAML', 'config', 'env var', 'environment variable', 'localhost', 'daemon',
  'SSH', 'proxy', 'latency', 'token', 'tokens', 'stdout', 'payload', 'schema', 'backend', 'frontend', 'deploy', 'deployed',
  'cron', 'MCP', 'LLM', 'SDK', 'npm', 'git', 'HTTP', 'HTTPS', 'URL', 'port', 'TCP', 'websocket', 'runtime', 'binary',
  'subprocess', 'async', 'callback', 'instance', 'tailnet', 'launchd', 'plist', 'symlink', 'stdin'];

function chromiumPath() {
  const base = path.join(os.homedir(), 'Library/Caches/ms-playwright');
  if (!fs.existsSync(base)) return undefined;
  const shells = fs.readdirSync(base).filter(d => d.startsWith('chromium_headless_shell-')).sort().reverse();
  for (const s of shells) {
    for (const sub of ['chrome-headless-shell-mac-arm64', 'chrome-mac']) {
      const p = path.join(base, s, sub, 'chrome-headless-shell');
      if (fs.existsSync(p)) return p;
    }
  }
  return undefined;
}

function audioChecks(spec, tl, report) {
  const mp3 = path.join(dir, 'narration.mp3');
  const vd = spawnSync('ffmpeg', ['-hide_banner', '-i', mp3, '-af', 'volumedetect', '-f', 'null', '-'], {encoding: 'utf8'}).stderr;
  const mean = +(/mean_volume: (-?[\d.]+)/.exec(vd) || [])[1], max = +(/max_volume: (-?[\d.]+)/.exec(vd) || [])[1];
  check('audio-has-sound', mean > -40 && max > -20, `volumedetect mean ${mean} dB, max ${max} dB (needs mean > -40, max > -20)`);
  const dur = +(/Duration: (\d+):(\d+):([\d.]+)/.exec(vd) || []).slice(1).reduce((a, x, i) => a + x * [3600, 60, 1][i], 0);
  check('audio-length', Math.abs(dur - tl.duration) < 0.6, `mp3 ${dur.toFixed(2)} s vs timeline ${tl.duration} s`);
  const sd = spawnSync('ffmpeg', ['-hide_banner', '-i', mp3, '-af', 'silencedetect=noise=-42dB:d=0.18', '-f', 'null', '-'], {encoding: 'utf8'}).stderr;
  const sil = [];
  let st = null;
  for (const m of sd.matchAll(/silence_(start|end): (-?[\d.]+)/g)) {
    if (m[1] === 'start') st = +m[2]; else { sil.push([st ?? 0, +m[2]]); st = null; }
  }
  const onsets = sil.map(s => s[1]);
  const cues = tl.scenes.flatMap(s => s.cues);
  let worst = 0, worstCue = '';
  for (const c of cues) {
    const d = Math.min(...onsets.map(o => Math.abs(o - c.t)), 99);
    if (d > worst) { worst = d; worstCue = c.text; }
  }
  check('captions-match-voice', worst <= 0.2, `every caption starts within ${worst.toFixed(3)} s of the voice starting its line (limit 0.2 s; ${cues.length} lines)${worst > 0.2 ? '; worst: "' + worstCue.slice(0, 60) + '"' : ''}`);
  const bad = tl.scenes.slice(1).filter(s => !sil.some(([a, b]) => a <= s.start - 0.25 && b >= s.start - 0.02));
  check('chapters-in-pauses', !bad.length, bad.length ? `chapter starts not in a pause: ${bad.map(s => s.title).join(', ')}` : `all ${tl.scenes.length - 1} chapter changes fall in a pause in the voice, right before the chapter's first line`);
  if (report) {
    const voiceOk = report.voice === 'elevenlabs' || (opt('allow-say') && report.voice === 'say');
    check('voice', voiceOk, `voice ${report.voice}${report.voice === 'elevenlabs' ? ' (Brian, ' + report.model + ')' : ''}`);
  }
}

function asrCheck(tl) {
  if (opt('no-asr')) { check('narration-matches-script', true, 'skipped (--no-asr)'); return; }
  const wav = path.join(OUT, 'narration-16k.wav');
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', path.join(dir, 'narration.mp3'), '-ar', '16000', '-ac', '1', wav]);
  const r = spawnSync('uvx', ['--from', 'mlx-whisper', 'mlx_whisper', '--model', 'mlx-community/whisper-base.en-mlx',
    '--output-format', 'txt', '--output-dir', OUT, '--verbose', 'False', wav], {encoding: 'utf8', timeout: 600000});
  const txt = path.join(OUT, 'narration-16k.txt');
  if (!fs.existsSync(txt)) { check('narration-matches-script', false, 'speech-to-text failed: ' + (r.stderr || '').slice(-200)); return; }
  const ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split(' ');
  const TENS = ',,twenty,thirty,forty,fifty,sixty,seventy,eighty,ninety'.split(',');
  const say = n => n < 20 ? ONES[n] : n < 100 ? TENS[Math.floor(n / 10)] + (n % 10 ? ' ' + ONES[n % 10] : '') :
    n < 1000 ? ONES[Math.floor(n / 100)] + ' hundred' + (n % 100 ? ' ' + say(n % 100) : '') :
    n < 1e6 ? say(Math.floor(n / 1000)) + ' thousand' + (n % 1000 ? ' ' + say(n % 1000) : '') : String(n);
  const norm = s => s.toLowerCase().replace(/[’']/g, '').replace(/%/g, ' percent ').replace(/(\d),(\d{3})/g, '$1$2')
    .replace(/([a-z])(\d)/g, '$1 $2').replace(/(\d)([a-z])/g, '$1 $2').replace(/\d+/g, d => ' ' + say(+d) + ' ')
    .replace(/[^a-z]+/g, ' ').trim().split(' ').filter(Boolean);
  const heard = norm(fs.readFileSync(txt, 'utf8'));
  const lcs = (a, b) => {
    let prev = new Array(b.length + 1).fill(0);
    for (let i = 1; i <= a.length; i++) { const cur = [0]; for (let j = 1; j <= b.length; j++) cur[j] = a[i - 1] === b[j - 1] ? prev[j - 1] + 1 : Math.max(prev[j], cur[j - 1]); prev = cur; }
    return 2 * prev[b.length] / (a.length + b.length);
  };
  const cuesAll = tl.scenes.flatMap(s => s.cues);
  const spokenW = norm(cuesAll.map(c => c.spoken || c.text).join(' ')), shownW = norm(cuesAll.map(c => c.text).join(' '));
  const ratio = Math.max(lcs(spokenW, heard), lcs(shownW, heard));
  const n = spokenW.length, m = heard.length;
  check('narration-matches-script', ratio >= 0.85, `speech-to-text of the mp3 matches ${(ratio * 100).toFixed(1)}% of the script's words (needs 85%; ${m} heard vs ${n} written; text in checks/narration-16k.txt)`);
}

function textChecks(spec, tl) {
  const strip = s => String(s).replace(/<code>.*?<\/code>/g, ' ').replace(/<[^>]+>/g, ' ');
  const sources = [];
  tl.scenes.forEach(s => s.cues.forEach(c => sources.push(['narration', c.spoken || c.text])));
  spec.chapters.forEach(c => sources.push(['card', `${c.card.head} ${c.card.body}`]));
  spec.cheat.rows.forEach(r => sources.push(['cheat sheet', `${r[0]} ${strip(r[1])}`]));
  const hits = [];
  for (const [where, text] of sources) for (const w of JARGON) {
    const re = new RegExp(`(^|[^A-Za-z/])${w.replace(/ /g, '\\s+')}(?![A-Za-z])`, /[A-Z]{2}/.test(w) ? '' : 'i');
    if (re.test(text)) hits.push(`${where}: "${w}"`);
  }
  check('plain-english', !hits.length, hits.length ? `jargon found: ${[...new Set(hits)].slice(0, 8).join('; ')}` : `no jargon words in ${sources.length} narration lines, cards and cheat-sheet rows`);
  const md = fs.readFileSync(path.join(dir, 'transcript.md'), 'utf8');
  const missing = tl.scenes.flatMap(s => s.cues).filter(c => !md.includes(c.text));
  check('transcript-file', !missing.length, missing.length ? `${missing.length} lines missing from transcript.md` : `transcript.md holds all ${tl.scenes.flatMap(s => s.cues).length} lines`);
  const shortLong = tl.scenes.filter(s => s.duration < 15 || s.duration > 75).map(s => `${s.title} ${s.duration.toFixed(0)} s`);
  check('chapter-lengths', !shortLong.length, shortLong.length ? `chapters outside 15-75 s: ${shortLong.join('; ')}` : `chapters run ${tl.scenes.map(s => s.duration.toFixed(0)).join(', ')} s (aim 20-60)`);
  const all = JSON.stringify(spec).toLowerCase();
  const saysOpen = /still open/.test(all);
  check('open-items', saysOpen || Array.isArray(spec.open_items), saysOpen ? 'open items are stated ("Still open")' : Array.isArray(spec.open_items) ? 'explainer.json declares nothing is open (open_items: [])' : 'no "Still open" line and no open_items: [] declaration; say what is open, or declare that nothing is');
  const min = +opt('min') || 0, max = +opt('max') || 1e9;
  check('length', tl.duration >= min && tl.duration <= max, `${tl.duration.toFixed(1)} s, ${tl.scenes.length} chapters${opt('min') ? ` (target ${min}-${max} s)` : ''}`);
}

async function browserChecks(spec, tl) {
  const req = createRequire(path.join(TOOLS, 'package.json'));
  const {chromium} = req('playwright');
  const browser = await chromium.launch({headless: true, executablePath: process.env.BROWSER_EXECUTABLE || chromiumPath(),
    args: ['--autoplay-policy=no-user-gesture-required', '--mute-audio']});
  const url = 'file://' + path.join(dir, 'index.html');
  const N = tl.scenes.length;
  try {
    // ---------- desktop
    const ctx = await browser.newContext({viewport: {width: 1440, height: 900}, deviceScaleFactor: 1});
    const page = await ctx.newPage();
    const consoleErr = [];
    page.on('console', m => { if (m.type() === 'error') consoleErr.push(m.text()); });
    page.on('pageerror', e => consoleErr.push(String(e)));
    await page.goto(url);
    try {
      await page.waitForFunction(() => window.TL && document.querySelectorAll('.ch').length > 0, null, {timeout: 15000});
    } catch (e) {
      check('page-loads', false, `the page did not start: ${[...consoleErr].slice(0, 3).join(' | ') || e.message.slice(0, 120)}`);
      return;
    }
    await page.waitForTimeout(400);
    const fmt = await page.evaluate(() => ({
      tabs: [...document.querySelectorAll('nav [role=tab]')].map(b => b.textContent.trim()),
      rail: document.querySelectorAll('#rail .ch').length, ticks: document.querySelectorAll('#ticks i').length,
      cards: document.querySelectorAll('#cards .card').length, cardHead: document.querySelector('h2.sec')?.textContent,
      controls: ['#play', '#bar', '#cc', '#speed', '#time', '#poster', '#cap', '#stage'].filter(s => !document.querySelector(s)),
      bg: getComputedStyle(document.body).backgroundColor, scenes: window.SCENE_COUNT,
      stage: document.querySelector('#stage')?.getAttribute('viewBox')}));
    const wantTabs = ['Video explainer', 'Article & diagrams', 'Cheat sheet'];
    check('three-tabs', JSON.stringify(fmt.tabs) === JSON.stringify(wantTabs), `tabs: ${fmt.tabs.join(' | ')}`);
    check('chapter-rail', fmt.rail === N && fmt.ticks === N - 1 && fmt.scenes === N, `${fmt.rail} chapters in the rail, ${fmt.ticks} ticks on the scrubber, ${fmt.scenes} drawn scenes, ${N} chapters in the script`);
    check('summary-cards', fmt.cards === N && fmt.cardHead === 'Video summary at a glance', `${fmt.cards} cards under "${fmt.cardHead}" for ${N} chapters`);
    const [r, g, b] = fmt.bg.match(/\d+/g).map(Number);
    check('player-controls', !fmt.controls.length && fmt.stage === '0 0 1200 720' && r + g + b < 120, fmt.controls.length ? `missing: ${fmt.controls.join(', ')}` : `play, scrubber, time, CC, speed, poster, caption, 1200x720 stage; dark page (${fmt.bg})`);
    await page.screenshot({path: path.join(OUT, 'desktop-video-poster.png')});

    // captions as the page shows them vs each line's timing
    const cap = await page.evaluate(() => {
      let worst = 0, txt = '';
      for (const sc of TL.scenes) for (const c of sc.cues) {
        let first = null;
        for (let t = c.t - 0.5; t < c.t + 0.5; t += 0.01) if (captionAt(t) === c.text) { first = t; break; }
        const d = first == null ? 9 : Math.abs(first - c.t);
        const mid = captionAt((c.t + c.end) / 2) === c.text ? 0 : 9;
        if (Math.max(d, mid) > worst) { worst = Math.max(d, mid); txt = c.text; }
      }
      return {worst, txt};
    });
    check('captions-on-time', cap.worst <= 0.2, `every caption appears within ${cap.worst.toFixed(2)} s of its line and stays up while it is spoken${cap.worst > 0.2 ? '; worst "' + cap.txt.slice(0, 50) + '"' : ''}`);

    // full playback
    const rate = +opt('rate') || 4;
    await page.evaluate(rate => {
      window.__log = [];
      const a = document.querySelector('#narration');
      a.playbackRate = rate;
      a.addEventListener('ended', () => window.__ended = a.currentTime);
      let lastCh = -1, lastCap = null;
      const tick = () => {
        const ch = [...document.querySelectorAll('#rail .ch')].findIndex(c => c.classList.contains('on'));
        const capText = document.querySelector('#cap').textContent;
        if (ch !== lastCh) { window.__log.push({k: 'ch', i: ch, t: a.currentTime}); lastCh = ch; }
        if (capText !== lastCap) { window.__log.push({k: 'cap', s: capText, t: a.currentTime}); lastCap = capText; }
        if (!window.__ended) requestAnimationFrame(tick);
      };
      document.querySelector('#poster').click();
      requestAnimationFrame(tick);
    }, rate);
    const shots = [];
    for (let i = 0; i < N; i++) {
      const sc = tl.scenes[i];
      const want = sc.start + sc.duration - 0.9;
      await page.waitForFunction(t => document.querySelector('#narration').currentTime >= t || window.__ended, want, {timeout: (tl.duration / rate + 60) * 1000});
      const p = path.join(OUT, `desktop-chapter-${String(i + 1).padStart(2, '0')}.png`);
      await page.locator('.player').screenshot({path: p});
      shots.push(p);
    }
    await page.waitForFunction(() => window.__ended != null, null, {timeout: (tl.duration / rate + 60) * 1000}).catch(() => {});
    const play = await page.evaluate(() => ({ended: window.__ended, log: window.__log, errors: window.__errors}));
    const errs = [...play.errors, ...consoleErr];
    check('full-playback', play.ended != null && play.ended >= tl.duration - 0.5 && !errs.length,
      `${play.ended != null ? `played to the end (${play.ended.toFixed(1)} of ${tl.duration} s at ${rate}x)` : 'did NOT reach the end'}; ${errs.length ? 'errors: ' + errs.slice(0, 3).join(' | ') : 'no errors'}`);
    const chg = play.log.filter(e => e.k === 'ch' && e.i >= 0);
    const chWorst = tl.scenes.map((s, i) => { const e = chg.find(x => x.i === i); return e ? Math.abs(e.t - s.start) : 99; });
    const frameSlack = rate * 0.05;
    const okCh = chWorst.every(d => d <= 0.2 + frameSlack) && chg.map(e => e.i).join() === tl.scenes.map((_, i) => i).join();
    check('chapters-on-time', okCh, `during playback the highlighted chapter changed ${chg.length} times in order; worst ${Math.max(...chWorst).toFixed(2)} s from the chapter start (limit 0.2 s + ${frameSlack.toFixed(2)} s frame step at ${rate}x)`);
    const cues = tl.scenes.flatMap(s => s.cues);
    const capWorst = cues.map(c => { const e = play.log.find(x => x.k === 'cap' && x.s === c.text); return e ? Math.abs(e.t - c.t) : 99; });
    const cw = Math.max(...capWorst);
    check('captions-in-playback', cw <= 0.2 + frameSlack, `during real playback every one of ${cues.length} captions appeared within ${cw.toFixed(2)} s of its line (limit 0.2 s + frame step)`);

    // hover detail when paused, one per chapter
    const tips = [];
    for (let i = 0; i < N; i++) {
      const sc = tl.scenes[i];
      await page.evaluate(t => { const a = document.querySelector('#narration'); a.pause(); a.currentTime = t; }, sc.start + sc.duration - 0.6);
      await page.waitForTimeout(250);
      const boxes = await page.evaluate(() => [...document.querySelectorAll('#stage [data-tip]')]
        .filter(e => e.getAttribute('opacity') == null || +e.getAttribute('opacity') > 0.9)
        .map(el => { const r = el.getBoundingClientRect(); return {x: r.x + r.width / 2, y: r.y + Math.min(r.height / 2, 24)}; }));
      let shown = false;
      for (const box of boxes.slice(0, 6)) {
        await page.mouse.move(box.x, box.y);
        await page.waitForTimeout(100);
        shown = await page.evaluate(() => !document.querySelector('#tip').hidden && document.querySelector('#tip').textContent.length > 10);
        if (shown) break;
      }
      tips.push(!boxes.length ? `ch${i + 1}: none` : shown ? `ch${i + 1}: ${boxes.length}` : `ch${i + 1}: tip did not show`);
      if (shown) await page.locator('.player').screenshot({path: path.join(OUT, `desktop-hover-${String(i + 1).padStart(2, '0')}.png`)});
      await page.mouse.move(5, 5);
    }
    check('hover-detail', tips.every(t => /: \d+$/.test(t)), `hover boxes per chapter (paused): ${tips.join(', ')}`);

    // cards jump to chapters; CC and speed toggles
    const jumps = [];
    await page.evaluate(() => { document.querySelector('#narration').playbackRate = 1; });
    for (let i = 0; i < N; i++) {
      await page.locator('#cards .card').nth(i).click();
      await page.waitForTimeout(150);
      const r = await page.evaluate(() => ({t: document.querySelector('#narration').currentTime, on: [...document.querySelectorAll('#rail .ch')].findIndex(c => c.classList.contains('on'))}));
      jumps.push(Math.abs(r.t - tl.scenes[i].start) < 1 && r.on === i);
    }
    await page.evaluate(() => document.querySelector('#narration').pause());
    const tog = await page.evaluate(() => {
      document.querySelector('#cc').click(); const off = document.body.classList.contains('nocc'); document.querySelector('#cc').click();
      document.querySelector('#speed').click(); const sp = document.querySelector('#narration').playbackRate;
      return {off, back: !document.body.classList.contains('nocc'), sp};
    });
    check('cards-and-toggles', jumps.every(Boolean) && tog.off && tog.back && tog.sp !== 1, `${jumps.filter(Boolean).length}/${N} cards jump to their chapter; CC hides and restores captions; speed button changes speed to ${tog.sp}x`);

    // layout per tab, desktop then phone
    const layout = async (pg, label, full) => {
      const out = [];
      for (const v of ['video', 'article', 'cheat']) {
        await pg.evaluate(v => { location.hash = v; }, v);
        await pg.waitForTimeout(250);
        const m = await pg.evaluate(() => {
          const doc = document.documentElement;
          const sideways = doc.scrollWidth - doc.clientWidth;
          // overlapping text: compare the boxes of every visible text run outside SVGs
          const boxes = [];
          const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
          for (let n; (n = walker.nextNode());) {
            if (!n.textContent.trim()) continue;
            const el = n.parentElement;
            if (el.closest('svg,script,style,[hidden],#tip,.poster')) continue;
            if (!el.getClientRects().length || getComputedStyle(el).visibility === 'hidden') continue;
            const rg = document.createRange(); rg.selectNodeContents(n);
            for (const r of rg.getClientRects()) if (r.width > 1 && r.height > 1) boxes.push({r, n, s: n.textContent.trim().slice(0, 30)});
          }
          const hits = [];
          for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
            if (boxes[i].n === boxes[j].n) continue;
            const a = boxes[i].r, b = boxes[j].r;
            const w = Math.min(a.right, b.right) - Math.max(a.left, b.left), h = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
            if (w > 2 && h > 3) hits.push(`"${boxes[i].s}" / "${boxes[j].s}"`);
          }
          // SVG labels inside the visible diagrams
          for (const svg of document.querySelectorAll('svg')) {
            if (!svg.getClientRects().length) continue;
            const ts = [...svg.querySelectorAll('text')].filter(t => t.getClientRects().length && getComputedStyle(t).display !== 'none' && (t.textContent || '').trim()).map(t => {
              let op = 1; for (let e = t; e && e !== svg; e = e.parentElement) op *= +(e.getAttribute('opacity') ?? 1);
              return {r: t.getBoundingClientRect(), s: t.textContent.slice(0, 30), op};
            }).filter(t => t.op > 0.5);
            for (let i = 0; i < ts.length; i++) for (let j = i + 1; j < ts.length; j++) {
              const a = ts[i].r, b = ts[j].r;
              const w = Math.min(a.right, b.right) - Math.max(a.left, b.left), h = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
              if (w > 3 && h > Math.min(a.height, b.height) * 0.35) hits.push(`svg "${ts[i].s}" / "${ts[j].s}"`);
            }
          }
          const vis = document.querySelector('main > .wrap > section:not([hidden])');
          return {sideways, hits: [...new Set(hits)], height: Math.ceil(vis.getBoundingClientRect().bottom + scrollY)};
        });
        await pg.screenshot({path: path.join(OUT, `${label}-${v}.png`), fullPage: full});
        out.push({v, ...m});
      }
      return out;
    };
    await page.evaluate(() => { const a = document.querySelector('#narration'); a.currentTime = 2; });
    const desk = await layout(page, 'desktop', true);
    const pctx = await browser.newContext({viewport: {width: 390, height: 844}, deviceScaleFactor: 2, isMobile: true, hasTouch: true});
    const ph = await pctx.newPage();
    const phErr = [];
    ph.on('pageerror', e => phErr.push(String(e)));
    await ph.goto(url);
    await ph.waitForTimeout(500);
    await ph.evaluate(() => { const a = document.querySelector('#narration'); document.querySelector('#poster').click(); a.pause(); a.currentTime = TL.scenes[0].cues[1] ? TL.scenes[0].cues[1].t + 0.2 : 2; });
    await ph.waitForTimeout(300);
    for (let i = 0; i < N; i++) {
      await ph.evaluate(t => { location.hash = 'video'; const a = document.querySelector('#narration'); a.pause(); a.currentTime = t; }, tl.scenes[i].start + tl.scenes[i].duration - 0.9);
      await ph.waitForTimeout(250);
      await ph.locator('.player').screenshot({path: path.join(OUT, `phone-chapter-${String(i + 1).padStart(2, '0')}.png`)});
    }
    const phone = await layout(ph, 'phone', true);
    for (const [label, set] of [['desktop', desk], ['phone', phone]]) {
      const side = set.filter(x => x.sideways > 1), ov = set.flatMap(x => x.hits.map(h => `${x.v}: ${h}`));
      check(`${label}-no-sideways-scroll`, !side.length, side.length ? side.map(x => `${x.v} scrolls ${x.sideways}px sideways`).join('; ') : `no sideways scroll on any of the 3 tabs (checks/${label}-*.png)`);
      check(`${label}-no-overlap`, !ov.length, ov.length ? `overlapping text: ${ov.slice(0, 4).join('; ')}` : `no overlapping text on any tab`);
    }
    if (phErr.length) check('phone-errors', false, phErr.slice(0, 2).join(' | '));
    const cheat = desk.find(x => x.v === 'cheat');
    check('cheat-sheet-one-screen', cheat.height <= 900, `cheat sheet ends ${cheat.height}px down the page at 1440x900 (must fit 900)`);
    const art = await page.evaluate(() => ({secs: document.querySelectorAll('#art > section').length, figs: [...document.querySelectorAll('#art figure svg')].map(s => s.querySelectorAll('*').length)}));
    check('article-and-diagrams', art.secs === N && art.figs.length === N && art.figs.every(n => n > 8), `${art.secs} written sections, ${art.figs.length} final diagrams (elements: ${art.figs.join(', ')})`);
    const rows = spec.cheat.rows.length;
    check('cheat-sheet-rows', rows >= 4 && rows <= 10, `${rows} everyday situations (needs 4 to 10), ${(spec.cheat.dates || []).length} key dates`);
    return shots;
  } finally {
    await browser.close();
  }
}

(async () => {
  const spec = JSON.parse(fs.readFileSync(path.join(dir, 'explainer.json'), 'utf8'));
  const need = ['index.html', 'narration.mp3', 'timeline.json', 'captions.vtt', 'transcript.md'];
  const missing = need.filter(f => !fs.existsSync(path.join(dir, f)));
  check('files', !missing.length, missing.length ? `missing ${missing.join(', ')} (run build.py first)` : need.join(', '));
  if (missing.length) process.exit(1);
  const tl = JSON.parse(fs.readFileSync(path.join(dir, 'timeline.json'), 'utf8'));
  const rp = path.join(dir, 'build-report.json');
  const report = fs.existsSync(rp) ? JSON.parse(fs.readFileSync(rp, 'utf8')) : null;
  textChecks(spec, tl);
  audioChecks(spec, tl, report);
  try { await browserChecks(spec, tl); } catch (e) { check('browser', false, String(e).slice(0, 300)); }
  asrCheck(tl);
  const failed = results.filter(r => !r.ok);
  fs.writeFileSync(path.join(OUT, 'report.json'), JSON.stringify({dir, when: new Date().toISOString(), passed: results.length - failed.length, failed: failed.length, results}, null, 1));
  console.log(`\n${failed.length ? 'FAILED' : 'ALL PASSED'}: ${results.length - failed.length}/${results.length} checks. Screenshots and report.json in ${OUT}`);
  process.exit(failed.length ? 1 : 0);
})();
