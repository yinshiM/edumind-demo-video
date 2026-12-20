# 参与项目

## 反馈问题

先试试 [常见问题](docs/guide.md)。在 [Issues](https://github.com/yinshiM/edumind-demo-video/issues/new/choose) 提供版本、Windows 版本、复现步骤、预期和实际结果。请用仓库示例或新的虚构数据复现。不要上传原始工作文件、录音、个人目录、密钥或完整日志。安全事项见 [SECURITY.md](SECURITY.md)。

## 开发和测试

从 main 创建自己的分支。只修改与问题相关的文件。自有代码按 [MIT](LICENSE) 提交，引用第三方材料时标明来源与适用条款。不要提交 runtime、cache、个人分镜、输出目录或二进制安装包。

使用 Python 3.12 标准库运行源码检查，无需下载模型。

~~~sh
python -X utf8 -m unittest discover -s tests -v
~~~

脚本检查示例的坐标和时间、动效事件、音频混合、章节时间、相对链接、构建白名单与依赖锁。Windows 端到端验收还需要按 [构建说明](build/README.md) 组装完整离线包。在解压目录运行

~~~powershell
.\video.cmd doctor
.\video.cmd example
.\video.cmd motion
.\video.cmd render assets/effects.json work/effects01
.\video.cmd check work/effects01
~~~

提交时写清实际运行的测试。渲染变更请附使用虚构素材制作的短片或抽帧，并检查声音、字幕遮挡和回到全页的时点。下载包由维护者在 Release 提供，旧标签及其已发布的 ZIP 保持不变。
