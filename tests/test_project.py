import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from speechlab.metrics import evaluate
from speechlab.export import timestamp, save
from speechlab.cli import main

class MetricsTests(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(evaluate('Żółć, GĘŚ!', 'żółć gęś')['wer'], 0)
    def test_substitution(self):
        r = evaluate('ala ma kota', 'ala ma psa')
        self.assertEqual(r['substitutions'], 1)
        self.assertAlmostEqual(r['wer'], 1/3)
    def test_deletions(self):
        self.assertEqual(evaluate('ala ma kota', '')['deletions'], 3)
    def test_insertions_above_one(self):
        r = evaluate('ala', 'ala ma dużego kota')
        self.assertEqual(r['insertions'], 3)
        self.assertEqual(r['wer'], 3)
    def test_empty_reference(self):
        with self.assertRaises(ValueError):
            evaluate('... ', 'tekst')
    def test_numbers(self):
        self.assertGreater(evaluate('25', 'dwadzieścia pięć')['wer'], 0)
    def test_character_error_rate(self):
        result = evaluate('Żółć!', 'żółk')
        self.assertEqual(result['character_edits'], 1)
        self.assertEqual(result['reference_characters'], 4)
        self.assertAlmostEqual(result['cer'], 1/4)

class ExportTests(unittest.TestCase):
    def test_rounding(self):
        self.assertEqual(timestamp(59.9999), '00:01:00,000')
        self.assertEqual(timestamp(3661.125), '01:01:01,125')
    def test_utf8_and_srt(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            save({'text':'Żółć', 'segments':[dict(start=1.25,end=2.5,text='Żółć')]},p)
            self.assertIn('00:00:01,250 --> 00:00:02,500', (p/'napisy.srt').read_text(encoding='utf-8'))
            self.assertEqual(json.loads((p/'raport.json').read_text(encoding='utf-8'))['text'],'Żółć')

class FakeRecognizer:
    """Zastępnik do testów integracji, nie model rozpoznawania."""
    def __init__(self, config):
        self.load_seconds = 0.1
    def transcribe(self, path):
        if path.stem == 'broken':
            raise ValueError('Uszkodzony plik testowy')
        return dict(text='ala' if path.stem=='short' else 'ala ma kota',
                    audio_seconds=10, processing_seconds=2, rtf=0.2, segments=[])

class WorkflowTests(unittest.TestCase):
    @patch('speechlab.cli.Recognizer', FakeRecognizer)
    def test_batch(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            audio, refs, out = p/'audio', p/'refs', p/'out'
            audio.mkdir(); refs.mkdir()
            for name in ['short','long','broken']:
                (audio/f'{name}.wav').touch()
            (refs/'short.txt').write_text('ola',encoding='utf-8')
            (refs/'long.txt').write_text('ala ma kota',encoding='utf-8')
            self.assertEqual(main([str(audio),'--references',str(refs),'--output',str(out)]),1)
            r=json.loads(next(out.glob('*/podsumowanie.json')).read_text(encoding='utf-8'))
            self.assertEqual(r['corpus_wer'],0.25)
            self.assertAlmostEqual(r['corpus_cer'],1/14)
            self.assertEqual(r['failed'],1)
            self.assertEqual(r['evaluated'],2)
            report=json.loads(next(out.glob('*/nagrania/short.wav/raport.json')).read_text(encoding='utf-8'))
            self.assertAlmostEqual(report['evaluation']['cer'],1/3)
    @patch('speechlab.cli.Recognizer', FakeRecognizer)
    def test_missing_reference_unique_runs(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            audio,refs,out=p/'audio',p/'refs',p/'out'
            audio.mkdir(); refs.mkdir(); (audio/'short.wav').touch()
            for _ in range(2):
                self.assertEqual(main([str(audio),'--references',str(refs),'--output',str(out)]),1)
            self.assertEqual(len(list(out.iterdir())),2)
            r=json.loads(next(out.glob('*/podsumowanie.json')).read_text(encoding='utf-8'))
            self.assertIsNone(r['corpus_wer'])
            self.assertIsNone(r['corpus_cer'])
            self.assertEqual(r['successful'],1)

if __name__=='__main__':
    unittest.main()
