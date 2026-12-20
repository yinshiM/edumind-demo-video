"""Record one explicitly named Windows window, without audio."""
import argparse
import subprocess
from pathlib import Path
from demo import FF, FPS, check, probe, os


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("title",help="窗口完整标题。请只打开一个同名窗口")
    ap.add_argument("output", type=Path)
    ap.add_argument("--seconds", type=int, required=True)
    args=ap.parse_args()
    check(os.name=="nt","此录屏助手使用 Windows GDI。其他系统可直接提供录屏。")
    check(args.title.strip() and 1 <= args.seconds <= 3600, "请核对窗口标题及录制秒数")
    check(args.output.suffix.lower()==".mp4" and not args.output.exists(),"需要新的 .mp4 文件路径")
    args.output.parent.mkdir(exist_ok=True,parents=True)
    subprocess.run([FF,"-n","-hide_banner","-v","error","-f","gdigrab","-framerate",str(FPS),
                    "-draw_mouse","1","-i","title="+args.title,"-t",str(args.seconds),"-an",
                    "-vf","pad=ceil(iw/2)*2:ceil(ih/2)*2","-c:v","libx264","-crf","15",
                    "-threads","4","-preset","veryfast","-pix_fmt","yuv420p","-movflags","+faststart",
                    str(args.output.resolve())],check=True)
    data=probe(args.output)
    print(args.output, data["format"]["duration"],"s")


if __name__=="__main__":
    main()
