# EduMind Demo Video · 离线软件讲解

把一张截图或一段录屏做成 **有普通话旁白和中文字幕的 1080p 教程**。在 Windows x64 上用 CPU 本地合成，解压即可使用，无需显卡、账号或 API。

**[▶ 播放或下载 12 秒有声样片](https://github.com/yinshiM/edumind-demo-video/releases/download/v1.1.0/edumind-demo-video-1.1.0-demo.mp4)**　·　[下载 Windows x64 免安装包](https://github.com/yinshiM/edumind-demo-video/releases/download/v1.1.0/edumind-demo-video-1.1.0-win-x64.zip)　·　[SHA-256](https://github.com/yinshiM/edumind-demo-video/releases/download/v1.1.0/edumind-demo-video-1.1.0-win-x64.zip.sha256)　·　[English](README.en.md)

[![动效实录，从全页选中重点，指针移向提交，再放大原表并回到全页](docs/preview.gif)](https://github.com/yinshiM/edumind-demo-video/releases/download/v1.1.0/edumind-demo-video-1.1.0-demo.mp4)

*这是用本版工具和两张虚构案例截图生成的成片预览。动图静音，点击画面打开有声 MP4（1.85 MiB）。菜单选 7 可在本机复现。*

## 先做出第一条视频

1. 下载上面的 ZIP（约 253 MiB），**完整解压**到本机可写目录。GitHub 的 Source code 压缩包只用于开发。
2. 双击 **开始制作.cmd**。选 **1** 试跑样例，或选 **6**，把截图或短视频拖入窗口，按回车，再输入一句中文讲稿。无需手写 JSON。
3. 在 **output → 时间目录** 打开 `demo.mp4`。旁边有可编辑的 `demo.srt`、章节清单、检查结果和抽帧。MP4 已带字幕，播放器可关闭外置字幕以免重叠。

只想试效果时，可直接双击 **run-example.cmd**。需要核对包是否完整时，菜单选 **4**。

## 选择制作方式

| 想做什么 | 从这里开始 |
|---|---|
| 一张截图配一句讲解 | 选 6 或 [用讲稿文件制作](docs/guide.md) |
| 录自己的软件操作 | 选 3 录制指定窗口，先试录 3 秒，再选 6 |
| 试试指针、手绘圈线和转场 | 选 7 生成 [动效示例](assets/motion.json)，再看 [动效用法](docs/motion.md) |
| 剪掉等待，指向按钮，切换章节 | 复制 [分镜示例](assets/example.json)，按 [字段说明](references/usage.md) 调整后选 2 |
| 只要中文配音 | 选 5，拖入 UTF-8 文本文件生成 WAV |
| 让助手规划镜头 | [安装 Skill](docs/guide.md) · [Agent 约定](references/agent.md) · [SKILL.md](SKILL.md) |

在解压目录打开 PowerShell，也可以直接运行

~~~powershell
.\video.cmd doctor
.\video.cmd example
.\video.cmd motion
.\video.cmd render assets/example.json work/cut01
.\video.cmd check work/cut01
~~~

每次渲染用新的输出路径。更多步骤见 [从截图到分镜、校验与常见问题](docs/guide.md)。

## 兼容与隐私

- Windows 10 / 11 x64。小样建议预留至少 1 GB 空闲空间。优先用 PNG、JPG、H.264 MP4、PCM WAV。输出 1920×1080、25 fps、H.264 / AAC。
- 包含 Python、FFmpeg、ffprobe、Noto 中文字体及 MeloTTS 通用女声。配音和合成只读本机素材，基础流程不请求模型服务。字幕按旁白时长估算，请复核读音与时间点。
- 原视频声音不会混入，录屏不采集麦克风或系统声。GDI 可能录不到硬件加速内容和独立弹窗。请用虚构数据试录，避开通知、账号和私人资料。
- 可选模型仅通过自己选择的 Agent 辅助生成分镜。选择 Agent 后，其请求和日志由该系统管理。CUDA 与 CosyVoice 是另行准备的可选项。

[问题反馈](https://github.com/yinshiM/edumind-demo-video/issues/new/choose) · [隐私与安全](SECURITY.md) · [贡献与测试](CONTRIBUTING.md) · [复现构建](build/README.md) · [版本记录](https://github.com/yinshiM/edumind-demo-video/releases)

## 参考与致谢

- [Remotion](https://github.com/remotion-dev/remotion) 是早期教程实际使用的渲染工具。旧工程按帧控制镜头、指针和字幕。本版参考 [Remotion Agent Skills](https://github.com/remotion-dev/skills) 的时序、转场和手绘标注方法，以 Python 生成 ASS 矢量图形和 FFmpeg 滤镜，不需要 Node.js 或 Remotion。
- [HeyGen Skills](https://github.com/heygen-com/skills) 为早期视频的镜头规划提供了参考，包括先交代操作场景、再展示步骤和结果。本工具不连接 HeyGen 服务，也未打包其代码。
- [MeloTTS](https://github.com/myshell-ai/MeloTTS)、[sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) 和 [FFmpeg](https://ffmpeg.org/) 分别提供普通话模型、本地推理与音视频处理。工具沿用作者原有教学视频 Skill 的剪辑、字幕和检查脚本，新增的动效由本项目实现。

自有代码采用 [MIT](LICENSE)。截图、演示材料及第三方组件分别遵循 [素材与依赖说明](THIRD_PARTY.md)。完整 ZIP 内附媒体工具对应源码与许可证。
