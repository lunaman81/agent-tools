#!/usr/bin/env python3
"""Build one or more explainers from their folders.

Each folder holds explainer.json (the script and page text) and scenes.js (one drawing
function per chapter). The build narrates every line, times captions and chapters from the
real audio, and writes narration.mp3, timeline.json, captions.vtt, transcript.md,
build-report.json and index.html into the same folder.

Usage:  python3 build.py DIR [DIR ...] [--say]

Voice: ElevenLabs (Brian, Flash model) when a key is available, else macOS `say`.
The key comes from $ELEVENLABS_API_KEY, or is read from 1Password with `op` only when a
line is not already cached (one Touch ID per build run, however many folders). Every
line is cached by its text in ~/.cache/explainer-tts, so rebuilding costs nothing.
The key is never written to disk or printed.
"""
import hashlib, html, json, os, subprocess, sys, wave
from array import array

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(SKILL, 'assets', 'page.template.html')
CACHE = os.path.expanduser(os.environ.get('EXPLAINER_TTS_CACHE', '~/.cache/explainer-tts'))
SR = 22050
GAP, CH_GAP, LEAD, TAIL = 0.32, 1.1, 0.4, 0.6
EL_VOICE, EL_MODEL = 'nPczCjzI2devNBz1zQrb', 'eleven_flash_v2_5'  # Brian; Flash costs half
OP_ACCOUNT = 'luna-o-family.1password.com'
OP_ITEM = 'telwzlhotb4qihwjajsu3cdgc4'  # "ElevenLabs API key" in Gabe's Vault, field credential
SAY_VOICE, SAY_RATE = 'Samantha', 178

STATE = {'key': os.environ.get('ELEVENLABS_API_KEY'), 'key_tried': False, 'force_say': False,
         'el_chars_sent': 0, 'el_lines_sent': 0, 'cached_lines': 0, 'say_lines': 0}


def el_key():
    if STATE['key'] or STATE['key_tried'] or STATE['force_say']:
        return STATE['key']
    STATE['key_tried'] = True
    try:
        r = subprocess.run(['op', 'item', 'get', OP_ITEM, '--account', OP_ACCOUNT, '--fields', 'credential',
                            '--reveal'], capture_output=True, text=True, timeout=120)
        if r.returncode == 0 and r.stdout.strip():
            STATE['key'] = r.stdout.strip()
        else:
            print('! 1Password did not hand over the ElevenLabs key (%s); using macOS say'
                  % (r.stderr.strip().splitlines() or ['no output'])[-1][:120], file=sys.stderr)
    except Exception as e:
        print('! could not run op (%s); using macOS say' % e, file=sys.stderr)
    return STATE['key']


def trim(pcm):
    """Cut leading and trailing near-silence so captions start when the voice starts."""
    a = array('h'); a.frombytes(pcm)
    thr = 600
    first = next((i for i, x in enumerate(a) if abs(x) > thr), 0)
    last = next((i for i in range(len(a) - 1, -1, -1) if abs(a[i]) > thr), len(a) - 1)
    pad = int(0.03 * SR)
    return a[max(0, first - pad):min(len(a), last + pad)].tobytes()


def synth_el(text, key):
    import urllib.request
    req = urllib.request.Request(
        f'https://api.elevenlabs.io/v1/text-to-speech/{EL_VOICE}?output_format=pcm_{SR}',
        data=json.dumps({'text': text, 'model_id': EL_MODEL}).encode(),
        headers={'xi-api-key': key, 'Content-Type': 'application/json'})
    return urllib.request.urlopen(req, timeout=120).read()


def synth(text):
    """Return (mono 16-bit pcm at SR, engine)."""
    os.makedirs(CACHE, exist_ok=True)
    el_path = os.path.join(CACHE, hashlib.sha1(f'el|{EL_VOICE}|{EL_MODEL}|{text}'.encode()).hexdigest()[:16] + '.pcm')
    if os.path.exists(el_path) and not STATE['force_say']:
        STATE['cached_lines'] += 1
        return open(el_path, 'rb').read(), 'elevenlabs'
    key = el_key()
    if key:
        data = synth_el(text, key)
        open(el_path, 'wb').write(data)
        STATE['el_chars_sent'] += len(text)
        STATE['el_lines_sent'] += 1
        return data, 'elevenlabs'
    path = os.path.join(CACHE, hashlib.sha1(f'say|{SAY_VOICE}|{SAY_RATE}|{text}'.encode()).hexdigest()[:16] + '.wav')
    if not os.path.exists(path):
        subprocess.run(['say', '-v', SAY_VOICE, '-r', str(SAY_RATE), '--file-format=WAVE',
                        f'--data-format=LEI16@{SR}', '-o', path, text], check=True)
    STATE['say_lines'] += 1
    with wave.open(path) as w:
        assert w.getframerate() == SR and w.getnchannels() == 1
        return w.readframes(w.getnframes()), 'say'


def silence(sec):
    return b'\x00\x00' * int(round(sec * SR))


def lines_of(ch):
    for ln in ch['lines']:
        yield (ln, None) if isinstance(ln, str) else (ln[0], ln[1] if len(ln) > 1 else None)


