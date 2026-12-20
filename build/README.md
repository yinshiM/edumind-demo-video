# 构建 Windows x64 离线版

源码包和运行包都保留此目录。使用 CPython 3.12 标准库，建议从源码仓库根目录运行。build/package.py 只收集明确列出的输入，构建不会扫描上级工程、用户配置或录音目录。

## 有构建缓存时

缓存按 inputs.json 的键名保存依赖原件，另放入 media.json 指定哈希的 ffmpeg.exe、ffprobe.exe（可从已验签名或校验哈希的前次发布包 runtime/media 中取出）。使用新的输出目录，默认完全离线。

~~~powershell
python -X utf8 build/package.py ../cache ../dist
~~~

若只备有两个媒体程序而缺其他依赖，在联网的构建机加 --fetch 下载其余文件，需有 curl。所有下载均校验 SHA-256。发行包自带媒体源码和许可证，未附整个构建缓存。

## 从头编译

在可运行 Linux amd64 容器的构建机准备 Docker、curl、Python 3.12、约 6 GB 可用内存与数 GB 临时磁盘。在 WSL 或 Linux 下运行

~~~sh
python3 -X utf8 build/package.py ../cache ../dist --fetch --compile
~~~

程序拉取锁定的 Debian 工具包和依赖，Docker 基础镜像按摘要指定。编译在禁网临时容器内进行，使用 MinGW-w64 交叉构建静态 FFmpeg、ffprobe，详细参数见 [media.sh](media.sh)。离线编译可提前备齐镜像、inputs.json 与 toolchain.json 的文件，省略 --fetch。上游移除旧版本时使用归档缓存，保留原 SHA-256。

## 核验

先执行 `python -X utf8 -m unittest discover -s tests -v`。从要复现的标签构建，勿拿 main 分支的文档与旧标签逐字节比较。包名由 VERSION 决定，锁定哈希的媒体程序可跨使用相同 media.json 的版本复用。Windows 成片示例使用 `video.cmd motion` 生成，首页动图由该次输出采样，制作预览需要额外带 GIF 编码器的开发版 FFmpeg。生成普通教程不依赖预览工具。

- 工具散列不符会中止。包内 MANIFEST.sha256 覆盖除清单自身外的每个文件。脚本固定条目顺序、时间戳、权限、文本换行和压缩级别。发布组装使用 CPython 3.12.16 和 zlib 1.4，比较整个 ZIP 时请保持 CPython 与 zlib 版本一致。输出视频会受语音推理随机性影响。
- 比较 ZIP 与同名 .sha256，在另一个含中文和空格的目录解压，执行 video.cmd doctor、video.cmd example。再用自己的测试窗口试录几秒，将结果作为 source，改用新文案进行 render 和 check。
- 仅构建步骤需要构建机。使用者解压 Windows ZIP 后无需 Docker、构建缓存或编译器。
