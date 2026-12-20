"""Build a narrated screen tutorial. Python 3.12+ and FFmpeg with libass/libx264."""
import argparse, json, math, os, re, shutil, subprocess, tempfile
from pathlib import Path
import motion

FPS, HZ = 25, 48000
HERE = Path(__file__).resolve().parent
BUNDLE = HERE.parent / "runtime"
FONT = BUNDLE / "fonts" / "NotoSansCJKsc-Regular.otf"


def binary(tool):
    path = BUNDLE / "media" / (tool + ".exe")
    return str(path)


FF, FP = binary("ffmpeg"), binary("ffprobe")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def run(args, cwd=None):
    return subprocess.run(list(map(str, args)), cwd=cwd, check=True,
                          stdin=subprocess.DEVNULL, stdout=subprocess.PIPE).stdout


def ff(*args, cwd=None):
    return run([FF, "-nostdin", "-loglevel", "error", "-xerror", "-y", *args], cwd)


def probe(path):
    return json.loads(run([FP, "-v", "error", "-show_streams", "-show_format",
                           "-show_chapters", "-of", "json", path]))


def stamp(frame, ass=False):
    secs, f = divmod(frame, FPS)
    mm, ss = divmod(secs, 60)
    hh, mm = divmod(mm, 60)
    if ass:
        return f"{hh}:{mm:02}:{ss:02}.{f * 4:02}"
    return f"{hh:02}:{mm:02}:{ss:02},{f * 40:03}"


def safe(t):
    return str(t).replace("\\", "＼").replace("{", "｛").replace("}", "｝").replace("\n", " ").replace("\r"," ")


def synth(text, wav):
    from voice import synth as offline_synth
    offline_synth(text, wav)


def captions(text):
    result = []
    for part in re.findall(r"[^，。！？；、\n]+[，。！？；、]?", text):
        part = part.strip()
        while len(part) > 24:
            result.append(part[:22])
            part = part[22:]
        if result and len(result[-1]) + len(part) <= 23 and result[-1][-1] not in "。！？":
            result[-1] += part
        elif part:
            result.append(part)
    check(result, "讲稿为空")
    return result


def overlay(font, label, cues, click, frames, position, keywords=None):
    data = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Text,{font},44,&H00FFFFFF,&H00FFFFFF,&H2319100C,&H2319100C,0,0,0,0,100,100,0,0,3,12,0,2,34,34,65,1
Style: Step,{font},34,&H00FFFFFF,&H00FFFFFF,&H167B4218,&H167B4218,-1,0,0,0,100,100,0,0,3,10,0,7,36,36,36,1
Style: Mark,{font},30,&HFF000000,&H00000000,&H00F38B28,&H00000000,0,0,0,0,100,100,0,0,1,5,0,5,0,0,0,1
Style: FX,{font},34,&H00FFFFFF,&H00FFFFFF,&H002B1708,&H002B1708,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    def event(a, b, style, text):
        nonlocal data
        data += f"Dialogue: 8,{stamp(a,True)},{stamp(b,True)},{style},,0,0,0,,{text}\n"
    if label:
        event(0, min(frames, 78), "Step", r"{\fad(150,240)}" + safe(label))
    place = {"top":r"{\an8\pos(960,136)}", "left":r"{\an2\pos(552,897)}",
             "bottom":""}[position]
    for a, b, t in cues:
        event(a, b, "Text", place + motion.text_track(t,keywords or []))
    if click is not None:
        x, y, when = click
        start = round(when * FPS)
        check(0 <= start < frames and 0 <= x <= 1 and 0 <= y <= 1, "引导圈坐标或时间越界")
        event(start, min(frames, start+22), "Mark",
              r"{\an5\pos(%d,%d)\fad(90,320)\fscx55\fscy55\t(0,780,\fscx135\fscy135)\p1}" %
              (round(x*1920), round(y*1080)) +
              "m 0 35 b 0 16 16 0 35 0 54 0 70 16 70 35 70 54 54 70 35 70 16 70 0 54 0 35")
    return data


