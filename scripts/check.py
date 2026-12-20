"""Verify a final cut, sample frames, and print any review warnings."""
import argparse, json, re
from pathlib import Path
from demo import check, ff, probe


def sec(t):
    h,m,s,ms=map(int,re.split("[:,]",t))
    return ((h*60+m)*60+s)+ms/1000


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("folder", type=Path)
    args=ap.parse_args()
    root=args.folder.resolve()
    file=root/"demo.mp4"
    p=probe(file)
    v=next(s for s in p["streams"] if s["codec_type"]=="video")
    a=next(s for s in p["streams"] if s["codec_type"]=="audio")
    check((v["codec_name"],v["pix_fmt"],v["width"],v["height"],a["codec_name"])==
          ("h264","yuv420p",1920,1080,"aac"),"编码和目标格式不一致")
    duration=float(v["duration"])
    check(abs(duration-float(a["duration"]))<=.10,"音视频长度不一致")
    subs=(root/"demo.srt").read_text("utf-8-sig").strip().split("\n\n")
    decoded=ff("-i",root/"demo.srt","-map","0:s:0","-c:s","subrip","-f","srt","pipe:1")
    rows=decoded.decode("utf-8-sig").replace("\r\n","\n").strip().split("\n\n")
    check(len(rows)==len(subs) and all(x.split("\n",2)[1] == y.split("\n",2)[1]
          for x,y in zip(rows,subs)),"SRT 解码数量或时间码不符")
    last=0
    warnings=[]
    for i,sub in enumerate(subs,1):
        num,times,text=sub.split("\n",2)
        left,right=map(sec,times.split(" --> "))
        check(int(num)==i and last<=left<right<=duration+.01 and text.strip(), f"字幕时间错误 {i}")
        if len(text)/(right-left)>8:
            warnings.append(i)
        last=right
    last=0
    check(p["chapters"],"缺少章节")
    for ch in p["chapters"]:
        start,end=float(ch["start_time"]),float(ch["end_time"])
        check(abs(start-last)<.05 and start<end<=duration+.05,"章节时间错误")
        last=end
    check(abs(last-duration)<.05,"章节未覆盖全片")
    ff("-i",file,"-map","0:v:0","-map","0:a:0","-f","null","-")
    import tempfile
    stills=Path(tempfile.mkdtemp(prefix="review-",dir=root))
    for i,ch in enumerate(p["chapters"],1):
        start,end=float(ch["start_time"]),float(ch["end_time"])
        ff("-ss",(start+end)/2,"-i",file,"-frames:v",1,"-vf","scale=1280:720",stills/f"{i:02}.jpg")
        check((stills/f"{i:02}.jpg").is_file(),"抽帧失败")
    print(json.dumps(dict(seconds=duration,chapters=len(p["chapters"]),captions=len(subs),
                          fast_captions=warnings,review=str(stills)),ensure_ascii=False))


if __name__=="__main__":
    main()
