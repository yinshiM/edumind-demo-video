# 第三方组件说明

## 自有代码与示例材料

仓库作者编写的 Python 脚本、命令入口、打包脚本、测试、技能说明和项目文档采用 [MIT](LICENSE)。该许可不改变所调用的独立程序、模型、字体及其他第三方组件的原始条款。

assets/ask.png 和 assets/form.png 是虚构学生案例的软件界面示例。docs/preview.gif 和 Release 附带的有声 MP4 样片 来自该案例的工具输出，配音由通用 MeloTTS 模型生成。references/semester.md 是相应教学分镜参考。这些示例材料供随项目查看、演示和测试，不包含真实学生档案，不以 MIT 单独许可其中的画面、标识、教学材料或音色。界面中出现的第三方品牌和商标归各权利人所有。制作、发布自己的视频时请使用有权使用的素材。

## 免安装包依赖

下表对应 Windows x64 免安装 ZIP。随包工具保持各自许可。锁定的下载地址与 SHA-256 见 [inputs.json](build/inputs.json) 和 [toolchain.json](build/toolchain.json)。运行时及许可路径相对完整解压目录。

| 组件 | 许可及随包材料 |
|---|---|
| [CPython 3.14.6](https://www.python.org/downloads/release/python-3146/) Windows embeddable amd64 | PSF License 及随附声明见 runtime/python/LICENSE.txt。选取解释器、标准库、随附的 VC 运行库及必需扩展，修改 python314._pth 以限定搜索路径。 |
| [Noto Sans CJK SC Regular](https://github.com/notofonts/noto-cjk) | Adobe 与 Google 的 Noto CJK 字体，版权声明保留在原始 OTF，SIL OFL 1.1 见 licenses/OFL.txt。仅由字幕过滤器加载。 |
| [MeloTTS 中文通用女声](https://huggingface.co/myshell-ai/MeloTTS-Chinese) | Copyright © 2024 MyShell.ai，MIT，见 licenses/MeloTTS.txt、MeloTTS.md。取自 [sherpa-onnx 发布的转换包](https://github.com/k2-fsa/sherpa-onnx/releases/tag/tts-models) 中的 model.onnx、tokens、lexicon 及四个 FST。附 CMUdict、pypinyin 声明。未用个人参考音频、个人音色或训练样本。 |
| [sherpa-onnx 2.0.4](https://github.com/k2-fsa/sherpa-onnx/releases/tag/v2.0.4) | Apache-2.0，见 licenses/sherpa-LICENSE。仅用 Windows x64 MT CPU 的 C API，接口见 sources/sherpa-header.h。 |
| [ONNX Runtime 1.28.2](https://github.com/microsoft/onnxruntime/tree/v1.28.2) | MIT，随上述发行物的 CPU DLL，见 licenses/onnxruntime-LICENSE、onnxruntime-notices.txt。 |
| [FFmpeg 9.1 与 ffprobe](https://ffmpeg.org/) | Copyright © FFmpeg developers。独立进程运行的 GPL-2.0-or-later 构建，启用 libx264，禁用网络。不含 nonfree 组件。见 licenses/ffmpeg-*。 |
| x264 31e19f92 | GPL-2.0-or-later，见 licenses/x264-COPYING。 |
| libass 0.17.4、FriBidi 1.0.16、HarfBuzz 12.3.2、FreeType 2.14.1、zlib 1.3.2 | 依次为 ISC、LGPL-2.1-or-later、MIT 风格、FreeType License、zlib 许可。见 licenses 下对应文件。Portions of this software are copyright © The FreeType Project (www.freetype.org). All rights reserved. |
| MinGW-w64、GCC 14 运行库 | 见 licenses/mingw-w64-common.txt、gcc-14-base.txt、GPL-3.txt，包含 GCC Runtime Library Exception。 |

随包 licenses 目录同时保留 sherpa-onnx 依赖的 Kaldi 系列、OpenFst、simple-sentencepiece、utf8proc、KISS FFT、hclust 和 nlohmann JSON 等声明。Microsoft 可分发代码只供 Windows 使用。使用和再分发该部分须同意 runtime/python/LICENSE.txt 中的 Microsoft Distributable Code 条款，保留权利声明，不得暗示微软背书或用于恶意、欺诈、违法程序。

## 源码与移交

FFmpeg、ffprobe 与上列媒体库的构建使用未修改的上游源码。完整对应源码归档与构建脚本已放在同一 ZIP 的 sources 和 build 中。重新分发媒体工具时一并保留这些文件、许可和声明。单独复制源码仓库时，可按构建说明下载校验全部依赖。原有 CosyVoice 适配脚本是可选入口，相关模型和环境未分发。
