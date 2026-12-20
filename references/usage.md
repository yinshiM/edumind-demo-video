# 制作参数

## 先跑样例

安装为技能时，将压缩包里的 edumind-demo-video 整个目录放进支持脚本的技能目录，例如用户目录下的 .codex/skills。重新打开会话后可输入“用 $edumind-demo-video 帮我给这段录屏加中文讲解”。直接在本地运行脚本也可以。EduMind 客户端仅支持纯文字技能的导入入口不能执行本包的 Python 脚本。

基础流程全部使用包内 Python、FFmpeg、ffprobe、中文字体和语音模型。先运行自检，再生成示例。

~~~powershell
.\video.cmd doctor
.\video.cmd example
~~~

每次选择一个新输出目录。成片是 demo.mp4，画面已带字幕。demo.srt 可用于检索和后续编辑，播放时不必重复加载。chapters.txt 和 MP4 都保留章节。check.json 记录合成参数和解码结果。check.py 还会按章节抽取预览图，列出语速可能过快的字幕序号。

## 换成自己的软件

已有 MP4、WebM、MOV 等素材时从分镜开始。要录 Windows 窗口，先在本地打开目标软件，保持窗口可见，确认标题完整且唯一。下例录制 45 秒，启动后在目标窗口完成操作。会显示鼠标，不采集系统声与麦克风。其他系统请使用系统录屏。

```powershell
.\video.cmd capture "目标窗口完整标题" work/screen.mp4 --seconds 45
```

GDI 可能录不到硬件加速画面、独立弹窗和文件选择器。先录几秒核对有没有黑屏。需要多个窗口时用系统录屏，先收起无关通知。不要把未录到的动作标为实录。要展示模型回复，用应用内正常配置进行真实操作。无需将 API 密钥写入脚本。

在 work 目录保存 project.json，素材路径相对这个 JSON 文件。下例要求有 screen.mp4 和两段对应的旁白。已有整段连贯配音时，先按讲稿停顿切成逐镜录音，或用单镜头项目。

```json
{
  "font": "Noto Sans CJK SC",
  "scenes": [
    {
      "source": "screen.mp4", "start": 1, "end": 6,
      "chapter": "找到入口", "label": "打开学生档案",
      "text": "先看整个工作台，从右边打开学生档案。",
      "audio": "intro.wav"
    },
    {
      "source": "screen.mp4", "start": 9, "end": 17, "speed": 1.4,
      "chapter": "核对学期", "label": "核对姓名和学期",
      "text": "重名时，再看班级和学期，确认后选用。",
      "audio": "choose.m4a", "focus": [0.73, 0.42, 1.22],
      "cue": 2.1, "subtitle": "left"
    }
  ]
}
```

```powershell
.\video.cmd render work/project.json work/cut-01
.\video.cmd check work/cut-01
```

| 字段 | 约定 |
|---|---|
| source | 本地视频或 PNG、JPG、WebP、BMP 截图。原视频声音默认静音。 |
| text、say | text 是字幕和默认旁白。say 可选，仅用于合成时的读音替换。 |
| audio | 本镜头的 WAV、M4A、MP3 等本地旁白。省略时使用随包 MeloTTS 中文模型。 |
| start、end、speed | 源视频内的起止秒数及画面倍速。默认为整段、原速。剪掉等待可将同一文件分成两段。 |
| chapter、label | chapter 开始新章节，label 是左上角短提示，建议 12 个字以内。 |
| focus、cue | [横坐标, 纵坐标, 放大倍数]。坐标以补齐到 16 比 9 后的全画面为准，左上为 0,0，右下为 1,1。cue 在本镜头开始后的指定秒数亮圈，跟随焦点。只亮圈时倍率填 1。 |
| subtitle | bottom 为底部，top 避开下方菜单，left 避开右栏原表。 |
| font、hold、voice_speed | font 是全片字体名，默认随包字体，自定义字体须已安装。hold 指本镜头最短秒数。voice_speed 控制旁白速度，默认 1，略快可用 1.06。 |

按录屏时长、配音时长和 hold 中最长的一项安排镜头。声音较长时保留最后一帧，画面较长时结尾静音。字幕按每段实际配音时长与字数插值，长句有停顿时切短镜头更准。当前规格为 1920×1080、25 fps、H.264、AAC。长片多留临时磁盘空间。

## 选配 CosyVoice

只在需要特定授权音色、已经准备好可信的本机环境时使用。此功能依赖语音模型。包中不含用户录音、CosyVoice 权重、CUDA 或云端账户。参考录音应单人、清晰、已获授权，另存精确的 UTF-8 逐字稿。

scripts/cosy.py 适配原制作工程的 CosyVoice-300M、Python 3.11 和 NVIDIA CUDA。参考依赖版本见 [cosy-lock.txt](cosy-lock.txt)。runtime 目录下应有 CosyVoice-main、Matcha-TTS-*、models/CosyVoice-300M 和已装好依赖的 cosy 虚拟环境。模型目录需要 cosyvoice.yaml、campplus.onnx、speech_tokenizer_v1.onnx、llm.pt、flow.pt、hift.pt。只使用可信的模型配置及源码。

```powershell
$rt = '.\local\cosy-runtime'
& "$rt\cosy\Scripts\python.exe" -B scripts/cosy.py work/project.json work/voice --runtime $rt --reference work/reference.wav --transcript work/reference.txt
.\video.cmd render work/voice/project.json work/voice-cut
```

已有 audio 的段落保持原录音。希望合成的段落删掉 audio 字段。生成的项目文件会引用本机素材的绝对路径，移动到其他电脑前要一并复制素材并调整路径。不要将私人参考音频放入技能包。
