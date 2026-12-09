/* Interactive player for a renderAt(t) explainer: the narration audio drives the same pure renderer
   used for the MP4 export. Adds play/pause, scrubbing, chapters, captions toggle, speed, keyboard
   shortcuts and hover tooltips (data-tip attributes from the renderer, plus a map-point hit test). */
(() => {
  const $ = s => document.querySelector(s);
  const audio = $('#narration'), svg = $('#stage'), tip = $('#tip'), rail = $('#chapters');
  const S = TIMELINE.scenes, D = TIMELINE.duration;
  let dirty = true, lastKey = null, hoverKey = null;
  const fmt = s => { s = Math.max(0, s); return Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0'); };

  // chapter rail and scrubber ticks
  S.forEach((sc, i) => {
    const b = document.createElement('button');
    b.className = 'ch'; b.dataset.i = i;
    b.innerHTML = `<span class="n">${String(i + 1).padStart(2, '0')}</span><span class="t">${sc.title}</span><span class="d">${fmt(sc.start)}</span>`;
    b.onclick = () => seek(sc.start + 0.05, true);
    rail.appendChild(b);
    if (i) { const k = document.createElement('i'); k.style.left = (sc.start / D * 100) + '%'; $('#ticks').appendChild(k); }
  });
  const chips = [...rail.children];

  function seek(t, play) { audio.currentTime = Math.max(0, Math.min(D - 0.05, t)); dirty = true; if (play) audio.play(); }
  function sceneIndex(t) { let i = S.findIndex(s => t < s.start + s.duration); return i < 0 ? S.length - 1 : i; }

  function frame() {
    const t = audio.currentTime;
    if (!audio.paused || dirty) {
      const key = window.renderAt(t);
      if (key !== lastKey) { lastKey = key; }
      dirty = false;
      const i = sceneIndex(t);
      chips.forEach((c, j) => c.classList.toggle('on', j === i));
      $('#time').textContent = fmt(t) + ' / ' + fmt(D);
      $('#fill').style.width = (t / D * 100) + '%';
      $('#chapterTitle').textContent = (S[i].eyebrow ? S[i].eyebrow + ' · ' : '') + S[i].title;
      if (!audio.paused) hideTip();
    }
    requestAnimationFrame(frame);
  }

  // controls
  const playBtn = $('#play');
  const syncPlay = () => { playBtn.textContent = audio.paused ? '▶' : '❚❚'; playBtn.setAttribute('aria-label', audio.paused ? 'Play' : 'Pause'); document.body.classList.toggle('playing', !audio.paused); };
  playBtn.onclick = () => audio.paused ? audio.play() : audio.pause();
  ['seeked','loadedmetadata','timeupdate'].forEach(ev => audio.addEventListener(ev, () => { if (audio.paused) dirty = true; }));
  audio.addEventListener('play', syncPlay); audio.addEventListener('pause', syncPlay); audio.addEventListener('ended', syncPlay);
  svg.addEventListener('click', e => { if (!e.target.closest('[data-tip]')) playBtn.onclick(); });
  const bar = $('#bar');
  let drag = false;
  const barSeek = e => { const r = bar.getBoundingClientRect(); seek((e.clientX - r.left) / r.width * D); };
  bar.addEventListener('pointerdown', e => { drag = true; bar.setPointerCapture(e.pointerId); barSeek(e); });
  bar.addEventListener('pointermove', e => {
    const r = bar.getBoundingClientRect(), t = (e.clientX - r.left) / r.width * D;
    $('#hoverTime').textContent = fmt(t) + ' · ' + S[sceneIndex(t)].title; $('#hoverTime').style.left = (e.clientX - r.left) + 'px';
    if (drag) barSeek(e);
  });
  bar.addEventListener('pointerup', () => drag = false);
  $('#cc').onclick = () => { document.body.classList.toggle('nocc'); $('#cc').classList.toggle('off'); };
  const speeds = [1, 1.25, 1.5, 0.75]; let sp = 0;
  $('#speed').onclick = () => { sp = (sp + 1) % speeds.length; audio.playbackRate = speeds[sp]; $('#speed').textContent = speeds[sp] + '×'; };
  $('#rail').onclick = () => document.body.classList.toggle('norail');
  document.addEventListener('keydown', e => {
    if (e.target.matches('input,textarea')) return;
    if (e.code === 'Space' || e.key === 'k') { e.preventDefault(); playBtn.onclick(); }
    else if (e.key === 'ArrowRight') seek(audio.currentTime + 5);
    else if (e.key === 'ArrowLeft') seek(audio.currentTime - 5);
    else if (e.key === ']' || e.key === 'n') { const i = sceneIndex(audio.currentTime); if (i + 1 < S.length) seek(S[i + 1].start + 0.05); }
    else if (e.key === '[' || e.key === 'p') { const i = sceneIndex(audio.currentTime); seek(S[Math.max(0, audio.currentTime - S[i].start < 2 ? i - 1 : i)].start + 0.05); }
    else if (e.key === 'c') $('#cc').onclick();
  });

  // hover tooltips: renderer elements carry data-tip; map points are hit-tested in stage coordinates
  function toStage(e) { const p = svg.createSVGPoint(); p.x = e.clientX; p.y = e.clientY; return p.matrixTransform(svg.getScreenCTM().inverse()); }
  function showTip(html, e) {
    tip.innerHTML = html; tip.hidden = false;
    const w = tip.offsetWidth, h = tip.offsetHeight, pad = 14;
    let x = e.clientX + pad, y = e.clientY + pad;
    if (x + w > innerWidth - 8) x = e.clientX - w - pad;
    if (y + h > innerHeight - 8) y = e.clientY - h - pad;
    tip.style.transform = `translate(${x}px,${y}px)`;
  }
  function hideTip() { tip.hidden = true; hoverKey = null; const h = svg.querySelector('#hover'); if (h) h.innerHTML = ''; }
  function outline(el) {
    const h = svg.querySelector('#hover'); if (!h) return;
    const b = el.getBBox ? el.getBBox() : null; if (!b) return;
    h.innerHTML = `<rect x="${b.x - 6}" y="${b.y - 6}" width="${b.width + 12}" height="${b.height + 12}" rx="14" fill="none" stroke="#f0c780" stroke-width="2" opacity=".85"/>`;
  }
  svg.addEventListener('mousemove', e => {
    const el = e.target.closest && e.target.closest('[data-tip]');
    if (el) { const k = el.getAttribute('data-tip'); if (k !== hoverKey) { hoverKey = k; outline(el); } showTip(k, e); return; }
    if (typeof window.hitTest === 'function') {
      const p = toStage(e), hit = window.hitTest(audio.currentTime, p.x, p.y);
      if (hit) {
        const h = svg.querySelector('#hover');
        if (h) h.innerHTML = `<circle cx="${hit.x}" cy="${hit.y}" r="9" fill="none" stroke="#fff" stroke-width="2"/>`;
        hoverKey = 'pt'; showTip(hit.html, e); return;
      }
    }
    hideTip();
  });
  svg.addEventListener('mouseleave', hideTip);

  window.ready.then(() => { document.body.classList.add('ready'); syncPlay(); frame(); });
  addEventListener('resize', () => dirty = true);
})();
