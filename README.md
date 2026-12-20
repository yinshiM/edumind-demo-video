# 软件操作讲解视频 · 内网免安装版

把操作录屏或截图做成带普通话旁白、字幕、重点放大和章节的 MP4。Windows 10 / 11 x64，CPU 即可。无需管理员权限、独立 Python、FFmpeg、中文语音包或模型服务。

## 第一次使用

1. 从本仓库 **Releases → v1.0.0 → Assets** 下载 `edumind-demo-video-1.0.0-win-x64.zip` 和同名 `.sha256`。GitHub 自动生成的源码压缩包不含运行环境。
2. 可在下载目录的 PowerShell 核对文件。返回 True 再继续。

~~~powershell
$zip = 'edumind-demo-video-1.0.0-win-x64.zip'
(Get-FileHash $zip -Algorithm SHA256).Hash -eq (Get-Content "$zip.sha256").Split(' ')[0]
~~~

3. 完整解压到本机可写的短路径，中文和空格均可。保留内部目录结构。双击 **开始制作.cmd**，先选 4 自检，再选 1 体验样片。也可以直接双击 **run-example.cmd**。请为解压与小样预留至少 1 GB 空间，长片需要更多。
4. 打开 `output` 下的新目录，播放 `demo.mp4`。字幕已烧入画面，播放器无需再叠加同名 SRT。检查 `chapters.txt`、`check.json` 及 `review-*` 抽帧。

## 换自己的素材

将 assets 中两张图和 example.json 复制到自己的工作文件夹。修改 JSON 中的 text 或 source，保存为 UTF-8。选 2 拖入 JSON 即可制作。可直接删除第二个镜头。文件名相对 JSON 所在目录。选 3 仅录制一个指定窗口，选 5 可以把 UTF-8 讲稿单独转为 WAV。

菜单及脚本都使用随包运行时。短命令在本目录的 PowerShell 执行，输出路径须不存在。

~~~powershell
.\video.cmd doctor
.\video.cmd example
.\video.cmd capture "完整窗口标题" work/screen.mp4 --seconds 15
.\video.cmd voice work/讲稿.txt work/旁白.wav
.\video.cmd render work/project.json work/cut01
.\video.cmd check work/cut01
~~~

一个可配合上述 15 秒录屏使用的 `work/project.json` 示例

~~~json
{
  "scenes": [
    {
      "source": "screen.mp4", "start": 0, "end": 6,
      "text": "先找到右上角的预览，再打开页面核对结果。",
      "chapter": "核对预览", "label": "打开预览", "focus": [0.85, 0.12, 1.18], "cue": 1.5
    }
  ]
}
~~~

录制前先核对真实按钮位置。完整示例采用虚构学生的两张软件截图与实时合成的通用女声。中文旁白默认使用包内 MeloTTS，按镜头填 `audio` 可改用自己的授权音频。多音字、数字及缩写可用 `say` 写出预期读法。字幕按实际旁白时长和字数分配，不做逐字强制对齐。

## 使用边界

- 只打开可信的本机文件。随包媒体工具仅有本地文件、文件描述符和管道协议。制作流程不下载模型、不调用云端 API、不上传素材。避免映射网络盘或云同步目录。了解运行环境后再单独启用内网 Agent。
- GDI 单窗口录制不含声音。目标窗口保持可见、标题唯一。硬件加速、最小化窗口和独立弹窗可能出现黑屏或漏录，建议先录 3 秒。画面切换与配音读音仍需人工复核。
- 目标为 1080p、25 fps、H.264、AAC。发布版只编入常见媒体格式，优先使用 PNG、JPG、H.264 MP4、PCM WAV。遇到不支持的编码先在可信环境转码。
- 安全策略阻止 CMD 或可执行文件时，交由内网管理员核验哈希及源码。移动目录时请完整复制。工具不会修改系统 PATH、安装服务或写入账号配置。

详见 [分镜参数与可选 CosyVoice](references/usage.md)、[内网 Agent](references/agent.md)、[技能入口](SKILL.md)、[可复现构建](build/README.md) 和 [依赖与许可证](THIRD_PARTY.md)。
