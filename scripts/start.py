"""Portable CLI and interactive entry point. No downloads or account configuration."""
import hashlib
import json
import os
import runpy
import subprocess
import sys
import tempfile
import wave
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def invoke(name, *args):
    sys.argv = [str(ROOT / 'scripts' / (name + '.py')), *map(str, args)]
    runpy.run_path(sys.argv[0], run_name='__main__')


def doctor():
    from demo import FF, FP, FONT, check, run, ff
    import voice
    check(Path(sys.executable).resolve() == ROOT / 'runtime/python/python.exe',
          '请使用 video.cmd 或开始制作.cmd 启动。')
    print('正在校验随包文件…', flush=True)
    lines = (ROOT / 'MANIFEST.sha256').read_text('utf8').splitlines()
    for row in lines:
        expected, name = row.split('  ', 1)
        with (ROOT / name).open('rb') as src:
            check(hashlib.file_digest(src, 'sha256').hexdigest() == expected, '文件校验失败 ' + name)
    print(f'已核对 {len(lines)} 个文件。Python {sys.version.split()[0]} · Windows x64')
    for exe in (FF, FP):
        print(run([exe, '-version']).decode().splitlines()[0])
    for flag, needed in [('-filters', ('ass','zoompan','loudnorm','atempo')),
                         ('-encoders',('libx264','aac')), ('-devices',('gdigrab',))]:
        rows = run([FF, '-hide_banner', flag]).decode().splitlines()
        for item in needed:
            check(any(item in line.split() for line in rows), '缺少功能 ' + item)
    protocols = run([FF, '-hide_banner', '-protocols']).decode().split('Input:', 1)[1].split()
    check(set(protocols) <= {'Input:', 'Output:', 'file', 'pipe', 'fd'}, '意外的媒体协议')
    print('本地协议已核对，字幕字体为', FONT.name)
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        p = Path(tmp) / '中文自检.wav'
        voice.synth('中文配音测试。', p)
        with wave.open(str(p), 'rb') as audio:
            data = audio.readframes(audio.getnframes())
            check(audio.getnframes() > audio.getframerate()*.3 and any(data), '配音为空')
        ff('-i', p, '-f', 'null', '-')
    print('自检通过。CPU 中文配音、录屏组件、音视频工具已就绪。实际录屏请先试录目标窗口。')


def fresh():
    return ROOT / 'output' / datetime.now().strftime('%Y%m%d-%H%M%S-%f')


def make(project):
    out = fresh()
    invoke('demo', project, out)
    invoke('check', out)
    print('\n成片、SRT 字幕、章节和抽帧已保存到', out, sep='\n')


def quick(media, text):
    from quick import project_for
    spec = project_for(media, text)
    with tempfile.TemporaryDirectory(dir=ROOT) as folder:
        project = Path(folder) / 'project.json'
        project.write_text(json.dumps(spec, ensure_ascii=False), 'utf8')
        print('正在生成旁白和字幕，长录屏会保留完整画面。', flush=True)
        make(project)


def menu():
    version = (ROOT / 'VERSION').read_text('ascii').strip()
    print(f'软件讲解视频  {version}   |   本机制作\n')
    print('6  快速制作    拖入一张截图或一段录屏，输入一句讲稿即可出片。')
    print('7  动效示例    全页引导、指针、手绘标记和局部推近。\n')
    print('1  生成示例并检查    2  选择分镜 JSON 制作    3  录制指定窗口')
    print('4  环境自检          5  文本文件转配音        0  退出')
    option = input('\n输入序号并回车  ').strip()
    if option == '1':
        make(ROOT / 'assets/example.json')
    elif option == '2':
        make(Path(input('输入或拖入分镜文件  ').strip().strip('"')))
    elif option == '3':
        title = input('输入唯一且完整的窗口标题  ').strip()
        seconds = int(input('录制秒数（1 至 3600）  '))
        print('3 秒后开始，保持目标窗口可见。本次不采集声音。', flush=True)
        import time
        time.sleep(3)
        invoke('capture', title, fresh() / 'screen.mp4', '--seconds', seconds)
    elif option == '4':
        doctor()
    elif option == '5':
        invoke('voice', input('输入或拖入 UTF-8 文本文件  ').strip().strip('"'), fresh() / 'voice.wav')
    elif option == '7':
        make(ROOT / 'assets/motion.json')
    elif option == '6':
        media = input('拖入本机截图或录屏，再按回车  ')
        quick(media, input('输入一行中文讲稿，再按回车  '))
    elif option != '0':
        raise ValueError('请使用菜单中的数字。')


if __name__ == '__main__':
    args = sys.argv[1:]
    commands = {'capture':'capture', 'render':'demo', 'check':'check', 'voice':'voice'}
    try:
        if not args:
            menu()
        elif args == ['doctor']:
            doctor()
        elif args == ['example']:
            make(ROOT / 'assets/example.json')
        elif args == ['motion']:
            make(ROOT / 'assets/motion.json')
        elif args[0] == 'quick':
            if len(args) != 3:
                raise ValueError('用法 video.cmd quick 截图或录屏 UTF-8讲稿.txt')
            from quick import local_file
            quick(args[1], local_file(args[2], '讲稿').read_text('utf-8-sig'))
        elif args[0] in commands:
            invoke(commands[args[0]], *args[1:])
        else:
            raise ValueError('用法 video.cmd [doctor | example | motion | quick | render | check | capture | voice]')
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, subprocess.CalledProcessError) as exc:
        print('未完成。', exc, file=sys.stderr)
        sys.exit(1)
