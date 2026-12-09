#!/usr/bin/env python3
"""Offline behavior tests; Python 3.10+ stdlib. Never invokes gia or contacts ElevenLabs."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.dont_write_bytecode = True


def load(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name+'.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


narrate, captions = load('narrate'), load('captions')


def alignment(text):
    return dict(characters=list(text), character_start_times_seconds=[i*.06 for i in range(len(text))],
                character_end_times_seconds=[(i+1)*.06 for i in range(len(text))])


def camel(alignment):
    return dict(characters=alignment['characters'],
                characterStartTimesSeconds=alignment['character_start_times_seconds'],
                characterEndTimesSeconds=alignment['character_end_times_seconds'])


class Offline(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.text = self.root/'text.txt'
        self.text.write_text('A fact becomes a useful output.')
        self.stem = self.root/'audio'

    def run_narrate(self, *options):
        buf = io.StringIO()
        with patch.object(sys, 'argv', ['narrate.py',str(self.text),'--out',str(self.stem),*options]), contextlib.redirect_stdout(buf):
            narrate.main()
        return buf.getvalue()

    def fake_gia(self, command, **_):
        out = Path(command[command.index('--out')+1])
        out.write_bytes(b'ID3audio')
        payload = dict(path=str(out), bytes=8, requestId='offline-request', characterCost=30,
                       alignment=camel(alignment(self.text.read_text())), normalizedAlignment=None)
        return subprocess.CompletedProcess(command, 0, stdout=json.dumps(payload), stderr='')

    def generate(self, *options):
        with patch.object(narrate.shutil, 'which', return_value='/usr/bin/gia'), patch.object(narrate.subprocess, 'run', side_effect=self.fake_gia) as run:
            self.run_narrate('--generate', *options)
        return run

    def test_dry_run_never_invokes_gia(self):
        with patch.object(narrate.subprocess, 'run', side_effect=AssertionError('gia invoked')):
            self.assertIn('dry-run',self.run_narrate())
        self.assertFalse(self.stem.with_suffix('.json').exists())

    def test_cache_identity_and_integrity(self):
        self.generate()
        with patch.object(narrate.subprocess, 'run', side_effect=AssertionError('gia invoked')):
            self.assertIn('cached', self.run_narrate('--generate'))
            # Voice is a CLI argument, but must ALSO participate in cache identity.
            self.assertIn('dry-run',self.run_narrate('--voice','DifferentVoice'))
            self.assertIn('dry-run',self.run_narrate('--speed','1.1'))
            self.assertIn('dry-run',self.run_narrate('--previous-request-id','req_1'))
            with patch.object(narrate,'OUTPUT_FORMAT','mp3_44100_192'):
                self.assertIn('dry-run',self.run_narrate())
            with patch.object(narrate,'ENDPOINT_POLICY','other route'):
                self.assertIn('dry-run',self.run_narrate())
            self.stem.with_suffix('.mp3').write_bytes(b'damaged')
            self.assertIn('dry-run',self.run_narrate())

    def test_settings_request_and_alignment_saved(self):
        run = self.generate('--previous-request-id', 'req_prev')
        command = run.call_args.args[0]
        self.assertEqual(command[1:7], ['integrations','elevenlabs','text-to-speech','convert-with-timestamps',narrate.VOICE,'--text-file'])
        self.assertEqual(command[command.index('--speed')+1], '1.2')
        self.assertEqual(command[command.index('--previous-request-id')+1], 'req_prev')
        self.assertEqual(run.call_args.kwargs['input'], self.text.read_text())
        meta = json.loads(self.stem.with_suffix('.json').read_text())
        self.assertEqual(meta['alignment']['characters'], list(self.text.read_text()))
        self.assertEqual(meta['alignment']['character_start_times_seconds'][1], .06)
        self.assertEqual(meta['request_id'], 'offline-request')
        self.assertEqual(meta['billed_characters'], 30)

    def test_global_gia_flags_follow_the_leaf_command(self):
        command = self.generate('--gia-flag=--staging').call_args.args[0]
        self.assertEqual(command[-1], '--staging')
        self.assertEqual(command[1], 'integrations')

    def test_failure_is_safe_and_never_retried(self):
        failed = subprocess.CompletedProcess([], 1, stdout=json.dumps({'error':'SECRET-REMOTE-BODY','details':{'code':'elevenlabs_upstream','message':'SECRET-REMOTE-BODY'}}), stderr='')
        with patch.object(narrate.shutil, 'which', return_value='/usr/bin/gia'), patch.object(narrate.subprocess, 'run', return_value=failed) as run:
            with self.assertRaises(narrate.SafeError) as caught:
                self.run_narrate('--generate')
        self.assertIn('elevenlabs_upstream', str(caught.exception))
        self.assertNotIn('SECRET', str(caught.exception))
        self.assertEqual(run.call_count, 1)
        self.assertFalse(self.stem.with_suffix('.json').exists())

    def test_timeout_never_retries(self):
        with patch.object(narrate.shutil, 'which', return_value='/usr/bin/gia'), patch.object(narrate.subprocess, 'run', side_effect=subprocess.TimeoutExpired('gia', 1)) as run:
            with self.assertRaises(narrate.SafeError):self.run_narrate('--generate')
        self.assertEqual(run.call_count, 1)

    def test_caption_offset_line_limits_and_reconstruction(self):
        text='First, keep the fact. Then reuse its meaning.'
        cues=captions.cues(alignment(text),offset=3,width=25)
        self.assertEqual(cues[0]['start'],3)
        self.assertEqual(' '.join(c['text'].replace('\n',' ') for c in cues),text)
        self.assertTrue(all(len(c['text'].splitlines())<=2 for c in cues))
        self.assertEqual(captions.stamp(59.9996),'00:01:00.000')

    def test_caption_drops_ssml_breaks_and_shows_digits(self):
        text='We cut it. <break time="0.3s" /> Only twenty cents was new.'
        cues=captions.cues(alignment(text),display={'twenty cents':'20 cents'})
        joined=' '.join(c['text'].replace('\n',' ') for c in cues)
        self.assertEqual(joined,'We cut it. Only 20 cents was new.')

    def test_caption_lines_avoid_glue_and_split_names(self):
        lines=captions.two_lines('So in January, during budget season, we bring North Kitsap a side-by-side'.split(),44)
        self.assertEqual(len(lines),2)
        self.assertFalse(lines[0].endswith(('North','the','we')))

    def test_bad_alignment_rejected(self):
        for mutate in [lambda a:a['character_start_times_seconds'].__setitem__(1,float('nan')),
                       lambda a:a['character_start_times_seconds'].__setitem__(1,-1),
                       lambda a:a['character_end_times_seconds'].pop()]:
            a=alignment('Bad input.');mutate(a)
            with self.assertRaises(ValueError):captions.cues(a)

    def test_caption_files_and_vtt_escaping(self):
        source=self.root/'align.json';source.write_text(json.dumps({'alignment':alignment('A <fact> stays.')}))
        out=self.root/'captions'
        with patch.object(sys,'argv',['captions.py',str(source),'--out',str(out)]), contextlib.redirect_stdout(io.StringIO()):captions.main()
        self.assertIn('&lt;fact&gt;',out.with_suffix('.vtt').read_text())
        self.assertIn('00:00:00,000',out.with_suffix('.srt').read_text())
        self.assertTrue(out.with_suffix('.json').is_file())


if __name__ == '__main__':unittest.main(verbosity=2)
