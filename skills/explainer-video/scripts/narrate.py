#!/usr/bin/env python3
"""One bounded ElevenLabs chapter through `gia integrations elevenlabs`; Python 3.10+, stdlib only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


class SafeError(Exception):
    """An actionable local message containing no credential or generated content."""


VOICE = 'Nhs7eitvQWFTQBsf0yiT'
OUTPUT_FORMAT = 'mp3_44100_128'
# Cache identity includes the generation route, so a different route never reuses audio.
ENDPOINT_POLICY = 'gia integrations elevenlabs text-to-speech convert-with-timestamps'
SETTINGS = dict(stability=0.54, similarity_boost=0.78, style=0.12,
                use_speaker_boost=True, speed=1.2)
SEED = 1729
# A ten-thousand-character chapter can take minutes to render.
TIMEOUT_MS = 300_000


def snake_alignment(alignment):
    """Keep the alignment file format captions.py and earlier chapters already use."""
    if alignment is None:
        return None
    return dict(characters=alignment['characters'],
                character_start_times_seconds=alignment['characterStartTimesSeconds'],
                character_end_times_seconds=alignment['characterEndTimesSeconds'])


def gia_command(a, audio, settings):
    command = [a.gia, 'integrations', 'elevenlabs', 'text-to-speech',
               'convert-with-timestamps', a.voice, '--text-file', '-', '--out', str(audio),
               '--model-id', a.model, '--output-format', OUTPUT_FORMAT,
               '--stability', str(settings['stability']),
               '--similarity-boost', str(settings['similarity_boost']),
               '--style', str(settings['style']), '--speed', str(settings['speed']),
               '--speaker-boost' if settings['use_speaker_boost'] else '--no-speaker-boost',
               '--seed', str(SEED), '--timeout-ms', str(TIMEOUT_MS), '--json']
    for flag, path in [('--previous-text-file', a.previous_text), ('--next-text-file', a.next_text)]:
        if path:
            command += [flag, str(path)]
    for request_id in a.previous_request_id:
        command += ['--previous-request-id', request_id]
    # gia defines global flags such as --staging on leaf commands only.
    return command + a.gia_flag


def generate(a, text, audio, settings):
    binary = shutil.which(a.gia) or (a.gia if Path(a.gia).is_file() else None)
    if not binary:
        raise SafeError('The gia CLI was not found; install it or pass --gia.')
    try:
        result = subprocess.run(gia_command(a, audio, settings), input=text,
                                capture_output=True, text=True, timeout=TIMEOUT_MS / 1000 + 30)
    except (OSError, subprocess.TimeoutExpired):
        raise SafeError('Ambiguous speech failure; no automatic retry. The generation may be billed.') from None
    if result.returncode:
        # gia reports a stable error code; rate limits were already retried server-side.
        try:
            error = json.loads(result.stdout or result.stderr)
            detail = (error.get('details') or {}).get('code') or f'exit {result.returncode}'
        except (json.JSONDecodeError, AttributeError):
            detail = f'exit {result.returncode}'
        raise SafeError(f'Speech generation failed ({detail}); stopped. Do not retry a 502/timeout '
                        'automatically: it may already be billed.') from None
    try:
        data = json.loads(result.stdout)
        alignment = data.get('normalizedAlignment') or data.get('alignment')
        if not audio.is_file() or not alignment or not alignment.get('characters'):
            raise ValueError()
    except (ValueError, AttributeError):
        raise SafeError('Invalid success response; generation may be charged. No automatic retry.') from None
    return data


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('text', type=Path, help='UTF-8 chapter narration')
    p.add_argument('--out', required=True, type=Path, help='Output stem; writes .mp3 and .json')
    p.add_argument('--generate', action='store_true', help='Perform one paid generation (otherwise dry-run)')
    p.add_argument('--voice', default=VOICE)
    p.add_argument('--model', default='eleven_multilingual_v2')
    p.add_argument('--speed', type=float, default=1.2, help='Generation speed, supported range 0.7..1.2')
    p.add_argument('--stability', type=float, default=0.54)
    p.add_argument('--similarity', type=float, default=0.78)
    p.add_argument('--style', type=float, default=0.12)
    p.add_argument('--no-speaker-boost', action='store_true')
    p.add_argument('--max-chars', type=int, default=4000, help='Per-request cap, including sample')
    p.add_argument('--previous-text', type=Path, help='FILE holding the end of the previous chapter (context only, not spoken)')
    p.add_argument('--next-text', type=Path, help='FILE holding the start of the next chapter (context only, not spoken)')
    p.add_argument('--previous-request-id', action='append', default=[],
                   help='request_id of the preceding chapter, for stitching (repeatable, at most 3)')
    p.add_argument('--gia', default='gia', help='gia CLI executable')
    p.add_argument('--gia-flag', action='append', default=[],
                   help='Extra global gia flag, e.g. --gia-flag=--staging (repeatable)')
    a = p.parse_args()
    text = a.text.read_text(encoding='utf-8').strip()
    if not text or not 0 < len(text) <= a.max_chars <= 10000:
        p.error('Text must be nonempty and within --max-chars (maximum 10000); split into chapters.')
    if not 0.7 <= a.speed <= 1.2 or not all(0 <= v <= 1 for v in (a.stability, a.similarity, a.style)):
        p.error('Invalid speed/settings.')
    if not a.voice.isalnum():
        p.error('Voice ID must be alphanumeric.')
    if len(a.previous_request_id) > 3:
        p.error('At most three --previous-request-id values.')
    if a.model.startswith('eleven_v4'):
        p.error('This helper sends speed/style settings; v4 requires a different verified request.')
    settings = dict(SETTINGS, speed=a.speed, stability=a.stability,
                    similarity_boost=a.similarity, style=a.style,
                    use_speaker_boost=not a.no_speaker_boost)
    payload = dict(text=text, model_id=a.model, voice_settings=settings, seed=SEED)
    for key, path in [('previous_text', a.previous_text), ('next_text', a.next_text)]:
        if path:
            # gia trims continuity files, so the cache identity hashes what is sent.
            payload[key] = path.read_text(encoding='utf-8').strip()
    if a.previous_request_id:
        payload['previous_request_ids'] = a.previous_request_id
    identity = dict(payload=payload, voice_id=a.voice, output_format=OUTPUT_FORMAT, endpoint_policy=ENDPOINT_POLICY)
    signature = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
    meta, audio = a.out.with_suffix('.json'), a.out.with_suffix('.mp3')
    if meta.exists() and audio.exists():
        old = json.loads(meta.read_text())
        if old.get('signature') == signature and old.get('audio_sha256') == hashlib.sha256(audio.read_bytes()).hexdigest():
            print(json.dumps({'status': 'cached', 'characters': len(text)}))
            return
        if a.generate:
            p.error('Output exists with different inputs or damaged audio; choose a new output stem.')
    elif a.generate and (meta.exists() or audio.exists()):
        p.error('Incomplete existing output; inspect it privately and choose a new stem.')
    print(json.dumps({'status': 'generate' if a.generate else 'dry-run',
                      'characters': len(text), 'voice': a.voice, 'model': a.model,
                      'settings': settings}), flush=True)
    if not a.generate:
        return
    # Restrictive files; gia also writes the audio privately and never clobbers.
    os.umask(0o077)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    data = generate(a, text, audio, settings)
    raw = audio.read_bytes()
    meta.write_text(json.dumps(dict(signature=signature, audio_sha256=hashlib.sha256(raw).hexdigest(),
                                   voice_id=a.voice, model_id=a.model, output_format=OUTPUT_FORMAT, settings=settings,
                                   characters=len(text), billed_characters=data.get('characterCost'),
                                   request_id=data.get('requestId'),
                                   alignment=snake_alignment(data.get('alignment')),
                                   normalized_alignment=snake_alignment(data.get('normalizedAlignment'))),
                               indent=2), encoding='utf-8')
    print(json.dumps({'status': 'saved', 'characters': len(text),
                      'billed_characters': data.get('characterCost'), 'request_id': data.get('requestId')}))


if __name__ == '__main__':
    try:
        main()
    except SafeError as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)
    except (ValueError, OSError, json.JSONDecodeError):
        # Deliberately suppress exception payloads and paths.
        print('Narration stopped safely; check inputs, output integrity, and account privately.', file=sys.stderr)
        sys.exit(1)
