#!/usr/bin/env python3
"""Convert ElevenLabs character alignment to JSON/SRT/VTT; Python 3.10+, stdlib only."""
import argparse
import html
import json
import math
from pathlib import Path
import re
import sys
import textwrap


class Word:
    """A caption token: character span [a, b) into the alignment plus display text."""
    def __init__(self, a, b, text):
        self.a, self.b, self.text = a, b, text

    def start(self):
        return self.a

    def end(self):
        return self.b

    def group(self):
        return self.text


GLUE = {'a', 'an', 'the', 'of', 'in', 'on', 'to', 'and', 'for', 'by', 'with', 'its', 'our', 'we'}


def tokens(chars, display=None):
    """Words from the alignment, without SSML <break .../> tags (ElevenLabs can return them as
    zero-duration characters), with spoken number phrases merged into their display form."""
    raw, in_tag = [], False
    for m in re.finditer(r'\S+', ''.join(chars)):
        if m.group().startswith('<break'):
            in_tag = True
        if not in_tag:
            raw.append(Word(m.start(), m.end(), m.group()))
        if in_tag and m.group().endswith('/>'):
            in_tag = False
    norm = lambda x: re.sub(r'[^a-z0-9-]', '', x.lower())
    keys = sorted(((k.split(), v) for k, v in (display or {}).items()), key=lambda kv: -len(kv[0]))
    out, i = [], 0
    while i < len(raw):
        for ks, v in keys:
            n = len(ks)
            if [norm(w.text) for w in raw[i:i+n]] == [norm(k) for k in ks]:
                tail = re.sub(r'^.*?([.,;:!?]*)$', r'\1', raw[i+n-1].text)
                out.append(Word(raw[i].a, raw[i+n-1].b, v + tail))
                i += n
                break
        else:
            out.append(raw[i])
            i += 1
    return out


def two_lines(words, width):
    """Wrap a phrase into at most two balanced lines; avoid ending line one on a glue word
    ("the", "of") or splitting a proper name. Falls back to textwrap for longer phrases."""
    phrase = ' '.join(words)
    if len(phrase) <= width:
        return [phrase]
    best = None
    for j in range(1, len(words)):
        l1, l2 = ' '.join(words[:j]), ' '.join(words[j:])
        if len(l1) > width or len(l2) > width:
            continue
        a, b = words[j-1], words[j]
        glue = a.lower() in GLUE or (a[:1].isupper() and b[:1].isupper() and a[-1] not in ',;:.')
        score = abs(len(l1) - len(l2)) + (40 if glue else 0) - (12 if a[-1] in ',;:' else 0)
        if best is None or score < best[0]:
            best = (score, [l1, l2])
    return best[1] if best else textwrap.wrap(phrase, width=width, break_long_words=False, break_on_hyphens=False)


def cues(alignment, offset=0, width=42, max_seconds=4, display=None):
    chars = alignment['characters']
    starts = alignment['character_start_times_seconds']
    ends = alignment['character_end_times_seconds']
    if not len(chars) == len(starts) == len(ends) or not chars:
        raise ValueError('Empty or inconsistent alignment arrays')
    if not all(isinstance(c, str) and len(c) == 1 for c in chars):
        raise ValueError('Expected one character per alignment entry')
    if not all(isinstance(v, (float, int)) and math.isfinite(v) for v in [*starts, *ends, offset]):
        raise ValueError('Nonfinite timing')
    if offset < 0 or any(s < 0 or e < s for s, e in zip(starts, ends)):
        raise ValueError('Invalid timing')
    if any(a > b for a, b in zip(starts, starts[1:])) or any(a > b for a, b in zip(ends, ends[1:])):
        raise ValueError('Timing must be monotonic')
    words = tokens(chars, display)
    out, group = [], []
    def emit():
        first, last = group[0], group[-1]
        phrase = ' '.join(w.group() for w in group)
        lines = two_lines([w.group() for w in group], width)
        if len(lines) > 2 or any(len(line) > width for line in lines):
            raise ValueError('Caption too wide; revise narration or increase --width after visual review')
        start, end = starts[first.start()] + offset, ends[last.end()-1] + offset
        if end <= start:
            raise ValueError('Zero-duration caption')
        if out and start < out[-1]['end']:
            raise ValueError('Overlapping caption timing')
        out.append(dict(start=start, end=end, text='\n'.join(lines)))
    for word in words:
        candidate = ' '.join(w.group() for w in [*group, word])
        if group and (len(textwrap.wrap(candidate, width, break_long_words=False, break_on_hyphens=False)) > 2
                      or ends[word.end()-1] - starts[group[0].start()] > max_seconds):
            emit()
            group = []
        group.append(word)
        if re.search(r'[.!?]$', word.group()):
            emit()
            group = []
    if group:
        emit()
    if not out:
        raise ValueError('No spoken words')
    return out


def stamp(seconds, sep='.'):
    ms = round(seconds * 1000)
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f'{h:02}:{m:02}:{s:02}{sep}{ms:03}'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('alignment', type=Path)
    p.add_argument('--out', required=True, type=Path, help='Output stem for JSON, SRT and VTT')
    p.add_argument('--offset', type=float, default=0, help='Decoded prior audio durations plus gaps, seconds')
    p.add_argument('--width', type=int, default=42, help='Characters per line, verify rendered font width')
    p.add_argument('--max-seconds', type=float, default=4)
    p.add_argument('--display', type=Path, help='JSON map of spoken phrases to caption text, e.g. {"twenty cents": "20 cents"}')
    a = p.parse_args()
    if a.width < 10 or not math.isfinite(a.max_seconds) or a.max_seconds <= 0:
        p.error('Invalid caption limits')
    data = json.loads(a.alignment.read_text())
    al = data.get('normalized_alignment') or data.get('alignment') or data
    display = json.loads(a.display.read_text()) if a.display else None
    result = cues(al, a.offset, a.width, a.max_seconds, display)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.with_suffix('.json').write_text(json.dumps(result, indent=2))
    for ext, sep in [('srt', ','), ('vtt', '.')]:
        blocks = []
        for i, cue in enumerate(result, 1):
            if round(cue['start']*1000) >= round(cue['end']*1000):
                raise ValueError('Caption too short for millisecond output')
            # VTT uses markup parsing; escape text. SRT remains plain text.
            text = html.escape(cue['text']) if ext == 'vtt' else cue['text']
            blocks.append(f"{i}\n{stamp(cue['start'], sep)} --> {stamp(cue['end'], sep)}\n{text}\n")
        a.out.with_suffix('.'+ext).write_text(('WEBVTT\n\n' if ext == 'vtt' else '') + '\n'.join(blocks), encoding='utf-8')
    print(f'{len(result)} aligned caption cues saved')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError) as error:
        print(f'Caption conversion failed: {error}', file=sys.stderr)
        sys.exit(1)
