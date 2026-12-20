"""Build one narrated scene without writing the input path into the delivery."""
from pathlib import Path
import re


def local_file(value, kind):
    raw = str(value).strip().strip('"')
    if not raw or raw.replace('\\', '/').startswith('//') or '://' in raw:
        raise ValueError(f'请提供本机的{kind}文件。')
    path = Path(raw).expanduser().resolve()
    if str(path).startswith('\\\\') or not path.is_file():
        raise ValueError(f'找不到本机{kind}文件，请核对文件名。')
    return path


def project_for(media, text):
    path = local_file(media, '画面')
    if path.suffix.lower() not in {'.png', '.jpg', '.jpeg', '.bmp', '.webp',
                                  '.mp4', '.mov', '.mkv', '.avi', '.webm'}:
        raise ValueError('快速制作需要截图或视频文件，建议使用 PNG 或 H.264 MP4。')
    text = text.strip()
    if not re.search(r'\w', text) or '\0' in text or len(text) > 2000:
        raise ValueError('请输入 1 到 2000 字的讲稿，长片请按镜头拆分。')
    return {'scenes': [{'source': str(path), 'text': text, 'chapter': '操作讲解'}]}
