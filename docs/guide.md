# 从截图到第一条教程

[回到首页](../README.md) · [分镜字段](../references/usage.md) · [Agent](../references/agent.md)

## 下载后先校验

从同一 [Release](https://github.com/yinshiM/edumind-demo-video/releases/tag/v1.1.0) 下载 ZIP 与结尾为 .sha256 的文件，在下载目录打开 PowerShell。结果为 True 再解压，保留顶层目录及子目录结构。

~~~powershell
$zip = 'edumind-demo-video-1.1.0-win-x64.zip'
(Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash -eq (Get-Content -LiteralPath "$zip.sha256").Split(' ')[0]
~~~

如要拷贝到其他电脑，复制这两个文件，在目标机上再次核对。后续操作均在完整解压后的 edumind-demo-video 目录进行。

想先体验动态标注，请选 7 或跟随 [动效教程](motion.md) 制作。

## 三种做法

### 一张截图和一行文字

双击 **开始制作.cmd**，输入 **6** 回车。将 assets 里的 ask.png 拖入窗口，回车后输入“在对话下方，勾选本学期的重点。”再次回车，等屏幕提示输出目录。换成自己的截图时，先核对画面上确有对应入口。

长讲稿可直接读取 UTF-8 文本。这里新建一个测试文件，已有同名目录时换个名字。

~~~powershell
New-Item -ItemType Directory -Path .\first-demo -ErrorAction Stop
'在对话下方，勾选本学期的重点。' | Set-Content -Encoding UTF8 .\first-demo\讲稿.txt
.\video.cmd quick .\assets\ask.png .\first-demo\讲稿.txt
~~~

快速制作保留完整视频画面。旁白先结束时，余下的画面静音。如果画面先结束，最后一帧会保持到旁白结束。单镜头讲稿最多 2000 字。多段长片请使用分镜。

### 一段窗口录制

1. 打开要讲解的程序。隐藏无关信息，保持目标窗口可见，确认其完整标题唯一。
2. 选 3，输入窗口标题和录制秒数。倒计时 3 秒后开始。录制时只做与教程相关的操作。
3. 先查看 output 下的 screen.mp4，确认没有黑屏、漏掉的弹窗或无关内容。选 6 将录屏配上讲稿。若已准备好录屏，直接从这一步开始。

### 两个镜头、一段放大和两个章节

复制 assets 目录里的 example.json 和两张图到一个独立文件夹。按下列示例修改副本，保存为 UTF-8，选 2 拖入 JSON。

~~~json
{
  "scenes": [
    {
      "source": "ask.png", "chapter": "选择重点", "label": "勾选本学期重点",
      "text": "看对话框的下方，勾选本学期的重点。",
      "focus": [0.217, 0.704, 1.16], "cue": 1.4, "subtitle": "top"
    },
    {
      "source": "form.png", "chapter": "复核原表", "label": "核对学期目标",
      "text": "再看右边的原表，先核对学期目标。", "subtitle": "left"
    }
  ]
}
~~~

focus 前两项是横纵相对坐标，按补齐到 16:9 的画面计算。第三项是倍率。cue 让蓝圈在本镜头开始后指定秒数出现。先做短片，再按抽帧核对落点。替换成视频时可以用 start、end、speed 选段和加速。用 audio 指向自己的授权旁白，或用 say 改读音并保留 text 的字幕。

## 安装为 Skill

手工制作无需安装 Skill。支持调用本机脚本的客户端可以使用完整离线包。

1. 在客户端指定的本地技能目录中放置整个 edumind-demo-video 文件夹。确保下一层直接看到 SKILL.md、video.cmd、runtime 和 scripts。若已有同名目录，先保存自己的项目，避免覆盖。
2. 重启或刷新技能列表。若客户端只支持文本提示，可将 [SKILL.md](../SKILL.md) 和 [制作参数](../references/usage.md) 作为参考，让它只返回 JSON，自己选 2 制作。
3. 可以给助手下面的要求。

> 用 $edumind-demo-video 根据我提供的脱敏操作说明设计两个镜头。先展示分镜让我核对，不上传文件、不访问外部模型、不发送成片。我确认后只用本地 video.cmd 制作，再检查字幕和抽帧。

不要将密钥放进技能目录。接入可选模型的边界见 [Agent 说明](../references/agent.md)。

## 常见问题

| 现象 | 处理方式 |
|---|---|
| 提示 Missing runtime | 确认下载的是 win-x64.zip，完整解压后再运行。 |
| 自检显示文件校验失败 | 自检也包含文档和样例。把自己的修改另存到工作目录，重新解压干净副本。 |
| 拖入路径失败 | 在提示出现后再拖入。也可复制文件路径直接粘贴。尽量使用较短的本机路径，避免映射盘和同步目录。 |
| 读音有误或字幕太快 | 在 say 中把缩写写出读法，拆分长镜头。字幕按文本长度分配，不能保证每个字精确对齐。 |
| 录到黑屏或缺少菜单 | 不要最小化窗口。遇到 GPU 渲染或独立弹窗，用已有的合规录屏工具生成视频再导入。 |
| 输出目录已存在 | 改用新目录。命令行 render 不会覆盖旧成片。 |
| 系统策略阻止运行 | 交给管理员校验来源和散列。无需修改系统安全策略。 |
| 视频无法解码 | 优先改用 H.264 MP4 和 PCM WAV。精简版只编入常见格式。 |

如果仍需帮助，请按 [问题反馈说明](../CONTRIBUTING.md) 提供最小的虚构示例。
