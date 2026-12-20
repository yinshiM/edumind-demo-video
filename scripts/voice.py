"""Windows x64 only. Bind the pinned sherpa-onnx 2.0.4 C ABI, without pip."""
import argparse
import atexit
import ctypes as C
import functools
import os
import re
import wave
from array import array
from contextlib import chdir
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'runtime' / 'voice'
S, I, F, P = C.c_char_p, C.c_int32, C.c_float, C.c_void_p


class Vits(C.Structure):
    _fields_ = [('model', S), ('lexicon', S), ('tokens', S), ('data_dir', S),
                ('noise', F), ('noise_w', F), ('length', F), ('dict_dir', S)]


class Model(C.Structure):
    # Unused engines are zero-filled. The C header is pinned in build/inputs.json.
    _fields_ = [('vits', Vits), ('threads', I), ('debug', I), ('provider', S),
                ('matcha', P*7), ('kokoro', P*8), ('kitten', P*6),
                ('zipvoice', P*8), ('pocket', P*8), ('supertonic', P*7)]


class Config(C.Structure):
    _fields_ = [('model', Model), ('rules', S), ('max_sentences', I),
                ('fars', S), ('silence', F)]


class Audio(C.Structure):
    _fields_ = [('samples', C.POINTER(F)), ('n', I), ('rate', I)]


@functools.lru_cache(maxsize=1)
def load():
    if C.sizeof(Config) != 456:
        raise RuntimeError('配音需要随包的 Windows x64 运行环境。')
    lib = C.CDLL(str(ROOT / 'sherpa-onnx-c-api.dll'))
    def bind(name, result, *types):
        fn = getattr(lib, 'SherpaOnnx' + name)
        fn.argtypes = list(types)
        fn.restype = result
        return fn
    if bind('GetVersionStr', S)() != b'2.0.4':
        raise RuntimeError('语音引擎版本不匹配，请重新解压完整包。')
    create = bind('CreateOfflineTts', P, C.POINTER(Config))
    destroy = bind('DestroyOfflineTts', None, P)
    speak = bind('OfflineTtsGenerate', C.POINTER(Audio), P, S, I, F)
    release = bind('DestroyOfflineTtsGeneratedAudio', None, C.POINTER(Audio))
    cfg = Config()
    cfg.model.vits = Vits(b'model.onnx', b'lexicon.txt', b'tokens.txt', None, .55, .65, 1., None)
    cfg.model.threads = 3
    cfg.model.provider = b'cpu'
    cfg.rules = b'date.fst,phone.fst,number.fst,new_heteronym.fst'
    cfg.max_sentences, cfg.silence = 1, .8
    # Use relative paths for model assets, UTF-8 for text, and Python for WAV I/O.
    with chdir(ROOT):
        engine = create(C.byref(cfg))
    if not engine:
        raise RuntimeError('未能载入随包语音模型，请先运行自检。')
    atexit.register(destroy, engine)
    return engine, speak, release


def synth(text, filename):
    text = text.strip().translate(str.maketrans('', '', '“”‘’「」『』《》'))
    if not text or len(text) > 2000 or '\0' in text:
        raise ValueError('每段请提供 1 到 2000 字的有效旁白。')
    engine, speak, release = load()
    with wave.open(str(filename), 'wb') as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        rate = 0
        for part in re.findall(r'[^。？！\n]{1,96}[。？！]?|[。？！]', text):
            if not re.search(r'\w', part):
                continue
            audio = speak(engine, part.encode('utf8'), 0, 1.0)
            if not audio:
                raise ValueError('中文配音失败，请检查文案或改填 say。')
            try:
                a = audio.contents
                if a.n <= 0 or not a.samples or not 8000 <= a.rate <= 96000:
                    raise ValueError('没有有效配音，请检查文案。')
                if not rate:
                    rate = a.rate
                    out.setframerate(rate)
                if rate != a.rate:
                    raise ValueError('语音采样率发生变化。')
                pcm = array('h', (int(max(-1., min(1., x))*32767) for x in a.samples[:a.n]))
                out.writeframesraw(pcm.tobytes())
            finally:
                release(audio)
        if not rate:
            out.setframerate(44100)
            raise ValueError('请在文案里填写可朗读的文字。')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('text_file', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.output.exists() or args.output.suffix.lower() != '.wav':
        parser.error('请指定新的 .wav 输出文件。')
    args.output.parent.mkdir(exist_ok=True, parents=True)
    synth(args.text_file.read_text('utf-8-sig'), args.output)
    print(args.output)
