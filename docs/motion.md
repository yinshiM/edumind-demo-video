# 让观众看清操作的动效

[返回首页](../README.md) · [动效分镜](../assets/motion.json) · [标注与纸面效果](../assets/effects.json)

双击 **开始制作.cmd**，选 **7**。第一章保持全页，指针先移动到复选框，再指向提交按钮。第二章先展示原表预览，随后短暂放大一栏，用手绘圈和箭头指出学期目标，最后恢复全页。选 **1** 可以对照全页示例。两种模式都没有讲师小窗。

## 复制分镜，再换自己的图

将 assets 里的 motion.json、ask.png、form.png 复制到独立目录。替换素材和讲稿，菜单选 2 拖入 JSON。也可以在完整包里直接运行下列任一示例。

~~~powershell
.\video.cmd motion
.\video.cmd render assets/effects.json work/effects01
.\video.cmd check work/effects01
~~~

### 一个镜头就能做出全页指引

将下面文件放在与 ask.png 同级的目录。用鼠标指针标示位置，保留下方的页面内容。旁白里的“本学期”会变色，导出的 SRT 保持纯文本。

~~~json
{
  "scenes": [{
    "source": "ask.png",
    "text": "找到对话框下方的选项，勾选本学期的重点。",
    "hold": 4.5, "subtitle": "top", "keywords": ["本学期"],
    "effects": [
      {"type": "guide", "at": 1.6, "point": [0.217, 0.704], "size": [0.022, 0.035],
       "text": "勾选", "duration": 1.7, "sound": "click"},
      {"type": "underline", "at": 2.1, "point": [0.28, 0.72], "size": [0.102, 0.02],
       "duration": 1.4, "color": "gold"}
    ]
  }]
}
~~~

## 参数和时间

每个镜头可以有一个 effects 数组。元素按出场时间排列。at 表示从该镜头开始算起的秒数，指针对准目标的时间就是 at。duration 为停留秒数，默认 1.6，超出镜头的尾部会截短，至少保留 4 帧。可用 hold 延长镜头。单个镜头最多 60 项效果。

point 是中心点 [横向比例, 纵向比例]，size 是 [宽度比例, 高度比例]。按最终 16:9 画面计算，左上角是 [0, 0]，右下角是 [1, 1]。例如在 1920×1080 抽帧上取点 (480, 270)，point 就是 [0.25, 0.25]。素材比例不同的时候，要把补边计入。

| type | 出现的效果 | 可调参数 |
|---|---|---|
| guide | 指针沿弧线移入，按下并扩散一圈，标出目标框 | point、size、可选 text。连续使用时从上个落点出发 |
| box、spotlight | 蓝框，或让框外的画面短暂变暗 | point、size、可选 text |
| underline、circle、cross | 划线、手绘圆圈、交叉笔迹逐段出现 | point、size、color |
| arrow | 弯箭头指向目标 | from 为起点，point 为箭头尖端 |
| highlight | 半透明色带从左向右铺开 | point、size，默认金色 |
| title、note、stamp | 标题条、便签、倾斜落印 | point、text，最多 24 字，建议 12 字以内 |
| compare | 逐行出现的对比条，最后一项突出 | rows 填 2 到 4 个短句，建议停留至少 2 秒 |
| count、paw | 数字递增、三枚脚印依次出现 | count 的 value 填 1 到 9999 的整数 |

color 可填 blue、gold、red、ink。sound 可填 click、chime、paper、coin，均由程序合成。省略 sound 就没有音效。标注是后期引导，不能作为软件真实点击成功的证据。

## 什么时候放大

只要全页时省略 focus，或将倍率设置为 1。要突出细节，在同一镜头设置 `"focus": [0.62, 0.47, 1.32]` 和 `"zoom_window": [1.8, 5.25]`。1.8 秒前显示全页，之后用余弦缓动推近并停留，5.25 秒时回到全页。区间需在镜头内，至少 6 帧。未指定 zoom_window 时，缩放占整个镜头。倍率范围为 1 到 2.5。

放大时，焦点所在的点始终留在原位置。标注用的是最终画布坐标，不会自动跟踪其他控件。尽量在推近结束后出圈，回到全页前撤掉；需要改变落点时分成两个镜头。用 transition 选择 cut（直接切换）、fade（短淡入）或 paper（纸页擦入）。转场不改变字幕和章节时间。

## 制作原理

[scripts/motion.py](../scripts/motion.py) 把坐标、出场时间和时长编译成 ASS 图形、路径和字幕颜色。指针按帧插值，手绘效果按笔画次序显示线段，点击声和短提示音在旁白混音阶段生成。[scripts/demo.py](../scripts/demo.py) 先补边与推镜，再叠加字幕和标注。新效果只用包内 CPU 工具。
