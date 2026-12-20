"""Assemble the portable release exclusively from the explicit allowlist and locked inputs."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
NAME = 'edumind-demo-video'
VERSION = (ROOT / 'VERSION').read_text('ascii').strip()
ZIP = f'{NAME}-{VERSION}-win-x64.zip'
IMAGE = 'python@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016'
FILES = '''VERSION LICENSE README.md README.en.md SKILL.md THIRD_PARTY.md 开始制作.cmd run-example.cmd video.cmd
CONTRIBUTING.md SECURITY.md docs/guide.md docs/motion.md docs/preview.gif scripts/quick.py
scripts/motion.py assets/motion.json assets/effects.json tests/test_release.py
agents/openai.yaml assets/ask.png assets/form.png assets/example.json
references/usage.md references/semester.md references/agent.md references/cosy-lock.txt
scripts/capture.py scripts/check.py scripts/cosy.py scripts/demo.py scripts/start.py scripts/voice.py
build/package.py build/README.md build/inputs.json build/toolchain.json build/media.json build/media.sh
licenses/GPL-3.txt licenses/mingw-w64-common.txt licenses/gcc-14-base.txt'''.split()
SRC = {'ffmpeg':'COPYING.GPLv2 COPYING.LGPLv2.1 LICENSE.md', 'x264':'COPYING',
       'libass':'COPYING', 'harfbuzz':'COPYING', 'fribidi':'COPYING',
       'freetype':'LICENSE.TXT docs/FTL.TXT', 'zlib':'LICENSE'}
MODELS = 'model.onnx tokens.txt lexicon.txt date.fst phone.fst number.fst new_heteronym.fst'.split()
DLLS = 'sherpa-onnx-c-api.dll onnxruntime.dll onnxruntime_providers_shared.dll'.split()


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def load(name):
    return json.loads((HERE / name).read_text('utf8'))


def fetch(cache, toolchain=False):
    inputs = load('toolchain.json' if toolchain else 'inputs.json')
    def download(row):
        name, obj = row
        dst = cache / name
        if not dst.exists():
            tmp = dst.with_name(name + '.partial')
            subprocess.run(['curl.exe' if os.name == 'nt' else 'curl', '-fsSL', '--proto', '=https',
                            '--retry', '3', obj['url'], '-o', str(tmp)], check=True)
            if digest(tmp) != obj['sha256']:
                raise ValueError('校验失败 ' + name)
            tmp.rename(dst)
        if digest(dst) != obj['sha256']:
            raise ValueError('校验失败 ' + name)
    with ThreadPoolExecutor(max_workers=5) as pool:
        list(pool.map(download, inputs.items()))


def media(cache):
    # Copy only verified .debs and tarballs to the network-isolated container.
    with tempfile.TemporaryDirectory() as work:
        temp = Path(work)
        for name, meta in {**load('inputs.json'), **load('toolchain.json')}.items():
            if name.endswith('.deb') or name.split('.')[0] in SRC:
                if digest(cache/name) != meta['sha256']:
                    raise ValueError(name)
                shutil.copyfile(cache/name, temp/name)
        (temp/'out').mkdir()
        subprocess.run(['docker','run','--rm','--network','none','--cpus=7','--memory=6g',
                        '-v',f'{temp}:/src:ro','-v',f'{HERE}:/build:ro','-v',f'{temp}/out:/out',
                        IMAGE,'bash','-c','apt-get -y --no-install-recommends install /src/*.deb && bash /build/media.sh'],
                       check=True)
        for name, value in load('media.json').items():
            file = temp/'out'/name
            if digest(file) != value:
                raise ValueError('媒体工具与发布哈希不一致，请复核构建环境 ' + name)
            shutil.copyfile(file, cache/name)


def extract(archive, targets, dest):
    with tarfile.open(archive, 'r|*') as src:
        todo = dict(targets)
        for item in src:
            name = item.name.partition('/')[2]
            if name in todo and item.isfile():
                with (dest / todo.pop(name)).open('xb') as f:
                    shutil.copyfileobj(src.extractfile(item), f)
            if not todo:
                break
        if todo:
            raise ValueError(f'{archive.name} 缺少 {todo}')


def stage(cache, root):
    for name, obj in load('inputs.json').items():
        if digest(cache/name) != obj['sha256']:
            raise ValueError('依赖校验失败 ' + name)
    root.mkdir(parents=True)
    for folder in ('runtime/python','runtime/voice','runtime/fonts','runtime/media','sources','licenses'):
        (root/folder).mkdir(parents=True, exist_ok=True)
    for name in FILES:
        file = ROOT / name
        if not file.resolve().is_relative_to(ROOT):
            raise ValueError(name)
        (root/name).parent.mkdir(parents=True, exist_ok=True)
        data = file.read_bytes()
        if not name.endswith('.png'):
            data = data.replace(b'\r\n', b'\n')
            if name.endswith('.cmd'):
                data = data.replace(b'\n', b'\r\n')
        (root/name).write_bytes(data)
    for name, sha in load('media.json').items():
        if digest(cache/name) != sha:
            raise ValueError('媒体工具校验失败 ' + name)
        shutil.copyfile(cache/name, root/'runtime/media'/name)
    for pkg, licenses in SRC.items():
        archive = next(name for name in load('inputs.json') if name.startswith(pkg+'.tar.'))
        shutil.copyfile(cache/archive, root/'sources'/archive)
        extract(cache/archive,{n:'licenses/'+pkg+'-'+Path(n).name for n in licenses.split()},root)
    with zipfile.ZipFile(cache/'python.zip') as src:
        for name in ('python.exe python314.dll python314.zip vcruntime140.dll vcruntime140_1.dll '
                     '_ctypes.pyd libffi-8.dll _bz2.pyd _lzma.pyd _zstd.pyd select.pyd '
                     'unicodedata.pyd LICENSE.txt').split():
            (root/'runtime/python'/name).write_bytes(src.read(name))
    (root/'runtime/python/python314._pth').write_bytes(b'python314.zip\r\n.\r\n..\\..\\scripts\r\n')
    extract(cache/'melo.tar.bz2', {**{n:'runtime/voice/'+n for n in MODELS},
                                    'LICENSE':'licenses/MeloTTS.txt','README.md':'licenses/MeloTTS.md'}, root)
    extract(cache/'tts.tar.bz2', {'lib/'+n:'runtime/voice/'+n for n in DLLS}, root)
    for name in load('inputs.json'):
        if name.endswith('.otf'):
            shutil.copyfile(cache/name, root/'runtime/fonts'/name)
        elif name.endswith(('LICENSE','.txt')):
            shutil.copyfile(cache/name, root/'licenses'/name)
        elif name == 'sherpa-header.h':
            shutil.copyfile(cache/name, root/'sources'/name)
    manifest = ''.join(digest(p)+'  '+p.relative_to(root).as_posix()+'\n'
                       for p in sorted(root.rglob('*'), key=lambda p:p.as_posix()) if p.is_file())
    (root/'MANIFEST.sha256').write_bytes(manifest.encode())


def pack(root, dest):
    with zipfile.ZipFile(dest/ZIP, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as out:
        for p in sorted(root.rglob('*'), key=lambda p:p.as_posix()):
            if p.is_file():
                z = zipfile.ZipInfo(NAME+'/'+p.relative_to(root).as_posix(), (2026,12,20,0,0,0))
                z.create_system = 3
                z.external_attr = 0o100644 << 16
                out.writestr(z, p.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
    value = digest(dest/ZIP)
    with (dest/(ZIP+'.sha256')).open('xb') as f:
        f.write(f'{value}  {ZIP}\n'.encode())
    print(value, dest/ZIP)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cache', type=Path)
    ap.add_argument('dest', type=Path)
    ap.add_argument('--fetch', action='store_true', help='download locked dependencies with curl')
    ap.add_argument('--compile', action='store_true', help='cross-build media tools using Docker')
    ap.add_argument('--stage-only', action='store_true')
    args = ap.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    if args.fetch:
        fetch(args.cache)
        if args.compile:
            fetch(args.cache, True)
    if args.compile:
        media(args.cache.resolve())
    root = args.dest/NAME
    stage(args.cache, root)
    if not args.stage_only:
        pack(root, args.dest)


if __name__ == '__main__':
    main()
