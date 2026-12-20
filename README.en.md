# EduMind Demo Video

Turn a screenshot or screen recording into a 1080p tutorial with offline Mandarin narration, captions, zoom and click guides.

**[▶ Watch or download the 12-second demo with sound](https://github.com/yinshiM/edumind-demo-video/releases/download/v1.1.0/edumind-demo-video-1.1.0-demo.mp4)** · [Windows x64 ZIP](https://github.com/yinshiM/edumind-demo-video/releases/download/v1.1.0/edumind-demo-video-1.1.0-win-x64.zip) · [SHA-256](https://github.com/yinshiM/edumind-demo-video/releases/download/v1.1.0/edumind-demo-video-1.1.0-win-x64.zip.sha256) · [简体中文](README.md)

[![The cursor moves between controls before zooming in on a form and returning to the full page](docs/preview.gif)](https://github.com/yinshiM/edumind-demo-video/releases/download/v1.1.0/edumind-demo-video-1.1.0-demo.mp4)

*The silent preview comes from this version’s narrated MP4 using fictional classroom data. Select option 7 to reproduce it. The menu and speech are in Chinese.*

## First run

1. Download the Windows x64 ZIP above and verify its SHA-256. Extract the entire archive to a short, writable local path. GitHub's source archives omit the runtime.
2. Double-click **run-example.cmd**. Open the latest folder in **output** and play **demo.mp4**. Captions are burned in. The SRT is also included for editing.
3. For your own clip, run **开始制作.cmd** and press **6**. Drag in a screenshot or recording, press Enter and type a line of Chinese narration. Or use PowerShell with a UTF-8 text file.

~~~powershell
.\video.cmd doctor
.\video.cmd example
.\video.cmd motion
.\video.cmd quick "my screenshot.png" "narration.txt"
.\video.cmd render assets/example.json work/cut01
.\video.cmd check work/cut01
~~~

Use a fresh output directory for each render. Menu 3 captures a single visible window by its exact title, without system audio or microphone input. Test a short capture first. GDI may miss accelerated content or separate dialogs. Menu 5 converts text into WAV. Menu 2 takes a [storyboard](assets/example.json) with paths relative to the JSON file. Use audio for your own authorized recordings and say for pronunciation overrides.

Windows 10/11 x64, CPU only. Reserve at least 1 GB for the sample. Python, FFmpeg, ffprobe, Noto CJK and a generic MeloTTS voice are bundled. Normal rendering does not use a network service. Optional agents control their own data handling. Keep credentials and sensitive material outside the project.

[Guide in Chinese](docs/guide.md) · [Agent boundaries](references/agent.md) · [Contributing](CONTRIBUTING.md) · [Build](build/README.md) · [Report an issue](https://github.com/yinshiM/edumind-demo-video/issues/new/choose)

## Credits

Early tutorials used [Remotion](https://github.com/remotion-dev/remotion) for frame-based composition. [Remotion Agent Skills](https://github.com/remotion-dev/skills) informed timing, transitions and hand-drawn annotations. The original production notes credit [HeyGen Skills](https://github.com/heygen-com/skills) for shot planning. This project adapts the author's existing tutorial scripts and implements the new [motion cues](docs/motion.md) in Python and ASS. No Remotion or HeyGen code or service is needed. Runtime components include [MeloTTS](https://github.com/myshell-ai/MeloTTS), [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) and [FFmpeg](https://ffmpeg.org/).

Original project code is [MIT-licensed](LICENSE). Sample media, trademarks, fonts, models and bundled software retain separate [terms and notices](THIRD_PARTY.md). The ZIP includes corresponding sources for the media tools.