def build(d):
    d = os.path.abspath(d)
    sent_before = STATE['el_chars_sent']
    spec = json.load(open(os.path.join(d, 'explainer.json')))
    scenes_js = open(os.path.join(d, 'scenes.js')).read()
    pcm = bytearray(silence(LEAD))
    t, engines = LEAD, set()
    scenes, vtt = [], ['WEBVTT', '']
    md = [f"# {spec['title']}: narration", '']
    for ci, ch in enumerate(spec['chapters']):
        start = t if ci else 0.0
        cues = []
        md += [f"## {ci + 1:02d} {ch['title']}", '']
        lines = list(lines_of(ch))
        for li, (show, spoken) in enumerate(lines):
            audio, eng = synth(spoken or show)
            engines.add(eng)
            audio = trim(audio)
            dur = len(audio) / 2 / SR
            cues.append({'t': round(t, 3), 'end': round(t + dur, 3), 'text': show, 'spoken': spoken or show})
            pcm += audio
            t += dur
            gap = CH_GAP if li == len(lines) - 1 else GAP
            pcm += silence(gap)
            t += gap
            md.append(show)
        md.append('')
        scenes.append({'title': ch['title'], 'start': round(start, 3), 'duration': round(t - start, 3), 'cues': cues})
    pcm += silence(TAIL)
    t += TAIL
    scenes[-1]['duration'] = round(t - scenes[-1]['start'], 3)
    raw = os.path.join(d, '.narration.raw')
    open(raw, 'wb').write(pcm)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', raw,
                    '-codec:a', 'libmp3lame', '-b:a', '56k', os.path.join(d, 'narration.mp3')], check=True)
    os.remove(raw)
    timeline = {'duration': round(t, 3), 'scenes': scenes}
    fmt = lambda s: f'{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{s % 60:06.3f}'
    for sc in scenes:
        for c in sc['cues']:
            vtt += [f"{fmt(c['t'])} --> {fmt(c['end'])}", c['text'], '']
    json.dump(timeline, open(os.path.join(d, 'timeline.json'), 'w'), indent=1, ensure_ascii=False)
    open(os.path.join(d, 'captions.vtt'), 'w').write('\n'.join(vtt))
    open(os.path.join(d, 'transcript.md'), 'w').write('\n'.join(md))

    length = f'{round(t)}-second' if t < 100 else f'{round(t / 60)}-minute'
    cheat = spec['cheat']
    dates = ''.join(f'<div><b>{html.escape(a)}</b> · {html.escape(b)}</div>' for a, b in cheat.get('dates', []))
    page_tl = {'duration': timeline['duration'], 'scenes': [
        {**sc, 'cues': [{k: c[k] for k in ('t', 'end', 'text')} for c in sc['cues']]} for sc in scenes]}
    src = open(TEMPLATE).read()
    rep = {'{{TITLE}}': html.escape(spec['title']), '{{LEDE}}': html.escape(spec['lede']).replace('{{LENGTH}}', length),
           '{{SEARCH}}': html.escape(spec.get('search', spec['lede']), quote=True), '{{LENGTH}}': length,
           '{{CHEAT_HEADING}}': html.escape(cheat.get('heading', 'What to type or do')),
           '{{CHEAT_SUB}}': html.escape(cheat.get('sub', 'Everyday situations')),
           '{{DATES}}': f'<div class="dates">{dates}</div>' if dates else ''}
    for k, v in rep.items():
        src = src.replace(k, v)
    src = src.replace('/*TIMELINE*/null', json.dumps(page_tl, separators=(',', ':'), ensure_ascii=False))
    src = src.replace('/*CONTENT*/null', json.dumps(spec, separators=(',', ':'), ensure_ascii=False).replace('</', '<\\/'))
    src = src.replace('/*SCENES*/', scenes_js)
    open(os.path.join(d, 'index.html'), 'w').write(src)

    words = sum(len(s.split()) for ch in spec['chapters'] for s, _ in lines_of(ch))
    report = {'duration_s': round(t, 1), 'words': words, 'chapters': len(scenes),
              'voice': 'elevenlabs' if engines == {'elevenlabs'} else 'say' if engines == {'say'} else 'mixed',
              'voice_id': EL_VOICE, 'model': EL_MODEL,
              'elevenlabs_characters_sent': STATE['el_chars_sent'] - sent_before,
              'spoken_characters': sum(len(sp or sh) for ch in spec['chapters'] for sh, sp in lines_of(ch))}
    json.dump(report, open(os.path.join(d, 'build-report.json'), 'w'), indent=1)
    print(f"{os.path.basename(d)}: {t:.1f}s ({t / 60:.2f} min), {words} words, {len(scenes)} chapters, voice {report['voice']}")
    for sc in scenes:
        print(f"  {sc['start']:7.2f}  {sc['duration']:6.2f}  {sc['title']}")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    STATE['force_say'] = '--say' in sys.argv
    if not args:
        sys.exit(__doc__)
    for d in args:
        build(d)
    print(f"ElevenLabs: {STATE['el_chars_sent']} characters sent ({STATE['el_lines_sent']} new lines), "
          f"{STATE['cached_lines']} lines from cache, {STATE['say_lines']} lines in macOS say")


if __name__ == '__main__':
    main()
