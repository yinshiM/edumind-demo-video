"""Source tests. Run with python -X utf8 -m unittest discover -s tests -v."""
import ast
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'scripts'), str(ROOT / 'build')]
import check
import demo
import motion
import package
import quick


class Release(unittest.TestCase):
    def test_allowlist(self):
        self.assertEqual(len(package.FILES),len(set(package.FILES)))
        for f in package.FILES:
            path=ROOT/f
            self.assertTrue(path.is_file() and path.resolve().is_relative_to(ROOT),f)
            self.assertNotIn(path.suffix.lower(),{'.wav','.mp4','.mp3','.key','.log','.exe','.dll'})
            if f.endswith('.py'):
                ast.parse(path.read_text('utf-8'))
        self.assertRegex(package.VERSION,r'^\d+\.\d+\.\d+$')
        self.assertIn(package.ZIP,(ROOT/'README.md').read_text('utf-8'))

    def test_locks(self):
        for file in ('inputs.json','toolchain.json'):
            for key,item in package.load(file).items():
                self.assertEqual(Path(key).name,key)
                self.assertRegex(item['sha256'],r'^[a-f0-9]{64}$')
                self.assertTrue(item['url'].startswith('https://'))
        self.assertEqual(set(package.load('media.json')),{'ffmpeg.exe','ffprobe.exe'})

    def test_local_links(self):
        for name in package.FILES:
            if not name.endswith('.md'):
                continue
            for url in re.findall(r'\]\(([^)\s]+)\)',(ROOT/name).read_text('utf-8')):
                if not url.startswith(('https://','#')):
                    linked=((ROOT/name).parent/url.partition('#')[0]).resolve()
                    self.assertTrue(linked.is_file(),f'{name} -> {url}')
                    self.assertIn(linked.relative_to(ROOT).as_posix(),package.FILES)

    def test_samples(self):
        for name in ('example','motion','effects'):
            base=ROOT/'assets'
            for s in json.loads((base/f'{name}.json').read_text('utf-8'))['scenes']:
                self.assertTrue(demo.source(base,s['source']).is_file())
                self.assertNotIn('audio',s)
                self.assertTrue(demo.captions(s['text']))
                if name == 'example':
                    self.assertEqual(s['focus'][2],1)
                n=round(s.get('hold',10)*demo.FPS)
                motion.paint('',s,n,demo.FPS,demo.stamp)
                motion.zoom_filter(s,n,demo.FPS,s.get('focus',[0,0,1])[2])

    def test_quick(self):
        with tempfile.TemporaryDirectory() as d:
            file=Path(d)/'中文 空格.png'
            file.touch()
            s=quick.project_for(f'"{file}"','  核对结果。 ')['scenes'][0]
            self.assertEqual(s['text'],'核对结果。')
            self.assertEqual(Path(s['source']),file.resolve())
            self.assertNotIn('focus',s)
            for body in ('  ','。','字'*2001):
                with self.assertRaises(ValueError):
                    quick.project_for(file,body)
        for f in ('https://example.org/a.png',r'\\host\share\1.mp4','//host/media'):
            with self.assertRaises(ValueError):
                quick.local_file(f,'素材')

    def test_timing(self):
        for f in (0,1,24,25,1501,90001):
            self.assertAlmostEqual(check.sec(demo.stamp(f)),f/demo.FPS)
        with self.assertRaises(ValueError):
            motion.zoom_filter({'zoom_window':[4,8]},100,25,1.2)

    def test_vectors(self):
        for effect in motion.KINDS:
            s={'effects':[dict(type=effect,at=.6,text='提示',value=6,rows=['第一行','第二行'])]}
            data,sounds=motion.paint('',s,100,25,demo.stamp)
            self.assertIn('Dialogue:',data,effect)
            self.assertFalse(sounds)
        for bad in [dict(type='missing'),dict(type='guide',point=[1.2,.5]),
                    dict(type='circle',at=5),dict(type='title',text='')]:
            with self.assertRaises(ValueError):
                motion.paint('',{'effects':[bad]},100,25,demo.stamp)

    def test_caption_data(self):
        text=r'查看{\pos(1,1)}结果'
        line=motion.text_track(text,['查看'])
        self.assertNotIn(r'\pos',line)
        self.assertIn('1c&H',line)
        self.assertEqual(motion.text_track('正常',[]),'正常')

    def test_audio(self):
        pcm=bytes(48000*2)
        for name in ('click','paper','coin','chime'):
            mixed=motion.mix(pcm,[(.8,name)],48000)
            self.assertEqual(len(mixed),len(pcm))
            self.assertEqual(mixed[:76000],pcm[:76000])
            self.assertNotEqual(mixed,pcm)
            self.assertEqual(mixed,motion.mix(pcm,[(.8,name)],48000))


if __name__ == '__main__':
    unittest.main()