def source(base, value):
    check(isinstance(value, str) and not value.replace("/", "\\").startswith("\\\\"),
          "请使用本地素材，不能使用网络路径")
    p = (base / value).resolve()
    check(not str(p).startswith("\\\\"), "请使用本地素材")
    check(p.is_file(), f"缺少素材 {p}")
    return p


def render(project, out):
    spec = json.loads(project.read_text("utf-8-sig"))
    check(isinstance(spec, dict), "分镜文件应是带 scenes 的 JSON 对象。")
    base = project.parent
    scenes = spec["scenes"]
    check(isinstance(scenes, list) and scenes, "没有镜头")
    font = spec.get("font", "Noto Sans CJK SC")
    check(not re.search(r"[,\r\n]", font), "请指定单个字体名称")
    check(shutil.which(FF) and shutil.which(FP), "需要 FFmpeg 和 ffprobe，详见 references/usage.md")
    check(not out.exists(), "输出目录已存在，请指定新的目录，避免覆盖成片。")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        root = Path(tmp)
        (root / "fonts").mkdir()
        shutil.copyfile(FONT, root / "fonts" / FONT.name)
        deliver = root / "result"
        deliver.mkdir()
        chapters, srt, timeline = [], [], []
        frame = 0
        with (root/"audio.pcm").open("wb") as audio:
            for i, s in enumerate(scenes):
                name = f"s{i:04d}"
                check(isinstance(s, dict) and isinstance(s.get("text"), str) and s["text"].strip(),
                      f"第 {i+1} 个镜头缺少有效讲稿 text。")
                title = s.get("chapter", "").strip()
                if title or i==0:
                    chapters.append((frame, title or "开始"))
                text = s["text"].strip()
                media = source(base, s["source"])
                still = media.suffix.lower() in {".png",".jpeg",".jpg",".webp",".bmp"}
                info = probe(media)
                check(any(st["codec_type"]=="video" for st in info["streams"]), f"没有画面 {media.name}")
                begin = float(s.get("start", 0))
                speed = float(s.get("speed", 1))
                check(0 <= begin and 0.25 <= speed <= 10, "请检查起点和倍速")
                duration = 0
                if not still:
                    length = float(info["format"]["duration"])
                    end = float(s.get("end",length))
                    check(begin < end <= length+0.04, f"第 {i+1} 段时间越界，总时长 {length:.2f}s")
                    duration = (end-begin) / speed
                if s.get("audio"):
                    voice = source(base, s["audio"])
                else:
                    voice = root/(name+".wav")
                    synth(s.get("say") or text, voice)
                rate = float(s.get("voice_speed",1))
                check(0.7 <= rate <= 1.5, "请检查语速")
                raw = ff("-i", voice, "-map", "0:a:0", "-af", f"atempo={rate},loudnorm=I=-16:TP=-2:LRA=9",
                         "-ar", HZ, "-ac", 1, "-f", "s16le", "pipe:1")
                spoken = len(raw)/(HZ*2)
                check(spoken > 0.2 and any(raw), "配音过短或无声")
                n = math.ceil(max(spoken+.48, duration, float(s.get("hold",0)))*FPS)
                sound = b"\0"*int(.12*HZ*2) + raw
                sound = sound.ljust(n*(HZ//FPS)*2,b"\0")
                subs = captions(text)
                weights = [max(3,len(t)) for t in subs]
                ticks = [3+round(spoken*FPS*sum(weights[:j])/sum(weights)) for j in range(len(subs)+1)]
                ticks[-1] = min(n-1,ticks[-1]+6)
                cues = list(zip(ticks,ticks[1:],subs))
                for a,b,t in cues:
                    check(b>a, "字幕过长，请拆成多个镜头")
                    srt.append(f"{len(srt)+1}\n{stamp(frame+a)} --> {stamp(frame+b)}\n{t}\n\n")
                x,y,z = map(float, s.get("focus",[.5,.5,1]))
                check(0<=x<=1 and 0<=y<=1 and 1<=z<=2.5,"焦点或放大倍率越界")
                click = None if "cue" not in s else (x,y,float(s["cue"]))
                step = s.get("label","")
                ass = overlay(font, f"{i+1:02}   {step}" if step else "", cues,click,n,s.get("subtitle","bottom"),s.get("keywords"))
                ass, sounds = motion.paint(ass,s,n,FPS,stamp)
                audio.write(motion.mix(sound,sounds,HZ))
                (root/"guide.ass").write_text(ass,encoding="utf-8")
                # Keep the same point under the guide ring during the zoom.
                zoom = motion.zoom_filter(s,n,FPS,z)
                filters = [] if still else [f"setpts=(PTS-STARTPTS)/{speed}",f"fps={FPS}"]
                filters += ["scale=1920:1080:force_original_aspect_ratio=decrease",
                            "pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x141517","setsar=1"]
                if not still:
                    filters.append(f"tpad=stop_mode=clone:stop_duration={n/FPS+1}")
                if z>1 or still:
                    filters.append(f"zoompan=z='{zoom}':x='(iw-iw/zoom)*{x}':y='(ih-ih/zoom)*{y}':d={n if still else 1}:s=1920x1080:fps={FPS}")
                filters.extend(["setsar=1","ass=guide.ass:fontsdir=fonts","format=yuv420p"])
                inputs = ["-i",media] if still else ["-ss",begin,"-t",end-begin,"-i",media]
                ff(*inputs,"-vf",",".join(filters),"-frames:v",n,"-an","-c:v","libx264","-preset","veryfast",
                   "-threads","4","-crf","17","-pix_fmt","yuv420p","-video_track_timescale","25000",name+".mp4",cwd=root)
                timeline.append(f"file '{name}.mp4'\n")
                print(stamp(frame),step,flush=True)
                frame += n
        (root/"cuts.txt").write_text("".join(timeline),"ascii")
        meta = ";FFMETADATA1\n"
        for (a,t), b in zip(chapters,[c[0] for c in chapters[1:]]+[frame]):
            title = re.sub(r"([\\;#=])",r"\\\1",safe(t))
            meta += f"[CHAPTER]\nTIMEBASE=1/{FPS}\nSTART={a}\nEND={b}\ntitle={title}\n"
        (root/"chapters.ini").write_text(meta,"utf8")
        (deliver/"demo.srt").write_text("".join(srt),"utf-8-sig")
        (deliver/"chapters.txt").write_text("\n".join(stamp(k)[:8]+"  "+t for k,t in chapters),"utf-8-sig")
        movie = deliver/"demo.mp4"
        ff("-f","concat","-safe","1","-i","cuts.txt","-f","s16le","-ar",HZ,"-ac","1","-i","audio.pcm",
           "-f","ffmetadata","-i","chapters.ini","-map","0:v:0","-map","1:a:0","-map_chapters","2",
           "-c:v","copy","-c:a","aac","-b:a","160k","-movflags","+faststart",movie,cwd=root)
        info=probe(movie)
        video=next(s for s in info["streams"] if s["codec_type"]=="video")
        track=next(s for s in info["streams"] if s["codec_type"]=="audio")
        check(abs(float(video["duration"])-float(track["duration"]))<0.1 and int(video["nb_frames"])==frame,
              "画面与声音时长不符，请检查源录屏帧率或片段范围")
        check(len(info["chapters"])==len(chapters),"章节校验失败")
        ff("-i",movie,"-map","0:v:0","-map","0:a:0","-f","null","-")
        result=dict(seconds=frame/FPS,frames=frame,subtitles=len(srt),chapters=len(chapters),
                    video=video["codec_name"],audio=track["codec_name"],decode="ok")
        (deliver/"check.json").write_text(json.dumps(result,indent=2),"utf8")
        deliver.rename(out)
        print(out/"demo.mp4", result)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("project",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    render(args.project.resolve(),args.output.resolve())
