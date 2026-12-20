"""Time-based vector annotations on the final 1920 x 1080 canvas. No assets required."""
import math
import random
import re
from array import array

KINDS = {'guide', 'spotlight', 'box', 'underline', 'circle', 'cross', 'arrow',
         'highlight', 'note', 'stamp', 'title', 'compare', 'paw', 'count'}
BLUE, INK, GOLD, WHITE, RED = 'CE5C13', '40270F', '4BDFFF', 'FFFFFF', '344FD5'


def require(condition, msg):
    if not condition:
        raise ValueError(msg)


def escaped(value):
    return str(value).translate(str.maketrans('\\{}\r\n', '＼｛｝  '))


def text_track(text, words):
    require(isinstance(words, list) and len(words) <= 30 and
            all(isinstance(w, str) and 0 < len(w) <= 30 for w in words), 'keywords 应为短词列表')
    if not words:
        return escaped(text)
    pattern = '|'.join(re.escape(escaped(w)) for w in sorted(words, key=len, reverse=True))
    return re.sub(pattern, lambda m: r'{\1c&H57E4FF&\b1}'+m[0]+r'{\1c&HFFFFFF&\b0}', escaped(text))


def zoom_filter(s, n, fps, z):
    if 'zoom_window' in s:
        start, stop = [round(float(t)*fps) for t in s['zoom_window']]
        require(0 <= start < stop <= n and stop-start >= 6, 'zoom_window 需要镜头内至少 6 帧')
    else:
        start, stop = 0, n
    ramp = max(1, min(20, (stop-start)//3))
    phase = f'clip(min(on-{start},{stop-1}-on)/{ramp},0,1)'
    return f'1+{z-1}*(0.5-0.5*cos(PI*{phase}))'


def paper(path, w, h, color, alpha='00'):
    r = min(14, w//3, h//3)
    shape = (f'm {r} 0 l {w-r} 0 b {w} 0 {w} 0 {w} {r} l {w} {h-r} '
             f'b {w} {h} {w} {h} {w-r} {h} l {r} {h} b 0 {h} 0 {h} 0 {h-r} '
             f'l 0 {r} b 0 0 0 0 {r} 0')
    return '{'+path+rf'\p1\1c&H{color}&\1a&H{alpha}&'+'}'+shape


def paint(data, scene, n, fps, stamp):
    """Return ASS events and local sound cues. Times and coordinates are shot-relative."""
    lines, sounds = [], []
    def emit(layer, a, b, text):
        if b > a:
            lines.append(f'Dialogue: {layer},{stamp(a,True)},{stamp(b,True)},FX,,0,0,0,,{text}\n')

    def pos(x, y):
        return rf'\an7\pos({round(x)},{round(y)})'

    def badge(a, b, x, y, label, tone=BLUE, size=32, angle=0, pop=False):
        require(isinstance(label,str) and 0 < len(label) <= 24, '提示文字需要 1 到 24 字')
        width, height = size*len(label)+44, round(size*1.62)
        x = max(width//2+18, min(1902-width//2, round(x)))
        y = max(height//2+18, min(1062-height//2, round(y)))
        tag = rf'\an5\pos({x},{y})\frz{angle}\fad(80,150)'
        if pop:
            tag += r'\fscx145\fscy145\t(0,175,\fscx100\fscy100)'
        else:
            tag = tag.replace(rf'\pos({x},{y})',rf'\move({x},{y+12},{x},{y},0,150)')
        emit(4,a,b,paper(tag,width,height,tone))
        emit(5,a,b,'{'+tag+rf'\fs{size}\b1\1c&H{INK if tone==GOLD else WHITE}&'+'}'+escaped(label))

    def stroke(a,b,points,pen=5,color=BLUE):
        # A succession of short filled strips reveals each stroke in drawing order.
        reveal = min(12,max(1,(b-a)//3))
        for i, ((x,y),(u,v)) in enumerate(zip(points,points[1:])):
            length = math.hypot(v-y,u-x)
            if length < .1:
                continue
            dx,dy = (v-y)/length*pen/2, (x-u)/length*pen/2
            xy = [(x+dx,y+dy),(u+dx,v+dy),(u-dx,v-dy),(x-dx,y-dy)]
            left,top = min(p[0] for p in xy),min(p[1] for p in xy)
            path = ' l '.join(f'{round(px-left)} {round(py-top)}' for px,py in xy)
            tag = pos(left,top)+rf'\p1\1c&H{color}&\3c&H{color}&\bord1\fad(0,120)'
            emit(3,a+int(i*reveal/(len(points)-1)),b,'{'+tag+'}m '+path)

    transition = scene.get('transition','cut')
    require(transition in ('cut','paper','fade'), '未知转场')
    k = min(7,n//3)
    if transition == 'paper':
        emit(10,0,k,paper(r'\an7\move(0,0,1940,0,0,270)',1920,1080,'F4F8FC'))
        emit(11,0,k,paper(r'\an7\move(-14,0,1926,0,0,270)',14,1080,GOLD))
    elif transition == 'fade':
        emit(10,0,k,paper(pos(0,0)+r'\fad(0,260)',1920,1080,'F4F8FC'))

    effects=scene.get('effects',[])
    require(isinstance(effects,list) and len(effects)<=60,'effects 应为最多 60 项的列表')
    last = None
    for e in effects:
        require(isinstance(e,dict) and e.get('type') in KINDS,'请检查 effects 中的动效名称')
        kind = e['type']
        a=round(float(e.get('at',0))*fps)
        span=round(float(e.get('duration',1.6))*fps)
        b=min(n,a+span)
        require(0<=a<n and span>=4 and b-a>=4,'动效起点超界或剩余时间不足 4 帧')
        point=e.get('point',scene.get('focus',[.5,.5])[:2])
        cx,cy=map(float,point)
        fw,fh=map(float,e.get('size',[.16,.065]))
        require(0<=cx<=1 and 0<=cy<=1 and 0<fw<=1 and 0<fh<=1,'动效坐标或尺寸超界')
        x,y=round(1920*cx),round(1080*cy)
        w,h=max(10,round(fw*1920)),max(8,round(fh*1080))
        l,t=x-w//2,y-h//2
        tone={'blue':BLUE,'gold':GOLD,'red':RED,'ink':INK}[e.get('color','blue')]
        label=e.get('text','')
        sound=e.get('sound')
        if sound:
            require(sound in ('click','chime','paper','coin'),'未知音效')
            sounds.append((a/fps,sound))
        if kind in ('guide','box','spotlight'):
            if kind=='spotlight':
                veil=pos(0,0)+rf'\iclip({l},{t},{l+w},{t+h})\fad(155,185)'
                emit(1,a,b,paper(veil,1920,1080,'231708','81'))
            tag=pos(l,t)+rf'\bord4\3c&H{tone}&\fad(100,120)'
            emit(2,a,b,paper(tag,w,h,tone,'F0'))
            if label:
                badge(a,b,x,t-45 if t>95 else t+h+45,label,tone)
            if kind=='guide':
                # The pointer arrives exactly at "at", along a curved path.
                ox,oy=last or (min(1880,x+122),min(1030,y+97))
                last=x,y
                start=max(0,a-11)
                for f in range(start,a+1):
                    u=.5-.5*math.cos(math.pi*(f-start)/max(1,a-start)) if a else 1
                    mouse=pos(ox+(x-ox)*u,oy+(y-oy)*u-95*u*(1-u))
                    mouse+=rf'\p1\bord2.5\3c&HFFFFFF&\1c&H{INK}&'
                    if f==a:
                        mouse+=r'\fscx78\fscy78\t(0,130,\fscx100\fscy100)\fad(0,120)'
                    emit(7,f,min(b,a+14) if f==a else f+1,'{'+mouse+'}m 0 0 l 1 35 10 26 18 40 25 36 17 22 31 21 0 0')
                emit(6,a,min(a+14,b),rf'{{\an5\pos({x},{y})\p1\1a&HFF&\3c&H{tone}&\bord5\fscx22\fscy22\t(0,505,\fscx140\fscy140\3a&HFF&)}}m 0 30 b 0 -10 60 -10 60 30 b 60 70 0 70 0 30')
        elif kind=='highlight':
            tag=pos(l,t)+r'\fscx1\t(0,340,\fscx100)\fad(70,160)'
            emit(2,a,b,paper(tag,w,h,GOLD if 'color' not in e else tone,'88'))
        elif kind=='underline':
            stroke(a,b,[(l+w*i/24,y-6*math.sin(math.pi*i/24)+math.sin(i*.6)) for i in range(25)],6,tone)
        elif kind=='circle':
            stroke(a,b,[(x+w*.51*math.cos(i*.157),y+h*.5*math.sin(i*.157)+3*math.cos(i*.38))
                        for i in range(44)],4,tone)
        elif kind=='cross':
            for j in (0,1):
                stroke(a+j*min(6,span//5),b,[(l+w*i/12,t+h*abs(j-i/12)) for i in range(13)],5,tone)
        elif kind=='arrow':
            dx,dy=map(float,e.get('from',[max(0,cx-.1),min(1,cy+.1)]))
            require(0<=dx<=1 and 0<=dy<=1,'箭头起点超界')
            ox,oy=dx*1920,dy*1080
            pts=[(ox+(x-ox)*i/16,oy+(y-oy)*i/16-30*math.sin(math.pi*i/16)) for i in range(17)]
            stroke(a,b,pts,5,tone)
            angle=math.atan2(pts[-2][1]-y,pts[-2][0]-x)
            for delta in (-.53,.53):
                stroke(a+min(10,span//3),b,[(x,y),(x+31*math.cos(angle+delta),y+31*math.sin(angle+delta))],6,tone)
        elif kind=='compare':
            rows=e.get('rows')
            require(isinstance(rows,list) and 2<=len(rows)<=4 and b-a>=len(rows)*6,'对比条需要 2 至 4 行及足够时长')
            for j,row in enumerate(rows):
                badge(a+j*min(10,(b-a)//(len(rows)+1)),b,x,y+round((j-(len(rows)-1)/2)*72),
                      row,GOLD if j==len(rows)-1 else INK)
        elif kind=='paw':
            for i in range(3):
                for dx,dy,r in [(0,0,13),(-16,-13,5),(-6,-21,6),(7,-20,6),(17,-11,5)]:
                    px,py=x+(i-1)*50+dx,y-12*i+dy+(-9 if i==1 else 0)
                    emit(3,a+i*4,b,rf'{{\an5\pos({px},{py})\1c&H{tone}&\p1\fad(85,180)}}m 0 {r} b 0 {-r//3} {r*2} {-r//3} {r*2} {r} b {r*2} {round(r*2.3)} 0 {round(r*2.3)} 0 {r}')
        elif kind=='count':
            require(isinstance(e.get('value'),int) and 1<=e['value']<=9999,'计数目标应为 1 到 9999')
            steps=min(15,(b-a)//2)
            for i in range(steps+1):
                number=round(e['value']*(1-(1-i/steps)**2))
                emit(5,a+i,b if i==steps else a+i+1,
                     rf'{{\an5\pos({x},{y})\fs64\b1\bord4\3c&HFFFFFF&\1c&H{tone}&}}{number}')
        else:
            badge(a,b,x,y,label,GOLD if kind=='note' else tone,46 if kind=='title' else 32,
                  -6 if kind=='stamp' else 0, kind=='stamp')
    return data+''.join(lines),sounds


def mix(pcm, cues, rate):
    if not cues:
        return pcm
    track=array('h',pcm)
    rng=random.Random(12)
    for at,kind in cues:
        base=round(at*rate)
        for i in range(min(len(track)-base,round(rate*.55))):
            t=i/rate
            if kind=='paper':
                v=rng.uniform(-1,1)*math.exp(-13*t)*math.sin(t*31)
            elif kind=='click':
                v=(math.sin(2*math.pi*(1040-3900*t)*t)+.24*rng.uniform(-1,1))*math.exp(-115*t)
            else:
                f=1250 if kind=='coin' else 660
                v=(math.sin(math.tau*f*t)+.55*math.sin(math.tau*f*1.5*t))*math.exp(-10*t)*(1-math.exp(-250*t))
            track[base+i]=max(-32768,min(32767,track[base+i]+round(1450*v)))
    return track.tobytes()
