# Aster Workshop · 折芒工坊

**图文手册、浏览器试验台和可以复查的运行记录。** 这里有从 0.8 到 0.10.1 的教程，也有没通过的旧回执。要启动系统，请去 [Aster 主仓库](https://github.com/SFGFDSD/Aster) 取 [0.10.1 整机](https://github.com/SFGFDSD/Aster/releases/download/v0.10.1/Aster-0.10.1-VirtualBox.7z)。

**[下载离线书架 ZIP](https://github.com/SFGFDSD/Aster-Workshop/archive/refs/heads/main.zip)**　·　[打开新版图解 PDF](guides/Aster-0.10.1-Guide.pdf)　·　[鼠标与共享实测](results/0.10.1/README.md)　·　[试验台说明](browser/README.md)　·　[0.10.0 实测记录](results/0.10.0/README.md)

[![离线书架实帧：0.10.1 在极光下的湖面与帆船。解压资料包后从 index.html 进入](covers/library-101.webp)](covers/library-101.webp?raw=true)

*本机浏览器打开离线书架的截图。右侧是 Aster 在 VirtualBox 全屏实测时的客体画面。*

## 0.10.1 · 箭头回来了，共享开关也记得住

| 0.10.0 · 图标能点，箭头不可见 | 0.10.1 · 同一点看到白边黑箭头 |
|:---:|:---:|
| [![旧版](results/0.10.1/pointer-100.png)](results/0.10.1/pointer-100.png) | [![新版](results/0.10.1/pointer-101.png)](results/0.10.1/pointer-frame.png) |

同一坐标 `(55,139)`，两次独立启动。这两张图缩回原尺寸后有 150 个像素不同。点击右图看原帧。共享默认关；正常关机后记住的是开关，不是剪贴板内容。主机禁用时，客体显示就绪也不代表能互贴。[实测与复核](results/0.10.1/README.md) · [45 处采样](results/0.10.1/POINTER.tsv) · [从 0.10.0 迁入](https://github.com/SFGFDSD/Aster/blob/v0.10.1/docs/TRANSFER.md#from100)

## 先选一条路

| 如果你想… | 从这里开始 |
| --- | --- |
| 读 HTML 手册、点图放大、填写复测单 | 下载上方仓库 ZIP，**完整解压**，保留目录结构，用浏览器打开根目录的 **`index.html`**。GitHub 里的 `.html` 文件页只显示源码。 |
| 手机阅读或打印 | [0.10.1 七页 PDF](guides/Aster-0.10.1-Guide.pdf) · [0.10.0 十二页 PDF](guides/Aster-0.10.0-Guide.pdf) · [dev.2 九页 PDF](guides/Aster-0.9.0-dev.2-Guide.pdf) · [dev.1 十二页 PDF](guides/Aster-0.9.0-dev.1-Guide.pdf) |
| 检查网页实际收到了什么 | [浏览器试验台](browser/) · [对照图片](browser/图%20片/) · [接收记录](results/0.10.0/browser/) |
| 用 0.10.0 空盘自己复跑 | [实验入口与环境](lab/README.md) · [测试快照](lab/tests/) · [查看样本核验器](tools/review.py) |
| 正常开机、构建或迁移数据 | [源码与版本](https://github.com/SFGFDSD/Aster/tree/v0.10.1) · [发行附件](https://github.com/SFGFDSD/Aster/releases/tag/v0.10.1) · [迁移手册](https://github.com/SFGFDSD/Aster/blob/v0.10.1/docs/TRANSFER.md) |

## 0.10.0 · 两张图，一份回执

| 在宿主浏览器先试 | 在 Aster 里真的收到 |
| :---: | :---: |
| [![试验台的两张合成照片及离线练习](covers/bench.webp)](covers/bench.webp?raw=true) | [![Aster 独立网页应用展示两个 JPEG 文件的字节数与 CRC32](covers/receipt.webp)](results/0.10.0/browser/app/receipt.png?raw=true) |
| 在本机打开 `browser/index.html`，取 `图 片` 中的 `2.jpg` 与 `10.jpg`。 | 同一个 `Pair.html` 在 QEMU 的 Aster 中运行。选区之外，再检查网页生成的文本。 |

- 多选两张应得到 [61 B 实收](results/0.10.0/browser/tab/Pair.txt)，单选 10 应得到 [39 B 对照](results/0.10.0/browser/tab/1-Pair.txt)。[旧版多选漏交时](browser/records/tab/Pair.txt) **也是 39 B**，所以要核名字、顺序和内容，不能只对长度。
- [另外一次表单测试](results/0.10.0/browser/received.json) 在隔离的回环网络核收了两份 JPEG。与上面纯离线的 `FileList` 试验是两件事。
- 试验台还可看按键和粘贴事件、滚轮单位、视口和屏幕尺寸、IndexedDB 冷读，以及「灯廊」多文件应用。**宿主页面通过不等于 Aster 通过**，也不能证明某个外部网站一定支持。

## 按版本找手册

| 版本 | 图文上手 | 打印版 | 附加阅读 |
| --- | --- | --- | --- |
| **0.10.1** | [箭头与共享开关](guides/Aster-0.10.1-QuickStart.html) | [七页图解](guides/Aster-0.10.1-Guide.pdf) | [本版实测](results/0.10.1/) · [原始图像](results/0.10.1/pointer-frame.png) |
| 0.10.0 | [折芒 · 窗口、文字和两张图](guides/Aster-0.10.0-QuickStart.html) | [图解](guides/Aster-0.10.0-Guide.pdf) | [本版实测](results/0.10.0/) · [启动说明](lab/docs/START.txt) |
| 0.9.0-dev.2 | [新版怎么开？](guides/Aster-0.9.0-dev.2-QuickStart.html) | [按本版资料重排](guides/Aster-0.9.0-dev.2-Guide.pdf) | [网页应用存储实测](guides/Aster-0.9.0-dev.2-Storage.html) |
| 0.9.0-dev.1 | [折芒 · 试用与核验](guides/Aster-0.9.0-dev.1-QuickStart.html) | [原 PDF](guides/Aster-0.9.0-dev.1-Guide.pdf) | [网页应用存储实测](guides/Aster-0.9.0-dev.1-Storage.html) |
| 0.8 | [桌面实测与启动手册](guides/Aster-0.8-QuickStart.html) | — | 整理保留的本地操作与短片示例 |

不同版本的镜像、工具、校验值和图示不能混用。0.10.1 和 0.10.0 的 HTML、PDF 均与主仓库相应附件逐字节一致。旧版 PDF 有些链接指向当时的发行页；过期界面留作历史记录，不是推荐操作。

### 文章与历史

- [网页用顺了，桌面就活了](articles/Aster-dev2-Journal.html) · dev.2 的选区、右键和网页应用开发手记。
- [从一格滚轮读懂两套操作系统](articles/Aster-vs-JiMing.html) · Aster 与霁明的历史技术对照。保留测量条件与参考资料，试听片段只保留 Aster 的 Orbit。
- [选了两张，就该收到两张](articles/Aster-Next-Day.html) · 0.10.0 之前的**计划**。可与 [本次回执](results/0.10.0/) 对照，不把设想当结果。
- [旧 0.8 浏览器发布指南](history/0.8-browser.html) · [旧 0.9 预览分支指南](history/0.9-preview.html) · [dev.2 带图首页演示](history/0.9-dev2-home.html) · 仅用于回看当时的界面，别按它们覆盖今天的工程。

## 看结果，也能找出反例

在可信目录解开本仓库，用 Python 3.11+ 与 Pillow。以下第一条核对 0.10.1 的指针样本、两份手册以及 0.10.0 的留存记录，**不会启动虚拟机**；第二条仅列出 0.10.0 的整机练习。

```sh
python3 tools/review.py
python3 lab/run.py list
```

QEMU 有一次导入测试盘启动时进入只读保护，未能打开测试页。停机副本与输入相同，后续九次复查未复现；原因未定。遇到存储警告请停止写入、保留原盘和备份。 [核对该次记录](results/0.10.0/storage/selection.json)。

[实测说明](results/0.10.0/README.md) 列出录音重比、合成盘冷读和显示分辨率的判据。VirtualBox 的桌面、QEMU 的浏览器和虚拟声卡、本机 Chromium 的 HTML 检查分别记录。Windows 硬件加速、物理听感和真实站点仍需单独验证。主工程的 `tests/` **仍随源码维护**，工坊的 `lab/` 保留 0.10.0 快照，不要将它和新盘混用。新版整机复测入口见 [0.10.1 的 TESTS.md](https://github.com/SFGFDSD/Aster/blob/v0.10.1/docs/TESTS.md)。

本库没有工作盘、VirtualBox 主机配置、未审查的整包日志或第三方网页原件。所有练习都应使用合成数据和独立空盘；不接触个人文件、登录状态或真实剪贴板内容。[整理、许可与隐私边界](NOTICES.md) · [文件摘要](SHA256SUMS)
